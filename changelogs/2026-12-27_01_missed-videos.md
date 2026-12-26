# Missed videos and the channel check

**Date:** 2026-12-27
**Type:** Fix

## Summary

A checksum comparison of every local video found 94 finished ones that were not stored. They are stored now: 809 in all.

## Changes

- 49 Myind, 21 Utsav Mandal, 11 Drishan, 7 Droppe, 5 Kaabil and 1 Shodkk video added; older cuts and silent clips are on hold with the reason.
- `lib/post_youtube.py` asks YouTube which channel is connected and refuses a different one (`right_channel`).
- `vyblyst` has its handle, @vyblyst.

## Files Modified

- `lib/post_youtube.py`, `tests/test_post.py`, `docs/TODO.md`, `docs/ISSUES.md`, `docs/youtube-channels.md`, `channels/`
