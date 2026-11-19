"""Turn the public Eth R&D Discord archive into readable Markdown transcripts.

Source: https://github.com/ethereum/eth-rnd-archive (one JSON file per channel per day).
The archive cannot be checked out on Windows (some thread names are invalid NTFS
paths), so this script reads the JSON blobs straight from the git object store.

Usage:
    python tools/export_discord_archive.py <path-to-eth-rnd-archive-clone> <output-dir>

Output:
    <output-dir>/<channel>.md            one transcript per channel (threads appended)
    <output-dir>/<channel>/<year>.md     for channels larger than SPLIT_BYTES
    <output-dir>/INDEX.md                channel list with date ranges and message counts
    <output-dir>/links.tsv               every URL posted: url, channel, thread, date, author
"""
from __future__ import annotations

import collections
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

SPLIT_BYTES = 1_500_000
URL_RE = re.compile(r"https?://[^\s<>\")\]]+")
DAY_RE = re.compile(r"^(?P<chan>[^/]+)/(?:_threads/(?P<thread>.+)/)?(?P<day>\d{4}-\d{2}-\d{2})\.json$")


def safe_name(name: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", name).strip("._")
    return cleaned or "unnamed"


def list_blobs(repo: Path) -> list[tuple[str, str]]:
    out = subprocess.run(
        ["git", "-c", "core.quotepath=off", "ls-tree", "-r", "HEAD"],
        cwd=repo, capture_output=True, check=True,
    ).stdout.decode("utf-8", "replace")
    blobs = []
    for line in out.splitlines():
        meta, path = line.split("\t", 1)
        if path.endswith(".json"):
            blobs.append((meta.split()[2], path))
    return blobs


def read_blobs(repo: Path, shas: list[str]) -> dict[str, bytes]:
    # Feed the ids from a file: writing them through a pipe while git is already
    # answering on stdout would deadlock once both pipe buffers fill up.
    with tempfile.TemporaryFile() as ids:
        ids.write(("\n".join(shas) + "\n").encode())
        ids.seek(0)
        proc = subprocess.Popen(["git", "cat-file", "--batch"], cwd=repo, stdin=ids, stdout=subprocess.PIPE)
    assert proc.stdout
    data: dict[str, bytes] = {}
    for sha in shas:
        header = proc.stdout.readline().split()
        size = int(header[2])
        data[sha] = proc.stdout.read(size)
        proc.stdout.read(1)
    proc.wait()
    return data


def render(messages: list[dict]) -> str:
    lines: list[str] = []
    current_day = None
    for msg in messages:
        stamp = msg.get("created_at", "")
        day, clock = stamp[:10], stamp[11:16]
        if day != current_day:
            lines.append(f"\n### {day}\n")
            current_day = day
        content = (msg.get("content") or "").strip()
        files = [a.get("origin_name") or "file" for a in msg.get("attachments") or msg.get("attachements") or []]
        if files:
            content = (content + "\n" if content else "") + "".join(f"[attachment: {f}]\n" for f in files).rstrip()
        if not content:
            continue
        lines.append(f"**{msg.get('author', '?')}** {clock}\n{content}\n")
    return "\n".join(lines)


def main() -> None:
    repo, out_dir = Path(sys.argv[1]), Path(sys.argv[2])
    out_dir.mkdir(parents=True, exist_ok=True)
    blobs = list_blobs(repo)
    contents = read_blobs(repo, [sha for sha, _ in blobs])

    channels: dict[str, dict[str, list[dict]]] = collections.defaultdict(lambda: collections.defaultdict(list))
    for sha, path in blobs:
        m = DAY_RE.match(path)
        if not m:
            continue
        try:
            day_messages = json.loads(contents[sha].decode("utf-8", "replace"))
        except json.JSONDecodeError:
            continue
        channels[m["chan"]][m["thread"] or ""].extend(day_messages)

    index_rows = []
    link_rows = []
    for chan in sorted(channels, key=str.lower):
        threads = channels[chan]
        for thread, msgs in threads.items():
            msgs.sort(key=lambda x: x.get("created_at", ""))
            for msg in msgs:
                for url in URL_RE.findall(msg.get("content") or ""):
                    link_rows.append((url.rstrip(".,;:!?*`'"), chan, thread, msg.get("created_at", "")[:10], msg.get("author", "")))

        all_msgs = [m for msgs in threads.values() for m in msgs]
        stamps = [m.get("created_at", "") for m in all_msgs if m.get("created_at")]
        category = next((m.get("category") for m in all_msgs if m.get("category")), "")
        name = safe_name(chan)

        def body(year: str | None) -> str:
            def pick(msgs: list[dict]) -> list[dict]:
                return msgs if year is None else [m for m in msgs if m.get("created_at", "").startswith(year)]
            parts = [f"# #{chan}" + (f" — {year}" if year else "") + "\n",
                     f"Eth R&D Discord, category: {category or 'n/a'}. Source: github.com/ethereum/eth-rnd-archive.\n"]
            main_msgs = pick(threads.get("", []))
            if main_msgs:
                parts.append(render(main_msgs))
            for thread in sorted(t for t in threads if t):
                thread_msgs = pick(threads[thread])
                if thread_msgs:
                    parts.append(f"\n## Thread: {thread}\n")
                    parts.append(render(thread_msgs))
            return "\n".join(parts) + "\n"

        full = body(None)
        if len(full.encode("utf-8")) <= SPLIT_BYTES:
            (out_dir / f"{name}.md").write_text(full, encoding="utf-8")
            where = f"{name}.md"
        else:
            (out_dir / name).mkdir(exist_ok=True)
            for year in sorted({s[:4] for s in stamps}):
                (out_dir / name / f"{year}.md").write_text(body(year), encoding="utf-8")
            where = f"{name}/<year>.md"
        index_rows.append((chan, category, min(stamps)[:10] if stamps else "", max(stamps)[:10] if stamps else "",
                           len(all_msgs), len([t for t in threads if t]), where))

    with (out_dir / "INDEX.md").open("w", encoding="utf-8") as fh:
        fh.write("# Eth R&D Discord archive — transcript index\n\n")
        fh.write("| Channel | Category | First | Last | Messages | Threads | File |\n|---|---|---|---|---:|---:|---|\n")
        for row in index_rows:
            fh.write("| " + " | ".join(str(c) for c in row) + " |\n")
    with (out_dir / "links.tsv").open("w", encoding="utf-8") as fh:
        fh.write("url\tchannel\tthread\tdate\tauthor\n")
        for row in sorted(set(link_rows), key=lambda r: (r[3], r[1])):
            fh.write("\t".join(row) + "\n")
    print(f"channels: {len(index_rows)}, messages: {sum(r[4] for r in index_rows)}, links: {len(set(link_rows))}")


if __name__ == "__main__":
    main()
