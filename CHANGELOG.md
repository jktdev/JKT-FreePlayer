# Changelog

All notable changes to **JKT FreePlayer** are documented in this file.  
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and [Semantic Versioning](https://semver.org/).

## [1.8.0] - 2026-12-24

### Added
- **3-Tier Resilient Playback Pipeline:** Direct dual-stream playback via `yt-dlp --dump-single-json` + Deno into `mpv --ytdl=no`, automatic fallback to muxed streams, and direct pipe fallback (`yt-dlp -o - | mpv -`).
- **Automatic Deno Management:** Fail-closed SHA-256 verification against pinned official GitHub releases (`denoland/deno`), atomic staging, and synchronized background updates.
- **Smart Subtitle Pipeline:** Native manual/auto caption retrieval (`EL`/`EN`), SRT deduplication and overlap normalization for `mov_text`, multi-provider translation fallback, and stream-copy muxing (`.mp4` / `.mkv`).
- **Obsidian Glass Procedural UI:** Custom `GlassRenderer` with LRU caching, High-DPI Per-Monitor V2 scaling, custom `GlassFolderDialog`, `GlassDonateDialog`, and `StatusBadge`.
- **Cross-Platform Polish:** Windows 10/11 dark titlebar (`DWMWA`), persistent clipboard across X11/Wayland/macOS/Windows, PyInstaller/AppImage environment sanitization, and Greek + Latin keyboard shortcut support.
