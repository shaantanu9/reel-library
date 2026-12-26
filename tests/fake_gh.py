#!/usr/bin/env python3
"""Stand-in for the gh CLI: releases and the contents API on local disk.
FAKE_GH_DIR is served over HTTP by the test as https://github.com would be."""
import base64, hashlib, json, os, shutil, sys
from pathlib import Path

root = Path(os.environ["FAKE_GH_DIR"])
a = sys.argv[1:]
repo = a[a.index("--repo") + 1] if "--repo" in a else None

if a[:2] == ["release", "view"]:
    sys.exit(0 if (root / repo / "releases" / "download" / a[2]).is_dir() else 1)
if a[:2] == ["release", "create"]:
    (root / repo / "releases" / "download" / a[2]).mkdir(parents=True, exist_ok=True)
    sys.exit(0)
if a[:2] == ["release", "upload"]:
    d = root / repo / "releases" / "download" / a[2]
    if os.environ.get("FAKE_GH_FAIL_UPLOAD"):
        print("HTTP 502", file=sys.stderr); sys.exit(1)
    shutil.copy(a[3], d / Path(a[3]).name)
    sys.exit(0)
if a[0] == "api":
    path = [x for x in a[1:] if x.startswith("repos/")][0]
    if "/releases/tags/" in path:
        d = root / path[len("repos/"):].replace("/releases/tags/", "/releases/download/")
        if not d.is_dir():
            print("gh: Not Found (HTTP 404)", file=sys.stderr); sys.exit(1)
        print(json.dumps({"assets": [{"name": f.name, "digest": "sha256:" + hashlib.sha256(f.read_bytes()).hexdigest()}
                                     for f in sorted(d.iterdir())]}))
        sys.exit(0)
    f = root / "api" / path.replace("/", "_")
    if "-X" not in a:
        if not f.exists():
            print("Not Found", file=sys.stderr); sys.exit(1)
        raw = f.read_bytes()
        print(json.dumps({"sha": hashlib.sha1(raw).hexdigest(),
                          "content": base64.b64encode(raw).decode()}))
        sys.exit(0)
    fields = dict(a[i + 1].split("=", 1) for i, x in enumerate(a) if x == "-f")
    if "--input" in a:
        fields = json.loads(Path(a[a.index("--input") + 1]).read_text())
    if f.exists() and fields.get("sha") != hashlib.sha1(f.read_bytes()).hexdigest():
        print("409 sha mismatch", file=sys.stderr); sys.exit(1)
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_bytes(base64.b64decode(fields["content"]))
    print("{}"); sys.exit(0)
print("fake gh: unsupported " + " ".join(a), file=sys.stderr)
sys.exit(2)
