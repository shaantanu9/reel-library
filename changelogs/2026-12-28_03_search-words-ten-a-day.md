# Search-based titles, tags and 10 uploads a day

**Date:** 2026-12-28
**Type:** Feature

## Summary

Titles, descriptions and tags for the Shodkk, Myind (iPhone) and Drishan videos now use the words people type into YouTube.
Shodkk and Myind post up to 10 a day.

## Changes

- `lib/seo.py` writes the words from `channels/<channel>/seo.json` and checks YouTube's limits.
- `lib/post_youtube.py` sends real tags, and leaves room in the daily limit for videos another job has already claimed.
- 48 Myind Mac videos on hold: they show 1.3, and the store has 1.0.4. One "no ads" video and one store preview too.

## Files Created

- `lib/seo.py`, `channels/{shodkk,myind,drishan}/seo.json`, `docs/youtube-search-words.md`

## Files Modified

- `lib/post_youtube.py`, `channels/{shodkk,myind}/channel.json`, the video records of the three channels
