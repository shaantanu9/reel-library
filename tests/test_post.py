"""Posting to YouTube with a stand-in uploader: nothing here reaches YouTube."""
from __future__ import annotations

import json
import os
import subprocess
import sys

from test_bulk import bulk, clips, records
from test_reel_lib import REPO, lib, run, store  # noqa: F401  (fixtures)

FAKE = '''import json, os, sys
if sys.argv[1] == "whoami":
    print(json.dumps({"customUrl": os.environ.get("FAKE_YT_ME", "@Kaabil")})); sys.exit()
with open(os.environ["FAKE_YT_LOG"], "a") as f: f.write(json.dumps(sys.argv[1:]) + "\\n")
if os.environ.get("FAKE_YT_LIMIT"): sys.exit("Upload failed: HTTP 400 uploadLimitExceeded")
if sys.argv[1] == "upload": print("Done: https://youtu.be/vid_%d  privacy=private" % sum(1 for _ in open(os.environ["FAKE_YT_LOG"])))
'''


def post(root, tmp_path, *args, limit=False, me="@Kaabil"):
    (tmp_path / "up.py").write_text(FAKE)
    env = {**os.environ, "REEL_LIBRARY_DIR": str(root), "REEL_YT_UPLOAD": str(tmp_path / "up.py"),
           "REEL_YT_PYTHON": sys.executable, "FAKE_YT_LOG": str(tmp_path / "log"), "FAKE_YT_ME": me}
    if limit:
        env["FAKE_YT_LIMIT"] = "1"
    return subprocess.run([sys.executable, str(REPO / "lib/post_youtube.py"), "--channel", "kaabil", "--no-commit", *args],
                          capture_output=True, text=True, env=env)


def ready(root, tmp_path, cap=2):
    items = clips(tmp_path, 4)
    items[0]["hold"] = "not this one"
    bulk(root, tmp_path, items)
    f = root / "channels/kaabil/channel.json"
    c = json.loads(f.read_text())
    c["platforms"]["youtube"].update(handle="@kaabil", daily_cap=cap)
    f.write_text(json.dumps(c))


def test_posts_up_to_the_cap_and_records_the_links(lib, tmp_path):  # noqa: F811
    ready(lib, tmp_path)
    assert "nothing sent" in post(lib, tmp_path).stdout and not (tmp_path / "log").exists()
    p = post(lib, tmp_path, "--go", "--synthetic", "true")
    assert p.returncode == 0, p.stderr
    r = {k: v["platforms"]["youtube"] for k, v in records(lib).items() if k.startswith("Clip")}
    assert sorted(x["status"] for x in r.values()) == ["hold", "posted", "posted", "ready"], p.stdout
    assert r["Clip 0"]["status"] == "hold" and r["Clip 1"]["post_url"].startswith("https://youtu.be/vid_")
    sent = [json.loads(x) for x in (tmp_path / "log").read_text().splitlines()]
    assert len(sent) == 2 and sent[0][sent[0].index("--privacy") + 1] == "private"
    assert "0 video(s)" in post(lib, tmp_path).stdout        # today's cap is used up


def test_stops_at_the_daily_limit_and_leaves_the_video_ready(lib, tmp_path):  # noqa: F811
    ready(lib, tmp_path)
    p = post(lib, tmp_path, "--go", "--synthetic", "true", limit=True)
    assert "STOPPED" in p.stdout, p.stdout + p.stderr
    assert len((tmp_path / "log").read_text().splitlines()) == 1
    assert records(lib)["Clip 1"]["platforms"]["youtube"]["status"] == "ready"


def test_refuses_without_the_ai_label_or_an_account(lib, tmp_path):  # noqa: F811
    bulk(lib, tmp_path, clips(tmp_path, 1))
    assert "--synthetic" in post(lib, tmp_path, "--go").stderr
    f = lib / "channels/kaabil/channel.json"
    c = json.loads(f.read_text())
    c["platforms"]["youtube"]["handle"] = None
    f.write_text(json.dumps(c))
    assert "no YouTube handle" in post(lib, tmp_path, "--go", "--synthetic", "false").stderr
    assert not (tmp_path / "log").exists()


