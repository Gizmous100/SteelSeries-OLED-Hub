import logging
import os
import atexit
import sys
from threading import Thread

from PIL import Image
from pystray import MenuItem as Item, Icon, Menu

from src.image_utils import fetch_content_path
from src.utils import fetch_app_data_path, set_startup, is_startup_enabled, cached_is_startup_enabled
from src.debug_utils import toggle_debug_logging, is_debug_enabled
from src.updater import is_update_available, start_update_process
from src import ProfileBackup

logger = logging.getLogger("Systray")
systray_thread = None


def exit_app(icon):
    import time
    from threading import Thread
    
    logger.info("Exit triggered - starting shutdown sequence")
    
    my_pid = os.getpid()
    lock_file_path = os.path.join(os.path.expandvars(r"%APPDATA%\SteelSeries OLED Hub"), ".lock")
    
    # Start a fail-safe "bomb" thread that forces exit after 2.5 seconds
    def force_exit_bomb():
        time.sleep(2.5)
        logger.warning("Shutdown timeout reached! Forcing os._exit(0)")
        # Final attempt at lock removal — only if we still own it
        if os.path.exists(lock_file_path):
            try:
                with open(lock_file_path, "r") as f:
                    owner = f.read().strip()
                if owner == str(my_pid):
                    os.unlink(lock_file_path)
            except Exception:
                pass
        os._exit(0)
    
    Thread(target=force_exit_bomb, daemon=True, name="Exit-Bomb").start()

    # Gracefully shutdown the display manager to manually release raw hooks
    # Do this BEFORE stopping the icon to avoid pystray blocking us
    if hasattr(icon, 'manager'):
        try:
            logger.debug("Shutting down DisplayManager (fast unhook)...")
            icon.manager.shutdown()
        except Exception as e:
            logger.error(f"Error during manager shutdown: {e}")

    try:
        logger.debug("Stopping tray icon...")
        icon.stop()
    except Exception as e:
        logger.error(f"Error stopping icon: {e}")

    # Remove lock file on exit — only when this process owns it
    if os.path.exists(lock_file_path):
        try:
            with open(lock_file_path, "r") as f:
                owner = f.read().strip()
            if owner == str(my_pid):
                os.unlink(lock_file_path)
        except Exception:
            pass

    logger.info("Disabled systray")
    logger.info("Shutdown sequence finished")
    # Hard exit immediately as last resort
    os._exit(0)


def _refresh_menu(icon):
    """Rebuild the tray menu from the tray thread and remember the state it shows,
    so DisplayManager.update_preferences() (hot reload, other threads) does not
    rebuild it again while the user may have it open."""
    manager = getattr(icon, "manager", None)
    if manager is not None and hasattr(manager, "_tray_menu_snapshot"):
        try:
            manager._tray_menu_state = manager._tray_menu_snapshot()
        except Exception:
            pass
    icon.update_menu()


def toggle_enabled(icon):
    icon.manager.enabled = not icon.manager.enabled
    _refresh_menu(icon)


def _auto_switch_enabled(icon) -> bool:
    return bool(icon.manager.user_preferences.preferences.get("auto_hw_monitor_game"))


def toggle_clock(icon):
    if not icon.manager.user_preferences.valid:
        return

    # Clock and Always Show System Stats exclude each other unless Auto-switch is on
    # (then the stats cover games and the clock everything else).
    was_on = icon.manager.display_clock
    if not was_on:
        if not _auto_switch_enabled(icon):
            icon.manager.display_hw_monitor = False
            icon.manager.user_preferences.preferences["display_hw_monitor"] = False
        icon.manager._calculator_active = False  # Also disable calculator
    
    icon.manager.display_clock = not was_on
    icon.manager.user_preferences.preferences["display_timer"] = icon.manager.display_clock
    icon.manager.user_preferences.save_preferences()
    _refresh_menu(icon)


def toggle_player(icon):
    if not icon.manager.user_preferences.valid:
        return

    icon.manager.display_player = not icon.manager.display_player
    icon.manager.user_preferences.preferences["display_player"] = icon.manager.display_player
    icon.manager.user_preferences.save_preferences()
    _refresh_menu(icon)


def open_config(icon):
    config_path = icon.manager.user_preferences.config_path
    if not os.path.exists(config_path):
        logger.info("Config file not found, creating with defaults: %s", config_path)
        icon.manager.user_preferences.save_preferences()
    os.startfile(config_path)


