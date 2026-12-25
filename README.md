<div align="center">

# JKT FreePlayer

**Modern Obsidian Glass Desktop Media Player & `yt-dlp` Frontend**

https://github.com/user-attachments/assets/b351edc7-8379-4fc3-ad49-5958fd1463fc

[![Version](https://img.shields.io/badge/version-1.8.0-7ef2e3?style=for-the-badge&logo=python&logoColor=0a0b0e)](https://github.com/jktdev/JKT-FreePlayer/releases)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-1c2029?style=for-the-badge)](https://github.com/jktdev/JKT-FreePlayer)
[![License](https://img.shields.io/badge/License-PolyForm%20Noncommercial%201.0.0-ffd98a?style=for-the-badge)](LICENSE)
[![Ko-fi](https://img.shields.io/badge/Support-Ko--fi-ff5e5b?style=for-the-badge&logo=ko-fi&logoColor=white)](https://ko-fi.com/jktdev)

*Search media, stream up to 4K/HD via `mpv`, and save MP4 / MP3 with clean embedded subtitles — packaged as a lightweight standalone Python desktop app.*

[Features](#key-features) · [Playback Engine](#resilient-3-tier-playback-engine) · [Installation](#installation) · [Shortcuts](#keyboard-shortcuts) · [Legal](#legal--licensing)

<br />

<img width="1359" height="705" alt="screenshot4" src="https://github.com/user-attachments/assets/1497cdc4-ee03-4371-9ac4-fdfb01158d82" />

</div>

---

## Key Features

- **Obsidian Glass Procedural UI**
  - Custom `Pillow`-rendered anti-aliased glass panels, smooth vertical gradients, custom pill scrollbars, and High-DPI awareness (Per-Monitor V2 on Windows).
  - Native Windows 10/11 dark titlebar (`DWMWA_USE_IMMERSIVE_DARK_MODE`), plus full Linux (X11/Wayland) and macOS compatibility.
  - Switchable **Static** or **Dynamic** responsive thumbnail grid (`1–12` columns, `5–200` results per query) with 16:9 letterbox auto-cropping and LRU caching.
- **3-Tier Resilient Playback Pipeline (`mpv`)**
  - Direct stream resolution via `yt-dlp` + `Deno` (passing HTTP headers and cookies to `mpv --ytdl=no`), with automatic fallback to single muxed streams and direct `yt-dlp -o - | mpv -` piping.
- **Multi-Format Downloads & Smart Subtitles**
  - **MP4 Video:** `144p` up to **4K (`2160p`)** with FFmpeg muxing (`+faststart`).
  - **MP3 Audio:** `16 kbps` up to **320 kbps** extraction.
  - **Subtitle Pipeline (`OFF` / `EL` / `EN`):** Fetches native manual/auto captions, strips rolling duplicate caption lines and overlapping timestamps, falls back to automatic translation when native tracks are missing, and muxes tracks cleanly via stream-copy (`.mp4` -> `mov_text`, WebM/MKV -> `.mkv` + `srt`).
  - Live progress pill (`%`, speed, ETA), concurrent download tracking, and clean process-tree cancellation.
- **Direct URLs, Playlists & Channels**
  - Accepts search queries, direct video/live URLs, playlists, and channel URLs across any source supported by `yt-dlp`, with Back/Forward navigation history.
- **Hardened Self-Management**
  - Automatic `Deno` installation with fail-closed SHA-256 checksum verification against pinned official GitHub releases.
  - Synchronized background `yt-dlp` and `Deno` update checks, zero telemetry, and clean subprocess environment sanitization for PyInstaller & AppImage bundles.

## Interface Preview

<div align="center">
<img width="1359" height="706" alt="screenshot3" src="https://github.com/user-attachments/assets/836100f7-7b72-4ac6-bb10-f9f20887f40b" />
</div>

---

## Resilient 3-Tier Playback Engine

| Tier | Mechanism | When Used |
| :--- | :--- | :--- |
| **Tier 1** | `yt-dlp --dump-single-json` + Deno -> `mpv --ytdl=no` (dual video + audio streams with HTTP headers/cookies) | Default path for maximum quality (up to 4K) and fast seeking |
| **Tier 2** | Single muxed progressive / HLS stream -> `mpv --ytdl=no` | Triggered automatically if Tier 1 fails during stream open or early playback |
| **Tier 3** | Direct pipe (`yt-dlp -o - \| mpv --ytdl=no -`) | Fallback when `mpv`'s FFmpeg/TLS stack rejects remote URLs directly |

---

## Installation

### Prerequisites

| Component | Required? | Purpose |
| :--- | :---: | :--- |
| **Python 3.10+** | Required | Core runtime |
| **Tkinter, Pillow, Requests** | Required | GUI, procedural glass rendering, HTTP |
| **mpv** | Required for playback | Hardware-accelerated video/audio playback |
| **yt-dlp** | Required | Search, stream resolution, downloads |
| **FFmpeg** | Strongly recommended | 1080p/4K video+audio merging, MP3 conversion, subtitle muxing |
| **Deno** | Auto-managed | JS runtime for `yt-dlp` extractors (auto-downloaded & SHA-256 verified if absent) |

### Linux (Debian / Ubuntu)
```bash
sudo apt update
sudo apt install python3-tk python3-pil python3-pil.imagetk python3-requests mpv ffmpeg
python3 -m pip install --user -U yt-dlp
python3 jkt_freeplayer.py
```

### Linux (Arch / Fedora)
```bash
# Arch Linux
sudo pacman -S tk python-pillow python-requests mpv ffmpeg yt-dlp

# Fedora
sudo dnf install python3-tkinter python3-pillow python3-pillow-tk python3-requests mpv ffmpeg yt-dlp
```

### Windows
```powershell
winget install mpv.net yt-dlp.yt-dlp Gyan.FFmpeg
py -m pip install -r requirements.txt
py jkt_freeplayer.py
```

### macOS (Homebrew)
```bash
brew install python-tk mpv ffmpeg yt-dlp
python3 -m pip install -r requirements.txt
python3 jkt_freeplayer.py
```

---

## Keyboard Shortcuts

All primary shortcuts support both **Latin** and **Greek** keyboard layouts.

| Shortcut | Action |
| :--- | :--- |
| `Ctrl+F` / `Ctrl+L` (`Cmd` on macOS) | Focus and select search bar |
| `Enter` | Execute search / open URL |
| `Alt+Left` / `Alt+Right` | Navigate history Back / Forward |
| `Esc` | Close active popup, context menu, or dialog |
| `Ctrl+Q` (`Cmd+Q` on macOS) | Quit application cleanly (prompts if downloads are active) |

---

## Configuration & Log Locations

| OS | Config & Logs Directory | App-Managed Tools (`yt-dlp` / `deno`) |
| :--- | :--- | :--- |
| **Linux** | `~/.config/JKTFreePlayer/` (or `$XDG_CONFIG_HOME`) | `~/.local/share/JKTFreePlayer/bin/` |
| **Windows** | `%APPDATA%\JKTFreePlayer\` | `%LOCALAPPDATA%\JKTFreePlayer\bin\` |
| **macOS** | `~/Library/Application Support/JKTFreePlayer/` | `~/.local/share/JKTFreePlayer/bin/` |

---

## Legal & Licensing

- **License:** JKT FreePlayer is source-available software licensed under the **PolyForm Noncommercial License 1.0.0** (`SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0`). Personal, educational, research, charitable, and noncommercial use are permitted; commercial use or paid redistribution requires prior written permission. See [`LICENSE`](LICENSE) and [`NOTICE`](NOTICE).
- **Disclaimer:** JKT FreePlayer is an independent graphical frontend for external command-line tools (`mpv`, `yt-dlp`, `FFmpeg`, `Deno`) and does not host or distribute media. Users are solely responsible for complying with applicable copyright laws and platform Terms of Service. Read [`LEGAL_DISCLAIMER.md`](LEGAL_DISCLAIMER.md).

---

## Support

If JKT FreePlayer is useful to you, optional development support is welcome via **[Ko-fi](https://ko-fi.com/jktdev)**.
