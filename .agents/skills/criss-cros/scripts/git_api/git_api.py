import subprocess

COMMIT_MSG = "crissed and crossed"

class GitError(Exception):
    pass

class GitHandler:
    def __init__(self, path: str):
        self.repo_path = path

    def _run(self, *args):
        out = subprocess.run(
            ["git", *args],
            cwd=self.repo_path,
            capture_output=True,
            text=True,
        )
        if out.returncode != 0:
            raise GitError(out.stderr.strip() or out.stdout.strip())
        return out.stdout

    def init(self):
        print(self._run("init"))

    def pull(self):
        print(self._run("pull"))

    def add(self, paths):
        if isinstance(paths, str):
            paths = [paths]
        elif not (isinstance(paths, list) and all(isinstance(p, str) for p in paths)):
            raise ValueError("Pass either a str or a list of strings")
        self._run("add", *paths)

    def commit(self, message=COMMIT_MSG):
        print(self._run("commit", "-m", message))

    def push(self):
        print(self._run("push"))

    def send_all(self):
        self.add(".")
        self.commit()
        self.push()

    def share_file(self, paths):
        self.add(paths)
        self.commit()
        self.push()