def toggle_hw_monitor(icon):
    if not icon.manager.user_preferences.valid:
        return

    # Enabling Always Show System Stats turns the clock off unless Auto-switch is on
    was_on = icon.manager.display_hw_monitor
    if not was_on:
        if not _auto_switch_enabled(icon):
            icon.manager.display_clock = False
            icon.manager.user_preferences.preferences["display_timer"] = False
        icon.manager._calculator_active = False  # Also disable calculator
    elif not icon.manager._calculator_active:
        # Turning the monitor off restores the clock; otherwise the OLED stayed
        # frozen on the last hardware frame when no media was playing.
        icon.manager.display_clock = True
        icon.manager.user_preferences.preferences["display_timer"] = True

    icon.manager.display_hw_monitor = not was_on
    icon.manager.user_preferences.preferences["display_hw_monitor"] = icon.manager.display_hw_monitor
    icon.manager.user_preferences.save_preferences()
    icon.manager.update_preferences()
    _refresh_menu(icon)

def toggle_calculator(icon):
    if not icon.manager.user_preferences.valid:
        return

    # The calculator already takes priority over the clock and System Stats in the
    # render loop, so the clock / stats settings are left untouched. Saving them as
    # off here left the clock disabled for good when the calculator was closed with
    # Esc or the keyboard shortcut (only this tray toggle restored it).
    activating = not icon.manager._calculator_active
    if activating:
        icon.manager.calculator.clear()
    icon.manager._calculator_active = activating
    _refresh_menu(icon)

def toggle_fps(icon):
    if not icon.manager.user_preferences.valid:
        return
    current = icon.manager.user_preferences.preferences.get("show_game_fps", False)
    icon.manager.user_preferences.preferences["show_game_fps"] = not current
    icon.manager.user_preferences.save_preferences()
    icon.manager.update_preferences()
    _refresh_menu(icon)



def set_clock_style(icon, style):
    if not icon.manager.user_preferences.valid:
        return
    
    icon.manager.user_preferences.preferences["clock_style"] = style
    icon.manager.user_preferences.save_preferences()
    icon.manager.update_preferences()
    _refresh_menu(icon)

def set_player_style(icon, style):
    if not icon.manager.user_preferences.valid:
        return
    
    icon.manager.user_preferences.preferences["player_style"] = style
    icon.manager.user_preferences.save_preferences()
    icon.manager.update_preferences()
    _refresh_menu(icon)


def open_install_folder(icon):
    path_to_open = os.getcwd()
    if getattr(sys, 'frozen', False):
        path_to_open = os.path.dirname(sys.executable)
    elif __file__:
        path_to_open = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    os.startfile(path_to_open)

def toggle_startup(icon):
    current_state = is_startup_enabled()
    set_startup(not current_state)  # set_startup invalidates the cache itself
    # No need to save to UserPreferences as this is a registry state, but we could sync them if we wanted.
    # The checkmark will query the registry freshly.
    pass # Menu update happens automatically? No, pystray dynamic menu needs a callback or reload
    # Pystray menus are often static unless updated.
    # But usage of checked=lambda calls the function every time the menu is shown.
    pass
    
def self_update_logic():
    import ctypes
    MB_OK = 0x00
    MB_YESNO = 0x04
    MB_ICONINFO = 0x40
    MB_ICONQUESTION = 0x20
    IDYES = 6
    
    available, latest = is_update_available()
    if available:
        result = ctypes.windll.user32.MessageBoxW(
            0,
            f"A new version is available: v{latest}\n\n"
            "The app will download the update, close, and restart automatically.\n\n"
            "Update now?",
            "SteelSeries OLED & RGB Hub - Update Available",
            MB_YESNO | MB_ICONQUESTION
        )
        if result == IDYES:
            start_update_process()
    else:
        ctypes.windll.user32.MessageBoxW(
            0,
            "You're running the latest version! ✓",
            "SteelSeries OLED & RGB Hub - Up to Date",
            MB_OK | MB_ICONINFO
        )

def toggle_debug(icon):
    enable = not is_debug_enabled()
    toggle_debug_logging(enable)
    
    # Save to preferences
    if hasattr(icon, "manager"):
        icon.manager.user_preferences.preferences["debug_enabled"] = enable
        icon.manager.user_preferences.save_preferences()
    
    _refresh_menu(icon)

