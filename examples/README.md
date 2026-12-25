# Example: a newsletter voice from Seneca's letters

[`write-seneca-style-newsletter/`](write-seneca-style-newsletter/) was built by Creator Skill Generator from 20 of Seneca's letters to Lucilius, translated by Richard Mott Gummere (public domain, saved from Wikisource). The request was, in short: *make a skill that writes my newsletter like these letters, but short and about modern things.*

Good places to look:

- [`SKILL.md`](write-seneca-style-newsletter/SKILL.md): rules with counts and quotes, such as "19 of 20 letters end on a line taken from someone else"
- [`references/sources.md`](write-seneca-style-newsletter/references/sources.md): where each `[S001]` comes from
- [`references/borrowed-lines.md`](write-seneca-style-newsletter/references/borrowed-lines.md): real quotations to close on, so the agent does not invent any

All 38 cited quotes were found in the source by `validate.py`.

## With and without the skill

Same request, separate fresh sessions of Claude: *"write this week's newsletter issue, about 450 words. topic: spending your whole life at the gym. my point is short simple workouts are enough and then get back to your mind…"* The version without the skill was also asked for the style of Seneca's letters.

**Without** opens with a greeting and a visit nobody mentioned:

> Greetings. I have been watching the men at the gymnasium again, my friend, and I come to you troubled. Some of them arrive before dawn and leave after dusk.

**With** starts mid-argument, as the letters do, and stays on the topic given:

> Give the body its hour and then leave the gym; it asks for far less than we pay it. Short, plain work, done a few mornings a week, is enough, and the rest of the day belongs to the part of you that is still improving.

## How it scored

Distance from the letters' usual sentence length, paragraph length and punctuation. 0 means inside the usual range on every number. One run per cell.

| Topic | With | Without |
|---|---|---|
| Showy simple living | 0.03 | 0.24 |
| The gym, first version | 0.03 | 0.21 |
| The gym, second version | 0.03 | 0.27 |
| Words and deeds | 0.03 | 0.28 |

What this does not show: a blind judge asked which draft was closer to a real letter gave no clear answer, because it chose the second draft every time. The score also favours the skill a little, since the skill was given the same numbers. Read the drafts and decide for yourself.

To try the skill, copy its folder into your agent's skills folder.
