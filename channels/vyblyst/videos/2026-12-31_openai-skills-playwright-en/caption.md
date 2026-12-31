# playwright skill: Still filling forms by hand? Let your coding agent use a browser

id: `vyblyst-2026-12-31-openai-skills-playwright-en` · channel: `vyblyst`

## instagram

```
Forms or screenshots: which would you automate first? 👇

Playwright is an agent skill in the openai/skills repo that lets an AI coding agent drive a real browser from the terminal. It's for developers who want help with navigation, form filling, screenshots and UI-flow debugging.

What it does
• Screenshots, so you see what the browser saw
• Traces to debug a broken user flow
• It fills and submits forms from your terminal

Setup in short
1. Check that Node.js and npm are installed: run node --version and npm --version. Install Node.js first if either is missing.
2. Add the skill: npx skills add openai/skills --skill playwright
3. Set the wrapper path. For Codex: export CODEX_HOME="${CODEX_HOME:-$HOME/.codex}" then export PWCLI="$CODEX_HOME/skills/playwright/scripts/playwright_cli.sh". If the skill was installed elsewhere, point PWCLI to that folder.
4. Open a visible browser: "$PWCLI" open https://playwright.dev --headed

Comment PLAYWRIGHT and I'll DM you the link and the full steps.

https://github.com/openai/skills/tree/main/skills/.curated/playwright
More: vyblyst.com

#playwright #codex #aiagents #agentskills #browserautomation
```

## youtube

Title:

```
playwright skill: Still filling forms by hand? Let your coding agent use a browser
```

Description:

```
Playwright is an agent skill in the openai/skills repo that lets an AI coding agent drive a real browser from the terminal. It's for developers who want help with navigation, form filling, screenshots and UI-flow debugging.

Get it: https://github.com/openai/skills/tree/main/skills/.curated/playwright
On VybLyst: https://vyblyst.com/saas/openai-skills

What it does
• Screenshots, so you see what the browser saw
• Traces to debug a broken user flow
• It fills and submits forms from your terminal

How to set it up
1. Check that Node.js and npm are installed: run node --version and npm --version. Install Node.js first if either is missing.
2. Add the skill: npx skills add openai/skills --skill playwright
3. Set the wrapper path. For Codex: export CODEX_HOME="${CODEX_HOME:-$HOME/.codex}" then export PWCLI="$CODEX_HOME/skills/playwright/scripts/playwright_cli.sh". If the skill was installed elsewhere, point PWCLI to that folder.
4. Open a visible browser: "$PWCLI" open https://playwright.dev --headed
5. Take a snapshot to get element refs: "$PWCLI" snapshot
6. Interact using refs from that latest snapshot, and snapshot again after the page changes.
7. Capture the result: "$PWCLI" screenshot

You know it worked when: A browser window opens playwright.dev, the snapshot lists element refs, and a screenshot is captured.

Paste this prompt into your AI agent and it helps you set it up
Help me set up the Playwright agent skill from https://github.com/openai/skills/tree/main/skills/.curated/playwright. First, check my operating system and whether node, npm and npx are available. If they are missing, stop and help me install Node.js. Then install the skill with: npx skills add openai/skills --skill playwright. Find where the skill folder was installed and set PWCLI to its scripts/playwright_cli.sh wrapper. Read the skill instructions before running commands. Verify it works by opening https://playwright.dev in headed mode, taking a snapshot and then a screenshot. Always take a fresh snapshot before using element refs. Explain each step briefly, and tell me if anything fails instead of guessing.

Good to know
• 30,925 stars on GitHub on 2026-12-31 (the whole repo)
• License: check the repo before you use it at work

The voice in this video is computer-generated. The project belongs to its own authors; VybLyst only shows it. Read what a skill does before you install it.

More free tools and agent skills: https://vyblyst.com

#playwright #codex #aiagents
```

## Links

- Source: <https://github.com/openai/skills/tree/main/skills/.curated/playwright>
- Setup steps + AI prompt: <https://vyblyst.com/saas/openai-skills>

Comment keyword: **PLAYWRIGHT**

## Pinned comment

```
Comment PLAYWRIGHT for the link, and tell me: forms or screenshots first?
```

## DM reply (send to people who comment the keyword)

```
Thanks! Here's the Playwright skill: https://github.com/openai/skills/tree/main/skills/.curated/playwright
It lets your coding agent drive a real browser from the terminal.
More: vyblyst.com
Compare alternatives: https://vyblyst.com/alternatives
```

## Alt text

```
Vertical video with captions about playwright. It teaches your coding agent to drive a real browser.
```

## YouTube tags

```
playwright skill, openai skills, claude code design, claude code skills for web design, claude code playwright, claude code testing, claude code skills, claude skills, agent skills, ai agent skills, codex skills, best claude code skills, claude code tutorial, install claude skills from github, open source ai tools, github ai tools, ai coding agent
```
