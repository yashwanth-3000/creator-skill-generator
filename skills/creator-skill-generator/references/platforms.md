# Installing and sharing

Read this at step 8. Facts checked in December 2026. If something fails, look at the linked page before guessing.

## Where to put the folder

| Product | Just this project | All projects |
|---|---|---|
| Claude Code | `.claude/skills/NAME/` | `~/.claude/skills/NAME/` |
| Codex, ChatGPT desktop | `.agents/skills/NAME/` | `~/.agents/skills/NAME/` |
| Cursor, OpenCode, Gemini CLI and others | run `npx skills add ./path/to/NAME` and choose the product | add `-g` |

`~/.codex/skills` is the old Codex location. Use `~/.agents/skills`.

Copy the whole folder, not only SKILL.md. Never overwrite an existing skill of the same name without asking.

**claude.ai and Claude desktop.** Upload the zip from `validate.py --zip` in the skills settings. Code execution must be turned on for scripts to run.

**ChatGPT on the web.** Skills arrive there inside plugins. Use the plugin route below.

## How to start it

- Claude Code: type `/NAME`, or just describe the task.
- Codex: type `$NAME`. Codex CLI 0.176 and later does not show descriptions to the model by default, so it may not pick the skill up from the task alone. Users can set `omit_skill_descriptions = false` under `[features]` in `~/.codex/config.toml`.
- ChatGPT: type `@` and choose the skill.

If a new skill does not show up, start a new session.

## Differences that matter when writing

- **Frontmatter:** the six fields in the open spec work everywhere. Extra Claude Code fields such as `when_to_use`, `argument-hint`, `context` or `paths` make a claude.ai upload fail. Add them only if the user will never use it there.
- **Body features:** `$ARGUMENTS` and commands run with an exclamation mark work only in Claude Code. Leave them out of portable skills.
- **`allowed-tools`** skips permission prompts, so people will not be asked before those tools run. Leave it out unless the user wants it.
- **To stop automatic use:** in Codex set `allow_implicit_invocation: false` in `agents/openai.yaml`. In Claude Code add `disable-model-invocation: true` to the frontmatter.

## Sharing with others

1. Push a public repository with the folder at `skills/NAME/`. Anyone can then run `npx skills add OWNER/REPO`.
2. For one-click updates, wrap it as a plugin. `claude plugin validate` checks the Claude version, and `@plugin-creator` in Codex scaffolds the OpenAI version.

Before sharing a skill based on someone else's work, check the quotes are short, the credit is clear, and nothing private is inside.

## Sources

- Format: https://agentskills.io/specification
- Claude Code: https://code.claude.com/docs/en/skills
- Codex and ChatGPT: https://learn.chatgpt.com/docs/build-skills
- Skills CLI: https://github.com/vercel-labs/skills
