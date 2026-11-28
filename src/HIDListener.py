import logging
import threading
import ctypes
from ctypes import wintypes
from time import sleep, time

logger = logging.getLogger("OLED Customizer.HIDListener")

# Define Win32 API signatures for 64-bit compatibility
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
try:
    hid = ctypes.WinDLL("hid", use_last_error=True)
except OSError as _hid_err:  # optional component: headset HID sync is disabled without it
    hid = None
    logger.warning("hid.dll unavailable (%s); headset HID sync disabled", _hid_err)

CreateFileW = kernel32.CreateFileW
CreateFileW.restype = wintypes.HANDLE
CreateFileW.argtypes = [
    wintypes.LPCWSTR,
    wintypes.DWORD,
    wintypes.DWORD,
    wintypes.LPVOID,
    wintypes.DWORD,
    wintypes.DWORD,
    wintypes.HANDLE,
]

ReadFile = kernel32.ReadFile
ReadFile.restype = wintypes.BOOL
ReadFile.argtypes = [
    wintypes.HANDLE, wintypes.LPVOID, wintypes.DWORD,
    ctypes.POINTER(wintypes.DWORD), wintypes.LPVOID
]

WriteFile = kernel32.WriteFile
WriteFile.restype = wintypes.BOOL
WriteFile.argtypes = [
    wintypes.HANDLE,
    wintypes.LPCVOID,
    wintypes.DWORD,
    ctypes.POINTER(wintypes.DWORD),
    wintypes.LPVOID,
]

CloseHandle = kernel32.CloseHandle
CloseHandle.restype = wintypes.BOOL
CloseHandle.argtypes = [wintypes.HANDLE]

if hid is not None:
    HidD_SetOutputReport = hid.HidD_SetOutputReport
    HidD_SetOutputReport.restype = wintypes.BOOLEAN
    HidD_SetOutputReport.argtypes = [wintypes.HANDLE, wintypes.LPVOID, wintypes.ULONG]
else:
    def HidD_SetOutputReport(*_args):
        return False

HID_GUID = "{4d1e55b2-f16f-11cf-88cb-001111000030}"
GENERIC_READ = 0x80000000
GENERIC_WRITE = 0x40000000
SHARE_READ_WRITE = 0x01 | 0x02
OPEN_EXISTING = 3
INVALID_HANDLE_VALUE = wintypes.HANDLE(-1).value
DEVICE_MARKERS = ("VID_03F0", "VID_0951", "HYPERX", "CLOUD", "VID_1038")

# SteelSeries headsets answering the 0x00 0xB0 status query, grouped by report layout
# (product ids and layouts from HeadsetControl's lib/devices/steelseries_*.hpp).
NOVA7_PIDS = frozenset({
    0x2202, 0x22A1,          # Arctis Nova 7 (before / after the Jan 2026 firmware)
    0x227E,                  # Arctis Nova 7 Wireless Gen 2
    0x2206, 0x2258, 0x229E, 0x22AD, 0x22A4, 0x22A5,  # Arctis Nova 7X / 7X v2
    0x223A, 0x22A9,          # Arctis Nova 7 Diablo IV
    0x227A,                  # Arctis Nova 7 WoW Edition
})
# Nova 7 variants that report the battery as 0-4 instead of 0-100
NOVA7_DISCRETE_PIDS = frozenset({0x2202, 0x2206, 0x223A, 0x227A, 0x22A4})
NOVA5_PIDS = frozenset({0x2232, 0x2253})                     # Arctis Nova 5 / 5X
ARCTIS7PLUS_PIDS = frozenset({0x220E, 0x2212, 0x2216, 0x2236})  # Arctis 7+ (PC / PS5 / Xbox / Destiny)
# Kept for callers of the old name
DISCRETE_BATTERY_PIDS = NOVA7_DISCRETE_PIDS


def battery_family(pid):
    """Report layout for a headset product id; None when the layout is not known."""
    if pid is None or pid in NOVA7_PIDS:
        return "nova7"  # None: path without a PID, keep the original Nova 7 behaviour
    if pid in NOVA5_PIDS:
        return "nova5"
    if pid in ARCTIS7PLUS_PIDS:
        return "arctis7plus"
    return None


