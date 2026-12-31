"""Matching hand-uploaded YouTube videos to records: no network."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "lib"))
import fill_youtube as f  # noqa: E402


def rec(i, st="ready", s=40.4):
    return Path("x"), {"id": i, "media": {"duration_s": s}, "platforms": {"youtube": {"status": st}},
                       "captions": {"youtube": {"title": "T", "description": "D", "tags": "a, b c"}}, "language": "en"}


def vid(i, title, privacy="private", up="processed", dur="PT41S"):
    return {"id": i, "snippet": {"title": title}, "status": {"privacyStatus": privacy, "uploadStatus": up}, "contentDetails": {"duration": dur}}


def test_only_finished_private_uploads_named_after_a_ready_record_match():
    recs = [rec("vy-one-en"), rec("vy-two-en"), rec("vy-done-en", "posted"), rec("vy-long-en", s=90), rec("vy-pub-en")]
    vids = [vid("1", "vy one en"), vid("1b", "vy-one-en.mp4"), vid("2", "vy-two-en", up="uploaded", dur="P0D"), vid("3", "vy-done-en"),
            vid("4", "vy-long-en"), vid("5", "vy-pub-en", privacy="public"), vid("6", "My holiday")]
    hits, notes = f.match(vids, recs)
    assert [(y["id"], v["id"]) for y, _, v in hits] == [("1", "vy-one-en")]
    assert len(notes) == 4 and "twice" in notes[0] and "processing" in notes[1] and "posted" in notes[2] and "90s here" in notes[3]


def test_the_details_come_from_the_record():
    b = f.body(vid("1", "x"), rec("a")[1])
    assert b["snippet"]["title"] == "T" and b["snippet"]["tags"] == ["a", "b c"]
    assert b["status"]["privacyStatus"] == "public" and b["status"]["containsSyntheticMedia"] and not b["status"]["selfDeclaredMadeForKids"]
    assert f.seconds("PT1M2S") == 62 and f.seconds("P0D") == 0


def test_a_batch_is_ten_reserved_first_and_never_one_already_uploaded():
    def r(i, st, pr, by=None):
        d, v = rec(i, st); v.update(priority=pr, created="x"); v["media"].update(width=1080, height=1920)
        v["captions"]["youtube"]["title"] = "Title " + i; v["platforms"]["youtube"]["claimed_by"] = by; return d, v
    recs = [r(f"n{i}", "ready", i) for i in range(15)] + [r("mine", "scheduled", 0, f.HAND), r("daily", "scheduled", 99, "post-youtube"), r("held", "hold", 99)]
    got = [v["id"] for v in f.next_batch(recs, {f.key("n14"), f.key("Title n13")}, 10)]
    assert got == ["mine"] + [f"n{i}" for i in range(12, 3, -1)]
    y = vid("1", "mine"); assert [v["id"] for _, _, v in f.match([y], recs)[0]] == ["mine"]
