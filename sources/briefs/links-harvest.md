# Brief: index of forum posts and repositories

Build a complete, annotated **index of forum posts and repositories** about Ethereum networking and the post-quantum
transition, for the bibliography of the book. You produce a link index rather than topic notes, so the "notes file"
structure of `sources/RESEARCH_GUIDE.md` does not apply, but its tools, paths and rules do.

## Part A - forum posts

Use the Discourse JSON APIs with curl. Be polite: pause about one second between requests; on HTTP 429 wait and retry.

- ethresear.ch: list every topic in the Networking category (`https://ethresear.ch/c/networking/27.json?page=N`,
  increase N until empty; confirm the category id from `https://ethresear.ch/categories.json`), and run searches
  (`https://ethresear.ch/search.json?q=<query>&page=N`) for: post-quantum, quantum, XMSS, hash-based signature, signature
  aggregation, lean consensus, beam chain, 3SF, single slot finality, gossipsub, libp2p, devp2p, RLPx, discv5,
  discovery, ethp2p, RLNC, erasure coding broadcast, block propagation, attestation aggregation, PeerDAS, DAS
  networking, blobpool, mempool, QUIC, eclipse, deanonymization validators, shorter slots, slot time, ePBS, FOCIL,
  decoupled consensus, PQ-Gasper, PQ-DC, Minimmit, set reconciliation, partial messages.
- ethereum-magicians.org: the same searches (`https://ethereum-magicians.org/search.json?q=...`) plus the discussion
  topics of networking EIPs.

For every relevant topic record: URL, title, author username, creation date, category, reply count, and a one-sentence
description taken from the topic's first post (fetch `https://ethresear.ch/raw/<id>` and read the opening paragraphs; do
not invent). Deduplicate.

## Part B - links from the Eth R&D Discord

`sources/discord/archive/links.tsv` (tab-separated: url, channel, thread, date, author) lists every URL posted in the
archive. Filter it to the channels: post-quantum, networking, el-networking, libp2p, discv5-focus, sparse-blobpool,
cell-level-deltas, data-availability-sampling, shorter-slot-times, 8198-quick-slots, 8411-fast-payloads, sync,
snap-sync, accessible-gossip, portal-network, history-expiry, light-clients, peerdas-testing, plus any URL from any
channel whose text contains ethp2p, leanSpec, leanEthereum, pq-devnet, post-quantum, gossipsub, libp2p, devp2p or
discv5. Classify each distinct URL (forum post, GitHub repository, GitHub PR/issue, spec file, HackMD/notes, paper,
blog, video/call, tweet, other) and count how many times it was posted and its first date.

## Part C - repositories

From Part B and from GitHub searches (`gh search repos`), list the repositories that matter: specs (consensus-specs,
execution-apis, devp2p, EIPs, libp2p/specs, leanSpec and other leanEthereum repos, ethp2p/ethp2p), execution and
consensus clients, lean clients, networking libraries (go-libp2p, rust-libp2p, nim-libp2p, js-libp2p, dotnet-libp2p,
zig-libp2p, discv5 implementations, QUIC libraries used), testing and simulation tools (Shadow, testground, hive,
kurtosis packages, lean-quickstart), crawlers and measurement (nebula, armiarma, xatu, ProbeLab reports). For each: URL,
one-line description (from the GitHub description), language, last push date.

## Output

Write `sources/links.md` with three parts:

1. forum posts grouped by theme (post-quantum cryptography and signatures; PQ consensus and lean; consensus protocol
   design; CL networking and gossipsub; data availability networking; EL networking, mempool and sync; discovery;
   privacy and attacks; slot timing; other), each group sorted by date;
2. repositories grouped by kind;
3. the most-posted Discord links per channel (top 40 per channel), with date and class.

Also write the machine-readable versions `sources/links-forums.tsv` and `sources/links-discord-classified.tsv`.

Final message: under 200 words - counts per part and anything you could not fetch.
