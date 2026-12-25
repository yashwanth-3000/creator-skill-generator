# Creator Skill Backend

> **Optional.** Most people should [install the skill](../README.md#install) instead. It runs in your own agent, checks more, and needs no server or API key. Use this backend if you want to offer skill generation as a web service.

This directory contains the unified web backend for Creator Skill Generator.

It merges the earlier raw-paste flow and the later Twitter/X + YouTube flow into one FastAPI service.

## What This Backend Is For

This backend generates **skill bundles** for agent tools that use the `SKILL.md` / Agent Skills model.

It generates reusable task packages centered around `SKILL.md`.

## Skills Context

This backend targets the shared Agent Skills model used across tools such as Codex and Claude Code.

The important contract is:

- a skill directory
- a `SKILL.md` entrypoint
- good `name` and `description` metadata
- optional supporting files loaded on demand

## Practical Skill Design Principles

The current official guidance and verified public examples point to a few stable rules:

- each skill should focus on one repeatable task
- the `description` in frontmatter is important for discovery and invocation
- `SKILL.md` should act as the entrypoint, not the entire knowledge base
- heavier material should move into `references/`
- clear constraints and output formats are better than broad motivational prose

That is why this backend is designed to generate one central `SKILL.md` plus reference files, instead of dumping everything into one enormous markdown file.

## What The Backend Generates

From creator input, the backend generates a bundle that can contain:

- `SKILL.md`
- `references/framework.md`
- `references/examples.md`
- `references/sources.md`
- `agents/openai.yaml` when requested

The main artifact is always the skill itself. The reference files support progressive loading and better reuse.

That bundle shape is intentional. It reflects the current best practice for skills: keep the entry file focused and offload bulk detail into supporting files.

## Source Inputs Supported

The unified backend supports three content ingestion modes.

### 1. Raw Content

Users send pasted content directly.

This is the cleanest and most reliable path for:

- local development
- debugging generation quality
- testing the main skill package flow

### 2. Twitter/X User

Users provide a public Twitter/X username.

The backend:

- resolves the user via the X API
- fetches recent original tweets
- combines them into one content block
- generates a skill from that text

### 3. YouTube URLs

Users provide one or more YouTube video URLs.

The backend:

- extracts video IDs
- fetches transcripts
- combines transcript text
- generates a skill from the combined material

## API Layout

The unified server exposes two API versions.

### Root And Service Endpoints

- `GET /`
- `GET /api/health`
- `GET /docs`
- `GET /redoc`

### Version 1: Raw Paste

Prefix: `/api/v1`

- `POST /api/v1/generate-skill`
- `GET /api/v1/skills`
- `GET /api/v1/skills/{skill_name}`
- `DELETE /api/v1/skills/{skill_name}`
- `GET /api/v1/export/{skill_name}/zip`
- `GET /api/v1/export/{skill_name}/{file_path}`
- `POST /api/v1/export/copy`

### Version 2: Raw Paste + Twitter/X + YouTube

Prefix: `/api/v2`

- `POST /api/v2/generate-skill`
- `POST /api/v2/generate-skill/twitter`
- `POST /api/v2/generate-skill/youtube`
- `GET /api/v2/skills`
- `GET /api/v2/skills/{skill_name}`
- `DELETE /api/v2/skills/{skill_name}`
- `GET /api/v2/export/{skill_name}/zip`
- `GET /api/v2/export/{skill_name}/{file_path}`
- `POST /api/v2/export/copy`

## Generated Package Shape

Persisted skills are written under [`generated_skills/`](generated_skills/).

A typical bundle looks like:

```text
generated_skills/
└── some-skill/
    ├── SKILL.md
    ├── references/
    │   ├── framework.md
    │   ├── examples.md
    │   └── sources.md
    └── agents/
        └── openai.yaml
```

If zip export is enabled, the backend also writes:

```text
generated_skills/some-skill.zip
```

## Spec Alignment

The backend is designed around the core Agent Skills shape:

- required `SKILL.md`
- required `name` and `description`
- optional `scripts/`, `references/`, and `assets/`
- progressive disclosure through references and on-demand resources

It also supports optional Codex-oriented metadata through `agents/openai.yaml`.

## Main Files

```text
backend/
├── main.py                # Unified FastAPI entrypoint
├── app/
│   ├── config.py          # Settings and output paths
│   ├── crew.py            # CrewAI generation prompts and logic
│   ├── schemas.py         # Request / response models
│   ├── service.py         # Orchestration and post-processing
│   ├── storage.py         # Persistence + zip creation
│   ├── twitter_client.py  # X integration
│   └── youtube_client.py  # Transcript ingestion
├── generated_skills/      # Persisted skill bundles
├── tests/                 # Unit tests
├── PRD.md
├── Procfile
├── nixpacks.toml
└── pyproject.toml
```

## Environment Variables

See [`.env.example`](.env.example).

| Variable | Required | Purpose |
|---|---|---|
| `OPENAI_API_KEY` | Yes | LLM generation via CrewAI |
| `CREWAI_MODEL` | No | Defaults to `gpt-4o-mini` |
| `CREWAI_VERBOSE` | No | Enables verbose CrewAI logging |
| `SKILL_OUTPUT_DIR` | No | Directory for generated bundles |
| `X_BEARER_TOKEN` | Only for X flow | Required for Twitter/X ingestion |

## Run Locally

```bash
cd backend
cp .env.example .env
uv sync
uv run uvicorn main:app --reload --port 8000
```

Then open:

- `http://localhost:8000/docs`
- `http://localhost:8000/redoc`

## Example Requests

### Raw Content

```bash
curl -X POST http://localhost:8000/api/v1/generate-skill \
  -H "Content-Type: application/json" \
  -d '{
    "creator_content": "Paste at least 40 characters of creator content here.",
    "creator_name": "Example Creator",
    "desired_skill_name": "example-skill",
    "include_openai_yaml": true,
    "persist_to_disk": true,
    "include_zip": true
  }'
```

### Twitter/X

```bash
curl -X POST http://localhost:8000/api/v2/generate-skill/twitter \
  -H "Content-Type: application/json" \
  -d '{
    "twitter_username": "naval",
    "desired_skill_name": "naval-skill"
  }'
```

### YouTube

```bash
curl -X POST http://localhost:8000/api/v2/generate-skill/youtube \
  -H "Content-Type: application/json" \
  -d '{
    "youtube_urls": [
      "https://www.youtube.com/watch?v=QRZ_l7cVzzU"
    ]
  }'
```

## Tests

```bash
uv run --extra dev pytest
```

These need no API key. Past TestSprite runs are in [`../extras/testsprite/`](../extras/testsprite/) and are optional.

## Relationship To The Workflow Snapshots

This backend supersedes both reference folders:

- [`workflow-1/`](../extras/legacy/workflow-1/) corresponds to the raw-paste-only stage
- [`workflow-2/`](../extras/legacy/workflow-2/) corresponds to the extended Twitter/X + YouTube stage

Their logic is now merged into [`main.py`](main.py) under:

- `/api/v1`
- `/api/v2`

## Deploying

`Procfile` and `nixpacks.toml` are set up for Railway. There is no public deployment at the moment. Add access control before you make one: anyone who can reach the API can spend your OpenAI credit, and the delete routes have no access check.

## Summary

This directory is the main working backend for generating portable `SKILL.md` bundles from creator content.

It is best understood as a **skill-package API**, not a repo-memory generator.
