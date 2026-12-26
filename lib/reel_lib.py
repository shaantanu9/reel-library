#!/usr/bin/env python3
"""reel-library: which video goes to which channel and platform, and in what state.

One folder per video under channels/<channel>/videos/<date>_<slug>/ holding
video.json (the record), caption.md (copy for humans) and, for now, video.mp4.
Later the mp4 moves to a separate video store and video.json carries
media.url + media.sha256 instead; `fetch` already handles both, so an upload
agent never has to know which one it got.

Commands (all print JSON or plain lines; exit 1 on a refusal):
  add      put a rendered video into the library (idempotent on the file's sha256)
  check    validate every channel and video; exit 1 on any error
  queue    write queue.json: what each channel/platform should post on a date
  status   counts per channel and platform
  claim    ready -> scheduled, by one named agent (refused if not ready)
  posted   scheduled -> posted, with the post URL
  fail     scheduled -> failed, with the reason
  retry    failed -> ready
  hold     ready -> hold, with the reason (never queued); release: hold -> ready
  channel  create a channel, or update its name/handles (keeps caps and times)
  store    upload videos to the public video repo (GitHub release per channel), set media.url
  reindex  rebuild the video repo's index.json (channels, accounts, every video's details)
  fetch    path of the video file on this machine (downloads + checks sha if remote)

Standard library only; jsonschema is used by `check` when installed.
"""

from __future__ import annotations

import argparse
import contextlib
import datetime as dt
import fcntl
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(os.environ.get("REEL_LIBRARY_DIR") or Path(__file__).resolve().parent.parent)
STATES = ("ready", "scheduled", "posted", "failed", "hold")
# GitHub refuses a pushed file above 100MB; warn before that, not after a push.
GIT_FILE_WARN_MB = 95
# A release asset may be up to 2GiB.
RELEASE_MAX_BYTES = 2 * 1024**3
# YouTube: 10 per video (support.google.com/youtube/answer/16554898). Instagram: kept to 3.
COLLAB_MAX = {"youtube": 10, "instagram": 3}
GH = os.environ.get("REEL_LIB_GH", "gh")   # tests point this at a stand-in
ASSET_BASE = os.environ.get("REEL_LIB_ASSET_BASE", "https://github.com").rstrip("/")


def config() -> dict:
    f = ROOT / "library.json"
    return read_json(f) if f.is_file() else {}


def store_repo() -> str | None:
    vs = config().get("video_store") or {}
    return vs.get("repo") if vs.get("type") == "github-release" else None


# ------------------------------------------------------------------ helpers

def die(msg: str) -> None:
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(1)


def now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).astimezone().isoformat(timespec="seconds")


def slugify(text: str, limit: int = 60) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s[:limit].strip("-") or "video"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_json(p: Path) -> dict:
    return json.loads(p.read_text(encoding="utf-8"))


def write_json(p: Path, data: dict) -> None:
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(p)


@contextlib.contextmanager
def locked():
    """One writer at a time on this machine (the bot and an agent may both write)."""
    lock = ROOT / ".lock"
    with lock.open("w") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(fh, fcntl.LOCK_UN)


def git_push() -> str | None:
    """Publish commits so agents elsewhere see them. -> None, or why it failed
    (never fatal: the commit is safe locally and the next push carries it)."""
    for cmd in (["pull", "--rebase", "-q"], ["push", "-q"]):
        p = subprocess.run(["git", "-C", str(ROOT), *cmd], capture_output=True, text=True, timeout=600)
        if p.returncode:
            return f"git {cmd[0]}: {(p.stderr or p.stdout).strip()[:200]}"
    return None


def git_commit(paths: list[Path], message: str) -> None:
    rel = [str(p.relative_to(ROOT)) for p in paths]
    subprocess.run(["git", "-C", str(ROOT), "add", "--", *rel], check=True)
    if subprocess.run(["git", "-C", str(ROOT), "diff", "--cached", "--quiet"]).returncode:
        subprocess.run(["git", "-C", str(ROOT), "commit", "-q", "-m", message], check=True)


def channels() -> dict[str, dict]:
    out = {}
    for f in sorted((ROOT / "channels").glob("*/channel.json")):
        c = read_json(f)
        out[c["id"]] = c
    return out


def videos(channel: str | None = None) -> list[tuple[Path, dict]]:
    pat = f"{channel or '*'}/videos/*/video.json"
    return [(f.parent, read_json(f)) for f in sorted((ROOT / "channels").glob(pat))]


def find(video_id: str) -> tuple[Path, dict]:
    for d, v in videos():
        if v["id"] == video_id:
            return d, v
    die(f"no video with id {video_id}")
    raise AssertionError


