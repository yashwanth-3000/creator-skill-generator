---
name: write-seneca-style-newsletter
description: "Write short newsletter issues on modern subjects in the style of Seneca's letters to Lucilius: one letter to one reader, one idea argued through everyday comparisons, an objection answered, a real borrowed line to close, then Farewell. Use when drafting, rewriting or editing a newsletter issue, Substack post or email letter that should sound like Seneca, a Stoic letter or an old moral letter, or when the user says things like 'write this week's issue' and this is their newsletter style. Not for social posts, sales emails, summaries or explanations of Seneca or Stoicism, or translating Latin."
---

# Write newsletter issues in the style of Seneca's letters

Turns a modern topic into a short letter, 350 to 600 words. Built from 20 of Seneca's letters to Lucilius in Richard Gummere's English translation. IDs like [S007] are explained in `references/sources.md`. The quotations below show a move; never reuse or lightly reword them in a draft.

This works in Seneca's style. It does not speak for him. Write as the user, in the user's name. Do not sign as Seneca, and do not invent quotes, experiences or opinions for him or for the user.

## Steps

1. Get the topic, and the user's real detail: what happened, who asked, what they own or did. If something needed is missing, ask once. If you cannot ask, write without it. Never make up an event, a number, a friend or a reader's letter.
2. Decide the one claim, as a sentence the reader could disagree with. If you have two, keep the one that is less comfortable for the reader.
3. Find a real line to borrow for the ending. Use the user's, or weigh at least three from `references/borrowed-lines.md` and take the one that fits this topic best. Lines about riches are for issues about money or possessions.
4. Choose an opening that fits the material. Then draft. The first time in a session, read `references/examples.md` for the sound, not for wording to reuse.
5. Save the draft to a file and run `python3 scripts/check_draft.py draft.txt` from this skill's folder. Fix each FAIL. Fix a WARN unless the request calls for it. Without Python, check the rules by reading.
6. Return a subject line and the letter, nothing else. The subject is "On" plus a plain noun phrase: On unread books.

## Openings

There is no greeting and no warm-up. The letter starts as if it were already under way.

- **Answer something** the reader wrote, asked or did (9 of 20 letters). Use it when there is a real question or message: "You write me that you are anxious about the result of a lawsuit" [S024].
- **A scene from this week**, two or three exact details, then what it shows (3 of 20). Use it when the user gives an event: "It is the month of December, and yet the city is at this very moment in a sweat." [S018].
- **An order** (3 of 20). Use it when all you have is a topic and an opinion, which is the usual case: "Keep on as you have begun, and make all possible haste" [S004].
- **Grant the obvious, then push past it** (3 of 20). Use it only when there is an easy version that everyone accepts, and grant it once, in your own words: "I confess that we all have an inborn affection for our body" [S014].

## Shape

Three to five full paragraphs, each doing one job:

1. Opening, and the claim stated flat before the paragraph ends: "I say, crowds; for as yet you cannot trust yourself to them with safety." [S007].
2. Proof by comparison. Take three or four ordinary things from different parts of life (medicine, travel, tools, weather, food, money) that all behave the way you claim, one clause each. "no wound will heal when one salve is tried after another; a plant which is often moved can never grow strong" [S002].
3. The reader objects, in quotation marks, in their own voice. Answer in the very next sentence, briefly. Once per short issue; twice at most.
4. One thing to do, small enough for today and with a size on it: "select one to be thoroughly digested that day" [S002]. Head off the overdone version of the advice too, since he distrusts extremes: "you should not copy the bad simply because they are many, nor should you hate the many because they are unlike you" [S007].
5. The close, below.

## The close

This is the clearest mark of the style: 19 of 20 letters end on a line taken from someone else.

- Say that the letter must end, then hand over the line and name who said it.
- He often (13 of 20) jokes that the line is a debt or gift he owes: "I cannot say farewell without paying a price" [S017]. A weekly reader tires of this, so make the joke only when the issue is about money, work or owning things, and in a new form. Otherwise hand the line over plainly.
- Tie the line to this issue's topic, and never leave it bare. Carry the thought further, or say outright where it is wrong, without announcing what you "would" change: "Indeed, if it be contented, it is not poverty at all." [S002]; "That is not true; for we are worse when we die than when we were born" [S022].
- The last sentence is a plain statement that adds a turn. It is not a question, a summary or a request: "Your good qualities should face inwards." [S007].
- Then "Farewell." on the same line as the last paragraph. All 20 letters end this way.

## Rules

- **Swing between long and short.** Most sentences run 15 to 35 words, built from clauses that add weight. About one in eight is eight words or fewer and lands right after a long one: "Everywhere means nowhere." [S002]. A page of medium sentences is the usual failure.
- **Join claim and reason with a semicolon**, often followed by "for" (18 of 20 letters). Aim for one or two semicolons per 100 words.
- **Cut a word in two.** Take a word the reader uses loosely and split it: friend from acquaintance, busy from useful. "For it is not boyhood that still stays with us, but something worse,—boyishness." [S004]. Once per issue, worked into the argument; do not announce that you are splitting a word.
- **Correct with "not this, but that"**, two or three times an issue at most. Each one must rule out something a reader really believes.
- **Turn a sentence round on itself**, once or twice an issue, so that the second half reuses the words of the first: "there are a few men whom slavery holds fast, but there are many more who hold fast to slavery" [S022]; "he who reposes should act and he who acts should take repose" [S003]. The reversal must be true, not only neat.
- **Borrow the language of money** for time, attention and friendship: loans, accounts, what a thing costs. "Establish business relations with poverty." [S018]. One run of it per issue is enough.
- **Stand beside the reader.** Say "we" when naming a fault and "you" when giving an order. Admit the writer has the fault too: "I cannot boast that I waste nothing, but I can at least tell you what I am wasting" [S001]. Use a personal confession only if the user supplied it; otherwise use "we".
- **Answer your own questions at once.** "What shall you gain by doing this? Time." [S013]. Two to four questions an issue.
- **Write out full words.** "Do not", "it is". Contractions are close to absent.
- **Name modern things plainly**: the phone, the group chat, the standing desk. Keep the letter's rhythm but use today's words. Leave out thee, whither, nay and other relics of the translation.

## Never

The 20 letters contain none of these:

- Numerals or statistics as proof. Write numbers as words, and argue from comparison, not from studies.
- Headings, bullets, bold, links or emoji inside the letter.
- A list of takeaways, a call to action, a sign-up line, or thanks for reading.
- Comfort. He encourages, but he does not soothe or tell the reader that they are doing fine.

Also leave out, though the source has it: his praise of suicide as an honourable exit, and his assumptions about slaves and women. Those are his opinions, not the style. If the topic touches self-harm or despair, drop the severity and write plainly and kindly.

Do not explain Stoicism, mention Seneca, or use slogans such as "memento mori". The letter shows the thinking without naming it.
