import type { Metadata } from "next";
import Link from "next/link";
import styles from "./page.module.css";
import { SiteHeader } from "@/components/site-header";

export const metadata: Metadata = {
  title: "How it works",
  description:
    "How Creator Skill Generator turns posts, videos and articles into a tested agent skill, with every rule traced to a real quote.",
};

const stats = [
  { value: "8", label: "Steps, from choosing one job to installing the result." },
  { value: "3+", label: "Pieces must show a pattern before it becomes a firm rule." },
  { value: "1 in 5", label: "Pieces are held back to test the finished skill." },
  { value: "0", label: "Accounts or API keys needed from us." },
];

const corpusItems = [
  { tag: "file", title: "Your files", body: "posts, essays, transcripts" },
  { tag: "x", title: "X archive", body: "your own export, without retweets" },
  { tag: "link", title: "Links", body: "YouTube, articles, RSS feeds" },
];

const bundleRows = [
  "SKILL.md",
  "references/examples.md",
  "references/sources.md",
  "assets/style.json",
  "scripts/check_draft.py",
  "evals/evals.json",
  "agents/openai.yaml",
];

const traceSteps = [
  {
    title: "Agree on one job.",
    body: "Write launch tweets, or plan a week of meals. A skill that tries to do everything loads at the wrong time.",
  },
  {
    title: "Collect and number the sources.",
    body: "Files and links become clean text. Each piece gets an ID, so every rule can point back to where it came from.",
  },
  {
    title: "Measure, then read.",
    body: "A script counts length, openings, punctuation and repeated phrases. Your agent reads the work and logs evidence with quotes.",
  },
  {
    title: "Write a short skill.",
    body: "SKILL.md holds what is needed every time. Examples and sources go in separate files that load only when needed.",
  },
  {
    title: "Check every quote.",
    body: "A script looks up each quote in the source it names, and also checks the format, links and leftover secrets.",
  },
  {
    title: "Test it on unseen work.",
    body: "Your agent writes with and without the skill, then compares both with a real piece it has not read.",
  },
];

const principles = [
  {
    number: "01",
    title: "Evidence over invention",
    body: "If a pattern cannot be backed by a real quote, it does not go in. If the sample is small, the skill says so.",
  },
  {
    number: "02",
    title: "Leave out the obvious",
    body: "Any good model already writes clearly. A skill earns its place with the details the model would get wrong.",
  },
  {
    number: "03",
    title: "Plain files you own",
    body: "The result is a folder of text you can read, edit, share and use in more than one agent.",
  },
  {
    number: "04",
    title: "Style, not identity",
    body: "Learning from someone is fine. Posing as them is not, and every skill built from someone else's work says that.",
  },
];

