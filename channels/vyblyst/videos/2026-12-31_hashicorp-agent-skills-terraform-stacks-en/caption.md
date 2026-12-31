# terraform-stacks skill for AI agents: Stop copying Terraform for every region

id: `vyblyst-2026-12-31-hashicorp-agent-skills-terraform-stacks-en` · channel: `vyblyst`

## instagram

```
Do your environments drift? Yes or no?

terraform-stacks is an agent skill that guides an AI coding agent in creating, changing and validating HashiCorp Terraform Stacks. It's for developers managing multiple environments, regions or cloud accounts.

What it does
• Modules from folders, registries, or Git
• OIDC login, so no long-lived keys
• Dev and prod from the same components

Setup in short
1. Install the skill: npx skills add hashicorp/agent-skills --skill terraform-stacks
2. Use Terraform v1.13.x or later, and add a .terraform-version file at your Stack's root.
3. Ask your agent to create .tfcomponent.hcl files for variables, providers and components.
4. Ask it to define your environments in a .tfdeploy.hcl file.

Comment TERRAFORMSTA and I'll DM you the link and the full steps.

https://github.com/hashicorp/agent-skills/tree/main/plugins/terraform/skills/terraform-stacks
More: vyblyst.com

#terraform #devops #hashicorp #infrastructureascode #aiagents
```

## youtube

Title:

```
terraform-stacks skill for AI agents: Stop copying Terraform for every region
```

Description:

```
terraform-stacks is an agent skill that guides an AI coding agent in creating, changing and validating HashiCorp Terraform Stacks. It's for developers managing multiple environments, regions or cloud accounts.

Get it: https://github.com/hashicorp/agent-skills/tree/main/plugins/terraform/skills/terraform-stacks
On VybLyst: https://vyblyst.com/saas/hashicorp-agent-skills

What it does
• Modules from folders, registries, or Git
• OIDC login, so no long-lived keys
• Dev and prod from the same components

How to set it up
1. Install the skill: npx skills add hashicorp/agent-skills --skill terraform-stacks
2. Use Terraform v1.13.x or later, and add a .terraform-version file at your Stack's root.
3. Ask your agent to create .tfcomponent.hcl files for variables, providers and components.
4. Ask it to define your environments in a .tfdeploy.hcl file.
5. Run terraform stacks init, then terraform stacks validate.
6. Upload with terraform stacks configuration upload. This triggers deployment runs in HCP Terraform, where Stacks count toward billed resources.
7. Review the plans and approve them if auto-approve isn't configured.

You know it worked when: It worked if terraform stacks init creates the lock file and terraform stacks validate passes.

Paste this prompt into your AI agent and it helps you set it up
Help me set up Terraform Stacks using the terraform-stacks agent skill from https://github.com/hashicorp/agent-skills/tree/main/plugins/terraform/skills/terraform-stacks. First check my OS and Terraform version; I need v1.13.x or later. Install the skill with: npx skills add hashicorp/agent-skills --skill terraform-stacks. Then ask me which modules, regions and environments I use. Create the .terraform-version, .tfcomponent.hcl and .tfdeploy.hcl files at the Stack root, preferring OIDC workload identity over static keys. Verify it works by running terraform stacks init and terraform stacks validate. Do not upload the configuration or approve any plan without my confirmation, since uploading triggers deployment runs. Explain each step briefly.

Good to know
• 966 stars on GitHub on 2026-12-31 (the whole repo)
• License: MPL-2.0

The voice in this video is computer-generated. The project belongs to its own authors; VybLyst only shows it. Read what a skill does before you install it.

More free tools and agent skills: https://vyblyst.com

#terraform #devops #hashicorp
```

## Links

- Source: <https://github.com/hashicorp/agent-skills/tree/main/plugins/terraform/skills/terraform-stacks>
- Setup steps + AI prompt: <https://vyblyst.com/saas/hashicorp-agent-skills>

Comment keyword: **TERRAFORMSTA**

## Pinned comment

```
Comment TERRAFORMSTA for the link. Do your environments drift: yes or no?
```

## DM reply (send to people who comment the keyword)

```
Thanks! Here's terraform-stacks: https://github.com/hashicorp/agent-skills/tree/main/plugins/terraform/skills/terraform-stacks
It guides your AI agent through Terraform Stacks files and commands.
More: vyblyst.com
Compare alternatives: https://vyblyst.com/alternatives
```

## Alt text

```
Vertical video with captions about terraform-stacks. One Terraform Stack holds up to twenty deployments.
```

## YouTube tags

```
terraform stacks skill, hashicorp agent-skills, claude code skills, claude skills, agent skills, ai agent skills, codex skills, best claude code skills, claude code tutorial, install claude skills from github, open source ai tools, github ai tools, ai coding agent
```
