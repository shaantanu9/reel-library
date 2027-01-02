#!/usr/bin/env python3
"""Post the next ready videos of one channel to YouTube, through the official API.

  post_youtube.py --channel myind                      show what would go up; nothing is sent
  post_youtube.py --channel myind --go --synthetic true --privacy public
  post_youtube.py --channel myind --video <id> --go …   one chosen video

For each video: claim -> download (checked) -> upload -> subtitles -> posted, with the link in the record.
A video with `planned_for` waits for its day, goes up a day early and is made public by YouTube at that time.
It keeps to the channel's daily_cap, never touches a video on hold, and stops at YouTube's own daily limit.
The upload itself is the youtube-upload-api skill's upload.py (one sign-in per channel:
`upload.py auth --channel <channel id>`). YouTube has no API for collaborators, so the names to
invite in YouTube Studio are printed after each upload.
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reel_lib as rl  # noqa: E402

UPLOAD = Path(os.environ.get("REEL_YT_UPLOAD", "~/.claude/skills/youtube-upload-api/upload.py")).expanduser()
PYTHON = Path(os.environ.get("REEL_YT_PYTHON", "~/.local/share/yt-upload/venv/bin/python")).expanduser()
AGENT = "post-youtube"
AHEAD = rl.dt.timedelta(hours=26)   # a day, and a little for a run that starts late


def lib(*args: str) -> str:
    p = subprocess.run([sys.executable, str(Path(rl.__file__)), *args], capture_output=True, text=True)
    if p.returncode:
        raise RuntimeError(p.stderr.strip() or p.stdout.strip())
    return p.stdout.strip()


def yt(*args: str) -> tuple[int, str]:
    p = subprocess.run([str(PYTHON), str(UPLOAD), *args], capture_output=True, text=True)
    return p.returncode, (p.stdout + p.stderr).strip()


def right_channel(channel: str, handle: str) -> None:
    """Google's sign-in lets a person pick the wrong channel, so ask YouTube which one is connected."""
    code, out = yt("whoami", "--channel", channel)
    m = re.search(r'"customUrl":\s*"([^"]*)"', out)
    if code or not m:
        rl.die(f"{channel} is not connected: run `upload.py auth --channel {channel}` and pick {handle}. {out[-200:]}")
    if m[1].lower().lstrip("@") != handle.lower().lstrip("@"):
        rl.die(f"{channel} is connected to {m[1]}, not {handle}. Nothing sent. Sign in again and pick {handle}")


def title_key(v: dict) -> str:
    return " ".join(v["captions"]["youtube"]["title"].casefold().split())


def off_air(d: Path, v: dict, ch: dict) -> str:
    """The first of the channel's `not_running` words this video uses in its title, caption or script, or ''."""
    text = v["title"] + "\n" + "\n".join(v["captions"]["youtube"].values())
    if v.get("script") and (d / v["script"]).is_file():
        text += "\n" + (d / v["script"]).read_text(encoding="utf-8")
    return next((w for w in ch.get("not_running") or [] if w.casefold() in text.casefold()), "")


def go_live(v: dict) -> rl.dt.datetime | None:
    """The record's `planned_for` (a time with its zone), or None to go up at once."""
    when = (v["platforms"].get("youtube") or {}).get("planned_for")
    if not when:
        return None
    t = rl.dt.datetime.fromisoformat(when)
    return t if t.tzinfo else rl.die(f"{v['id']}: planned_for needs its time zone, like 2027-01-04T18:00:00+05:30")


def too_early(v: dict, ahead: rl.dt.timedelta) -> bool:
    """Uploaded at most a day ahead: YouTube then makes it public by itself, with this computer off."""
    t = go_live(v)
    return bool(t) and t - rl.dt.datetime.now(rl.dt.timezone.utc) > ahead


def pick(channel: str, ch: dict, wanted: str | None, limit: int | None, ahead: rl.dt.timedelta = AHEAD) -> list[tuple[Path, dict]]:
    vids = rl.videos(channel)
    today = rl.dt.date.today().isoformat()
    used = sum((v["platforms"].get("youtube") or {}).get("claimed_at", "")[:10] == today
               for _, v in vids if (v["platforms"].get("youtube") or {}).get("claimed_at"))
    # videos another job has claimed for later use the same YouTube daily limit, so they go first
    waiting = sum((v["platforms"].get("youtube") or {}).get("status") == "scheduled" for _, v in vids)
    free = max(0, int(ch["platforms"]["youtube"].get("daily_cap", 1)) - max(used, waiting))
    ready = [(d, v) for d, v in vids if (v["platforms"].get("youtube") or {}).get("status") == "ready" and not too_early(v, ahead)]
    # vertical first (Shorts), then the highest `priority` in video.json (none = 0), then oldest first; the wide twin of a vertical video has the same title and is left out
    ready.sort(key=lambda dv: (dv[1]["media"].get("width", 0) > dv[1]["media"].get("height", 0),
                              -(dv[1].get("priority") or 0), dv[1]["created"]))
    stopped = [(v["id"], w) for d, v in ready if (w := off_air(d, v, ch))]
    for vid, w in stopped:
        print(f"left out {vid}: it talks about \"{w}\", which is not running")
    ready = [dv for dv in ready if dv[1]["id"] not in {x[0] for x in stopped}]
    if wanted:
        ready = [dv for dv in ready if dv[1]["id"] == wanted]
        if not ready:
            rl.die(f"{wanted} is not ready on YouTube (posted, on hold, about something not running, or not in {channel}, or planned for a later day)")
    else:
        seen, fresh = {title_key(v) for _, v in vids if v["platforms"].get("youtube", {}).get("status") in ("posted", "scheduled")}, []
        for d, v in ready:   # the same title twice on one channel looks like spam to YouTube
            if title_key(v) not in seen:
                seen.add(title_key(v))
                fresh.append((d, v))
        ready = fresh
    return ready[:min(free, limit or free)]


