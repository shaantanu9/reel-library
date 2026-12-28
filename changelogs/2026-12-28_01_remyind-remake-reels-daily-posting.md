# ReMyind videos remade, a reel page, and daily YouTube posting

**Date:** 2026-12-28
**Type:** Feature

## Summary

The 110 ReMyind videos were replaced with versions that end on a spoken and pressed "Download remyind" button, and 8 new
ones were added. A page plays every video one at a time. YouTube posting got a daily script, because only Drishan had one.

## Changes

- ReMyind: 110 videos, scripts, pictures and captions replaced under the same ids; 7 stories and 1 explainer added; all on hold.
- `site/reels.html`: scroll through the videos one by one, linked from the main page.
- `lib/post_youtube.py`: vertical videos first; the same title is never posted twice on one channel.
- `lib/post_daily.sh`: plan, post, install or remove a daily run. Not installed yet.
- 4 Shodkk videos that say "apply before 7 November" and 1 Diwali video put on hold.

## Files Created

- `site/reels.html`, `lib/post_daily.sh`, `channels/remyind/videos/2026-12-28_*` (8)

## Files Modified

- `lib/post_youtube.py`, `tests/test_post.py`, `site/index.html`, `docs/TODO.md`, `docs/youtube-channels.md`, `channels/remyind`, `channels/shodkk`, `channels/myind`
