import type { Metadata } from "next";
import Link from "next/link";
import { ArticlePage } from "@/components/article-page";
import { Command } from "@/components/command";
import { INSTALL } from "@/lib/site";

export const metadata: Metadata = {
  title: "Turn a YouTube channel into an AI agent skill",
  description:
    "Turn YouTube videos, a playlist or a whole channel into a SKILL.md for Claude Code or Codex. Capture a script style or a method someone teaches.",
};

export default function YouTubeGuide() {
  return (
    <ArticlePage
      currentPage="guides"
      title="Turn a YouTube channel into an agent skill"
      lead="Videos hold two different things worth keeping: how someone talks, and what they teach. Decide which one you want first."
    >
      <h2>Voice or method?</h2>
      <p>
        A <strong>voice</strong> skill helps you write scripts with a similar shape: how videos open, how sections turn,
        how they end. A <strong>method</strong> skill helps your agent carry out the process a video explains, with its
        steps, quantities and decisions. If you want both, make two skills. Each one works better with a single job.
      </p>

      <h2>Build it</h2>
      <p>Install the skill builder. YouTube links also need yt-dlp or uv on your computer.</p>
      <Command label="Install the skill builder">{INSTALL.any}</Command>
      <p>Then give your agent a link and a job:</p>
      <blockquote>
        Build a skill for scripting two-minute explainers from this playlist, then test it on a topic they have not
        covered.
      </blockquote>
      <p>
        A video, a playlist or a channel all work. It reads up to 20 videos per link unless you ask for more.
      </p>

      <h2>What to watch for</h2>
      <ul>
        <li>
          <strong>Automatic captions have no punctuation.</strong> They are fine for structure and word choice, but not for
          sentence length. The tool detects them and says so.
        </li>
        <li>
          <strong>Names get misheard.</strong> Check people, products and technical terms before they reach a skill.
        </li>
        <li>
          <strong>Guests and sponsors blur the picture.</strong> Pick solo videos, or remove the other speakers.
        </li>
        <li>
          <strong>Full walkthroughs beat clips.</strong> For a method, ten complete videos teach more than fifty shorts.
        </li>
      </ul>

      <h2>If captions will not download</h2>
      <p>
        Open the video, choose “Show transcript”, and save the text to a file. Files work as well as links do.
      </p>

      <h2>Using someone else&apos;s videos</h2>
      <p>
        Learning from public work is fine. Republishing it is not. The skill keeps quotes short, credits each video, and
        tells your agent not to speak as the creator.
      </p>

      <p>
        Next: <Link href="/guides/make-ai-write-like-you">make AI write like you</Link>, or see{" "}
        <Link href="/install">all install options</Link>.
      </p>
    </ArticlePage>
  );
}
