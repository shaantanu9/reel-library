# Issues

Updated: 2026-12-18
What it is for: every problem, its cause, its fix and how far it is proven. To-dos: [TODO.md](TODO.md).

| status | issue | cause | solution | proof |
|---|---|---|---|---|
| ✅ | Videos were committed into this repo | First version kept the mp4 next to its record | Videos are release assets of the public `reel-videos` repo; `video.json` keeps url + sha256; mp4 is gitignored | `store` uploaded 4 videos and downloaded each back with a matching sha256; `check` 0 problems |
| ✅ | Records held absolute paths of the render machine | `source.run_dir` was a full path | Only the run folder's name is kept (`source.run`) | grep for home paths finds nothing before publishing |
