"""Check the committed picture using only the Python standard library."""
import hashlib
from rack10 import ROOT, inventory


def fingerprint():
    digest = hashlib.sha256()
    for path in sorted([*ROOT.glob("*.toml"), ROOT / "viewer.html", ROOT / "finish.glsl", *ROOT.glob("cad/*.py"), *ROOT.glob("x10sdv/*.py"), *ROOT.glob("x10sdv/*.toml")]):
        digest.update(path.name.encode() + b"\0" + path.read_bytes())
    return digest.hexdigest()


if __name__ == "__main__":
    inventory()
    if b"rack-source\0" + fingerprint().encode() not in (ROOT / "current.png").read_bytes():
        raise SystemExit("Stale rack/current.png. Run rack/build.sh and commit the updated image.")
    from zipfile import ZipFile
    with ZipFile(ROOT / "viewer.zip") as bundle:
        if bundle.comment != fingerprint().encode() or bundle.testzip() or "index.html" not in bundle.namelist():
            raise SystemExit("Stale or damaged viewer.zip. Run rack/build.sh.")
