# For upload agents: what to post, where, and how to report back

Updated: 2026-12-26
What it is for: the only page an agent that posts videos needs. Everything goes through `lib/reel_lib.py`;
never edit a `video.json` by hand.
Related: [README.md](README.md) · [schema/](schema/)

## The loop

```sh
git pull --rebase                                   # get the newest library
python3 lib/reel_lib.py queue --commit              # what is due today, per channel/platform
cat queue.json                                      # items[]: channel, platform, video_id, slot, caption, media
```

For each item, in order:

```sh
python3 lib/reel_lib.py claim <video_id> <platform> --agent <your-name> --commit
git push                                            # rejected push = someone else claimed; pull and skip it
VIDEO=$(python3 lib/reel_lib.py fetch <video_id>)   # downloads from reel-videos, checks sha256, prints the path
# post $VIDEO with the item's caption (instagram: caption.text; youtube: caption.title + caption.description)
python3 lib/reel_lib.py posted <video_id> <platform> --url <public post url> --commit
# or, if the platform refused it:
python3 lib/reel_lib.py fail <video_id> <platform> --reason "<platform's message>" --commit
git push
```

## Rules

- Post only what `queue.json` lists, at or after its `slot` (in the channel's `timezone`), to the account in
  the item's `handle`. An item with `handle: null` has no account yet: do not post it.
- How many: `queue.json` already keeps to each platform's `daily_cap`; never post more than it lists.
- `claim` before posting. `claim` refuses a video that is not `ready`, so two agents never post the same one.
- Never post a video already `posted` on that platform. `posted` refuses a second time.
- Use the caption **exactly** as given; it was written from the video itself.
- Links (`links`: `source` = the GitHub repo or product, `homepage`, `listing` = its VybLyst page) are already in the
  YouTube description. Instagram captions cannot link: if `engagement.keyword` is set, pin `engagement.pinned_comment`
  and send `engagement.dm_reply` to people who comment the keyword.
- `fetch` refuses a file whose sha256 does not match; then do not post, run `fail` with the reason.
- Platform logins and tokens live in your own `.env`, never in this repo.
- `python3 lib/reel_lib.py status` shows counts; `python3 lib/reel_lib.py check` must pass before you push.

## States per platform

`ready` → `claim` → `scheduled` → `posted` (with `post_url`) or `failed` (with `error`) → `retry` → `ready`.
`hold` (with the reason in `error`) is never queued; only the owner's word releases it.

For YouTube, `lib/post_youtube.py --channel <id>` runs this whole loop. Without `--go` it only shows the plan.
