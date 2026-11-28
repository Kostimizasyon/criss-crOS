# criss-crOS

A lightweight Python CLI for communicating and transferring files between dual-booted OSes via a separate private GitHub data repo.

## Core Principles
- **Separate data repo (Option B):** `criss-crOS` is the CLI tool; it operates on a separate local clone of a private GitHub repo (configured via `~/.crisscros.json`, `CRISSCROS_REPO`, or `--repo`).

- **Always sync first:** Run `git pull --rebase` on any call to the app before reading or writing.

- **OS-aware:** Tag messages/commits with the current OS (`platform.system()`).

## Architecture (`src/`)
- `src/main.py` — CLI entry point (`argparse`).
- `src/git_api/git.py` — `subprocess` wrappers for `git pull --rebase`, `git add`, `git commit`, and `git push`.
- `src/messageboard/` — Reads/writes date-stamped messageboard files (`<repo>/messageboard/YYYY-MM-DD.md`).
- `src/postbox/` — Exports/manages files in `<repo>/postbox/`.

## Planned CLI Operations
- `init <path>` — Save the local path to the private data repo.
- `-r` / `--read` — Pull and display today's (or `--date YYYY-MM-DD`) messageboard, plus list files in `postbox/`.
- `-w` / `--write <message>` — Pull, append `[HH:MM | <OS>] <message>` to today's board, commit, and push.
- `-u` / `--upload <file>` — Pull, copy `<file>` into `<repo>/postbox/`, commit, and push.
- *(TBD)* `-g` / `--get <filename>` & `--rm <filename>` — Copy a file out of `postbox/` or remove it once received.
