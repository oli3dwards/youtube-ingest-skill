# youtube-ingest

A [Claude Code](https://claude.com/claude-code) skill that downloads a YouTube channel's transcripts
and turns them into a short note per video plus a digest of the most useful takeaways.

## Install

Copy this folder to your Claude Code skills directory so you have:

```
~/.claude/skills/youtube-ingest/SKILL.md
~/.claude/skills/youtube-ingest/scripts/yt_ingest.py
```

For example: `git clone https://github.com/oli3dwards/youtube-ingest-skill ~/.claude/skills/youtube-ingest`

You need Python 3. The skill installs `yt-dlp` and `youtube-transcript-api` on first run.

## Use

In Claude Code:

```
/youtube-ingest https://www.youtube.com/@channel what you care about
```

Anything after the link is your focus: it decides which videos are shortlisted and what each note
calls relevant.

## What it does

1. Lists every video on the channel.
2. For more than ~50 videos, proposes a shortlist and asks before downloading.
3. Downloads transcripts slowly in the background (resumable; stops cleanly if YouTube blocks).
4. Writes `notes/<video-id>.md` for each video and `notes/DIGEST.md` across them.

## Limits

- Spoken captions only: slides, code and demos shown on screen are not captured.
- Auto-captions garble names; uncertain ones are marked `(?)`.
- YouTube rate-limits transcript downloads, so expect about 100 videos a day. The script pauses
  between videos and stops after repeated blocks; rerun later to resume.

The script also runs on its own: `python scripts/yt_ingest.py --help`.

## Licence

MIT, see [LICENSE](LICENSE).
