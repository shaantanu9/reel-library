# Channels from renderers, links, keyword flow, push, and a complete index.json

**Date:** 2026-12-18
**Type:** Feature

## Summary

Any renderer can file videos: `channel` creates or updates a channel from the renderer's account (handles only; caps
and times stay the owner's; template placeholders stay null). `add` takes captions, hashtags, language and
subtitles explicitly, records links (GitHub repo or product, homepage, VybLyst page) and the comment-keyword flow
(keyword, pinned comment, DM reply), puts the links in the YouTube description, and `--push` publishes at once.
The video repo's `index.json` now lists every channel with its accounts, daily caps and times, and every stored
video with captions, links, keyword flow, where to post, a status snapshot and a link to its live record.

## Changes

- `lib/reel_lib.py`: `channel` (+ `--reindex`), `reindex`; `add --caption --hashtags --lang --subs --link --keyword
  --pinned --dm --push`; `--push` on claim/posted/fail/retry; queue items carry links and engagement;
  `update_index` writes channels + full video entries.
- `library.json`: `library_repo` (for record links).
- `schema/video.schema.json`: `language`, `links`, `engagement`.
- `AGENTS.md`, `README.md`: links and keyword rules.
- `tests/test_reel_lib.py`: 6 tests.

## Files Created

- `changelogs/2026-12-18_03_channels-links-index.md`

## Files Modified

- `lib/reel_lib.py`, `library.json`, `schema/video.schema.json`, `tests/test_reel_lib.py`, `AGENTS.md`, `README.md`
