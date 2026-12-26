"""reel-library, driven through its real CLI against a throwaway library."""

from __future__ import annotations

import http.server
import json
import os
import shutil
import subprocess
import sys
import threading
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
CLI = REPO / "lib" / "reel_lib.py"


@pytest.fixture
def lib(tmp_path):
    root = tmp_path / "lib"
    shutil.copytree(REPO / "schema", root / "schema")
    shutil.copytree(REPO / "channels" / "kaabil", root / "channels" / "kaabil",
                    ignore=shutil.ignore_patterns("20*"))
    ch = root / "channels" / "kaabil" / "channel.json"      # this library holds one channel, so nobody to invite
    ch.write_text(json.dumps({**json.loads(ch.read_text()), "collaborators": []}))
    subprocess.run(["git", "init", "-q", "-b", "main", str(root)], check=True)
    subprocess.run(["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@t",
                    "commit", "-q", "--allow-empty", "-m", "init"], check=True)
    return root


def run(root: Path, *args: str, ok: bool = True) -> subprocess.CompletedProcess:
    env = {**os.environ, "REEL_LIBRARY_DIR": str(root),
           "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
           "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}
    p = subprocess.run([sys.executable, str(CLI), *args], env=env,
                       capture_output=True, text=True)
    assert (p.returncode == 0) == ok, p.stdout + p.stderr
    return p


def render(tmp_path: Path, name: str, payload: bytes = b"video-bytes") -> Path:
    d = tmp_path / "runs" / name
    d.mkdir(parents=True)
    (d / "final.mp4").write_bytes(payload)
    (d / "post.json").write_text(json.dumps({
        "caption": "Why coffee wakes you up.", "hashtags": ["#coffee"],
        "alt_text": "a cup", "shorts_title": "Coffee and your brain"}))
    (d / "captions.srt").write_text("1\n00:00:00,000 --> 00:00:01,000\nhi\n")
    return d


def add(root, run_dir, *extra):
    return json.loads(run(root, "add", "--channel", "kaabil", "--video",
                          str(run_dir / "final.mp4"), "--commit", *extra).stdout)


def test_add_writes_record_captions_and_commits(lib, tmp_path):
    out = add(lib, render(tmp_path, "why-coffee"))
    d = Path(out["dir"])
    v = json.loads((d / "video.json").read_text())
    assert (d / "video.mp4").read_bytes() == b"video-bytes"
    assert v["subtitles"] == "subs.srt" and (d / "subs.srt").exists()
    assert v["platforms"]["instagram"]["status"] == "ready"
    assert "#kaabil" in v["captions"]["instagram"]["text"]       # channel default tag added
    assert v["captions"]["youtube"]["title"] == "Coffee and your brain"
    assert "Why coffee" in (d / "caption.md").read_text()
    log = subprocess.run(["git", "-C", str(lib), "log", "--oneline"], capture_output=True, text=True).stdout
    assert f"add: {out['id']}" in log
    run(lib, "check")


def test_add_is_idempotent_on_the_same_file(lib, tmp_path):
    r = render(tmp_path, "why-coffee")
    first, again = add(lib, r), add(lib, r)
    assert again["existing"] is True and again["id"] == first["id"]


def test_unknown_channel_is_refused(lib, tmp_path):
    r = render(tmp_path, "x")
    run(lib, "add", "--channel", "nope", "--video", str(r / "final.mp4"), ok=False)


def test_full_lifecycle_and_claim_is_exclusive(lib, tmp_path):
    vid = add(lib, render(tmp_path, "a"))["id"]
    run(lib, "claim", vid, "instagram", "--agent", "agent-1", "--commit")
    p = run(lib, "claim", vid, "instagram", "--agent", "agent-2", ok=False)
    assert "claimed by agent-1" in p.stderr
    run(lib, "posted", vid, "instagram", "--url", "https://instagram.com/p/x", "--commit")
    run(lib, "posted", vid, "instagram", "--url", "again", ok=False)   # never twice
    run(lib, "claim", vid, "youtube", "--agent", "agent-1")
    run(lib, "fail", vid, "youtube", "--reason", "quota")
    run(lib, "retry", vid, "youtube")
    st = json.loads(run(lib, "status").stdout)["kaabil"]["platforms"]
    assert st["instagram"]["posted"] == 1 and st["youtube"]["ready"] == 1
    run(lib, "check")


def test_queue_keeps_to_daily_caps_and_oldest_first(lib, tmp_path):
    ids = [add(lib, render(tmp_path, f"v{i}", f"bytes-{i}".encode()))["id"] for i in range(4)]
    q = json.loads(run(lib, "queue").stdout)
    plan = json.loads((lib / "queue.json").read_text())["items"]
    ig = [i["video_id"] for i in plan if i["platform"] == "instagram"]
    yt = [i["video_id"] for i in plan if i["platform"] == "youtube"]
    assert ig == ids[:2] and yt == ids[:1] and q["count"] == 3     # caps 2 and 1
    assert plan[0]["caption"]["text"] and plan[0]["media"]["sha256"]
    # one already claimed today uses up a slot
    run(lib, "claim", ids[0], "instagram", "--agent", "a")
    run(lib, "queue")
    plan = json.loads((lib / "queue.json").read_text())["items"]
    assert [i["video_id"] for i in plan if i["platform"] == "instagram"] == [ids[1]]


def test_check_catches_a_tampered_file_and_a_long_caption(lib, tmp_path):
    d = Path(add(lib, render(tmp_path, "a"))["dir"])
    (d / "video.mp4").write_bytes(b"changed")
    v = json.loads((d / "video.json").read_text())
    v["captions"]["instagram"]["text"] = "x" * 2201
    (d / "video.json").write_text(json.dumps(v))
    out = run(lib, "check", ok=False).stdout
    assert "does not match sha256" in out and "2201 chars" in out


def test_fetch_downloads_a_remote_video_and_checks_its_sha(lib, tmp_path):
    """Later the mp4 lives in a separate store: video.json keeps url + sha256."""
    d = Path(add(lib, render(tmp_path, "a"))["dir"])
    served = tmp_path / "store"
    served.mkdir()
    shutil.move(d / "video.mp4", served / "a.mp4")
    v = json.loads((d / "video.json").read_text())

    handler = lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=str(served), **k)  # noqa: E731
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        v["media"].update(file=None, url=f"http://127.0.0.1:{srv.server_port}/a.mp4")
        (d / "video.json").write_text(json.dumps(v))
        run(lib, "check")                                   # url alone is valid
        path = Path(run(lib, "fetch", v["id"], "--dest", str(tmp_path / "cache")).stdout.strip())
        assert path.read_bytes() == b"video-bytes"
        (served / "a.mp4").write_bytes(b"swapped")          # store serves the wrong bytes
        path.unlink()
        p = run(lib, "fetch", v["id"], "--dest", str(tmp_path / "cache"), ok=False)
        assert "does not match sha256" in p.stderr
    finally:
        srv.shutdown()