def get_update_label(item):
    if not hasattr(get_update_label, "_cached_label"):
        get_update_label._cached_label = "✨ Check updates"
    return get_update_label._cached_label

# ============ Profile Backup Functions ============

def do_bug_report(display_manager):
    """Tray 'Report a Bug': save a ZIP with the logs and the (redacted) settings."""
    import ctypes
    import subprocess
    import webbrowser
    from src.bug_report import ISSUES_URL, create_bug_report

    MB_OK, MB_YESNO, MB_ICONINFO, MB_ICONERROR, IDYES = 0x00, 0x04, 0x40, 0x10, 6
    try:
        path = create_bug_report(dict(display_manager.user_preferences.preferences), display_manager)
    except Exception as e:
        logger.error("Bug report failed: %s", e)
        ctypes.windll.user32.MessageBoxW(0, f"Could not create the bug report:\n{e}",
                                         "SteelSeries OLED & RGB Hub - Report a Bug", MB_OK | MB_ICONERROR)
        return
    logger.info("Bug report saved: %s", path)
    try:
        subprocess.Popen(["explorer", "/select,", path])
    except Exception:
        pass
    answer = ctypes.windll.user32.MessageBoxW(
        0,
        "A bug report was saved:\n"
        f"{path}\n\n"
        "It contains the app logs and your settings. Passwords, tokens, your user name, "
        "PC name and weather city were removed, but please look through it before attaching it.\n\n"
        "Open the GitHub issue page now?",
        "SteelSeries OLED & RGB Hub - Report a Bug",
        MB_YESNO | MB_ICONINFO,
    )
    if answer == IDYES:
        webbrowser.open(ISSUES_URL)


def do_backup_profiles(icon):
    """Backup SteelSeries profiles."""
    result = ProfileBackup.backup_profiles()
    if result:
        logger.info(f"Backup successful: {result}")
    else:
        logger.error("Backup failed!")

def do_restore_profiles(icon, backup_path):
    """
    Restore SteelSeries profiles from backup.
    SAFE VERSION: Requires user to manually close GG first.
    """
    import time
    import ctypes
    logger.info(f"do_restore_profiles called with path: {backup_path}")
    from src.utils import is_process_running
    
    # MessageBox constants
    MB_OK = 0x00
    MB_OKCANCEL = 0x01
    MB_YESNO = 0x04
    MB_ICONWARNING = 0x30
    MB_ICONERROR = 0x10
    MB_ICONINFO = 0x40
    IDOK = 1
    IDCANCEL = 2
    IDYES = 6
    IDNO = 7
    
    gg_processes = ["SteelSeriesGG.exe", "SteelSeriesGGClient.exe", "SteelSeriesGGEZ.exe", "SteelSeriesEngine3.exe", 
                    "SteelSeriesEngine.exe", "SteelSeriesPrism.exe", "SteelSeriesSonar.exe"]
    
    # Step 1: Check if GG is running - if so, ask user to close it
    if is_process_running(gg_processes):
        result = ctypes.windll.user32.MessageBoxW(
            0,
            "SteelSeries GG must be COMPLETELY closed before restoring.\n\n"
            "Please:\n"
            "1. Right-click SteelSeries GG in system tray\n"
            "2. Click 'Quit SteelSeries GG'\n"
            "3. Wait a few seconds\n"
            "4. Try restore again\n\n"
            "Click OK after you've closed SteelSeries GG.",
            "Close SteelSeries GG First",
            MB_OKCANCEL | MB_ICONWARNING
        )
        if result != IDOK:
            logger.info("User cancelled restore")
            return
        
        # Check again after user says OK
        time.sleep(2)
        if is_process_running(gg_processes):
            ctypes.windll.user32.MessageBoxW(
                0,
                "SteelSeries GG is still running!\n\n"
                "Make sure to quit it completely from the system tray.\n"
                "Restore cancelled.",
                "Still Running",
                MB_OK | MB_ICONERROR
            )
            logger.error("GG still running after user prompt, aborting restore")
            return
    
    # Step 2: Confirm restore
    result = ctypes.windll.user32.MessageBoxW(
        0,
        f"Ready to restore from:\n{backup_path}\n\n"
        "A safety backup of your current settings will be created first.\n\n"
        "Proceed with restore?",
        "Confirm Restore",
        MB_YESNO | MB_ICONWARNING
    )
    if result != IDYES:
        logger.info("User cancelled restore confirmation")
        return
    
    # Step 3: Perform the restore
    if ProfileBackup.restore_profiles(backup_path):
        logger.info("Restore complete!")
        ctypes.windll.user32.MessageBoxW(
            0,
            "Restore complete!\n\n"
            "You can now start SteelSeries GG.\n"
            "(It will NOT auto-start to ensure clean database load)",
            "Restore Successful",
            MB_OK | MB_ICONINFO
        )
    else:
        logger.error("Restore failed!")
        ctypes.windll.user32.MessageBoxW(
            0,
            "Restore failed!\n\n"
            "Check the logs for details.\n"
            "Your original settings were backed up before the attempt.",
            "Restore Failed",
            MB_OK | MB_ICONERROR
        )

