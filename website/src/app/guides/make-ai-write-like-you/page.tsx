import type { Metadata } from "next";
import Link from "next/link";
import { ArticlePage } from "@/components/article-page";
import { Command } from "@/components/command";
import { INSTALL } from "@/lib/site";

export const metadata: Metadata = {
  title: "How to make Claude or Codex write like you",
  description:
    "Why style prompts stop working, what to collect, and how to turn your own writing into a reusable agent skill for Claude Code or Codex.",
};

export default function WriteLikeYouGuide() {
  return (
    <ArticlePage
      currentPage="guides"
      title="How to make AI write like you"
      lead="Describing your style rarely works. Showing it does, as long as someone pulls out the right details."
    >
      <h2>Why “write in my voice” falls flat</h2>
      <p>
        Most people describe their style with words like clear, friendly or punchy. A model already tries to be all of
        those, so nothing changes. Pasting an example helps for one reply, but the model copies its topic and catchphrases
        along with its style, and the next chat starts from zero.
      </p>
      <p>
        What works is specific and checkable: how long your sentences run, how you open, what you never do. Put that in
        a skill, and your agent loads it whenever you ask for that kind of writing.
      </p>

      <h2>1. Collect the right samples</h2>
      <ul>
        <li>Use one format. Tweets teach tweets, and newsletters teach newsletters.</li>
        <li>Get 50 short posts, or about 3,000 words.</li>
        <li>Choose typical pieces from the last year or so, not only the ones that did best.</li>
        <li>Leave out anything an editor, a co-writer or an AI wrote.</li>
      </ul>

      <h2>2. Build the skill</h2>
      <Command label="Install the skill builder">{INSTALL.any}</Command>
      <p>Then ask your agent:</p>
      <blockquote>Turn the posts in my-posts.txt into a skill for writing launch tweets like me.</blockquote>
      <p>
        It counts the measurable things first: sentence length, openings, punctuation, repeated phrases. Then it reads
        your work and keeps only patterns it can support with a quote.
      </p>

      <h2>3. Test it against something real</h2>
      <p>
        A few of your pieces are held back while the skill is written. Your agent then writes on the same subject twice,
        with the skill and without it, and you compare both with what you wrote. If you cannot tell which draft used the
        skill, it needs better samples.
      </p>

      <h2>4. Correct it once, not every time</h2>
      <p>
        When a draft is off, tell your agent to update the skill, not only the draft. The fix then applies to
        everything after it.
      </p>

      <h2>What a skill cannot do</h2>
      <p>
        It copies how you write, not what you know. You still bring the facts, the opinion and the story, and you should
        still read the result before posting it.
      </p>

      <p>
        Next: <Link href="/guides/youtube-channel-to-skill">turn a YouTube channel into a skill</Link>, or see{" "}
        <Link href="/install">all install options</Link>.
      </p>
    </ArticlePage>
  );
}