def clone(src: Path, dst: Path) -> None:
    """Copy without using disk where the file system can (APFS); else a normal copy."""
    if sys.platform == "darwin" and subprocess.run(["cp", "-c", str(src), str(dst)], capture_output=True).returncode == 0:
        return
    shutil.copy2(src, dst)


def collaborators(channel_id: str, platform: str) -> list[dict]:
    """The other channels to invite on this channel's posts: only ones that have
    an account on the platform, at most the platform's limit."""
    chs = channels()
    me = chs.get(channel_id, {})
    limit = COLLAB_MAX.get(platform, 0)
    out = []
    for cid in me.get("collaborators") or []:
        handle = (chs.get(cid, {}).get("platforms", {}).get(platform) or {}).get("handle")
        if cid != channel_id and handle:
            out.append({"channel": cid, "handle": handle})
    return out[:limit]


def probe(path: Path) -> dict:
    """Duration and size from ffprobe; empty when ffprobe is missing."""
    if not shutil.which("ffprobe"):
        return {}
    try:
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
             "stream=width,height:format=duration", "-of", "json", str(path)],
            capture_output=True, text=True, timeout=60, check=True).stdout
        j = json.loads(out)
        st = (j.get("streams") or [{}])[0]
        return {"duration_s": round(float(j["format"]["duration"]), 2),
                "width": st.get("width"), "height": st.get("height")}
    except Exception:  # noqa: BLE001
        return {}


# ------------------------------------------------------------------ captions

LINK_NAMES = {"source": "Source", "homepage": "Website", "listing": "Setup steps + AI prompt"}


def build_captions(channel: dict, post: dict, title: str, links: dict | None = None) -> dict:
    """Per-platform copy from the renderer's post.json (caption, hashtags,
    alt_text, shorts_title). Channel default hashtags are added when missing.
    Links go in the YouTube description, where they are clickable; Instagram
    captions do not link, so there the keyword + DM reply carries them."""
    tags = list(dict.fromkeys(list(post.get("hashtags") or []) + channel.get("default_hashtags", [])))
    body = (post.get("caption") or title).strip()
    tag_line = " ".join(tags)
    caps: dict = {}
    for name, p in channel["platforms"].items():
        if name == "youtube":
            link_lines = "\n".join(f"{LINK_NAMES.get(k, k.capitalize())}: {u}" for k, u in (links or {}).items())
            caps[name] = {"title": (post.get("shorts_title") or title)[: p.get("title_max", 100)],
                          "description": "\n\n".join(x for x in (body, link_lines, tag_line) if x).strip()}
        else:
            caps[name] = {"text": f"{body}\n\n{tag_line}".strip()}
    return {"captions": caps, "hashtags": tags, "alt_text": post.get("alt_text", "")}


def caption_md(v: dict) -> str:
    lines = [f"# {v['title']}", "", f"id: `{v['id']}` · channel: `{v['channel']}`", ""]
    for name, c in v["captions"].items():
        lines += [f"## {name}", ""]
        if "title" in c:
            lines += ["Title:", "", "```", c["title"], "```", ""]
            lines += ["Description:", "", "```", c["description"], "```", ""]
        else:
            lines += ["```", c["text"], "```", ""]
    if v.get("links"):
        lines += ["## Links", ""] + [f"- {LINK_NAMES.get(k, k)}: <{u}>" for k, u in v["links"].items()] + [""]
    eng = v.get("engagement") or {}
    if eng.get("keyword"):
        lines += [f"Comment keyword: **{eng['keyword']}**", ""]
    for k, head in (("pinned_comment", "Pinned comment"), ("dm_reply", "DM reply (send to people who comment the keyword)")):
        if eng.get(k):
            lines += [f"## {head}", "", "```", eng[k], "```", ""]
    if v.get("alt_text"):
        lines += ["## Alt text", "", "```", v["alt_text"], "```", ""]
    return "\n".join(lines)


# ------------------------------------------------------------------ commands

