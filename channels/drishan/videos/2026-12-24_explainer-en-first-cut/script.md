# Script: Drishan: read manga and manhwa aloud in Chrome

# Drishan — English explainer / how-it-works (video script, v3 — full end-to-end)

Updated: 2026-12-24 · What this is: the voice-over + on-screen text for the English explainer. v3 is the full
end-to-end cut: **problem → the fix → how it helps (4 real features) → payoff → get it**. Emotional gouache
art for the human beats, the **real extension UI** for every feature claim, real reading footage for the
reveal. Free Edge TTS (`en-US-AvaNeural`, rate −6 % for a slower, warmer read).

Honesty-checked: the reading is real captured footage; translate/voices/library/free are the real store-UI
screenshots; only what the footage/UI proves is claimed. Output ≈67 s, 9:16.

Assets: emotional gouache art `…/art/p01-hook|p01-insert|p01-relief.png` · real reading footage
`…/footage/last-train-en/demo.mp4` · real UI `docs/store/screenshots/2-reading|3-translate.png` · live store
`drishan-store-listing.png`. Output `…/storage/studio/manhwa/launch/explainer-en.mp4` → `docs/launch/videos/`.

## Sequence (≈67 s) — problem → fix → how it helps → payoff → get it

| # | Act | On screen | Voice-over |
|---|---|---|---|
| 1 | Problem | **HOOK** — frustrated night reader (art) · "It's 2 a.m. · Chapter 212. · Your eyes are burning." | "It's 2 a.m. You're on chapter two-twelve. Your eyes are burning." |
| 2 | Problem | "But you can't stop reading." | "But you can't stop reading." |
| 3 | Problem | "And the best chapters? Not in English yet." | "And the best chapters? Not even in English yet." |
| 4 | Fix | "Meet Drishan." (over-shoulder art) | "Meet Drishan — a Chrome extension that reads the comic to you." |
| 5 | Fix | *(real extension reading — words light up on the comic)* | "It reads every word out loud — and lights each one up, right on the art." |
| 5b | Helps | **Real extension popup** (Read · Cinematic · Dub a video · voice · language) · "One panel does it all." | "It all lives in one panel — read the page, cinematic view, even dub a video, in the voice and language you pick." |
| 6 | Helps | **Real translate UI** + player · "Can't read the language?" | "Can't read the language? It turns the raw page into yours, as it reads." |
| 7 | Helps | **Real reading UI** · "Pick who reads it." · "Two voices, free" | "Pick who reads it. Two voices, free, right away." |
| 8 | Helps | **Real comics library UI** · "It remembers your comics." | "It remembers every comic, and picks up right where you left off." |
| 9 | Helps | **Real welcome UI** · "Free to hear." | "English pages read right on your computer — no key, no account, no cost." |
| 10 | Payoff | **RELIEF** art (eyes closed, tea) · "Rest your eyes. Keep the story." | "So you can rest your eyes… and still keep the story." |
| 11 | Payoff | **JOY** art · "Learning the language? Now you hear every word." | "Learning the language? Now you hear every word, the way it's really said." |
| 12 | Get it | **①** real live Chrome Web Store listing · "Add it to Chrome — free" | "Add it to Chrome, free, from the Web Store." |
| 13 | Get it | "Open any comic. Press Read. That's it." | "Open any comic. Press read. That's it — two clicks." |
| 14 | CTA | logo · drishan.myind.ai · "English pages: no key, no account." · **Add to Chrome — free** | "English pages: no key, no account. Add Drishan to Chrome — free." |

End-card fine print: *On the Chrome Web Store · Filmed on Chrome on a Mac · Comic drawn for this demo · Voices are synthetic*

## Two cuts
- **Full:** `docs/launch/videos/explainer-en.mp4` (~73 s) — all 15 beats above.
- **Short (social/ads):** `docs/launch/videos/explainer-en-short.mp4` (~40 s) — hook → Meet Drishan + demo → popup panel → translate → voices → rest-your-eyes → Add to Chrome → CTA.

## Capturing the real extension UI
`scripts/ads/capture-ui.mjs` loads a granted copy of the extension (via the film-granted trick) in headed
Chrome-for-Testing and screenshots its own pages (`popup.html`, `options.html`, `welcome.html`). That is how the
popup panel (beat 5b) — Read / Cinematic / Dub a video / voices / language — was captured, real, from the extension.

## Still not shown (minor)
Option-click one line and the email sign-in step. The popup already shows the `⌥R` hotkey and every feature button;
add a filmed sign-in later if wanted. Build script kept at `scratchpad/build_explainer_v3.py` (`--short` for the short cut).
