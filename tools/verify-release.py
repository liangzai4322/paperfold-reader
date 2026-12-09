"""Check a published Pages manifest and APK against the current Git checkout."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from zipfile import ZipFile

root = Path(__file__).resolve().parents[1]
def git(*args):
    return subprocess.check_output(["git", *args], cwd=root, text=True).strip()

head = git("rev-parse", "HEAD")
remote = git("ls-remote", "origin", "refs/heads/main").split()[0]
if head != remote or git("status", "--porcelain", "--", "docs"):
    sys.exit("Checkout differs from published main")
manifest = json.loads(subprocess.check_output(["curl", "-fsSL", "https://liangzai4322.github.io/paperfold-reader/android-update.json"]))
if manifest != json.loads((root / "docs/android-update.json").read_text()):
    sys.exit("Pages manifest differs from checkout")
apk = Path(sys.argv[1])
if hashlib.sha256(apk.read_bytes()).hexdigest() != manifest["sha256"] or apk.stat().st_size != manifest["size"]:
    sys.exit("APK differs from manifest")
with ZipFile(apk) as archive:
    for path in (root / "docs").rglob("*"):
        if path.is_file() and path.name not in {".nojekyll", "android-update.json"}:
            if archive.read("assets/reader/" + path.relative_to(root / "docs").as_posix()) != path.read_bytes():
                sys.exit("Bundled asset differs: " + path.name)
print(head, manifest["versionName"], manifest["versionCode"], manifest["sha256"])
