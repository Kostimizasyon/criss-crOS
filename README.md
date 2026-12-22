# criss-crOS

A lightweight Python CLI for passing messages and transferring files between dual-booted operating systems using a separate Git repository (such as a private GitHub repo).

## How It Works

`criss-crOS` treats a local clone of a separate Git repository as a shared dropbox across your installed OSes:

1. **OS-isolated folders:** Outgoing messages and uploaded files are stored under subfolders named after Python's `os.name` (`posix` on Linux/macOS, `nt` on Windows) so each OS writes to its own space without stepping on the other's files.
2. **Per-session auto-cleanup:** `PostBox` places session marker files (`criss-crOS-message.key` and `criss-crOS-postbox.key`) in the system temporary directory (`tempfile.gettempdir()`). On the first write or upload when the marker file is absent (for example, after a reboot clears the temp directory), that OS's outgoing `messageboard` or `postbox` directory is cleared before saving new content. Subsequent writes or uploads in the same session append or add alongside earlier items.
3. **Explicit Git sync:** Notes and uploads are staged locally in the shared folder until you push them with `-s` / `--send`, and pulled on the other OS with `-r` / `--receive`.

### Shared Repository Structure

```text
<SHARE_PATH>/
├── messageboard/
│   ├── posix/
│   │   └── message.md      # Messages written from Linux / macOS
│   └── nt/
│       └── message.md      # Messages written from Windows
└── postbox/
    ├── posix/              # Files uploaded from Linux / macOS
    └── nt/                 # Files uploaded from Windows
```

## Requirements

Before using `criss-crOS`, make sure the following are installed and configured **on each OS** you dual-boot:

- **Python 3.10+** available on your `PATH`
- **Git** installed and available on your `PATH` (verify with `git --version`)
- **Git identity configured** (`git config --global user.name` and `git config --global user.email`) so commits created by `-s` / `--send` succeed
- **Non-interactive Git authentication** (SSH key or credential manager / personal access token) to a **private remote Git repository** (e.g., on GitHub, GitLab, or Gitea) so `git pull` and `git push` work without prompting for credentials—especially important if you automate `-r` on startup
- **Python dependencies** listed in `requirements.txt` (`python-dotenv`)
- **`xdg-open`** (`xdg-utils`) on Linux if you want to use `-o` / `--open-folder` (Windows uses `os.startfile` and macOS uses `open` out of the box)

## Setup

Repeat these steps on each OS you want to sync:

1. Create a private Git repository (e.g., on GitHub) to hold your synced messages and files, and clone it locally:

   ```bash
   git clone <your-private-repo-url> ~/criss-cros-data
   ```

2. Install the Python dependencies (ideally inside a virtual environment):

   ```bash
   pip install -r requirements.txt
   ```

3. Register the cloned repository path with `criss-crOS`:

   ```bash
   python src/main.py -p ~/criss-cros-data
   ```

   This resolves the path and saves it as `SHARE_PATH` in a `.env` file in the current working directory. If the directory does not exist yet, you will be prompted to create it; if a path is already saved, you will be prompted before overwriting it.

## Usage

All flags are mutually exclusive—pass one operation per invocation:

```bash
python src/main.py <option>
```

| Flag | Argument | Description |
| :--- | :--- | :--- |
| `-p`, `--path` | `<PATH>` | Set and save the shared folder path in `.env` (`SHARE_PATH`). |
| `-w`, `--write` | `<MESSAGE>` | Append a message to `<SHARE_PATH>/messageboard/<os.name>/message.md`. |
| `-u`, `--upload` | `<FILE> [FILE ...]` | Copy one or more local files into `<SHARE_PATH>/postbox/<os.name>/`. |
| `-s`, `--send` | — | Stage all changes (`git add .`), commit with `"crissed and crossed"`, and push (`git push`). |
| `-r`, `--receive` | — | Pull the latest changes from the remote repository (`git pull`). |
| `-o`, `--open-folder` | — | Open the shared folder in the OS file manager (`os.startfile` on Windows, `open` on macOS, `xdg-open` on Linux). |

## Example Use Case

Suppose you dual-boot **Linux** (for development and daily work) and **Windows** (for gaming, Adobe/Office apps, or Windows-only software). You finish compiling a report and exporting a couple of charts on Linux, and you also want to carry over a link and quick reminder to submit them from Windows—without mounting NTFS partitions, emailing yourself, or reaching for a USB drive.

**1. Before rebooting out of Linux:**

```bash
# Leave a note for yourself on Windows
python src/main.py -w "Upload final-report.pdf to the portal: https://example.com/submit"

# Copy the files into your outgoing postbox
python src/main.py -u ~/Documents/final-report.pdf ~/Pictures/chart.png

# Commit and push everything to your private Git repo
python src/main.py -s
```