export default function AboutPage() {
  return (
    <div className={styles.page}>
      <div className={styles.gridBackdrop} aria-hidden="true" />
      <div className={styles.heroGlowOrange} aria-hidden="true" />
      <div className={styles.heroGlowViolet} aria-hidden="true" />

      <SiteHeader currentPage="about" />

      <main className={styles.main}>
        <section className={styles.hero}>
          <p className={styles.heroKicker}>About the project</p>
          <h1 className={styles.heroTitle}>
            Creator material,
            <br />
            turned into
            <br />
            reusable <span>skills.</span>
          </h1>
          <p className={styles.heroLead}>
            Creator Skill Generator is a skill for building skills. Your own agent
            runs it, reads real content, and writes a tested SKILL.md folder.
          </p>
        </section>

        <article className={styles.article}>
          <section id="story" className={styles.section}>
            <div className={styles.sectionHeader}>
              <p className={styles.sectionKicker}>Why it exists</p>
              <h2>Built for the moment prompts stop scaling.</h2>
            </div>

            <div className={styles.prose}>
              <p>
                This project started from a simple but repeatable failure mode:
                creator workflows keep collapsing back into the same manual
                prompt ritual. Paste a long brief. Re-explain the tone. Re-state
                the structure. Re-state the constraints. Hope the model stays
                consistent.
              </p>
              <p>
                That workflow does not scale. It is slow, brittle, hard to
                review, and almost impossible to reuse cleanly across sessions.
                The goal here is to package stable creator context once, then let
                future tasks start from that packaged knowledge instead of
                rebuilding it from scratch every time.
              </p>
              <p>
                The result should not feel magical. It should feel inspectable.
                One clear entrypoint, supporting references where bulk material
                belongs, and a bundle shape that can keep working after the
                current chat is over.
              </p>
            </div>

            <div className={styles.pullQuote}>
              <p>
                Do not rewrite the creator context every time. Package it once,
                then reuse it.
              </p>
            </div>

            <div className={styles.statStrip}>
              {stats.map((item) => (
                <div key={item.label} className={styles.statCell}>
                  <p className={styles.statValue}>{item.value}</p>
                  <p className={styles.statLabel}>{item.label}</p>
                </div>
              ))}
            </div>
          </section>

          <section id="bundle" className={styles.section}>
            <div className={styles.sectionHeader}>
              <p className={styles.sectionKicker}>Bundle shape</p>
              <h2>From creator corpus to portable skill package.</h2>
            </div>

            <div className={styles.prose}>
              <p>
                Different kinds of content become one numbered set of sources, then
                a folder you can review, install and share.
              </p>
            </div>

            <div className={styles.flowCard}>
              <div className={styles.flowColumn}>
                <p className={styles.flowHeading}>Creator corpus</p>
                <div className={styles.flowItemList}>
                  {corpusItems.map((item) => (
                    <div key={item.title} className={styles.flowItem}>
                      <span className={styles.flowTag}>{item.tag}</span>
                      <div>
                        <p className={styles.flowItemTitle}>{item.title}</p>
                        <p className={styles.flowItemBody}>{item.body}</p>
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              <div className={styles.flowArrow} aria-hidden="true">
                →
              </div>

              <div className={styles.flowColumn}>
                <p className={styles.flowHeading}>Portable skill package</p>
                <div className={styles.bundlePanel}>
                  <p className={styles.bundlePanelLabel}>Generated bundle</p>
                  <p className={styles.bundlePanelTitle}>write-ana-launch-tweets/</p>
                  <div className={styles.bundleTree}>
                    {bundleRows.map((row) => (
                      <div key={row} className={styles.bundleRow}>
                        <span className={styles.bundleDot} aria-hidden="true" />
                        <p>{row}</p>
                      </div>
                    ))}
                  </div>
                </div>
                <p className={styles.bundleNote}>
                  Works in Claude Code, Codex and other agents that support skills.
                </p>
              </div>
            </div>
          </section>

          <section id="trace" className={styles.section}>
            <div className={styles.traceHeader}>
              <div>
                <p className={styles.sectionKicker}>How it works</p>
                <h2>From source to tested skill</h2>
              </div>
            </div>

            <div className={styles.traceCard}>
              {traceSteps.map((step, index) => {
                const isLast = index === traceSteps.length - 1;

                return (
                  <div key={step.title} className={styles.traceStep}>
                    <div className={styles.traceRail} aria-hidden="true">
                      <span className={styles.traceBullet} />
                      {!isLast && <span className={styles.traceLine} />}
                    </div>
                    <div className={styles.traceContent}>
                      <p className={styles.traceTitle}>{step.title}</p>
                      <p className={styles.traceBody}>{step.body}</p>
                    </div>
                  </div>
                );
              })}
            </div>
          </section>

          <section id="principles" className={styles.section}>
            <div className={styles.sectionHeader}>
              <p className={styles.sectionKicker}>Principles</p>
              <h2>Four rules that keep the product honest.</h2>
            </div>

            <div className={styles.principlesList}>
              {principles.map((principle) => (
                <div key={principle.number} className={styles.principleRow}>
                  <p className={styles.principleNumber}>{principle.number}</p>
                  <div className={styles.principleContent}>
                    <p className={styles.principleTitle}>{principle.title}</p>
                    <p className={styles.principleBody}>{principle.body}</p>
                  </div>
                </div>
              ))}
            </div>
          </section>

          <section className={styles.ctaBand}>
            <p className={styles.sectionKicker}>Next step</p>
            <h2>Build your first skill.</h2>
            <p className={styles.ctaBody}>
              One command to install, then describe what you want in plain words.
            </p>

            <div className={styles.ctaActions}>
              <Link className={`${styles.button} ${styles.buttonDark}`} href="/install">
                <span>Get the skill</span>
                <span className={styles.buttonIcon} aria-hidden="true">
                  →
                </span>
              </Link>
              <Link className={`${styles.button} ${styles.buttonGhostLight}`} href="/guides/make-ai-write-like-you">
                <span>Read the guide</span>
                <span className={styles.buttonGhostLightIcon} aria-hidden="true">
                  →
                </span>
              </Link>
            </div>
          </section>
        </article>
      </main>

    </div>
  );
}