# ------------------------------------------------------------ video store

@pytest.fixture
def store(lib, tmp_path, monkeypatch):
    """library.json names a video repo; gh and github.com are local stand-ins."""
    served = tmp_path / "gh"
    served.mkdir()
    handler = lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=str(served), **k)  # noqa: E731
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    (lib / "library.json").write_text(json.dumps(
        {"video_store": {"type": "github-release", "repo": "me/reel-videos"}}))
    monkeypatch.setenv("REEL_LIB_GH", str(REPO / "tests" / "fake_gh.py"))
    monkeypatch.setenv("REEL_LIB_ASSET_BASE", f"http://127.0.0.1:{srv.server_port}")
    monkeypatch.setenv("FAKE_GH_DIR", str(served))
    yield served
    srv.shutdown()


def test_add_with_store_uploads_checks_and_links(lib, store, tmp_path):
    out = add(lib, render(tmp_path, "why-coffee"), "--store")
    assert out["store_error"] is None
    assert out["url"].endswith(f"/me/reel-videos/releases/download/kaabil/{out['id']}.mp4")
    asset = store / "me" / "reel-videos" / "releases" / "download" / "kaabil" / f"{out['id']}.mp4"
    assert asset.read_bytes() == b"video-bytes"
    index = json.loads((store / "api" / "repos_me_reel-videos_contents_index.json").read_text())
    assert index["videos"][out["id"]]["url"] == out["url"]
    v = json.loads((Path(out["dir"]) / "video.json").read_text())
    assert v["source"]["run"] == "why-coffee" and "/" not in v["source"]["run"]
    run(lib, "check")


