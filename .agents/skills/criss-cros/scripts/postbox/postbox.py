import os, sys, subprocess, shutil, tempfile
from pathlib import Path

MESSAGE_DIR = "messageboard"
POSTBOX_DIR = "postbox"
KEY_PREFIX = "criss-crOS"

class PostBox:
    def __init__(self, folder_path: str | Path):
        self.folder = Path(folder_path)
        self.message_dir = self.folder / MESSAGE_DIR / os.name
        self.postbox_dir = self.folder / POSTBOX_DIR / os.name
        tmp = Path(tempfile.gettempdir())
        self.message_key = tmp / f"{KEY_PREFIX}-message.key"
        self.postbox_key = tmp / f"{KEY_PREFIX}-postbox.key"

    def _rm_rf_content(self, path: Path):
        for item in path.iterdir():
            if item.is_dir():
                shutil.rmtree(item)
            else:
                item.unlink()

    def _handle_key(self, directory: Path, key_file: Path):
        directory.mkdir(parents=True, exist_ok=True)
        if not key_file.exists():
            self._rm_rf_content(directory)
            key_file.touch()

    def write_message(self, message: str):
        self._handle_key(self.message_dir, self.message_key)
        with (self.message_dir / "message.md").open("a") as f:
            f.write(f"\n {message} \n\n")

    def upload_file(self, path: Path):
        self._handle_key(self.postbox_dir, self.postbox_key)
        shutil.copy2(path, self.postbox_dir)

    def open_folder(self):
        path = str(self.folder)
        if sys.platform == "win32":
            os.startfile(path)
        elif sys.platform == "darwin":
            subprocess.run(["open", path])
        else:
            subprocess.run(["xdg-open", path])