def cmd_add(a) -> None:
    chs = channels()
    if a.channel not in chs:
        die(f"unknown channel {a.channel}; known: {', '.join(chs) or 'none'}")
    ch = chs[a.channel]
    src = Path(a.video).resolve()
    if not src.is_file():
        die(f"no video at {src}")
    digest = sha256(src)
    for d, v in videos():
        if v["media"]["sha256"] == digest:
            print(json.dumps({"id": v["id"], "dir": str(d), "existing": True,
                              "url": v["media"].get("url"), "store_error": None, "push_error": None}))
            return

    run_dir = Path(a.run_dir).resolve() if a.run_dir else src.parent
    post = {}
    pj = Path(a.post_json) if a.post_json else run_dir / "post.json"
    if pj.is_file():
        post = read_json(pj)
    # Explicit values beat post.json (renderers write it in different shapes).
    if a.caption is not None:
        post["caption"] = a.caption
    if a.hashtags is not None:
        post["hashtags"] = [t if t.startswith("#") else f"#{t}" for t in a.hashtags.split()]
    if a.title:
        post.setdefault("shorts_title", a.title)
    links = {}
    for item in a.link or []:
        k, _, u = item.partition("=")
        if not u.startswith(("https://", "http://")):
            die(f"--link {item!r}: use name=https://...")
        links[k.strip().lower()] = u.strip()
    engagement = {k: v for k, v in (("keyword", a.keyword), ("pinned_comment", a.pinned),
                                     ("dm_reply", a.dm)) if v}
    title = a.title
    if not title and (run_dir / "01_script.json").is_file():
        title = read_json(run_dir / "01_script.json").get("title")
    title = title or post.get("shorts_title") or run_dir.name.replace("-", " ")

    day = dt.date.today().isoformat()
    slug = slugify(a.slug or run_dir.name or title)
    folder = ROOT / "channels" / a.channel / "videos" / f"{day}_{slug}"
    n = 2
    while folder.exists():
        folder = folder.with_name(f"{day}_{slug}-{n}")
        n += 1
    with locked():
        folder.mkdir(parents=True)
        clone(src, folder / "video.mp4")
        srt = Path(a.subs) if a.subs else run_dir / "captions.srt"
        if srt.is_file():
            shutil.copy2(srt, folder / "subs.srt")
        size = src.stat().st_size
        v = {
            "schema": 1,
            "id": f"{a.channel}-{folder.name.replace('_', '-')}",
            "channel": a.channel,
            "title": title,
            "language": a.lang or ch.get("language"),
            "created": now_iso(),
            # The run's folder NAME only: an absolute path names the machine and
            # its user, and video.json is read by agents elsewhere.
            "source": {"tool": a.source or "manual", "run": run_dir.name,
                       "template": a.template or None},
            "media": {"file": "video.mp4", "url": None, "sha256": digest,
                      "bytes": size, **probe(src)},
            "subtitles": "subs.srt" if (folder / "subs.srt").exists() else None,
            **build_captions(ch, post, title, links),
            "links": links,
            "engagement": engagement,
            "platforms": {p: {"status": "ready", "planned_for": None, "claimed_by": None,
                              "claimed_at": None, "post_url": None, "posted_at": None,
                              "error": None}
                          for p in ch["platforms"]},
        }
        write_json(folder / "video.json", v)
        (folder / "caption.md").write_text(caption_md(v), encoding="utf-8")
        if a.commit:
            git_commit([folder], f"add: {v['id']}")
    store_err = None
    if a.store and store_repo():
        try:
            v["media"]["url"] = store_one(folder, v, commit=a.commit)
        except StoreError as exc:
            # Filed but not yet public: `store` retries it; never lose the add.
            store_err = str(exc)
    warn = not store_repo() and size / 1_000_000 > GIT_FILE_WARN_MB
    push_err = git_push() if a.push else None
    print(json.dumps({"id": v["id"], "dir": str(folder), "existing": False,
                      "url": v["media"].get("url"), "store_error": store_err, "push_error": push_err,
                      "warning": f"{size/1e6:.0f}MB is near GitHub's 100MB file limit" if warn else None}))


def set_state(a, frm: tuple[str, ...], to: str, **fields) -> None:
    with locked():
        d, v = find(a.id)
        p = v["platforms"].get(a.platform)
        if p is None:
            die(f"{a.id} has no platform {a.platform}; it has {', '.join(v['platforms'])}")
        if p["status"] not in frm:
            die(f"{a.id} on {a.platform} is {p['status']}, not {' or '.join(frm)}"
                + (f" (claimed by {p['claimed_by']})" if p.get("claimed_by") else ""))
        p["status"] = to
        p.update(fields)
        write_json(d / "video.json", v)
        if a.commit:
            git_commit([d / "video.json"], f"{to}: {a.id} on {a.platform}")
    push_err = git_push() if getattr(a, "push", False) else None
    print(json.dumps({"id": a.id, "platform": a.platform, "status": to, "push_error": push_err}))


def cmd_claim(a) -> None:
    set_state(a, ("ready",), "scheduled", claimed_by=a.agent, claimed_at=now_iso(), error=None)


