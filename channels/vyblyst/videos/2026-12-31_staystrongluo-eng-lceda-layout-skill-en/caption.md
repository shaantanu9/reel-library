# lceda-layout-skill for AI agents: Passed DRC? Your PCB routing can still be messy

id: `vyblyst-2026-12-31-staystrongluo-eng-lceda-layout-skill-en` · channel: `vyblyst`

## instagram

```
Do you trust AI to route your PCB? Yes or no?

LCEDA Layout Skill gives AI agents PCB layout rules, a command-line DRC loop and checking tools for EasyEDA Pro. It is for hardware developers and makers who want to review or guide AI-routed boards.

What it does
• Python alone builds a clickable review page
• With EasyEDA Pro, your AI runs strict DRC
• It flags what DRC misses: traces through capacitors

Setup in short
1. Install Python 3. For PDF datasheet extraction, also run: pip install pypdf
2. Add the skill: npx skills add staystrongluo-eng/lceda-layout-skill
3. To get the tools and sample cases, run: git clone --depth 1 https://github.com/staystrongluo-eng/lceda-layout-skill.git, then cd lceda-layout-skill
4. Try the offline report: python tools/visual_report.py --input cases/case2_buck_mcu_4layer/input/AI_HEAD_R7.zip --output work/r7_review.html --save-audit work/r7_audit.json

Comment LCEDALAYOUTS and I'll DM you the link and the full steps.

https://github.com/staystrongluo-eng/lceda-layout-skill
More: vyblyst.com

#PCBDesign #EasyEDA #LCEDA #Electronics #HardwareDesign
```

## youtube

Title:

```
lceda-layout-skill for AI agents: Passed DRC? Your PCB routing can still be messy
```

Description:

```
LCEDA Layout Skill gives AI agents PCB layout rules, a command-line DRC loop and checking tools for EasyEDA Pro. It is for hardware developers and makers who want to review or guide AI-routed boards.

Get it: https://github.com/staystrongluo-eng/lceda-layout-skill
On VybLyst: https://vyblyst.com/saas/lceda-layout-skill

What it does
• Python alone builds a clickable review page
• With EasyEDA Pro, your AI runs strict DRC
• It flags what DRC misses: traces through capacitors

How to set it up
1. Install Python 3. For PDF datasheet extraction, also run: pip install pypdf
2. Add the skill: npx skills add staystrongluo-eng/lceda-layout-skill
3. To get the tools and sample cases, run: git clone --depth 1 https://github.com/staystrongluo-eng/lceda-layout-skill.git, then cd lceda-layout-skill
4. Try the offline report: python tools/visual_report.py --input cases/case2_buck_mcu_4layer/input/AI_HEAD_R7.zip --output work/r7_review.html --save-audit work/r7_audit.json
5. Open work/r7_review.html in your browser to switch layers, zoom and locate flagged samples.
6. For official DRC, install EasyEDA Pro (the README lists lceda-pro 4.1.128 as verified).
7. Check the connection: python tools/cli_bridge.py --doctor
8. Ask your AI to load SKILL.md and pause after each phase for your approval.

You know it worked when: The HTML review page opens in your browser, and with EasyEDA Pro installed, the doctor check returns "ok": true.

Paste this prompt into your AI agent and it helps you set it up
Help me set up LCEDA Layout Skill from https://github.com/staystrongluo-eng/lceda-layout-skill so you can guide and review my EasyEDA Pro PCB layout. First check my OS and whether Python 3, Node with npx, Git and EasyEDA Pro are installed. Install the skill with: npx skills add staystrongluo-eng/lceda-layout-skill. Clone the repo so we have the tools and sample cases. Read the README and SKILL.md before running anything. Verify it works by generating the offline HTML report from the AI_HEAD_R7 sample and, if EasyEDA Pro is installed, running python tools/cli_bridge.py --doctor and confirming it returns "ok": true. Explain each step briefly and ask me before changing any of my project files.

Good to know
• 249 stars on GitHub on 2026-12-31
• License: check the repo before you use it at work
• Latest release: v0.6.0 (2026-12-16)

The voice in this video is computer-generated. The project belongs to its own authors; VybLyst only shows it. Read what a skill does before you install it.

More free tools and agent skills: https://vyblyst.com

#PCBDesign #EasyEDA #LCEDA
```

## Links

- Source: <https://github.com/staystrongluo-eng/lceda-layout-skill>
- Setup steps + AI prompt: <https://vyblyst.com/saas/lceda-layout-skill>

Comment keyword: **LCEDALAYOUTS**

## Pinned comment

```
Comment LCEDALAYOUTS for the link, and tell me: do you trust AI routing, yes or no?
```

## DM reply (send to people who comment the keyword)

```
Thanks! Here's the repo: https://github.com/staystrongluo-eng/lceda-layout-skill
It gives your AI layout rules and checks for EasyEDA Pro.
More: vyblyst.com
Building your own project? Claim it free: https://vyblyst.com/build-in-public
```

## Alt text

```
Vertical video with captions about lceda-layout-skill. Passing DRC isn't the same as good routing.
```

## YouTube tags

```
lceda layout skill, lceda-layout-skill github, claude code skills, claude skills, agent skills, ai agent skills, codex skills, best claude code skills, claude code tutorial, install claude skills from github, open source ai tools, github ai tools, ai coding agent
```
