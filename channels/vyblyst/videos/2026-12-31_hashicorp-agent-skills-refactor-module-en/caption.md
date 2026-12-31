# refactor-module skill for AI agents: Split your giant Terraform file with an AI agent skill

id: `vyblyst-2026-12-31-hashicorp-agent-skills-refactor-module-en` · channel: `vyblyst`

## instagram

```
Modules or one giant main.tf: which do you have?

refactor-module is an agent skill that guides an AI coding agent to turn monolithic Terraform into reusable modules. It's for people who have an existing Terraform configuration and want to restructure it.

What it does
• 1. Clear inputs and outputs for every module
• 2. Tests and docs, so it's no mystery box
• 3. Moved blocks map old addresses to the new module

Setup in short
1. Have your existing Terraform configuration ready, with access to inspect its current state.
2. Install the skill: npx skills add hashicorp/agent-skills --skill refactor-module
3. Ask your agent to use refactor-module, giving it the source directory and new module name.
4. Tell it whether to preserve state compatibility, and optionally the abstraction level.

Comment REFACTORMODU and I'll DM you the link and the full steps.

https://github.com/hashicorp/agent-skills/tree/main/plugins/terraform/skills/refactor-module
More: vyblyst.com

#terraform #devops #infrastructureascode #aiagents #opensource
```

## youtube

Title:

```
refactor-module skill for AI agents: Split your giant Terraform file with an AI agent skill
```

Description:

```
refactor-module is an agent skill that guides an AI coding agent to turn monolithic Terraform into reusable modules. It's for people who have an existing Terraform configuration and want to restructure it.

Get it: https://github.com/hashicorp/agent-skills/tree/main/plugins/terraform/skills/refactor-module
On VybLyst: https://vyblyst.com/saas/hashicorp-agent-skills

What it does
• 1. Clear inputs and outputs for every module
• 2. Tests and docs, so it's no mystery box
• 3. Moved blocks map old addresses to the new module

How to set it up
1. Have your existing Terraform configuration ready, with access to inspect its current state.
2. Install the skill: npx skills add hashicorp/agent-skills --skill refactor-module
3. Ask your agent to use refactor-module, giving it the source directory and new module name.
4. Tell it whether to preserve state compatibility, and optionally the abstraction level.
5. Before migrating, list current resource addresses with: terraform state list
6. Review the proposed module, its variables, outputs and moved blocks.
7. Never paste state contents into logs or chat, because state holds sensitive values in plaintext.

You know it worked when: Your agent loads refactor-module and proposes a module with variables, outputs and a state migration plan.

Paste this prompt into your AI agent and it helps you set it up
Help me set up and use the refactor-module agent skill from https://github.com/hashicorp/agent-skills/tree/main/plugins/terraform/skills/refactor-module. First check my OS and whether I can run npx and terraform. Then install the skill with: npx skills add hashicorp/agent-skills --skill refactor-module. Ask me for the source directory, the new module name, and whether to preserve state. Analyze my Terraform and propose a module design before changing files. Include clear variables and outputs, documentation, tests and a state migration plan with moved blocks. Never print state contents, and do not apply anything without my approval. Verify it works by confirming the skill is loaded and that every existing resource address has a planned destination. Explain each step briefly.

Good to know
• 966 stars on GitHub on 2026-12-31 (the whole repo)
• License: MPL-2.0

The voice in this video is computer-generated. The project belongs to its own authors; VybLyst only shows it. Read what a skill does before you install it.

More free tools and agent skills: https://vyblyst.com

#terraform #devops #infrastructureascode
```

## Links

- Source: <https://github.com/hashicorp/agent-skills/tree/main/plugins/terraform/skills/refactor-module>
- Setup steps + AI prompt: <https://vyblyst.com/saas/hashicorp-agent-skills>

Comment keyword: **REFACTORMODU**

## Pinned comment

```
Comment REFACTORMODU for the link. And tell me: modules or monolith?
```

## DM reply (send to people who comment the keyword)

```
Thanks! Here's refactor-module: https://github.com/hashicorp/agent-skills/tree/main/plugins/terraform/skills/refactor-module
It guides your AI agent to turn monolithic Terraform into reusable modules.
More: vyblyst.com
Compare alternatives: https://vyblyst.com/alternatives
```

## Alt text

```
Vertical video with captions about refactor-module. It guides your AI agent to split Terraform and plan the state move.
```

## YouTube tags

```
refactor module skill, hashicorp agent-skills, claude code skills, claude skills, agent skills, ai agent skills, codex skills, best claude code skills, claude code tutorial, install claude skills from github, open source ai tools, github ai tools, ai coding agent
```
