---
name: youtube-ingest
description: Download a YouTube channel's (or video list's) transcripts and turn them into per-video notes plus a digest.
disable-model-invocation: true
argument-hint: <channel-or-playlist-url> [what you care about]
---

Ingest the YouTube channel in `$ARGUMENTS`: transcripts in, **notes** and a **digest** out. The first
argument is the URL; anything after it is the user's focus (the topics they care about), which
shapes the shortlist and every note's "Relevance" line.

Transcripts are the spoken captions only. Slides, code and demos shown on screen are not captured,
and auto-captions garble names and jargon: mark any uncertain name or term with `(?)` rather than
guessing.

The script is `scripts/yt_ingest.py` beside this file (run it with `--help` for options). Work in
`./youtube/<channel-handle>/` unless the user names another folder.

## 1. Tools

Run `python -m pip install --user yt-dlp youtube-transcript-api`. Done when both import.

## 2. List the channel

`python <skill-dir>/scripts/yt_ingest.py list <url> ./youtube/<handle>`. Done when `videos.tsv`
exists; tell the user the video count.

## 3. Agree the scope

Downloading is slow on purpose (20–30 s per video, a 10-minute pause every 25) because YouTube blocks
IPs that pull transcripts fast: ~100 videos a day is realistic.
- Up to ~50 videos: fetch them all.
- More: propose a **shortlist** — titles matching the user's focus, or the newest N — write the chosen
  ids to `./youtube/<handle>/shortlist.txt`, and confirm with the user before fetching.

Done when the user has agreed the list.

## 4. Fetch

Run `fetch` in the background (it takes hours), e.g.
`python <skill-dir>/scripts/yt_ingest.py fetch ./youtube/<handle> --ids ./youtube/<handle>/shortlist.txt`.
It resumes where it left off when rerun. If it prints `STOPPED`, YouTube has blocked the IP: tell the
user, wait a few hours, then rerun. Never work around a block with proxies or the user's logged-in
browser cookies; that risks their Google account. Done when the run ends; report how many transcripts
landed and how many videos had none.

## 5. Notes

For every `transcripts/<id>.json`, write `notes/<id>.md`:
- title, speaker, `https://www.youtube.com/watch?v=<id>`
- 3–6 key claims, keeping concrete numbers and named techniques
- evidence: measured result, demo, or anecdote / product pitch
- relevance to the user's focus, one line (or "low")

Read each transcript in full. Over ~10 transcripts, split the reading across parallel subagents in
batches of about 10, each told the user's focus and the note format above. Done when every
transcript has a note.

## 6. Digest

Write `notes/DIGEST.md`: recurring themes across videos; the ideas worth adopting for the user's
focus, each tied to the video(s) it came from; where videos contradict each other; which are mostly
product pitches. Spot-check the three most important numbers in the digest against the transcript
text before stating them. Done when the digest exists and every claim in it names its source video.

Report to the user in plain English: the 5–7 most useful takeaways with their source videos, plus
the folder path.
