# Contributing to JKT FreePlayer

Thank you for your interest in improving **JKT FreePlayer**!

## Licensing Notice

JKT FreePlayer is licensed under the **PolyForm Noncommercial License 1.0.0** (`PolyForm-Noncommercial-1.0.0`). By submitting a Pull Request or patch, you confirm that your contribution is your original work (or you have full rights to submit it) and may be distributed under the project's license terms.

## Development Setup

```bash
git clone https://github.com/jktdev/JKT-FreePlayer.git
cd JKT-FreePlayer
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
```

## Guidelines

- Keep Pull Requests focused on a single logical fix or feature.
- Preserve cross-platform compatibility (Linux X11/Wayland, Windows 10/11, macOS).
- Never use `shell=True` in `subprocess` calls and always pass `--` before user-supplied URLs.
- Never mutate Tkinter widgets directly from worker threads; dispatch UI updates via `self._ui_call(...)`.
- Follow Conventional Commits (`feat:`, `fix:`, `perf:`, `refactor:`, `docs:`, `test:`, `ci:`).
