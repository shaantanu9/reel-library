#!/usr/bin/env python3
"""Build the public page: `build_site.py <out dir> [--local]`. --local also plays files not uploaded yet, on this computer only.
 Copies site/, the records and posters, and writes data.json.
GitHub Pages runs it on every push (.github/workflows/pages.yml), so the page always shows the current state."""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reel_lib as rl  # noqa: E402

KEEP = {"video.json", "script.md", "subs.srt", "poster.jpg"}


def main(out: Path, local: bool = False) -> None:
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(rl.ROOT / "site", out)
    chs = rl.channels()
    rows = []
    for d, v in rl.videos():
        rel = d.relative_to(rl.ROOT)
        (out / rel).mkdir(parents=True)
        for f in d.iterdir():
            if f.name in KEEP:
                shutil.copy2(f, out / rel / f.name)
        m = v["media"]
        if local and not m.get("url") and (d / "video.mp4").is_file():
            (out / rel / "video.mp4").symlink_to(d / "video.mp4")
            m = {**m, "url": f"{rel.as_posix()}/video.mp4"}
        rows.append({"id": v["id"], "dir": rel.as_posix(), "ch": v["channel"], "title": v["title"], "lang": v.get("language"),
                     "s": m.get("duration_s"), "w": m.get("width"), "h": m.get("height"), "mb": round(m["bytes"] / 1e6, 1),
                     "url": m.get("url"), "poster": v.get("poster"), "script": v.get("script"), "subs": v.get("subtitles"),
                     "status": {p: s["status"] for p, s in v["platforms"].items()},
                     "links": {p: s["post_url"] for p, s in v["platforms"].items() if s.get("post_url")}})
    data = {"updated": rl.now_iso(), "library": rl.library_repo(), "store": rl.store_repo(),
            "channels": {c: {"name": x["name"], "about": x.get("about"), "website": x.get("website"),
                             "accounts": {p: y.get("handle") for p, y in x["platforms"].items()},
                             "collaborators": x.get("collaborators") or []} for c, x in chs.items()},
            "videos": rows}
    (out / "data.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    (out / ".nojekyll").touch()
    print(json.dumps({"out": str(out), "videos": len(rows), "channels": len(chs)}))


if __name__ == "__main__":
    args = [x for x in sys.argv[1:] if x != "--local"]
    if len(args) != 1:
        rl.die("usage: build_site.py <out dir> [--local]")
    main(Path(args[0]).resolve(), "--local" in sys.argv)
