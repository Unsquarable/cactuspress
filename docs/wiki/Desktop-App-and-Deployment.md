# Desktop App & Deployment

## 1. Cactus Mailroom Desktop App (Zero-Python Electron Bundle)

Non-technical editors do **not** need Python, Git CLI knowledge, or terminal access.

In the companion `cactus-mailroom` repository:
- `scripts/build_backend.py` freezes `run_mailroom.py`, all `mailroom/` modules, and the Python stdlib modules used by `cactus/scripts/*.py` into a standalone `--onedir` native sidecar binary (`electron/backend-bin/cactus-mailroom-backend`).
- External Cactus Press scripts (`validate.py`, `ai_review.py`, `build.py`, `sync_stalls.py`, `build_books.py`, `make_cover.py`, `make_vignettes.py`) execute through the bundled sidecar via `--exec-script`.
- At launch, Electron displays the animated **Warehouse Mailroom** splash screen (`electron/loading.html`) while the sidecar boots, writes config & SQLite state into the OS writable `userData` folder, and syncs Light/Dark/Auto themes with `nativeTheme.themeSource`.

### Building Installers

```bash
cd /path/to/cactus-mailroom

# One-time build venv for PyInstaller (developer machine only)
python3 -m venv .venv-build
.venv-build/bin/pip install pyinstaller

# Build native backend + Electron installer
cd electron
npm install
npm run dist:mac     # macOS .dmg & .zip in electron/dist/
# npm run dist:win   # Windows .exe installer & portable build (run on Windows)
# npm run dist:linux # Linux AppImage (run on Linux)
```

## 2. Static Portal Deployment (`cactus`)

`python3 scripts/build.py` outputs a 100% static site to `dist/site/`.

- **Drop-in Archive:** `python3 scripts/package_web.py --zip` packages `dist/www/` and `dist/cactus-www.zip`.
- **Webserver Configs:** Ready-to-use examples in [`deploy/Caddyfile.example`](../../deploy/Caddyfile.example) and [`deploy/nginx.conf.example`](../../deploy/nginx.conf.example).
- **CI/CD:** [`.github/workflows/build.yml`](../../.github/workflows/build.yml) validates schemas, runs AI QA, and builds `dist/site/` on every push and pull request.
- **Privacy (EU Zero-Cookies):** The portal sets zero tracking cookies, zero analytics scripts, and zero third-party embeds; `/privacy/index.html` and the footer modal include a 1-click **Clear My Local Storage** button.
