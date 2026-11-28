from urllib.parse import urlencode, urlparse, parse_qs
import urllib3
from base64 import b64encode
from time import time
from json import loads, dumps

import webbrowser
import logging
import os
import secrets
import socket

from src import secret_store
from src.utils import fetch_app_data_path

logger = logging.getLogger('SpotifyAPI')


class SpotifyAPI:
    SPOTIFY_API_URL = "https://accounts.spotify.com"

    def __init__(self, config):
        self.config = config
        self.client_id = str(self.config.get_preference('spotify_client_id')).strip()
        self.client_secret = str(self.config.get_preference('spotify_client_secret')).strip()
        self.redirect_uri = str(self.config.get_preference('spotify_redirect_uri')).strip()
        self.port = self._parse_port(self.config.get_preference('local_port'))

        self.ready = self._check_configuration()

        self.refresh_token = ""
        self.token = ""
        self.expires = -1
        
        # Cached base64 auth header (reused in retrieve_token / refresh_access_token)
        self._basic_auth = b64encode(f"{self.client_id}:{self.client_secret}".encode()).decode() if self.client_id and self.client_secret else ""
        
        # urllib3 PoolManager for lean HTTP calls
        self._http = urllib3.PoolManager(
            headers={"Connection": "keep-alive"},
            timeout=urllib3.Timeout(connect=1.0, read=2.0),
            retries=urllib3.Retry(total=3, backoff_factor=1)
        )
        self._auth_lock = __import__('threading').Lock()

    @staticmethod
    def _parse_port(value):
        """Parse the local OAuth port without crashing on a malformed config."""
        try:
            port = int(value)
        except (TypeError, ValueError):
            return 0
        return port if 0 < port < 65536 else 0

    _config_warned = False  # warn once per run, not on every reload

    def _check_configuration(self):
        missing = [
            name for name, value in (
                ("Client ID", self.client_id),
                ("Client Secret", self.client_secret),
                ("Redirect URI", self.redirect_uri),
                ("Connection Port", self.port),
            ) if not value
        ]
        if missing:
            if not SpotifyAPI._config_warned:
                SpotifyAPI._config_warned = True
                logger.warning(
                    "Spotify Integration is enabled but not set up (missing: %s). Fill them in under "
                    "Settings -> Multimedia or turn Spotify Integration off; Spotify stays inactive until then.",
                    ", ".join(missing),
                )
            return False
        SpotifyAPI._config_warned = False
        return True

    def reload_config(self):
        """Called when settings are saved to reload credentials without restart."""
        old_id = self.client_id
        old_secret = self.client_secret
        old_redirect = self.redirect_uri
        old_port = self.port

        self.client_id = str(self.config.get_preference('spotify_client_id')).strip()
        self.client_secret = str(self.config.get_preference('spotify_client_secret')).strip()
        self.redirect_uri = str(self.config.get_preference('spotify_redirect_uri')).strip()
        self.port = self._parse_port(self.config.get_preference('local_port'))
        
        self.ready = self._check_configuration()
        
        changed = (old_id != self.client_id) or \
                  (old_secret != self.client_secret) or \
                  (old_redirect != self.redirect_uri) or \
                  (old_port != self.port)

        if changed:
            logger.info("Spotify credentials reloaded from config (CHANGED).")
            # Refresh cached auth header
            self._basic_auth = b64encode(f"{self.client_id}:{self.client_secret}".encode()).decode() if self.client_id and self.client_secret else ""
            # Invalidate old token file because it likely belongs to the old credentials
            try:
                os.remove(fetch_app_data_path("credentials.json"))
                logger.info("Old credentials.json deleted to force re-auth.")
            except OSError:
                pass
            return True
        else:
            logger.info("Spotify credentials reloaded (NO CHANGE).")
            return False

    def fetch_token(self, prompt_user=True):
        if not self.ready:
            return

        # Prevent concurrent auth attempts (spam prevention)
        if not self._auth_lock.acquire(blocking=False):
            logger.warning("Auth attempt skipped - already in progress")
            return

        try:
            if not self.load_token():
                if not prompt_user:
                    logger.info("No token found and prompt_user=False. Skipping browser auth.")
                    return

                # Random state ties the localhost callback to this exact authorization
                # attempt (CSRF protection: any page or local process could otherwise
                # deliver its own code to the callback during the 2-minute window).
                oauth_state = secrets.token_urlsafe(24)
                url = self.SPOTIFY_API_URL + "/authorize?"
                url += urlencode({
                    "scope": "user-read-playback-state user-read-currently-playing",
                    "response_type": "code",
                    "client_id": self.client_id,
                    "redirect_uri": self.redirect_uri,
                    "state": oauth_state,
                })

                server = self.start_server(oauth_state)
                
                if server.error: # Check for bind error immediately
                    logger.error(f"Cannot start auth server: {server.error}")
                    return

                webbrowser.open(url)

                deadline = time() + 120  # 2-minute timeout
                while server.code is None and server.error is None:
                    if time() >= deadline:
                        logger.warning("Auth timeout: user did not complete browser auth within 120 seconds")
                        server.error = "Auth timeout"
                        break
                    server.handle_request()

                # Clean up the listening socket
                server.close()

                if server.code:
                    self.retrieve_token(server.code)
                elif server.error:
                    logger.error(f"Auth server error: {server.error}")
        finally:
            self._auth_lock.release()

    def load_token(self):
        """Load token from credentials.json. Returns True if valid token exists."""
        try:
            with open(fetch_app_data_path("credentials.json"), "r", encoding="utf-8") as f:
                data = secret_store.unprotect_mapping(loads(f.read()))
                self.token = data.get("token", "")
                self.refresh_token = data.get("refresh_token", "")
                self.expires = data.get("expires", -1)
                
                if not self.token or not self.refresh_token:
                    return False
                
                # Check if expired and refresh if needed
                if time() >= self.expires:
                    logger.info("Token expired, refreshing...")
                    return self.refresh_access_token()
                
                return True
        except FileNotFoundError:
            logger.info("No credentials.json found - will need to authenticate.")
            return False
        except Exception as e:
            logger.error(f"Failed to load token: {e}")
            return False

    def save_token(self):
        """Save current token to credentials.json."""
        try:
            cred_path = fetch_app_data_path("credentials.json")
            os.makedirs(os.path.dirname(cred_path), exist_ok=True)
            payload = dumps(secret_store.protect_mapping({
                "token": self.token,
                "refresh_token": self.refresh_token,
                "expires": self.expires
            }))
            tmp_path = cred_path + ".tmp"
            with open(tmp_path, "w", encoding="utf-8") as f:
                f.write(payload)
                f.flush()
                os.fsync(f.fileno())
            os.replace(tmp_path, cred_path)
            logger.info("Token saved to credentials.json")
        except Exception as e:
            logger.error(f"Failed to save token: {e}")

    def retrieve_token(self, code):
        """Exchange authorization code for access token."""
        try:
            body = urlencode({
                "grant_type": "authorization_code",
                "code": code,
                "redirect_uri": self.redirect_uri
            })
            
            response = self._http.request(
                "POST",
                self.SPOTIFY_API_URL + "/api/token",
                headers={
                    "Authorization": f"Basic {self._basic_auth}",
                    "Content-Type": "application/x-www-form-urlencoded"
                },
                body=body
            )
            
            if response.status != 200:
                logger.error(f"Token exchange failed: {response.status} - {response.data.decode('utf-8')}")
                return False
            
            data = loads(response.data.decode('utf-8'))
            self.token = data.get("access_token", "")
            self.refresh_token = data.get("refresh_token", "")
            self.expires = time() + data.get("expires_in", 3600) - 60  # Refresh 1 min early
            
            self.save_token()
            logger.info("Successfully retrieved and saved token!")
            return True
        except Exception as e:
            logger.error(f"Failed to retrieve token: {e}")
            return False

    def refresh_access_token(self):
        """Refresh the access token using the refresh token."""
        try:
            body = urlencode({
                "grant_type": "refresh_token",
                "refresh_token": self.refresh_token
            })
            
            response = self._http.request(
                "POST",
                self.SPOTIFY_API_URL + "/api/token",
                headers={
                    "Authorization": f"Basic {self._basic_auth}",
                    "Content-Type": "application/x-www-form-urlencoded"
                },
                body=body
            )
            
            if response.status != 200:
                logger.error(f"Token refresh failed: {response.status} - {response.data.decode('utf-8')}")
                return False
            
            data = loads(response.data.decode('utf-8'))
            self.token = data.get("access_token", "")
            if "refresh_token" in data:
                self.refresh_token = data["refresh_token"]
            self.expires = time() + data.get("expires_in", 3600) - 60
            
            self.save_token()
            logger.info("Successfully refreshed token!")
            return True
        except Exception as e:
            logger.error(f"Failed to refresh token: {e}")
            return False

    def fetch_song(self, _retried=False):
        """Fetch currently playing song from Spotify."""
        if not self.ready or not self.token:
            return None
        
        # Check if token needs refresh
        if time() >= self.expires:
            if not self.refresh_access_token():
                return None
        
        try:
            response = self._http.request(
                "GET",
                "https://api.spotify.com/v1/me/player/currently-playing",
                headers={"Authorization": f"Bearer {self.token}"}
            )
            
            if response.status == 204:
                return None
            
            if response.status == 401:
                # Token expired, try refresh — once. Unbounded recursion kept calling
                # the API when Spotify rejected every freshly refreshed token.
                if not _retried and self.refresh_access_token():
                    return self.fetch_song(_retried=True)
                return None
            
            if response.status != 200:
                return None
            
            data = loads(response.data.decode('utf-8'))
            
            if not data or not data.get("item"):
                return None
            
            item = data["item"]
            artists = ", ".join([a["name"] for a in item.get("artists", [])])

            return {
                "title": item.get("name", "Unknown"),
                "artist": artists,
                "duration": item.get("duration_ms", 0),
                "progress": data.get("progress_ms", 0),
                "paused": not data.get("is_playing", False)
            }
        except Exception as e:
            logger.error(f"Failed to fetch song: {e}")
            return None


    def start_server(self, expected_state=None):
        """Create and return a raw socket server wrapper."""

        class RawSpotifyServer:
            def __init__(self, port, redirect_uri, expected_state):
                self.port = port
                self.code = None
                self.error = None
                self.socket = None
                self.expected_state = expected_state or ""
                
                try:
                    self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                    self.socket.bind(('127.0.0.1', port))
                    self.socket.listen(1)
                    self.socket.settimeout(1)
                except OSError as e:
                    self.error = f"Port {port} is busy or unavailable ({e})"
                    if self.socket:
                        self.socket.close()

            def handle_request(self):
                if self.error: return
                try:
                    conn, addr = self.socket.accept()
                    with conn:
                        conn.settimeout(5.0)
                        request_data = b""
                        try:
                            while True:
                                chunk = conn.recv(1024)
                                request_data += chunk
                                if len(chunk) < 1024 or b"\r\n\r\n" in request_data:
                                    break
                        except TimeoutError:
                            pass
                            
                        request_str = request_data.decode('utf-8', errors='ignore')
                        first_line = request_str.split('\r\n')[0]

                        accepted = False
                        if first_line.startswith("GET ") and "/callback" in first_line:
                            try:
                                path_query = first_line.split(" ")[1]
                                query = parse_qs(urlparse(path_query).query)
                                state = (query.get('state') or [""])[0]
                                # Only the callback of our own authorization request counts.
                                if self.expected_state and secrets.compare_digest(state, self.expected_state):
                                    if 'code' in query:
                                        self.code = query['code'][0]
                                        accepted = True
                                    elif 'error' in query:
                                        self.error = query['error'][0]
                                else:
                                    logger.warning("Ignored Spotify callback with a missing or wrong state")
                            except Exception as e:
                                logger.error(f"Failed to parse raw request: {e}")

                        if accepted:
                            status = "200 OK"
                            response_body = "<html><body><h1>Authentication Successful!</h1><p>You can close this window now.</p><script>window.close()</script></body></html>"
                        else:
                            status = "400 Bad Request"
                            response_body = "<html><body><h1>Invalid request</h1></body></html>"
                        response = (
                            f"HTTP/1.1 {status}\r\n"
                            "Content-Type: text/html\r\n"
                            "Connection: close\r\n"
                            f"Content-Length: {len(response_body)}\r\n"
                            "\r\n"
                            f"{response_body}"
                        )
                        conn.sendall(response.encode('utf-8'))

                except TimeoutError:
                    pass
                except Exception as e:
                    pass

            def close(self):
                """Close the listening socket."""
                if self.socket:
                    try:
                        self.socket.close()
                    except Exception:
                        pass
                    self.socket = None
                    
        return RawSpotifyServer(self.port, self.redirect_uri, expected_state)
