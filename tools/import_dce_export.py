"""Convert DiscordChatExporter JSON exports into the transcript format used by sources/discord/archive.

Usage:
    python tools/import_dce_export.py <folder-with-DCE-json-files>

For every `*.json` export in the folder this writes `<channel name>.md` next to it and
collects all posted URLs into `links.tsv` (url, channel, thread, date, author).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

URL_RE = re.compile(r"https?://[^\s<>\")\]]+")


def safe_name(name: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", name).strip("._")
    return cleaned or "unnamed"


def main() -> None:
    folder = Path(sys.argv[1])
    links: set[tuple[str, str, str, str, str]] = set()
    for export in sorted(folder.glob("*.json")):
        data = json.loads(export.read_text(encoding="utf-8-sig"))
        channel = data.get("channel", {})
        name = channel.get("name") or export.stem
        lines = [f"# #{name}\n",
                 f"Eth R&D Discord, category: {channel.get('category') or 'n/a'}, channel id {channel.get('id', '?')}. "
                 f"Exported with DiscordChatExporter at {data.get('exportedAt', '?')}.\n"]
        if channel.get("topic"):
            lines.append(f"Topic: {channel['topic']}\n")
        current_day = None
        for msg in sorted(data.get("messages", []), key=lambda m: m.get("timestamp", "")):
            stamp = msg.get("timestamp", "")
            day, clock = stamp[:10], stamp[11:16]
            if day != current_day:
                lines.append(f"\n### {day}\n")
                current_day = day
            author = msg.get("author", {})
            who = author.get("nickname") or author.get("name") or "?"
            parts = [(msg.get("content") or "").strip()]
            for embed in msg.get("embeds") or []:
                title = " - ".join(x for x in (embed.get("title"), embed.get("url")) if x)
                if title:
                    parts.append(f"[embed: {title}]")
            for attachment in msg.get("attachments") or []:
                parts.append(f"[attachment: {attachment.get('fileName', 'file')} {attachment.get('url', '')}]".rstrip())
            reactions = " ".join(f"{r.get('emoji', {}).get('name', '?')}x{r.get('count', 1)}" for r in msg.get("reactions") or [])
            if reactions:
                parts.append(f"[reactions: {reactions}]")
            content = "\n".join(p for p in parts if p)
            if not content:
                continue
            reply = " (reply)" if msg.get("reference") else ""
            lines.append(f"**{who}** {clock}{reply}\n{content}\n")
            for url in URL_RE.findall(content):
                links.add((url.rstrip(".,;:!?*`'"), name, "", day, who))
        out = folder / f"{safe_name(name)}.md"
        out.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"{export.name}: {len(data.get('messages', []))} messages -> {out.name}")
    if links:
        with (folder / "links.tsv").open("w", encoding="utf-8") as fh:
            fh.write("url\tchannel\tthread\tdate\tauthor\n")
            for row in sorted(links, key=lambda r: (r[3], r[1])):
                fh.write("\t".join(row) + "\n")
        print(f"links: {len(links)}")


if __name__ == "__main__":
    main()