def cmd_posted(a) -> None:
    set_state(a, ("scheduled",), "posted", post_url=a.url, posted_at=now_iso())


def cmd_fail(a) -> None:
    set_state(a, ("scheduled",), "failed", error=a.reason)


def cmd_retry(a) -> None:
    set_state(a, ("failed",), "ready", claimed_by=None, claimed_at=None)


def cmd_hold(a) -> None:
    set_state(a, ("ready", "failed"), "hold", error=a.reason)


def cmd_release(a) -> None:
    set_state(a, ("hold",), "ready", error=None)


def cmd_queue(a) -> None:
    """Per channel and platform: how many to post on the date (daily_cap minus
    what is already posted or scheduled that day), oldest ready videos first,
    each on one of the channel's posting times."""
    day = a.date or dt.date.today().isoformat()
    items = []
    for cid, ch in channels().items():
        vids = videos(cid)
        for pname, pconf in ch["platforms"].items():
            used = sum(1 for _, v in vids
                       if v["platforms"].get(pname, {}).get("status") in ("posted", "scheduled")
                       and (v["platforms"][pname].get("claimed_at") or "")[:10] == day)
            free = max(0, int(pconf.get("daily_cap", 1)) - used)
            # In store mode an agent on another machine can only fetch a url.
            ready = [(d, v) for d, v in vids
                     if v["platforms"].get(pname, {}).get("status") == "ready"
                     and (v["media"].get("url") or not store_repo())]
            ready.sort(key=lambda dv: dv[1]["created"])
            times = pconf.get("times") or ["10:00"]
            for i, (d, v) in enumerate(ready[:free]):
                items.append({
                    "channel": cid, "platform": pname, "handle": pconf.get("handle"),
                    "video_id": v["id"], "dir": str(d.relative_to(ROOT)),
                    "slot": f"{day}T{times[(used + i) % len(times)]}",
                    "timezone": ch.get("timezone"),
                    "caption": v["captions"].get(pname),
                    "collaborators": collaborators(cid, pname),
                    "links": v.get("links") or {},
                    "engagement": v.get("engagement") or {},
                    "media": {"file": v["media"]["file"], "url": v["media"]["url"],
                              "sha256": v["media"]["sha256"]},
                })
    q = {"generated": now_iso(), "date": day, "count": len(items), "items": items}
    write_json(ROOT / "queue.json", q)
    if a.commit:
        git_commit([ROOT / "queue.json"], f"queue: {day} ({len(items)} items)")
    print(json.dumps({"date": day, "count": len(items),
                      "items": [f"{i['channel']}/{i['platform']}: {i['video_id']} @ {i['slot']}"
                                for i in items]}, indent=2))


def cmd_status(a) -> None:
    out = {}
    for cid, ch in channels().items():
        if a.channel and cid != a.channel:
            continue
        vids = videos(cid)
        out[cid] = {"videos": len(vids), "platforms": {
            p: {s: sum(1 for _, v in vids if v["platforms"].get(p, {}).get("status") == s)
                for s in STATES} for p in ch["platforms"]}}
    print(json.dumps(out, indent=2))


class StoreError(Exception):
    pass


def gh(*args: str, check: bool = True) -> subprocess.CompletedProcess:
    for wait in (2, 8, 0):   # gh now and then loses its sign-in for a moment while uploads run side by side
        p = subprocess.run([GH, *args], capture_output=True, text=True, timeout=1800)
        if not (wait and p.returncode and "401" in p.stderr + p.stdout):
            break
        time.sleep(wait)
    if check and p.returncode:
        raise StoreError(f"gh {' '.join(args[:3])}: {(p.stderr or p.stdout).strip()[:300]}")
    return p


def asset_url(repo: str, channel: str, video_id: str) -> str:
    return f"{ASSET_BASE}/{repo}/releases/download/{channel}/{video_id}.mp4"


