"""List a YouTube channel's videos and download their transcripts (spoken captions only).

  python yt_ingest.py list  <channel-url> <out-dir>
  python yt_ingest.py fetch <out-dir> [--ids FILE] [--match REGEX] [--latest N] [--delay MIN MAX]

`list` writes <out-dir>/videos.tsv (id, title, duration seconds, views), newest first.
`fetch` writes <out-dir>/transcripts/<id>.json ({id, title, text}); <id>.none marks a video with no
English transcript. It is resumable: rerun to continue. It pauses between videos and after every
batch, and stops after repeated blocks so it does not deepen a YouTube rate-limit.
Needs: pip install yt-dlp youtube-transcript-api
"""
import argparse, json, pathlib, random, re, sys, time


def cmd_list(url: str, out: pathlib.Path) -> None:
    import yt_dlp
    out.mkdir(parents=True, exist_ok=True)
    if "/videos" not in url and "/playlist" not in url and "watch?v=" not in url:
        url = url.rstrip("/") + "/videos"
    with yt_dlp.YoutubeDL({"extract_flat": True, "quiet": True, "skip_download": True}) as ydl:
        info = ydl.extract_info(url, download=False)
    rows = []
    for e in info.get("entries") or []:
        if e and e.get("id"):
            title = (e.get("title") or "").replace("\t", " ").replace("\n", " ")
            rows.append(f"{e['id']}\t{title}\t{e.get('duration') or ''}\t{e.get('view_count') or ''}")
    (out / "videos.tsv").write_text("\n".join(rows) + "\n", encoding="utf-8")
    print(f"{len(rows)} videos -> {out / 'videos.tsv'}")


def cmd_fetch(out: pathlib.Path, ids_file, match, latest, delay) -> None:
    from youtube_transcript_api import YouTubeTranscriptApi
    rows = [l.split("\t") for l in (out / "videos.tsv").read_text(encoding="utf-8").splitlines() if l.strip()]
    rows = [r for r in rows if len(r) >= 2]
    if ids_file:
        wanted = [l.strip() for l in pathlib.Path(ids_file).read_text(encoding="utf-8").splitlines() if l.strip()]
        by_id = {r[0]: r for r in rows}
        rows = [by_id[w] for w in wanted if w in by_id]
    if match:
        rx = re.compile(match, re.I)
        rows = [r for r in rows if rx.search(r[1])]
    if latest:
        rows = rows[:latest]
    tdir = out / "transcripts"
    tdir.mkdir(exist_ok=True)
    api = YouTubeTranscriptApi()
    fetched = blocks = 0
    print(f"{len(rows)} videos selected", flush=True)
    for i, (vid, title, *_) in enumerate(rows):
        if (tdir / f"{vid}.json").exists() or (tdir / f"{vid}.none").exists():
            continue
        try:
            t = api.fetch(vid, languages=["en", "en-US", "en-GB"])
            text = " ".join(s.text for s in t.snippets)
            (tdir / f"{vid}.json").write_text(json.dumps({"id": vid, "title": title, "text": text}), encoding="utf-8")
            fetched += 1
            blocks = 0
            print(f"[{i + 1}/{len(rows)}] ok  {title[:70]}", flush=True)
            if fetched % 25 == 0:
                print("batch of 25 done; pausing 10 min", flush=True)
                time.sleep(600)
        except Exception as e:  # noqa: BLE001 - the library raises many types
            name = type(e).__name__
            if "Block" in name or "TooMany" in name or "429" in str(e):
                blocks += 1
                if blocks >= 3:
                    print("STOPPED: YouTube is blocking this IP. Wait a few hours, then rerun to resume.", flush=True)
                    break
                print(f"blocked ({name}); waiting {30 * blocks} min", flush=True)
                time.sleep(1800 * blocks)
                continue
            (tdir / f"{vid}.none").write_text(name, encoding="utf-8")
            print(f"[{i + 1}/{len(rows)}] none ({name}) {title[:60]}", flush=True)
        time.sleep(random.uniform(*delay))
    total = len(list(tdir.glob("*.json")))
    print(f"done: {fetched} new this run, {total} transcripts in {tdir}", flush=True)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    pl = sub.add_parser("list")
    pl.add_argument("url")
    pl.add_argument("out", type=pathlib.Path)
    pf = sub.add_parser("fetch")
    pf.add_argument("out", type=pathlib.Path)
    pf.add_argument("--ids", help="file of video ids, one per line, in the order to fetch")
    pf.add_argument("--match", help="only titles matching this regex (case-insensitive)")
    pf.add_argument("--latest", type=int, help="only the N newest (after other filters)")
    pf.add_argument("--delay", type=float, nargs=2, default=[20.0, 30.0], metavar=("MIN", "MAX"),
                    help="seconds between videos (default 20 30)")
    a = p.parse_args()
    if a.cmd == "list":
        cmd_list(a.url, a.out)
    else:
        cmd_fetch(a.out, a.ids, a.match, a.latest, tuple(a.delay))


if __name__ == "__main__":
    sys.exit(main())
