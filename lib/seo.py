#!/usr/bin/env python3
"""Write search-based titles, descriptions and tags into a channel's video records.

  seo.py <channel>          show what would change
  seo.py <channel> --go     write it (never touches a posted or claimed video)

The words come from channels/<channel>/seo.json: one entry per video (the id without channel and date), made from what
people type into YouTube search. `about_tail` is the part every description of one language ends with.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reel_lib as rl  # noqa: E402

import json  # noqa: E402


def problems(title: str, description: str, tags: str) -> list[str]:
    """YouTube's own limits."""
    cost = sum(len(t) + 3 if " " in t else len(t) + 1 for t in tags.split(", "))
    return [m for bad, m in ((len(title) > 100, f"title {len(title)} > 100"), (len(description.encode()) > 5000, "description > 5000 bytes"),
                             (cost > 500, f"tags {cost} > 500"), (re.search(r"[<>]", title + description), "has < or >")) if bad]


def main(argv: list[str]) -> int:
    channel, go = argv[0], "--go" in argv
    seo = json.loads((rl.ROOT / "channels" / channel / "seo.json").read_text(encoding="utf-8"))
    used, bad, changed = set(), 0, 0
    for d, v in rl.videos(channel):
        key = re.sub(rf"^{channel}-\d{{4}}-\d\d-\d\d-", "", v["id"])
        new, y = seo["videos"].get(key), v["platforms"].get("youtube") or {}
        if not new:
            if y.get("status") == "ready":
                print(f"no words yet: {v['id']}")
            continue
        used.add(key)
        if y.get("status") in ("posted", "scheduled"):
            continue
        cap = {"title": new["title"], "description": new["about"] + "\n\n" + seo["about_tail"][v.get("language") or "en"], "tags": new["tags"]}
        for p in problems(**cap):
            print(f"PROBLEM {v['id']}: {p}")
            bad += 1
        if v["captions"].get("youtube") != cap:
            changed += 1
            print(f"{v['id']}: {cap['title']}")
            if go and not bad:
                v["captions"]["youtube"] = cap
                (d / "video.json").write_text(json.dumps(v, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for k in seo["videos"].keys() - used:
        print(f"PROBLEM no video called {k}")
        bad += 1
    print(f"{changed} video(s) {'changed' if go and not bad else 'would change'}, {bad} problem(s)")
    return bool(bad)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1:]))
