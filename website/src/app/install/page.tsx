import type { Metadata } from "next";
import Link from "next/link";
import { ArticlePage } from "@/components/article-page";
import { Command } from "@/components/command";
import { INSTALL, REPO_URL } from "@/lib/site";

export const metadata: Metadata = {
  title: "Install in Claude Code, Codex and other agents",
  description:
    "Install Creator Skill Generator in Claude Code, OpenAI Codex, claude.ai, Cursor and other AI agents, then build a skill from your own content.",
};

export default function InstallPage() {
  return (
    <ArticlePage
      currentPage="install"
      title="Install the skill builder"
      lead="Pick your agent, run one command, then describe what you want in plain words."
    >
      <h2>Any agent</h2>
      <p>Needs Node.js. It asks which agents to install for, including Claude Code, Codex and Cursor.</p>
      <Command label="Install for any agent">{INSTALL.any}</Command>

      <h2>Claude Code</h2>
      <p>Type this inside Claude Code. It installs the skill as a plugin, so you can update it later.</p>
      <Command label="Install in Claude Code">{INSTALL.claude}</Command>

      <h2>Codex</h2>
      <p>Run both commands in your terminal.</p>
      <Command label="Add the Codex marketplace">{INSTALL.codexMarketplace}</Command>
      <Command label="Install the Codex plugin">{INSTALL.codexPlugin}</Command>

      <h2>claude.ai and Claude desktop</h2>
      <p>
        <a href="/downloads/creator-skill-generator.zip" download>
          Download the zip
        </a>{" "}
        and upload it in the skills settings. Turn on code execution so the bundled scripts can run.
      </p>

      <h2>Your first skill</h2>
      <p>Tell your agent what you have and what you want. For example:</p>
      <ul>
        <li>Turn my last 50 posts in posts.txt into a skill that writes like me.</li>
        <li>Build a skill for scripting short videos from this YouTube channel.</li>
        <li>Package the process in these course transcripts as a skill my team can use.</li>
      </ul>
      <p>
        If your agent does not pick it up, name it: <code>/creator-skill-generator</code> in Claude Code, or{" "}
        <code>$creator-skill-generator</code> in Codex. The Codex command line often needs this, because recent
        versions choose skills by name only.
      </p>

      <h2>Common questions</h2>
      <h3>What does it cost?</h3>
      <p>Nothing. It uses the agent you already have, so your normal plan or usage applies.</p>
      <h3>Do I need an API key or a server?</h3>
      <p>No. The scripts need Python 3.9 or later. YouTube links also need yt-dlp or uv.</p>
      <h3>How much writing does it need?</h3>
      <p>
        Aim for 3,000 words, or 50 short posts, in the format you want to produce. It works with less, and marks the
        weaker rules as tentative.
      </p>
      <h3>How is it different from skill-creator?</h3>
      <p>
        The built-in skill creators from Anthropic and OpenAI start from your description of a task. This one starts
        from existing content: it collects it, measures it, and checks that every quote is real. Use the built-in ones
        when there is no source material.
      </p>
      <h3>Can I copy someone else&apos;s style?</h3>
      <p>
        You can learn from public work. The skill quotes briefly, credits its sources, and tells the agent not to pose
        as that person or invent quotes for them.
      </p>

      <p>
        Read the <a href={`${REPO_URL}/blob/main/skills/creator-skill-generator/SKILL.md`}>full instructions on GitHub</a>,
        or see <Link href="/guides/make-ai-write-like-you">how to make AI write like you</Link>.
      </p>
    </ArticlePage>
  );
}
