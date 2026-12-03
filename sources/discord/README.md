# Discord sources

## What is already here

`archive/` holds readable transcripts of the **whole public Eth R&D Discord archive**
([ethereum/eth-rnd-archive](https://github.com/ethereum/eth-rnd-archive)): 165 channels and threads,
299,409 messages, from 2019-07-02 to **2026-10-09** (the last day the public archive contains).

- `archive/INDEX.md` - every channel with its date range and message count.
- `archive/<channel>.md` - the transcript; big channels are split by year (`archive/<channel>/<year>.md`).
- `archive/links.tsv` - all 35,652 distinct URLs that were posted, with channel, thread, date and author.

The transcripts were produced with `tools/export_discord_archive.py` (it reads the JSON straight from the git objects,
because the archive repository cannot be checked out on Windows: some thread names are not valid NTFS paths).
To refresh after the public archive is updated:

```powershell
git -C sources/_clones/eth-rnd-archive pull --depth 1
python tools/export_discord_archive.py sources/_clones/eth-rnd-archive sources/discord/archive
```

The channels that matter most for this book: `post-quantum`, `networking`, `el-networking`, `libp2p`, `discv5-focus`,
`sparse-blobpool`, `cell-level-deltas`, `data-availability-sampling`, `shorter-slot-times`, `8198-quick-slots`,
`8411-fast-payloads`, `sync`, `snap-sync`, `consensus-dev`, `pos-consensus`, `epbs`, `inclusion-lists`.

## What is missing: the channel named in the original task

`https://discord.com/channels/595666850260713488/1569690422010191873`

- `595666850260713488` is the Eth R&D server.
- `1569690422010191873` is a channel (or thread) that was **created on 2026-11-10 12:29 UTC**. This date is encoded in the
  ID itself (Discord IDs are "snowflakes": the top bits are a millisecond timestamp).
- The public archive stops at 2026-10-09, so this channel is not in it. Reading it needs a logged-in Discord account
  that is a member of the server. No such credential was available when the book was written.

### Option A - DiscordChatExporter, about five minutes (recommended)

[DiscordChatExporter](https://github.com/Tyrrrz/DiscordChatExporter) (open source, version 2.48 at the time of writing)
exports a channel to JSON, text or HTML.

> Caution, quoted from the tool's own documentation: automating a user account is against Discord's terms of service and
> "may result in account termination. Use at your own risk." A single read-only export of one channel is a common use,
> but the decision is yours. Never share the token: it gives full access to the account. Changing your password resets it.

1. Download `DiscordChatExporter.Cli.win-x64.zip` from the
   [latest release](https://github.com/Tyrrrz/DiscordChatExporter/releases/latest) and unzip it, for example to
   `C:\Tools\dce`. (It needs the .NET runtime.)
2. Get your user token. Open <https://discord.com/app> in Chrome or Edge and log in. Press `Ctrl+Shift+I`, open the
   **Network** tab, press `F5`, type `messages` in the filter box, click the `messages` request, and in **Headers** find
   the request header `authorization`. Copy its value. (Other ways are described in the tool's
   [Token-and-IDs guide](https://github.com/Tyrrrz/DiscordChatExporter/blob/master/.docs/Token-and-IDs.md).)
3. Export the channel as JSON into this repository (PowerShell; `<repository>` is the path of your clone):

   ```powershell
   $env:DISCORD_TOKEN = "<paste the token here>"
   cd C:\Tools\dce
   .\DiscordChatExporter.Cli.exe export -c 1569690422010191873 -f Json `
       -o "<repository>\sources\discord\target\%C.json"
   ```

   The tool reads the token from the `DISCORD_TOKEN` environment variable, so it does not appear on the command line.
4. If the channel has threads, or is a forum channel (then step 3 fails with a message about forum channels), list the
   threads and export each one by its ID in the same way:

   ```powershell
   .\DiscordChatExporter.Cli.exe channels -g 595666850260713488 --include-threads all | Select-String -Context 0,40 "1569690422010191873"
   .\DiscordChatExporter.Cli.exe export -c <thread id> -f Json `
       -o "<repository>\sources\discord\target\%C.json"
   ```

5. Optional: add `--media` to download attached images and files (slides and diagrams are often posted as attachments).
6. Convert the export to the same transcript format as the archive:

   ```powershell
   cd <repository>
   python tools/import_dce_export.py sources/discord/target
   ```

   This writes `sources/discord/target/<channel>.md` and appends the links to `sources/discord/target/links.tsv`.
7. Clear the token from the shell: `Remove-Item Env:DISCORD_TOKEN`.

Chapters 28, 31 and 42 are the ones to update from the channel once it is in.

### Option B - the graphical version

Download `DiscordChatExporter.win-x64.zip` instead, start `DiscordChatExporter.exe`, paste the token, pick the server
"Eth R&D", pick the channel, choose format **JSON**, and save into `sources\discord\target\`. Then run step 6.

### Option C - no token at all

- Wait for the public archive to catch up (its README says it is updated weekly; the last update is from 2026-10-09)
  and re-run the two refresh commands above. A channel created on 2026-11-10 appears only after the archive resumes.
- Or copy by hand: open the channel in the Discord web client, scroll to the first message, select all, copy, and paste
  into `sources/discord/target/channel.txt`. For a channel that is about one week old this is practical. Links survive
  as plain text; attachments do not.
