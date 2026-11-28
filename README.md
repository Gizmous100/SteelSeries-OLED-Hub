# 🎹 SteelSeries OLED & RGB Hub

**The ultimate music, hardware, weather, headset battery, and RGB ambiance dashboard for your SteelSeries Keyboard & Peripherals.**

![Version](https://img.shields.io/badge/version-1.56-blue?style=for-the-badge)
![Author](https://img.shields.io/badge/author-gizmous-orange?style=for-the-badge)
![Vibe Coded](https://img.shields.io/badge/100%25-vibe_coded-blueviolet?style=for-the-badge)
![Inspired By](https://img.shields.io/badge/inspired_by-OLED_Customizer_(0z--zy)-lightgrey?style=for-the-badge)
![License](https://img.shields.io/badge/license-MIT-green?style=for-the-badge)
![Platform](https://img.shields.io/badge/platform-Windows-lightgrey?style=for-the-badge)

**SteelSeries OLED & RGB Hub** transforms your keyboard's 128×40 OLED screen and SteelSeries RGB peripherals into a unified, high-contrast information and lighting hub. Whether you're listening to Spotify or YouTube, watching Prime Video, tracking CPU/GPU temperatures and live FPS in-game, checking your wireless headset battery, or viewing local weather and multi-region Air Quality (`AQI`), SteelSeries OLED & RGB Hub delivers it with pixel-perfect clarity and zero flicker.

> [!NOTE]
> ### 💡 Inspiration, Project Heritage & 100% Vibe-Coded Edition
> **SteelSeries OLED & RGB Hub (`v1.56`)** is **heavily inspired by the original [OLED Customizer](https://github.com/0z-zy/OLED_Customizer) created by [0z-zy](https://github.com/0z-zy)** (and the foundational [SteelSeries-Spotify-Linker](https://github.com/Firewee/SteelSeries-Spotify-Linker) by **[Firewee](https://github.com/Firewee)**).  
> It is built on the original **Python (`v1.x`) edition** of OLED Customizer and **retains all of that edition's features** (Spotify & Windows SMTC media dashboard, CPU/GPU/RAM/FPS Ghost-Monitor, adaptive volume control, Discord RPC & global mic mute, OLED calculator, 4 clock themes, and SteelSeries profile backups), while being significantly expanded by **[gizmous](https://github.com/Gizmous100)** with brand-new wireless headset battery telemetry, live weather & multi-region global AQI, 9-language OLED localization, smart AFK power-saving with in-game suppression, 10-zone mouse RGB & profile sync, and anti-jitter adaptive rendering.  
> OLED Customizer itself has since moved on to a native Rust rewrite (`v2.0`) with its own new features (more clock faces and media player layouts, an audio spectrum visualizer, SignalRGB colour sync); those are a separate project and are not part of this edition.  
> ✨ **This application and all of its expansions were 100% vibe-coded in their entirety.**

---

## 📋 Table of Contents

- [🆕 Major New Features & Expansions (by gizmous)](#-major-new-features--expansions-by-gizmous)
  - [1. 🎧 Wireless Headset Battery & Native USB HID Telemetry](#1--wireless-headset-battery--native-usb-hid-telemetry)
  - [2. 🌦️ Live Weather & Multi-Region Air Quality Index (AQI)](#2-️-live-weather--multi-region-air-quality-index-aqi)
  - [3. 💤 Smart Idle / AFK Mode with In-Game Suppression](#3--smart-idle--afk-mode-with-in-game-suppression)
  - [4. 🎮 Automatic Hardware Monitor Switching in Games](#4--automatic-hardware-monitor-switching-in-games)
  - [5. 🌈 10-Zone Mouse RGB & SteelSeries GG Profile Sync](#5--10-zone-mouse-rgb--steelseries-gg-profile-sync)
  - [6. 📐 Adaptive Clock Layouts, Anti-Jitter Digits & 9-Language OLED](#6--adaptive-clock-layouts-anti-jitter-digits--9-language-oled)
  - [7. 🎬 Streaming & Video Playback Hysteresis (Prime Video / Netflix)](#7--streaming--video-playback-hysteresis-prime-video--netflix)
  - [8. 🛡️ Fault-Tolerant Architecture & Stability Hardening](#8-️-fault-tolerant-architecture--stability-hardening)
  - [9. 🎯 Real-Time Profile Switch Detection & OLED Overlay (Fixer)](#9--real-time-profile-switch-detection--oled-overlay-fixer)
  - [10. ⌨️ Keyboard Lock Keys Indicators (Caps / Num / Scroll Lock)](#10-️-keyboard-lock-keys-indicators-caps--num--scroll-lock)
- [📈 Version History (`v1.00` → `v1.56`)](#-version-history-v100--v156)
- [🚀 Complete Feature Overview](#-complete-feature-overview)
  - [🎵 Dynamic Media Dashboard](#-dynamic-media-dashboard)
  - [🌡️ Ghost-Monitor (Hardware Stats & FPS)](#️-ghost-monitor-hardware-stats--fps)
  - [🔊 Reimagined Volume Control & Discord Sync](#-reimagined-volume-control--discord-sync)
  - [🖩 Built-In OLED Calculator](#-built-in-oled-calculator)
  - [💾 SteelSeries Profile Backup & Database Compaction](#-steelseries-profile-backup--database-compaction)
- [⌨️ Global Hotkeys](#️-global-hotkeys)
- [🕰️ Clock Gallery](#-clock-gallery)
- [🛠️ Quick Setup & Building from Source](#️-quick-setup--building-from-source)
- [🎵 Spotify API Setup](#-spotify-api-setup)
- [🎙️ Discord RPC Setup](#️-discord-rpc-setup)
- [📦 Repository Structure](#-repository-structure)
- [📚 Acknowledgments & Credits](#-acknowledgments--credits)
- [⚖️ Trademark Disclaimer](#️-trademark-disclaimer)

---

## 🆕 Major New Features & Expansions (by gizmous)

Compared to the original OLED Customizer, **SteelSeries OLED & RGB Hub (`v1.56`)** introduces **5 major new functional modules (`+0.50`)** and **6 core architectural & UX upgrades (`+0.06`)**:

### 1. 🎧 Wireless Headset Battery & Native USB HID Telemetry
- **Direct USB HID Battery Readout**: Communicates directly with SteelSeries USB wireless transceivers via native Win32 HID reports (`[0x06, 0xb0]`) to read real-time battery levels for **SteelSeries Arctis Nova 7** (as well as compatible Cloud III / HyperX wireless headsets) without relying on heavy background services.
- **Supported SteelSeries Headsets**: **Arctis Nova 7** family (Nova 7, Nova 7 Gen 2, 7X / 7X v2, Diablo IV and WoW editions — tested on a Nova 7), plus **Arctis Nova 5 / 5X** and **Arctis 7+** (PC / PS5 / Xbox / Destiny), whose report layouts come from the open-source HeadsetControl project (untested on real hardware — reports welcome). For any other model the battery is hidden instead of showing a wrong level, and the log asks for a *Device support* report.
- **Vertical 4-Segment Battery Indicator**: Renders a crisp vertical 4-bar battery icon in the top-right corner of the clock display, with an optional numeric percentage (`0%`–`100%`) centered directly underneath.
- **Smart Power-Off & Range Detection**: Automatically detects when the wireless headset is powered off or out of range and hides the battery widget immediately so stale battery values are never displayed.
- **Charging Indicator & Low-Battery Warning**: A lightning bolt appears in the battery icon while the headset charges, and a short OLED notice warns when the battery drops to 15 % and again at 5 % (*Warn on OLED when Battery Is Low*, with a test button in Settings). Arctis Nova 7 variants that report the battery in 0–4 steps are scaled to a real percentage.

![Wireless Headset Battery OLED Preview](content/demos/demo_headset_battery.png)

### 2. 🌦️ Live Weather & Multi-Region Air Quality Index (`AQI`)
- **Zero-API-Key Weather Engine**: Powered by Open-Meteo Geocoding, Weather Forecast, and Air Quality APIs — simply type your city name in **Settings → Display → Weather Widget** and save.
- **Configurable Global / Regional AQI Standards**: Choose your preferred Air Quality Index area/scale in Settings (**AQI Region / Standard**):
  - **`Auto (By City)`**: Automatically selects the matching regional AQI standard based on the geocoded country and timezone of your chosen city.
  - **`Europe (EU - CAQI)`**: European Environment Agency Common Air Quality Index (`0–100+`).
  - **`USA / Americas (US - EPA)`**: United States EPA Air Quality Index (`0–500`).
  - **`Poland (PL - GIOS)`**: Polish Chief Inspectorate of Environmental Protection (GIOS) scale calculated from live `PM2.5`, `PM10`, `NO₂`, `O₃`, and `SO₂` concentrations (`0–100+`).
  - **`United Kingdom (UK - DAQI)`**: UK DEFRA Daily Air Quality Index (`1–10`).
  - **`China (CN - MEP)`**: Chinese Ministry of Ecology and Environment (`HJ 633-2012`, `0–500`).
  - **`India (IN - NAQI)`**: Indian CPCB National Air Quality Index (`0–500`).
  - **`Canada (CA - AQHI)`**: Canadian Air Quality Health Index (`1–10+`).
  - **`Australia (AU - NEPM)`**: Australian National Environment Protection Measure AQI (`0–100+%`).
- **Clock Screen Weather Mini-Widget**: Displays a custom pixel-art weather condition icon (clear sky, clouds, drizzle/rain, snow, thunderstorm), live temperature (`°C`), and **`AQI`** on the left side of the clock screen.
- **Switchable Mute / Deafen Icons in Weather Cloud Slot (`Show Mute / Deafen Icons on Clock (Replaces Weather Cloud)`)**: When enabled (`Show`), muting your microphone or deafening audio replaces only the top weather condition graphic (`y = 2..13`, clouds/sun) with pure **`mic_off` / `speaker_mute` icons** while keeping **`AQI` and temperature (`°C`)** visible underneath; when unmuted (or set to `Hide`), the normal weather cloud/sun graphic is displayed. Also includes a SteelSeries USB HID write guard so headsets with mechanical mute switches (**Arctis Nova 7**) are never sent unsupported output reports.
- **Full-Screen Weather Overlay (`F8`)**: Press the Weather hotkey (default **`F8`**) at any time—even inside fullscreen games—to summon a dedicated full-screen weather card showing your city name, weather description, temperature, and regional `AQI` (e.g., `EU AQI: 24`, `US AQI: 46`, `PL AQI: 28`) for a configurable duration (default: 5 seconds).

![Weather & Multi-Region AQI OLED Preview](content/demos/demo_weather_aqi.png)

![Show / Hide Mute & Deafen Icons on Clock (Replaces Weather Cloud)](content/demos/demo_clock_mute_icons.png)

### 3. 💤 Smart Idle / AFK Mode with In-Game Suppression
- **OLED Burn-In Protection & RGB Blackout**: Automatically blanks the OLED display and turns off both keyboard and mouse RGB lighting after a configurable period of user inactivity (default: 5 minutes, with one-click **`🌙 Test AFK Mode Now`** preview in Settings).
- **Unified Mouse + Keyboard Activity Tracking & Onboard Keyboard Idle Override**: Automatically disables conflicting onboard keyboard hardware `idle_timeout` timers in SteelSeries Engine (`Config 1` `idle_timeout: 300000` → `0`) so the **Apex 7** keyboard never turns off on its own after 5 minutes of mouse-only usage, and tracks `GetLastInputInfo`, low-level `WH_MOUSE_LL` / `WH_KEYBOARD_LL` hooks, and `GetCursorPos` coordinates together.
- **Automatic In-Game AFK Suppression (`Disable Idle / AFK Mode During Games`)**: Detects active fullscreen, borderless-windowed, and Direct3D Exclusive Fullscreen games so your OLED screen and keyboard/mouse illumination never black out during long cutscenes or controller gameplay—and automatically resets the idle countdown while in-game.
- **Instant Wake & Native GG Restoration**: Restores the OLED display and your active SteelSeries GG illumination profile the instant activity resumes.
- **AFK on Win+L**: Locking the PC (Win+L, or Windows locking it automatically) blanks the OLED and turns the lighting off at once—even during a game—and unlocking wakes everything immediately. Typing your password on the lock screen does not light the keyboard back up.
- **Keyboard / Mouse Selection**: Choose which lighting the AFK blackout turns off—*Turn Off Keyboard Lighting in AFK* and *Turn Off Mouse & Other RGB Lighting in AFK*. A device left on keeps its GG lighting (or your custom colour).
- **Night Mode**: *Turn Keyboard & Mouse Lighting Off at Night* between two times (default `23:00`–`07:00`, the window may cross midnight). The OLED keeps working; only the lighting goes dark.

### 4. 🎮 Automatic Hardware Monitor Switching in Games
- **Smart 3D Game Detection**: Enable *"Auto-switch to System Stats in Games"* in Settings to automatically switch the OLED screen from the clock to the live **CPU / GPU / RAM / FPS Hardware Monitor** whenever a fullscreen or borderless game is in the foreground. Outside games the screen shows whatever is enabled (clock, centred weather, or an empty screen) — even when *"Always Show System Stats"* is also on, auto-switch limits the stats to gaming sessions. The clock and *"Always Show System Stats"* can be enabled together only with auto-switch on; without it the stats are on screen all the time, so the clock is turned off.
- **Seamless Return**: Automatically switches back to your clock layout as soon as you exit the game.

### 5. 🌈 10-Zone Mouse RGB & Native SteelSeries GG Profile Coexistence
- **Isolated Two-Game GameSense Architecture (`STEELSERIES_OLED_HUB` + `STEELSERIES_AFK_RGB`)**: Isolates continuous 10 FPS OLED rendering (`STEELSERIES_OLED_HUB`) from AFK RGB blackout (`STEELSERIES_AFK_RGB`). Because SteelSeries Engine's `user-config.lsp` never clears `composite-zones-in-use` on an existing game, isolating AFK RGB into a dedicated ephemeral game that is completely removed (`/remove_game`) upon wake guarantees **SteelSeries GG (Engine / Prism)** retains 100% native control over your keyboard (**Apex 7**) and mouse (**Rival 5**) illumination configs without ever reverting Rival 5 to GameSense factory orange (`#FC4E02`).
- **Full 10-Zone Mouse & Keyboard AFK Blackout (`rgb-zoned-device`, `rgb-10-zone` + `rgb-per-key-zones`)**: When entering Idle / AFK mode, the app dynamically registers `STEELSERIES_AFK_RGB` (`[0, 0, 0]`) across all mouse zones and keyboard keys, turning off all LEDs alongside the OLED display—and immediately destroys `STEELSERIES_AFK_RGB` and redeploys active GG configs upon wake.
- **Transition-Only Lighting Dispatch**: Sends GameSense `LIGHTING` events strictly on AFK state transitions (entering/exiting idle) rather than inside the 10 FPS render loop—preventing HTTP 429 rate-limiting and mouse profile lockups.
- **Lighting Colours Page (`Settings → 💡 Lighting`)**: Pick a default colour the hub applies to your keyboard and mouse instead of GG's own lighting, and give each SteelSeries GG profile its own colour (`Default` / `Custom Colour` / `Lights Off`). The profile list is loaded straight from GG (game loadouts plus onboard keyboard profiles), and the colour is applied whenever GG switches profiles—only when it actually changes, so the backlight never blinks.

### 6. 📐 Adaptive Clock Layouts, Anti-Jitter Digits & 9-Language OLED
- **Dynamic Horizontal Layout Fitting**: All 4 clock themes (*Standard*, *Big Timer*, *Date Focused*, and *Analog*) dynamically compute available horizontal space `[x_left .. x_right]` and automatically adjust font sizes and centering when the Weather widget (`38px` left) and/or Headset Battery widget (`19px`/`12px` right) are active. Tested across all widget/format combinations with zero pixel overlap.
- **Fixed-Width Anti-Jitter LCD Digits (`_draw_fixed_width_text`)**: Custom per-character cell rendering keeps the clock completely stationary when narrow digits (`1`, `4`) appear in the seconds counter.
- **9-Language OLED Support (`OLED Language (Days & Weather)`)**: Select between **9 popular languages** (`English (EN)`, `Polski (PL)`, `Deutsch (DE)`, `Español (ES)`, `Français (FR)`, `Italiano (IT)`, `Português (PT)`, `Türkçe (TR)`, and `Nederlands (NL)`) in **Settings → General** to localize both Clock Day-of-Week abbreviations (e.g., `Pon, Wt, Sr, Czw, Pt, Sob, Nd` in Polish) and Full-Screen Weather Overlay (`F8`) condition descriptions (`Bezchmurnie`, `Zachmurzenie`, `Burza`, etc.), with automatic Unicode-to-ASCII transliteration for crisp pixel-font rendering.
- **Translated Settings Window (`Settings Language`)**: The whole Settings window is available in the same 9 languages. `Auto (Windows)` follows the Windows display language (English when it is not one of the 9); changing the language rebuilds the window right after **SAVE**.

![Multi-Language OLED Preview](content/demos/demo_multilang_oled.png)

### 7. 🎬 Streaming & Video Playback Hysteresis (Prime Video / Netflix)
- **2.5-Second Playback Grace Window**: Absorbs brief `Paused`/`Stopped` status blips from Windows UWP and browser video players (such as Amazon Prime Video, Netflix, and YouTube) so the OLED display never flickers between the media player and the clock.
- **Automatic Conflict Guard (`now-playing.exe`)**: Automatically suspends SteelSeries GG's conflicting built-in `now-playing.exe` applet while running (and resumes it on exit) to prevent competing OLED frame updates.

### 8. 🛡️ Fault-Tolerant Architecture & Stability Hardening
- **Bundled `sqlite3.dll` with Fallback Loader**: Ensures SteelSeries GG profile backups and database compaction (`VACUUM`) work reliably on any Windows installation.
- **Single-Instance & Memory Hardening**: Automatically cleans up orphaned background processes on startup, eliminates GDI/PIL image handle leaks in the 10 FPS loop, and fixes reopening the Settings GUI after saving.
- **🐞 Report a Bug (Tray Menu)**: Saves a ZIP with the app logs, your settings and a short system summary for a GitHub issue—with tokens, secrets, client IDs, your Windows user name, PC name and weather city removed—and opens the issue page (with *Bug report* and *Device support* forms) if you want.

### 9. 🎯 Real-Time Profile Switch Detection & OLED Overlay (Fixer)
- **Zero-Miss Game Switch Notification**: Seamlessly tracks active SteelSeries GG game loadouts (`/v1/loadouts/active`) and individual connected device configurations (`/v1/connectedDevices`) in the background. Software preconfigs linked to games (such as *Battlefield 6* or *World of Warcraft*, which have `onboard_profile_slot == -1` and produce no hardware firmware animation) now display an elegant, instant notification on the Apex 7 OLED display.
- **Pixel-Perfect High-Contrast 128×40 OLED Tile**: Renders an inverted badge (`PROFILE` or device slot `APEX 7 [1/5]`), elegant horizontal divider, and centered bold game title streamed at 10 FPS for a configurable duration.
- **Live Preview & Customization**: Easily configurable in **Settings → Display → 🎯 Profile Switch Overlay** with adjustable display duration and a live **`🎯 Test Profile Overlay Now`** button.
- **Per-Profile OLED View**: In **Settings → Display → 🖥️ Per-Profile OLED View**, pick what the OLED shows while each GG profile is active—`Clock`, `System Stats`, `Music Player`, `Weather` or `Empty`—or keep `Default` (the normal rules). Volume, profile, lock-key and battery notices still appear on top.

![Profile Switch Detection & OLED Overlay Preview](content/demos/demo_profile_overlay.png)

### 10. ⌨️ Keyboard Lock Keys Indicators (Caps / Num / Scroll Lock)
- **Dual-Mode Visual Feedback (Variant 3)**: Combines an instant, high-contrast 128×40 HUD notification whenever a lock key is pressed with subtle, discrete mini-badges (`[C]`, `[N]`, `[S]`) on clock screens.
- **Instant HUD Overlay**: Shows an inverted pill header with the toggled key (`CAPS LOCK`, `NUM LOCK`, `SCROLL LOCK`), a centered status indicator (`>>> ON <<<` or `OFF`), and status summary of other lock keys.
- **Zero-Overlap Discrete Clock Badges**: Smart dynamic positioning ensures 0 pixel collision across all 4 clock styles (`STANDARD`, `BIG`, `DATE_FOCUSED`, `ANALOG`) whether weather, headset battery, or mute icons are enabled or disabled.
- **Low-Latency Native Hook**: Dispatched directly via Windows low-level keyboard hook (`WH_KEYBOARD_LL`) with sub-millisecond latency and continuous 10 FPS state verification.
- **Customizable**: Toggle HUD notifications and clock badges independently, adjust overlay duration, and test live with **`⌨️ Test Lock Keys Overlay Now`** in Settings.

---

## 📈 Version History (`v1.00` → `v1.56`)

> 📄 **For a complete, detailed description of all changes since the beginning of the project, see [`CHANGELOG.md`](CHANGELOG.md).**

| Version | Category | Summary of Changes |
| :--- | :---: | :--- |
| **`v1.00`** | Base | Original **OLED Customizer** foundation by **0z-zy** (inspired by **Firewee**). |
| **`v1.10`** | 🆕 Major (`+0.10`) | **Auto-Switch to Hardware Monitor in Games** via PresentMon FPS detection. |
| **`v1.20`** | 🆕 Major (`+0.10`) | **Wireless Headset Battery via USB HID** (`[0x06, 0xb0]`) + vertical 4-bar icon & power-off detection. |
| **`v1.30`** | 🆕 Major (`+0.10`) | **Live Weather & Air Quality (`AQI`) Module** (clock mini-widget + full-screen `F8` overlay). |
| **`v1.40`** | 🆕 Major (`+0.10`) | **Smart Idle / AFK Mode** (OLED & RGB blackout + XInput controller activity detection). |
| **`v1.41`** | ✨ Fix / Feature Upgrade (`+0.01`) | **Personalization, AQI Standards, 9-Language OLED & Discord Integration** (multi-language OLED, multi-region AQI, Discord RPC, 10-zone mouse RGB sync, streaming hysteresis, memory & threading hardening). |
| **`v1.42`** | ✨ Fix / Feature Upgrade (`+0.01`) | **AFK Engine Lighting Coexistence, GUI Hardening & Input Safeguards** (native GG config restoration, in-game AFK suppression, Tcl/Tk crash fix, clock mute/deafen icons, isolated AFK RGB GameSense architecture, Apex 7 onboard timeout override & triple-redundant input tracking). |
| **`v1.43`** | ✨ Fix / Feature Upgrade (`+0.01`) | **Profile Switch Detection, GG Preconfig OLED Overlay & Silent Auto-Launch** (active profile priority in redeploy, real-time profile switch detection & instant OLED overlay for GG preconfigs, silent background launch via `SteelSeriesGGEZ`). |
| **`v1.44`** | ✨ Fix / Feature Upgrade (`+0.01`) | **AFK Sensor Deadband, Screen Sleep Guard & Precise Input Tracking** (optical sensor deadband, display sleep guard, click-only hook and gamepad support). |
| **`v1.45`** | ✨ Fix / Feature Upgrade (`+0.01`) | **Dual-Device AFK Blackout, Headset Battery HID Discovery & Gamepad Play Compatibility** (native encrypted REST blackout for keyboard/mouse, zero-flicker atomic profile restore, wireless headset HID discovery hardening, decoupled controller AFK idle). |
| **`v1.50`** | 🆕 Major (`+0.10`) | **Keyboard Lock Keys HUD & Badges, Safe GameSense AFK Blackout & Profile Safeguard** (instant HUD overlay and zero-overlap discrete clock badges for Caps/Num/Scroll Lock, non-destructive GameSense AFK lighting isolation eliminating 429 rate-limiting and orange mouse fallback, lean forceDeploy active profile redeploy). |
| **`v1.53`** | ✨ Fix / Feature Upgrade (`+0.01`) | **Gamepad & External Input AFK Idle Decoupling & Sleep Blackout Fix** (automatic XInput controller connection detection with 1s caching, external device input desynchronization detection, decoupled keyboard/mouse idle tracking, and hardened wake fallback). |
| **`v1.54`** | ✨ Fix / Feature Upgrade (`+0.01`) | **Per-profile RGB colour sync on profile switch** (each SteelSeries / GG profile can carry its own RGB colour in `profile_colors`; switching profiles applies the new colour only when it differs from the currently applied one, so the backlight no longer blinks when profiles share the same colour set. AFK blackout always takes priority), **in-game FPS view & stable FPS counter** (FPS of the foreground game averaged over 1 s replaces the clock face during games; auto-switch limits System Stats to games), a **clock-less screen** with centred weather or an empty face that keeps all clock widgets, and **full code-review hardening** (verified updates from a single release with a required SHA-256, Spotify OAuth CSRF and local-receiver DNS-rebinding guards, safe single-instance startup, non-blocking lighting worker with retries, calculator default `Ctrl + F12`, and many reliability fixes). |
| **`v1.55`** | ✨ Fix / Feature Upgrade (`+0.01`) | **Orange mouse after AFK wake fix** (the `STEELSERIES_AFK_RGB` heartbeat is sent only by the Lighting-Worker, so it can no longer land right after a wake's `/stop_game` and revive the lighting game without a colour — the mouse now returns to its GG profile colour instead of GameSense's default orange). |
| **`v1.56`** | ✨ Fix / Feature Upgrade (`+0.01`) | **Lighting Colours settings page** (new `Settings → 💡 Lighting` page: a default colour for keyboard and mouse instead of GG's own lighting, and a per-profile colour list loaded straight from SteelSeries GG with `Default` / `Custom Colour` / `Lights Off` per profile — previously these colours could only be set in `config.json`), **headset charging indicator & low-battery warning** (lightning bolt in the battery icon, OLED notice at 15 % / 5 %), **AFK on Win+L** (lock = instant blackout, unlock = instant wake), **AFK keyboard / mouse selection & night mode**, **per-profile OLED view**, battery support for **Arctis Nova 5 / 5X and Arctis 7+** (unknown models hide the battery instead of showing a wrong level), the **Settings window in 9 languages**, **🐞 Report a Bug** in the tray (logs + settings ZIP with secrets and personal details removed), and the **test suite in the repository with GitHub Actions CI**. |


---

## 🚀 Complete Feature Overview

### 🎵 Dynamic Media Dashboard
- **Spotify, YouTube & Streaming Support**: Real-time integration with Spotify (Web API), Windows media (SMTC), and browser playback.
- **5 Player Styles**: Choose between *Standard*, *Compact*, *Centered*, *Ticker*, and *Minimal* layouts.
- **Pixel-Perfect Icons**: Custom YouTube, Spotify, and Media icons crafted for the 128×40 OLED display.

| Spotify | YouTube | Generic Media |
| :---: | :---: | :---: |
| ![Spotify](content/demos/demo_player.gif) | ![YouTube](content/demos/demo_player_youtube.gif) | ![Generic](content/demos/demo_player_generic.gif) |

### 🌡️ Ghost-Monitor (Hardware Stats & FPS)
- **Instant Peek (`Insert`)**: Tap **Insert** to summon CPU/GPU/RAM/FPS stats over any screen, toggle **Always Show System Stats**, or enable **Auto-Switch in Games**.
- **Thermal Guard & Memory Tracking**: High-accuracy CPU & GPU usage/temperature monitoring via LibreHardwareMonitor (with WMI fallback) plus live RAM usage.
- **🎮 Live Game FPS**: Real-time FPS of the foreground game powered by PresentMon (requires Administrator privileges), averaged over the last second. While a game is running (a fullscreen / borderless foreground app that keeps rendering frames), the FPS replaces the clock face — and takes priority over the music player — while every other clock widget (weather, headset battery, lock-key badges, mute icons) stays in place; outside games the regular clock / weather / empty screen returns. With *Auto-Switch in Games* enabled, the FPS is shown in the System Stats screen instead.

![HW Monitor Demo](content/demos/demo_hw_monitor.gif)

### 🔊 Reimagined Volume Control & Discord Sync
- **Adaptive Volume Overlay**: Visual volume bar and dynamic speaker icons (mute, low, mid, high).
- **Discord RPC Sync & Global Mute**: Connects to Discord via local IPC to display microphone status on the clock and toggle mute globally via keyboard keys or mouse side buttons (`Mouse 4` / `Mouse 5`), plus physical headset mute button sync.

![Volume Demo](content/demos/demo_volume.gif)

### 🖩 Built-In OLED Calculator
- **Quick Access (`Ctrl + F12`)**: Open an interactive calculator directly on your keyboard's OLED screen. Captures numpad input so games don't receive stray keystrokes.

### 💾 SteelSeries Profile Backup & Database Compaction
- **One-Click Backups & Safety Restore**: Backup and restore your SteelSeries GG `engine`, `prism`, and `sonar` SQLite databases from the System Tray or **Settings → Backups**.
- **Compact Databases (`VACUUM`)**: Reclaim disk space from bloated SteelSeries databases.

---

## ⌨️ Global Hotkeys

| Action | Default Key | Notes |
| :--- | :--- | :--- |
| **Show System Stats** | `Insert` | Quick peek at CPU / GPU / RAM / FPS |
| **Show Weather Overlay** *(🆕 NEW)* | `F8` | Summons full-screen city weather & multi-region AQI |
| **Mute Microphone (Primary)** | `Pause` | Supports keyboard keys & mouse buttons (`M4` / `M5`) |
| **Mute Microphone (Optional)** | *Not set* | Bind a second mute key in Settings |
| **Toggle Calculator** | `Ctrl + F12` | Numpad input, `Esc` to close |

---

## 🕰️ Clock Gallery

| Style | Preview |
| :--- | :---: |
| **Standard** | ![Standard](content/demos/demo_clock.gif) |
| **Analog** | ![Analog](content/demos/demo_clock_analog.gif) |
| **Big Timer** | ![Big](content/demos/demo_clock_big.gif) |
| **Date Focused** | ![Date](content/demos/demo_clock_date.gif) |

---

## 🛠️ Quick Setup & Building from Source

> [!IMPORTANT]
> **Administrator Privileges**: Run the application as Administrator to enable hardware temperature sensors (LibreHardwareMonitor) and live game FPS (PresentMon). Enabling **"Run on Start"** automatically creates an elevated Windows Task Scheduler task.

### 1. Standalone Executable
1. Download **`SteelSeries-OLED-Hub.exe`** from [Releases](https://github.com/Gizmous100/SteelSeries-OLED-Hub/releases).
2. Launch `SteelSeries-OLED-Hub.exe` — the app will appear in your System Tray.
3. Right-click the tray icon and select **⚙️ Settings...** to customize your display, weather city, AQI region/standard, headset battery, hotkeys, and RGB color.

### 2. Running or Building from Source
```powershell
git clone https://github.com/Gizmous100/SteelSeries-OLED-Hub.git
cd SteelSeries-OLED-Hub
pip install -r requirements.txt

# Run from source:
python main.py

# Build standalone SteelSeries-OLED-Hub.exe:
python -m PyInstaller SteelSeries-OLED-Hub.spec --noconfirm
```

---

## 🎵 Spotify API Setup

Windows SMTC media detection works out of the box with zero configuration. If you also want direct Spotify Web API polling:
1. Visit the [Spotify Developer Dashboard](https://developer.spotify.com/dashboard) and click **"Create app"**.
2. Set **Redirect URI** to `http://127.0.0.1:2408/callback` and select **"Web API"**.
3. Copy your **Client ID** and **Client Secret** into **Settings → Spotify**, enable **Spotify Integration**, and click **SAVE**.

---

## 🎙️ Discord RPC Setup

To sync your Discord microphone mute/deafen state and toggle Discord mute via hotkeys or headset buttons:
1. Open the [Discord Developer Portal](https://discord.com/developers/applications) (or click **🌐 Developer Portal** in **Settings → Advanced**) and click **"New Application"**.
2. Open the **OAuth2** tab of your new application:
   - Copy **Client ID** (17–20 digit Snowflake number) and paste it into **Discord App ID** in **Settings → Advanced**.
   - Click **Reset Secret**, copy the generated secret, and paste it into **Discord Client Secret**.
   - Under **Redirects**, click **Add Redirect**, paste `http://127.0.0.1:8888` (or click **📋 Copy Redirect URI** in Settings), and click **Save Changes**.
3. Click **🔗 Connect Discord** in **Settings → Advanced** and click **Authorize** in the browser window.

---

## 📦 Repository Structure

```text
SteelSeries_OLED_Hub/
├── .gitignore                   # Git ignore rules for build/dist/cache files
├── CHANGELOG.md                 # Full version-by-version changelog (v1.00 -> v1.56)
├── LICENSE                      # MIT License (gizmous & original copyright 0z-zy / Firewee)
├── README.md                    # Project documentation
├── main.py                      # Application entry point & single-instance guard
├── version.py                   # Version (1.56) and author metadata
├── version_info.py              # Windows executable version metadata
├── SteelSeries-OLED-Hub.spec    # PyInstaller build specification
├── requirements.txt             # Python dependencies
├── sqlite3.dll                  # Bundled SQLite library for SteelSeries GG profile backups
├── content/                     # Icons, TrueType OLED fonts, documentation images & demo GIFs
└── src/                         # Application modules (DisplayManager, SteelSeriesAPI, Weather,
                                 # afk_monitor, HIDListener, Timer, WindowsMedia, HardwareMonitor,
                                 # fps_monitor, volume, Calculator, DiscordRPC, ProfileBackup, SettingsWindow, etc.)
```

---

## 📚 Acknowledgments & Credits

**SteelSeries OLED & RGB Hub (`v1.56`)** stands on the shoulders of great open-source projects and **includes all features of the original Python (`v1.x`) OLED Customizer** alongside major new expansions (built & expanded **100% via vibe coding**):

- **Author & Maintainer (`v1.56`)**: **[gizmous](https://github.com/Gizmous100)** — author of the `v1.10`–`v1.56` expansions (Wireless Headset Battery HID, Live Weather & Multi-Region Global AQI, 9-Language OLED Localization, Smart AFK + In-Game Suppression, Auto-Game Hardware Monitor, 10-Zone Mouse RGB & GG Config Sync, SMTC/Prime Video Hysteresis, and Adaptive Anti-Jitter Clock Layouts), **vibe-coded in its entirety**.
- **Original Application & Inspiration**: **[0z-zy](https://github.com/0z-zy)** — creator of the original [OLED Customizer](https://github.com/0z-zy/OLED_Customizer), which served as the direct inspiration and base for this project. All features of the original Python (`v1.x`) edition created by **0z-zy** are fully preserved in this edition (the later Rust `v2.0` rewrite of OLED Customizer is a separate project).
- **Foundational Inspiration**: **[Firewee](https://github.com/Firewee)** — creator of [SteelSeries-Spotify-Linker](https://github.com/Firewee/SteelSeries-Spotify-Linker), whose core OLED & Spotify integration inspired the original project.

---

## ⚖️ Trademark Disclaimer

*SteelSeries*, *Apex*, *Arctis*, *Nova*, *Rival*, and *GameSense* are trademarks or registered trademarks of SteelSeries ApS.  
**SteelSeries OLED & RGB Hub** is an independent open-source community software project and is not affiliated with, endorsed by, sponsored by, or supported by SteelSeries ApS.

---

**Developed and Expanded by [gizmous](https://github.com/Gizmous100) (`v1.56`) • 100% Vibe-Coded • Includes all OLED Customizer `v1.x` features & heavily inspired by [OLED Customizer](https://github.com/0z-zy/OLED_Customizer) by [0z-zy](https://github.com/0z-zy) & [Firewee](https://github.com/Firewee).**
