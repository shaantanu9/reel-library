"""Adding and uploading many videos at once, holds, and collaborators."""
from __future__ import annotations

import json
import os
import subprocess
import sys

from test_reel_lib import REPO, lib, run, store  # noqa: F401  (fixtures)

BULK = REPO / "lib" / "reel_bulk.py"


def bulk(root, tmp_path, items, ok=True):
    m = tmp_path / "manifest.json"
    m.write_text(json.dumps(items))
    p = subprocess.run([sys.executable, str(BULK), "add", str(m), "--commit"], capture_output=True, text=True,
                       env={**os.environ, "REEL_LIBRARY_DIR": str(root), "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
                            "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"})
    assert (p.returncode == 0) == ok, p.stdout + p.stderr
    return json.loads(p.stdout) if ok else p


def clips(tmp_path, n):
    out = []
    for i in range(n):
        f = tmp_path / f"clip{i}.mp4"
        f.write_bytes(b"video %d" % i)
        out.append({"channel": "kaabil", "video": str(f), "title": f"Clip {i}", "caption": f"About {i}",
                    "script": "One line.", "lang": "mr", "day": "2026-12-01"})
    return out


def records(root):
    return {v["title"]: v for v in (json.loads(f.read_text()) for f in root.glob("channels/kaabil/videos/*/video.json"))}


def test_bulk_add_files_scripts_holds_and_already_posted(lib, tmp_path):  # noqa: F811
    items = clips(tmp_path, 3)
    items[1]["hold"] = "Another cut of clip 0"
    items[2]["posted"] = {"youtube": "https://youtu.be/abc"}
    items.append(dict(items[0], title="Same file again"))
    assert bulk(lib, tmp_path, items) == {"added": 3, "already_there": 1, "failed": []}
    r = records(lib)
    assert r["Clip 0"]["platforms"]["youtube"]["status"] == "ready" and r["Clip 0"]["language"] == "mr"
    assert r["Clip 1"]["platforms"]["youtube"]["error"] == "Another cut of clip 0"
    assert r["Clip 2"]["platforms"]["youtube"]["post_url"] == "https://youtu.be/abc"
    assert (lib / "channels/kaabil/videos/2026-12-01_clip0/script.md").read_text().endswith("One line.\n")
    assert bulk(lib, tmp_path, items)["added"] == 0      # safe to run again
    run(lib, "check")
    run(lib, "queue", "--date", "2026-12-02")
    text = (lib / "queue.json").read_text()
    assert "clip0" in text and "clip1" not in text        # held videos are never queued
    q = [i for i in json.loads(text)["items"] if i["platform"] == "youtube"]
    assert not any("clip2" in i["video_id"] for i in q)          # nor are ones already public there


def test_bulk_add_refuses_a_bad_manifest_whole(lib, tmp_path):  # noqa: F811
    items = clips(tmp_path, 2)
    items[1]["channel"] = "nobody"
    assert "unknown channel" in bulk(lib, tmp_path, items, ok=False).stderr
    assert not records(lib)


def test_hold_and_release(lib, tmp_path):  # noqa: F811
    bulk(lib, tmp_path, clips(tmp_path, 1))
    vid = records(lib)["Clip 0"]["id"]
    run(lib, "hold", vid, "youtube", "--reason", "check the price")
    run(lib, "claim", vid, "youtube", "--agent", "x", ok=False)
    run(lib, "release", vid, "youtube")
    run(lib, "claim", vid, "youtube", "--agent", "x")


def test_batch_store_uploads_checks_and_continues(lib, store, tmp_path):  # noqa: F811
    bulk(lib, tmp_path, clips(tmp_path, 4))
    out = json.loads(run(lib, "store", "--channel", "kaabil", "--jobs", "2").stdout)
    assert len(out["stored"]) == 4 and not out["errors"]
    assert all(v["media"]["url"] for v in records(lib).values())
    assert not json.loads(run(lib, "store", "--channel", "kaabil").stdout)["stored"]


def test_collaborators_need_an_account_and_never_name_the_channel_itself(lib, tmp_path):  # noqa: F811
    run(lib, "channel", "other", "--youtube", "@other")
    run(lib, "channel", "quiet")
    f = lib / "channels/kaabil/channel.json"
    f.write_text(json.dumps(json.loads(f.read_text()) | {"collaborators": ["kaabil", "other", "quiet"]}))
    bulk(lib, tmp_path, clips(tmp_path, 1))
    run(lib, "queue", "--date", "2026-12-02")
    yt = [i for i in json.loads((lib / "queue.json").read_text())["items"] if i["platform"] == "youtube"][0]
    assert yt["collaborators"] == [{"channel": "other", "handle": "@other"}]
