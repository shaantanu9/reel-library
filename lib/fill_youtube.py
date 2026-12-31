#!/usr/bin/env python3
"""Fill in videos the owner uploaded by hand in YouTube Studio (file name = the record's id, saved as Private).

  fill_youtube.py --channel vyblyst            show the matches; nothing is changed
  fill_youtube.py --channel vyblyst --go       title, description, tags, language, AI label, public; then subtitles
  fill_youtube.py --channel vyblyst --go --no-subs     50 units a video instead of 450 (10,000 a day for all channels)

Only private videos whose title is still the file name are touched, and only when the length agrees with the record.
A video YouTube is still processing is left for the next run. Checked before this was written: post_youtube.py
(uploads itself, cannot adopt a video) and upload.py set-description (no status, no matching).
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import post_youtube as py  # noqa: E402
import reel_lib as rl  # noqa: E402

key = lambda s: re.sub(r"[^a-z0-9]", "", re.sub(r"\.mp4$", "", s.lower()))  # noqa: E731  Studio may change - and _ to spaces


def seconds(iso: str) -> int:
    m = re.fullmatch(r"P(?:(\d+)D)?(?:T(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?)?", iso or "")
    return sum(int(x or 0) * n for x, n in zip(m.groups(), (86400, 3600, 60, 1))) if m else 0


def match(videos: list[dict], records: list[tuple[Path, dict]]) -> tuple[list, list[str]]:
    """-> ([(youtube video, folder, record)], [why something was left alone])"""
    recs, out, notes, used = {key(v["id"]): (d, v) for d, v in records}, [], [], set()
    for y in videos:
        hit = recs.get(key(y["snippet"]["title"]))
        if not hit or y["status"]["privacyStatus"] != "private":
            continue
        d, v = hit
        long, st = seconds(y["contentDetails"].get("duration")), v["platforms"]["youtube"]["status"]
        why = ("uploaded twice" if v["id"] in used else f"the record is already {st}" if st != "ready" else
               "YouTube is still processing it" if y["status"].get("uploadStatus") != "processed" or not long else
               f"{long}s on YouTube, {v['media']['duration_s']}s here" if abs(long - v["media"]["duration_s"]) > 2 else "")
        if why:
            notes.append(f"left {y['id']} {v['id']}: {why}"); continue
        used.add(v["id"]); out.append((y, d, v))
    return out, notes


def body(y: dict, v: dict) -> dict:
    cap, lang = v["captions"]["youtube"], v.get("language") or "en"
    tags = cap.get("tags") or ",".join(t.lstrip("#") for t in v.get("hashtags") or [])
    return {"id": y["id"], "snippet": {"title": cap["title"], "description": cap["description"], "categoryId": "28",
                                       "tags": [t.strip() for t in tags.split(",") if t.strip()],
                                       "defaultLanguage": lang, "defaultAudioLanguage": lang},
            "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False, "containsSyntheticMedia": True,
                       "embeddable": True, "license": "youtube", "publicStatsViewable": True}}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--channel", required=True); ap.add_argument("--go", action="store_true")
    ap.add_argument("--no-subs", action="store_true"); ap.add_argument("--max", type=int)
    a = ap.parse_args()
    sys.path.insert(0, str(py.UPLOAD.parent))
    import upload as u
    ch = rl.channels()[a.channel]
    py.right_channel(a.channel, ch["platforms"]["youtube"]["handle"])
    yt = u._youtube(u._load_creds(a.channel)[0])
    pl = yt.channels().list(part="contentDetails", mine=True).execute()["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, page = [], None
    while True:
        r = yt.playlistItems().list(part="contentDetails", playlistId=pl, maxResults=50, pageToken=page).execute()
        ids += [i["contentDetails"]["videoId"] for i in r["items"]]; page = r.get("nextPageToken")
        if not page or len(ids) >= 200: break
    get = lambda some, part: [v for n in range(0, len(some), 50) for v in yt.videos().list(part=part, id=",".join(some[n:n + 50])).execute()["items"]]  # noqa: E731
    todo, notes = match(get(ids, "snippet,status,contentDetails"), rl.videos(a.channel))
    print(*notes, sep="\n")
    for y, d, v in todo[:a.max]:
        if not a.go:
            print(f"would fill {y['id']}: {v['captions']['youtube']['title']}"); continue
        want = body(y, v)
        py.lib("claim", v["id"], "youtube", "--agent", "fill-youtube", "--commit", "--push")   # so the daily job can't upload it too
        yt.videos().update(part="snippet,status", body=want).execute(); u._ledger("videos.update", a.channel)
        now = get([y["id"]], "snippet,status")[0]
        bad = [k for part in ("snippet", "status") for k in want[part] if k not in ("tags", "containsSyntheticMedia")
               and now[part].get(k) != want[part][k]]     # YouTube does not send the AI label back
        if bad or len(now["snippet"].get("tags") or []) != len(want["snippet"]["tags"]):
            print(f"CHECK {y['id']} {v['id']}: YouTube kept other values for {bad or 'tags'}")
        if now["status"]["privacyStatus"] != "public":
            continue        # stays claimed: somebody has to look
        py.lib("posted", v["id"], "youtube", "--url", f"https://youtu.be/{y['id']}", "--commit", "--push")
        subs = ""
        if v.get("subtitles") and not a.no_subs:
            p = subprocess.run([str(py.PYTHON), str(py.UPLOAD), "captions", "--channel", a.channel, "--video", y["id"], "--file",
                                str(d / v["subtitles"]), "--language", v.get("language") or "en"], capture_output=True, text=True)
            subs = "  + subtitles" if not p.returncode else f"  subtitles not added: {(p.stdout + p.stderr)[-140:]}"
        print(f"public: https://youtu.be/{y['id']}  {want['snippet']['title']}{subs}", flush=True)
    print(f"{len(todo)} matched, {len(notes)} left alone")


if __name__ == "__main__":
    main()
