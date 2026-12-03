"""Reject private data and unexpected tracked files in the public viewer."""
import json, re, subprocess
from pathlib import Path
root = Path(__file__).resolve().parents[1]
allowed = {".gitignore", ".nojekyll", "README.md", "index.html", "manifest.webmanifest", "sw.js", "assets/icon-192.png", "assets/icon-512.png", "scripts/check-public.py", ".github/workflows/public-code-check.yml"}
tracked = set(subprocess.check_output(["git", "ls-files", "-z"], cwd=root).decode().strip("\0").split("\0"))
if tracked - allowed:
    raise SystemExit("Unexpected public files: " + ", ".join(sorted(tracked - allowed)))
html = (root / "index.html").read_text(encoding="utf-8")
m = re.search(r'<script id="seed" type="application/json">(.*?)</script>', html, re.S)
if not m or json.loads(m.group(1)) != {"version":1,"site":"","provisional":True,"groups":[],"rows":[],"records":[],"logs":[]}:
    raise SystemExit("Public seed must be empty")
for path in ["index.html", "manifest.webmanifest", "sw.js", "README.md"]:
    src = (root / path).read_text(encoding="utf-8")
    if re.search(r"data:image/[a-z]+;base64,[A-Za-z0-9+/=]{100,}|/document/d/[A-Za-z0-9_-]{15,}|/file/d/[A-Za-z0-9_-]{15,}|[0-9]+-[A-Za-z0-9_-]+\\.apps\\.googleusercontent\\.com|GOCSPX-[A-Za-z0-9_-]+", src):
        raise SystemExit("Possible private data or credential in " + path)
print("Public source checks passed")
