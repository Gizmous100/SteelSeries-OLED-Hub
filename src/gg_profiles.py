"""
GG profile names for the per-profile colour settings.

The names returned here are exactly the keys the profile monitor in
DisplayManager uses to look up ``profile_colors``:
- every SteelSeries GG loadout (Desktop, game profiles such as "World of Warcraft"),
- plus Apex 7 configurations that belong to no loadout (onboard profiles switched
  on the keyboard with SteelSeries + F9), which are looked up by their config name.

Read-only: only GET requests against GG's local servers.
"""

import logging
from json import loads

logger = logging.getLogger("OLED Customizer.GGProfiles")

# The profile monitor resolves device-level switches for this keyboard only.
_ONBOARD_DEVICE = "apex_7"


def normalize_rgb(value):
    """[R, G, B] with channels clamped to 0-255, or None when the value is not a colour."""
    try:
        if isinstance(value, (list, tuple)) and len(value) >= 3:
            return [max(0, min(255, int(channel))) for channel in value[:3]]
    except (TypeError, ValueError):
        pass
    return None


def parse_profile_names(loadouts_data, devices_data=None):
    """Profile names from GG's /v1/loadouts and /v1/connectedDevices responses.

    Desktop comes first, then the other loadouts in GG's order, then onboard
    keyboard configs that are not part of any loadout.
    """
    names = []
    loadout_cfg_ids = set()
    loadouts = loadouts_data.get("loadouts", loadouts_data) if isinstance(loadouts_data, dict) else loadouts_data
    if isinstance(loadouts, list):
        for loadout in loadouts:
            if not isinstance(loadout, dict):
                continue
            for cfg in loadout.get("configs") or []:
                if isinstance(cfg, dict) and cfg.get("config_id"):
                    loadout_cfg_ids.add(cfg["config_id"])
            name = loadout.get("name")
            if name and name not in names:
                if name.lower() == "desktop":
                    names.insert(0, name)
                else:
                    names.append(name)

    devices = devices_data.get("devices", []) if isinstance(devices_data, dict) else []
    for device in devices:
        if not isinstance(device, dict) or device.get("name") != _ONBOARD_DEVICE:
            continue
        for cfg in device.get("configuration_metadata") or []:
            if not isinstance(cfg, dict):
                continue
            name = cfg.get("name")
            if name and cfg.get("id") not in loadout_cfg_ids and name not in names:
                names.append(name)
    return names


def fetch_profile_names(gg_url, eng_url, timeout=2.0):
    """Ask the running GG for its profiles.

    Returns (names, active_loadout_name). Raises when GG cannot be reached.
    """
    if not gg_url:
        raise RuntimeError("SteelSeries GG is not connected")
    import urllib3

    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
    http = urllib3.PoolManager(
        cert_reqs="CERT_NONE",
        timeout=urllib3.Timeout(connect=timeout, read=timeout),
        retries=False,
    )

    def get_json(url):
        response = http.request("GET", url)
        if response.status != 200:
            raise RuntimeError("HTTP %s from %s" % (response.status, url))
        return loads(response.data.decode("utf-8", errors="replace"))

    loadouts = get_json(f"{gg_url}/v1/loadouts")
    devices = None
    if eng_url:
        try:
            devices = get_json(f"{eng_url}/v1/connectedDevices")
        except Exception as e:  # onboard configs are optional
            logger.debug("Connected devices unavailable for the profile list: %s", e)
    active = None
    try:
        active = (get_json(f"{gg_url}/v1/loadouts/active").get("activeLoadout") or {}).get("name")
    except Exception as e:
        logger.debug("Active loadout unavailable for the profile list: %s", e)
    return parse_profile_names(loadouts, devices), active
