# twoFactor skill for AI agents: Still adding 2FA by hand?

id: `vyblyst-2026-12-31-better-auth-skills-twofactor-en` · channel: `vyblyst`

## instagram

```
App codes or SMS codes: which do you use?

twoFactor is an agent skill, a text file of instructions that teaches an AI coding agent to set up two-factor authentication with Better Auth. It's for developers adding authenticator app codes, email or SMS codes and backup codes to email and password accounts.

What it does
• Codes by authenticator app, email or SMS
• Lost phone? Backup codes get users in
• Trusted device: no codes for 30 days by default

Setup in short
1. In your project, run: npx skills add better-auth/skills --skill twoFactor
2. Add the twoFactor() plugin to your Better Auth server config, with an issuer name.
3. Add the twoFactorClient() plugin to your client config and send users to your /2fa page.
4. Run npx auth@latest migrate for the built-in adapter. For Drizzle or Prisma, generate and push instead.

Comment TWOFACTOR and I'll DM you the link and the full steps.

https://github.com/better-auth/skills/tree/main/better-auth/twoFactor
More: vyblyst.com

#betterauth #2fa #aiagents #agentskills #webdev
```

## youtube

Title:

```
twoFactor skill for AI agents: Still adding 2FA by hand?
```

Description:

```
twoFactor is an agent skill, a text file of instructions that teaches an AI coding agent to set up two-factor authentication with Better Auth. It's for developers adding authenticator app codes, email or SMS codes and backup codes to email and password accounts.

Get it: https://github.com/better-auth/skills/tree/main/better-auth/twoFactor
On VybLyst: https://vyblyst.com/saas/better-auth-skills

What it does
• Codes by authenticator app, email or SMS
• Lost phone? Backup codes get users in
• Trusted device: no codes for 30 days by default

How to set it up
1. In your project, run: npx skills add better-auth/skills --skill twoFactor
2. Add the twoFactor() plugin to your Better Auth server config, with an issuer name.
3. Add the twoFactorClient() plugin to your client config and send users to your /2fa page.
4. Run npx auth@latest migrate for the built-in adapter. For Drizzle or Prisma, generate and push instead.
5. Check that the twoFactorSecret column exists on the user table.
6. For email or SMS codes, add a sendOTP function under otpOptions.
7. Enable 2FA for a test user, show the QR code and backup codes, then verify a TOTP code.

You know it worked when: After signing in with email and password, you're asked for a code, and a correct one signs you in.

Paste this prompt into your AI agent and it helps you set it up
Help me add two-factor authentication to my app using Better Auth and the twoFactor agent skill: https://github.com/better-auth/skills/tree/main/better-auth/twoFactor. First check my OS, framework, database adapter and existing Better Auth setup. Install the skill with: npx skills add better-auth/skills --skill twoFactor. Then follow it: add twoFactor() with an issuer on the server, add twoFactorClient() on the client, run the right database migration, and build the enable, /2fa verification and backup code screens. Ask me before changing my database. Verify it works by checking the twoFactorSecret column and testing a full sign-in with an authenticator app. Explain each step briefly.

Good to know
• 241 stars on GitHub on 2026-12-31 (the whole repo)
• License: check the repo before you use it at work

The voice in this video is computer-generated. The project belongs to its own authors; VybLyst only shows it. Read what a skill does before you install it.

More free tools and agent skills: https://vyblyst.com

#betterauth #2fa #aiagents
```

## Links

- Source: <https://github.com/better-auth/skills/tree/main/better-auth/twoFactor>
- Setup steps + AI prompt: <https://vyblyst.com/saas/better-auth-skills>

Comment keyword: **TWOFACTOR**

## Pinned comment

```
Comment TWOFACTOR for the link. And tell me: app or SMS?
```

## DM reply (send to people who comment the keyword)

```
Thanks for commenting! Here's twoFactor: https://github.com/better-auth/skills/tree/main/better-auth/twoFactor
It teaches your AI agent Better Auth's 2FA setup.
More: vyblyst.com
Compare alternatives: https://vyblyst.com/alternatives
```

## Alt text

```
Vertical video with captions about twoFactor. It's a cheat sheet your AI agent reads before building two-factor login.
```

## YouTube tags

```
twofactor skill, better-auth skills, claude code skills, claude skills, agent skills, ai agent skills, codex skills, best claude code skills, claude code tutorial, install claude skills from github, open source ai tools, github ai tools, ai coding agent
```
