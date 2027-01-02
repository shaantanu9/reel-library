# YouTube channels: what is connected and how to add one

Updated: 2026-12-31
What it is for: the owner's steps for a new channel, and which channels can post through the API today.
Related: [README](../README.md) · [AGENTS](../AGENTS.md)

| channel | YouTube | can post |
|---|---|---|
| myind | @myindai | yes, signed in; nothing posts it daily yet (see below) |
| drishan | @drishanai | yes, its daily job does |
| shodkk | @shodkkorg | yes; up to 10 a day at 18:00 since 2026-12-28 (`lib/post_daily.sh`) |
| vyblyst | @vyblyst (made 2026-12-27) | yes, signed in 2026-12-31; as many a day as YouTube takes (owner, 2026-12-31; cap 100 = the API's daily total for all channels), highest `priority` first (stars, one repo at a time) |
| remyind | to make: ReMyind, @remyind | 118 finished videos, all on hold for the owner to watch |
| unmute | to make: Unmute, @unmuteapp | after the steps below |
| droppe | to make: Droppe, @droppeapp | after the steps below |
| workpulse | to make: WorkPulse, @workpulse | after the steps below |
| kaabil | to make: Kaabil.ai, @kaabilai | after the steps below |
| utsavmandal | to make: Utsav Mandal, @utsavmandalapp (@utsavmandal belongs to someone else) | after the steps below |

**Blocked since 2026-12-27:** after the first new channel, YouTube asks the owner for a one-time check (a six-second
video of yourself, or an ID) before it allows more. Approval usually takes a few hours. It is done in YouTube Studio
on the Myind Ai channel.

## Post every day

`lib/post_daily.sh` posts the next ready videos of the channels you name, up to each channel's daily limit.
Drishan has its own daily job, so leave it out here.

```sh
lib/post_daily.sh --plan myind shodkk          # what would go up; nothing is sent
lib/post_daily.sh --install 18 myind shodkk    # every day at 18:00
lib/post_daily.sh --remove                     # stop it
```

Vertical videos go first. A title that is already on the channel, or is the wide twin of a vertical one, is left out.

### Give a video its own day and time

Put the time, with its zone, in the record: `platforms.youtube.planned_for` in `video.json`, for example
`2027-01-04T18:00:00+05:30`. The daily run leaves the video alone until the day before, uploads it as private, and
YouTube makes it public at that time, so this Mac can be off then. The record says "posted" from the upload on.
A video without `planned_for` goes public in the next run, as before. `captions.youtube.category` sets the YouTube
category (10 is Music).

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
