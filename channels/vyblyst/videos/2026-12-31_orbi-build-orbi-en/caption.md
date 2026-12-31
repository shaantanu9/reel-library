# Orbi (open source): Label a GitHub Issue, get a merged PR

id: `vyblyst-2026-12-31-orbi-build-orbi-en` · channel: `vyblyst`

## instagram

```
Would you let AI merge your code? Yes or no?

Orbi is an open-source, self-hostable system that takes a labelled GitHub Issue to a reviewed, merged pull request. It is for developers and makers who deliver their work through GitHub.

What it does
• GitHub Issues are your whole task list
• A timer runs it. No babysitting.
• Nothing merges without independent review and green CI

Setup in short
1. Check that uv and Pi (with its provider) work, and that GitHub CLI 2.99 or newer is logged in. You need a systemd user session on Linux or launchd on macOS (macOS is not yet verified on real hardware).
2. Run: git clone https://github.com/orbi-build/orbi.git && cd orbi
3. Run: uv tool install --force --reinstall --editable --python python3 . (if your system Python is older than 3.14, use --python 3.14).
4. Run: cp src/orbi/example_config.toml orbi.toml, then set source_repos = ["OWNER/REPO"]. Check Getting started to choose the right mode.

Comment ORBI and I'll DM you the link and the full steps.

https://github.com/orbi-build/orbi
More: vyblyst.com

#opensource #github #aiagents #coding #devtools
```

## youtube

Title:

```
Orbi (open source): Label a GitHub Issue, get a merged PR
```

Description:

```
Orbi is an open-source, self-hostable system that takes a labelled GitHub Issue to a reviewed, merged pull request. It is for developers and makers who deliver their work through GitHub.

Get it: https://github.com/orbi-build/orbi
Website: https://orbi.build
On VybLyst: https://vyblyst.com/saas/orbi

What it does
• GitHub Issues are your whole task list
• A timer runs it. No babysitting.
• Nothing merges without independent review and green CI

How to set it up
1. Check that uv and Pi (with its provider) work, and that GitHub CLI 2.99 or newer is logged in. You need a systemd user session on Linux or launchd on macOS (macOS is not yet verified on real hardware).
2. Run: git clone https://github.com/orbi-build/orbi.git && cd orbi
3. Run: uv tool install --force --reinstall --editable --python python3 . (if your system Python is older than 3.14, use --python 3.14).
4. Run: cp src/orbi/example_config.toml orbi.toml, then set source_repos = ["OWNER/REPO"]. Check Getting started to choose the right mode.
5. Run: orbi setup --config orbi.toml
6. Run one tick by hand: PYTHONPATH=src python3 -m orbi.runner --config orbi.toml
7. Run: orbi doctor --config orbi.toml
8. Write an Issue with a goal and acceptance criteria, then label it ai-ready.

You know it worked when: orbi doctor reports a healthy deployment, and a test Issue labelled ai-ready leads to a pull request.

Paste this prompt into your AI agent and it helps you set it up
Help me set up Orbi from https://github.com/orbi-build/orbi on my computer. Check my OS first, then check that uv, Pi and its provider, and GitHub CLI 2.99 or newer are working. Read the README and Getting started guide, and ask me which repository and which mode I want. Then run: git clone https://github.com/orbi-build/orbi.git && cd orbi, followed by uv tool install --force --reinstall --editable --python python3 . (use --python 3.14 if my Python is older). Copy src/orbi/example_config.toml to orbi.toml, set source_repos, and run orbi setup --config orbi.toml. Ask before any step that changes my GitHub repository. Verify it works by running one manual tick and then orbi doctor --config orbi.toml. Explain each step briefly.

Good to know
• 276 stars on GitHub on 2026-12-31
• License: AGPL-3.0
• Latest release: v0.7.95 (2026-12-25)

The voice in this video is computer-generated. The project belongs to its own authors; VybLyst only shows it. Read what a skill does before you install it.

More free tools and agent skills: https://vyblyst.com

#opensource #github #aiagents
```

## Links

- Source: <https://github.com/orbi-build/orbi>
- Website: <https://orbi.build>
- Setup steps + AI prompt: <https://vyblyst.com/saas/orbi>

Comment keyword: **ORBI**

## Pinned comment

```
Comment ORBI for the link. And tell us: would you let AI merge your code, yes or no?
```

## DM reply (send to people who comment the keyword)

```
Thanks! Orbi: https://github.com/orbi-build/orbi
It takes a labelled GitHub Issue to a reviewed, merged PR.
More: vyblyst.com
Building your own open-source project? Claim it free: https://vyblyst.com/build-in-public
```

## Alt text

```
Vertical video with captions about Orbi. It turns a labelled GitHub issue into a merged pull request.
```

## YouTube tags

```
orbi, orbi github, ai agent github, open source ai tools, github ai tools, ai coding agent
```
