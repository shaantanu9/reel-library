# YouTube search words

Updated: 2026-12-28
What it is for: which words people type into YouTube, and how our titles, descriptions and tags use them.
Words per video: `channels/<channel>/seo.json`. Apply them: `python3 lib/seo.py <channel> --go`. Channels: [youtube-channels.md](youtube-channels.md).

## How the words were chosen

YouTube's own search suggestions for India, and the views of the top 8 results for each search (2026-12-28).
Views show how much a subject is watched. They are not a search count and not a forecast for our videos.

| search | median views of the top results | best result | used for |
|---|---|---|---|
| phone storage full solution hindi | 598,039 | 5,446,083 | Myind |
| mac disk full | 230,117 | 666,792 | Myind for Mac (on hold) |
| recover deleted files mobile | 185,625 | 7,827,625 | Myind |
| रिश्तेदारों के नाम | 148,300 | 2,297,864 | Shodkk |
| backup photos free | 120,204 | 1,173,335 | Myind |
| manhwa read aloud | 115,541 | 1,652,914 | Drishan |
| family tree kaise banaye | 84,132 | 635,070 | Shodkk |
| private ai offline | 77,369 | 2,701,178 | Myind |
| iphone storage full | 56,819 | 655,563 | Myind |
| hide photos on iphone | 44,292 | 448,638 | Myind |
| माली समाज | 42,322 | 270,680 | Shodkk |
| वंशावली कैसे बनाएं | 34,173 | 208,760 | Shodkk |
| pune room rent | 30,489 | 85,531 | Shodkk |
| emergency sos | 28,836 | 184,713 | Shodkk |
| purani kitab ka kya kare | 16,942 | 455,908 | Shodkk |
| moving to new city alone | 11,948 | 8,011,571 | Shodkk |
| माळी समाज | 9,969 | 217,872 | Shodkk |
| manga translator | 6,072 | 26,389 | Drishan |

## Rules

1. The search words come first in the title, and the video must really answer them.
2. The description says it in plain sentences, then how to join or install, then what is sample data or AI-made. No lists of keywords in it: YouTube treats that as spam.
3. "Vanshavali" videos say they are a family tree and not the government certificate. SOS and hospital videos say to call 112 first.
4. No words for something that is not running (`not_running` in `channel.json`).
5. After 14 days, compare views and search traffic in YouTube Studio and change the weakest titles.