def store_one(d: Path, v: dict, commit: bool = False, index: bool = True, stored: dict | None = None) -> str:
    """Upload one video as a release asset of the video repo (one release per
    channel, tag = channel id), check the public copy, then record media.url.
    The local file stays as a cache and is not committed."""
    repo = store_repo()
    if not repo:
        raise StoreError("no video_store in library.json")
    m = v["media"]
    src = d / (m.get("file") or "video.mp4")
    if not src.is_file():
        raise StoreError(f"{v['id']}: no local file to upload")
    if sha256(src) != m["sha256"]:
        raise StoreError(f"{v['id']}: local file does not match sha256; not uploading it")
    if src.stat().st_size > RELEASE_MAX_BYTES:
        raise StoreError(f"{v['id']}: {src.stat().st_size/1e9:.1f}GB is over the 2GB release asset limit")
    ch = v["channel"]
    if gh("release", "view", ch, "--repo", repo, check=False).returncode:
        gh("release", "create", ch, "--repo", repo, "--title", f"{ch} videos",
           "--notes", f"Videos for channel {ch}. index.json lists each with its sha256.")
    name = f"{v['id']}.mp4"
    if (stored or {}).get(name) != m["sha256"]:   # a batch that stopped half-way continues here
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            named = Path(tmp) / name   # the asset takes the file's name; a hard link uses no disk
            os.link(src, named)
            gh("release", "upload", ch, str(named), "--repo", repo, "--clobber")
        if index:
            verify_url(asset_url(repo, ch, v["id"]), m["sha256"])
    url = asset_url(repo, ch, v["id"])
    with locked():
        cur = read_json(d / "video.json")
        cur["media"]["url"] = url
        write_json(d / "video.json", cur)
        if commit:
            git_commit([d / "video.json"], f"store: {v['id']}")
    if index:
        update_index(repo, cur)
    return url


def asset_digests(repo: str, channel: str) -> dict[str, str]:
    """name -> sha256 as GitHub computed it for the stored bytes."""
    # the REST API, not `gh release view`: older gh versions leave the digest out there
    p = gh("api", f"repos/{repo}/releases/tags/{channel}", check=False)
    if p.returncode:
        if "404" in p.stderr + p.stdout:
            return {}
        raise StoreError(f"could not read the checksums of {channel}: {(p.stderr or p.stdout).strip()[:200]}")
    assets = json.loads(p.stdout).get("assets") or []
    return {x["name"]: (x.get("digest") or "").removeprefix("sha256:") for x in assets}


def verify_url(url: str, digest: str) -> None:
    """Download the public copy and compare: an upload that 'succeeded' but
    serves other bytes is worse than one that failed."""
    h = hashlib.sha256()
    try:
        with urllib.request.urlopen(url, timeout=120) as r:
            for chunk in iter(lambda: r.read(1 << 20), b""):
                h.update(chunk)
    except Exception as exc:  # noqa: BLE001
        raise StoreError(f"uploaded, but {url} did not download: {exc}") from exc
    if h.hexdigest() != digest:
        raise StoreError(f"uploaded, but {url} serves different bytes")


def library_repo() -> str | None:
    return config().get("library_repo")


def index_channel(c: dict) -> dict:
    return {"name": c["name"], "language": c.get("language"), "timezone": c.get("timezone"),
            "collaborators": c.get("collaborators") or [],
            "post_to": {p: {"handle": x.get("handle"), "daily_cap": x.get("daily_cap"), "times": x.get("times")}
                        for p, x in c["platforms"].items()}}


def index_video(d: Path, v: dict) -> dict:
    """Everything an agent needs to post one video, in one place. The live
    posting state is in the library record (record_url); this is a snapshot."""
    m, lr = v["media"], library_repo()
    rel = d.relative_to(ROOT).as_posix()
    return {
        "channel": v["channel"], "title": v["title"], "language": v.get("language"),
        "created": v["created"], "url": m["url"], "sha256": m["sha256"], "bytes": m["bytes"],
        "duration_s": m.get("duration_s"), "width": m.get("width"), "height": m.get("height"),
        "captions": v.get("captions"), "hashtags": v.get("hashtags"), "alt_text": v.get("alt_text"),
        "links": v.get("links") or {}, "engagement": v.get("engagement") or {},
        "post_to": {p: (channels().get(v["channel"], {}).get("platforms", {}).get(p) or {}).get("handle")
                    for p in v["platforms"]},
        "collaborators": {p: collaborators(v["channel"], p) for p in v["platforms"]},
        "status": {p: st["status"] for p, st in v["platforms"].items()},
        "record_url": f"https://github.com/{lr}/blob/main/{rel}/video.json" if lr else None,
    }