def post(d: Path, v: dict, a, save: list[str]) -> bool:
    """True to go on with the next video; False to stop the run."""
    cap = v["captions"]["youtube"]
    lib("claim", v["id"], "youtube", "--agent", AGENT, *save)
    out, later = "", None
    try:
        path = lib("fetch", v["id"]).splitlines()[-1]
        t = go_live(v)
        later = t if a.privacy == "public" and t and t > rl.dt.datetime.now(rl.dt.timezone.utc) + rl.dt.timedelta(minutes=15) else None
        args = ["upload", "--channel", a.channel, "--file", path, "--title", cap["title"],
                "--description", cap["description"], "--privacy", "private" if later else a.privacy, "--made-for-kids", "false",
                "--synthetic", a.synthetic, "--tags", cap.get("tags") or ",".join(t.lstrip("#") for t in v.get("hashtags") or [])]
        if later:
            args += ["--publish-at", later.isoformat()]
        if cap.get("category"):
            args += ["--category", str(cap["category"])]
        if v.get("language"):
            args += ["--language", v["language"]]
        code, out = yt(*args)
    except RuntimeError as exc:
        code, out = 1, str(exc)
    m = re.search(r"https://youtu\.be/([\w-]+)", out)
    if not m:   # nothing reached YouTube
        limit = "uploadLimitExceeded" in out or "quotaExceeded" in out
        lib("fail", v["id"], "youtube", "--reason", "daily limit" if limit else (out.splitlines() or ["no answer"])[0][:200], *save)
        if limit:
            lib("retry", v["id"], "youtube", *save)
            print(f"STOPPED at YouTube's daily limit; {v['id']} is ready again for tomorrow")
            return False
        print(f"FAILED {v['id']}: {out[:300]}")
        return True
    lib("posted", v["id"], "youtube", "--url", m[0], *save)
    print(f"{f'goes public {later:%d %b %H:%M}' if later else a.privacy}: {m[0]}  {cap['title']}")
    if code:
        print(f"  uploaded, but the uploader also said: {out[-200:]}")
    if v.get("subtitles"):
        code, out = yt("captions", "--channel", a.channel, "--video", m[1], "--file", str(d / v["subtitles"]),
                       "--language", v.get("language") or "en")
        print("  subtitles added" if not code else f"  subtitles not added: {out[-160:]}")
    names = [c["handle"] for c in rl.collaborators(a.channel, "youtube")]
    if names:
        print(f"  invite in Studio > Details > Collaboration: {', '.join(names)}")
    return True


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--channel", required=True)
    ap.add_argument("--video")
    ap.add_argument("--max", type=int)
    ap.add_argument("--ahead", type=int, metavar="HOURS", help="take planned videos this far ahead (normally 26)")
    ap.add_argument("--privacy", choices=("private", "unlisted", "public"), default="private")
    ap.add_argument("--synthetic", choices=("true", "false"), help="YouTube's realistic AI-content label; needed with --go")
    ap.add_argument("--go", action="store_true")
    ap.add_argument("--no-commit", action="store_true", help="change the records without committing and pushing them")
    a = ap.parse_args(argv)
    ch = rl.channels().get(a.channel) or rl.die(f"unknown channel {a.channel}")
    if "youtube" not in ch["platforms"]:
        rl.die(f"{a.channel} has no youtube account in its channel.json")
    todo = pick(a.channel, ch, a.video, a.max, rl.dt.timedelta(hours=a.ahead) if a.ahead else AHEAD)
    if not a.go:
        for _, v in todo:
            print(f"would post {v['id']}: {v['captions']['youtube']['title']}")
        print(f"{len(todo)} video(s); nothing sent. Add --go to post.")
        return
    if not a.synthetic:
        rl.die("--go needs --synthetic true|false")
    if not ch["platforms"]["youtube"].get("handle"):
        rl.die(f"{a.channel} has no YouTube handle yet: make the channel, then `reel_lib.py channel {a.channel} --youtube @handle`")
    right_channel(a.channel, ch["platforms"]["youtube"]["handle"])
    save = [] if a.no_commit else ["--commit", "--push"]
    for d, v in todo:
        if not post(d, v, a, save):
            break


if __name__ == "__main__":
    main()
