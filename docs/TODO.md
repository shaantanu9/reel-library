# TODO

Updated: 2026-12-25
What it is for: every owner request and everything planned but not built. Problems: [ISSUES.md](ISSUES.md).

## Decisions needed from the owner

- `vyblyst` (13 videos) and `kaabil` (4): the owner will make a dedicated YouTube channel (decided 2026-12-25). Nothing
  is posted until its handle is in `channel.json` and it is signed in on the posting machine. Instagram handles too.

## Owner requests log

| date | request (owner's words, short) | status | where / proof |
|---|---|---|---|
| 2026-12-25 | add the 38 Drishan Shorts | ✅ stored and claimed by `drishan-daily-job`, which posts them to @drishanai and marks each one posted | `channels/drishan/` |
| 2026-12-18 | "the video repo to be public ... all the flow for video caption channel where to post public so the agent knows what and how many to pick and which instagram" | ✅ both repos public; videos in `reel-videos` releases; checked from anonymous clones | README, AGENTS.md |
| 2026-12-18 | "make the repo and link to the bot, repo holds the video for now; later a new repo for video with links so the bot knows what to download; make it all flow, confirm, I will test end to end" | 🟡 built; tested locally (owner test guide kept in the private bot repo); not pushed; no Telegram-started render yet; no real platform post | this repo, the render bot (private repo) |

## P1

- An upload agent per platform (Instagram, YouTube) that runs the AGENTS.md loop.
- Channel choice per job in the bot (now one channel from `.env`).