def update_index(repo: str, v: dict | None = None) -> None:
    """index.json in the video repo: every channel (accounts, caps, times) and
    every stored video (url, sha256, captions, links, where to post). Public.
    v=None rebuilds it from the whole library."""
    import base64
    p = gh("api", f"repos/{repo}/contents/index.json", check=False)
    index, sha = {}, None
    if p.returncode == 0:
        j = json.loads(p.stdout)
        sha = j["sha"]
        # GitHub leaves `content` empty above 1MB: then rebuild it all from the library.
        if j.get("content"):
            index = json.loads(base64.b64decode(j["content"]))
        else:
            v = None
    vids = index.get("videos") or {}
    if v is None:
        vids = {}
    for d, rec in videos():
        if rec["media"].get("url") and (v is None or rec["id"] == v["id"]):
            vids[rec["id"]] = index_video(d, rec)
    index = {"updated": now_iso(), "library": f"https://github.com/{library_repo()}" if library_repo() else None,
             "channels": {cid: index_channel(c) for cid, c in channels().items()},
             "videos": dict(sorted(vids.items()))}
    v = v or {"id": "all"}
    body = base64.b64encode((json.dumps(index, indent=2, ensure_ascii=False) + "\n").encode()).decode()
    payload = {"message": f"index: {v['id']}", "content": body, **({"sha": sha} if sha else {})}
    with tempfile.NamedTemporaryFile("w", suffix=".json") as fh:   # too long for a command line
        json.dump(payload, fh)
        fh.flush()
        gh("api", "-X", "PUT", f"repos/{repo}/contents/index.json", "--input", fh.name)


DEFAULT_PLATFORMS = {
    "instagram": {"handle": None, "daily_cap": 2, "times": ["10:00", "19:00"], "caption_max": 2200},
    "youtube": {"handle": None, "daily_cap": 1, "times": ["18:00"], "caption_max": 5000, "title_max": 100},
}


def cmd_channel(a) -> None:
    """Create or update a channel from a renderer's account list. Handles and
    names follow the renderer; caps and times stay as the owner set them."""
    if not re.match(r"^[a-z0-9][a-z0-9_-]*$", a.id):
        die(f"channel id {a.id!r}: use a-z, 0-9, - and _")
    f = ROOT / "channels" / a.id / "channel.json"
    with locked():
        c = read_json(f) if f.is_file() else {
            "id": a.id, "name": a.name or a.id, "language": a.language or "en",
            "timezone": a.timezone or "Asia/Kolkata", "default_hashtags": [],
            "platforms": json.loads(json.dumps(DEFAULT_PLATFORMS))}
        before = json.dumps(c, sort_keys=True)
        if a.name:
            c["name"] = a.name
        if a.language:
            c["language"] = a.language
        for plat, handle in (("instagram", a.instagram), ("youtube", a.youtube)):
            if handle is None:
                continue
            # A template's placeholder is not an account: keep it null so agents skip it.
            h = handle.strip() or None
            if h and re.search(r"your[_ ]?(instagram|youtube|marathi)|^@?yourname$", h, re.I):
                h = None
            c["platforms"].setdefault(plat, json.loads(json.dumps(DEFAULT_PLATFORMS[plat])))["handle"] = h
        changed = json.dumps(c, sort_keys=True) != before or not f.is_file()
        if changed:
            f.parent.mkdir(parents=True, exist_ok=True)
            (f.parent / "videos").mkdir(exist_ok=True)
            (f.parent / "videos" / ".gitkeep").touch()
            write_json(f, c)
            if a.commit:
                git_commit([f, f.parent / "videos" / ".gitkeep"], f"channel: {a.id}")
    push_err = git_push() if a.push and changed else None
    index_err = None
    if changed and a.reindex and store_repo():
        try:
            update_index(store_repo())
        except StoreError as exc:
            index_err = str(exc)
    print(json.dumps({"id": a.id, "changed": changed, "push_error": push_err, "index_error": index_err,
                      "handles": {k: v.get("handle") for k, v in c["platforms"].items()}}))


def cmd_reindex(a) -> None:
    repo = store_repo()
    if not repo:
        die("no video_store in library.json")
    try:
        update_index(repo)
    except StoreError as exc:
        die(str(exc))
    print(json.dumps({"index": f"https://github.com/{repo}/blob/main/index.json",
                      "videos": sum(1 for _, v in videos() if v["media"].get("url"))}))


def confirm_batch(ids: set[str]) -> list[str]:
    """Compare every uploaded file with GitHub's own sha256; a wrong or missing
    one loses its url again, so the next `store` sends it once more."""
    errs, digests = [], {}
    for d, v in videos():
        if v["id"] not in ids:
            continue
        ch = v["channel"]
        if ch not in digests:
            try:
                digests[ch] = asset_digests(store_repo(), ch)
            except StoreError as exc:   # not confirmed: the next `store` checks again without a new upload
                digests[ch] = {}
                errs.append(str(exc))
        if digests[ch].get(f"{v['id']}.mp4") != v["media"]["sha256"]:
            v["media"]["url"] = None
            write_json(d / "video.json", v)
            errs.append(f"{v['id']}: GitHub's checksum does not match")
    return errs


