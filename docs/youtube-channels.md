# YouTube channels: what is connected and how to add one

Updated: 2026-12-27
What it is for: the owner's steps for a new channel, and which channels can post through the API today.
Related: [README](../README.md) · [AGENTS](../AGENTS.md)

| channel | YouTube | can post |
|---|---|---|
| myind | @myindai | yes |
| drishan | @drishanai | yes, its daily job does |
| shodkk | @shodkkorg | yes |
| vyblyst | @vyblyst (made 2026-12-27) | after its one sign-in, step 3 |
| remyind | to make: ReMyind, @remyind | no finished video yet |
| unmute | to make: Unmute, @unmuteapp | after the steps below |
| droppe | to make: Droppe, @droppeapp | after the steps below |
| workpulse | to make: WorkPulse, @workpulse | after the steps below |
| kaabil | to make: Kaabil.ai, @kaabilai | after the steps below |
| utsavmandal | @utsavmandal exists already; the owner checks if it is theirs. If not: @utsavmandalapp | after the steps below |

**Blocked since 2026-12-27:** after the first new channel, YouTube asks the owner for a one-time check (a six-second
video of yourself, or an ID) before it allows more. Approval usually takes a few hours. It is done in YouTube Studio
on the Myind Ai channel.

## Add a channel (owner, about 5 minutes each)

One Google account can hold all of them.

1. Open https://www.youtube.com/channel_switcher and press **Create a channel**. Give the app's name and pick a handle.
2. Open https://www.youtube.com/verify with that channel selected and confirm the phone number. Custom thumbnails need it.
3. Connect it. A browser opens; choose the new channel, then allow.

```sh
~/.local/share/yt-upload/venv/bin/python ~/.claude/skills/youtube-upload-api/upload.py auth --channel droppe
```

4. Save its handle in this library.

```sh
python3 lib/reel_lib.py channel droppe --youtube @thehandle --commit --push
```

## Limits

- The API allows 100 uploads a day for all channels together. YouTube also has its own limit per channel, about 10 a day on a new one.
- Every channel here starts at 2 a day. Many similar videos at once can count as spam.
- Collaborators are invited by hand: Studio, the video, Details, Show more, Collaboration. Each invited channel must accept.
