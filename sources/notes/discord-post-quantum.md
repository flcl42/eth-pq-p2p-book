# Eth R&D Discord `#post-quantum` (2025-07-25 to 2026-09-30): Lean Ethereum PQ interop and devnets

## 1. Scope

A digest of the `#post-quantum` channel of the Eth R&D Discord (815 messages, 2025-07-25 to 2026-09-30), which served as the home of the PQ Interop breakout room (lean consensus clients, leanSpec, leanSig/leanMultisig) and the pq-devnet-0..5 series. It also covers PQ/lean passages in other channels, and the primary sources the channel links to (devnet plans, call minutes, HackMD reports, ethresear.ch posts, leanSpec networking code). The emphasis is on networking. Research done 2026-11-18.

**Caveat about the source.** Almost every message from August 2025 to mid-2026 was posted by `bridge-bot`, which mirrors a Telegram group into Discord. The real author is given in angle brackets (`<gr3999>`). Quoted replies show only their first paragraph, so the transcript repeats long quotes, and the Telegram side holds context that never reached Discord (corcoranwill, 2025-11-15: "the conversations in this channel originate from a Telegram channel so the messages you see here might not include all of the context"). From January 2026 most coordination moved to a Telegram supergroup with threads (`#devnet-1`, `#devnet-2`, `#devnet-3`, `#tooling`, `#leanVM`, `#onboarding`). After that the Discord channel mostly carried links to call summaries. For that reason the devnet history below also uses the ethereum/pm agenda issues (which hold the minutes of the previous call) and the auto-generated Forkcast call summaries.

**Handles and affiliations** (worked out from context and the linked sources):
- **gr3999 / g11tech**: Gajinder Singh, Zeam (blockblaz), Zig client. Wrote the STF, fork-choice and devnet-1 spec PRs, and lean-quickstart.
- **unnawut, KolbyML, KaydenML, shariqnaiyer, junsong_eth / syjn99, jih2nn**: Ream (ReamLabs), Rust client. KolbyML leads Ream.
- **salakhiev / kamilsa**: Kamil Salakhiev, Quadrivium, Qlean (C++). Author of BEAMSIM and the committee-aggregation spec. Left Quadrivium for the EF in March 2026.
- **turuslan**: Qlean.
- **ch4r10t33r**: Partha, Zeam/blockblaz (hash-zig, leanPoint, Ansible).
- **grapebaba**: Zeam.
- **tcoratger**: Thomas Coratger, EF, leanSpec maintainer and XMSS spec.
- **mo_0x2 / felipe (fselmo)**: EF, spec tooling.
- **Benewagner**: Benedikt Wagner, EF cryptographer, hash-sig/leanSig.
- **khovratovich**: Dmitry Khovratovich, EF cryptographer.
- **emile17**: leanVM/leanMultisig (Tom Wambsgans, "Emil(e)" in the minutes).
- **GottfriedHerold**: EF cryptographer.
- **justindrake**: EF.
- **ladislaus0x**: EF.
- **corcoranwill**: Will Corcoran, EF, PQ Interop facilitator.
- **barnabasbusa, pk910, parithoshj**: ethPandaOps.
- **katya_rz / sibkatya**: Katya Ryazantseva, leanMetrics, observability, devnet operations.
- **uink45**: Lantern (Pier Two, C client).
- **TomasGruner, tomaj2**: ethlambda (LambdaClass).
- **sauliusgr**: Grandine.
- **potuz / potuz0**: Prysm / Offchain Labs.
- **raulkr**: Raúl Kripalani, EF P2P.
- **RobertoSaltini**: consensus researcher.
- **_shemnon**: Danno Ferrin.
- **Klean_b / boma_naps / bomanaps**: Boma, contributor (benchmarks, readiness checklist).

## 2. Timeline

