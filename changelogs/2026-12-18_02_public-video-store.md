# Public video store and public library

**Date:** 2026-12-18
**Type:** Feature

## Summary

Videos moved out of this repo into release assets of the public `shaantanu9/reel-videos` repo (one release per
channel). Each `video.json` links its video by url + sha256; `store` uploads, downloads the public copy back to
check it, records the url and updates the video repo's `index.json`. This repo is public: it says which channel,
which account, how many per day and which caption.

## Changes

- `lib/reel_lib.py`: `library.json` video store; `store` command; `add --store`; `check` requires a stored url;
  `queue` lists only stored videos; `fetch` prefers a local copy only when its sha matches; `source.run` keeps the
  run folder's name instead of an absolute path.
- `tests/fake_gh.py` + 3 tests: upload and link, failed upload then retry, fetch with no local file.
- `README.md`, `AGENTS.md`: two public repos; handle and daily-cap rules for agents.
- `.gitignore`: local video copies.

## Files Created

- `library.json`, `tests/fake_gh.py`, `changelogs/2026-12-18_02_public-video-store.md`

## Files Modified

- `lib/reel_lib.py`, `tests/test_reel_lib.py`, `README.md`, `AGENTS.md`, `docs/TODO.md`, `docs/ISSUES.md`,
  `.gitignore`, `channels/kaabil/videos/*/video.json`