def test_a_failed_upload_keeps_the_video_and_store_retries(lib, store, tmp_path, monkeypatch):
    monkeypatch.setenv("FAKE_GH_FAIL_UPLOAD", "1")
    out = add(lib, render(tmp_path, "a"), "--store")
    assert "502" in out["store_error"] and out["url"] is None
    assert "not in the video store yet" in run(lib, "check", ok=False).stdout
    assert json.loads(run(lib, "queue").stdout)["count"] == 0      # agents can't fetch it
    monkeypatch.delenv("FAKE_GH_FAIL_UPLOAD")
    res = json.loads(run(lib, "store", "--commit").stdout)
    assert res["stored"][0]["id"] == out["id"] and res["errors"] == []
    run(lib, "check")
    assert json.loads(run(lib, "queue").stdout)["count"] == 2


def test_an_agent_without_the_local_file_fetches_the_public_copy(lib, store, tmp_path):
    out = add(lib, render(tmp_path, "a"), "--store")
    (Path(out["dir"]) / "video.mp4").unlink()                     # another machine: no cache
    path = Path(run(lib, "fetch", out["id"], "--dest", str(tmp_path / "c")).stdout.strip())
    assert path.read_bytes() == b"video-bytes"


# ------------------------------------------------- other renderers, publishing

def test_channel_is_created_from_a_renderers_account_and_placeholders_stay_null(lib):
    out = json.loads(run(lib, "channel", "vyblyst", "--name", "VybLyst", "--instagram", "@vyblyst",
                         "--youtube", "@YourYouTubeHandle", "--commit").stdout)
    assert out["changed"] and out["handles"] == {"instagram": "@vyblyst", "youtube": None}
    c = json.loads((lib / "channels" / "vyblyst" / "channel.json").read_text())
    c["platforms"]["instagram"]["daily_cap"] = 5                       # the owner's own setting
    (lib / "channels" / "vyblyst" / "channel.json").write_text(json.dumps(c))
    again = json.loads(run(lib, "channel", "vyblyst", "--instagram", "@vyblyst.app").stdout)
    c = json.loads((lib / "channels" / "vyblyst" / "channel.json").read_text())
    assert again["changed"] and c["platforms"]["instagram"] == {**c["platforms"]["instagram"],
                                                                "handle": "@vyblyst.app", "daily_cap": 5}
    assert not json.loads(run(lib, "channel", "vyblyst", "--instagram", "@vyblyst.app").stdout)["changed"]
    run(lib, "check")


def test_explicit_captions_language_and_subtitles(lib, tmp_path):
    run(lib, "channel", "marathi", "--name", "Marathi", "--language", "mr")
    d = tmp_path / "out"
    d.mkdir()
    (d / "mr.mp4").write_bytes(b"mr video")
    (d / "mr.srt").write_text("1\n00:00:00,000 --> 00:00:01,000\nनमस्कार\n")
    out = json.loads(run(lib, "add", "--channel", "marathi", "--video", str(d / "mr.mp4"),
                         "--title", "झोप", "--caption", "झोप का महत्त्वाची?", "--hashtags", "#मराठी sleep",
                         "--lang", "mr", "--subs", str(d / "mr.srt"), "--slug", "sleep-mr").stdout)
    v = json.loads((Path(out["dir"]) / "video.json").read_text())
    assert v["language"] == "mr" and v["subtitles"] == "subs.srt" and v["hashtags"][:2] == ["#मराठी", "#sleep"]
    assert v["captions"]["instagram"]["text"].startswith("झोप का") and out["id"].endswith("sleep-mr")
    run(lib, "check")


def test_push_publishes_to_the_remote(lib, tmp_path):
    remote = tmp_path / "remote.git"
    subprocess.run(["git", "clone", "-q", "--bare", str(lib), str(remote)], check=True)
    subprocess.run(["git", "-C", str(lib), "remote", "add", "origin", str(remote)], check=True)
    subprocess.run(["git", "-C", str(lib), "branch", "-q", "-u", "origin/main"], check=False)
    subprocess.run(["git", "-C", str(lib), "fetch", "-q", "origin"], check=True)
    subprocess.run(["git", "-C", str(lib), "branch", "-q", "--set-upstream-to=origin/main"], check=True)
    out = add(lib, render(tmp_path, "pushed"), "--push")
    assert out["push_error"] is None
    log = subprocess.run(["git", "-C", str(remote), "log", "--oneline"], capture_output=True, text=True).stdout
    assert f"add: {out['id']}" in log


