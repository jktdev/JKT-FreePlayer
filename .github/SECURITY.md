# Security Policy

## Supported Versions

| Version | Supported |
| :--- | :---: |
| `1.8.x` | Supported |
| `< 1.8.0` | Unsupported |

## Built-In Security Controls

JKT FreePlayer incorporates the following defensive measures by design:

- **Fail-Closed Checksum Verification:** Automatic `Deno` installation pins an exact release tag from `denoland/deno`, fetches the official `.sha256sum` file, and aborts installation if the checksum is unavailable or does not match.
- **No Shell Injection:** External commands (`mpv`, `yt-dlp`, `ffmpeg`, `deno`, `curl`, clipboard utilities) are invoked using argument lists (`shell=False`) with `--` argument terminators before user-supplied URLs.
- **Browser URL Validation:** Browser-launch routines enforce `http://` and `https://` schemes with a valid network location, rejecting `file://`, `javascript:`, or malformed URIs.
- **Subprocess Environment Sanitization:** Strips PyInstaller/AppImage `LD_LIBRARY_PATH`, `DYLD_*`, `PYTHONHOME`, and `PYTHONPATH` overrides before calling external system binaries.
- **Atomic File Operations:** Preferences (`prefs.json`) and staged binaries are written to temporary files and swapped atomically via `os.replace()`.
- **Clean Process-Tree Teardown:** Tracks spawned child processes and terminates entire process trees on cancellation or exit.

## Reporting a Vulnerability

**Please do not report security vulnerabilities via public GitHub Issues.**

1. Use **GitHub Private Vulnerability Reporting** under the repository's **Security** tab (`Security` -> `Advisories` -> `Report a vulnerability`).
2. Include the affected version, OS, reproduction steps, and potential impact.
3. Expected response timeline: acknowledgement within 72 hours and triage within 7 days.
