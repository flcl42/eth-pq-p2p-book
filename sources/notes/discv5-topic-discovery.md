# discv5 in full, and topic discovery (TopDisc)

## 1. Scope

This note supports book Chapter 46 (`book/46-discv5-and-topic-discovery.md`). It covers:

- discv5 v5.1 as merged: records, distances, tables, packet layout, masking, the handshake, sessions, messages,
  lookups, security properties, and the v5.2 draft (PR #227) and NAT text (PR #231);
- topic discovery (TopDisc) as merged by PR #270 (15 June 2026) and PR #272 (19 August 2026);
- the open draft PR #338 (13 December 2026), which rewrites TopDisc, and the other open pull requests and issues
  that touch discv5;
- the code we read: upstream go-ethereum at commit `6fe8b63` and the two datahop research forks.

Research dates: 2026-12-13 and 2026-12-14. The book describes the state of 14 December 2026. Copies are in
`sources/raw/discv5-topic-discovery/`; each file starts with `Source:`, `URL:` and `Fetched:` lines. The experiment in
`experiments/discv5/` produced every number that the chapter labels as the experiment's or the model's; its output is
in `experiments/discv5/results/`.

The three layers are kept apart, here and in the chapter:

1. **Merged specification**: ethereum/network-specs (formerly ethereum/devp2p) at commit `9a2eb4d`, 11 December 2026,
   read through `sources/_clones/devp2p` (fetched without moving HEAD; HEAD is still `277ceb3`).
2. **Open pull requests**: proposals, with author, date and review state. Their text is never the specification.
3. **Implementations**: only code we read.

## 2. Raw files

| File | Content | Layer |
|---|---|---|
| `network-specs_discv5-wire_9a2eb4d.txt` | discv5-wire.md, whole file | merged |
| `network-specs_discv5-theory_part-a_9a2eb4d.txt` | discv5-theory.md lines 1-300 (discv5) | merged |
| `network-specs_discv5-theory_topdisc_9a2eb4d.txt` | discv5-theory.md lines 301-end (TopDisc) | merged |
| `network-specs_discv5-rationale_9a2eb4d.txt` | rationale: goals, security goals, UDP, Kademlia, Sybil, encryption, amplification, TopDisc | merged |
| `network-specs_admission-parameter-rationale_9a2eb4d.txt` | the parameter study of PR #272, whole file | merged |
| `network-specs_discv5-wire-test-vectors_9a2eb4d.txt` | the wire test vectors, whole file | merged |
| `network-specs_enr-entries-ng_9a2eb4d.txt` | the entry file `enr-entries/ng.md`, which defines the key `topic-discovery`; the theory calls the key `ng` | merged |
| `network-specs_enr_9a2eb4d.txt` | ENR structure, v4 scheme, test record | merged |
| `devp2p_discv5-2019-design_0dfc043.txt` | the 2019 topic design (queues, tickets, radius) | historic |
| `network-specs_commits.txt` | commits 7954ca9 (#271), b4d1074 (#278), f64ab67 (move), 66f772a, 9a2eb4d | merged |
| `network-specs_prs-and-issues.txt` | metadata, bodies, reviews and comments of #227, #231, #270, #272, #279, #285, #294, #297, #312, #313, #320, #330, #331, #335, #337, #338 | PRs |
| `pr338_discv5-theory_topdisc.txt`, `pr338_discv5-wire_topdisc.txt`, `pr338_discv5-rationale_topdisc.txt`, `pr338_enr-entries-td.txt`, `pr338_discv5-wire-test-vectors_topdisc.txt` | PR #338 head | open PR |
| `pr227_v5.2-wire.txt`, `pr227_v5.2-theory.txt` | v5.2 draft head | open PR |
| `disc-ng_eurosp2024_excerpts.txt` | DISC-NG paper excerpts | research |
| `datahop-forks_topdisc_excerpts.txt` | constants and functions of the two forks | implementation |
| `go-ethereum_discv5_6fe8b63.txt` | v5wire, v5_udp, table, iptrack excerpts | implementation |
| `erigon_v5disc-flag.txt` | Erigon's `--v5disc` documentation line | implementation docs |

## 3. Every URL cited in Chapter 46

Specifications:

- https://github.com/ethereum/network-specs
- https://github.com/ethereum/network-specs/blob/master/discovery/discv5/discv5-wire.md
- https://github.com/ethereum/network-specs/blob/master/discovery/discv5/discv5-theory.md
- https://github.com/ethereum/network-specs/blob/master/discovery/discv5/discv5-rationale.md
- https://github.com/ethereum/network-specs/blob/master/discovery/discv5/discv5-wire-test-vectors.md
- https://github.com/ethereum/network-specs/blob/master/discovery/discv5/admission_parameter_rationale.md
- https://github.com/ethereum/network-specs/blob/master/discovery/enr.md
- https://www.rfc-editor.org/rfc/rfc5869 (HKDF; also copied for Chapter 45 in `sources/raw/hash-functions/`)

Pull requests and issues (all read with the GitHub CLI, read-only):

- https://github.com/ethereum/network-specs/pull/157 (v5.1, merged 2020-10-07)
- https://github.com/ethereum/network-specs/pull/227 (v5.2 draft, fjl, open)
- https://github.com/ethereum/network-specs/pull/231 (NAT text, emhane, open)
- https://github.com/ethereum/network-specs/pull/270 (TopDisc, srene, merged 2026-06-15)
- https://github.com/ethereum/network-specs/pull/271 (HKDF-Extract order, pavvan, merged 2026-06-08)
- https://github.com/ethereum/network-specs/pull/272 (admission rationale, oascigil, merged 2026-08-19)
- https://github.com/ethereum/network-specs/pull/278 (re-send WHOAREYOU, Akihito Nakano, merged 2026-08-17)
- https://github.com/ethereum/network-specs/issues/279 (registration source check, fjl, open issue)
- https://github.com/ethereum/network-specs/pull/285 (fselmo, open)
- https://github.com/ethereum/network-specs/issues/294 (post-quantum ENR and discv5, fjl, open issue)
- https://github.com/ethereum/network-specs/pull/297 (distance 0, tcoratger, merged 2026-12-11)
- https://github.com/ethereum/network-specs/pull/312 (tcoratger, open)
- https://github.com/ethereum/network-specs/pull/313 (tcoratger, open)
- https://github.com/ethereum/network-specs/pull/320 (big-endian integers, tcoratger, merged 2026-12-11)
- https://github.com/ethereum/network-specs/pull/330 (tcoratger, closed without merging 2026-12-11)
- https://github.com/ethereum/network-specs/pull/331 (tcoratger, closed without merging 2026-12-11)
- https://github.com/ethereum/network-specs/pull/335 (rorupuntou, open)
- https://github.com/ethereum/network-specs/pull/337 (rorupuntou, open)
- https://github.com/ethereum/network-specs/pull/338 (srene, open draft, review required)

Research:

- https://doi.org/10.1109/EuroSP60621.2024.00019 (DISC-NG, IEEE EuroS&P 2024)
- https://ieeexplore.ieee.org/document/10629017 (IEEE page, as cited in PR #338)
- https://eprints.lancs.ac.uk/218598/3/main.pdf (accepted version, read)
- https://eprints.lancs.ac.uk/id/eprint/218598 (landing page)
- https://github.com/datahop/topdisc-sim and https://github.com/datahop/topdisc-testbed (cited by PR #338's
  rationale; figures taken from the PR text). Anchors cited in PR #338:
  - https://github.com/datahop/topdisc-sim/blob/main/docs/adaptive-search-parameters.md#32-yield-floor
  - https://github.com/datahop/topdisc-sim/blob/main/docs/security.md#one-topic-eclipse-rate-against-the-sybil-population-pre-mixer
  - https://github.com/datahop/topdisc-sim/blob/main/docs/security.md#what-the-reply-cap-costs-pre-mixer
  - https://github.com/datahop/topdisc-sim/blob/main/docs/security.md#ip-limits-per-search
  - https://github.com/datahop/topdisc-sim/blob/main/docs/capacity.md#results
  - https://github.com/datahop/topdisc-sim/blob/main/docs/registration-table.md#k_register
  - https://github.com/datahop/topdisc-testbed/blob/main/docs/churn-analysis.md#8-what-topdisc-takes-from-it
  - https://github.com/datahop/topdisc-testbed/blob/main/docs/final-report/README.md#dead-nodes-in-search-results
  - https://github.com/datahop/topdisc-testbed/blob/main/docs/aws-25k-ghosts-2026-10-25.md
- https://github.com/ethereum/discv4-dns-lists/blob/master/all.json (honest IP set of the merged parameter study)

Implementations:

- https://github.com/ethereum/go-ethereum (commit `6fe8b63`, 27 November 2026, from `sources/_clones/go-ethereum`)
- https://github.com/datahop/go-ethereum (branch `topdisc`, package `p2p/discover/topicindex`; pushed 2026-12-01)
- https://github.com/datahop/discv5 (branch `topdisc`, `src/topic/params.rs`; pushed 2026-12-01)
- https://github.com/sigp/discv5 (upstream; topic code removed in May 2023)
- https://github.com/erigontech/erigon (documentation line on `--v5disc`)

## 4. Timeline

| Date | Event | Source |
|---|---|---|
| 2019 | topic queues, tickets and radius estimation in the theory text (`0dfc043`) | devp2p_discv5-2019-design |
| 2020-10-07 | v5.1 merged (PR #157); topic text marked as not final | sources/notes/discord-discovery-sync.md |
| 2023-03-31 | v5.2 draft opened (PR #227, fjl); topic text removed (`3269915`) | prs-and-issues |
| 2024 | DISC-NG at IEEE EuroS&P | disc-ng excerpts |
| 2026-06-08 | PR #271 merged: `HKDF-Extract(challenge-data, secret)` | commits |
| 2026-06-15 | PR #270 merged: TopDisc in theory, wire, rationale; entry file `ng.md` | prs-and-issues |
| 2026-08-17 | PR #278 merged: re-send the pending WHOAREYOU | commits |
| 2026-08-19 | PR #272 merged: admission-control parameter rationale | prs-and-issues |
| 2026-12-04 | `f64ab67` moves discv5 to `discovery/discv5/` | commits |
| 2026-12-11 | PRs #297 and #320 merged; #330 and #331 closed without merging | prs-and-issues |
| 2026-12-12 | PRs #335 and #337 opened (rorupuntou) | prs-and-issues |
| 2026-12-13 | PR #338 opened as a draft (srene) | prs-and-issues |

## 5. Facts used by the chapter, with their layer

Merged (9a2eb4d):

- Packet sizes 63 to 1,280 bytes; masking key = first 16 bytes of the recipient's node ID; AES-128-CTR masking with
  the masking IV; AES-128-GCM with 12-byte nonce and 16-byte tag; associated data = IV and unmasked header.
- KDF: `prk = HKDF-Extract(salt = challenge-data, ikm = secret)`; info = "discovery v5 key agreement" || id-A || id-B.
  The theory text still writes `id-sig-input` in one place (line 148 of the theory) and `id-signature-input` elsewhere.
- TopDisc: E = 900 s, C = 1,000, Pocc = 10, G = 10^-7, K_register = 5 (merged), `δ` left as "TBD"; the theory names the ENR
  key `ng`, while the entry file `ng.md` defines the key `topic-discovery`. Ticket encoding and `H` are not defined; the wire and theory
  texts refer to each other for it.
- The parameter study: honest IPs from `all.json`; FIFO baseline honest-only (0.75 h against 4.5 h p95 for the popular
  topic); occupancy-only admission gives the attacker about 80 %; the IP score "mainly captures coarse prefix
  concentration"; Q2 and Q5 figures as quoted in Section 46.22.2.

Open PRs (proposals):

- #338: `td` ENR entry; service ID = SHA-256 of a UTF-8 string; base = 0.1 E; δ = 5 s, ε = 10 s; K_register = 10;
  adaptive search; mixing; REGTOPIC fields reordered to `[req-id, topic, ticket, ENR, topic-distances]`; the
  registrar checks the ENR's IP against the packet source but not the port (overlaps #335, which also checks the port).
- #227: session message packet (flag 3), version 0x0002, NAT relay with RELAYINIT/RELAYMSG, ENR entry `d5`; message
  types 0x07 and 0x08 collide with TopDisc's REGTOPIC and REGCONFIRMATION.
- #231: fjl comment of 2023-04-25 asks for "the rules for NAT traversal initiator, relay, and recipient".
- #294: MysticRyuujin's comment of 2026-12-09 reports whole-message drops of NODES in geth, sigp, ChainSafe and
  bootnodoor and per-record drops only in Nethermind.

Implementations:

- go-ethereum 6fe8b63: session cache 1,024 entries; handshake timeout 1 s; iptrack 10 statements, 5 min window;
  NODES packed to 1,000 bytes of records; at most 5 NODES packets; `verifyResponseNode` skips single bad records
  (relay address, netrestrict, port <= 1024, distance, duplicate); a record over 300 bytes or malformed RLP fails the
  whole message.
- datahop/go-ethereum `topdisc`: ENRKey "td"; occupancyExp 10; waitTimeSafety 1e-7; maxWaitTime 24 h; HMAC ticket
  key lifetime 6 h.
- datahop/discv5 `topdisc`: `params.rs` with PR #338's values, plus `SEARCH_FILTER_LIMIT = 50_000`.
- No REGTOPIC or TopDisc code in our clones of Nethermind, Besu, Erigon, Reth or upstream go-ethereum.

## 6. Not found or uncertain

- Who reviewed PR #270: GitHub shows "review required"; the merge followed commits by Felix Lange. We did not find a
  recorded approval.
- The code behind Erigon's `--v5disc` flag was not read.
- The 2016 geth topic PRs (#3232, #3248 by zsfelfoldi) are cited from their titles; their code was not read.
- The datahop simulation and testbed figures come from PR #338's rationale; the repositories were not read in full.
- The value of `δ` in the merged text is not defined.
