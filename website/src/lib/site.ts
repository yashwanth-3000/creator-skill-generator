export const SITE_URL = "https://creator-skill-generator.vercel.app";
export const SITE_NAME = "Creator Skill Generator";
export const REPO = "yashwanth-3000/creator-skill-generator";
export const REPO_URL = `https://github.com/${REPO}`;

export const SITE_DESCRIPTION =
  "Free, open skill builder for Claude Code, Codex and other AI agents. Turn tweets, YouTube videos, newsletters or your own writing into a tested SKILL.md.";

export const INSTALL = {
  any: `npx skills add ${REPO}`,
  claude: `/plugin install creator-skill-generator --marketplace ${REPO}`,
  codexMarketplace: `codex plugin marketplace add ${REPO}`,
  codexPlugin: "codex plugin add creator-skill-generator@creator-skills",
} as const;