def do_vacuum_databases(icon):
    """Compact SteelSeries databases."""
    from src.utils import is_process_running
    if is_process_running(["SteelSeriesGG.exe", "SteelSeriesEngine3.exe"]):
        logger.error("Close SteelSeries GG before compacting!")
        return
    
    try:
        before, after = ProfileBackup.vacuum_databases()
        saved = before - after
        logger.info(f"Compacted databases: {before:.1f}MB -> {after:.1f}MB (saved {saved:.1f}MB)")
    except Exception as e:
        logger.error(f"Failed to compact databases: {e}")

import time

def build_restore_menu():
    """Build dynamic restore submenu with available backups. Cached for 1s to prevent log spam."""
    if not hasattr(build_restore_menu, "_cache"):
        build_restore_menu._cache = (0, [])
    
    now = time.time()
    last_time, last_items = build_restore_menu._cache
    
    if now - last_time < 1.0:
        return last_items

    logger.debug("Building restore menu...")
    backups = ProfileBackup.list_backups()
    logger.debug(f"Found {len(backups)} backups")
    if not backups:
        items = [Item("No backups available", None, enabled=False)]
        build_restore_menu._cache = (now, items)
        return items
    
    items = []
    for name, path, count, mtime in backups[:10]:  # Limit to 10
        # Make label prettier
        display_name = name
        if name.startswith("pre_restore_"):
            display_name = "🛡️ Safety: " + name.replace("pre_restore_", "")
        
        label = f"{display_name} ({count} files)"
        
        # Create a closure to capture path correctly
        def make_restore_action(backup_path):
            def action(icon, item):
                logger.info(f"Restore action triggered for: {backup_path}")
                from threading import Thread
                Thread(target=do_restore_profiles, args=(icon, backup_path), daemon=True).start()
            return action
            
        items.append(Item(label, make_restore_action(path)))
    
    build_restore_menu._cache = (now, items)
    return items

