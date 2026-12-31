# Fill in videos uploaded by hand

**Date:** 2026-12-31
**Type:** Feature

## Summary

The owner uploads files in YouTube Studio; `lib/fill_youtube.py` finds them by file name and adds everything else.

## Changes

- Matches private videos named after a ready record, checks the length, sets title, description, tags, language, AI label
  and public, reads it back, adds subtitles, and marks the record posted so the daily job never uploads it again.
- `--batch FOLDER`: copies the next 10 there and reserves them, so the daily job skips them (owner: "always make a batch of 10").
- A video still processing, uploaded twice or of another length is left alone and named.

## Files Created

- `lib/fill_youtube.py`, `tests/test_fill.py`
