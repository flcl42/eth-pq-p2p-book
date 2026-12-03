# Appendix G. The Discord record

Much of Ethereum's protocol design is argued in chat before it reaches a forum post or a specification. This appendix
describes the chat record that this book used, what is missing from it, and how to add to it.

## G.1 What the book used

The Ethereum R&D Discord has a public archive: <https://github.com/ethereum/eth-rnd-archive>. It holds one JSON file
per channel per day. For this book the whole archive was converted into readable transcripts:

- location: `sources/discord/archive/`;
- content: 165 channels and threads, 299,409 messages, from 2 July 2019 to **9 October 2026**, the last day in the
  public archive when the research was done;
- `INDEX.md` lists every channel with its date range and message count;
- `links.tsv` lists every URL that was posted (35,652 distinct links), with channel, date and author;
- the script is `tools/export_discord_archive.py`. It reads the JSON directly from the git objects, because the
  archive cannot be checked out on Windows (some thread names are not valid file names).

Four research notes digest the channels that matter most for the book, with dates, the arguments made, and the
decisions reached: `sources/notes/discord-post-quantum.md`, `discord-cl-networking.md`, `discord-discovery-sync.md`
and `discord-el-networking-blobs-slots.md`.

## G.2 Which channel to read for which topic

Table G.1 - Channels of the archive by topic

| Topic | Channels (file names in `sources/discord/archive/`) | Chapters |
|---|---|---|
| Post-quantum consensus, lean devnets | `post-quantum` | 25-31, 41 |
| Consensus-layer networking since 2019 | `networking`, `libp2p`, `accessible-gossip` | 17-22 |
| Discovery | `discv5-focus` | 4, 8, 18 |
| Execution-layer networking | `el-networking`, `execution-dev` | 9-13 |
| Blob pool and cell dissemination | `sparse-blobpool`, `cell-level-deltas`, `data-availability-sampling`, `peerdas-testing` | 11, 23, 40 |
| Slot time | `shorter-slot-times`, `8198-quick-slots`, `8411-fast-payloads` | 16, 31 |
| Sync and history | `sync`, `snap-sync`, `history-expiry`, `portal-network`, `chain-history` | 12, 22 |
| Consensus design | `consensus-dev`, `pos-consensus`, `epbs`, `inclusion-lists` | 14-16, 31 |
| Cryptography | `cryptography` | 2, 26, 27 |
| Everything, by fork | `allcoredevs`, and the upgrade channels | 16, 41 |

Three things to know when you read these transcripts.

First, the archive has limits that its own README states: reactions are not captured, mentions appear as numeric
IDs, and threads may be incomplete.

Second, the `post-quantum` channel was for a long time a mirror of a Telegram group. Most of its messages were posted
by a bridge program, with the real author's name inside the text, and part of the conversation never reached
Discord. From January 2026 the daily coordination of the lean devnets moved to Telegram threads; the Discord channel
then carried mostly links to call summaries.

Third, a chat message is a weak source. People think aloud, change their minds and are sometimes wrong. This book
uses chat for two things only: to learn *why* a decision was made, in the words of the people who made it, and to
find the documents that record it. Where a fact rests on chat alone, the text says so.

## G.3 What is missing: the channel named in the task

The task that started this book named one channel:

`https://discord.com/channels/595666850260713488/1569690422010191873`

The first number is the Ethereum R&D server. The second is the channel. A Discord ID contains its own creation time
in its top bits, and this one decodes to **10 November 2026, 12:29 UTC**. That is the day on which the `pq` branch of
the consensus specifications (PQ-Gasper, Chapter 31) was started. The public archive ends a month earlier, so the
channel is not in the sources, and the book could not use it. Reading it needs a Discord account that is a member
of the server.

What the channel is likely to contain can be read from the public record of the same days: the two specification
branches, the proposal known as pqai27, the posts and calls quoted in Chapters 28 and 31. When the channel is added,
those two chapters and Chapter 43 are the first to revisit.

## G.4 How to add the channel

The full instructions are in `sources/discord/README.md`. In short:

1. Wait for the public archive to catch up, then refresh the transcripts:

   ```text
   git -C sources/_clones/eth-rnd-archive pull --depth 1
   python tools/export_discord_archive.py sources/_clones/eth-rnd-archive sources/discord/archive
   ```

2. Or export the channel yourself with the open-source tool DiscordChatExporter, in JSON format, into
   `sources/discord/target/`, and convert it with `python tools/import_dce_export.py sources/discord/target`. The
   README describes each step. It also repeats the tool's own warning: using a user token with such a tool is against
   Discord's terms of service, so the decision is yours. Never share the token.

3. Or, for a channel that is only days old, copy the text by hand from the Discord web client into a file in
   `sources/discord/target/`.

After that, the new transcript can be read like the others, and the links it contains appear in
`sources/discord/target/links.tsv`.
