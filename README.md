# Creator Skill Generator

**A skill that builds skills.** Point your AI agent at real content, such as tweets, YouTube videos, newsletters, blog posts or your own writing, and get back a tested `SKILL.md` folder for Claude Code, Codex, claude.ai and other agents that support [Agent Skills](https://agentskills.io).

Use it to make an AI write like you, capture a brand voice, or turn a creator's method into a workflow your agent can follow.

[Install](#install) · [Example result](examples/) · [How it works](#how-it-works) · [Website](https://creator-skill-generator.vercel.app) · [Demo of the original web app](https://youtu.be/VQdmyS9Zhng)

## Install

**Any agent** (needs Node.js; asks which agents to install for):

```bash
npx skills add yashwanth-3000/creator-skill-generator
```

**Claude Code** (type this inside Claude Code):

```text
/plugin install creator-skill-generator --marketplace yashwanth-3000/creator-skill-generator
```

**Codex:**

```bash
codex plugin marketplace add yashwanth-3000/creator-skill-generator
codex plugin add creator-skill-generator@creator-skills
```

**claude.ai:** download [the zip](https://github.com/yashwanth-3000/creator-skill-generator/raw/main/website/public/downloads/creator-skill-generator.zip) and upload it in the skills settings.

There is no server, account or API key. The agent you already use does the work. The bundled scripts need Python 3.9 or later and nothing else. YouTube links also need [yt-dlp](https://github.com/yt-dlp/yt-dlp) or [uv](https://docs.astral.sh/uv/).

## Use it

Describe what you have and what you want:

> Turn my last 50 posts in posts.txt into a skill that writes launch tweets like me.

> Build a skill for scripting short explainers from this playlist: https://youtube.com/playlist?list=...

> Package the process in these course transcripts as a skill my team can use.

If your agent does not pick the skill up, name it: `/creator-skill-generator` in Claude Code, `$creator-skill-generator` in Codex.

## How it works

1. **Agree on one job.** A *voice* skill writes in someone's style. A *method* skill follows a process they teach.
2. **Collect.** Files and links become a clean, numbered corpus. One piece in five is set aside for testing.
3. **Measure.** A script counts sentence length, openings, punctuation, repeated phrases and habits that never appear.
4. **Read and log evidence.** A pattern needs three separate pieces to become a firm rule.
5. **Write.** A short `SKILL.md`, with examples and sources in separate files.
6. **Validate.** A script checks the format and looks up every quote in the source it names. An invented quote is an error.
7. **Test.** The agent does the same task with and without the skill, and compares both with real work it has not read.
8. **Install.** Into the agents you choose, or as a zip.

A finished voice skill looks like this:

```text
write-ana-launch-tweets/
├── SKILL.md                  what the agent reads each time
├── references/examples.md    real excerpts and new examples
├── references/sources.md     where every rule came from
├── assets/style.json         measured limits and phrases to avoid
├── scripts/check_draft.py    checks each new draft against them
├── evals/evals.json          test prompts
└── agents/openai.yaml        how it appears in Codex and ChatGPT
```

## What it reads

| Source | How |
|---|---|
| X / Twitter | Your downloaded archive, or pasted posts |
| YouTube | Video, playlist or channel link |
| Newsletters and blogs | Article links, or an RSS or Atom feed |
| Files | .txt, .md, .html, .docx, .srt, .vtt, .csv, .json |
| Anything else | Paste it into a text file |

## How it compares

**Anthropic's and OpenAI's `skill-creator`** start from your description of a task, and are the better choice when you have no source material. This skill starts from existing content and proves its rules against it. The two work well together: use `skill-creator` afterwards for larger test runs.

**A style prompt** has to be pasted into each chat, and usually says things like "clear and punchy" that a model already tries to do. A skill loads by itself and holds specific, checkable rules.

## Limits

- It learns how someone writes, not what they know. You supply the facts and check the result.
- Small samples give weak rules. Aim for 3,000 words or 50 short posts. With less, rules are marked as tentative.
- Style scores measure surface features. They catch obvious misses and do not replace reading the draft.
- Skills built from someone else's work say that they do not speak for that person. Use public material and keep quotes short.

## In this repository

| Folder | What it is |
|---|---|
| [`skills/creator-skill-generator/`](skills/creator-skill-generator/) | The skill. This is all you need |
| [`examples/`](examples/) | A skill it produced |
| [`website/`](website/) | The website (Next.js) |
| [`backend/`](backend/) | Optional: the original web API that generates skills with OpenAI models |
| [`extras/`](extras/) | Optional: TestSprite results for the web API, and earlier versions of it |

## Develop

```bash
python3 -m unittest discover tests
python3 tools/build_downloads.py
```

Run the second command after changing the skill. It rebuilds the zip and the discovery index the website serves.
