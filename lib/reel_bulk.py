#!/usr/bin/env python3
"""Add many finished videos at once, from a manifest.

  reel_bulk.py add manifest.json [--commit]   file every video (skips files already in the library)
  reel_bulk.py posters [--channel X] [--jobs 3]          make a small poster.jpg where one is missing

The manifest is a JSON list. Per item: channel, video, title (needed); slug, day, lang, caption,
hashtags (list), links (name -> url), script (text), subs (path), source, hold (reason) and
posted (platform -> url: it is already public there, so it must never be queued again).
Uploading is `reel_lib.py store --channel X --jobs 3`, which checks every file on GitHub.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reel_lib as rl  # noqa: E402


def make_poster(video: Path, out: Path, duration: float) -> bool:
    """One frame, 270 px wide, from 40% in: past the opening fade, before the end card."""
    if not shutil.which("ffmpeg"):
        return False
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-threads", "1", "-ss", f"{duration * 0.4:.2f}", "-i", str(video),
                        "-frames:v", "1", "-vf", "scale='if(gt(iw,ih),480,270)':-2", "-q:v", "6", str(out)],
                       capture_output=True, timeout=120)
    return r.returncode == 0 and out.is_file()


def problems(items: list[dict], chs: dict) -> list[str]:
    errs = []
    for n, i in enumerate(items):
        who = f"#{n} {Path(i.get('video') or '?').name}"
        for k in ("channel", "video", "title"):
            if not i.get(k):
                errs.append(f"{who}: no {k}")
        if i.get("channel") and i["channel"] not in chs:
            errs.append(f"{who}: unknown channel {i['channel']}")
        if i.get("video") and not Path(i["video"]).expanduser().is_file():
            errs.append(f"{who}: no such file")
        if len(i.get("title") or "") > 100:
            errs.append(f"{who}: title over 100 characters")
        if set(i.get("posted") or {}) - set((chs.get(i.get("channel")) or {}).get("platforms", {})):
            errs.append(f"{who}: posted on a platform its channel does not have")
    return errs


def file_one(i: dict, ch: dict, src: Path, digest: str, taken: set[str]) -> Path:
    day = i.get("day") or rl.dt.date.fromtimestamp(src.stat().st_mtime).isoformat()
    base = name = f"{day}_{rl.slugify(i.get('slug') or src.stem)}"
    n = 2
    folder = rl.ROOT / "channels" / ch["id"] / "videos" / name
    while name in taken or folder.exists():
        name = f"{base}-{n}"
        folder, n = folder.with_name(name), n + 1
    taken.add(name)
    folder.mkdir(parents=True)
    rl.clone(src, folder / "video.mp4")
    media = {"file": "video.mp4", "url": None, "sha256": digest, "bytes": src.stat().st_size, **rl.probe(src)}
    if i.get("subs"):
        shutil.copy2(Path(i["subs"]).expanduser(), folder / "subs.srt")
    if i.get("script"):
        (folder / "script.md").write_text(f"# Script: {i['title']}\n\n{i['script'].strip()}\n", encoding="utf-8")
    poster = make_poster(folder / "video.mp4", folder / "poster.jpg", media.get("duration_s") or 1)
    links = i.get("links") or {}
    plats = {}
    for p in ch["platforms"]:
        url = (i.get("posted") or {}).get(p)
        plats[p] = {"status": "posted" if url else "hold" if i.get("hold") else "ready", "planned_for": None,
                    "claimed_by": None, "claimed_at": None, "post_url": url, "posted_at": None,
                    "error": None if url else i.get("hold")}
    v = {"schema": 1, "id": f"{ch['id']}-{name.replace('_', '-')}", "channel": ch["id"], "title": i["title"],
         "language": i.get("lang") or ch.get("language"), "created": rl.now_iso(),
         "source": {"tool": i.get("source") or "import", "run": src.parent.name, "template": None},
         "media": media, "script": "script.md" if i.get("script") else None,
         "poster": "poster.jpg" if poster else None, "subtitles": "subs.srt" if i.get("subs") else None,
         **rl.build_captions(ch, {"caption": i.get("caption"), "hashtags": i.get("hashtags")}, i["title"], links),
         "links": links, "engagement": {}, "platforms": plats}
    (folder / "caption.md").write_text(rl.caption_md(v), encoding="utf-8")
    rl.write_json(folder / "video.json", v)   # last: a folder without it is a half-made one
    return folder


def cmd_add(a) -> None:
    items, chs = json.loads(Path(a.manifest).read_text()), rl.channels()
    errs = problems(items, chs)
    if errs:
        rl.die("nothing added:\n" + "\n".join(errs))
    have = {v["media"]["sha256"]: v["id"] for _, v in rl.videos()}
    todo, skipped = [], 0
    for i in items:
        src = Path(i["video"]).expanduser().resolve()
        digest = rl.sha256(src)
        if digest in have:
            skipped += 1
            continue
        have[digest] = "in this run"
        todo.append((i, src, digest))
    taken: set[str] = set()
    folders, failed = [], []
    with rl.locked():
        for i, src, digest in todo:   # names are given out in order
            try:
                folders.append(file_one(i, chs[i["channel"]], src, digest, taken))
            except (OSError, subprocess.SubprocessError, ValueError) as exc:
                failed.append(f"{src.name}: {exc}")
        if a.commit:
            for c in sorted({f.parent.parent.name for f in folders}):
                mine = [f for f in folders if f.parent.parent.name == c]
                rl.git_commit(mine, f"add: {len(mine)} {c} videos with scripts and captions")
    print(json.dumps({"added": len(folders), "already_there": skipped, "failed": failed}, indent=2))
    sys.exit(1 if failed else 0)


def cmd_posters(a) -> None:
    todo = [(d, v) for d, v in rl.videos(a.channel) if not v.get("poster")]

    def one(dv):
        d, v = dv
        src = d / "video.mp4"
        where = str(src) if src.is_file() else v["media"].get("url")
        if where and make_poster(where, d / "poster.jpg", v["media"].get("duration_s") or 1):
            v["poster"] = "poster.jpg"
            rl.write_json(d / "video.json", v)
            return True
        return False

    with ThreadPoolExecutor(a.jobs) as ex:
        made = sum(ex.map(one, todo))
    print(json.dumps({"made": made, "missing": len(todo) - made}))


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("add")
    p.add_argument("manifest")
    p.add_argument("--commit", action="store_true")
    p.set_defaults(fn=cmd_add)
    p = sub.add_parser("posters")
    p.add_argument("--channel")
    p.add_argument("--jobs", type=int, default=3)
    p.set_defaults(fn=cmd_posters)
    a = ap.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
