# reel-library: videos per channel with captions and posting state

**Date:** 2026-12-18
**Type:** Feature

## Summary

New repo holding every rendered video per channel with a `video.json` record (media, captions per platform,
state per platform), a CLI to add, validate, queue, claim, report and fetch, and a guide for upload agents.

## Changes

- `lib/reel_lib.py`: add, check, queue, status, claim, posted, fail, retry, fetch; file lock; git commits.
- `schema/`: channel and video JSON Schemas.
- `channels/kaabil/channel.json`: first channel (Instagram 2/day, YouTube 1/day).
- `AGENTS.md`, `README.md`, `docs/TODO.md`, `docs/ISSUES.md`.
- `tests/test_reel_lib.py`: 7 tests through the real CLI.

## Files Created

- all of the above
