"""Restore the user's original adapter for local testing only."""
import argparse
import hashlib
import json
from pathlib import Path
import tempfile
from zipfile import ZipFile

MODELS=Path(__file__).resolve().parents[1]/"models"
def metadata():
    return json.loads((MODELS/"manifest.json").read_text(encoding="utf-8"))
def verify(path, spec):
    if not path.is_file():
        raise FileNotFoundError(path)
    if path.stat().st_size!=spec["bytes"] or hashlib.sha256(path.read_bytes()).hexdigest()!=spec["sha256"]:
        raise ValueError("Adapter integrity check failed: "+path.name)
def local_path():
    dest=MODELS/"local_adapter"
    for name,spec in metadata().items():
        verify(dest/name,spec)
    return dest
def restore(archive):
    dest=MODELS/"local_adapter"
    dest.mkdir(exist_ok=True)
    with ZipFile(archive) as z, tempfile.TemporaryDirectory(dir=dest) as d:
        directory=Path(d)
        for name,spec in metadata().items():
            path=directory/name
            path.write_bytes(z.read(spec["archive_member"]))
            verify(path,spec)
            if (dest/name).exists():
                verify(dest/name,spec)
        for name in metadata():
            if not (dest/name).exists():
                (directory/name).replace(dest/name)
    return local_path()
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    grp=parser.add_mutually_exclusive_group(required=True)
    grp.add_argument("--archive",type=Path)
    grp.add_argument("--verify",action="store_true")
    args=parser.parse_args()
    path=restore(args.archive) if args.archive else local_path()
    print("Local adapter verified:", path)
if __name__=="__main__":
    main()
