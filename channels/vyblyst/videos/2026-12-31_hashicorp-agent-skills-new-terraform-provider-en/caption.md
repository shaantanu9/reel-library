# new-terraform-provider skill for AI agents: Your AI agent can scaffold Terraform providers

id: `vyblyst-2026-12-31-hashicorp-agent-skills-new-terraform-provider-en` · channel: `vyblyst`

## instagram

```
Which API would you build a provider for?

new-terraform-provider is an agent skill, a text file of instructions that an AI coding agent loads. It is for developers starting a new Terraform provider with the Plugin Framework.

What it does
• A properly named workspace with Go set up
• Provider code, adapted to your API
• It builds and tests the project

Setup in short
1. Install the skill: npx skills add hashicorp/agent-skills --skill new-terraform-provider
2. Ask your AI coding agent to start a new Terraform provider and name the target API.
3. If you are already in a provider workspace, confirm that you want a new one.
4. Let the agent create a terraform-provider- workspace, initialize the Go module and add the Plugin Framework.

Comment NEWTERRAFORM and I'll DM you the link and the full steps.

https://github.com/hashicorp/agent-skills/tree/main/plugins/terraform/skills/new-terraform-provider
More: vyblyst.com

#terraform #devops #golang #aiagents #opensource
```

## youtube

Title:

```
new-terraform-provider skill for AI agents: Your AI agent can scaffold Terraform providers
```

Description:

```
new-terraform-provider is an agent skill, a text file of instructions that an AI coding agent loads. It is for developers starting a new Terraform provider with the Plugin Framework.

Get it: https://github.com/hashicorp/agent-skills/tree/main/plugins/terraform/skills/new-terraform-provider
On VybLyst: https://vyblyst.com/saas/hashicorp-agent-skills

What it does
• A properly named workspace with Go set up
• Provider code, adapted to your API
• It builds and tests the project

How to set it up
1. Install the skill: npx skills add hashicorp/agent-skills --skill new-terraform-provider
2. Ask your AI coding agent to start a new Terraform provider and name the target API.
3. If you are already in a provider workspace, confirm that you want a new one.
4. Let the agent create a terraform-provider- workspace, initialize the Go module and add the Plugin Framework.
5. Check that main.go and internal/provider/provider.go use your API's names, environment variables and authentication attributes.
6. Let the agent remove TODO comments and run go mod tidy.
7. Confirm that go build -o /dev/null and go test ./... run cleanly.

You know it worked when: It worked if go build -o /dev/null and go test ./... finish without errors.

Paste this prompt into your AI agent and it helps you set it up
I want to start a new Terraform provider with the Plugin Framework for this API: [API name]. First check my operating system and whether Go and Node's npx are available, and tell me if anything is missing. Then install the skill from https://github.com/hashicorp/agent-skills/tree/main/plugins/terraform/skills/new-terraform-provider with: npx skills add hashicorp/agent-skills --skill new-terraform-provider. Follow the skill's steps. If I am already in a provider workspace, ask before creating a new one. Name the new directory with the terraform-provider- prefix. Rename the demo provider, DEMO_ environment variables and authentication attributes to match my API. Verify it works by running go mod tidy, go build -o /dev/null and go test ./.... Explain each step briefly as you go.

Good to know
• 966 stars on GitHub on 2026-12-31 (the whole repo)
• License: MPL-2.0

The voice in this video is computer-generated. The project belongs to its own authors; VybLyst only shows it. Read what a skill does before you install it.

More free tools and agent skills: https://vyblyst.com

#terraform #devops #golang
```

## Links

- Source: <https://github.com/hashicorp/agent-skills/tree/main/plugins/terraform/skills/new-terraform-provider>
- Setup steps + AI prompt: <https://vyblyst.com/saas/hashicorp-agent-skills>

Comment keyword: **NEWTERRAFORM**

## Pinned comment

```
Comment NEWTERRAFORM for the link. And tell me in one word: which API would you build for?
```

## DM reply (send to people who comment the keyword)

```
Thanks! Here's the skill: https://github.com/hashicorp/agent-skills/tree/main/plugins/terraform/skills/new-terraform-provider
It helps your agent scaffold a Terraform provider. More: vyblyst.com
Building your own open-source project? Claim it free: https://vyblyst.com/build-in-public
```

## Alt text

```
Vertical video with captions about new-terraform-provider. One text file teaches your coding agent to start a Terraform provider.
```

## YouTube tags

```
new terraform provider skill, hashicorp agent-skills, claude code skills, claude skills, agent skills, ai agent skills, codex skills, best claude code skills, claude code tutorial, install claude skills from github, open source ai tools, github ai tools, ai coding agent
```