def cmd_store(a) -> None:
    if not store_repo():
        die("no video_store in library.json")
    todo = [(d, v) for d, v in videos(a.channel)
            if (not a.id or v["id"] == a.id) and (a.force or not v["media"].get("url"))]
    done, errs = [], []
    batch = len(todo) > 1
    stored = {c: asset_digests(store_repo(), c) for c in {v["channel"] for _, v in todo}} if batch and not a.force else {}
    if batch:   # make each release once, before the parallel uploads
        for c in {v["channel"] for _, v in todo}:
            if gh("release", "view", c, "--repo", store_repo(), check=False).returncode:
                gh("release", "create", c, "--repo", store_repo(), "--title", f"{c} videos",
                   "--notes", f"Videos for channel {c}. index.json lists each with its sha256.")

    def one(dv):
        d, v = dv
        try:
            return {"id": v["id"], "url": store_one(d, v, commit=a.commit and not batch, index=not batch,
                                                    stored=stored.get(v["channel"]))}, None
        except (StoreError, OSError, subprocess.SubprocessError) as exc:
            return None, f"{v['id']}: {exc}"

    with ThreadPoolExecutor(max(1, a.jobs if batch else 1)) as ex:
        for n, (ok, err) in enumerate(ex.map(one, todo), 1):
            done += [ok] if ok else []
            errs += [err] if err else []
            if batch:
                print(f"{n}/{len(todo)} {ok['id'] if ok else 'FAILED ' + err}", file=sys.stderr, flush=True)
    if batch and done:
        errs += confirm_batch({r["id"] for r in done})
        update_index(store_repo())
        if a.commit:
            git_commit([d / "video.json" for d, _ in todo], f"store: {len(done)} videos")
    print(json.dumps({"stored": done, "errors": errs}, indent=2))
    sys.exit(1 if errs else 0)


def cmd_fetch(a) -> None:
    d, v = find(a.id)
    m = v["media"]
    if m.get("file") and (d / m["file"]).is_file() and (
            not m.get("url") or sha256(d / m["file"]) == m["sha256"]):
        print(d / m["file"])
        return
    if not m.get("url"):
        die(f"{a.id}: no local file and no url")
    cache = Path(a.dest or (Path.home() / ".cache" / "reel-library")) / v["channel"]
    cache.mkdir(parents=True, exist_ok=True)
    dest = cache / f"{v['id']}.mp4"
    if not (dest.is_file() and sha256(dest) == m["sha256"]):
        tmp = dest.with_suffix(".part")
        with urllib.request.urlopen(m["url"], timeout=60) as r, tmp.open("wb") as fh:
            shutil.copyfileobj(r, fh)
        if sha256(tmp) != m["sha256"]:
            tmp.unlink()
            die(f"{a.id}: downloaded file does not match sha256; refusing it")
        tmp.replace(dest)
    print(dest)


def check_all() -> list[str]:
    errs: list[str] = []
    try:
        import jsonschema  # type: ignore
        vs = read_json(ROOT / "schema" / "video.schema.json")
        cs = read_json(ROOT / "schema" / "channel.schema.json")
    except ImportError:
        jsonschema = None
    chs = channels()
    if jsonschema:
        for cid, c in chs.items():
            for e in jsonschema.Draft202012Validator(cs).iter_errors(c):
                errs.append(f"channel {cid}: {e.message}")
    for cid, c in chs.items():
        errs += [f"channel {cid}: collaborator {x} is not a channel" for x in c.get("collaborators") or [] if x not in chs or x == cid]
    seen: dict[str, str] = {}
    for d, v in videos():
        rel = d.relative_to(ROOT)
        if jsonschema:
            bad = [f"{rel}: {e.message}" for e in jsonschema.Draft202012Validator(vs).iter_errors(v)]
            if bad:
                errs += bad
                continue
        ch = chs.get(v.get("channel"))
        if not ch:
            errs.append(f"{rel}: channel {v.get('channel')} has no channel.json")
            continue
        if rel.parts[1] != v["channel"]:
            errs.append(f"{rel}: stored under {rel.parts[1]} but channel is {v['channel']}")
        m = v["media"]
        f = d / (m.get("file") or "")
        if m.get("file") and f.is_file():
            if sha256(f) != m["sha256"]:
                errs.append(f"{rel}: video file does not match sha256")
        elif not m.get("url"):
            errs.append(f"{rel}: no video file and no url")
        if store_repo() and not m.get("url"):
            errs.append(f"{rel}: not in the video store yet (run: reel_lib.py store {v['id']})")
        if m.get("url") and store_repo() and not m["url"].startswith(f"{ASSET_BASE}/{store_repo()}/"):
            errs.append(f"{rel}: url is not in the video store {store_repo()}")
        if m["sha256"] in seen:
            errs.append(f"{rel}: same video as {seen[m['sha256']]}")
        seen[m["sha256"]] = str(rel)
        for p, conf in ch["platforms"].items():
            if p not in v["platforms"]:
                errs.append(f"{rel}: no state for platform {p}")
            c = v["captions"].get(p)
            if not c:
                errs.append(f"{rel}: no caption for {p}")
                continue
            text = c.get("text") or c.get("description") or ""
            if len(text) > conf.get("caption_max", 10**9):
                errs.append(f"{rel}: {p} caption is {len(text)} chars, max {conf['caption_max']}")
            if "title" in c and len(c["title"]) > conf.get("title_max", 10**9):
                errs.append(f"{rel}: {p} title is {len(c['title'])} chars, max {conf['title_max']}")
        for p, st in v["platforms"].items():
            if st["status"] == "hold" and not st.get("error"):
                errs.append(f"{rel}: {p} is on hold without a reason")
            if st["status"] == "posted" and not st.get("post_url"):
                errs.append(f"{rel}: {p} is posted but has no post_url")
    return errs