def run_systray_async(display_manager):
    global systray_thread
    if systray_thread:
        return

    menu = (
        Item(
            "Enable SteelSeries OLED & RGB Hub",
            toggle_enabled,
            checked=lambda item: display_manager.enabled,
        ),
        Item(
            "Clock",
            Menu(
                Item(
                    "Show Clock",
                    toggle_clock,
                    checked=lambda item: display_manager.display_clock,
                ),
                Menu.SEPARATOR,
                Item(
                    "Standard",
                    lambda icon, item: set_clock_style(icon, "Standard"),
                    radio=True,
                    checked=lambda item: display_manager.user_preferences.get_preference("clock_style") == "Standard"
                ),
                Item(
                    "Big Timer",
                    lambda icon, item: set_clock_style(icon, "Big Timer"),
                    radio=True,
                    checked=lambda item: display_manager.user_preferences.get_preference("clock_style") == "Big Timer"
                ),
                Item(
                    "Date Focused",
                    lambda icon, item: set_clock_style(icon, "Date Focused"),
                    radio=True,
                    checked=lambda item: display_manager.user_preferences.get_preference("clock_style") == "Date Focused"
                ),
                Item(
                    "Analog",
                    lambda icon, item: set_clock_style(icon, "Analog"),
                    radio=True,
                    checked=lambda item: display_manager.user_preferences.get_preference("clock_style") == "Analog"
                ),
            ),
            enabled=lambda item: display_manager.enabled,
        ),
        Item(
            "Player",
            Menu(
                Item(
                    "Show Player",
                    toggle_player,
                    checked=lambda item: display_manager.display_player,
                ),
                Menu.SEPARATOR,
                Item(
                    "Standard",
                    lambda icon, item: set_player_style(icon, "Standard"),
                    radio=True,
                    checked=lambda item: display_manager.user_preferences.get_preference("player_style") == "Standard"
                ),
                Item(
                    "Compact",
                    lambda icon, item: set_player_style(icon, "Compact"),
                    radio=True,
                    checked=lambda item: display_manager.user_preferences.get_preference("player_style") == "Compact"
                ),
                Item(
                    "Centered",
                    lambda icon, item: set_player_style(icon, "Centered"),
                    radio=True,
                    checked=lambda item: display_manager.user_preferences.get_preference("player_style") == "Centered"
                ),
                Item(
                    "Ticker",
                    lambda icon, item: set_player_style(icon, "Ticker"),
                    radio=True,
                    checked=lambda item: display_manager.user_preferences.get_preference("player_style") == "Ticker"
                ),
                Item(
                    "Minimal",
                    lambda icon, item: set_player_style(icon, "Minimal"),
                    radio=True,
                    checked=lambda item: display_manager.user_preferences.get_preference("player_style") == "Minimal"
                ),
            ),
            enabled=lambda item: display_manager.enabled,
        ),
        Item(
            "Display HW Monitor",
            toggle_hw_monitor,
            checked=lambda item: display_manager.display_hw_monitor,
            enabled=lambda item: display_manager.enabled,
        ),
        Item(
            "Show Game FPS",
            toggle_fps,
            checked=lambda item: display_manager.user_preferences.preferences.get("show_game_fps", False),
            enabled=lambda item: display_manager.enabled,
        ),
        Item(
            "🖩 Calculator Mode",
            toggle_calculator,
            checked=lambda item: display_manager._calculator_active,
            enabled=lambda item: display_manager.enabled,
        ),
        Menu.SEPARATOR,
        Item(
            "Run at Startup",
            toggle_startup,
            checked=lambda item: cached_is_startup_enabled(),
        ),
        Item(
            "Enable Debug Logging",
            toggle_debug,
            checked=lambda item: display_manager.user_preferences.preferences.get("debug_enabled", False),
        ),
        Menu.SEPARATOR,
        Item(
            "⚙️ Settings...",
            lambda icon, item: __import__("src.SettingsWindow", fromlist=["open_settings"]).open_settings(
                display_manager.user_preferences, display_manager.update_preferences, display_manager
            )
        ),
        Item(
            get_update_label,
            lambda icon: __import__("threading").Thread(target=self_update_logic, daemon=True).start()
        ),
        Item(
            "💾 SteelSeries Profiles",
            Menu(
                Item(
                    "Backup Now",
                    lambda icon, item: Thread(target=do_backup_profiles, args=(icon,), daemon=True).start()
                ),
                Item(
                    "Restore...",
                    Menu(lambda: build_restore_menu())
                ),
                Menu.SEPARATOR,
                Item(
                    "Compact Databases",
                    lambda icon, item: Thread(target=do_vacuum_databases, args=(icon,), daemon=True).start()
                ),
            )
        ),
        Item(
            "🐞 Report a Bug...",
            lambda icon, item: Thread(target=do_bug_report, args=(display_manager,), daemon=True).start()
        ),
        Menu.SEPARATOR,
        Item("Exit", exit_app),
    )

    # Load tray icon: create a fallback if missing
    try:
        icon_path = fetch_content_path("assets/icons/icon.png")
        with Image.open(icon_path) as img:
            icon_image = img.copy()
    except Exception:
        # No icon.png: fall back to a plain 16x16 black square
        icon_image = Image.new("1", (16, 16), 0)

    from version import __version__
    icon = Icon("SteelSeries_OLED_Hub", icon_image, f"SteelSeries OLED & RGB Hub v{__version__} (by gizmous)", menu)
    icon.manager = display_manager
    display_manager.tray_icon = icon

    logger.info("Enabled systray")
    systray_thread = Thread(target=icon.run, daemon=True)
    systray_thread.start()

    atexit.register(lambda: exit_app(icon))