def pid_from_path(device_path):
    """USB product id from a HID device path ("...PID_227E..."), or None."""
    upper = (device_path or "").upper()
    idx = upper.find("PID_")
    if idx < 0:
        return None
    try:
        return int(upper[idx + 4:idx + 8], 16)
    except ValueError:
        return None


def parse_steelseries_battery(data, pid=None):
    """Decode an Arctis 0xB0 status report as read from Windows.

    Windows prepends the report-ID byte (0x00), so every HeadsetControl index is
    shifted by one here. Layouts:
      Nova 7:   [2] 0x02 = headset off, [3] level (0-100, or 0-4 on some PIDs),
                [4] status 0x00 offline / 0x01, 0x02 charging / else on battery
      Nova 5:   [2] 0x02 = headset off, [4] level (0-100), [5] 0x01 = charging
      Arctis 7+: [2] 0x01 = headset off, [3] level (0-4), [4] 0x01 = charging
    Returns None for other reports, ("offline", None, False), ("unsupported", None, False)
    for a headset whose layout is not known, or ("battery", pct, charging).
    """
    if len(data) < 4 or data[0] != 0x00 or data[1] != 0xB0:
        return None
    family = battery_family(pid)
    if family is None:
        return ("unsupported", None, False)
    if family == "nova5":
        if len(data) < 6:
            return None
        if data[2] == 0x02:
            return ("offline", None, False)
        level, charging = data[4], data[5] == 0x01
    elif family == "arctis7plus":
        if len(data) < 5:
            return None
        if data[2] == 0x01:
            return ("offline", None, False)
        level, charging = (data[3] * 25 if data[3] <= 4 else data[3]), data[4] == 0x01
    else:
        status = data[4] if len(data) >= 5 else None
        charging = status in (0x01, 0x02)
        if not charging and (data[2] == 0x02 or status == 0x00):
            return ("offline", None, False)
        level = data[3]
        if pid in NOVA7_DISCRETE_PIDS and level <= 4:
            level *= 25
    if not 0 <= level <= 100:
        return None
    return ("battery", level, charging)