| Date | Event | Source |
|---|---|---|
| 2025-07-18 | PQ Interop call #1. Zeam and Ream present competing devnet proposals | `sources/raw/discord-post-quantum/leanEthereum-pm/meetings/meeting-01.md` |
| 2025-07-25 | `#post-quantum` channel created as "homebase" for the PQ-Interop breakout room. Calls on Wednesdays at 14:00 UTC | channel, corcoranwill |
| 2025-07-23 / 07-30 / 08-06 | Calls #2-#4 agree: static peers (no discv5), QUIC, gossipsub, full 3SF-mini rather than a trimmed version | meetings 02-04 |
| 2025-08-06 | leanSpec PR #5 (devnet-0 containers) opened | <https://github.com/leanEthereum/leanSpec/pull/5> |
| 2025-08-08 | Ream and Zeam both have 3SF-mini ported from Python | channel, unnawut |
| 2025-08-13 | leanSpec PR #8 (devnet-0 client specs in Markdown, including networking) | <https://github.com/leanEthereum/leanSpec/pull/8> (merged 2025-08-25) |
| 2025-08-13 | ethPandaOps genesis tooling PRs for pq-devnet-0 | channel, barnabasbusa |
| 2025-08-20 | XMSS spec scaffolding merged (PR #9). Max lifetime fixed at 2^32 | channel, tcoratger, Benewagner |
| 2025-08-22 | Milestones pq-devnet-0 (target 2025-09-10) and pq-devnet-1 (2025-10-06) created | channel, corcoranwill |
| 2025-08-27 | Dates agreed on the call: devnet0 specs 08-29, implementations 09-05, test vectors 09-12, interop 09-26, devnet1 discussion 10-03 | channel, unnawut |
| 2025-08-29 | Networking subspec scaffolding merged (PR #20). No discovery: ENRs come from `nodes.yaml` | channel |
| 2025-08-30 | Full XMSS (`key_gen`/`sign`/`verify`) in the Python spec (PR #24) | channel, tcoratger |
| 2025-09-05 | Devnet-0 STF and 3SF-mini merged (PR #15). Fork choice merged 2025-09-13 (PR #29) | gh |
| 2025-09-13 | leanSpec becomes Python-first for all new spec elements | channel, tcoratger |
| 2025-10-06 | pq-devnet-0 complete (Ream, Zeam, Qlean finalize with 3SF-mini) | pm README |
| 2025-10-07..09 | EF lean week in Cambridge (fast finality, rainbow staking) | channel, justindrake |
| 2025-10-24 | Devnet-0 write-up: "Most hurdles ... were around reconciling gossipsub parameter differences" | <https://hackmd.io/@reamlabs/ryYUl04Rle> |
| 2025-10-25 | leanSpec PR #67 merged: devnet-1 containers, block signatures as a naive list | gh |
| 2025-11-17 | hash-sig moved to `leanEthereum/leanSig` | channel, Benewagner |
| 2025-11-29..12-01 | Devnet-1 multi-client interop (Zeam, Ream, Qlean, Lantern) | pm #1840 minutes |
| 2025-12-04 | pq-devnet-2 plan merged (leanMultisig, 400 validators) | <https://github.com/leanEthereum/pm/pull/48> |
| 2025-12-09 | ethPandaOps provides 5 servers for long-running devnets | channel |
| 2025-12-17 | Qlean Shadow report: networks above 128 nodes are congested on devnet-1 | <https://hackmd.io/@kamilsa/rJl-K-WeQ-g> |
| 2025-12-25 | Req/resp wire incompatibility found (response status byte; BlocksByRoot list vs single block) | channel, turuslan |
| 2026-01-07 | Seven client teams give updates (ethlambda joins; Grandine announced 01-13) | channel |
| 2026-01-20 | pq-devnet-1 complete | pm README |
| 2026-01-21 | Devnet-2 live. Telegram consolidated into one supergroup | pm #1905 |
| 2026-01-28 | Devnet-2 interop achieved | pm #1922 |
| 2026-02-05 | Committee aggregation (aggregator role, subnets, 5 intervals of 800 ms) merged (leanSpec PR #282) | gh |
| 2026-02-25 | First PQ Interop summary on Forkcast (#28). Devnet-2 reaches 24 h or more of finality | Forkcast pqi/028 |
| 2026-02-27 | pq-devnet-2 complete | pm README |
| 2026-03-04 | Devnet-3 5-client interop (Zeam, Ream, Lantern, ethlambda, leanSpec) | Forkcast pqi/029 |
| 2026-03-16 | Separate attestation and proposal keys merged (PR #449, devnet-4) | gh |
| 2026-03-26 | pq-devnet-3 complete | pm README |
| 2026-03-28/29 | "Beast Mode" / "Fort Mode" events in Cannes | Forkcast pqi/033 |
| 2026-04-08 | "PQ features complete" for the spec. Focus moves to stabilization | Forkcast pqi/034 |
| 2026-04-15 | Lodestar achieves devnet-4 interop with Lantern and ethlambda across multiple subnets | Forkcast pqi/035 |
| 2026-04-22 | Agreed to use a single "Lean Fork" name instead of devnet versioning in the spec (later `lstar`) | Forkcast pqi/036 |
| 2026-05-20 | Devnet-5 spec merged (one proof per block). Spec freeze. discv5 removed from leanSpec | Forkcast pqi/040 |
| 2026-06-05 | ethresear.ch "Exploring the Design Space for a Post-Quantum Public Key Registry" | <https://ethresear.ch/t/25040> |
| 2026-06-10 | Devnet-4 multi-subnet interop abandoned. All teams move to devnet-5 | Forkcast pqi/043 |
| 2026-06-24 | Decision to raise the devnet-5 slot time above 4 s (value to be decided). Current leanSpec still says 4 s | Forkcast pqi/045; leanSpec `lstar/config.py` |
| 2026-07-01 | 6-client public devnet-5 (32 nodes, 12 h) | Forkcast pqi/046 |
| 2026-07-22 | ethlambda and Zeam interop over "ETH P2P" (ethp2p) as an extra transport | Forkcast pqi/048 |
| 2026-07-29 | Last summarized PQ Interop call (#49). SSZ spec moved to `ethereum/ssz-specs` | Forkcast pqi/049 |
| 2026-09-30 | ethlambda announces Ethereum mainnet (beacon) support | channel, tomaj2 |
| 2026-11-17/18 | (After the window) new "PQ-CL Breakout" series on the beacon-chain specs: 16 subnets/committees, 4 aggregators per committee | <https://github.com/ethereum/pm/issues/2310> |

### 2a. Month-by-month digest

**July 2025.** timbeiko and corcoranwill open the channel (2025-07-25). corcoranwill: "One of the motivations for adding this channel is to serve as a homebase for people contributing to the new PQ-Interop Breakout Room and devnet effort." Before the channel existed, calls #1-#2 (2025-07-18 and 07-23) set the shape of the effort:
- Zeam proposed 4 s slots, a "Many-Three-SF" (3SF-mini) variant, SSZ with Poseidon, and no aggregation at first.
- Ream proposed QUIC, no aggregation and no full consensus at first ("QUIC on IPv4—based on assumption Beacon clients moving to QUIC (68-70% support, TCP/Yamux deprecated soon)").
- Kamil argued for TCP as the pessimistic case ("QUIC is better than TCP ... but we should optimize for the most pessimistic case") and for 1,000 rather than 10,000 validators, because aggregation runs at about 1,000 sig/s.
- Call #2 agreed on static peers with no discv5.
- Kamil's first simulator results: aim for aggregation under 2 s, more than 50 Mbps of bandwidth, Grid topology faster than gossipsub 1.1, subnets of about 668 validators, 10 % of validators as aggregators (`meeting-01.md`, `meeting-02.md`).

**August 2025.** Specs and tooling bootstrap.
- *Containers.* unnawut's leanSpec PR #5: `VALIDATOR_REGISTRY_LIMIT: 4096` (same as zeam), `MAX_HISTORICAL_BLOCK_HASHES: 262144` "so it's enough for 12 days with 4s slot time", and the justifications dict becomes a List plus a Bitlist.
- *Gossip topics.* KaydenML (Ream) asked whether the first devnet supports only Block and Attestation topics. unnawut (08-08): "it's safe to start implementing Block and Attestation gossip topics but mindful the message may change."
- *Consensus for the devnet.* RobertoSaltini proposed measuring aggregation with "perfect consensus" (slot s maps to message m(s), no fork choice). His reasoning (08-11): "If we use a Gasper/3SF fork-choice, then high network latency or partitions could very well cause nodes to have different views of the chain, leading them to sign different messages for the same slot, which therefore cannot be aggregated." unnawut answered that call #1 had proposed exactly this, but "by the 2nd call we leaned towards incorporating a fork choice", because the stack would approximate a fork choice anyway. Call #5 (08-13) kept 3SF-mini with parent chaining (`meeting-05.md`).
- *Key storage.* A long thread on XMSS key size and storage (08-13/14). justindrake proposed storing the seed plus a "slice" of the Merkle tree. Benewagner listed four reasons not to do this for early devnets (complexity, not implemented in Rust, API unclear, recomputation policy unclear). Benewagner: secret-key data is "number of signatures * 2 * 31 bytes. That's about 2 GiB assuming one sig per slot and 4 second slots". boma_naps benchmarked 2^10 at 12 s and 71 KB, and 2^18 at about 1,800 s and 18 MB, with a 60-byte public key. barnabasbusa: "nobody on mainnet will run with 2^18 lifetime keys". ladislaus0x guessed 2^24-2^27 for production. tcoratger and Benewagner fixed `LOG_LIFETIME = 32` as the maximum; validators choose a shorter activation duration.
- *Signature encoding.* On 08-19/20 gr3999 asked whether signatures should be variable bytes (max 4k) or an SSZ container. ch4r10t33r and unnawut preferred a container with fixed bytes. Benewagner: "The tree is always of depth 32 as we have max lifetime 2^32 ... The path is also always the same size ... Keys and signatures with different activation times look the same to an outsider."
- *Leaf index.* On 08-21 the group discussed which leaf index to sign with. khovratovich: "keeping the last index for each validator can be quite expensive ... yes indeed the slot should be the index so that each validator can deduce the index to sign". gr3999 noted that proposals need a second key or index scheme ("attestation will be independently aggregated so will need to be independently signed"). This is the origin of the later two-key design (devnet-4/5).
- *Devnet-0 scope.* gr3999 (08-22): "there WILL be validator voting but without signatures". unnawut listed open networking items: "gossip/reqresp protocol ID structure", "ENR for ed25519", "naming block vs lean_block". He also said Markdown specs stay the source of truth for devnet0.
- *Peering.* On 08-29 unnawut asked whether `--bootnodes <enr1,...>` is enough. salakhiev: what about hundreds of addresses, load them from `nodes.yaml`. parithoshj: ethPandaOps normally starts a bootnode and collects ENRs afterwards. gr3999: "that might not just work here because we Zeam are not adding discovery ... would need a flat list to begin with, so would be good if we can pre generate the ENRs". salakhiev: "there won't be discovery mechanism for now, so we will be just adding nodes from nodes.yaml". Outcome: a client-independent "ENR from secret key + ip/port" generator (zeam issue #130).
- *Goal statement.* corcoranwill (08-29): "Eng goal: successfully launch a series of devnets focused on aggregating post-quantum multiSig signatures ... the first in a series of targeted, iterative devnets on the path to leanConsensus aka 'beacon chain 2.0'".
- *Spec process.* tcoratger merged the full XMSS spec, containers, proposer selection and the networking skeleton (08-30). He warned (08-31): "we do not recommend client teams to make their own implementation which could be risky from a security perspective." potuz0 complained that PRs were merged without review or a design document. tcoratger said this was deliberate fast-iteration mode.

**September 2025.**
- 09-05: STF merged. corcoranwill introduced per-devnet "one-pager" docs (pq-devnet-0.md, modelled on ePBS/Dencun devnet docs).
- 09-08: a rainbow-staking primitives PR (#36) was parked. justindrake: "my suggestion would be for PQ devnets to not worry too much about it".
- 09-09: Ream's leanView API (`/lean/v0/headers/{block_id}`, `/lean/v0/blocks/{block_id}`, `/lean/v0/node/version`).
- 09-11/13: tcoratger reported SSZ feature-complete, the STF in Python, then the fork choice in Python: "From now on we will switch towards full Python for each new spec element".
- 09-24: shariq started a leanMetrics list based on the beacon interop metrics.
- 09-30: devnet-0 metrics PR.

**October 2025.**
- *Tooling and clients.* Zeam's shell utility (later lean-quickstart) replaced Kurtosis for local interop (10-01). qlean-mini became the third devnet client. Zig HTTP problems broke image builds (10-03 to 10-09).
- *Block signature unification.* gr3999 proposed (10-09) "one unified aggregated signature for everything in a block". Re-including a vote whose only signature sits inside an aggregate in an orphaned block would then need proof recursion.
  - potuz0 (10-09): "In the current Forkchoice of FFG + LMD, not being able to do this would invalidate some of the assumptions about forkchoice. Clients rely on the hability of being able to take out attestations from every block in a reorged branch and reinsert them all in the canonical branch after a reorg."
  - Benewagner: "this sounds very complex to me, and error prone".
  - gr3999 (10-10): "I don't think we should try to have parity with BLS and that is the point of lean consensus, to fundamentally rethink this."
  - tcoratger (10-11): the VM supports Aggregate (fresh signatures) and Merge (proofs). "For now, we need a 6x performance improvement only for the simple Aggregate program to reach the 1000 signatures aggregated per second".
  - gr3999 (10-11): because of the one-time-signature limit, the proposer's vote is bundled into the block (PR #67), "so the signature VM needs to handle such proving from day 1 (devnet2 ...)".
- *Key and fork-choice facts.* Public key size: tcoratger (10-13): Merkle root of 8 field elements plus a parameter of 5 field elements, at 4 bytes each, gives 52 bytes. Fork choice: "LMD GHOST for now" (tcoratger, 10-14).
- *Small test lifetimes.* Interop testers asked for small-lifetime instantiations. Benewagner: keygen "O(activation_duration + Log Lifetime)", later "O(max{sqrt(Lifetime),activation_duration})".
- *zkVM compatibility.* KolbyML found hash-sig does not compile for RISC0 because of `getrandom` (10-17).
- *Devnet-0 wrap-up* (10-24): Ream, Zeam and Qlean done.
  - potuz0 asked about P2P. salakhiev: "there is no EL for now in the devnets" and "there is no discovery as well:) all ENR addresses are included into nodes.yaml which is used by all clients".
  - potuz0: "P2P is the biggest hurdle for a new implementation (is the main reason not to have a C++ CL client)".
  - salakhiev pointed to `qdrvm/leanp2p`.
  - raulkr: "For teams it was easiest to adopt something off the shelf vs start fresh at this stage. We want to start simple, with prearranged topologies instead of unstructured pubsub, and focus on the pipelining architecture itself to discover what base throughput we can achieve before starting to introduce P2P tradeoffs", and "In parallel there's the minp2p and ethp2p efforts, which are lean-specific, but that cross feeds into lean network choices".
  - The Telegram-versus-Discord argument started here (potuz0, frangio_, sky.cactus against Telegram; corcoranwill: Telegram began "out of an over abundance of caution ... we really don't want to be seen as a distraction to core devs").
- *Signature size* (10-29): unnawut asked whether signatures grow to about 4,000 bytes. Benewagner: undecided, "assume the current parameters for now". Two weeks later the minutes record "Signature size reduced from ~4000 to 3100 bytes" (pm #1794).
- *Gossip research* (10-29): salakhiev shared WFR-gossip results and the SOON post. Minutes: "Minor improvement with WFR Gossip vs standard in Beam simulator; not yet Grid-level" (pm #1794). The next week: "Added WFR-Gossip v2 → 42% faster attestation" (Qlean, pm #1796).

**November 2025.**
- 11-06: _shemnon asked about PQ outside consensus (EOAs, blob proofs, "p2p handshake"). gr3999: "we have been keeping those topics at bay but its now worthwhile to discuss them".
- 11-13: KolbyML found that finalization breaks with the Python `process_attestations()`. KaydenML reverted to the devnet-0 version and finality returned. unnawut traced it to an error in the Markdown-to-Python migration and fixed it in PR #160 (merged 11-18).
- 11-14/15: keystore format debate (YAML vs JSON). lean-quickstart runs one validator per node by default, with `count` per node in `validator-config.yaml`.
- 11-17: hash-sig moved to `leanEthereum/leanSig`.
- 11-21: lean-quickstart ready for devnet-1.
- 11-28: Katya runs the default lean-quickstart and gets a first multi-client dashboard.

**December 2025.**
- 12-01, unnawut: "since signature size is a concern should we also track network throughput as well?" salakhiev offered Shadow runs and noted "We do snappy compression for all messages (before gossip)". katya_rz: duplicates must be counted for throughput. The minutes add: measure average and maximum throughput per validator, and separate block throughput from attestation throughput, because "we're doing signature concatenation, our block size will be much bigger than expected" (pm #1828 comment).
- 12-03: pq-devnet-2 plan with 400 validators "from https://github.com/leanEthereum/leanMultisig ... almost 400-signatures aggregation".
- 12-05/09: long-running devnet servers (8 GB RAM, 4-8 cores; disk cut from 512 GB to 50 GB).
- 12-09: katya_rz found Lantern rejecting votes ("reason=unknown source root"). The gossip topic was still `/leanconsensus/devnet0/block/ssz_snappy` during devnet-1.
- 12-10: Benewagner on leanSig vs leanMultisig: leanMultisig "does not use tweaks, a different encoding, and maybe other sizes of hashes ... In the long run, we want to use the provably secure version (ie leanSig) potentially with another encoding so that leanVM can aggregate it".
- 12-15: Qlean out-of-memory crashes on the long-running devnet (no persistent storage).
- 12-17: Qlean's Shadow propagation report. 12-22: sync status check. salakhiev: "Syncing works for qlean<->qlean networks, but we couldn't verify it is compatibility with other clients yet".
- 12-25: turuslan's sync interop test found two wire mismatches (Section 3.5). grapebaba (12-26): "Reused beacon p2p spec".

**January 2026.**
- 01-07: call #21, "updates from SEVEN teams now" (corcoranwill).
- 01-09: Benewagner published ePrint 2026/016, a framework for "proving-friendly encodings for leanSig".
- 01-09: ethlambda first status report: connects to devnet peers and receives blocks.
- 01-13: Grandine announces a lean client.
- 01-21: Discord-versus-Telegram debate.
  - katya_rz wanted Discord for threads and user groups: "The more we delay moving to discord, the more painful it will be later when we merge with CL/EL".
  - KolbyML: "the main reason we want to be on the Ethereum R&D server is to not grow isolated in our own environment".
  - Outcome: a single Telegram supergroup with threads (corcoranwill).
  - .fjl (02-16): "Discord R&D server is the place!"
- Per the pm minutes: devnet-2 went live 01-21 and reached interop 01-28. Aggregator separation and 128-validator committees were planned for devnet-3.

**February-May 2026.**
- The channel itself is mostly Forkcast links posted by wolovim and dionysuzx.
- 02-15: a preprint claiming a quantum break was dismissed.
- 02-27: question on non-migrated EOAs.
- 04-08: TLS discussion. _shemnon: TLS 1.3 hybrid "x-wing style" EC plus ML-KEM key exchange; "PQC only matters durrng the handshake, AES (at 256 bits) is already quantum secure". potuz0: certificate authentication is still RSA/ECDSA. _shemnon: "consensus and blobs will be fairly short lived transitions (built in protocol deadlines), but the end user accounts will take forever to migrate".
- 04-09: _shemnon on PQ addresses: proposals keep "trimmed keccak hashes of the public key".
- The devnet history for these months comes from the call summaries (Section 2b).

**June-July 2026.** potuz0 opened the main design argument of the period (06-24 to 07-01):
- *Sizes.* emile17: an aggregate is about 256 KiB, "If you are fine waiting a bit (300ms) more in the final recursive aggregation, you can even get to 128 KiB". STARK size grows as O(log n · log log n). Aggregates over different messages (heads) can be merged. emile17 confirmed that 31K attestations split over 8 heads fit in one proof of about 256 KB.
- *potuz0's alternative design.* Every epoch, derive an ephemeral BLS key from the PQ secret, announce it with a PQ signature plus a ZK proof of correct derivation, and attest with BLS so "anyone can aggregate" and no dedicated aggregator role is needed. His reason (06-29): "my main concern is the new aggregator role. I dislike the fact that offchain forkchoice may have a different view than onchain forkchoice and therefore finality because of aggregators only including some attestations".
- *Objections.*
  - emile17: every validator would download about 1M × 128 KiB = 128 GiB of derivation proofs per epoch (about 10 GiB even with a 10 KiB "ziggy"-style STARK).
  - TomasGruner: use Goldfish with a "heartbeat committee" of about 256 validators, "2Kb x 256 = ~0.5Mb", and aggregate finality votes in the background.
  - tcoratger: aggregation is CPU-based, "the aggregator role just requires you to buy a laptop".
- *Status.* potuz0 (07-01) reported that Offchain Labs cryptographers claim "a PQ secure way of doing what I want without a ZK Snark and with less than 1Kb per message". Not resolved in the channel. A related earlier exchange in `#cryptography` (2026-05-03/04): justindrake, "I also think ephemeral keys may work as a temporary solution for the p2p layer", but for attestations they interfere with slashing, and "re-registration ... every few minutes would be expensive".

**August-September 2026.** The channel carries only PQ transaction-signature call links. tomaj2 (09-30) announced ethlambda support for Ethereum mainnet ("Performance is already at around 500ms per block"). Elsewhere (`#pos-consensus`, 2026-10-03) someone asked "What happened to lean consensus is it stalled?" with no answer in the archive.

### 2b. Devnet history

| Devnet | Dates | Goal | Clients | Spec pin and key changes | What broke |
|---|---|---|---|---|---|
| **pq-devnet-0** | target 2025-09-10; interop late Sep; complete **2025-10-06**; write-up 10-24 | Minimal consensus (modified 3SF-mini), no PQ signatures; new leanSpec framework; first interop; metrics | Ream (Rust), Zeam (Zig), Qlean (C++) | leanSpec `4b750f2`. QUIC, gossipsub v1.0, 4 s slots, local machines only. Topics `block`, `vote`. Req/resp `Status`, `BlocksByRoot`. Static `nodes.yaml` peers | "Most hurdles in getting the interop up were around reconciling gossipsub parameter differences between clients". No test vectors, so debugging meant comparing state dumps (ReamLabs write-up) |
| **pq-devnet-1** | spec target Nov 15; interop ~11-29..12-01; long-running late Dec to mid-Jan; complete **2026-01-20** | leanSig signing and verification; naive aggregation (concatenation); baseline metrics | Ream, Zeam, Qlean, Lantern, Lighthouse, Grandine (6 servers by the end); ethlambda joined later | leanSpec `050fa4a`, leanSig `f10dcbe`. 64 chains, chain length 8, max lifetime 2^32, activation 2^18. 5 validators (1 per client). Pre-generated keys. PR #67: block signatures as a list; proposer vote bundled in the block | Unstable finality (losing 2 of 4 clients means below 2/3). Hash-sig to leanSig and SSZ bugs. Req/resp mismatches. QUIC handshake timeouts and keep-alive crashes (Lantern and Zeam). Memory leaks and out-of-memory. Genesis anchor ambiguity (zero vs genesis root for source/target). No sync, so a dropped client needed a restart (devnet-1 retrospective) |
| **pq-devnet-2** | live **2026-01-21**; interop 01-28; 24 h of finality ~02-25; complete **2026-02-27** | leanMultisig aggregation (non-recursive); proposer as sole aggregator; BlocksByRoot sync; checkpoint sync | Zeam, Ream, Qlean, Lantern; ethlambda, Grandine catching up | leanSpec `4edcf7b`, leanSig `73bedc2`, leanMultisig pinned (pm #62). Planned 400 validators. Justification pruning (PR #305). Checkpoint-sync API (PR #279). leanPoint tool | Daily restarts. About 1,000 finalized slots, then lost (Feb 4). Sync-on-restart failures (Zeam). Lantern block rejection at slot ~951. Missing SSZ offsets in gossip payloads. Variable vs fixed signature serialization |
| **pq-devnet-3** | spec Feb; 5-client interop **2026-03-04**; complete **2026-03-26** | Separate aggregator role; attestation subnets; aggregation topic; 5 intervals of 800 ms | Zeam, Ream, Lantern, ethlambda, leanSpec (Python client); Qlean, Grandine, Lighthouse later | leanSpec `be85318`, PR #282 (committee aggregation). `is_aggregator` ENR/config field. `subnet_id = validator_id % subnets_count`. Topics `attestation_{subnet_id}` and `aggregation`. Subnet count hardcoded at 1 | Stable 115 h and 100K slots by 03-25, but a median of 2 signatures per aggregate (about 13 expected). Finality delay of 20-82 slots versus 3 expected. Frequent reorgs. Finalization fix PR #443. Network use 24 Mbps with 13 validators |
| **pq-devnet-4** | spec target 2026-04-30; Lodestar interop 04-15; multi-subnet tests late Apr-May; **abandoned 2026-06-10** | Proposer keys (attestation key plus proposer key); recursive aggregation per message; in-block aggregation; `MAX_ATTESTATION_DATA` | Zeam, Ream, Lantern, ethlambda, Lodestar, Grandine, Qlean, Gean | leanSpec `0c9528a`, leanSig `5cc7e37`, leanMultisig `2eb4b9d` (later `f66d4a9`). `log_inv_rate` 1-4 protocol-wide. Poseidon1 plus ZK-friendly encoding | 8 subnets / 64 validators: finality to slot 56, then lost. P95 aggregation 3-4 s versus a 0.8 s interval. "DevNets fail with >2 subnets". 8-core aggregators insufficient. Snappy decode errors (traced to Lantern). Memory caps |
| **pq-devnet-5** | spec merged **2026-05-20**; active June-July | One recursive proof per block (Type-1 single-message aggregation plus Type-2 multi-message merge, including the block signature); separate keys | Zeam, Ream, ethlambda, Lantern, Gean, Grandine, Qlean | leanMultisig `8fcbd77`. `MAX_ATTESTATIONS_DATA = 8` (a maximum, not a requirement). Goldfish/PQ heartbeat deferred (05-13) | Type-2 final proof 2.5-2.8 s on 8-core machines; block building over 10 s at times. Finality gaps of 30-45 min (July). Zeam stalls at ~8-12K slots. Out-of-memory (Ream up to 28 GB). About 60 MB per slot per node on the aggregation topic in a 64-node sim. Block propagation P95 about 2 s at 50 Mbps |

Sources: `sources/raw/discord-post-quantum/leanEthereum-pm/pq-devnet-{0..4}.md`, `hackmd/devnet1-retrospective.md`, `ethereum-pm-issues/pm-*.md`, `forkcast/pqi_*.tldr.json`. There is no pq-devnet-5 plan document in `leanEthereum/pm` (last commit 2026-04-16), so devnet-5 rests on the call summaries only.

## 3. How it works (networking in the lean/PQ devnets)

### 3.1 Transport, identity, discovery

- **devnet-0 spec** (leanSpec `4b750f2`, `docs/client/networking.md`, saved as `sources/raw/discord-post-quantum/leanSpec/networking-devnet0-4b750f2.md`):
  - "Transport: QUIC on IPv4, secured by TLS 1.3 with `secp256k1` identities".
  - Protocol negotiation: multistream-select 1.0.
  - Multiplexing: native QUIC.
  - Gossip: gossipsub v1.0.
- **ENR (modified).** It MUST contain the compressed secp256k1 key (33 bytes, `secp256k1` field). It MAY contain `ip` (IPv4) and `quic` (UDP port). There is no `tcp`, no `eth2` or `attnets` entry in devnet-0.
- **No discovery.** "Nodes are defined as a list of their ENRs in a yaml file" (`nodes.yaml`).
  - Why: the call #2 decision "Peer discovery: Static peers, no discv5" (`meeting-02.md`), and Zeam's initial lack of discovery (gr3999, 2025-08-29).
  - Consequence: lean-quickstart and the genesis tooling must pre-generate ENRs from node keys plus the assigned ip/port (zeam #130). Later configs use an `enrFields` block per node, for example `ip: 10.0.0.0`, `quic: 10000`, and from devnet-3 `is_aggregator: true` (pq-devnet-3.md).
- **Later.** The current leanSpec (commit `0b7d33e`, 2026-09-02) has `node/networking/enr/{enr,eth2,keys,rlp}.py` but no discovery module. The minutes record "discv5 removed" in the May 2026 stabilization (Forkcast pqi/040). The leanSpec Python minimal client "Removed TCP transport — now QUIC-only using Python standard library" (pm #1923, Feb 2026). It uses ALPN `"libp2p"` (`LIBP2P_ALPN_PROTOCOL`, current `config.py`).
- **Client stacks.**
  - Zeam ran "a rust libp2p bridge" (gr3999, 2025-08-29; zeam path `rust/libp2p-glue`). By June 2026 Zeam had "QUIC P2P multi-threaded" and a "Ziglip" (zig-libp2p) interop bug with Lantern (pqi/045, 046).
  - Qlean wrote `qdrvm/leanp2p`, "a modern version of cpp-libp2p" (salakhiev, 2025-10-24).
  - Lantern (C) has its own libp2p ("new LPPDP and SSZ libraries", pqi/041, a garbled name).
  - ethlambda "P2P ported to Rust" (pqi/046) and added the libp2p Identify protocol for Zeam interop (pqi/038).
  - From July 2026 ethlambda and Zeam had independent "ETH P2P" implementations interoperating, but "no benchmark vs libp2p yet" (pqi/048).
- **QUIC problems seen.**
  - Lantern "handshake timeout state=client_init_sent" logs (devnet-1 retrospective).
  - "Intermittent QUIC disconnects (Lantern ↔ Zeam)" fixed by repairing "QUIC keep-alive ping crashes" (pm #1847).
  - Lantern "QUIC certificate rotation when expired" (pm #1938).
  - Ream added "peer redialing every 20 seconds" (pm #1880). ethlambda added "recurrent redialing for disconnected peers" (pm #1923).

### 3.2 Gossipsub parameters and message format

devnet-0 spec, identical in substance to the beacon phase0 values:
- Protocol ID `/meshsub/1.0.0`.
- `D = 8`, `D_low = 6`, `D_high = 12`, `D_lazy = 6`.
- `heartbeat_interval = 0.7 s`, `fanout_ttl = 60 s`, `mcache_len = 6`, `mcache_gossip = 3`.
- `seen_ttl = SECONDS_PER_SLOT * SLOTS_PER_EPOCH * 2`, later rewritten with `JUSTIFICATION_LOOKBACK_SLOTS` (PR #23). The current value is 4 × 3 × 2 = 24 s.
- `StrictNoSign`: the `from`, `seqno`, `signature` and `key` protobuf fields are omitted.
- Message-id: `SHA256(MESSAGE_DOMAIN_VALID_SNAPPY + uint_to_bytes(uint64(len(topic))) + topic + snappy_decompress(data))[:20]`, with `MESSAGE_DOMAIN_VALID_SNAPPY = 0x01000000` and `MESSAGE_DOMAIN_INVALID_SNAPPY = 0x00000000`. Message-ids that are not 20 bytes are rejected.
- Payloads are `ssz_snappy`: SSZ, then Snappy *block* compression on gossip and Snappy *frames* on req/resp.

Call #6 (2025-08-20): "Group confirmed using GossipSub v1 for DevNet-0, as it doesn't require peer scoring yet" (`meeting-06.md`). The current leanSpec defaults to `GOSSIPSUB_PROTOCOL_ID_V12 = "/meshsub/1.2.0"` ("IDONTWANT bandwidth optimization"), with the same D-parameters, `PRUNE_BACKOFF = 60` s and `MAX_PAYLOAD_SIZE = 10 MiB` (current `config.py`, `gossipsub/parameters.py`).

What went wrong:
- Devnet-0 interop was dominated by "reconciling gossipsub parameter differences" (ReamLabs write-up).
- After Cambridge (Oct 2025) the gossipsub config was "unchanged ... verify vs. Ream/Clean impls" (pm #1794).
- Ream reported "GossipSub tuned; 100% block import from Z & Clean" (pm #1796).
- Qlean worked on "GossipSub predicates for topic message acceptance/rejection rules" (pm #1880).

### 3.3 Topics per devnet

| Devnet | Topic string | Message |
|---|---|---|
| 0 (spec) | `/leanconsensus/devnet{N}/block/ssz_snappy`, `/leanconsensus/devnet{N}/vote/ssz_snappy` | `SignedBlock`, `SignedVote` |
| 1-2 (observed) | the topic still carried `devnet0` in December 2025 (`/leanconsensus/devnet0/block/ssz_snappy`, katya_rz log 2025-12-09); attestation topic for signed attestations | `SignedBlockWithAttestation` / `SignedAttestation` (names per PR #67 era) |
| 3+ | `attestation_{subnet_id}` (individual `SignedAttestation`), `aggregation` (`SignedAggregatedAttestation`), `block` | pq-devnet-3.md; current `gossipsub/topic.py` |

The current topic format is `/{TOPIC_PREFIX}/{network_name}/{topic_name}/{ENCODING_POSTFIX}` with `TOPIC_PREFIX = "leanconsensus"`, `ENCODING_POSTFIX = "ssz_snappy"`, `BLOCK_TOPIC_NAME = "block"`, `ATTESTATION_SUBNET_TOPIC_PREFIX = "attestation"` (giving `attestation_{subnet_id}`) and `AGGREGATED_ATTESTATION_TOPIC_NAME = "aggregation"`. A topic for the wrong `network_name` raises `ForkMismatchError` (current `topic.py`). pq-devnet-3.md calls the aggregate topic both `aggregation` and `aggregated_attestation` in different places. The code uses `aggregation`.

### 3.4 Attestation and aggregation topology

- **devnet-0/1: no aggregation.** Every attestation goes on one global topic, and the block carries all attestations (devnet-1: signatures concatenated). This is what made devnet-1 blocks large. Qlean's Shadow study (2025-12-17, gossipsub v1.1 with `mesh_n=6`, `mesh_n_low=5`, `mesh_n_high=12`, `mesh_outbound_min=2`; RIPE Atlas underlay, median 35.5 Mbps):
  - Median attestation propagation was 38.6 ms at 64 nodes, 76.7 ms at 128 and 885 ms at 256.
  - Block propagation median was 40.2 ms at 64, 51.6 ms at 128 and 2,948 ms at 256 (P99 7.7 s).
  - Doubling bandwidth did not fix blocks.
  - Conclusion: "deploying networks larger than 128 nodes in devnet-1 is challenging due to network congestion, likely caused by large blocks propagation" (kamilsa comment, pm #1847; `hackmd/kamilsa-2025-12-17.md`).
- **devnet-2: proposer is the sole aggregator.** "Devnet-2 → block proposer = sole aggregator (simple, good stepping stone). Devnet-2.5 / Devnet-3 → dedicated aggregators + (later) recursion. Performance goal: aggregation should not consume the whole first second of the slot" (pm #1840).
- **devnet-3: committee aggregation** (leanSpec PR #282 by kamilsa, merged 2026-02-05; pq-devnet-3.md).
  - Every validator belongs to one attestation subnet: `subnet_id = validator_id % subnets_count`, "to ease debugging. In future devnets it will be replaced by the random assignment". The current spec has `ValidatorIndex.compute_subnet_id(num_committees)` returning `int(self) % int(num_committees)`, with `ATTESTATION_COMMITTEE_COUNT = 1` in `lstar/config.py`. Kamil's pm PR #58 introduced the function form "more aligned with Beacon Chain approach; enables future randomization" (pm #1905).
  - Aggregators opt in with `is_aggregator` (ENR/config). "Each attestation subnet must have 1 validator assigned as the aggregator".
  - Attesters publish to `attestation_{subnet_id}` and need not subscribe unless they aggregate. Everyone subscribes to the aggregate topic.
  - The proposer concatenates aggregates across subnets (no recursion) and MAY aggregate stray attestations.
  - **Safe target is computed from aggregated attestations, not individual ones.** That required a new slot-interval structure:

    | Interval (800 ms) | Proposer | Attester | Aggregator |
    |---|---|---|---|
    | 0 | publish block | accept attestations from the block | |
    | 1 | | create and gossip attestation to its subnet | collect |
    | 2 | | | aggregate and broadcast to the aggregate topic |
    | 3 | | update safe target from aggregates | |
    | 4 | | accept aggregates (new → known), update head | |

  - Why five intervals. Gajinder's reasoning, recorded in pm #1922: "Current 4-interval model doesn't leave time for aggregation before safe target update. Aggregators may import attestations not seen by other nodes, so safe target calculation should happen *after* aggregated attestations are published". Moving to 5 × 0.8 s was "the simplest solution that avoids structural changes to 3SF".
  - Objections: Kamil, "at scale (e.g., subnets of 1000 validators with ~1000 sigs/sec aggregation), 0.8s intervals could become a bottleneck". Thomas, "3SF is likely not the final consensus mechanism". Justin, "lean toward simplicity; can increase slot duration in the short term if needed".
  - Kamil's aggregator timing idea (pm #1880): "Interval 2: aggregate if >X% of committee signatures collected. Interval 3: aggregate with whatever signatures available (fallback)". In PR #282 the "90 % by interval 2" rule is struck through.
  - Targets: initially 1 subnet with minimal validators. "North star: 1 aggregation subnet with 128 validators". About 10 % of subnet nodes as aggregators "per Justin's earlier guidance" (pm #1866).
- **devnet-4.** Recursive aggregation per message (`leanVm` merges partial aggregates for the same `attestation_data` until one remains).
  - "Aggregators SHOULD coalesce compatible partial aggregates before forwarding". Proposers include exactly one aggregate per message, and duplicates are rejected.
  - `MAX_ATTESTATION_DATA` is 16 in the objectives and 8 in the summary of the same doc. The current spec has `MAX_ATTESTATIONS_DATA: Uint8(8)`.
  - Multi-subnet runs failed: "DevNets fail with >2 subnets; P95 aggregation is 4s vs 0.8s slot interval"; "8-core aggregator hardware identified as insufficient; 16-core minimum recommended"; "Multi-subnet topology may require an additional ~1–1.2s aggregation interval" (pqi/040).
- **devnet-5.** One proof per block. Type-1 = single-message aggregate (`SingleMessageAggregate`, `participants: AggregationBits`, `proof: ByteList512KiB`). Type-2 = merge of several single-message proofs over distinct messages into `MultiMessageAggregate` (`proof: ByteList512KiB`, "public-key-free"). Source: current `lstar/containers/aggregation.py`, which also has `LOG_INVERSE_RATE = 1 if LEAN_ENV == "test" else 2`.
  - Earlier "binary tree propagation" was replaced by "proof disaggregation" (pqi/037).
  - The bottleneck moved to the proposer: "Root cause of finality lag identified as recursive proof aggregation during block proposal, not XMSS row signatures" (pqi/045).
  - Zeam proposed two levels (Level 1 raw XMSS only, for safe target; Level 2 for proposers) and 8 intervals × 0.8 s = 6.4 s slots (pqi/046). "8-second slot proposal not implemented by any team" (pqi/048).
  - ethlambda: "aggregation starts early at two-thirds attestation threshold" (pqi/048). Lantern: "early block-build optimization (build in final interval of previous slot)" (pqi/046).
- **Research inputs on topology** (BEAMSIM, `hackmd/beamsim-kamilsa.md`):
  - Model: 8 subnets × 1,024 validators, 10 % local aggregators, 100 global aggregators, 3,072-byte signatures, 128 KiB SNARKs, 1,000 sig/s aggregation, 10 SNARK/s recursion, 50 Mbps cap.
  - Local SNARK1 at 90 % of the subnet; global SNARK2 at 66 %. SNARK1 is announced with `IHAVESNARK1` (a bitfield) and pulled.
  - Grid (2-D, all row and column neighbours, at most 2 hops) beat gossipsub by 30-40 %: global SNARK at 3.2 s (Grid) versus about 4 s (gossipsub 1.1) at 100 Mbps.
  - "Aggregators-only Grid" (non-aggregators send directly to 4 aggregators, `signature_half_direct=4`) with 200 Mbps and 20 SNARK/s gives 2.3 s.
  - IDONTWANT (gossipsub 1.2) "do not play any significant role".
  - Theoretical floor: 2.07 s.
  - Privacy and DDoS concerns lead to a proposed "public" (Grid, ENR-advertised) and "private" (gossipsub) aggregator dual path.

### 3.5 Req/resp and sync

- **devnet-0 spec.**
  - `Status v1` at `/leanconsensus/req/status/1/` with `(finalized_root: Bytes32, finalized_slot: uint64, head_root: Bytes32, head_slot: uint64)`. The dialer MUST send Status on connect. Peers disconnect if finalized checkpoints are irreconcilable.
  - `BlocksByRoot v1` at `/leanconsensus/req/blocks_by_root/1/`: request `List[Root, MAX_REQUEST_BLOCKS]`, response "zero or more `response_chunk`", each a single `SignedBlock`. `MAX_REQUEST_BLOCKS = 2**10`.
  - BlocksByRoot "is primarily used to recover recent blocks (e.g. when receiving a block or attestation whose parent is unknown)". Zeam's original argument in call #1: "if you miss the parent block via gossip, it could become a deadlock" (`meeting-01.md`).
- **Interop bug (2025-12-25).** turuslan (Qlean) found that "zeam and ream request-response protocols expect extra 'response status' byte before varint prefixed response frame. Couldn't find 'response status' in spec", and that the spec's BlocksByRoot response type was a list while zeam and ream sent a single block. Klean_b summarized: "zeam/ream: `[status_u8][varint_length][ssz_snappy_payload]`; qlean-mini: `[varint_length][ssz_snappy_payload]` ... the term response_chunk is never defined in the spec zeam/qlean are wire-incompatible right now". grapebaba: "Reused beacon p2p spec".
  - Resolution: the beacon framing won. The current codec documents "Response format: `[response_code: 1 byte][varint: uncompressed_length][snappy_framed_ssz_payload]`. The response code indicates success (0) or various error conditions (1-3)", with `MAX_ERROR_MESSAGE_SIZE = 256` (current `reqresp/codec.py`, `config.py`). The minutes record "Fixed sync protocol discrepancy between spec, Zeam, and Ream — PR merged by Thomas" (pm #1922).
  - Related: protocol-ID renames ("removed `lean_` prefix", Lantern, pm #1866; Zeam logs show `/leanconsensus/req/lean_blocks_by_root/1/ssz_snappy`); "Added support for Zeam's blocks-by-root container message format" (ethlambda, pm #1923); "Added fallback handling for non-spec-compliant SSZ responses" (Lantern, pm #1922). Status handshake requirements were added by KolbyML in PR #142 (merged 2025-11-23).
- **Current spec.**
  - `Status` is now `(finalized: Checkpoint, head: Checkpoint)`, 80 bytes SSZ.
  - Protocol IDs: `/leanconsensus/req/status/1/ssz_snappy`, `/leanconsensus/req/blocks_by_root/1/ssz_snappy`, and the new `/leanconsensus/req/blocks_by_range/1/ssz_snappy` (`start_slot`, `count`; "The legacy step field is omitted").
  - `MIN_SLOTS_FOR_BLOCK_REQUESTS = 3600`. `RESP_TIMEOUT = 10.0` s.
- **Checkpoint sync.** It is HTTP-based: a checkpoint-sync API spec (PR #279), and **leanPoint** (Zeam/Partha), which "Polls all clients every 5 seconds for justified/finalized slots; reports latest finalized slot after receiving consensus from ≥50% of nodes; serves finalized state via SSZ endpoint" at `leanpoint.leanroadmap.org` (pm #1936).
  - Kamil argued long-term for a libp2p-native sync ("concerned about validators needing to manage TLS certificates for HTTP endpoints"; Polkadot "warp sync" as prior art).
  - Gajinder: "Checkpoint sync + block-by-range P2P sync is sufficient. ZK proofs will further reduce need for long-range sync".
  - Consensus: "Not in scope for Devnet-3 or Devnet-4" (pm #1922).

### 3.6 Sizes on the wire

| Object | Size | Source |
|---|---|---|
| XMSS public key | 52 bytes (8 FE root + 5 FE parameter, 4 bytes per FE; 32 + 20 bytes) | tcoratger 2025-10-13; registry post |
| XMSS signature | ~3,100 bytes after Cambridge (was ~4,000 discussed); registry post gives 3,112 (path 1,024 + randomness 28 + 64 chain hashes 2,048) | pm #1794; ethresear.ch 25040 |
| Smaller "sub-MTU" XMSS | ~1 KB vs ~3 KB, faster to prove; held back pending a security proof; on leanVM main by July 2026 | pqi/048, pqi/049 |
| Signature encoding | fixed-size bytes (vector), not a variable list (decided 2026-02-25, standardized 03-11) | pqi/028, pqi/030 |
| Aggregate proof | ~400 KB (Jan 2026) → ~350 KiB → below 256 KB (Feb 2026); 128-350 KiB depending on PCS rate; 256 KiB general answer, 128 KiB with +300 ms | pm #1866, pm #1923, pq-devnet-3.md, registry post, emile17 2026-06-24 |
| Block with several proofs | "~1MB" (multiple proofs); "potential 800KB blocks"; potuz0's estimate of 2 MB with 8 aggregates (before he learned they can be merged) | pqi/030, pm #1866, channel 2026-06-24 |
| Spec container cap | `proof: ByteList512KiB` | current `aggregation.py` |
| Signer secret-key material | ~2 GiB for 2^32 lifetime (Benewagner); top-bottom traversal brings it to "a few megabytes" | channel 2025-08-14; registry post |

### 3.7 Bandwidth

- **EIP-7870 baseline.** The 50 Mbps attester download figure was the reference throughout. BEAMSIM: "current download speed requirement defined by EIP-7870 is not enough for fast signature aggregation". Going from 50 to 100 Mbps saves about 0.5 s per subnet.
- **Measured on devnet-3.** "Network usage 24Mbps (13 validators); EIP-7870 recommends 50Mbps minimum" (pqi/033).
- **Simulated devnet-5.** "64-node single-subnet sim: aggregation topic generating ~60 MB/slot per node due to GossipSub duplicates; tuning needed. Block propagation P95 ~2 s at 50 Mbps bandwidth cap" (pqi/043).
- **Proposed P2P fixes.**
  - Erasure-coded broadcast: "Erasure-coded broadcast from EthP2P research should be integrated for proof propagation" (pqi/030). "Raul's team testing on 2MB blocks" (pm #1866). "Reed-Solomon propagation for proofs" (Qlean, pm #1922).
  - WFR/SOON latency-aware forwarding.
  - Grid topology.

### 3.8 Signature scheme facts that shape networking

Source: Section 2a and the registry post.
- leanSig is generalized XMSS over KoalaBear with Poseidon2 (Poseidon1 and SHA/BLAKE3 later candidates). Production parameters: `LOG_LIFETIME = 32`, `DIMENSION = 64`, `BASE = 8`, `FINAL_LAYER = 77`, `TARGET_SUM = 375`, `PARAMETER_LEN = 5`, `TWEAK_LEN_FE = 2`, `MSG_LEN_FE = 9`, `RAND_LEN_FE = 7`, `HASH_LEN_FE = 8`, `CAPACITY = 9` (unnawut 2025-08-26).
- The leaf index is the slot, so the signing state is implicit.
- One signature per slot per key. That is why the proposer vote is folded into the block (PR #67) and, from devnet-4, why proposals use a separate key.
- Encoding history: the "Average target sum" encoding was chosen for devnet-4, not hypercube (pqi/028). Signatures are "derandomized; not unique but deterministic" (pm #1794).

## 4. Decision records

**D1. Devnet consensus: fork choice (3SF-mini) rather than "perfect consensus" for measuring aggregation.**
- *Options:* (a) synchronized-clock "perfect consensus": everyone signs m(s), no fork choice (RobertoSaltini); (b) 3SF-mini with parent chaining.
- *Why (b):* unnawut (2025-08-08): the no-consensus stack "is approximately already a fork choice and implementing an actual fork choice might actually be more practical". Gajinder (call #5): having consensus "will basically help us figure out whether the problem is because the nodes have a bad view of the network".
- *Against:* Roberto, different views mean different messages, which cannot be aggregated, so measurements are confounded.
- *Consequences:* aggregation and fork choice were coupled from the start. devnet-3's poor aggregation counts (a median of 2 per aggregate) and 20-82-slot finality delays are the kind of entanglement Roberto predicted.
- *Status:* shipped in all devnets. 3SF-mini kept through devnet-5. Goldfish deferred.

**D2. Transport: QUIC only.**
- *Options:* QUIC vs TCP (+ Yamux).
- *Why:* "based on assumption Beacon clients moving to QUIC (68-70% support, TCP/Yamux deprecated soon). No reason to try TCP" (Ream, call #1).
- *Against:* Kamil: QUIC gives "a more optimistic picture"; TCP is the pessimistic case.
- *Consequences:* QUIC handshake and keep-alive bugs and certificate expiry in Lantern. BEAMSIM's realistic backend simulated TCP.
- *Status:* in spec. leanSpec's Python client is QUIC-only (Feb 2026).

**D3. No peer discovery; static `nodes.yaml` of ENRs.**
- *Options:* discv5; bootnodes plus discovery; a static list.
- *Why:* simplicity for small devnets and Zeam's lack of discovery (gr3999 2025-08-29). Call #2: "Static peers, no discv5".
- *Consequences:* ENRs must be pre-generated (zeam #130). Grid-style topologies (BEAMSIM) would need all addresses known anyway. The spec later dropped discv5 entirely during stabilization (pqi/040).
- *Status:* in spec/devnets. A production discovery story is open.

**D4. Gossipsub version: v1.0 for devnet-0, v1.2 default later.**
- *Why v1.0:* "it doesn't require peer scoring yet" (call #6).
- *Later:* the current spec advertises `/meshsub/1.2.0` (IDONTWANT).
- *Evidence that IDONTWANT barely helps for 3 KB signatures:* BEAMSIM; Probelab's post cited there.
- *Status:* spec.

**D5. Beacon-style wire framing and encoding reused (ssz_snappy, message-id domains, req/resp `response_code`).**
- *Options:* define new framing vs reuse phase0.
- *Why:* it was easiest for teams forking beacon networking code (grapebaba: "Reused beacon p2p spec"). raulkr: "it was easiest to adopt something off the shelf vs start fresh at this stage".
- *Consequences:* the spec text initially omitted the status byte, which caused a Qlean incompatibility (Dec 2025). Resolved by adopting the beacon response code.
- *Status:* in spec.

**D6. Start with prearranged topologies and off-the-shelf libp2p; ethp2p and minp2p research run in parallel.**
- *Why:* raulkr (2025-10-24), quoted in Section 2a.
- *Later:* teams were told to contact Kamil (EF P2P) on "PQ P2P stack evolution" (pqi/048). ethlambda and Zeam interoperate over ETH P2P.
- *Status:* exploratory.

**D7. Aggregation staging: none (devnet-1) → proposer-as-aggregator (devnet-2) → dedicated aggregators per subnet (devnet-3) → recursive per message (devnet-4) → one proof per block (devnet-5).**
- *Why:* the incremental-risk philosophy ("Signature aggregation is intentionally excluded from devnet1 as we take an incremental approach", ReamLabs write-up), and leanVM readiness gating each step.
- *Consequences:* each step moved the bottleneck. Block size in devnet-1. Aggregation latency in devnet-3/4. Proposer Type-2 proving in devnet-5.
- *Status:* devnet-5 is current.

**D8. Five 800 ms intervals per 4 s slot; safe target computed from aggregates.**
- *Options:* keep 4 × 1 s intervals with a global attestation topic; add an interval; restructure 3SF.
- *Why:* see Section 3.4 (pm #1922).
- *Against:* Kamil's scale concern.
- *Consequences:* a 0.8 s aggregation window that real aggregation (3-4 s P95) never met in multi-subnet runs. Proposals followed for 8 intervals (6.4 s) and for raising the slot time.
- *Status:* in spec (`INTERVALS_PER_SLOT = 5`, `SECONDS_PER_SLOT = 4` as of 2026-09-02). The decision of 2026-06-24 to raise the slot time is not reflected in the spec.

**D9. Subnet assignment `validator_id % subnet_count` (later `compute_subnet_id`), one aggregator per subnet flagged by `is_aggregator`.**
- *Why:* ease of debugging; random assignment deferred.
- *Status:* spec, with `ATTESTATION_COMMITTEE_COUNT = 1`. Aggregator selection is opt-in. There is no VRF.

**D10. Signatures are opaque fixed-size bytes.**
- *Options:* expose path, rho and hashes as SSZ fields (early PR #9/#92 shape); a variable list; fixed bytes.
- *Why:* "Consensus to treat as black-box bytes in spec" (pm #1796). Fixed size "is cheaper and matches all client implementations" (pm #1938).
- *Status:* standardized March 2026.

**D11. Leaf index = slot; separate proposer key.**
- *Options:* track the last index in state (expensive, crash-unsafe); `slot*10 + key_type`; even/odd indices; two keys.
- *Why:* khovratovich (2025-08-21), quoted in Section 2a. Gajinder: attestations are aggregated independently, so proposals cannot share the index. Call #29: "Short-term: use even/odd XMSS indices; long-term: dual key system with independent lifetimes" and "Do not assume zero-knowledge properties for consensus layer design".
- *Status:* two keys from devnet-4 (PR #449). 2 keys per validator at genesis for devnet-5.

**D12. Do not chase BLS parity on re-including attestations after reorgs.**
- *Options:* make leanVM able to extract or re-prove a vote from another block's aggregate vs accept the loss.
- *For extraction:* potuz0. Today's FFG+LMD fork choice relies on reinsertion for economic safety.
- *Against:* gr3999 ("the point of lean consensus, to fundamentally rethink this") and Benewagner ("very complex ... error prone").
- *Later:* "Signature aggregation redesign needed for devnet 5 to support attestation repacking" and "repacking mechanism TBD" (pqi/035).
- *Status:* open.

**D13. Aggregator role vs ephemeral-BLS attestations (potuz0, June 2026).**
- *Options:* the PQ aggregator role (status quo); ephemeral BLS keys certified by PQ signatures with ZK derivation proofs; Goldfish with a 256-validator heartbeat committee (no aggregation in the hot path).
- *Arguments:* Section 2a.
- *Status:* idea in discussion. Goldfish/heartbeat is in EF research (dynamically-available post).

**D14. Communication venue: Telegram, bridged to Discord.**
- *Why Telegram:* corcoranwill (2025-10-24), quoted in Section 2a.
- *Against:* potuz0, frangio_ ("the need to be invited to channels ... is against ethereum ethos"), sky.cactus, .fjl, KolbyML, katya_rz.
- *Outcome:* a consolidated Telegram supergroup (Jan 2026).
- *Consequence:* the Discord record is partial.

**D15. Spec format: Markdown for devnet-0, then Python-only.**
- *Why:* Markdown first to "avoid specs delay" (unnawut 2025-08-22). Python thereafter, to test directly (tcoratger 2025-09-13).
- *Consequence:* the Markdown-to-Python migration introduced the `process_attestations()` bug (Nov 2025).
- *Later:* leanSpec became a minimal Python client with its own P2P stack, to "enable direct experimentation with new P2P protocols" (pm #1880).

## 5. Numbers worth quoting

| Number | Context | Source, date |
|---|---|---|
| 4 s slots; 5 × 800 ms intervals | devnet slot structure | pq-devnet-3.md; `lstar/config.py` |
| `MAX_HISTORICAL_BLOCK_HASHES 262144` | 12 days at 4 s | unnawut 2025-08-06 |
| 2^10 lifetime: 12 s keygen, 71 KB; 2^18: ~1,800 s, 18 MB | early hash-sig benchmark | boma_naps 2025-08-14 |
| keygen 3.5 h on a 10-core MBP for 8 years | quoted Justin update | unnawut 2025-08-14 |
| sk data ≈ signatures × 2 × 31 bytes ≈ 2 GiB | 4 s slots | Benewagner 2025-08-14 |
| PK 52 bytes; sig ~3,100 bytes (3,112 in registry post) | leanSig production params | tcoratger 2025-10-13; pm #1794; ethresear.ch 25040 |
| 6× speed-up needed to reach 1,000 sig/s aggregation | Oct 2025 | tcoratger 2025-10-11 |
| ~400 XMSS/s | basis for 400-validator devnet-2 | unnawut 2025-12-03 |
| ~1,000 sigs/s on a laptop; ~120 ms recursion core | Dec 2025 | pm #1840 |
| 2-to-1 recursion 1.3 s (Jan) → <1 s (registry post) → ~500 ms classic leanVM (July) | leanVM | pm #1880; ethresear.ch 25040; pqi/048 |
| Aggregate proof ≈ 256 KiB (128 KiB with +300 ms); O(log n·log log n) | | emile17 2026-06-24 |
| 31K attestations over 8 heads in one ~256 KB proof | | emile17 2026-06-24 |
| BEAMSIM global aggregation 3.2 s Grid vs ~4 s gossipsub (100 Mbps); 2.3 s with aggregators-only Grid, 200 Mbps, 20 SNARK/s; floor 2.07 s | 8,192 validators | `hackmd/beamsim-kamilsa.md` |
| Subnet ≤768 (Grid) / ≤512 (gossipsub) validators for ~2 s at 50 Mbps | BEAMSIM | same |
| Devnet-1 Shadow: block median 2.95 s, P99 7.7 s at 256 nodes; fine at 128 | Qlean | `hackmd/kamilsa-2025-12-17.md` |
| 256-node block P95 <1 s at 50 Mbps; 90 % of attestations <200 ms | later Qlean claim | pm #1850 minutes (conflicts with the report) |
| WFR-Gossip v2 → 42 % faster attestation (BEAMSIM) | Qlean | pm #1796 |
| Devnet-1 signing 5-25 ms (up to 50 ms); verification ~5 ms | metrics | devnet-1 retrospective |
| Devnet-3: 24 Mbps with 13 validators; median 2 sigs per aggregate | | pqi/033 |
| P95 aggregation 3-4 s vs 0.8 s target (devnet-4, 8 subnets/64 validators) | | pqi/041 |
| Type-2 proof 2.5-2.8 s on 8-core machines | devnet-5 | pqi/044, pqi/045 |
| ~60 MB per slot per node on the aggregation topic (64-node sim) | devnet-5 | pqi/043 |
| XMSS signing 200 ms → 5 ms after optimization; "1,000 validators achievable in current slot timing" | | pqi/038 |
| leanVM on Hetzner AX42U ≈ 50 % of M4 Max | | pqi/041 |
| binary-field leanVM >500 XMSS aggregations/s | | pqi/047 |
| ethlambda ~500 ms per mainnet block | | tomaj2 2026-09-30 |

## 6. Open questions and live debates (as of late 2026)

1. **Final consensus.** 3SF-mini remains in leanSpec. A Goldfish/RLMD "PQ heartbeat" with ~256 validators plus a trailing finality gadget (decoupled consensus) is the EF research direction. "Goldfish incompatible with 3SF; finality gadget research needed" (pqi/038). "Stay on 3SF Mini for now" (pqi/039). Boma's unresolved safety concern about Zeam's split-target-vote proposal (pqi/048). On mainnet, decoupled consensus was discussed for I-star, with PQ "being prepared actively in parallel for landing on the available chain for J-star" (barnabemonnot, `#allcoredevs` 2026-07-30). "L-Star Fork emerging as top candidate for Lean Ethereum mainnet inclusion — targeting ~early 2029" (pm #1922). The terms "PQ-Gasper", "PQ-DC" and "Minimmit" never appear in the archive.
2. **Slot time.** The decision to raise devnet-5 above 4 s (pqi/045) versus a spec still at 4 s. Zeam's 6.4 s proposal. The trade-off between faster mainnet slots and lean proving (`#allcoredevs` July 2026).
3. **Aggregation topology and the P2P stack.** Gossipsub (duplicates of ~60 MB per slot) vs Grid vs ethp2p erasure-coded broadcast. "P2P topology for subnets >1 needs definition before scaling validators" (pqi/030). Multi-subnet devnets never stabilized.
4. **Aggregator role and decentralization.** potuz0's objection versus tcoratger's "buy a laptop". Hardware minimums (16 cores suggested for aggregators, pqi/040).
5. **Attestation repacking after reorgs** (D12), still TBD.
6. **Hash function.** Poseidon2 attacks (ePrint 2026/306) led to Poseidon1, SHA/BLAKE3 and binary fields (Binius, "Flock", leanVM-b). Signature size (sub-MTU ~1 KB variant) depends on it.
7. **Sync.** HTTP checkpoint sync (leanPoint) versus a libp2p-native state sync.
8. **Discovery and privacy.** No discovery in the spec; BEAMSIM's privacy notes on aggregators learning validator IPs.
9. **PQ outside consensus.** p2p handshake (TLS 1.3 hybrid ML-KEM, PQ certificates), EOAs, addresses. Justin: ephemeral keys "may work as a temporary solution for the p2p layer" (`#cryptography` 2026-05-04).
10. **New direction after the window.** In November 2026 a "PQ-CL Breakout" series began patching the *beacon* consensus specs. jtraglia (pm #2310, 2026-11-18): `ATTESTATION_SUBNET_COUNT` 64→16, `MAX_COMMITTEES_PER_SLOT` 64→16, "every committee now has *exactly* four aggregators" sampled by effective balance (`aggregation_committee_window`), only "best" aggregates propagated on `beacon_aggregate_and_proof` ("fewer aggregations (300 KiB proofs)"), and unregistered validators exited with a 16,384-epoch withdrawal delay. Whether this replaces the lean devnets as the mainnet path is not stated in the sources read.

## 7. Terms

- **lean consensus / Lean Ethereum.** The EF programme to redesign the CL ("beacon chain 2.0") with PQ signatures, fast finality and SNARK-friendliness. Formerly "beam chain".
- **leanSpec.** The Python executable spec of lean consensus, later also a minimal client with QUIC networking. Fork module `lstar`.
- **leanSig / hash-sig.** The Rust generalized-XMSS hash-based signature library (moved from `b-wagn/hash-sig` to `leanEthereum/leanSig` on 2025-11-17).
- **leanMultisig / leanVM.** A minimal zkVM (WHIR, SuperSpartan, Logup over KoalaBear) that aggregates XMSS signatures into a STARK and recursively merges proofs.
- **XMSS / generalized XMSS.** A Merkle tree of Winternitz-style one-time keys. A signature is an OTS plus an authentication path.
- **Lifetime / activation duration.** The maximum number of signatures (2^32 leaves) versus the shorter window a validator actually generates keys for.
- **OTS limitation.** Each leaf (slot) can sign only one message, hence bundled proposer votes and separate proposer keys.
- **Target-sum / hypercube encoding.** How a message hash maps to chain positions. It trades signature size against verification hashing.
- **Poseidon1 / Poseidon2, KoalaBear.** Arithmetization-friendly hash functions over the 31-bit KoalaBear prime field.
- **3SF / 3SF-mini.** Three-slot finality. 3SF-mini is Vitalik's minimal Python implementation used as the devnet consensus.
- **Safe target.** The 3SF-mini checkpoint validators vote for as target, computed from attestations (from aggregates since devnet-3).
- **Goldfish / RLMD-GHOST / heartbeat.** Dynamically available fork-choice protocols. The "heartbeat" is a small (~256) sampled committee producing the available chain.
- **Decoupled consensus.** A heartbeat chain plus a separate trailing finality gadget, as opposed to Gasper's LMD-GHOST plus FFG coupling.
- **Aggregator (lean).** An opt-in validator (`is_aggregator`) that collects its subnet's XMSS signatures and produces a SNARK aggregate.
- **Type-1 / Type-2 aggregation.** Single-message aggregate vs merge of several single-message proofs into one multi-message proof.
- **Naive aggregation.** Concatenating signatures (devnet-1).
- **Attestation subnet / committee.** A gossip topic `attestation_{subnet_id}` that one committee publishes to.
- **Gossipsub v1.0/1.1/1.2; IDONTWANT.** libp2p pubsub versions. v1.1 adds peer scoring. v1.2 adds IDONTWANT to suppress duplicates.
- **StrictNoSign.** Gossipsub policy omitting author, seqno and signature fields.
- **ssz_snappy.** SSZ encoding plus Snappy compression (block format on gossip, frames on req/resp).
- **Status / BlocksByRoot / BlocksByRange.** Lean req/resp protocols (handshake, fetch by root, fetch by slot range).
- **response_code / response_chunk.** The beacon-style 1-byte result code that precedes each response chunk.
- **ENR / nodes.yaml.** Ethereum Node Record. The static file listing all devnet ENRs.
- **discv5.** The UDP discovery protocol, not used in lean devnets.
- **Grid topology.** A 2-D arrangement where each node connects to its row and column, so any pair is 2 hops apart.
- **WFR-Gossip / SOON.** Latency-aware forwarding rules: forward only "downhill" in RTT, or to the fastest Δ peers.
- **ethp2p / minp2p.** EF P2P research stacks (erasure-coded chunked broadcast). "ETH P2P" was trialled as a lean transport in July 2026.
- **Shadow / BEAMSIM (ns-3).** Network simulators. Shadow runs real client binaries; BEAMSIM is a C++ ns-3 discrete-event model.
- **EIP-7870.** Hardware and bandwidth recommendations (50 Mbps download for attesters) used as the benchmark baseline.
- **lean-quickstart.** Zeam's devnet spin-up tool (local and Ansible), which replaced Kurtosis.
- **leanPoint.** A checkpoint-sync service polling clients for the finalized state.
- **leanMetrics.** The shared Prometheus metric definitions and Grafana dashboards.
- **leanView.** A minimal block explorer.
- **Hive (lean).** A cross-client test framework adopted from April 2026.
- **Strawmap.** The EF strawman roadmap (strawmap.org).
- **L-Star / lstar.** The candidate mainnet fork name for lean consensus, also the leanSpec fork module.
- **Fort Mode / Beast Mode.** PQ/lean in-person events (Cannes, March 2026).
- **bridge-bot.** The Telegram↔Discord relay that authored most channel messages.

## 8. Sources

### Specs and EIPs
- leanSpec devnet-0 networking (`4b750f2`). <https://github.com/leanEthereum/leanSpec/tree/4b750f2748a3718fe3e1e9cdb3c65e3a7ddabff5>. The original lean wire spec (QUIC, gossipsub params, Status, BlocksByRoot). `sources/raw/discord-post-quantum/leanSpec/networking-devnet0-4b750f2.md`, `chain-devnet0-4b750f2.md`.
- leanSpec current networking (`0b7d33e`, 2026-09-02): `config.py`, `gossipsub/parameters.py`, `gossipsub/topic.py`, `reqresp/message.py`, `reqresp/codec.py`, `lstar/config.py`, `validator_duties.py`. Saved as `leanSpec/current-*.py`.
- pq-devnet-0..4 plans and the PQ Interop README, `leanEthereum/pm` (commit `cec07aa`, 2026-04-16). `sources/raw/discord-post-quantum/leanEthereum-pm/`.
- EIP-7932, EIP-6404, EIP-6493, EIP-7919 (PQ tx signature context, August 2025). EIP-7870 (hardware baseline, cited in plans).

### Repositories
- leanSpec <https://github.com/leanEthereum/leanSpec>
- leanSig <https://github.com/leanEthereum/leanSig>
- leanMultisig <https://github.com/leanEthereum/leanMultisig>
- leanMetrics <https://github.com/leanEthereum/leanMetrics>
- lean-quickstart <https://github.com/blockblaz/lean-quickstart>
- qlean-mini / leanp2p <https://github.com/qdrvm/leanp2p>
- beamsim <https://github.com/qdrvm/beamsim>
- 3sf-mini <https://github.com/ethereum/research/tree/master/3sf-mini>
- Client repos: zeam, ream, lantern, ethlambda, grandine lean, gean.
- Forkcast artifacts <https://github.com/ethereum/forkcast/tree/main/public/artifacts/pqi>.

### Forum posts
- WFR-Gossip, Thiery, 2025-06-26. <https://ethresear.ch/t/22671>. Latency-aware forwarding, −50 % bandwidth in a 10K-node sim. `ethresearch/wfr-gossip.md`.
- SOON, Thiery and Marios, 2025-10-27. <https://ethresear.ch/t/23358>. Forward to the fastest outbound neighbours. `ethresearch/soon-outbound-neighbors.md`.
- LMD GHOST with 256 validators and a fast-following finality gadget, Buterin, 2025-08-08. <https://ethresear.ch/t/22856>. The origin of decoupled consensus. "if a quantum-resistant signature takes up 3 KB and there's 256 of them per slot, that's 768 kB per slot". `ethresearch/lmd-ghost-256-validators-fast-finality.md`.
- Why Ethereum needs a dynamically available protocol, Zanolini, 2026-03-18. <https://ethresear.ch/t/24418>. The heartbeat and the "post-quantum heartbeat" incremental path. `ethresearch/why-ethereum-needs-dynamically-available-protocol.md`.
- Achieving quantum safety through ephemeral key pairs and AA, 2026-03-04. <https://ethresear.ch/t/24273>. Cited by Justin for ephemeral keys. `ethresearch/ephemeral-keys-quantum-safety.md`.
- Exploring the design space for a PQ public key registry for Ethereum validators, Coratger et al., 2026-06-05. <https://ethresear.ch/t/25040>. Sizes (52 B / 3,112 B), leanVM aggregation and the hash agility of the registry. `ethresearch/pq-pubkey-registry.md`.

### Papers
- ePrint 2025/055, Hash-Based Multi-Signatures for Post-Quantum Ethereum (Drake, Khovratovich, Kudinov, Wagner).
- ePrint 2025/889, At the Top of the Hypercube.
- ePrint 2025/1332, Technical Note: LeanSig for PQ Ethereum.
- ePrint 2026/016, Aborting Random Oracles (framework for proving-friendly encodings).
- ePrint 2023/323, Poseidon2.
- Abstracts saved in `sources/raw/discord-post-quantum/eprint/`.

### Blog posts, reports, talks (HackMD)
- ReamLabs, "PQDevnet0: Laying the groundwork..." <https://hackmd.io/@reamlabs/ryYUl04Rle>. `hackmd/devnet0-writeup-reamlabs.md`.
- Katya, Lean Consensus Devnet-1 retrospective. <https://hackmd.io/@katya-blockchain-dev/lean-devnet-1-retrospective>. `hackmd/devnet1-retrospective.md`.
- Kamil Salakhiev, BEAMSIM report. <https://hackmd.io/@kamilsa/ry3sOVBLex>. `hackmd/beamsim-kamilsa.md`.
- Qlean, Devnet-1 attestation and block propagation (Shadow). <https://hackmd.io/@kamilsa/rJl-K-WeQ-g>. `hackmd/kamilsa-2025-12-17.md`.
- Readiness plan pq-devnet-0. <https://hackmd.io/s3iZm62MROmFhxfTE66niw>. leanSpecs meeting 01 <https://hackmd.io/@willcorcoran/HkgjGSfKlg>. Keygen benchmark <https://hackmd.io/@bomanaps/HkoenFfYll>. leanMetrics draft <https://hackmd.io/xBW8aPcARrajXovUl0Szpw>. All in `hackmd/`.
- EthCC Lean Day notes, `leanEthereum/pm/workshops-and-interops/2025/lean-day-EthCC/` (04 P2P aggregation, Kamil; 15 low-latency P2P, Csaba Kiraly). Not digested in detail here.

### Call notes
- PQ Interop meetings 01-10 notes. `sources/raw/discord-post-quantum/leanEthereum-pm/meetings/`.
- ethereum/pm agenda issues #1631-#1938 (each holds the previous call's minutes, calls #11-#27). `sources/raw/discord-post-quantum/ethereum-pm-issues/`.
- Forkcast TLDR JSON for PQ Interop #28-#49 and PQTS #1-#18. `sources/raw/discord-post-quantum/forkcast/` (auto-generated; client names often garbled: "Zim" = Zeam, "Reem"/"Leem" = Ream, "Kuleen" = Qlean, "Lintern" = Lantern).
- PQ-CL Breakout #1/#2 (Nov 2026), `ethereum-pm-issues/pm-2304.md`, `pm-2310.md`.

### Discord
- `sources/discord/archive/post-quantum.md` (primary).
- Related passages:
  - `cryptography.md` 2026-05-03/04: potuz/justindrake on ephemeral keys and the p2p layer.
  - `allcoredevs/2026.md` 2026-07-27/30: decoupled consensus vs short slots vs PQ.
  - `consensus-dev/2026.md` 2026-06-11: serenita_io and raulvk on decoupled finality and aggregation.
  - `interop-/2026.md` 2026-09-04 and `did_you_do_malicious_scenarios_too_for.md` 2026-10-07: glamsterdam-devnet-10 used for decoupled-consensus networking benchmarks.
  - `l1-zkevm-protocol.md` 2026-03-17: deferring the proof announce/request pattern "after ethp2p has landed".
  - `l1-zkevm.md` 2025-08-06: bot cross-posts.
  - `pos-consensus.md` 2026-10-03.
- `devnet-0_expectations`, `interop-_` and `protocol-research-call` turned out to be unrelated to lean (ePBS, Glamsterdam and general research respectively).

### 8a. Complete table of links posted in `#post-quantum`

201 unique URLs (Discord CDN attachments excluded), first occurrence only. The poster is the real author behind `bridge-bot` where known. Generated by `sources/_work/tmp_pq/links.py` and `table.py`.

| # | Date | Poster | Type | Link | What it is |
|---|---|---|---|---|---|
| 1 | 2025-07-25 | corcoranwill | spec | <https://github.com/leanEthereum/pm/blob/main/pq-interop/pq-interop-pm.md> | PQ Interop PM index (devnet plans, meeting notes and recordings for calls 1-10) |
| 2 | 2025-08-06 | unnawut | spec PR | <https://github.com/leanEthereum/leanSpec/pull/5> | unnawut: first pq-devnet-0 container spec PR (VALIDATOR_REGISTRY_LIMIT 4096, MAX_HISTORICAL_BLOCK_HASHES 262144); closed unmerged |
| 3 | 2025-08-06 | corcoranwill | call recording/notes | <https://youtu.be/Eft4K0lGdBo?feature=shared> | leanConsensus (ex-beam) call #6 recording, 3SF resources |
| 4 | 2025-08-06 | corcoranwill | call recording/notes | <https://github.com/ethereum/pm/issues/1448> | leanConsensus call #6 agenda (slides, 3SF-mini repo) |
| 5 | 2025-08-06 | txtiger | spec/EIP | <https://eips.ethereum.org/EIPS/eip-7932> | EIP-7932 (signature-algorithm registry for txs), PQ tx signature context |
| 6 | 2025-08-07 | _shemnon | spec/EIP | <https://eips.ethereum.org/EIPS/eip-6404> | EIP-6404 SSZ transactions |
| 7 | 2025-08-07 | samyxandy | spec/EIP | <https://eips.ethereum.org/EIPS/eip-6493> | EIP-6493 SSZ transaction signature scheme |
| 8 | 2025-08-07 | tersec | spec/EIP | <https://eips.ethereum.org/EIPS/eip-7919> | EIP-7919 Pureth meta-EIP (includes 6404) |
| 9 | 2025-08-07 | tersec | forum post | <https://ethereum-magicians.org/t/glamsterdam-headliner-proposal-pureth/24459> | Magicians: Pureth Glamsterdam headliner proposal |
| 10 | 2025-08-07 | txtiger | spec/EIP | <https://github.com/SirSpudlington/EIPs/blob/4cbe572922fe6aa20b07c8a04e28c4c6f5a8a4f0/EIPS/eip-7932.md> | txtiger draft revision of EIP-7932 aligned with SSZ txs |
| 11 | 2025-08-08 | corcoranwill | tweet | <https://x.com/ReamLabs/status/1953744042031992861> | Ream: "3SF-mini achieved internally" |
| 12 | 2025-08-08 | corcoranwill | call recording/notes | <https://youtu.be/WU6y0sZv_i8?feature=shared> | PQ Interop #4 recording (2025-08-06) |
| 13 | 2025-08-11 | corcoranwill | call recording/notes | <https://github.com/ethereum/pm/issues/1675> | PQ Interop #5 agenda (Aug 13 2025) |
| 14 | 2025-08-12 | wizardofmenlo | spec/EIP | <https://datatracker.ietf.org/doc/draft-ietf-pquip-hbs-state/> | IETF draft on state management for stateful hash-based signatures |
| 15 | 2025-08-12 | tcoratger | repository | <https://github.com/b-wagn/hash-sig/pull/71> | hash-sig: documentation of SignatureScheme trait |
| 16 | 2025-08-13 | unnawut | spec PR | <https://github.com/leanEthereum/leanSpec/pull/8> | unnawut: pq-devnet-0 client specs in markdown incl. networking (merged 2025-08-25) |
| 17 | 2025-08-13 | corcoranwill | HackMD/notes | <https://hackmd.io/s3iZm62MROmFhxfTE66niw?view> | Readiness plan pq-devnet-0: 15 tasks (genesis, keygen, Kurtosis, Dora...) |
| 18 | 2025-08-13 | barnabasbusa | repository | <https://github.com/ethpandaops/ethereum-genesis-generator/pull/228> | ethPandaOps genesis generator: pq-devnet-0 support |
| 19 | 2025-08-13 | barnabasbusa | repository | <https://github.com/ethpandaops/eth-beacon-genesis/pull/35> | eth-beacon-genesis: lean containers |
| 20 | 2025-08-13 | barnabasbusa | repository | <https://github.com/ethpandaops/go-lean-types/pull/1> | go-lean-types: first pq-devnet-0 containers |
| 21 | 2025-08-13 | pk910 | repository | <https://github.com/ethpandaops/eth-beacon-genesis/pull/36> | pk910: lean genesis state generator |
| 22 | 2025-08-14 | Benewagner | repository | <https://github.com/b-wagn/hash-sig/blob/main/src/signature/generalized_xmss/instantiations_poseidon_top_level.rs#L131> | hash-sig instantiation used in early keygen benchmarks |
| 23 | 2025-08-14 | corcoranwill | call recording/notes | <https://github.com/leanEthereum/pm/blob/main/breakout-rooms/leanConsensus/pq-interop/meetings/meeting-05.md> | PQ Interop #5 notes/transcript |
| 24 | 2025-08-15 | corcoranwill | call recording/notes | <https://github.com/ethereum/pm/issues/1690> | PQ Interop #6 agenda |
| 25 | 2025-08-19 | gr3999 | spec PR | <https://github.com/leanEthereum/leanSpec/pull/8/files#r2284520274> | review thread: pick XMSS params and signature size |
| 26 | 2025-08-19 | khovratovich | paper | <https://eprint.iacr.org/2025/1332.pdf#page=11.08> | ePrint 2025/1332 LeanSig technical note |
| 27 | 2025-08-19 | tcoratger | spec PR | <https://github.com/leanEthereum/leanSpec/pull/9> | tcoratger: XMSS spec scaffolding (merged 2025-08-20) |
| 28 | 2025-08-19 | tcoratger | repository | <https://github.com/b-wagn/hash-sig/blob/287517a763edba7e518b0c1ee5beb868f26f1f66/src/signature/generalized_xmss/instantiations_poseidon_top_level.rs#L85> | hash-sig: chosen production instantiation (lifetime 2^32, dim 64, base 8) |
| 29 | 2025-08-19 | unnawut | spec PR | <https://github.com/leanEthereum/leanSpec/pull/9/files#diff-7f9e5d9af3ea8188ef7d2b28735ed2c5dc69095e455954f1ca0345df75973147R56-R64> | tcoratger: XMSS spec scaffolding (merged 2025-08-20) |
| 30 | 2025-08-19 | tcoratger | spec PR | <https://github.com/leanEthereum/leanSpec/pull/9/files#diff-25f559bf3d4410ad1f77f6fadb07949ad6323ecc2b51a9eb3d1dcddd91832216R107-R109> | tcoratger: XMSS spec scaffolding (merged 2025-08-20) |
| 31 | 2025-08-19 | corcoranwill | HackMD/notes | <https://hackmd.io/@willcorcoran/HkgjGSfKlg> | leanSpecs meeting 01 notes (md vs Python spec, executable networking specs) |
| 32 | 2025-08-20 | Klean_b | HackMD/notes | <https://hackmd.io/@bomanaps/HkoenFfYll> | bomanaps: PQ keygen benchmarking report |
| 33 | 2025-08-20 | tcoratger | repository | <https://github.com/b-wagn/hash-sig/blob/287517a763edba7e518b0c1ee5beb868f26f1f66/benches/benchmark_poseidon_top_level.rs#L111C5-L111-L116> | hash-sig benchmark for lifetime 2^32 instantiation |
| 34 | 2025-08-20 | tcoratger | spec PR | <https://github.com/leanEthereum/leanSpec/pull/11> | chain model constants subspec in Python |
| 35 | 2025-08-20 | tcoratger | spec | <https://github.com/leanEthereum/leanSpec/blob/36a137e161a4ed796d0862da2cd47849e068eafb/src/lean_spec/subspecs/poseidon2/permutation.py#L51C5-L51C26> | Poseidon2 permutation spec code |
| 36 | 2025-08-21 | corcoranwill | call recording/notes | <https://github.com/leanEthereum/pm/blob/main/breakout-rooms/leanConsensus/pq-interop/meetings/meeting-06.md> | PQ Interop #6 notes |
| 37 | 2025-08-23 | jveer634 | other | <https://docs.google.com/forms/d/e/1FAIpQLSfMFEJmyVgjLuiipgxprEkiQXwwK3F_PfGbWvU8ZmV6e_ka0A/viewform> | form for L2 interop calendar (off-topic) |
| 38 | 2025-08-23 | jveer634 | call recording/notes | <https://github.com/ethereum/pm/issues/1694> | L2 interop issue (off-topic) |
| 39 | 2025-08-23 | grapebaba | call recording/notes | <https://calendar.google.com/calendar/u/0/embed?src=c_upaofong8mgrmrkegn7ic7hk5s@group.calendar.google.com> | Protocol calendar (PQ interop calls) |
| 40 | 2025-08-25 | unnawut | spec PR | <https://github.com/leanEthereum/leanSpec/pull/9/files#diff-08804a712172c6f21080d7b0e13ffa13bc2789648a62bb41be7b31bbb1934185> | tcoratger: XMSS spec scaffolding (merged 2025-08-20) |
| 41 | 2025-08-25 | unnawut | repository | <https://github.com/b-wagn/hashsig-parameters> | older parameter-calculation scripts (not updated for top-level encoding) |
| 42 | 2025-08-25 | tcoratger | repository | <https://github.com/b-wagn/hashsig-parameters/blob/95a80bcd3ac73f67d9a322a83b2b6819d36a5c66/parameters/common.py#L155> | older parameter-calculation scripts (not updated for top-level encoding) |
| 43 | 2025-08-25 | tcoratger | repository | <https://github.com/b-wagn/hypercube-hashsig-parameters/blob/9b08163f7e916ddbd8676d4d49e60438c891862f/hypercube.py#L341> | hypercube-hashsig-parameters: current parameter/size script |
| 44 | 2025-08-25 | tcoratger | spec PR | <https://github.com/leanEthereum/leanSpec/pull/6> | Poseidon2 round constants (merged 2025-08-25) |
| 45 | 2025-08-25 | tcoratger | repository | <https://github.com/HorizenLabs/poseidon2/blob/main/poseidon2_rust_params.sage> | HorizenLabs script used to generate Poseidon2 constants |
| 46 | 2025-08-25 | Kami_official0531 | repository | <https://github.com/ReamLabs/ream/blob/master/crates/common/consensus/lean/src/lib.rs#L43> | Ream lean process_block (zkVM benchmark question) |
| 47 | 2025-08-25 | tcoratger | spec PR | <https://github.com/leanEthereum/leanSpec/pull/15> | g11tech: devnet0 STF for chaining + 3SF-mini (merged 2025-09-05) |
| 48 | 2025-08-25 | tcoratger | spec | <http://github.com/leanEthereum/leanSpec/blob/main/tests/lean_spec/subspecs/poseidon2/test_permutation.py> | Poseidon2 reference tests |
| 49 | 2025-08-27 | corcoranwill | call recording/notes | <https://github.com/ethereum/pm/issues/1698> | PQ Interop #7 agenda |
| 50 | 2025-08-27 | corcoranwill | repository | <https://github.com/ethereum/nodemonitor> | forkmon/nodemonitor (basis for lean fork monitor) |
| 51 | 2025-08-27 | junsong_eth | repository | <https://github.com/leanEthereum/pm/issues/20> | lean pm issue: fork monitor for lean devnets |
| 52 | 2025-08-27 | tcoratger | spec PR | <https://github.com/leanEthereum/leanSpec/pull/18> | containers subspec in Python |
| 53 | 2025-08-28 | tcoratger | spec PR | <https://github.com/leanEthereum/leanSpec/pull/19> | toy proposer selection |
| 54 | 2025-08-28 | tcoratger | spec PR | <https://github.com/leanEthereum/leanSpec/pull/20> | networking subspec scaffolding (merged 2025-08-29) |
| 55 | 2025-08-29 | parithoshj | repository | <https://github.com/ethpandaops/fusaka-devnets/tree/master/network-configs/devnet-3/metadata> | example of ansible-collected ENR/enode files |
| 56 | 2025-08-29 | grapebaba | repository | <https://github.com/blockblaz/zeam/issues/130> | zeam: CLI to generate ENR from secret key + ip/port |
| 57 | 2025-08-30 | tcoratger | spec PR | <https://github.com/leanEthereum/leanSpec/pull/24> | full XMSS spec (key_gen/sign/verify) in Python |
| 58 | 2025-08-31 | tcoratger | repository | <https://github.com/b-wagn/hash-sig> | reference Rust hash-based signature implementation (later moved to leanSig) |
| 59 | 2025-08-31 | tcoratger | paper | <https://eprint.iacr.org/2025/055.pdf> | ePrint 2025/055 Hash-Based Multi-Signatures for PQ Ethereum |
| 60 | 2025-08-31 | tcoratger | paper | <https://eprint.iacr.org/2025/1332> | ePrint 2025/1332 LeanSig technical note |
| 61 | 2025-08-31 | tcoratger | repository | <https://github.com/Plonky3/Plonky3/tree/main/poseidon2> | Plonky3 Poseidon2 reference code |
| 62 | 2025-08-31 | tcoratger | paper | <https://eprint.iacr.org/2023/323> | ePrint 2023/323 Poseidon2 paper |
| 63 | 2025-08-31 | tcoratger | spec | <https://github.com/leanEthereum/leanSpec/tree/main/docs> | leanSpec docs folder |
| 64 | 2025-08-31 | jih2nn | repository | <https://github.com/ethereum/research/tree/master/3sf-mini> | Vitalik 3SF-mini reference code (basis of lean fork choice) |
| 65 | 2025-08-31 | gr3999 | spec PR | <https://github.com/g11tech/leanSpec/pull/1> | draft fork-choice spec PR (3SF-mini) |
| 66 | 2025-09-01 | tcoratger | spec PR | <https://github.com/leanEthereum/leanSpec/pull/23> | replace SLOTS_PER_EPOCH with JUSTIFICATION_LOOKBACK_SLOTS |
| 67 | 2025-09-02 | corcoranwill | call recording/notes | <https://github.com/ethereum/pm/issues/1712> | PQ Interop #8 agenda |
| 68 | 2025-09-03 | salakhiev | HackMD/notes | <https://hackmd.io/@kamilsa/ry3sOVBLex> | Quadrivium BEAMSIM report: gossipsub vs grid PQ aggregation simulation |
| 69 | 2025-09-03 | corcoranwill | call recording/notes | <https://youtu.be/buacaj50n_Y?si=BnIXBtull-oBm7F4> | PQ Interop #8 recording |
| 70 | 2025-09-04 | gr3999 | spec PR | <https://github.com/leanEthereum/leanSpec/pull/15/commits/f6f9d2773900ba7dea3ffb559956ddf280f98971> | g11tech: devnet0 STF for chaining + 3SF-mini (merged 2025-09-05) |
| 71 | 2025-09-05 | corcoranwill | spec | <https://github.com/leanEthereum/pm/blob/main/breakout-rooms/leanConsensus/pq-interop/pq-devnet-0.md> | pq-devnet-0 high-level plan (QUIC, gossipsub v1.0, 4 s, 3SF-mini) |
| 72 | 2025-09-05 | corcoranwill | repository | <https://github.com/ethereum/pm/blob/master/Network-Upgrade-Archive/Dencun/dencun-pm.md> | Dencun archive folder |
| 73 | 2025-09-05 | corcoranwill | repository | <https://github.com/ethereum/pm/blob/master/Network-Upgrade-Archive/Dencun/devnet-12.md> | Dencun archive folder |
| 74 | 2025-09-05 | corcoranwill | repository | <https://github.com/ethereum/pm/blob/master/Network-Upgrade-Archive/Dencun/> | Dencun archive folder |
| 75 | 2025-09-05 | gr3999 | spec | <https://github.com/leanEthereum/leanSpec/blob/main/docs/client/chain.md#devnet-0-functionality> | leanSpec chain.md devnet-0 scope |
| 76 | 2025-09-05 | corcoranwill | HackMD/notes | <https://notes.ethereum.org/@ethpandaops/epbs-devnet-0> | ePBS devnet template (ethPandaOps) |
| 77 | 2025-09-05 | corcoranwill | spec | <https://github.com/ethereum/consensus-specs/releases/tag/v1.5.0> | consensus-specs release example |
| 78 | 2025-09-05 | corcoranwill | spec | <https://github.com/ethereum/consensus-specs/tree/master/specs> | consensus-specs per-fork folder layout example |
| 79 | 2025-09-05 | corcoranwill | call recording/notes | <https://ethereumfoundation.zoom.us/my/justindrake?pwd=YmprOHJOZWlFQW8wSEVFVEVQanFvQT09> | Zoom link for leanConsensus call |
| 80 | 2025-09-08 | tcoratger | spec PR | <https://github.com/leanEthereum/leanSpec/pull/36> | rainbow staking primitives draft (unmerged) |
| 81 | 2025-09-09 | noopursingh23 | repository | <https://github.com/leanEthereum/pm/issues/40#issue-3361925789> | lean pm issue: devnet visualization app |
| 82 | 2025-09-10 | corcoranwill | call recording/notes | <https://github.com/ethereum/pm/issues/1722> | PQ Interop #9 agenda |
| 83 | 2025-09-10 | corcoranwill | tweet | <https://x.com/corcoranwill/status/1965839443681804306> | summary + recording of PQ Interop #9 |
| 84 | 2025-09-11 | tcoratger | spec | <https://github.com/leanEthereum/leanSpec/tree/main/src/lean_spec/subspecs/ssz> | leanSpec Python source |
| 85 | 2025-09-11 | tcoratger | spec | <https://github.com/leanEthereum/leanSpec/blob/main/src/lean_spec/subspecs/containers/state.py> | leanSpec state + STF |
| 86 | 2025-09-11 | tcoratger | spec PR | <https://github.com/leanEthereum/leanSpec/pull/29> | 3SF fork choice spec (merged 2025-09-13) |
| 87 | 2025-09-12 | corcoranwill | tweet | <https://x.com/tkstanczak/status/1966289852263231921> | shout-out to Ream team |
| 88 | 2025-09-13 | tcoratger | spec | <https://github.com/leanEthereum/leanSpec/tree/main/src/lean_spec> | leanSpec Python source |
| 89 | 2025-09-13 | tcoratger | spec | <https://github.com/leanEthereum/leanSpec/tree/main/tests> | leanSpec tests |
| 90 | 2025-09-16 | corcoranwill | call recording/notes | <https://github.com/ethereum/pm/issues/1728> | PQ Interop #10 agenda |
| 91 | 2025-09-17 | gr3999 | repository | <https://github.com/ethpandaops/eth-beacon-genesis/pull/36#issuecomment-3288340601> | genesis generator review comment |
| 92 | 2025-09-18 | corcoranwill | call recording/notes | <https://youtu.be/JeeFrwmdX8I> | PQ Interop #10 recording |
| 93 | 2025-09-18 | corcoranwill | spec | <https://github.com/leanEthereum/pm/blob/main/breakout-rooms/leanConsensus/pq-interop/pq-interop-pm.md> | PQ Interop PM index (devnet plans, meeting notes and recordings for calls 1-10) |
| 94 | 2025-09-23 | corcoranwill | call recording/notes | <https://github.com/ethereum/pm/issues/1742> | PQ Interop #11 agenda |
| 95 | 2025-09-24 | shariq | HackMD/notes | <https://hackmd.io/xBW8aPcARrajXovUl0Szpw?view> | leanMetrics draft list (from beacon interop metrics) |
| 96 | 2025-10-01 | junsong_eth | repository | <https://github.com/ReamLabs/local-pq-devnet/blob/919e0e06509145579171eea50387f8de3b8dcd24/docker-compose.yml#L8-L22> | Ream local-pq-devnet docker-compose (devnet-0 interop tool) |
| 97 | 2025-10-01 | katya_rz | repository | <https://github.com/leanEthereum/leanMetrics/pull/4> | Devnet-0 metrics |
| 98 | 2025-10-03 | grapebaba | repository | <https://github.com/ethpandaops/eth-client-docker-image-builder/actions/runs/18087107869/job/51459998960> | CI log: zeam image build failure |
| 99 | 2025-10-03 | grapebaba | repository | <https://github.com/ziglang/zig/issues/21792> | Zig HTTP proxy issue |
| 100 | 2025-10-03 | grapebaba | repository | <https://github.com/ziglang/zig/issues/17472> | Zig HTTP issue |
| 101 | 2025-10-03 | asqyzeron | repository | <https://github.com/ethpandaops/eth-client-docker-image-builder/actions/runs/18120923615/job/51565348574#step:4:156> | CI log: wrong branch for image build |
| 102 | 2025-10-03 | barnabasbusa | repository | <https://github.com/ethpandaops/eth-client-docker-image-builder/commit/5b073becf55f56a319b76b20671ef824ce6eaed7> | image builder fix |
| 103 | 2025-10-04 | corcoranwill | tweet | <https://x.com/corcoranwill/status/1974417509773353230> | tweet (devnet progress) |
| 104 | 2025-10-08 | barnabasbusa | repository | <https://github.com/ethpandaops/eth-client-docker-image-builder/actions/runs/18345446030/job/52250946250> | CI log: persisting build failure |
| 105 | 2025-10-11 | gr3999 | spec PR | <https://github.com/leanEthereum/leanSpec/pull/67/files#diff-2125e997632f26307bfecdca904ab86653f70f04d2e3a1041f5d3ad97b422609> | g11tech: devnet-1 containers; all block signatures as naive list; proposer vote bundled with block (merged 2025-10-25) |
| 106 | 2025-10-13 | tcoratger | spec PR | <https://github.com/leanEthereum/leanSpec/pull/74> | remove code from markdown docs; Python is the only spec |
| 107 | 2025-10-14 | tcoratger | spec | <https://github.com/leanEthereum/leanSpec/blob/632a7b78b00bdf2825aba85fe5b4d0f9dd92a2f5/docs/client/forkchoice.md?plain=1#L6> | leanSpec fork choice doc: LMD GHOST |
| 108 | 2025-10-14 | corcoranwill | call recording/notes | <https://github.com/ethereum/pm/issues/1763> | PQ Interop #12 agenda |
| 109 | 2025-10-15 | unnawut | spec | <https://github.com/leanEthereum/leanSpec/blob/main/src/lean_spec/subspecs/chain/config.py> | devnet chain config (single file, no per-devnet config repo) |
| 110 | 2025-10-17 | KolbyML | repository | <https://github.com/KolbyML/compile-hashsig-to-risc0> | repro: hash-sig fails to compile for zkVM (getrandom) |
| 111 | 2025-10-17 | shariqnaiyer | repository | <https://github.com/b-wagn/hash-sig/issues/90> | issue: Plonky3 Poseidon2 getrandom in zkVM |
| 112 | 2025-10-22 | corcoranwill | call recording/notes | <https://github.com/ethereum/pm/issues/1768> | PQ Interop #13 agenda |
| 113 | 2025-10-22 | gr3999 | repository | <https://github.com/blockblaz/lean-quickstart/pull/27> | lean-quickstart: key generation / genesis tooling |
| 114 | 2025-10-22 | corcoranwill | tweet | <https://x.com/sundarpichai/status/1981013746698100811?s=46> | Google quantum announcement tweet |
| 115 | 2025-10-24 | unnawut | tweet | <https://x.com/ReamLabs/status/1981616044537168035> | Ream tweet: devnet-0 wrapped up |
| 116 | 2025-10-24 | unnawut | HackMD/notes | <https://hackmd.io/@reamlabs/ryYUl04Rle> | ReamLabs devnet-0 writeup (gossipsub params the main hurdle) |
| 117 | 2025-10-24 | tcoratger | spec | <https://github.com/leanEthereum/leanSpec> | leanSpec repository |
| 118 | 2025-10-24 | grapebaba | spec | <https://github.com/leanEthereum/leanSpec/blob/main/docs/client/networking.md> | leanSpec networking.md (stub at the time) |
| 119 | 2025-10-24 | jih2nn | spec | <https://github.com/leanEthereum/leanSpec/tree/4b750f2748a3718fe3e1e9cdb3c65e3a7ddabff5> | leanSpec devnet-0 pinned commit |
| 120 | 2025-10-24 | salakhiev | repository | <https://github.com/qdrvm/leanp2p> | Qlean C++ libp2p (modern cpp-libp2p) |
| 121 | 2025-10-24 | salakhiev | repository | <https://github.com/libp2p/cpp-libp2p/> | cpp-libp2p |
| 122 | 2025-10-24 | corcoranwill | tweet | <https://x.com/corcoranwill/status/1981729293727043864> | tweet (devnet-0) |
| 123 | 2025-10-28 | arxis75 | call recording/notes | <https://www.youtube.com/watch?v=OkVYJx1iLNs> | YouTube video (no context given) |
| 124 | 2025-10-29 | corcoranwill | call recording/notes | <https://github.com/ethereum/pm/issues/1779> | PQ Interop #14 agenda |
| 125 | 2025-10-29 | junsong_eth | forum post | <https://ethresear.ch/t/the-paths-of-least-resistance-introducing-wfr-gossip/22671> | ethresear.ch WFR-Gossip (latency-aware forwarding) |
| 126 | 2025-10-29 | salakhiev | forum post | <https://ethresear.ch/t/selecting-optimal-outbound-neighbors-soon-for-fast-bandwidth-efficient-propagation-in-p2p-networks/23358/1> | ethresear.ch SOON: forward to fastest outbound neighbours |
| 127 | 2025-11-05 | corcoranwill | call recording/notes | <https://github.com/ethereum/pm/issues/1794> | PQ Interop #15 agenda (with #14 minutes) |
| 128 | 2025-11-05 | corcoranwill | call recording/notes | <https://ethereumfoundation.zoom.us/j/4840114962?pwd=S8FArsXkTutjZDmVohZ7b0VOCaY4An.1> | Zoom link for PQ Interop |
| 129 | 2025-11-12 | gr3999 | tweet | <https://x.com/zeamETH/status/1988523572298645755> | Zeam tweet |
| 130 | 2025-11-12 | gr3999 | call recording/notes | <https://github.com/ethereum/pm/issues/1796> | PQ Interop #16 agenda (with #15 minutes) |
| 131 | 2025-11-12 | justindrake | call recording/notes | <https://ethereumfoundation.zoom.us/j/8286061638?pwd=YmprOHJOZWlFQW8wSEVFVEVQanFvQT09> | Zoom link (Justin Drake room) |
| 132 | 2025-11-12 | shariqnaiyer | call recording/notes | <https://youtu.be/WaNgzP3OlWk?si=9CIgByVDRpOthWby> | YouTube video (PQ promo) |
| 133 | 2025-11-13 | salakhiev | repository | <https://github.com/qdrvm/qlean-mini/pull/31> | Qlean devnet-1 spec updates PR |
| 134 | 2025-11-13 | unnawut | spec | <https://github.com/leanEthereum/leanSpec/blob/4b750f2748a3718fe3e1e9cdb3c65e3a7ddabff5/docs/client/chain.md#operations> | devnet-0 markdown process_attestations (reference for fix) |
| 135 | 2025-11-13 | unnawut | spec PR | <https://github.com/leanEthereum/leanSpec/pull/160> | fix: align process_attestations() with intended spec (merged 2025-11-18) |
| 136 | 2025-11-15 | uink45 | repository | <https://github.com/blockblaz/lean-quickstart?tab=readme-ov-file#verifying-keys> | lean-quickstart key format (JSON) |
| 137 | 2025-11-15 | ch4r10t33r | repository | <https://github.com/blockblaz/lean-quickstart/blob/main/local-devnet/genesis/validator-config.yaml> | lean-quickstart validator-config.yaml |
| 138 | 2025-11-15 | corcoranwill | other | <https://t.me/+jC1NjvzXTekwYWFh> | Telegram PQ channel invite (source of bridged messages) |
| 139 | 2025-11-17 | Benewagner | repository | <https://github.com/leanEthereum/leanSig> | leanSig repo (hash-sig moved to leanEthereum org) |
| 140 | 2025-11-25 | corcoranwill | call recording/notes | <https://github.com/ethereum/pm/issues/1814> | PQ Interop #17 agenda |
| 141 | 2025-11-28 | gr3999 | tweet | <https://x.com/zeamETH/status/1994402317903552962> | Zeam tweet (devnet-1) |
| 142 | 2025-11-28 | gr3999 | tweet | <https://x.com/ReamLabs/status/1994293885477245378> | Ream tweet (devnet-1) |
| 143 | 2025-12-01 | unnawut | repository | <https://github.com/leanEthereum/leanMetrics/pull/6> | PQ signature signing/verification metrics |
| 144 | 2025-12-01 | corcoranwill | call recording/notes | <https://github.com/ethereum/pm/issues/1828> | PQ Interop #18 agenda (with #17 minutes) |
| 145 | 2025-12-03 | unnawut | repository | <https://github.com/leanEthereum/pm/pull/48/files> | pq-devnet-2 plan (400 validators) |
| 146 | 2025-12-03 | unnawut | repository | <https://github.com/leanEthereum/leanMultisig?tab=readme-ov-file#xmss-aggregation> | leanMultisig README: XMSS aggregation benchmark (~400 sig/s then) |
| 147 | 2025-12-04 | uink45 | repository | <https://github.com/blockblaz/lean-quickstart/blob/main/client-cmds/lantern-cmd.sh> | Lantern command line in lean-quickstart |
| 148 | 2025-12-08 | katya_rz | repository | <https://github.com/leanEthereum/leanMetrics/pull/8> | client interop Grafana dashboard |
| 149 | 2025-12-09 | gr3999 | repository | <https://github.com/ch4r10t33r> | GitHub profile (infra access) |
| 150 | 2025-12-09 | gr3999 | repository | <https://github.com/ch4r10t33r.keys> | GitHub SSH keys (infra access) |
| 151 | 2025-12-09 | unnawut | repository | <https://github.com/syjn99/leanView> | leanView minimal lean block explorer |
| 152 | 2025-12-10 | corcoranwill | call recording/notes | <https://github.com/ethereum/pm/issues/1840> | PQ Interop #19 agenda (with #18 minutes) |
| 153 | 2025-12-10 | uink45 | repository | <https://github.com/blockblaz/lean-quickstart/pull/67> | Lantern prebuilt docker image |
| 154 | 2025-12-12 | katya_rz | spec | <https://github.com/leanEthereum/leanSpec/blob/main/src/lean_spec/subspecs/forkchoice/store.py#L251-L253> | forkchoice store: attestation source (block vs gossip) |
| 155 | 2025-12-12 | katya_rz | repository | <https://github.com/leanEthereum/leanMetrics/pull/15> | is_from_block label for attestation metrics |
| 156 | 2025-12-15 | ch4r10t33r | repository | <https://github.com/leanEthereum/pm/issues/50> | Qlean OOM on long-running devnet |
| 157 | 2025-12-17 | corcoranwill | call recording/notes | <https://github.com/ethereum/pm/issues/1847> | PQ Interop #20 agenda (with #19 minutes) |
| 158 | 2025-12-17 | salakhiev | HackMD/notes | <https://hackmd.io/@kamilsa/rJl-K-WeQ-g> | Qlean Shadow report: devnet-1 attestation/block propagation 64-256 nodes |
| 159 | 2025-12-19 | corcoranwill | other | <https://luma.com/fort_mode> | PQ day "Fort Mode" event (Cannes) |
| 160 | 2025-12-23 | katya_rz | repository | <https://github.com/leanEthereum/leanMetrics/pull/16> | node info / reorg metrics (draft) |
| 161 | 2025-12-24 | uink45 | repository | <https://github.com/blockblaz/lean-quickstart/blob/main/client-cmds/lantern-cmd.sh#L38> | Lantern debug-log flag in lean-quickstart |
| 162 | 2025-12-25 | turuslan | repository | <https://github.com/qdrvm/qlean-mini/pull/50> | Qlean sync branch |
| 163 | 2025-12-25 | turuslan | repository | <https://github.com/blockblaz/zeam/blob/03e19111c28cc134482351940537d93b296bd444/rust/libp2p-glue/src/req_resp/inbound_protocol.rs#L76-L92> | zeam req/resp: expects response status byte |
| 164 | 2025-12-25 | turuslan | repository | <https://github.com/ReamLabs/ream/blob/f8f1a8b0ac6d1c3b9a2b7d97f6173adba0550aa2/crates/networking/p2p/src/req_resp/inbound_protocol.rs#L133-L139> | ream req/resp: expects response status byte |
| 165 | 2025-12-25 | turuslan | spec | <https://github.com/leanEthereum/leanSpec/blob/5eb470832733e26087c633081b51f875fc4c7102/src/lean_spec/subspecs/networking/reqresp/message.py#L80-L83> | leanSpec BlocksByRoot response = list of blocks |
| 166 | 2025-12-25 | turuslan | repository | <https://github.com/blockblaz/zeam/blob/03e19111c28cc134482351940537d93b296bd444/pkgs/network/src/interface.zig#L346-L347> | zeam BlocksByRoot response = single block |
| 167 | 2025-12-25 | turuslan | repository | <https://github.com/ReamLabs/ream/blob/f8f1a8b0ac6d1c3b9a2b7d97f6173adba0550aa2/crates/networking/p2p/src/req_resp/lean/messages/mod.rs#L39-L41> | ream BlocksByRoot response = single block |
| 168 | 2025-12-26 | grapebaba | spec | <https://github.com/ethereum/consensus-specs/blob/master/specs/phase0/p2p-interface.md#reqresp-interaction> | beacon phase0 req/resp framing (reused by zeam/ream) |
| 169 | 2026-01-06 | corcoranwill | call recording/notes | <https://github.com/ethereum/pm/issues/1850> | PQ Interop #21 agenda (with #20 minutes) |
| 170 | 2026-01-07 | gr3999 | spec PR | <https://github.com/leanEthereum/leanSpec/pull/258> | fix process_attestations source/target check bug |
| 171 | 2026-01-09 | Benewagner | paper | <https://eprint.iacr.org/2026/016.pdf> | ePrint 2026/016 Aborting Random Oracles (framework for proving-friendly leanSig encodings) |
| 172 | 2026-01-09 | TomasGruner | other | <https://t.me/ethlambda_client> | ethlambda Telegram |
| 173 | 2026-01-13 | sauliusgr | tweet | <https://x.com/grandineio/status/2011057996172767568?s=46> | Grandine announces a lean client |
| 174 | 2026-01-14 | corcoranwill | call recording/notes | <https://www.youtube.com/watch?v=AeCY-vabyuY&list=PLJqWcTqh_zKF_Q9HNXBLW_AtktsjToTIu> | YouTube playlist of PQ Interop calls |
| 175 | 2026-01-19 | corcoranwill | call recording/notes | <https://www.youtube.com/playlist?list=PLJqWcTqh_zKF_Q9HNXBLW_AtktsjToTIu> | YouTube playlist of PQ Interop calls |
| 176 | 2026-01-19 | corcoranwill | call recording/notes | <https://github.com/ethereum/pm/issues/1880> | PQ Interop #23 agenda (with #22 minutes) |
| 177 | 2026-01-21 | corcoranwill | other | <https://t.me/+DInGSHzyFZg2ZTdh> | consolidated PQ Interop Telegram supergroup |
| 178 | 2026-02-15 | jasper.the.friendly.ghost | paper | <https://www.preprints.org/manuscript/202510.1649> | preprint claiming a quantum result (dismissed) |
| 179 | 2026-02-25 | wolovim | call recording/notes | <https://forkcast.org/calls/pqi/028> | Forkcast summary PQ Interop #28 |
| 180 | 2026-03-04 | wolovim | call recording/notes | <https://forkcast.org/calls/pqi/029> | Forkcast summary PQ Interop #29 |
| 181 | 2026-03-04 | wolovim | call recording/notes | <https://forkcast.org/calls/pqts/003> | Forkcast summary PQ tx signatures #3 |
| 182 | 2026-03-11 | wolovim | call recording/notes | <https://forkcast.org/calls/pqi/030/> | Forkcast summary PQ Interop #30 |
| 183 | 2026-03-25 | dionysuzx | call recording/notes | <https://forkcast.org/calls/pqi/033> | Forkcast summary PQ Interop #33 |
| 184 | 2026-04-01 | dionysuzx | call recording/notes | <https://forkcast.org/calls/pqts/005> | Forkcast summary PQ tx signatures #5 |
| 185 | 2026-04-08 | yorickdowne | forum post | <https://community.letsencrypt.org/t/post-quantum-crypto-roadmap/245173> | Lets Encrypt post-quantum roadmap |
| 186 | 2026-04-08 | wolovim | call recording/notes | <https://forkcast.org/calls/pqi/034> | Forkcast summary PQ Interop #34 |
| 187 | 2026-04-15 | dionysuzx | call recording/notes | <https://forkcast.org/calls/pqi/035> | Forkcast summary PQ Interop #35 |
| 188 | 2026-04-15 | dionysuzx | call recording/notes | <https://forkcast.org/calls/pqts/006> | Forkcast summary PQ tx signatures #6 |
| 189 | 2026-05-06 | dionysuzx | call recording/notes | <https://forkcast.org/calls/pqi/038> | Forkcast summary PQ Interop #38 |
| 190 | 2026-05-13 | dionysuzx | call recording/notes | <https://forkcast.org/calls/pqi/039> | Forkcast summary PQ Interop #39 |
| 191 | 2026-05-13 | dionysuzx | call recording/notes | <https://forkcast.org/calls/pqts/008> | Forkcast summary PQ tx signatures #8 |
| 192 | 2026-06-24 | emile17 | repository | <https://github.com/leanEthereum/leanVM/blob/main/misc/images/fancy-aggregation.png> | leanVM aggregation size/time table (256 KiB / 128 KiB aggregates) |
| 193 | 2026-06-24 | emile17 | repository | <https://github.com/leanEthereum/leanVM/blob/3ed1241b5e9c10d88764c2f4f453b0d5e5e4d4f4/tests/test_multisignatures.rs#L121> | leanVM test: aggregating aggregates over different messages |
| 194 | 2026-06-24 | emile17 | tweet | <https://x.com/EliBenSasson/status/1332057814131494917?s=20> | StarkWare "ziggy" hash-preimage STARK signature (~10 KiB) |
| 195 | 2026-07-29 | wolovim | call recording/notes | <https://forkcast.org/calls/pqi/049> | Forkcast summary PQ Interop #49 |
| 196 | 2026-08-19 | wolovim | call recording/notes | <https://forkcast.org/calls/pqts/013> | Forkcast summary PQ tx signatures #13 |
| 197 | 2026-09-02 | wolovim | call recording/notes | <https://forkcast.org/calls/pqts/014/> | Forkcast summary PQ tx signatures #14 |
| 198 | 2026-09-16 | dhanush0512 | call recording/notes | <https://eipsinsight.com/calls/pqts/015> | EIPsInsight page PQ tx signatures #15 |
| 199 | 2026-09-16 | wolovim | call recording/notes | <https://forkcast.org/calls/pqts/015/?summary=notes> | Forkcast summary PQ tx signatures #15 |
| 200 | 2026-09-30 | tomaj2 | tweet | <https://x.com/ethlambda_lean/status/2105304986930536626> | ethlambda adds Ethereum mainnet (beacon) support |
| 201 | 2026-09-30 | wolovim | call recording/notes | <https://forkcast.org/calls/pqts/016/?summary=notes> | Forkcast summary PQ tx signatures #16 |

## 9. Not verified

This section was not written. Treat every claim above that is attributed only to a Discord message as "said in the channel", and check it against the specification or the linked source before stating it as a fact.
