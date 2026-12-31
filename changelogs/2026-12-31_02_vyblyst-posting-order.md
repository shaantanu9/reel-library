# VybLyst posts to YouTube, most popular first

**Date:** 2026-12-31
**Type:** Feature

## Summary

@vyblyst is signed in and posts as many videos a day as YouTube accepts.

## Changes

- `lib/post_youtube.py`: a video with a higher `priority` goes first; without it nothing changes.
- `priority` in the schema; VybLyst skill reels use their GitHub stars, with a repo's later skills much further back.
- VybLyst `daily_cap` 100 (the API's daily total for all channels). A YouTube limit stops the run and the video stays ready.

## Files Modified

- `lib/post_youtube.py`, `schema/video.schema.json`, `tests/test_post.py`, `channels/vyblyst/channel.json`, `docs/`