class HIDListener(threading.Thread):
    def __init__(self, volume_overlay=None):
        super().__init__(daemon=True, name="HIDListener")
        self.volume_overlay = volume_overlay
        self.device_path = None
        self._device_path_lock = threading.Lock()
        self._running = False
        self._last_state = None
        self.battery_percent = None  # last battery % reported by the headset
        self.battery_charging = False  # headset reports it is charging (SteelSeries only)
        self._unsupported_pid_logged = None  # warn once per unknown headset model
        self._battery_ts = 0.0       # when that reply arrived
        self._last_hw_ts = 0.0      # time of last physical/accepted report
        self._last_write_ts = 0.0   # time of last host-originated write
        self._suppress_until = 0.0  # silence initial chatter
        self._write_reopen = False  # read handle was parked by our own write
        self._handle_opened_ts = 0.0
        self._latched_profile_index = None  # Sticky index of working HID profile
        self._lock = threading.Lock()
        self._handle = None
        # Writes are serialised on one worker thread. Creating a thread per
        # call could pile up dozens of concurrent HID writes and race the read
        # handle; only the newest pending state matters.
        self._write_cv = threading.Condition()
        self._pending_write = None
        self._writer_thread = None
        # Col05 advertises output caps for both report IDs 0x0C and 0x0D.
        # Keep multiple profiles to support firmware variants.
        self._output_profiles = (
            (0x0D, 0x00, 0x03),  # observed input-state report shape
            (0x0C, 0x00, 0x03),  # alternate output report ID from HID caps
            (0x0D, 0x00, 0x01),  # fallback command shape variant
            (0x0C, 0x00, 0x01),  # fallback command shape variant
        )

    @staticmethod
    def _candidate_priority(path):
        upper = path.upper()
        # SteelSeries specific prioritization
        if "VID_1038" in upper:
            # PIDs 22xx and 12xx are headsets, 16xx are keyboards, 18xx are mice
            if "PID_22" in upper or "PID_12" in upper:
                if "MI_03" in upper:
                    return -10
                if "MI_04" in upper:
                    return -9
                return -8
            return 999 # Non-headset SteelSeries devices (keyboards/mice) must never be selected

        if "COL05" in upper:
            return 0
        if "COL04" in upper:
            return 1
        if "COL06" in upper:
            return 2
        if "COL" in upper:
            return 3
        return 4

    @staticmethod
    def _build_candidate_paths(device_instance_key, ref_name=None):
        """Convert DeviceClasses key names into possible HID device paths."""
        base_path = device_instance_key.replace("##?#", "\\\\?\\")
        candidates = [base_path]

        if ref_name:
            candidates.append(f"{base_path}\\{ref_name}")

        # Some drivers expose a literal '#' child that still resolves only from base path.
        # Keep both forms to be robust across machines.
        if ref_name == "#":
            candidates.append(base_path)

        # De-duplicate while preserving order.
        unique = []
        seen = set()
        for path in candidates:
            if path and path not in seen:
                seen.add(path)
                unique.append(path)
        return unique

    @staticmethod
    def _can_open(path, access):
        """Probe whether a candidate HID path can be opened with the requested access."""
        handle = CreateFileW(
            path,
            access,
            SHARE_READ_WRITE,
            None,
            OPEN_EXISTING,
            0,
            None,
        )
        if handle == INVALID_HANDLE_VALUE:
            return False, ctypes.get_last_error()
        CloseHandle(handle)
        return True, 0

    def find_device_path(self):
        import winreg

        logger.info("HID Discovery: Scanning registry...")

        class_path = f"SYSTEM\\CurrentControlSet\\Control\\DeviceClasses\\{HID_GUID}"
        found_devices = []
        candidate_paths = []
        seen_candidates = set()

        try:
            h_key = winreg.OpenKey(
                winreg.HKEY_LOCAL_MACHINE,
                class_path,
                0,
                winreg.KEY_READ | winreg.KEY_WOW64_64KEY,
            )

            i = 0
            while True:
                try:
                    device_instance_key = winreg.EnumKey(h_key, i)
                except OSError:
                    break

                i += 1
                upper_key = device_instance_key.upper()
                # Exclude non-headset SteelSeries devices (keyboards PID 16xx, mice PID 18xx, accessories)
                if "VID_1038" in upper_key and not ("PID_22" in upper_key or "PID_12" in upper_key):
                    continue
                if not any(marker in upper_key for marker in DEVICE_MARKERS):
                    continue

                found_devices.append(device_instance_key)
                logger.info("HID Discovery: Found device: %s", device_instance_key)

                # Newer registries already carry ColXX in the top-level key.
                for path in self._build_candidate_paths(device_instance_key):
                    if path not in seen_candidates:
                        seen_candidates.add(path)
                        candidate_paths.append(path)

                # Older layouts can still expose additional endpoint refs.
                try:
                    dev_h = winreg.OpenKey(h_key, device_instance_key)
                    j = 0
                    while True:
                        try:
                            ref_name = winreg.EnumKey(dev_h, j)
                        except OSError:
                            break

                        j += 1
                        logger.debug("HID Discovery:   Endpoint: %s", ref_name)
                        for path in self._build_candidate_paths(device_instance_key, ref_name):
                            if path not in seen_candidates:
                                seen_candidates.add(path)
                                candidate_paths.append(path)
                    winreg.CloseKey(dev_h)
                except Exception as e:
                    logger.debug("HID Discovery: Error opening device key: %s", e)

            winreg.CloseKey(h_key)

            if not found_devices:
                logger.warning("HID Discovery: No HyperX/HP devices found in registry")
                logger.info("HID Discovery: Checked path: %s", class_path)
                return None

            if not candidate_paths:
                logger.warning("HID Discovery: Found %d device(s) but no candidate paths", len(found_devices))
                return None

            best_path = None
            best_score = -1

            for candidate in sorted(candidate_paths, key=self._candidate_priority):
                read_ok, read_err = self._can_open(candidate, GENERIC_READ)
                write_ok, write_err = self._can_open(candidate, GENERIC_WRITE)

                if not read_ok and not write_ok:
                    logger.debug(
                        "HID Discovery: Candidate unusable: %s (read err=%s, write err=%s)",
                        candidate,
                        read_err,
                        write_err,
                    )
                    continue

                score = 2 if (read_ok and write_ok) else (1 if read_ok else 0)
                logger.info(
                    "HID Discovery: Candidate OK: %s (read=%s write=%s)",
                    candidate,
                    read_ok,
                    write_ok,
                )

                if score > best_score:
                    best_score = score
                    best_path = candidate

                # Col05 with read+write is the known-good path for Cloud III.
                if score == 2 and "COL05" in candidate.upper():
                    return candidate

                # MI_03 with read+write is the known-good path for SteelSeries headsets (e.g. Arctis Nova 7).
                if score == 2 and "VID_1038" in candidate.upper() and "MI_03" in candidate.upper():
                    return candidate

            if best_path:
                upper_best = best_path.upper()
                if "VID_1038" in upper_best and not ("PID_22" in upper_best or "PID_12" in upper_best):
                    logger.warning("HID Discovery: Rejected non-headset SteelSeries candidate: %s", best_path)
                    return None
                logger.info("HID Discovery: Selected fallback path: %s", best_path)
                return best_path

            logger.warning("HID Discovery: Found %d device(s) but all candidates failed open checks", len(found_devices))
            return None

        except FileNotFoundError:
            logger.error("HID Registry path not found: %s", class_path)
            return None
        except PermissionError as e:
            logger.error("HID Registry permission error: %s", e)
            return None
        except Exception as e:
            logger.error("HID Registry scan failed: %s", e)
            return None

    def start(self):
        if self._running:
            return
        if hid is None:
            logger.warning("Headset HID sync not started: hid.dll is unavailable")
            return
        self._running = True

        self.device_path = self.find_device_path()
        with self._device_path_lock:
            dp = self.device_path
        if dp:
            is_ss = "VID_1038" in dp.upper()
            model = "SteelSeries Headset" if is_ss else "HyperX Cloud III"
            logger.info("HID Discovery: Found %s at %s", model, dp)

        self.thread = threading.Thread(target=self._listen_loop, daemon=True)
        self.thread.start()

        self._writer_thread = threading.Thread(
            target=self._write_loop, daemon=True, name="HID-Writer"
        )
        self._writer_thread.start()

        self._battery_thread = threading.Thread(target=self._battery_poll_loop, daemon=True,
                         name="HID-Battery")
        self._battery_thread.start()

    # A powered-off / out-of-range headset simply stops answering battery
    # queries (the wireless dongle stays enumerated), so staleness is the
    # only reliable "is it there" signal.
    BATTERY_STALE_AFTER = 150.0      # ~2.5 missed 60s polls

    def current_battery(self):
        """Battery %, or None when the headset hasn't answered recently, so
        the UI can hide the indicator entirely instead of showing a stale
        number for a headset that is switched off."""
        with self._device_path_lock:
            dp = self.device_path
        if self.battery_percent is None or not dp:
            return None
        if (time() - self._battery_ts) > self.BATTERY_STALE_AFTER:
            if self.battery_percent is not None:
                is_ss = "VID_1038" in dp.upper()
                model = "SteelSeries" if is_ss else "Cloud III"
                logger.info("%s battery: no reply for %.0fs — headset appears off, hiding indicator",
                            model, self.BATTERY_STALE_AFTER)
                self.battery_percent = None
                self.battery_charging = False
            return None
        return self.battery_percent

    def current_battery_charging(self):
        """True while a reported (non-stale) headset battery is charging."""
        return self.current_battery() is not None and bool(self.battery_charging)

    def query_battery(self):
        """Ask the headset for its battery level.

        Protocol confirmed by capture: sending '0c 02 03 01 00 06' makes the
        device answer '0c 02 03 01 00 06 <pct> <flag>' on the normal input
        stream, which _listen_loop parses. Unlike _do_hardware_mute this does
        NOT park the read handle - the device accepts the write on a separate
        handle while a reader is attached, so the mute button keeps working.
        """
        with self._device_path_lock:
            dp = self.device_path
        if not dp:
            return False

        handle = CreateFileW(dp, GENERIC_READ | GENERIC_WRITE,
                             SHARE_READ_WRITE, None, OPEN_EXISTING, 0, None)
        if handle == INVALID_HANDLE_VALUE:
            handle = CreateFileW(dp, GENERIC_WRITE,
                                 SHARE_READ_WRITE, None, OPEN_EXISTING, 0, None)
        if handle == INVALID_HANDLE_VALUE:
            err = ctypes.get_last_error()
            logger.debug("HID Battery: cannot open write handle, err=%s", err)
            if err in (2, 3, 6, 55, 1167):
                with self._device_path_lock:
                    self.device_path = None
            return False

        try:
            if "VID_1038" in dp.upper():
                buf_size = 65
                report = bytearray(buf_size)
                report[0:2] = bytes((0x00, 0xB0))
            else:
                buf_size = 64
                report = bytearray(buf_size)
                report[0:6] = bytes((0x0C, 0x02, 0x03, 0x01, 0x00, 0x06))
                
            written = wintypes.DWORD(0)
            if WriteFile(handle, bytes(report), buf_size, ctypes.byref(written), None):
                return True
            out_buf = (ctypes.c_ubyte * buf_size)()
            for i in range(buf_size):
                out_buf[i] = report[i]
            return bool(HidD_SetOutputReport(handle, ctypes.byref(out_buf), buf_size))
        except Exception as e:
            logger.debug("HID Battery query failed: %s", e)
            return False
        finally:
            CloseHandle(handle)

    def _battery_poll_loop(self):
        """Battery is answer-on-request only; nothing is broadcast unprompted."""
        sleep(5)  # let the read handle settle first
        while self._running:
            try:
                self.query_battery()
            except Exception as e:
                logger.debug("Battery poll error: %s", e)
            for _ in range(15):          # ~15s, but exit promptly on stop()
                if not self._running:
                    return
                sleep(1)

    def stop(self):
        self._running = False
        with self._write_cv:
            self._pending_write = None
            self._write_cv.notify_all()
        with self._lock:
            if self._handle and self._handle != INVALID_HANDLE_VALUE:
                CloseHandle(self._handle)
                self._handle = None
        # Join background threads so shutdown is prompt and clean.
        for t in (self.thread, self._writer_thread, self._battery_thread):
            if t and t is not threading.current_thread() and t.is_alive():
                t.join(timeout=2.0)

    def set_hardware_mute(self, is_muted):
        """Request a hardware mute change (coalesced to the newest request)."""
        with self._write_cv:
            self._pending_write = (is_muted, time())
            self._write_cv.notify()

    def _write_loop(self):
        """Apply the latest pending HID write without spawning a thread per call."""
        while self._running:
            with self._write_cv:
                while self._running and self._pending_write is None:
                    self._write_cv.wait(timeout=0.5)
                if not self._running:
                    return
                request = self._pending_write
                self._pending_write = None
            if request is None:
                continue
            try:
                self._do_hardware_mute(*request)
            except Exception as e:
                logger.debug("HID write worker error: %s", e)

    def _do_hardware_mute(self, is_muted, issued_at=None):
        """
        Write mute command to headset.
        Strategy: Use a completely separate handle for writing.
        """
        if issued_at is None:
            issued_at = time()

        # Try to find device path if not available
        if not self.device_path:
            self.device_path = self.find_device_path()

        if not self.device_path:
            logger.warning("HID Sync: Could not find Cloud III device in registry")
            return False

        # SteelSeries headsets (VID_1038, e.g. Arctis Nova 7) use a mechanical latching
        # mute button on the earcup and do not accept HyperX Cloud III HID mute output reports.
        with self._device_path_lock:
            dp = self.device_path
        if dp and "VID_1038" in dp.upper():
            logger.debug("HID Sync: Skipping hardware mute write on SteelSeries headset (mechanical mute switch)")
            return False

        if not dp:
            logger.warning("HID Sync: Could not find Cloud III device in registry")
            return False

        logger.debug("HID Sync: Opening write handle to %s", dp)

        # Temporarily park the read handle so firmware sees a clean writer.
        # Some HID stacks accept writes only when no active blocking reader is attached.
        with self._lock:
            if self._handle and self._handle != INVALID_HANDLE_VALUE:
                try:
                    CloseHandle(self._handle)
                except Exception:
                    pass
                self._handle = None
                # Mark the upcoming reopen as ours, so the listener does not
                # start a 2s settle blackout that swallows real button presses.
                self._write_reopen = True

        # Try multiple open modes from permissive to strict.
        # If the device expects exclusive control for output reports,
        # one of the strict modes should succeed.
        open_modes = (
            (GENERIC_READ | GENERIC_WRITE, SHARE_READ_WRITE, "rw-shared"),
            (GENERIC_WRITE, 0, "w-exclusive"),
            (GENERIC_READ | GENERIC_WRITE, 0, "rw-exclusive"),
        )

        write_handle = INVALID_HANDLE_VALUE
        open_mode_used = None
        for desired_access, share_mode, mode_name in open_modes:
            handle = CreateFileW(
                dp,
                desired_access,
                share_mode,
                None,
                OPEN_EXISTING,
                0,
                None,
            )
            if handle != INVALID_HANDLE_VALUE:
                write_handle = handle
                open_mode_used = mode_name
                break
            logger.debug(
                "HID Sync: Open mode %s failed, err=%s",
                mode_name,
                ctypes.get_last_error(),
            )

        if write_handle == INVALID_HANDLE_VALUE:
            err = ctypes.get_last_error()
            logger.warning("HID Sync: Cannot open write handle in any mode, err: %s", err)
            # Force re-discovery next time if path became stale.
            with self._device_path_lock:
                self.device_path = None
            return False

        logger.debug("HID Sync: Write handle opened successfully (%s)", open_mode_used)

        try:
            # Guard against stale host writes arriving after a newer physical button event.
            with self._lock:
                latest_hw_state = self._last_state
                latest_hw_ts = self._last_hw_ts
            if (
                latest_hw_state is not None
                and latest_hw_ts > issued_at
                and latest_hw_state != is_muted
            ):
                logger.info(
                    "HID Sync: Skipping stale write mute=%s (newer hardware state=%s)",
                    is_muted,
                    latest_hw_state,
                )
                return False

            # Update current knowledge of state BEFORE we start the long pulsatile write loop.
            # This ensures that any incoming HID reports (the "echo" from the headset)
            # are correctly identified as flutter/known-state and ignored by the debounce.
            with self._lock:
                # If we ALREADY think the hardware is in the desired state,
                # skip the long write cycle entirely to avoid firmware overwhelm/loops.
                if self._last_state == is_muted:
                    logger.debug(f"HID Sync: Hardware already in state {is_muted}, skipping redundant write")
                    return True

                if self._last_hw_ts <= issued_at:
                    self._last_state = is_muted
                    self._last_write_ts = time()

            logger.info(f"HID Sync: [HOST-WRITE] Sending mute={is_muted} to headset profile...")
            state_byte = 0x01 if is_muted else 0x00
            write_success = 0
            output_success = 0

            # Profile Latching Logic:
            # If we already have a latched index, try it first.
            profiles_to_try = self._output_profiles
            if self._latched_profile_index is not None:
                idx = self._latched_profile_index
                profiles_to_try = [self._output_profiles[idx]] + [p for i, p in enumerate(self._output_profiles) if i != idx]

            for idx_in_subset, (report_id, b3, b4) in enumerate(profiles_to_try):
                report = bytearray(64)
                report[0] = report_id
                report[1] = 0x02
                report[2] = 0x03
                report[3] = b3
                report[4] = b4
                report[5] = state_byte

                # Send exactly one pulse per profile (WriteFile path)
                bytes_written = wintypes.DWORD(0)
                if WriteFile(write_handle, bytes(report), 64, ctypes.byref(bytes_written), None):
                    write_success = 1
                else:
                    # Try HidD_SetOutputReport only if WriteFile failed
                    out_buf = (ctypes.c_ubyte * 64)()
                    for idx_buf in range(6): out_buf[idx_buf] = report[idx_buf]
                    if HidD_SetOutputReport(write_handle, ctypes.byref(out_buf), 64):
                        output_success = 1

                if (write_success + output_success) > 0:
                    # LATCH SUCCESS: If this was a new discovery, save it.
                    if self._latched_profile_index is None:
                        # Find the actual original index
                        for orig_idx, p in enumerate(self._output_profiles):
                            if p == (report_id, b3, b4):
                                self._latched_profile_index = orig_idx
                                logger.info("HID Sync: Profile latched to index %s (RID=%02X)", orig_idx, report_id)
                                break
                    # STOP: Don't send to other profiles. Sending to multiple (e.g. 0x0D and 0x0C)
                    # can trigger a "double-tap" toggle in firmware, starting a loop.
                    break

            if (write_success + output_success) > 0:
                return True
            else:
                logger.warning("HID Sync: All write methods failed")
                return False

        except Exception as e:
            logger.error("HID Sync Error: %s", e)
            return False
        finally:
            CloseHandle(write_handle)

    def _listen_loop(self):
        """Main read loop - independent from writes."""
        reconnect_delay = 1
        
        while self._running:
            if not self.device_path:
                with self._device_path_lock:
                    dp = self.device_path
                if not dp:
                    dp = self.find_device_path()
                    with self._device_path_lock:
                        self.device_path = dp
                if not dp:
                    sleep(5)
                    continue

            # Open read handle (separate from write handle)
            with self._lock:
                if not self._handle:
                    with self._device_path_lock:
                        dp = self.device_path
                if not self._handle and not dp:
                    # Nulled concurrently (device unplugged): rediscover next loop
                    self._handle = None
                elif not self._handle:
                    self._handle = CreateFileW(
                        dp,
                        GENERIC_READ,
                        SHARE_READ_WRITE,
                        None,
                        OPEN_EXISTING,
                        0,
                        None,
                    )

                    if self._handle != INVALID_HANDLE_VALUE:
                        self._handle_opened_ts = time()
                        if self._write_reopen:
                            # Reopen caused by our own write — NOT a fresh
                            # connection. A 2s blackout here silently swallows
                            # real button presses (which is why the headset
                            # button stopped working); the 400ms echo debounce
                            # below already filters our own write's echo.
                            self._write_reopen = False
                            logger.debug("Headset HID: Reopened after host write (no settle blackout)")
                        else:
                            is_ss = "VID_1038" in (dp or "").upper()
                            model = "SteelSeries Headset" if is_ss else "HyperX Cloud III"
                            logger.info("%s HID: Connected for reading", model)
                            # Initial Sync Settle: ignore the connection flurry
                            self._suppress_until = time() + 2.0
                            # Prompt initial battery status immediately
                            try:
                                self.query_battery()
                            except Exception:
                                pass
                        reconnect_delay = 1
                    else:
                        logger.debug("HID Discovery: Read handle open failed, err=%s", ctypes.get_last_error())
                        self._handle = None

            if not self._handle:
                sleep(reconnect_delay)
                reconnect_delay = min(reconnect_delay * 2, 30)
                continue

            # Blocking read
            try:
                buf_len = 1024
                read_buf = ctypes.create_string_buffer(buf_len)
                bytes_read = wintypes.DWORD(0)

                with self._lock:
                    handle = self._handle
                    
                success = ReadFile(handle, read_buf, buf_len, ctypes.byref(bytes_read), None)

                if not success:
                    err = ctypes.get_last_error()
                    logger.debug("HID Read failed, err=%s", err)
                    with self._lock:
                        if self._handle:
                            CloseHandle(self._handle)
                            self._handle = None
                    with self._device_path_lock:
                        self.device_path = None
                    sleep(1)
                    continue

                if bytes_read.value > 0:
                    data = bytes(read_buf.raw[:bytes_read.value])
                    # Trace every raw report: the battery-report format (type
                    # 0x01) is inferred, not documented, so this is how we
                    # confirm what the headset actually sends.
                    logger.debug("HID RAW: %s", data[:8].hex(" "))

                    with self._device_path_lock:
                        dp_now = self.device_path or ""
                    if "VID_1038" in dp_now.upper() and len(data) >= 4:
                        if data[0] == 0x00 and data[1] == 0xB0:
                            pid = pid_from_path(dp_now)
                            parsed = parse_steelseries_battery(data, pid)
                            if parsed and parsed[0] == "unsupported":
                                # Unknown report layout: show nothing rather than a wrong level.
                                if self._unsupported_pid_logged != pid:
                                    self._unsupported_pid_logged = pid
                                    logger.warning(
                                        "Battery format of this SteelSeries headset (PID 0x%04X) is not "
                                        "known yet, so the battery is hidden. Please report it: tray menu -> "
                                        "Report a Bug, 'Device support' form (raw=%s)",
                                        pid or 0, data[:8].hex(" "))
                                self.battery_percent = None
                                self.battery_charging = False
                            elif parsed and parsed[0] == "offline":
                                # Headset powered off or no signal from USB transceiver
                                if self.battery_percent is not None:
                                    logger.info("SteelSeries headset disconnected/turned off.")
                                    self.battery_percent = None
                                self.battery_charging = False
                                self._battery_ts = time()
                            elif parsed:
                                _kind, pct, charging = parsed
                                if self.battery_percent != pct or self.battery_charging != charging:
                                    logger.info("SteelSeries battery: %d%%%s (raw=%s)",
                                                pct, " (charging)" if charging else "", data[:8].hex(" "))
                                self.battery_percent = pct
                                self.battery_charging = charging
                                self._battery_ts = time()
                        continue

                    # Battery reply, confirmed by HID capture against NGENUITY:
                    #   query  0c 02 03 01 00 06
                    #   reply  0c 02 03 01 00 06 <pct> <flag>
                    # (0x33 = 51 matched the headset's real 51% reading)
                    if len(data) >= 7 and data[0] == 0x0C and data[1:6] == b'\x02\x03\x01\x00\x06':
                        pct = data[6]
                        if 0 <= pct <= 100:
                            if self.battery_percent != pct:
                                logger.info("Cloud III battery: %d%% (raw=%s)",
                                            pct, data[:8].hex(" "))
                            self.battery_percent = pct
                            self._battery_ts = time()
                        continue

                    # Profile Verification: Cloud III sends mute on 0d 02 03 ...
                    if len(data) >= 6 and data[0] == 0x0D and data[1:3] == b'\x02\x03':
                        # Byte 4 is the command/identity. 
                        # 0x05 = Mute Status (Confirmed for Cloud III)
                        # 0x01 = Alternate or Battery/Other info
                        report_type = data[4]
                        report_val  = data[5]

                        # Only process as a Mute Event if:
                        # 1) It's a known mute-status report type
                        # 2) AND the value is a clean boolean (0x00 or 0x01)
                        # This ignores battery reports (like 0x01 0x30 for 48%)
                        #
                        # 0x03 observed on Cloud III Wireless (VID_03F0/PID_06BE):
                        # raw "0d 02 03 00 03 01" = muted. It matches the shape
                        # this class already WRITES for mute (report[4]=0x03),
                        # while the read path only accepted 0x05 — so physical
                        # button presses were silently discarded on this device.
                        if report_type in (0x05, 0x03) and report_val in (0x00, 0x01):
                            is_muted = (report_val == 0x01)
                        else:
                            # Skip this report - boom-plug or other noise
                            continue

                        now = time()
                        
                        # 0. Baseline Initialization: If this is the VERY FIRST report, 
                        # capture it as the current state but DO NOT update the timestamp 
                        # so DisplayManager doesn't see it as an 'event'.
                        if self._last_state is None:
                            self._last_state = is_muted
                            # The headset only reports on CHANGE, so if the very
                            # first report lands well after we connected it is a
                            # deliberate button press, not connection chatter.
                            # Swallowing it entirely is why the first press after
                            # startup appeared to do nothing.
                            if (now - self._handle_opened_ts) > 3.0:
                                self._last_hw_ts = now
                                logger.info(
                                    "Cloud III HID: First report is a real button press "
                                    "(muted=%s) — baseline set AND applied", is_muted)
                            else:
                                logger.info(
                                    "Cloud III HID: Established baseline hardware state muted=%s", is_muted)
                            continue

                        if is_muted != self._last_state:
                            # 1. Initial Sync Settle: Ignore reports during startup/connection flurry
                            if now < self._suppress_until:
                                logger.debug("HID Debounce: Ignoring initial connection chatter -> Muted=%s", is_muted)
                                # Still update the state baseline so we don't 'jump' later
                                self._last_state = is_muted
                                continue

                            # 2. Flutter Debounce: Ignore consecutive HW reports within 150ms
                            if (now - self._last_hw_ts) < 0.15:
                                logger.debug("HID Debounce: Ignoring hardware flutter (150ms) -> Muted=%s", is_muted)
                                continue

                            # 3. Echo Debounce: Ignore reports that closely follow a host command (400ms)
                            if (now - self._last_write_ts) < 0.4:
                                logger.debug("HID Debounce: Ignoring command echo (400ms) -> Muted=%s", is_muted)
                                continue

                            # Update trackers - DisplayManager's RPC loop will pick this up
                            # and handle the master sync (OLED + Discord + System Mic).
                            self._last_state = is_muted
                            self._last_hw_ts = now
                            logger.info("Cloud III Hardware/Button Report: Muted=%s (raw=%s)", is_muted, data[:6].hex())

            except Exception as e:
                logger.debug("HID Listen error: %s", e)
                with self._lock:
                    if self._handle:
                        CloseHandle(self._handle)
                        self._handle = None
                sleep(1)
