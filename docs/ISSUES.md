# Issues

Updated: 2026-12-26
What it is for: every problem, its cause, its fix and how far it is proven. To-dos: [TODO.md](TODO.md).

| status | issue | cause | solution | proof |
|---|---|---|---|---|
| ✅ | 94 finished videos were not in the library after the first round | The first sweep went by known folders, so a newer folder and some older ones were never listed | Every video file on the Mac was compared with GitHub by checksum, then the rest was read by folder | 809 of 809 checksums equal GitHub's own |
| ✅ | The VybLyst sign-in connected the Shodkk channel instead | Google's chooser opened on another account and that channel was picked | The wrong connection was removed; `post_youtube.py` asks YouTube which channel is connected and refuses a different one | Test with a wrong channel; nothing had been posted |
| ✅ | A batch upload landed, but every link was dropped again | `gh release view` 2.58 returns no checksum, so nothing matched. The stand-in in the tests did return one | Checksums come from the REST API; the stand-in now does the same | `chat-organiser` compared with GitHub's own list |
| ✅ | One finished video could not be read: `shodkk-explainer-mr-16x9.mp4` | The file was cut short during its render | Joined again from its 12 saved chapters. Run it with `DYLD_LIBRARY_PATH=/opt/homebrew/lib`, or the Marathi letters join wrongly | Decodes to the end, 218.9 s with sound; all 12 titles read; stored |
| ✅ | On a phone the player covered the buttons under it | The video kept its own height inside the player box | The video is pinned to the box | Browser test at 390 px, light and dark |
| ✅ | Tests failed once channels named collaborators | The test library copies one real channel | The copy has no collaborators | 24 tests pass |
| ✅ | Videos were committed into this repo | First version kept the mp4 next to its record | Videos are release assets of the public `reel-videos` repo; `video.json` keeps url + sha256; mp4 is gitignored | `store` uploaded 4 videos and downloaded each back with a matching sha256; `check` 0 problems |
| ✅ | Records held absolute paths of the render machine | `source.run_dir` was a full path | Only the run folder's name is kept (`source.run`) | grep for home paths finds nothing before publishing |
