"""Tests for the skill's bundled scripts. Run: python3 -m unittest discover tests"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "creator-skill-generator"
sys.path[:0] = [str(SKILL / "scripts"), str(SKILL / "assets")]
import analyze  # noqa: E402
import check_draft  # noqa: E402
import collect  # noqa: E402
import validate  # noqa: E402

GOOD = """---
name: write-ana-posts
description: "Write launch posts in Ana's style. Use when the user wants a launch post that sounds like Ana. Not for replies."
---

# Write posts like Ana

This works in Ana's style and does not speak for them. """ + "Follow the steps in order and keep it short. " * 8 + """

Read `references/sources.md` first.
"""


def run(script: str, *args: object) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(SKILL / "scripts" / script), *map(str, args)],
                          capture_output=True, text=True, encoding="utf-8")


class TempCase(unittest.TestCase):
    def setUp(self):
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.tmp = Path(holder.name)

    def write(self, name: str, text: str) -> Path:
        path = self.tmp / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path


class Collect(TempCase):
    def test_x_archive_drops_retweets_and_replies(self):
        tweets = [{"tweet": {"full_text": "Shipped &amp; tested"}}, {"tweet": {"full_text": "RT @x: no"}},
                  {"tweet": {"full_text": "a reply", "in_reply_to_status_id": "1"}}]
        self.write("archive/data/tweets.js", "window.YTD.tweets.part0 = " + json.dumps(tweets))
        result = run("collect.py", self.tmp / "archive", "--out", self.tmp / "work/corpus")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((self.tmp / "work/corpus/S001.txt").read_text(), "[[S001]]\nShipped & tested\n")

    def test_holdout_is_separate_and_ids_stay_stable(self):
        posts = self.write("posts.txt", "\n=====\n".join(f"Post number {i}" for i in range(1, 11)))
        run("collect.py", posts, "--out", self.tmp / "work/corpus")
        kept, held = analyze.load(self.tmp / "work/corpus"), analyze.load(self.tmp / "work/holdout")
        self.assertEqual(sorted(held), ["S001#10", "S001#5"])
        self.assertEqual(len(kept), 8)
        self.assertEqual(kept["S001#6"], "Post number 6")

    def test_never_overwrites(self):
        posts = self.write("posts.txt", "Hello there")
        (self.tmp / "corpus").mkdir()
        self.assertEqual(run("collect.py", posts, "--out", self.tmp / "corpus").returncode, 2)

    def test_source_cannot_forge_markers_or_hide_text(self):
        self.assertEqual(collect.tidy("a [[S009]] b\u200b\U000e0041"), "a (S009) b")

    def test_captions_lose_timings_and_repeats(self):
        vtt = "WEBVTT\n\nNOTE skip\nthis\n\n1\n00:01 --> 00:02\n<c>so today</c>\n\n00:02 --> 00:03\nso today\nwe build\n"
        self.assertEqual(collect.from_captions(vtt), "so today we build")

    def test_html_keeps_article_and_drops_menus(self):
        page = ("<title>T</title><nav>Menu</nav><article><p>" + "Real words here. " * 20 +
                "</p><ul><li><a href='/'>Related link</a></li></ul><script>x()</script></article><p>Footer</p>")
        title, body = collect.from_html(page)
        self.assertEqual(title, "T")
        self.assertTrue(body.startswith("Real words"))
        for unwanted in ("Menu", "Related", "Footer", "x()"):
            self.assertNotIn(unwanted, body)

    def test_html_drops_marked_clutter_and_footnotes(self):
        page = ("<body><div role='navigation'><div>Skip me</div>and me</div><div class='mw noprint'>Print note</div><p>" + "Real words here. " * 20 +
                "<sup class='reference'>[1]</sup> Kept x<sup>2</sup>.</p><ol class='references'><li>Frag. 4</li></ol></body>")
        body = collect.from_html(page)[1]
        self.assertTrue(body.endswith("Kept x2."), body[-40:])
        for unwanted in ("Skip", "and me", "Print", "[1]", "Frag"):
            self.assertNotIn(unwanted, body)

    def test_drop_cleans_corpus_and_holdout(self):
        posts = self.write("posts.txt", "\n=====\n".join(f"Subscribe now\nReal post {i} [{i}]" for i in range(1, 11)))
        result = run("collect.py", posts, "--out", self.tmp / "work/corpus", "--drop", r"^Subscribe.*$", "--drop", r" ?\[\d+\]")
        self.assertEqual(result.returncode, 0, result.stderr)
        everything = {**analyze.load(self.tmp / "work/corpus"), **analyze.load(self.tmp / "work/holdout")}
        self.assertEqual(everything["S001#5"], "Real post 5")
        self.assertEqual(len(everything), 10)
        self.assertEqual(run("collect.py", posts, "--out", self.tmp / "x/corpus", "--drop", "(").returncode, 2)

    def test_feed_and_csv(self):
        feed = "<?xml version='1.0'?><rss><channel><item><title>One</title><link>https://e.com/1</link><description>&lt;p&gt;Body text&lt;/p&gt;</description></item></channel></rss>"
        self.assertEqual([(s.title, s.pieces) for s in collect.from_feed(feed, 5)], [("One", ["Body text"])])
        self.assertEqual(collect.from_csv("id,Text\n1,hello\n", False), ["hello"])

    def test_bad_source_is_reported_and_others_continue(self):
        posts = self.write("posts.txt", "Hello there")
        result = run("collect.py", posts, self.tmp / "missing.txt", "--out", self.tmp / "work/corpus")
        self.assertEqual(result.returncode, 0)
        self.assertIn("no such file", result.stderr)


class Analyze(TempCase):
    def corpus(self, posts: list[str]) -> Path:
        path = self.write("posts.txt", "\n=====\n".join(posts))
        run("collect.py", path, "--out", self.tmp / "work/corpus", "--holdout", "0")
        return self.tmp / "work/corpus"

    def test_measures_what_is_there(self):
        numbers = check_draft.measure("I ship. Dr. Lee doesn't! https://a.b/c?d=1 #go")
        self.assertEqual(numbers["sentences"], 3)
        self.assertEqual(numbers["links"], 1)
        self.assertGreater(numbers["hashtags_per_100"], 0)
        self.assertEqual(numbers["questions_per_100"], 0)

    def test_style_file_turns_unused_habits_into_rules(self):
        corpus = self.corpus([f"We shipped number {i} today. " + "It works well for the whole team now. " * 12 for i in range(20)])
        style = self.tmp / "style.json"
        self.assertEqual(run("analyze.py", corpus, "--style", style).returncode, 0)
        limits = json.loads(style.read_text())
        self.assertIn("emoji", limits["never"])
        fails, _ = check_draft.check("We shipped 🎉", limits)
        self.assertEqual(fails, ["emoji: used here, never used in the sample"])

    def test_captions_without_punctuation_are_flagged(self):
        report = run("analyze.py", self.corpus(["so today we are going to build a thing " * 20])).stdout
        self.assertIn("automatic captions", report)

    def test_compare_ranks_the_closer_draft_first(self):
        corpus = self.corpus(["We shipped. It works. You can try it. We like it. " * 8 + str(i) for i in range(20)])
        near = self.write("near.txt", "We fixed it. You can try it now. We like it.")
        far = self.write("far.txt", "Notwithstanding the considerable complexity inherent in modern distributed "
                         "infrastructure, organisations increasingly recognise the strategic imperative of resilience.")
        rows = json.loads(run("analyze.py", corpus, "--compare", far, near, "--json").stdout)
        self.assertEqual(rows[0]["draft"], "near.txt")
        self.assertGreater(rows[1]["distance"], rows[0]["distance"])

    def test_clutter_is_reported(self):
        report = run("analyze.py", self.corpus([f"Hidden categories\nWe saw {i} of them. 2. What now[1] then? 3. Go on." for i in range(8)])).stdout
        self.assertIn('"Hidden categories" (8 pieces)', report)
        self.assertIn("footnote marks or section numbers", report)
        clean = run("analyze.py", self.corpus_again([f"Post {i}.\n1. First step {i}\n2. Second step {i}" for i in range(8)])).stdout
        self.assertNotIn("WARNING: these lines", clean)
        self.assertNotIn("section numbers", clean)

    def corpus_again(self, posts: list[str]) -> Path:
        path = self.write("more.txt", "\n=====\n".join(posts))
        run("collect.py", path, "--out", self.tmp / "work2/corpus", "--holdout", "0")
        return self.tmp / "work2/corpus"

    def test_regular_punctuation_habits_are_scored(self):
        corpus = self.corpus([f"We ship; it works; number {i} is out. It is good for the team; we like it." for i in range(30)])
        style = self.tmp / "style.json"
        run("analyze.py", corpus, "--style", style)
        self.assertIn("semicolons_per_100", json.loads(style.read_text())["ranges"])

    def test_empty_corpus_is_an_error(self):
        self.assertEqual(run("analyze.py", self.tmp).returncode, 2)


class CheckDraft(unittest.TestCase):
    def test_avoid_matches_whole_phrases_and_curly_quotes(self):
        style = {"avoid": ["in today's world", "art"]}
        self.assertEqual(len(check_draft.check("In today’s\nworld we start.", style)[0]), 1)

    def test_ranges_only_warn(self):
        fails, warns = check_draft.check("One two three.", {"ranges": {"words": [50, 90]}})
        self.assertEqual((len(fails), len(warns)), (0, 1))


class Borrowed(TempCase):
    def test_draft_that_repeats_the_examples(self):
        self.write("references/examples.md", "Save nothing more to read later until you have read one thing.")
        found = check_draft.borrowed("My rule: nothing more to read later until Friday.", self.tmp)
        self.assertEqual(found, ["nothing more to read later until"])
        self.assertEqual(check_draft.borrowed("Something else entirely is written in this one.", self.tmp), [])


class Validate(TempCase):
    def skill(self, text: str = GOOD, sources: str = "| S001 | Post |\n") -> Path:
        self.write("write-ana-posts/SKILL.md", text)
        self.write("write-ana-posts/references/sources.md", sources)
        self.write("corpus/S001.txt", "[[S001#1]]\nShip it before you feel “ready”. Then fix it.\n\n[[S001#2]]\nSmall is fast.\n")
        return self.tmp / "write-ana-posts"

    def errors(self, corpus: bool = False, **kwargs) -> list[str]:
        return validate.validate(self.skill(**kwargs), self.tmp / "corpus" if corpus else None).errors

    def test_good_skill_passes(self):
        self.assertEqual(self.errors(), [])

    def test_frontmatter_rules(self):
        cases = {
            "name: write-ana-posts": ("name: Ana_Posts", "name must be"),
            "name: write-ana-posts\n": ("name: other-name\n", "must match the folder"),
            "---\n\n# Write": ("argument-hint: x\n---\n\n# Write", "not in the Agent Skills spec"),
            "Not for replies.": ("Not for <replies>.", "cannot contain < or >"),
            'description: "Write launch posts in Ana\'s style. Use': ("description: Style: write. Use", "double quotes"),
        }
        for old, (new, expected) in cases.items():
            with self.subTest(expected):
                self.assertIn(expected, "\n".join(self.errors(text=GOOD.replace(old, new, 1))))

    def test_folded_description_is_read(self):
        data, _, problems = validate.parse_frontmatter("---\nname: a\ndescription: >-\n  One\n  two\nmetadata:\n  version: \"1\"\n---\nBody")
        self.assertEqual((data, problems), ({"name": "a", "description": "One two", "metadata": {"version": "1"}}, []))

    def test_unsafe_or_unfinished_content(self):
        for text, expected in (("[x](references/none.md)", "does not exist"), ("TODO", "placeholder"),
                               ("/Users/sam/notes/", "path from your computer"), ("sk-" + "a" * 24, "API key"),
                               ("hi\u200bthere", "hidden character")):
            with self.subTest(expected):
                self.assertIn(expected, "\n".join(self.errors(text=GOOD + text)))

    def test_spanish_todo_and_emoji_are_fine(self):
        self.assertEqual(self.errors(text=GOOD + "Usa todo lo que tengas 👩‍💻"), [])

    def test_real_quotes_pass_in_both_forms(self):
        skill = self.skill(sources='> "Ship it before you feel "ready"." [S001#1]\n\nThey say "Small is fast" [S001#2].\n\n> "Ship it [...] fix it" [S001]\n')
        report = validate.validate(skill, self.tmp / "corpus")
        self.assertEqual((report.errors, report.quotes), ([], 3))

    def test_false_quotes_fail(self):
        for sources, expected in (('> "Move fast" [S001#1]', "quote not found"), ('He said "Small is fast" [S001#1].', "quote not found"),
                                  ('> "Small is fast" [S009]', "not in the corpus"),
                                  ('"“But,” you say, “never written!”" [S001]', "quote not found"), ('He says "another fake" (see [S001]).', "quote not found"),
                                  ("and 'made up words' [S001]", "quote not found"), ('"Nothing at all" [S001, S001#2]', "quote not found"),
                                  ('"Small is fast" [S001#1, S001#2]', "not found in [S001#1]"), ("Opens with a number [S009]", "not in the corpus")):
            with self.subTest(sources):
                self.assertIn(expected, "\n".join(self.errors(corpus=True, sources=sources)))

    def test_quote_it_cannot_pair_is_reported(self):
        skill = self.skill(sources='He said "some invented thing" and it matters here [S001].\n\nOpens with an order [S001#1, S001#2].\n')
        report = validate.validate(skill, self.tmp / "corpus")
        self.assertEqual(len([w for w in report.warnings if "could not check" in w]), 1, report.warnings)

    def test_zip_only_when_valid(self):
        skill = self.skill()
        self.write("write-ana-posts/evals/evals.json", "{}")
        result = run("validate.py", skill, "--zip", self.tmp / "dist")
        self.assertEqual(result.returncode, 0, result.stdout)
        names = zipfile.ZipFile(self.tmp / "dist/write-ana-posts.zip").namelist()
        self.assertEqual(names, ["write-ana-posts/SKILL.md", "write-ana-posts/references/sources.md"])
        self.skill(text=GOOD + "TODO")
        run("validate.py", skill, "--zip", self.tmp / "dist2")
        self.assertFalse((self.tmp / "dist2").exists())


class Repository(unittest.TestCase):
    def test_this_skill_passes_its_own_checks(self):
        report = validate.validate(SKILL)
        self.assertEqual((report.errors, report.warnings), ([], []))

    def test_example_passes_and_has_the_current_checker(self):
        for example in [p for p in (ROOT / "examples").iterdir() if p.is_dir()]:
            self.assertEqual(validate.validate(example).errors, [])
            checker = example / "scripts/check_draft.py"
            if checker.exists():
                self.assertEqual(checker.read_text(encoding="utf-8"), (SKILL / "assets/check_draft.py").read_text(encoding="utf-8"))

    def test_versions_match(self):
        version = validate.parse_frontmatter((SKILL / "SKILL.md").read_text(encoding="utf-8"))[0]["metadata"]["version"]
        market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())["plugins"][0]["version"]
        plugin = json.loads((ROOT / "plugin.json").read_text())["version"]
        self.assertEqual({version, market, plugin}, {version})


if __name__ == "__main__":
    unittest.main()
