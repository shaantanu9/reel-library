# Shodkk posts daily, without scholarship videos

**Date:** 2026-12-28
**Type:** Feature

## Summary

Shodkk now posts 2 videos a day at 18:00. Its scholarships are not running, so every video about them is on hold and the
poster refuses new ones by itself.

## Changes

- `not_running` in `channel.json`: words for things a channel does not offer now. `off_air()` in `lib/post_youtube.py` leaves out a video that uses one in its title, caption or script, and says which.
- Videos about scholarships or donations put on hold, including 7 that only show it on screen.
- 13 titles that ran two phrases together are separated.

## Files Modified

- `lib/post_youtube.py`, `tests/test_post.py`, `channels/shodkk/channel.json`
- `channels/shodkk/videos/*/video.json` (holds, titles)
- `docs/TODO.md`, `docs/youtube-channels.md`