**2. After booting into Windows:**

```bash
# Pull the latest notes and files (skip this step if you added -r to autostart)
python src/main.py -r

# Open the shared folder in File Explorer to grab your files and read message.md
python src/main.py -o
```

Your note is waiting at `<SHARE_PATH>/messageboard/posix/message.md`, and your files are in `<SHARE_PATH>/postbox/posix/`. When you later send something back from Windows, it goes into the `nt/` subfolders instead, keeping both sides separate and conflict-free.

## Recommended: Auto-Receive on Startup

Rather than manually running `-r` / `--receive` every time you switch OSes, **it is strongly recommended to add the receive command to your OS startup / login commands**. That way, any notes or files you pushed before rebooting are automatically pulled as soon as you log in.

> **Tip:** Make sure your autostart entry sets the **working directory** to the `criss-crOS` project root (where `.env` lives), uses your virtual environment's Python binary if applicable, and that Git can pull non-interactively (via SSH keys or a credential helper).

### Windows

- **Task Scheduler (recommended):**
  1. Open **Task Scheduler** → **Create Basic Task** (e.g., `criss-crOS Receive`).
  2. Set the trigger to **When I log on** (optionally enable a short delay, such as 10–15 seconds, so networking is ready).
  3. Set the action to **Start a program**:
     - **Program/script:** `C:\path\to\criss-crOS\.venv\Scripts\pythonw.exe` *(use `pythonw.exe` to run silently without a console window, or `python.exe` if you prefer to see output)*
     - **Add arguments:** `src\main.py -r`
     - **Start in:** `C:\path\to\criss-crOS`
- **Startup Folder alternative:** Press `Win + R`, run `shell:startup`, and add a `.bat` script (or shortcut with **Start in** set to `C:\path\to\criss-crOS`):
  ```bat
  @echo off
  cd /d C:\path\to\criss-crOS
  .venv\Scripts\python.exe src\main.py -r
  ```

### Linux

- **Desktop Autostart (GNOME, KDE Plasma, XFCE, etc.):** Create `~/.config/autostart/criss-cros-receive.desktop`:
  ```ini
  [Desktop Entry]
  Type=Application
  Name=criss-crOS Receive
  Path=/path/to/criss-crOS
  Exec=/path/to/criss-crOS/.venv/bin/python src/main.py -r
  Terminal=false
  ```
- **Window managers / `systemd`:** You can alternatively launch it via your WM startup config (e.g., `exec-once` in Hyprland or `exec` in Sway/i3, changing into `/path/to/criss-crOS` first) or a `systemd --user` oneshot service with `WorkingDirectory=/path/to/criss-crOS`.

### macOS

- Add a `launchd` user agent plist under `~/Library/LaunchAgents/` with `RunAtLoad` set to `true` and `WorkingDirectory` set to `/path/to/criss-crOS`, running `/path/to/criss-crOS/.venv/bin/python src/main.py -r` (or trigger a wrapper script from **System Settings → General → Login Items**).

## Project Structure

```text
criss-crOS/
├── .agents/
│   └── skills/
│       └── criss-cros/      # Bundled agent skill (SKILL.md + scripts)
├── src/
│   ├── main.py              # CLI entry point (argparse) and .env configuration
│   ├── git_api/
│   │   ├── __init__.py
│   │   └── git_api.py       # GitHandler wrapper around the git CLI via subprocess
│   └── postbox/
│       ├── __init__.py
│       └── postbox.py       # PostBox for messageboard, file uploads, temp-key resets, and opening the share folder
├── criss-cros.skill         # Packaged skill archive for portable import
├── requirements.txt         # Python dependencies
├── thought.md               # Early design notes and planned ideas
└── README.md
```

## Agent Skill

This repository includes an agent skill at `.agents/skills/criss-cros/SKILL.md` (and a packaged archive at `criss-cros.skill`) containing setup instructions, CLI usage, and the bundled `scripts/` and `requirements.txt` so AI coding agents can initialize and operate `criss-crOS` automatically.

## Notes

- **Local staging before push:** `-w` and `-u` only write to your local share folder. Run `-s` / `--send` afterward to commit and push changes.
- **`.env` location:** `SHARE_PATH` is read from and written to `.env` in the current working directory, so invoke `src/main.py` from the same directory where `.env` is stored.
- **OS grouping:** Subfolders are keyed by `os.name`, which separates Windows (`nt`) from Unix-like systems (`posix`). Dual-booting two POSIX systems (such as Linux and macOS) writes to the same `posix/` subfolder.