def test_links_and_engagement_reach_the_record_youtube_and_the_queue(lib, tmp_path):
    run(lib, "channel", "vyblyst", "--name", "VybLyst", "--instagram", "@vyblyst")
    d = tmp_path / "f"
    d.mkdir()
    (d / "en.mp4").write_bytes(b"repo reel")
    out = json.loads(run(lib, "add", "--channel", "vyblyst", "--video", str(d / "en.mp4"), "--title", "LocalSend",
                         "--caption", "Send files without the cloud.", "--hashtags", "#opensource",
                         "--link", "source=https://github.com/localsend/localsend",
                         "--link", "listing=https://vyblyst.com/saas/localsend",
                         "--keyword", "LINK", "--pinned", "Comment LINK for the setup steps",
                         "--dm", "Here are the steps: https://vyblyst.com/saas/localsend").stdout)
    v = json.loads((Path(out["dir"]) / "video.json").read_text())
    assert v["links"]["source"].endswith("/localsend/localsend")
    assert v["engagement"]["keyword"] == "LINK"
    yt = v["captions"]["youtube"]["description"]
    assert "Source: https://github.com/localsend/localsend" in yt and "Setup steps + AI prompt: https://vyblyst.com" in yt
    assert "vyblyst.com" not in v["captions"]["instagram"]["text"]          # not clickable there: DM carries it
    md = (Path(out["dir"]) / "caption.md").read_text()
    assert "Comment keyword: **LINK**" in md and "DM reply" in md
    run(lib, "queue")
    item = [i for i in json.loads((lib / "queue.json").read_text())["items"] if i["channel"] == "vyblyst"][0]
    assert item["handle"] == "@vyblyst" and item["links"]["listing"] and item["engagement"]["dm_reply"]
    run(lib, "check")


def test_a_link_must_be_a_url(lib, tmp_path):
    d = tmp_path / "g"
    d.mkdir()
    (d / "x.mp4").write_bytes(b"other")
    p = run(lib, "add", "--channel", "kaabil", "--video", str(d / "x.mp4"), "--link", "source=github.com/x", ok=False)
    assert "name=https://" in p.stderr


def test_index_lists_channels_accounts_and_every_detail(lib, store, tmp_path):
    cfg = json.loads((lib / "library.json").read_text())
    (lib / "library.json").write_text(json.dumps({**cfg, "library_repo": "me/reel-library"}))
    run(lib, "channel", "vyblyst", "--name", "VybLyst", "--instagram", "@vyblyst")
    d = tmp_path / "h"
    d.mkdir()
    (d / "en.mp4").write_bytes(b"indexed reel")
    out = json.loads(run(lib, "add", "--channel", "vyblyst", "--video", str(d / "en.mp4"), "--title", "LocalSend",
                         "--caption", "No cloud.", "--lang", "en", "--store",
                         "--link", "source=https://github.com/localsend/localsend",
                         "--keyword", "LINK", "--dm", "steps").stdout)
    index = json.loads((store / "api" / "repos_me_reel-videos_contents_index.json").read_text())
    assert index["channels"]["vyblyst"]["post_to"]["instagram"]["handle"] == "@vyblyst"
    assert index["channels"]["kaabil"]["post_to"]["youtube"]["daily_cap"] == 1
    e = index["videos"][out["id"]]
    assert e["post_to"] == {"instagram": "@vyblyst", "youtube": None}
    assert e["links"]["source"].endswith("localsend") and e["engagement"]["keyword"] == "LINK"
    assert e["captions"]["instagram"]["text"].startswith("No cloud.") and e["language"] == "en"
    assert e["status"] == {"instagram": "ready", "youtube": "ready"}
    assert e["record_url"].startswith("https://github.com/me/reel-library/blob/main/channels/vyblyst/videos/")
    # a handle change refreshes the index
    run(lib, "channel", "vyblyst", "--youtube", "@VybLystYT", "--reindex")
    index = json.loads((store / "api" / "repos_me_reel-videos_contents_index.json").read_text())
    assert index["videos"][out["id"]]["post_to"]["youtube"] == "@VybLystYT"
    assert json.loads(run(lib, "reindex").stdout)["videos"] == 1
