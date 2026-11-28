"""
Bug report bundle for GitHub issues: the app logs plus the settings, with secrets
and personal details removed.

Everything stays on this PC: the ZIP is only written to the app data folder, and
the user decides whether to attach it to an issue.
"""

import ctypes
import json
import os
import platform
import re
import sys
import zipfile
from datetime import datetime

from version import __version__
from src.utils import fetch_app_data_path

ISSUES_URL = "https://github.com/Gizmous100/SteelSeries-OLED-Hub/issues/new/choose"
LOG_FILES = ("debug.log", "debug.log.1", "debug.log.2", "crash.log", "fault.log")

# Preference keys whose values must never leave the PC.
_SECRET_KEY = re.compile(r"token|secret|password|client_id|auth|cookie", re.IGNORECASE)
_PERSONAL_KEYS = {"weather_city": "<city>"}


def redact_preferences(prefs):
    """Copy of the preferences with secrets and personal values replaced."""
    clean = {}
    for key, value in (prefs or {}).items():
        empty = value in (None, "", 0, False) or value == [] or value == {}
        if _SECRET_KEY.search(str(key)) and not empty:
            clean[key] = "<removed>"
        elif key in _PERSONAL_KEYS and not empty:
            clean[key] = _PERSONAL_KEYS[key]
        else:
            clean[key] = value
    return clean


def personal_strings(prefs, environ=None):
    """(text, placeholder) pairs to scrub from logs, most specific first."""
    env = os.environ if environ is None else environ
    pairs = []
    for var, placeholder in (("USERPROFILE", "%USERPROFILE%"), ("USERNAME", "<user>"),
                             ("COMPUTERNAME", "<computer>")):
        value = env.get(var)
        if value:
            pairs.append((value, placeholder))
    for key, placeholder in _PERSONAL_KEYS.items():
        value = (prefs or {}).get(key)
        if isinstance(value, str) and value:
            pairs.append((value, placeholder))
    # Secret values themselves, in case a log line ever printed one.
    for key, value in (prefs or {}).items():
        if _SECRET_KEY.search(str(key)) and isinstance(value, str) and len(value) >= 6:
            pairs.append((value, "<removed>"))
    # Longest first, so a profile path is replaced before the user name inside it.
    return sorted(pairs, key=lambda pair: len(pair[0]), reverse=True)


def scrub_text(text, pairs):
    for needle, placeholder in pairs:
        if needle and len(needle) >= 3:
            text = re.sub(re.escape(needle), lambda _m, p=placeholder: p, text, flags=re.IGNORECASE)
    return text


def _is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin() != 0
    except Exception:
        return False


def system_summary(manager=None):
    lines = [
        f"SteelSeries OLED & RGB Hub v{__version__}",
        f"Created: {datetime.now():%Y-%m-%d %H:%M:%S}",
        f"Windows: {platform.platform()} (build {platform.version()})",
        f"Running as exe: {bool(getattr(sys, 'frozen', False))}",
        f"Administrator: {_is_admin()}",
    ]
    if manager is not None:
        api = getattr(manager, "steelseries_api", None)
        lines.append(f"GameSense connected: {bool(getattr(api, 'address', ''))}")
        lines.append(f"Active GG profile: {getattr(manager, '_active_profile_name', None)}")
        hid = getattr(manager, "_hid_listener", None)
        if hid is not None:
            device = (getattr(hid, "device_path", None) or "").upper()
            ids = re.findall(r"(VID_[0-9A-F]{4}|PID_[0-9A-F]{4})", device)
            lines.append(f"Headset HID device: {' '.join(dict.fromkeys(ids)) or 'not found'}")
            try:
                lines.append(f"Headset battery: {hid.current_battery()} (charging: {hid.current_battery_charging()})")
            except Exception:
                pass
        else:
            lines.append("Headset HID sync: off")
    return "\n".join(lines) + "\n"


def create_bug_report(prefs, manager=None, dest_dir=None):
    """Write the report ZIP and return its path."""
    prefs = dict(prefs or {})
    dest_dir = dest_dir or fetch_app_data_path("bug_reports")
    os.makedirs(dest_dir, exist_ok=True)
    path = os.path.join(dest_dir, f"SteelSeries-OLED-Hub-bug-report-{datetime.now():%Y%m%d-%H%M%S}.zip")
    pairs = personal_strings(prefs)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("system.txt", scrub_text(system_summary(manager), pairs))
        zf.writestr("config.json", scrub_text(
            json.dumps(redact_preferences(prefs), indent=2, ensure_ascii=False, default=str), pairs))
        app_dir = fetch_app_data_path()
        for name in LOG_FILES:
            log_path = os.path.join(app_dir, name)
            if os.path.isfile(log_path):
                with open(log_path, encoding="utf-8", errors="replace") as f:
                    zf.writestr(name, scrub_text(f.read(), pairs))
    return path