def cmd_check(a) -> None:
    errs = check_all()
    for e in errs:
        print(e)
    print(f"{len(errs)} problem(s) in {len(videos())} video(s), {len(channels())} channel(s)")
    sys.exit(1 if errs else 0)


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(prog="reel_lib", description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("add")
    s.add_argument("--channel", required=True)
    s.add_argument("--video", required=True)
    s.add_argument("--run-dir")
    s.add_argument("--post-json")
    s.add_argument("--title")
    s.add_argument("--slug")
    s.add_argument("--source")
    s.add_argument("--template")
    s.add_argument("--commit", action="store_true")
    s.add_argument("--store", action="store_true",
                   help="also upload to the video store (library.json)")
    s.add_argument("--push", action="store_true", help="pull --rebase and push after committing")
    s.add_argument("--caption")
    s.add_argument("--hashtags", help="space-separated")
    s.add_argument("--lang")
    s.add_argument("--subs", help="subtitle file (.srt)")
    s.add_argument("--link", action="append", help="name=url, e.g. source=https://github.com/o/r; repeatable")
    s.add_argument("--keyword", help="the word viewers comment to get the link")
    s.add_argument("--pinned", help="comment to pin")
    s.add_argument("--dm", help="reply to send people who comment the keyword")
    s.set_defaults(fn=cmd_add)

    s = sub.add_parser("channel")
    s.add_argument("id")
    s.add_argument("--name")
    s.add_argument("--instagram")
    s.add_argument("--youtube")
    s.add_argument("--language")
    s.add_argument("--timezone")
    s.add_argument("--reindex", action="store_true", help="refresh the video repo's index.json when it changed")
    s.add_argument("--commit", action="store_true")
    s.add_argument("--push", action="store_true")
    s.set_defaults(fn=cmd_channel)

    s = sub.add_parser("store")
    s.add_argument("id", nargs="?")
    s.add_argument("--channel")
    s.add_argument("--jobs", type=int, default=3, help="uploads at the same time (batches)")
    s.add_argument("--force", action="store_true", help="upload again even with a url")
    s.add_argument("--commit", action="store_true")
    s.set_defaults(fn=cmd_store)

    for name, fn in (("claim", cmd_claim), ("posted", cmd_posted),
                     ("fail", cmd_fail), ("retry", cmd_retry),
                     ("hold", cmd_hold), ("release", cmd_release)):
        s = sub.add_parser(name)
        s.add_argument("id")
        s.add_argument("platform")
        if name == "claim":
            s.add_argument("--agent", required=True)
        if name == "posted":
            s.add_argument("--url", required=True)
        if name in ("fail", "hold"):
            s.add_argument("--reason", required=True)
        s.add_argument("--commit", action="store_true")
        s.add_argument("--push", action="store_true")
        s.set_defaults(fn=fn)

    s = sub.add_parser("queue")
    s.add_argument("--date")
    s.add_argument("--commit", action="store_true")
    s.set_defaults(fn=cmd_queue)

    s = sub.add_parser("status")
    s.add_argument("--channel")
    s.set_defaults(fn=cmd_status)

    s = sub.add_parser("fetch")
    s.add_argument("id")
    s.add_argument("--dest")
    s.set_defaults(fn=cmd_fetch)

    sub.add_parser("check").set_defaults(fn=cmd_check)
    sub.add_parser("reindex", help="rebuild the video repo's index.json from the library").set_defaults(fn=cmd_reindex)

    a = ap.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
