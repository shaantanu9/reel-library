# TODO

Updated: 2026-12-18
What it is for: every owner request and everything planned but not built. Problems: [ISSUES.md](ISSUES.md).

## Decisions needed from the owner

- Channel list: only `kaabil` exists. Which other channels, platforms, handles, daily caps and posting times?
- Account handles for `kaabil` on Instagram and YouTube (both `null`, so agents must not post yet), and any
  other channels with their daily caps and posting times.

## Owner requests log

| date | request (owner's words, short) | status | where / proof |
|---|---|---|---|
| 2026-12-18 | "the video repo to be public ... all the flow for video caption channel where to post public so the agent knows what and how many to pick and which instagram" | ✅ both repos public; videos in `reel-videos` releases; checked from anonymous clones | README, AGENTS.md |
| 2026-12-18 | "make the repo and link to the bot, repo holds the video for now; later a new repo for video with links so the bot knows what to download; make it all flow, confirm, I will test end to end" | 🟡 built; tested locally (owner test guide kept in the private bot repo); not pushed; no Telegram-started render yet; no real platform post | this repo, the render bot (private repo) |

## P1

- An upload agent per platform (Instagram, YouTube) that runs the AGENTS.md loop.
- Channel choice per job in the bot (now one channel from `.env`).
