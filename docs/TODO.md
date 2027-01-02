# TODO

Updated: 2026-12-31
What it is for: every owner request and everything planned but not built. Problems: [ISSUES.md](ISSUES.md).

## Decisions needed from the owner

- Pass YouTube's one-time check, so six more channels can be made, then sign in once for each: [steps](youtube-channels.md).
- 77 of the 660 new videos have no saved script, only a caption. Say if they should be transcribed.

- `vyblyst` (13 videos) and `kaabil` (4): the owner will make a dedicated YouTube channel (decided 2026-12-25). Nothing
  is posted until its handle is in `channel.json` and it is signed in on the posting machine. Instagram handles too.

## Owner requests log

| date | request (owner's words, short) | status | where / proof |
|---|---|---|---|
| 2027-01-01 | "do all, working, correct, and push all": the 28 app films in the new look, the Superpowers explainer and four short clips from it | 🟡 | 28 records keep their id and caption and have a new video; 5 added under `channels/vyblyst/`; every one on hold. Left: the owner watches and releases them |
| 2027-01-02 | "upload 10 today now with all the detail possible, then give me 10 I will upload; do this daily" | 🔧 | Daily job posts up to 10 a channel at 18:00; 10 VybLyst files wait in `~/Movies/vyblyst-manual-upload/next-10` for the owner (`lib/fill_youtube.py`). Shodkk has 2 videos left after today |
| 2027-01-02 | Shodkk YouTube: "we have the videos for that; add all and schedule daily all the videos we have, end to end, set this up" | 🔧 | The 16 song Shorts are filed; 4 uploaded on 2 January and checked on YouTube: they go public on 3 January at 07:00, 10:00, 13:00 and 19:00 (Savitribai's Jayanti). YouTube's limit stopped the rest (10 in 24 hours; 6 had gone up the evening before), so 6 wait for the next run; then one on 9 January, one on 11 April (Phule Jayanti). The daily job uploads each a day early and YouTube makes it public. All other ready Shodkk videos were already posted by 1 January. 73 stay on hold, 47 of them because they speak about or show scholarships or donations (owner, 2026-12-28) |
| 2026-12-31 | "I upload in bulk by hand, you add title and all details by API" and "always make a batch of 10" | ✅ first 10 filled and public 2026-12-31 | `lib/fill_youtube.py --batch` / `--go`, `tests/test_fill.py` |
| 2026-12-31 | VybLyst on YouTube: "no daily, I want to have all the usages as we have many videos" | 🔧 | first run 2026-12-31 12:01: 10 public (all checked on YouTube), then YouTube's own daily limit. Phone verified and the daily 18:00 job on for vyblyst 2026-12-31; a second run at 12:15 still got the daily limit, so the new limit shows on the next day's run |
| 2026-12-31 | "make 50 videos for each app (Kaabil, Unmute, Drishan, Relog, Myind file manager, WorkPulse, VybLyst): real pains people search for, result first, then the story, SEO keywords" and "push all to reel-library" | 🟡 | 350 films filed and in the video store (sha256 checked), 50 per app, every one on hold. Left: the owner watches them and takes them off hold, a few a day |
| 2026-12-31 | VybLyst skill videos: "with detailed descriptions, proper SEO, add all in the reel library and the other repo" | 🔧 | being filed under `channels/vyblyst/` as they are finished; none posted: @vyblyst still needs its one sign-in |
| 2026-12-28 | "titles, details and keywords that already get traffic in search; upload 10 a day as the API allows; for Shodkk and all other reel-library videos" | 🟡 | titles, descriptions and tags from real searches for 60 videos ([words](youtube-search-words.md)); 2026-12-28: 10 Shodkk and 10 Myind public; daily run at 18:00 for Shodkk, Myind and Drishan. Not done: about 310 videos of 7 apps have no connected channel; 48 Myind Mac videos wait for 1.3 in the store |
| 2026-12-28 | Shodkk scholarships: "no, it is not running; stop those videos and other ads, work on the flow" | ✅ | every Shodkk video about scholarships or donations is on hold; the poster also leaves out any video that uses a word from `not_running` in `channels/shodkk/channel.json` (tested); 10 frames of every remaining video were looked at, and 7 that only show it on screen are held too; no Shodkk ad is live in the 3 Meta accounts |
| 2026-12-28 | "for now first Shodkk, use this channel, create the API and start uploading the Shodkk videos" | ✅ | the API and sign-in already existed; 2 public, then 2 a day at 18:00 |
| 2026-12-28 | "on youtube also, are we not sharing the content properly; work on that, make it working" | 👤 | cause: only Drishan had a daily job (30 posted); Myind and Shodkk are signed in but nothing posted them. Shodkk is on: first 2 public 2026-12-28 (M352xOoLA4g, PtPQ86TfpkY), then 2 a day at 18:00; Myind too since 2026-12-28, now up to 10 a day each; VybLyst waits for its sign-in; the others have no channel yet |
| 2026-12-27 | ReMyind videos: "scroll like reel", improve them, add the explainer, a CTA on all ("download remyind, install free, improve learning"), a "learn without learning" story, "make 1 proper working", and a channel | 👤 | reel page `site/reels.html`; tool in the private ReMyind kit; all 118 made with the spoken and pressed "Download remyind" ending (110 remade, 7 stories, 1 explainer), 118 pass the picture and sound checks, name heard right in all 118; owner said yes 2026-12-28 to replacing the 110 here, adding the 8 and publishing the reel page (all stay on hold); the channel waits for the owner (YouTube) |
| 2026-12-26 | "upload all these videos to reel-videos / reel-library with all scripts and the end to end flow; search the PC for other videos and upload them at proper locations" | ✅ | 809 of 809 stored, each checksum equal to GitHub's own (2026-12-27) |
| 2026-12-27 | "once all is in GitHub I can delete the local videos, not the code; check if any are missing anywhere" | ✅ | every local video compared with GitHub by checksum; 94 missed videos found and stored; videos showing real names went to the private kits; the delete list is kept on the owner's Mac |
| 2026-12-27 | "make channels for workpulse, kaabil ai and utsavmandal too" | 👤 | waits for YouTube's check of the owner |
| 2026-12-26 | "create a channel for each: vyblyst, remyind, unmute, droppe; have an API for all this to work and make it all run" | 👤 | VybLyst made; the rest wait for YouTube's check of the owner |
| 2026-12-26 | "once all videos are uploaded, find where they are and the scripts and all that was used for making them, and make a separate repo for each, so we save all that is needed to make similar videos later" | ✅ | 10 private `<app>-video-kit` repos, each equal to the Mac copy |
| 2026-12-26 | "a proper html page to see all the videos live; make a UI there to know" | ✅ | live page lists 809 videos, all with a playable file |
| 2026-12-26 | "each should act as a collaborator in the other videos" | 🟡 | names saved per channel; YouTube has no API for it, so it is set by hand in Studio |
| 2026-12-27 | "yes back up the reel bot videos to a private repo" | ✅ | 31 videos with scripts and captions in a private repo; all checksums equal GitHub's own |
| 2026-12-27 | "what next, work on all and make all proper and confirm all" | ✅ | 110 ReMyind videos added by another session published here, on hold until the owner watches them; kits named in the README; every record checked against GitHub |
| 2026-12-25 | add the 38 Drishan Shorts | ✅ stored and claimed by `drishan-daily-job`, which posts them to @drishanai and marks each one posted | `channels/drishan/` |
| 2026-12-18 | "the video repo to be public ... all the flow for video caption channel where to post public so the agent knows what and how many to pick and which instagram" | ✅ both repos public; videos in `reel-videos` releases; checked from anonymous clones | README, AGENTS.md |
| 2026-12-18 | "make the repo and link to the bot, repo holds the video for now; later a new repo for video with links so the bot knows what to download; make it all flow, confirm, I will test end to end" | 🟡 built; tested locally (owner test guide kept in the private bot repo); not pushed; no Telegram-started render yet; no real platform post | this repo, the render bot (private repo) |

## P1

- Shodkk: when a scholarship round really opens, remove its words from `not_running`, release those videos, and reword the ones that name a date, amount or number of places.

- An upload agent per platform (Instagram, YouTube) that runs the AGENTS.md loop.
- Channel choice per job in the bot (now one channel from `.env`).
