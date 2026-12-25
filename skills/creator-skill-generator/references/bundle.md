# What the finished skill looks like

Read this before writing the new skill's files.

```
write-ana-launch-tweets/
├── SKILL.md                  always
├── agents/openai.yaml        always, for how it appears in Codex and ChatGPT
├── references/
│   ├── examples.md           always
│   ├── sources.md            always
│   ├── method.md             method skills with too much detail for SKILL.md
│   └── other files           only when a step needs them, such as a list of approved quotations
├── assets/style.json         voice skills
├── scripts/check_draft.py    voice skills
└── evals/evals.json          always
```

Do not add a README, changelog or placeholder files. Do not put the corpus in the skill.

## Frontmatter

Use only `name`, `description`, `license`, `compatibility`, `metadata` and `allowed-tools`. Claude Code accepts more fields, but claude.ai rejects an upload that contains them.

- `name`: lowercase words joined by hyphens, 64 characters at most, same as the folder. Lead with the verb or the output. No "claude" or "anthropic".
- `description`: put it in double quotes. Under 1,024 characters, no angle brackets. Three parts: what it produces, when to use it in the user's own words, and what nearby request it is not for.

```yaml
---
name: write-ana-launch-tweets
description: "Write product launch tweets and threads in Ana Ruiz's style: a concrete number first, one plain claim per line, no hashtags. Use when drafting or editing a launch, feature or milestone post for X, or when the user asks for something that sounds like Ana, even without naming this skill. Not for replies, blog posts or LinkedIn."
---
```

## SKILL.md for a voice skill

```markdown
# Write launch tweets in Ana's style

One or two sentences: what this produces, what it was built from (number of pieces, dates).
If the source is someone other than the user: "This works in Ana Ruiz's style. It does not
speak for them. Do not sign drafts with their name, or invent quotes, experiences or opinions for them."

## Steps

1. Collect the facts: what launched, for whom, one number. Ask if any is missing. Never invent them.
2. Choose an opening from the patterns below that fits the news.
3. Draft, using the rules below. Read `references/examples.md` the first time in a session.
4. Save the draft to a file and run `python3 scripts/check_draft.py draft.txt`. Fix each FAIL. Fix a
   WARN unless the request calls for it. If Python is not available, check the rules by reading.
5. Return the draft only, unless asked for notes.

## Openings

Each pattern: a name, the situation that calls for it, one real quote.

## Rules

Specific and checkable, strongest first. Give the reason where it helps someone apply the rule to a
case you did not think of. Mark tentative ones.

## Never

Things this creator does not do that a model will do by default.

## Gotchas

Leave this section out until real use shows a problem.
```

## SKILL.md for a method skill

```markdown
# Plan a week of meals the Batch Kitchen way

What it produces and what it was built from. Same note about not speaking for the creator.

## Inputs

What must be known before starting, and the default when it is missing.

## Steps

Numbered. Each has the action, the real quantity or limit, and how to know it worked.
Write decisions as "If ..., do ...".

## Output

The exact template to fill in.

## Mistakes to avoid

The ones the source warns about, with the reason.
```

Use a checklist when steps depend on each other. Move anything needed only sometimes into `references/method.md` and say when to read it.

## references/examples.md

Two kinds of example, kept apart:

- **From the source.** Two to four short excerpts with a citation, each followed by what to notice. Quote the least that shows the point.
- **Written for this skill.** Three complete request and output pairs, labelled as new. Give each a different topic, opening and sentence pattern, because phrasing leaks into drafts as easily as topics do. `check_draft.py` warns when a draft repeats six words in a row from here or from SKILL.md. Do not invent facts about real people or companies; use made-up ones and say so.

End with a "Plain and better" table: five or more rows, a generic line next to the version this skill should produce, and the rule that separates them.

## references/sources.md

One row per source: ID, title, link or file name, date if known. List every ID cited anywhere in the skill. Say how many pieces were held out for testing. Do not paste full texts.

## assets/style.json

Copy `skill-work/style.json` and then edit it:

- `avoid`: add phrases the creator would not use but a model tends to. Only literal phrases, checked against the corpus first. Ten to thirty is plenty.
- `never`: habits with zero uses in the sample. Remove one if the sample is too small to be sure.
- `ranges`: delete any that the job does not control. If the user wants a different length from the source, set `words` to what they want, keep the sentence ranges, and say in SKILL.md that the length is their choice. Any measure in `profile.md` can be added by name, for example `"questions_per_100": [0.5, 2]`.

## agents/openai.yaml

```yaml
interface:
  display_name: "Ana Launch Tweets"
  short_description: "Write launch tweets in Ana Ruiz's style"
  default_prompt: "Use $write-ana-launch-tweets to announce our new export feature."
policy:
  allow_implicit_invocation: true
```

`short_description` is 25 to 64 characters. `default_prompt` must contain `$` and the skill name.

## evals/evals.json

```json
{
  "skill_name": "write-ana-launch-tweets",
  "evals": [
    {
      "id": 1,
      "prompt": "we just shipped CSV export for Tally, 40 beta users asked for it. need a tweet",
      "expected_output": "One tweet that leads with the number and has no hashtags",
      "assertions": ["The first line contains 40", "There are no hashtags", "No facts beyond the prompt are stated"]
    }
  ],
  "triggers": [
    {"query": "write a launch tweet for our new API", "should_trigger": true},
    {"query": "reply to this angry customer on X", "should_trigger": false}
  ]
}
```

Write three evals and at least eight trigger queries, half of them near misses that should not trigger.
