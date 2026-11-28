import sys
import argparse
from pathlib import Path
from postbox import PostBox
from git_api import GitHandler
from dotenv import set_key, get_key, load_dotenv

SHARE_PATH= "SHARE_PATH"

parser = argparse.ArgumentParser()

group = parser.add_mutually_exclusive_group(required=True)

group.add_argument("-r", "--receive", action="store_true",    help="Receive the shared files from the other recipient")
group.add_argument("-s", "--send",    action="store_true",    help="Upload the folder's changes to the recipient")
group.add_argument("-w", "--write",   type=str,               help="Write a message to the other recipient")
group.add_argument("-u", "--upload",  type=Path, nargs="+",   help="Upload one or more files to the other recipient")
group.add_argument("-p", "--path",    type=Path,              help="Mark the path for the folder to share, should be an absolute path")
group.add_argument("-o","--open-folder",action="store_true", help="Open the saved folder inside of the file explorer of the OS")

args = parser.parse_args()

load_dotenv()

saved_path = get_key(".env", SHARE_PATH)

if args.path:
    if saved_path is not None:
        print(f"You already have a saved path:\n{saved_path}")
        if input("Overwrite it? (y/N): ").lower() != "y":
            sys.exit("Cancelled.")

    new_path = args.path.expanduser().resolve()
            
    if not new_path.exists():
        if input(f"{new_path} does not exist. Create it? (y/N): ").lower() != "y":
            sys.exit("Cancelled.")
        try:
            new_path.mkdir(parents=True)
        except Exception as e:
            sys.exit(f"Could not create {new_path}: {e}")
    elif not new_path.is_dir():
        sys.exit(f"{new_path} is not a directory")

    set_key(".env", SHARE_PATH, str(new_path))
    sys.exit(f"Set {new_path} as the share folder!")

if saved_path is None:
    sys.exit("No path defined, please use the -p flag to define a path")

path = saved_path
git = GitHandler(path=path)
box = PostBox(folder_path=path)

if args.receive:
    git.pull()
elif args.send:
    git.send_all()
elif args.write:
    message = args.write
    box.write_message(message)
elif args.upload:
    for f in args.upload:
        f = f.expanduser().resolve()
        if not f.exists():
            sys.exit(f"{f} does not exist on your pc")
        box.upload_file(f)
elif args.open_folder:
    box.open_folder()