def test_refuses_when_another_channel_is_connected(lib, tmp_path):  # noqa: F811
    ready(lib, tmp_path)
    p = post(lib, tmp_path, "--go", "--synthetic", "true", me="@someone-else")
    assert p.returncode and "not @kaabil" in p.stderr and not (tmp_path / "log").exists()
    assert records(lib)["Clip 1"]["platforms"]["youtube"]["status"] == "ready"


def test_the_same_title_goes_up_only_once(lib, tmp_path):  # noqa: F811
    ready(lib, tmp_path, cap=5)
    for f in lib.glob("channels/kaabil/videos/*/video.json"):
        v = json.loads(f.read_text())
        if v["title"] in ("Clip 1", "Clip 2"):
            v["captions"]["youtube"]["title"] = "One title"
            f.write_text(json.dumps(v))
    p = post(lib, tmp_path)
    assert p.stdout.count("One title") == 1 and "2 video(s)" in p.stdout, p.stdout
    post(lib, tmp_path, "--go", "--synthetic", "true")
    assert "0 video(s)" in post(lib, tmp_path).stdout        # its twin stays back after the first one is posted


def test_a_video_about_something_not_running_is_left_out(lib, tmp_path):  # noqa: F811
    ready(lib, tmp_path, cap=5)
    f = lib / "channels/kaabil/channel.json"
    f.write_text(json.dumps({**json.loads(f.read_text()), "not_running": ["clip 1"]}))
    p = post(lib, tmp_path)
    assert "left out" in p.stdout and "2 video(s)" in p.stdout, p.stdout
    assert post(lib, tmp_path, "--go", "--synthetic", "true").returncode == 0
    r = {k: v["platforms"]["youtube"]["status"] for k, v in records(lib).items()}
    assert r["Clip 1"] == "ready" and r["Clip 2"] == "posted"


def test_the_highest_priority_goes_first(lib, tmp_path):  # noqa: F811
    ready(lib, tmp_path, cap=1)
    f = next(p for p in (lib / "channels/kaabil/videos").glob("*/video.json") if json.loads(p.read_text())["title"] == "Clip 3")
    v = json.loads(f.read_text())
    v["priority"] = 50
    f.write_text(json.dumps(v))
    assert "Clip 3" in post(lib, tmp_path).stdout


def test_a_planned_video_waits_for_its_day_and_youtube_makes_it_public(lib, tmp_path):  # noqa: F811
    from datetime import datetime, timedelta, timezone
    ready(lib, tmp_path, cap=5)
    when = {"Clip 1": timedelta(days=3), "Clip 2": timedelta(hours=20), "Clip 3": timedelta(hours=-2)}
    for f in lib.glob("channels/kaabil/videos/*/video.json"):
        v = json.loads(f.read_text())
        if v["title"] in when:
            v["platforms"]["youtube"]["planned_for"] = (datetime.now(timezone.utc) + when[v["title"]]).isoformat(timespec="seconds")
            v["captions"]["youtube"]["category"] = "10"
            f.write_text(json.dumps(v))
    p = post(lib, tmp_path, "--go", "--synthetic", "true", "--privacy", "public")
    assert p.returncode == 0 and "goes public" in p.stdout, p.stdout + p.stderr
    r = {k: v["platforms"]["youtube"] for k, v in records(lib).items()}
    assert [r[f"Clip {n}"]["status"] for n in (1, 2, 3)] == ["ready", "posted", "posted"]
    sent = {a[a.index("--title") + 1]: a for a in map(json.loads, (tmp_path / "log").read_text().splitlines())}
    soon, late = sent["Clip 2"], sent["Clip 3"]
    assert soon[soon.index("--privacy") + 1] == "private" and soon[soon.index("--publish-at") + 1] == r["Clip 2"]["planned_for"]
    assert late[late.index("--privacy") + 1] == "public" and "--publish-at" not in late     # its time passed: public at once
    assert soon[soon.index("--category") + 1] == "10"
