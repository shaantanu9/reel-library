# Planned times for videos, and the Shodkk song Shorts

**Date:** 2027-01-02
**Type:** Feature

## Summary

A video can have its own day and time. The daily job uploads it up to 26 hours early and YouTube makes it public at
that time. The 16 Shodkk song Shorts are in the library; the 12 that were never posted are planned.

## Changes

- `lib/post_youtube.py`: `go_live`, `too_early`; `--publish-at` for a planned video; `captions.youtube.category`
- Extended the existing poster instead of adding a second scheduler

## Files Created

- `channels/shodkk/videos/2026-11-23_song-*` (16 folders)

## Files Modified

- `lib/post_youtube.py`, `tests/test_post.py` (one new test), `docs/youtube-channels.md`, `docs/TODO.md`, `WORKTREES.md`
