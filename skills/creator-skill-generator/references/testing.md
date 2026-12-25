# Testing the skill

Read this at step 7.

## Quick test (always do this)

1. Pick one held-out piece from `skill-work/holdout/`. Work out the request that would have led to it: the topic, facts and length, without describing the style. If the source's topics do not suit what the user will write (old letters, another industry), keep the theme and move it to a topic of theirs.
2. Run that request twice, each in a fresh context that has not seen the corpus or this conversation:
   - **With**: point it at the new skill folder and tell it to follow SKILL.md.
   - **Without**: the same request, plus only the creator's name if they are widely known. This baseline is fair, because it is what the user would do otherwise.

   Use subagents if you have them. In Claude Code you can also run `claude -p "REQUEST" --tools "" < /dev/null` for the version without, and add file access for the version with. It still reads the user's own CLAUDE.md. If neither is possible, ask the user to run the two prompts in new chats, or do the "with" run yourself and say the test was weaker.
3. Compare all three. First the numbers:

   ```bash
   python3 scripts/analyze.py skill-work/corpus --compare with.txt without.txt
   python3 scripts/analyze.py skill-work/corpus --compare skill-work/holdout
   ```

   The second command shows how the creator's own unseen work scores. That is the target. A lower score than the creator's own is not better, and the score favours the skill a little because the skill was given the same numbers.
4. Then read them. Would someone who follows this creator pick out the real one? What gives the draft away? Write down two or three specific differences.
5. Check that the draft states no facts that were missing from the request. Look for small ones too: what someone said, felt or did.

Turn each difference into a change in the skill. Fix the cause: if the draft overuses a phrase, tie it to a condition or remove it. Use a new held-out piece for the next round, since you have now read this one.

## Full test (when the skill will be shared or used often)

Run every prompt in `evals/evals.json` with and without the skill, three times each. Grade each assertion pass or fail and quote the evidence. Drop assertions that both versions always pass, because they show nothing. For overall quality, show a fresh judge two unlabelled outputs and ask which is closer to the held-out piece; swap the order on half the runs. If the judge keeps choosing the same position, the result means nothing.

If the official `skill-creator` skill is installed, it can run this loop for you, starting from the prompts in `evals/evals.json`. Claude Code can also test a skill inside a plugin with `claude plugin eval`, which uses its own case format.

## Does it load at the right time?

Install the skill, then try each query under `triggers` in a fresh session and watch whether the agent opens SKILL.md. Try each one three times, since results vary.

- Misses: the description is too narrow, or lacks the words people use. Describe the kind of request, not the exact failed sentence.
- False alarms: say in the description what it is not for.
- Codex CLI 0.176 and later shows only names at startup by default. Test there with `$skill-name`, or judge whether the name alone would be picked.

Keep a third of the queries aside while you edit the description, and use them only for the final check.

## Method skills

There is usually no held-out piece to match. Give it a real case the source solved, and compare the result with what the creator did. Check that the steps ran in order, the decision points were used, and the output matches the template.

## Report honestly

Tell the user what was run, how many times, and what lost. One comparison is a spot check, not proof. If a test was skipped, say so.
