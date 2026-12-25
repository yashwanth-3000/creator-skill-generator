# Collecting source material

Read this when a source was skipped, a site blocks scripts, or the user does not have files yet.

## By source

**X / Twitter.** Best: the user's own archive (X settings, "Download an archive of your data"). Pass the unzipped folder. Retweets and replies are left out; add `--include-replies` if replies are what the skill should write. For someone else's posts, use a browser or connector you already have access to, or ask the user to paste 50 or more posts into a .txt file with a line holding only `=====` between them.

**YouTube.** Pass a video, playlist or channel link. The script uses yt-dlp, or `uvx yt-dlp` when uv is installed. For other languages add `--language hi`. If YouTube refuses the request, open the video, use "Show transcript", and save the text.

**Newsletters and blogs.** An RSS or Atom link gets the most in one go. Most Substack, Ghost and WordPress sites have one at `/feed` or `/rss`. If the feed only holds summaries, pass article links instead.

**LinkedIn, Instagram, TikTok.** These block scripts. Use the platform's own data export, or paste.

**Podcasts and recordings.** Use an existing transcript (.srt, .vtt or .txt). Remove the other speakers: a host's questions will pollute the guest's voice.

**PDF.** Convert to text first with whatever tool you have, then check that columns did not get mixed together.

**Google Docs or Notion.** Export as .docx or Markdown.

**CSV or JSON exports.** Any file with a column or key named text, full_text, content, body, caption, transcript, post or tweet works.

## Choosing what goes in

- Match the output. Collect the format the skill will write.
- Prefer the last 12 to 18 months, unless the user wants an earlier period.
- Leave out co-written, ghost-written, sponsored and quoted text.
- For a method skill, look for complete walkthroughs. Ten videos that each show the whole process beat fifty short tips.

## Cleaning

Web pages often keep a few lines that are not the creator's. `--drop` takes a regular expression, can be repeated, and applies to every piece, including the held-out ones you should not read:

| Clutter | Pattern |
|---|---|
| Footnote marks like [12] | `--drop '\[\d+\]'` |
| Section numbers inside a paragraph | `--drop '(?<=\S )\d{1,2}\. (?=[A-Z])'` |
| A line that repeats | `--drop '^Subscribe to .*$'` |
| Everything after a heading | `--drop '(?s)^Related posts$.*'` |

Check the result in the corpus only. If a pattern might also remove real writing, fix the files by hand instead.

## Permission and privacy

Use public material, or material the user has the right to use. Do not get around logins or paywalls. If the corpus includes private messages, email or client work, tell the user that quotes will end up in the skill, and leave names and contact details out.

## Common problems

| Message | What to do |
|---|---|
| page has almost no text without JavaScript | Open it in a browser tool and save the text to a file |
| no captions | The video has none in that language. Try `--language`, or transcribe the audio |
| folder already exists | Delete the corpus and holdout you made, or choose a new `--out` folder. The script never overwrites a corpus |
| under 1,500 words | Ask for more, or continue and mark rules as tentative |
