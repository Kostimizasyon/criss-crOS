---
name: criss-cros
description: >-
  Set up, configure, and use criss-crOS to pass messages and transfer files
  between dual-booted operating systems via a shared Git repository. Use this
  skill when the user asks to initialize criss-crOS, configure the shared
  folder, send or receive notes/files across OSes, or set up startup auto-receive.
---

# criss-crOS

A lightweight Python CLI for passing messages and transferring files between dual-booted operating systems using a separate private Git repository.

## Bundled Files

- CLI entrypoint & packages: [scripts/main.py](./scripts/main.py) (uses `scripts/git_api/` and `scripts/postbox/`)
- Python dependencies: [scripts/requirements.txt](./scripts/requirements.txt)

## How It Works

1. **OS-isolated folders:** Outgoing notes and files are written under subfolders named after Python's `os.name` (`posix` on Linux/macOS, `nt` on Windows) so each OS writes without conflicts:
   - `<SHARE_PATH>/messageboard/<os.name>/message.md`
   - `<SHARE_PATH>/postbox/<os.name>/`
2. **Per-session auto-cleanup:** Marker files (`criss-crOS-message.key`, `criss-crOS-postbox.key`) are placed in `tempfile.gettempdir()`. On the first write/upload after a reboot clears temp, that OS's outgoing folder is cleared before saving; subsequent writes/uploads in the same session append or add.
3. **Explicit Git sync:** `-w` and `-u` stage locally; `-s` commits (`"crissed and crossed"`) and pushes; `-r` pulls.

## Prerequisites

- **Python 3.10+** and **Git** on `PATH`
- **Git identity** configured (`git config --global user.name` and `user.email`)
- **Non-interactive Git auth** (SSH key or credential manager / PAT) to a private remote repo
- **`xdg-open`** (`xdg-utils`) on Linux for `-o` / `--open-folder`

## Setup Steps

1. **Clone the private data repository** (if not already cloned):
   ```bash
   git clone <your-private-repo-url> <SHARE_PATH>
   ```
2. **Create a virtual environment and install dependencies** from [scripts/requirements.txt](./scripts/requirements.txt):
   ```bash
   python -m venv .venv
   # Windows: .venv\Scripts\python.exe -m pip install -r scripts/requirements.txt
   # Linux/macOS: .venv/bin/python -m pip install -r scripts/requirements.txt
   ```
3. **Register the share folder path** (writes `SHARE_PATH` to `.env` in the current working directory):
   ```bash
   python scripts/main.py -p <SHARE_PATH>
   ```
   > Always invoke `main.py` from the directory where `.env` lives.
4. **Verify setup** by running a pull:
   ```bash
   python scripts/main.py -r
   ```
   Confirm it exits cleanly (e.g., `Already up to date.`).

## CLI Usage

All flags are mutually exclusive—pass one operation per invocation:

| Flag | Argument | Description |
| :--- | :--- | :--- |
| `-p`, `--path` | `<PATH>` | Set and save `SHARE_PATH` in `.env`. |
| `-w`, `--write` | `<MESSAGE>` | Append a message to `<SHARE_PATH>/messageboard/<os.name>/message.md`. |
| `-u`, `--upload` | `<FILE> [FILE ...]` | Copy one or more local files into `<SHARE_PATH>/postbox/<os.name>/`. |
| `-s`, `--send` | — | Run `git add .`, `git commit -m "crissed and crossed"`, and `git push`. |
| `-r`, `--receive` | — | Run `git pull` in `<SHARE_PATH>`. |
| `-o`, `--open-folder` | — | Open `<SHARE_PATH>` in the OS file manager. |

## Recommended: Auto-Receive on Startup

Configure the OS to run `main.py -r` at login with the working directory set to the folder containing `.env`:

- **Windows (Task Scheduler):** Trigger at logon (with ~15s delay for networking), run `<project>\.venv\Scripts\pythonw.exe` with arguments `src\main.py -r` (or `scripts\main.py -r`) and **Start in** set to `<project>`.
- **Linux (Desktop Autostart):** Create `~/.config/autostart/criss-cros-receive.desktop` with `Path=<project>`, `Exec=<project>/.venv/bin/python src/main.py -r`, `Terminal=false`.
- **macOS (`launchd`):** Add a `~/Library/LaunchAgents/` plist with `RunAtLoad` = `true` and `WorkingDirectory` = `<project>`.
