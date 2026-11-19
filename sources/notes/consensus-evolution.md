# Consensus evolution: from Gasper to PQ-Gasper and PQ-DC

## 1. Scope

This file covers how Ethereum's consensus protocol has changed and is planned to change: Gasper as shipped (LMD-GHOST + Casper FFG), its attacks and fixes, the research line toward faster finality (SSF, Goldfish, RLMD-GHOST, 3SF, 3SF-mini, decoupled consensus / Goldilocks), and the two post-quantum candidates that the consensus-specs repository calls **PQ-Gasper** and **PQ-DC** (Nov 2026). The focus is on what each design demands from the network: how many messages, how big, by when. Research date: 2026-11-18.

**Answer to the key question (names).** Both names are real and come from the `ethereum/consensus-specs` repository:

- **PQ-Gasper** = the `pq` feature branch of consensus-specs (`specs/_features/pq/`), written by Justin Traglia starting 2026-11-10 ("Add PQ feature replacing BLS with XMSS signatures"). It keeps Gasper unchanged and swaps BLS for leanXMSS signatures plus STARK aggregation. Head commit read: `ee867e912a7c4c47229e08332db7c5c9c4f4b129` (2026-11-17). Saved copy: `sources/raw/consensus-evolution/spec-pq-gasper/`.
- **PQ-DC** = the `pq-dc` branch, a single commit on top of `pq` by terence (Terence Tsao, Prysm/Offchain Labs), `bde2349e1e86763aed845e8a064cb22805628e0c`, 2026-11-17, titled **"Replace PQ-Gasper with decoupled consensus in the PQ specs"**. It ports EIP-8453 "Decoupled Consensus" into the PQ feature. Commit message: "The aggregation load of PQ-Gasper looks infeasible within a slot." Saved copy: `sources/raw/consensus-evolution/spec-pq-dc/`.
- "DC" = **Decoupled Consensus**, EIP-8453 (draft, PR ethereum/EIPs#12566, 2026-10-21), authors Francesco D'Amato, Roberto Saltini, Yann Vonlanthen, Mikhail Kalinin, Ben Edgington. Its available-chain protocol is called **Goldilocks** ("Goldfish with locks, composed with a finality gadget", Cambridge workshop slides, Oct 2026).
- The same pair of names appears in prose in the Ethlabs post "pqai27" (ethereum-magicians topic 30351, Nov 2026: "pq decoupled consensus or pq Gasper is the biggest open question"; "If pq-dc is chosen, the CL specs need to be finalized still") and in Potuz's blog "My Thoughts on the PQ Roadmap" (2026-11-09: "PQ + Gasper", "DC").

PQ-DC is post-quantum decoupled consensus (finality decoupled from the slot-by-slot available chain), contrasted with PQ-Gasper (keep the Gasper structure, change only the signatures).

Branch commits read (all in `ethereum/consensus-specs`, shallow clones under `sources/_clones/`):

| Branch | Head commit | Date | What it contains |
|---|---|---|---|
| `pq` | `ee867e912a7c4c47229e08332db7c5c9c4f4b129` | 2026-11-17 | PQ-Gasper: `specs/_features/pq/{beacon-chain,fork,fork-choice,p2p-interface,validator,builder}.md`, built on `specs/_features/eip8483/` (PQ key registration), built on Gloas. 18 commits ahead of master, all by Justin Traglia, first on 2026-11-10. |
| `pq-dc` | `bde2349e1e86763aed845e8a064cb22805628e0c` | 2026-11-17 | PQ-DC: same file set, `pq` + EIP-8453 merged in (terence). |
| `decoupled-consensus` | `0f4fa3ffdd26ec083ff4dba65645d81433178413` | 2026-11-02 | Non-PQ EIP-8453 spec (`specs/_features/eip8453/`), built on Heze; fork-choice added by Mikhail Kalinin in PR #5791 (2026-11-01). |
| `dc-optimistic-confirmation` | `259b6c738c564bdac7da3d779dba13434531b005` | 2026-11-08 | `decoupled-consensus` + terence's "Update EIP-8453 fast and slow lock rules" and "Add EIP-8453 optimistic confirmation before the support cutoff". Saved copy: `sources/raw/consensus-evolution/spec-eip8453/`. |
| `dc-lock-updates` | `10d0ae4a` (short) | 2026-11-07 | intermediate branch with the lock-rule update only. |

Note: EIP-8453's text links to `specs/_features/dc` on the `decoupled-consensus` branch; that path no longer exists, the folder is `specs/_features/eip8453`.

## 2. Timeline

Abbreviations: ER = ethresear.ch topic; EM = ethereum-magicians topic; CS = consensus-specs; raw = `sources/raw/consensus-evolution/`.

| Date | Event | Source |
|---|---|---|
| 2020-03-06 | "Combining GHOST and Casper" (Gasper paper), Buterin et al. | https://arxiv.org/abs/2003.03052 (raw `papers/arxiv_abstracts.md`) |
| 2020-09-10 | Ebb-and-flow protocols / availability-finality dilemma (Neu, Tas, Tse); balancing attack on Gasper posted 2020-10-06 | https://arxiv.org/abs/2009.04987 ; ER 8079 |
| 2020-12 | Beacon chain genesis with Gasper (12 s slots, 32-slot epochs) | Edgington blog "Upgrading Finality 1" (raw `cefblog_upgrading-finality-edition-1.md`) |
| 2021-02-03 | "Low-cost attacks on Ethereum 2.0 by sub-1/3 stakeholders" (Neuder et al.) | https://arxiv.org/abs/2102.02247 |
| 2021-10-19 | "Three Attacks on Proof-of-Stake Ethereum" (ex-ante reorg, sandwich, balancing variants) | https://arxiv.org/abs/2110.10086 |
| 2022-01-24 | "Balancing Attack: LMD Edition" and "Avalanche Attack on PoS GHOST" | ER 11853, ER 11854 |
| 2022-03-08 | CS PR #2845 "Remove equivocating validators from fork choice consideration" merged (equivocation discounting) | https://github.com/ethereum/consensus-specs/pull/2845 |
| 2022-09-07 | Goldfish paper (D'Amato, Neu, Tas, Tse); view-merge proposal ER 13739 (2022-09-21) | https://arxiv.org/abs/2209.03255 |
| 2022 | Vitalik, "Paths toward single slot finality" | https://notes.ethereum.org/@vbuterin/single_slot_finality (not fetched; cited via ER 22856 and Edgington blog) |
| 2023-02-22/24 | RLMD-GHOST; "A Simple Single Slot Finality Protocol" (D'Amato, Zanolini) | https://arxiv.org/abs/2302.11326 ; https://arxiv.org/abs/2302.12745 |
| 2023-07-24 | CS PR #3446 EIP-6914 update of equivocating indices | https://github.com/ethereum/consensus-specs/pull/3446 |
| 2023-12-27 | "Sticking to 8192 signatures per slot post-SSF" (Vitalik) | ER 17989 (raw `er_17989.md`) |
| 2024-03 (Electra, shipped 2025) | EIP-7251 MaxEB (consolidation to 2048 ETH) and EIP-7549 (committee index outside signature) | raw `eips/eip-7251.md`, `eips/eip-7549.md` |
| 2024-05-01 | Fast Confirmation Rule paper (Saltini, Kalinin, Zanolini, D'Amato, Asgaonkar, Zhang) | https://arxiv.org/abs/2405.00549 |
| 2024-06-28 | Orbit SSF (validator-set rotation) | ER 19928 |
| 2024-11-01/06 | 3-Slot-Finality paper and ER post | https://arxiv.org/abs/2411.00558 ; ER 20927 |
| 2025-03-31 | "Paths to SSF revisited" (Barnabé Monnot) | ER 22052 |
| 2025-07-30 / 08-08 | Vitalik, "LMD GHOST with ~256 validators and a fast-following finality gadget" (decoupling idea) | ER 22856 |
| 2025-08 | Minimmit paper (Chou, Lewis-Pye, O'Grady; Commonware/LSE), n ≥ 5f+1, 2-round finality | https://arxiv.org/abs/2508.10862 (search result only) |
| 2026-01 | Strawmap originates at an EF workshop | strawmap.org FAQ (raw `strawmap_page_2026-11-18.md`) |
| 2026-01-07 | Majorum (ebb-and-flow with dynamic quorums) | https://arxiv.org/abs/2601.03862 |
| 2026-03-17 | EIP-8198 Quick Slots created (12 s -> 10 s, `SLOT_DURATION_SCHEDULE`) | raw `eips/eip-8198.md` |
| 2026-03-18 | Luca Zanolini, "Why Ethereum Needs a Dynamically Available Protocol" | ER 24418 |
| 2026-03-28 | Francesco D'Amato, "Unblocking faster finality with decoupled consensus" (Goldfish + stabilization gadget + FFG) | ER 24527 |
| 2026-04-16 | CS PR #4747 Fast Confirmation Rule merged into the specs (`specs/phase0/fast-confirmation.md`, Gloas version too) | https://github.com/ethereum/consensus-specs/pull/4747 |
| 2026-05-11 | Ben Edgington, "Upgrading Finality 1: Decoupling Consensus" (EF blog) | https://consensus.ethereum.foundation/blog/upgrading-finality-edition-1 |
| 2026-06-07 | EIP-8292 Post-Quantum Attestation Aggregators (draft) | raw `eips/eip-8292.md` |
| 2026-07-27/30 | ACD Discord debate: Matthew Keil (PQ first, DC before short slots) vs Barnabé Monnot (PQ heartbeat targeted for J*, 10 s slots in Hegotá) | Discord `allcoredevs/2026.md` 2026-07-27, 2026-07-30 |
| 2026-10-13..15 | EF Fast Finality Workshop, Cambridge (DC design, Goldilocks, DC networking, PQ networking) | https://consensus.ethereum.foundation/cambridge/ (raw `cef_cambridge.md`) |
| 2026-10-21 | EIP-8453 "Decoupled Consensus" draft PR #12566; EM 30045 discussion opened 10-22 | raw `eip-8453_decoupled_consensus_draft.md` |
| 2026-11-01 | CS PR #5791 "Add initial fork choice specs for decoupled consensus" (Kalinin) | branch `decoupled-consensus` |
| 2026-11-02 | Strawmap update: decoupled consensus in I* (2028), PQ attestations / leanXMSS in J* (2028-29), quick slots in J* | raw `strawmap_2026-11-02_text_positions.tsv` |
| 2026-11-07/08 | terence: EIP-8453 fast/slow lock rules; optimistic confirmation | branches `dc-lock-updates`, `dc-optimistic-confirmation` |
| 2026-11-09 | Potuz, "My Thoughts on the PQ Roadmap": ship PQ + Gasper first if viable, DC later | https://www.potuz.net/posts/pq/ (raw `potuz_pq.md`) |
| 2026-11-10 | Justin Traglia starts CS `pq` branch: "Add PQ feature replacing BLS with XMSS signatures" (= PQ-Gasper) | `gh api repos/ethereum/consensus-specs/compare/master...pq` |
| ~2026-11-11 (post shows 11-17, edited) | Ethlabs (caspar), "pqai27": pq consensus in Hegotá, either PQ Gasper or PQ decoupled consensus; withdraw quick slots from Hegotá | EM 30351 (raw `em_30351_pqai27.md`) |
| 2026-11-17 | `pq` branch: "Reduce attestation committees per slot from 64 to 16", "Select aggregators deterministically with aggregation committees", "Propagate only aggregates with more attesting balance" | CS branch `pq` log |
| 2026-11-17 | `pq-dc` branch: "Replace PQ-Gasper with decoupled consensus in the PQ specs" (terence) | commit `bde2349e` |

## 3. How it works

### 3.1 Gasper as shipped (mainnet since Dec 2020)

Sources: Gasper paper (arXiv 2003.03052); consensus-specs master `2ea9d96` (2026-11-17), files `specs/phase0/beacon-chain.md`, `specs/phase0/fork-choice.md` (saved as raw `gasper/phase0-fork-choice.md`), `specs/phase0/validator.md`, `specs/phase0/p2p-interface.md`, `specs/altair|bellatrix|electra|gloas/*`.

**Structure.** Gasper = LMD-GHOST fork choice + Casper FFG finality gadget, coupled through one message, the attestation. `AttestationData` carries `slot`, `index`, `beacon_block_root` (LMD-GHOST head vote), `source` and `target` (FFG checkpoints). Edgington: "the attestation contains both the short timescale LMD GHOST vote and the long timescale Casper FFG votes" (raw `cefblog_upgrading-finality-edition-1.md`).

**Time.** `SLOT_DURATION_MS = 12000`, `SLOTS_PER_EPOCH = 32` (phase0 beacon-chain.md). Pre-Gloas duty deadlines (phase0 validator.md): `ATTESTATION_DUE_BPS = 3333` (~4 s), `AGGREGATE_DUE_BPS = 6667` (~8 s). Gloas (ePBS) moves them: `ATTESTATION_DUE_BPS_GLOAS = 2500` (3 s), `AGGREGATE_DUE_BPS_GLOAS = 5000` (6 s), `PAYLOAD_DUE_BPS = 5000`, `PAYLOAD_ATTESTATION_DUE_BPS = 7500` (9 s) (gloas/validator.md lines 43-48). Gloas PTC: `PTC_SIZE = 512` (gloas/beacon-chain.md). Heze FOCIL: `INCLUSION_LIST_COMMITTEE_SIZE = 16`, `INCLUSION_LIST_DUE_BPS = 7500` (heze/beacon-chain.md, heze/fork-choice.md).

**Committees.** Every active validator attests once per epoch. Each slot has `max(1, min(MAX_COMMITTEES_PER_SLOT, active // SLOTS_PER_EPOCH // TARGET_COMMITTEE_SIZE))` committees, with `MAX_COMMITTEES_PER_SLOT = 64`, `TARGET_COMMITTEE_SIZE = 128`, `MAX_VALIDATORS_PER_COMMITTEE = 2048`. At ~1M validators that is 64 committees per slot of ~490 members, i.e. ~30,000 attestations per slot (Vitalik ER 22856: "~30,000 per slot"; Potuz: "We broadcast 30K of them"). Aggregation: `TARGET_AGGREGATORS_PER_COMMITTEE = 16`, self-selected with a BLS `selection_proof`; `ATTESTATION_SUBNET_COUNT = 64`, `SUBNETS_PER_NODE = 2`, `EPOCHS_PER_SUBNET_SUBSCRIPTION = 256` (phase0 p2p-interface.md). Two stages: single attestations on `beacon_attestation_{subnet_id}`, then aggregates on the global `beacon_aggregate_and_proof` topic, then the proposer. Since Electra (EIP-7549) the committee index sits outside the signed data and a block carries up to `MAX_ATTESTATIONS_ELECTRA = 8` on-chain aggregates spanning committees. A BLS signature is 96 bytes and any number of signatures over one message aggregate to 96 bytes (EIP-8292 motivation).

**Finality.** A checkpoint is justified when attestations from at least 2/3 of total active balance link a justified source to it. `weigh_justification_and_finalization` keeps 4 justification bits (`JUSTIFICATION_BITS_LENGTH = 4`) and finalizes in the k=1 case (two consecutive justified epochs) and the k=2 case. Best-case time to finality is 2 epochs = 64 slots = 12.8 min. Edgington computes 768 s minimum and 960 s expected for a transaction (raw `cefblog_upgrading-finality-edition-1.md`). The DC overview slides give "Best Case 64 blocks = 13 minutes, Average Case 80 blocks = 16 minutes" (raw `cambridge_slides_decoupled-consensus-overview.txt`).

**Slashing and safety.** Casper FFG rules: no double vote (two different attestations with the same target epoch) and no surround vote (`is_slashable_attestation_data`, phase0). Accountable safety: two conflicting finalized checkpoints imply at least 1/3 of stake provably broke a rule (Gasper paper; the DC slides restate it as "2/3 + 2/3 - 1 = 1/3"). Plausible liveness: honest validators can always continue voting without being slashed.

**Inactivity leak.** If finality is delayed more than `MIN_EPOCHS_TO_INACTIVITY_PENALTY = 4` epochs, inactive validators' scores grow by `INACTIVITY_SCORE_BIAS = 4` per missed epoch and fall by `INACTIVITY_SCORE_RECOVERY_RATE = 16` per leak-free epoch. The penalty divides by `INACTIVITY_SCORE_BIAS * INACTIVITY_PENALTY_QUOTIENT_BELLATRIX` (quotient `2**24`) (altair and bellatrix beacon-chain.md). This lets the online stake regain a 2/3 quorum during a long partition. Weak subjectivity follows: a node offline longer than the weak-subjectivity period must obtain a recent checkpoint out of band (`specs/phase0/weak-subjectivity.md`; Gloas has its own `weak-subjectivity.md`).

**Fork choice today** (`specs/phase0/fork-choice.md`): start at the justified checkpoint, run LMD-GHOST over each validator's latest message weighted by effective balance (`get_attestation_score`), skipping `store.equivocating_indices`, plus a proposer boost on the current timely block. `get_weight` = attestation score + `get_proposer_score` if the node is an ancestor of `store.proposer_boost_root`, where `compute_proposer_score = calculate_committee_fraction(state, PROPOSER_SCORE_BOOST)`.

### 3.2 Attacks on Gasper and the fixes

| Attack | Source | Mechanism (one line) | Fix in spec | Status |
|---|---|---|---|---|
| Balancing attack | Neu, Tas, Tse, ER 8079 (2020-10) and arXiv 2009.04987 | adversary releases votes so honest validators split evenly between two forks and finality stalls; exploits that honest views differ at vote time | proposer boost (reduces it); fully addressed only by view-merge or vote expiry | proposer boost shipped; view-merge not shipped |
| LMD balancing edition | ER 11853 (2022-01) | same idea under the LMD latest-message rule, using equivocating votes | equivocation discounting: `store.equivocating_indices`, `on_attester_slashing` (PR #2845, 2022-03; EIP-6914 PR #3446, 2023-07) | shipped |
| Avalanche attack | ER 11854 (2022-01) | withheld subtrees of adversarial blocks released to outweigh the honest chain under GHOST | proposer boost and equivocation discounting mitigate | partly mitigated |
| Ex-ante reorg, sandwich reorg | Schwarz-Schilling et al., arXiv 2110.10086 (2021-10) | adversarial proposer withholds a block and uses own or withheld votes to orphan the next honest block | proposer boost, `PROPOSER_SCORE_BOOST = 40` (percent of one slot committee's weight) | shipped |
| Late blocks / honest ex-post reorgs | same family | proposer may reorg a late, weak head | `get_proposer_head` with `REORG_HEAD_WEIGHT_THRESHOLD = 20`, `REORG_PARENT_WEIGHT_THRESHOLD = 160`, `REORG_MAX_EPOCHS_SINCE_FINALIZATION = 2`, `PROPOSER_REORG_CUTOFF_BPS = 1667` (phase0 fork-choice.md lines 132-145); Gloas variant PR #5348 (2026-06) | specified; clients implement it as an optional rule |
| Bouncing and FFG/GHOST interface attacks; sub-1/3 attacks | Neuder et al., arXiv 2102.02247 | justification "bounces" between forks; fork choice and FFG disagree | unrealized justification / pull-up tips: `compute_pulled_up_tip`, `store.unrealized_justifications`, `update_unrealized_checkpoints` (phase0 fork-choice.md lines 517, 765) | shipped |
| Withheld-vote accumulation (root cause) | Goldfish paper 2209.03255; ER 24527 | LMD keeps latest votes forever, so an adversary "can accumulate votes across many slots and use them to reorg the chain later" (D'Amato, ER 24527) | vote expiry + view-merge (ER 13739) | only in DC / Goldilocks (proposed) |

Confirmation without finality: the Fast Confirmation Rule (arXiv 2405.00549; spec `specs/phase0/fast-confirmation.md` and `specs/gloas/fast-confirmation.md`, merged in PR #4747 on 2026-04-16) assumes "attestations created by honest validators in any slot are received by the end of that slot" and uses `CONFIRMATION_BYZANTINE_THRESHOLD = 25` (percent). Edgington: under normal conditions it confirms in "about 13 seconds", but it is "not tolerant of network delays, and is not backed by economic security" (raw `cefblog_upgrading-finality-edition-1.md`).

Edgington on the GHOST/FFG interface: "The interaction between LMD GHOST and Casper FFG has been a rich source of issues, requiring various fixes and hacks over time, and remains more complex and less secure than we would desire." And: "The source of many issues is the ability of an attacker to store up attestations and release them at strategic times of their own choosing." (same file, section "Skeletons in the Closet").

### 3.3 Why Gasper is hard to keep

- **Vote volume per slot.** About 30,000 attestations per slot today, each needing two gossip stages (subnet, then global aggregate). Vitalik (ER 22856): "there are too many attestations (~30,000 per slot) to gossip directly", and in general `aggregation_time ≈ log_C(validator_count)` network rounds, with `C` "how many signatures can be safely simultaneously broadcasted within a single subnet", "realistic values for C are in the hundreds or low thousands". Every full-set vote per slot therefore costs `3δ` or `4δ` per slot (δ ≈ 4 s in his reading of today's slot), while a small committee costs `2δ`.
- **Coupling.** One attestation carries both votes, so committee size per slot fixes both block time and finality time. D'Amato (ER 24527): shrinking the committee to 1/64 "would enable faster slots, but it would slow down finality"; growing it makes finality faster "at the cost of slower block production". DC overview slides: smaller committees with 6 s slots give 96-slot epochs; larger committees give 16-slot epochs but long slots (raw `cambridge_slides_decoupled-consensus-overview.txt`).
- **Finality latency.** 64-95 slots, 12.8-19 min (3SF post ER 20927: "finalizes blocks within 64 to 95 slots"). Yann Vonlanthen (one-round finality note): "a voting round currently takes more than 6 minutes".
- **Interface complexity.** Unrealized justification, pull-up tips, proposer boost, equivocation discounting and reorg rules are patches over the LMD/FFG interaction (3.2). LMD-GHOST "cannot be proven dynamically available" (Zanolini, ER 24418, citing Neu/Tas/Tse).
- **Post-quantum.** BLS aggregation is what makes 30,000 votes per slot cheap; hash-based signatures cannot be added together (EIP-8292). Potuz (2026-11-09): "In consensus we all knew that there is no way, none whatsoever, that we can have PQ and shorter slots with the current aggregation schemes"; "Now we know that even 12 seconds may be too short to ship PQ with our current consensus algorithm."

### 3.4 The research line to faster finality

**Single-slot finality (SSF), 2022-2023.** Vitalik's "Paths toward single slot finality" (2022) asked every validator to vote every slot. "A Simple Single Slot Finality Protocol" (D'Amato, Zanolini, arXiv 2302.12745, ER 14920) has four phases per slot: (1) proposal, (2) head vote, (3) FFG vote, (4) acknowledgment plus view freeze; three of them are voting phases, each paying aggregation latency (3SF post, ER 20927). Validator count is the blocker: "Sticking to 8192 signatures per slot post-SSF" (Vitalik, ER 17989, 2023-12-27) proposes a "philosophical pivot: move away from having such an expectation in the first place", with options such as a 4096 ETH minimum deposit and a 4096-validator cap, or rotating subsets; he argues an attack cost of "1-2 million ETH should be totally sufficient". Orbit SSF (ER 19928, 2024-06) rotates which validators participate so a bounded set votes at any time. EIP-7251 (MaxEB, Final, shipped in Electra) raises `MAX_EFFECTIVE_BALANCE_ELECTRA` to 2048 ETH so operators can consolidate; Edgington (May 2026): "If large operators were to optimally consolidate all their stake, then we would already be most of the way to finality in seconds. Unfortunately, consolidation progress is slow."

**Goldfish (arXiv 2209.03255, 2022).** LMD-GHOST plus **vote expiry** (only votes from slot t-1 count at slot t) and **view-merge** (votes seen by the freeze deadline are included by the next proposer and merged into everyone's view). Slot: proposal at 0, committee vote at Δ, freeze at 2Δ (3Δ slot; 4Δ with fast confirmation at 3/4 of the committee). Tolerates 1/2 adversary in the sleepy model and supports subsampled committees, but is "vulnerable to temporary asynchrony: if the network experiences delays and honest votes arrive late, the fork-choice becomes devoid of honest contributions" (D'Amato, ER 24527).

**RLMD-GHOST (arXiv 2302.11326, 2023)** keeps votes for a window η of slots instead of one, which buys asynchrony resilience but needs the whole validator set to vote each slot (otherwise expiry plus committees re-opens vote accumulation). **Majorum (arXiv 2601.03862, 2026-01)**: like RLMD but a child subtree needs a majority of unexpired weight to be followed (D'Amato, ER 24527).

**3SF (arXiv 2411.00558; ER 20927, 2024-11).** One voting phase per slot: (1) propose, (2) head+FFG vote, (3) fast confirmation, (4) view-merge, slot = `Δ + 2Δ + Δ + Δ = 5Δ`. An honest proposal finalizes within 3 slots; time to finalize an honest block is `11Δ` vs `5Δ` for SSF, but slots are shorter. Still assumes every validator votes every slot ("we will focus exclusively on the consensus protocol, setting aside the issues of validator set management").

**3SF-mini in lean consensus (leanSpec, fork `lstar`).** Files saved in raw `lean/`. `SECONDS_PER_SLOT = 4`, `INTERVALS_PER_SLOT = 5` (800 ms each), `ATTESTATION_COMMITTEE_COUNT = 1`, `VALIDATOR_REGISTRY_LIMIT = 2**12`, `MAX_ATTESTATIONS_DATA = 8`, `JUSTIFICATION_LOOKBACK_SLOTS = 3` (`config.py`, leanSpec commit `0b7d33e`, 2026-09-02). Interval plan (`timeline.py`): interval 0 ingest votes once the proposal lands; interval 2 "aggregators bundle the slot's votes into proofs and broadcast them"; interval 3 advance the safe target for fast confirmation; interval 4 ingest remaining votes. `AttestationData = {slot, head, target, source}`; every validator votes every slot. Justifiability rule (`slot.py`, `is_justifiable_after`): a slot is justifiable if its distance δ from the last finalized slot is ≤ 5, a perfect square, or a pronic number x²+x. Justification at 2/3 of validators; the source is finalized when no justifiable slot lies strictly between source and target (`state_transition.py`). This lets justification "skip" and catch up after non-finality while keeping the number of tracked candidate targets small.

**Decoupling (Vitalik, ER 22856, 2025-07/08).** "Have an LMD GHOST chain where ~256 validators are randomly selected per slot. Use this as the primary heartbeat"; "Have a finalizing consensus mechanism trail closely behind (realistically, finalize in perhaps 12δ), that uses all the active validators. Don't try to couple LMD GHOST votes and finalizing consensus votes." He notes the PQ angle: "if a quantum-resistant signature takes up 3 KB and there's 256 of them per slot, that's 768 kB per slot". Potuz in the thread: if 512 signatures go global in ~1 s and 35K attestations take ~6 s to broadcast and aggregate, then "Slot duration is decided by how fast we can propagate 256-512 votes ... and time to finality is decided by how fast we can propagate 1.1M votes".

**Why the available chain must exist (Zanolini, ER 24418, 2026-03-18).** By the availability-finality dilemma (arXiv 2009.04987) no single protocol is both dynamically available and partition-safe, so "any protocol that aims to never halt and to provide irreversible finality must have a dynamically available component". Real outages "have pushed participation down to around 33%". A ~256-member Goldfish heartbeat needs no aggregation and can use concatenated PQ signatures, so "a post-quantum heartbeat ... could be deployed significantly sooner than a full post-quantum decoupled protocol".

**One-round finality and BFT-style protocols.** Yann Vonlanthen's note (raw `notes_yann_one_round_finality.md`) lists Kudzu/Alpenglow, Hydrangea and Minimmit (arXiv 2508.10862) as 2025 protocols that finalize in one voting round. Options: keep f = 33% but need 100% of votes; accept f < 20% (n ≥ 5f+1) and always finalize in one round (Minimmit, which drops the slow path and notarizes with 2f+1 votes); or a middle point such as f = 30% with a 95% fast path. Ethereum "already consistently captures more than 95% of attestations"; saving a round "could yield up to a 40% speedup in finalization time (in expectation finalization moves from 2.5 to 1.5 voting rounds)". On the strawmap (2026-11-02) "1-round finality" sits in L* (2029-30). No evidence was found that Ethereum plans to adopt Minimmit or Simplex as the base protocol; they are inputs to the finality-gadget design, because BFT protocols halt when participation drops (ER 24418).

### 3.5 Decoupled consensus (EIP-8453) and Goldilocks

Sources: ER 24527; EIP-8453 draft (raw `eip-8453_decoupled_consensus_draft.md`); spec branch `dc-optimistic-confirmation` (raw `spec-eip8453/`); Cambridge slides (raw `cambridge_slides_*.txt`); Mikhail Kalinin's post-Cambridge open questions (raw `hackmd_mikhail_dc_open_questions.md`).

**Two pipelines.**
1. *Available chain (AC)*: each slot a **head vote committee** of `HEAD_VOTE_COMMITTEE_SIZE = 1024` validators (spec preset; the EIP text and ER 24527 say "approximately 512"), sampled by effective balance (`compute_head_vote_committee` uses `compute_balance_weighted_selection`, with duplicates). Votes: `HeadVoteMessage{validator_index, data: HeadVoteData{slot, beacon_block_root, payload_status}, signature}` on the new global gossip topic `head_vote`. Fork choice uses only the previous slot's votes (vote expiry) plus view-merge. A block carries up to `MAX_HEAD_VOTES = 8` `HeadVote{voter_indices, data}` entries and `head_vote_support` bits marking which previous-slot votes the proposer counted.
2. *Finality gadget (FG)*: every validator casts one **FG attestation per round** of `SLOTS_PER_ROUND = 8` slots. Each epoch the active set is split into `ATTESTATION_COMMITTEES_PER_ROUND = 2048` committees (not shuffled, rotated by epoch, `get_attestation_committee`), assigned to the slots of a round in order (256 committees per slot). `AttestationData = {target: HeightCheckpoint, timeout: Boolean, finality: HeightCheckpoint}`; slot, index, block root and source are removed. Messages go on new `attestation_{subnet_id}` topics. Aggregates may span committees up to `MAX_VALIDATORS_PER_AGGREGATE = 2**17` (131,072).

**FG state machine (heights).** The FG advances through heights; the block that opens a height is its target. On-chain rules (`process_height_events`): 2/3 target votes for (h, T) justify T and advance the height; 2/3 of target votes plus timeouts advance the height without justification but only `TIMEOUT_DELAY_SLOTS = SLOTS_PER_ROUND` slots after the target; 2/3 finality votes for a pending justification finalize it. Up to `PENDING_FINALITY_WINDOW = 4` pending justifications. Transitions happen when attestations are included in blocks, "do not wait for epoch boundaries" (EIP). Quorum = 2/3 of total weight; weight = effective balance reduced by inactivity score. Slashing: `is_double_target_vote` (two target votes at one height for different roots) and `is_conflicting_with_finality_pair` (voting at a height with a timeout or another root after signing a finality pair for that height). Rewards: two flags, `PROGRESS_WEIGHT = 40` (Altair source+target weights) and `FINALITY_WEIGHT = 14` (Altair head weight); "There are no penalties. Inactivity instead lowers a validator's weight in FG quorums, and a validator whose weight reaches zero is exited and keeps its stake" (`MIN_ROUNDS_TO_INACTIVITY_LEAK = 16`, `EJECTION_INACTIVITY_SCORE = 2**16`). Head-vote rewards are not yet specified.

**Goldilocks = Goldfish with locks.** In ER 24527 (March) stabilization against asynchrony came from a separate *stabilization gadget* (Majorum-style) bundled with FFG votes. At Cambridge (Oct 2026) the design moved to **locks** on the committee layer: "Stabilization moves from the round layer to the committee layer. The round layer keeps only one job: finality" (raw `cambridge_slides_goldilocks.txt`). A block is *fast-locked* when timely, non-equivocating head votes from at least half of one slot's full committee support it; a *slow lock* forms when k consecutive confirmations extend it under low participation. Locks expire after `SLOW_LOCK_WINDOW = 4` slots unless renewed (`FAST_LOCK_EXTENSION = 2`), and step back when n/2 of a committee votes against. Slides: "Bad locks drain away within 2L". Fork choice: FG supplies a frame (accepted tree from finality, fork-choice root, viable heads); the AC anchors at the latest live lock and walks with the previous slot's votes. The FG reads two blocks from the AC: `fg_confirmed` (deepest fast-locked block, source of the height pair) and `head` (source of the finality pair).

**Slot timing (EIP-8453 fork-choice.md).** `HEAD_VOTE_DUE_BPS = 2500` (25% of slot), `SUPPORT_CUTOFF_BPS = 5000` (50%, the confirmation/support cutoff "2Δ"), `VIEW_FREEZE_BPS = 7500` (75%, freeze of views for view-merge). FG attestation deadline is TODO ("Specify the FG attestation deadline and source observation", validator.md line 286).

**Claimed gains.** EIP: "The initial target is at least a fourfold reduction in time to finality." Slides: "4x Faster Finality: Reduces finality time to under 4 minutes, representing a highly conservative speed up estimate"; "Unlock < 1min Finality"; "Short Slots"; "PQ unlocking". Arithmetic check (mine): rounds of 8 slots vs epochs of 32 slots give 4x; at 12 s slots a round is 96 s and justification+finalization takes about two rounds, ~3.2 min.

**Open items** (Kalinin, raw `hackmd_mikhail_dc_open_questions.md`): instant height advance before round end; FG committee shuffling and stability across branches; VRF-selected Goldfish committees with seats proportional to stake ("Preliminary calculations suggest a 60% threshold with TARGET_COMMITTEE_SIZE = 512"); VRF selection proofs cannot be aggregated ("At 96 bytes per BLS proof, a 512-member committee would require 48 kB of proofs"); slot-based builder payments; slasher logic; the fork transition (keep pre-fork attester slashings via `LegacyAttesterSlashings`).

### 3.6 PQ-Gasper (consensus-specs branch `pq`, `specs/_features/pq/`)

Commit `ee867e912a7c4c47229e08332db7c5c9c4f4b129` (2026-11-17), author Justin Traglia; saved in raw `spec-pq-gasper/`. Stack: Gloas -> EIP-8483 (PQ key registration, raw `spec-eip8483/`) -> PQ. The introduction (beacon-chain.md line 151 ff.) says: "This upgrade replaces the BLS signatures used by validators and builders with leanXMSS ... meant as an emergency fork for when elliptic curve cryptography can no longer be trusted, so it keeps only what consensus needs."

What changes (all exact names from beacon-chain.md, validator.md, p2p-interface.md):

- **Signatures.** `XMSSSignature` is `XMSS_SIGNATURE_SIZE = 2404` bytes ("the leaf index followed by one signature per layer"); `XMSSPubkey` is 32 bytes. XMSS is stateful, so each message type gets its own leaf: `compute_xmss_attestation_leaf_index(epoch) = XMSS_RESERVED_LEAVES + epoch` (one attestation per target epoch, because two would be a slashable double vote anyway), `compute_xmss_leaf_index(slot, offset) = XMSS_RESERVED_LEAVES + XMSS_ATTESTATION_LEAVES + XMSS_BUILDER_BID_LEAVES + slot * XMSS_LEAVES_PER_SLOT + offset` with `XMSS_RESERVED_LEAVES = 2**15`, `XMSS_ATTESTATION_LEAVES = 2**29`, `XMSS_BUILDER_BID_LEAVES = 2**30`, `XMSS_LEAVES_PER_SLOT = 8`, offsets `LEAF_OFFSET_BEACON_PROPOSER = 0`, `..._AGGREGATE_AND_PROOF = 1`, `..._PTC_ATTESTER = 2`, `..._PROPOSER_PREFERENCES = 3`, `..._EXECUTION_PAYLOAD_ENVELOPE = 4`. Validator clients must record the signing root used at every leaf ("Protection best practices").
- **Aggregation by STARK.** `Attestation` loses `signature`; a block carries one `proof: AttestationProof` (`ByteList`, `MAX_STARK_PROOF_SIZE = 2**20` bytes, "a placeholder"). Interfaces: `stark.ProveAggregates(statements, signatures)`, `stark.MergeProofs(proofs)`, `stark.VerifyAggregates(statements, proof)`; a statement is `XMSSAggregateStatement{pubkeys, leaf_index, message}`, one per committee. "The reference implementations ... concatenate their inputs ... They stand in for a recursive STARK." `process_stark` verifies all attestation statements of a block against `body.proof`.
- **Committees and subnets.** `MAX_COMMITTEES_PER_SLOT_PQ = 16` (was 64; commit "Reduce attestation committees per slot from 64 to 16", 2026-11-17), so committees are larger; `ATTESTATION_SUBNET_COUNT_PQ = 16` (the `attnets` bitfield keeps 64 bits). `MAX_ATTESTATIONS_PQ = 16` per block.
- **Aggregators.** Self-selection by BLS `selection_proof` is removed. Each committee has an `AggregationCommittee` of `AGGREGATORS_PER_COMMITTEE = 4`, sampled by effective balance without duplicates and stored in `state.aggregation_committee_window` (`compute_aggregation_committee`). An aggregator sends `SignedAggregateAndProof{message: AggregateAndProof{aggregator_index, aggregate, proof}, signature: XMSSSignature}` covering exactly one committee; `MAX_SIGNED_AGGREGATE_AND_PROOF_SIZE_PQ = 1055231` (~1 MiB). Gossip rule: within the attestation's slot an aggregate is forwarded only if it has more attesting balance than the best seen (`seen.best_aggregate_balance`); after its slot, only if it is not a subset of one already seen. The proposer merges per-committee aggregates with `compute_on_chain_aggregate` and sets `body.proof = stark.MergeProofs(proofs)`.
- **Removed for load.** Sync committees and the light-client protocol ("whose hundreds of signatures per slot serve only light clients"); payload attestations in blocks (PTC still gossips its votes for fork choice); `voluntary_exit` and `bls_to_execution_change` topics (exits become EL requests, type `0x09`).
- **RANDAO.** XMSS signatures are not unique, so a signature-based RANDAO could be ground. Each validator registers a `vrf_root` of a depth-31 Merkle tree of per-slot secrets; the reveal is a `VRFProof` (leaf plus branch, 32 x 32 bytes).
- **Fork transition.** Validators that did not preregister an XMSS key (EIP-8483 / EIP-8205 flow) are exited at the fork and become withdrawable after `UNREGISTERED_VALIDATOR_WITHDRAWABILITY_DELAY = 2**14` epochs; `0x00` credentials stay locked.
- **Kept from Gasper.** `AttestationData` (head, source, target), LMD-GHOST + FFG, 12 s slots, Gloas timing (attestation due 25%, aggregate due 50%), and trustless builder payments weighted by same-slot attestations (`builder_pending_payments` updated in `process_attestation`).

Network demand of PQ-Gasper (my arithmetic from the constants, at ~1M active validators; not stated in the spec): ~31,000 `SingleAttestation`s per slot, each > 2,404 bytes, i.e. ~75 MB of signature bytes per slot over 16 subnets (~1,950 messages, ~4.7 MB per subnet per slot), all due by 3 s into the slot; then 16 committees x 4 aggregators = 64 STARK proofs to be produced between 3 s and 6 s; then one merged proof for the next block. Potuz's estimate: "Attestations will now come with 2KB or 1.2KB signatures ... We broadcast 30K of them at the 3-second mark. These are aggregated, and then the aggregates, now 300KB, need to reach the proposer on time"; "the CL block will take at least 300KB just for the attestation STARK. In the event of slashings, we are looking at CL blocks on the order of MBs"; "The final STARK recursion can take between 2 and 3 seconds". EIP-8292 measures ~2.6 s (16 cores) to ~11 s (2 cores) to prove 1,000 signatures, while each PQ-Gasper committee holds ~1,950. Hence terence's verdict in the PQ-DC commit: "The aggregation load of PQ-Gasper looks infeasible within a slot."

### 3.7 PQ-DC (consensus-specs branch `pq-dc`, same folder `specs/_features/pq/`)

Commit `bde2349e1e86763aed845e8a064cb22805628e0c` (terence, 2026-11-17); saved in raw `spec-pq-dc/`. Full commit message:

> Port EIP-8453 from the `decoupled-consensus` branch into the PQ feature, so the PQ upgrade uses the finality gadget and head votes in place of the combined LMD-GHOST and Casper FFG attestation. The aggregation load of PQ-Gasper looks infeasible within a slot.
> Attestations keep the decoupled consensus format but carry an unsigned `round` in place of `epoch`, since a validator attests once per round and each attestation needs its own XMSS leaf. Head vote messages are signed at a new per-slot leaf, and the block's `proof` covers head votes together with attestations. Beacon committees, aggregation committees and legacy attester slashings are removed.
> The proof of head vote signatures, the aggregation of attestations over multiple slots and aggregator selection are left as TODOs. The tests are not yet updated.

Concretely (beacon-chain.md, p2p-interface.md, validator.md of `pq-dc`):

- Everything in 3.6 about XMSS, VRF RANDAO, removed sync committees, preregistration and exits is kept.
- All EIP-8453 machinery from 3.5 is added: `HEAD_VOTE_COMMITTEE_SIZE = 1024`, `SLOTS_PER_ROUND = 8`, `ATTESTATION_COMMITTEES_PER_ROUND = 2048`, `MAX_VALIDATORS_PER_AGGREGATE = 2**17`, `MAX_HEAD_VOTES = 8`, `MAX_ATTESTATIONS_PQ = 16`, heights, pending finalities, progress/finality flags.
- `Attestation{aggregation_bits, data, committee_bits: AttestationCommitteeBits, round: Round}`; "`round` is not signed. It selects the attestation committees ..., the signature domain, and the XMSS leaf". Leaf: `compute_xmss_attestation_leaf_index(round) = XMSS_RESERVED_LEAVES + round` (one leaf per 8-slot round instead of per 32-slot epoch, so a key's 2**29 attestation leaves last 4x fewer wall-clock time; at 12 s slots 2**29 rounds of 96 s is ~1,630 years by my arithmetic, vs ~6,500 years for 2**29 epochs, so not a practical constraint).
- Head votes: new leaf `LEAF_OFFSET_HEAD_VOTE = 5`, domain `DOMAIN_HEAD_VOTE = 0x12000000`; FG attestations use `DOMAIN_FINALITY_ATTESTER = 0x14000000`.
- Block: `head_votes`, `head_vote_support`, and one `proof` covering "the statements of its attestations, followed by those of its head votes" (`process_stark`).
- Gossip: `beacon_aggregate_and_proof` and `beacon_attestation_{subnet_id}` deprecated; new `head_vote` (global, `HeadVoteMessage`, IGNORE unless for the current slot, REJECT unless the sender is in the head vote committee) and `attestation_{subnet_id}` (16 subnets; "Each validator may propagate one attestation per round, in the slot of its attestation committee"). `head_vote_aggregate` and `attestation_aggregate` topics exist only as TODOs. `Status` carries the finalized slot instead of finalized epoch.

Network demand of PQ-DC (my arithmetic, ~1M validators): head votes: up to 1,024 x ~2.4 KB ≈ 2.5 MB of signatures per slot on one global topic, due at 25% of the slot; FG attestations: every validator once per 8 slots, so ~131,000 per slot (matches Kamil Salakhiev's Cambridge assumption "131,072 validators voting every slot (2^17)"), ~315 MB of signature bytes per slot over 16 subnets. This is 4x the per-slot volume of PQ-Gasper, but it is off the critical path: no fork-choice decision waits for it, and the spec intends aggregation "over multiple slots" (TODO). The finality gadget only needs 2/3 of weight per height, and a validator whose vote landed is done until the height changes ("A backoff with no backoff rule: bandwidth goes to propagating and aggregating the current votes, not to sending new ones", Goldilocks slides). Potuz: "Decoupled consensus solves both compute and bandwidth by simply moving the big broadcast out of the hot path. Weak validators do not need to include and aggregate finality attestations right away, and we can get a stable chain by broadcasting 512 votes instead of the current 30K."

### 3.8 PQ aggregation numbers relevant to both

- EIP-8292 (draft, 2026-06-07; raw `eips/eip-8292.md`): XMSS instance used by leanVM aggregation ≈ 1.17 KiB; aggregate proof size 127-344 KiB measured, typical ~185-230 KiB, hard bound 512 KiB (leanSpec); 125 sigs -> ~185 KiB, 250 -> ~194 KiB, 500 -> ~206 KiB, 1000 -> ~227 KiB; target "propagate a roughly 256 KiB proof in under one second"; proving 1000 signatures: ~11.0 s (2 cores/15 GiB), ~3.7 s (8 cores/59 GiB), ~2.6 s (16 cores/118 GiB); memory 1.5-6.6 GiB. Aggregator is an "opt-in, higher-specification participant". Note the size mismatch with the CS PQ spec's `XMSS_SIGNATURE_SIZE = 2404` (see section 9).
- Kamil Salakhiev, "PQ Networking", Cambridge 2026-10 (raw `hackmd_kamil_pq_networking_cambridge.md`): signature ~1 MTU; aggregate ~250 KB; "1,000 sigs/s" aggregation rate; proof merge 2->1 0.3 s, 4->1 0.6 s, 8->1 1.2 s; 1,024-node simulation of 1,400-1,500 B messages: p50 945-991 ms, p95 1,698-1,731 ms until 50%/95% of nodes each hold 90% of messages; with 1% loss, QUIC DATAGRAM + BBR keeps p95 ~1.66-1.68 s vs ~2.9 s for streams with CUBIC. Aggregation options: builders self-aggregate (fast path) with committee aggregators (~16 per committee) as slow path; or "private" (one prover listening to all subnets) vs "public" (tree of aggregation subnets advertised by ENR fields `sagc`/`pagc`). Open question: an "AATC" (Attestation Aggregation Timeliness Committee) so a proposer cannot withhold the proof and delay finality.
- lean consensus already runs this pipeline at 4 s slots with interval 2 (1.6-2.4 s) reserved for aggregation (leanSpec `timeline.py`).

### 3.9 Timing and structure proposals that interact

| Proposal | What it does to timing / messages | Status (Nov 2026) | Source |
|---|---|---|---|
| ePBS, EIP-7732 (Gloas) | attestation due 25%, aggregate due 50%, payload due 50%, PTC (`PTC_SIZE = 512`) votes due 75%; CL block small, payload separate; trustless builder payments weighted by same-slot attestations | Last Call; in Glamsterdam/Gloas | raw `eips/eip-7732.md`; gloas specs |
| FOCIL, EIP-7805 (Heze) | 16-member IL committee per slot, `INCLUSION_LIST_DUE_BPS = 7500` | Draft; Hegotá CL headliner, questioned by pqai27 and Potuz | raw `eips/eip-7805.md`; heze specs |
| EIP-7782 Reduce Block Latency | 12 s -> 6 s slots; epochs 384 s -> 192 s | Draft | raw `eips/eip-7782.md` |
| EIP-8198 Quick Slots (Heze) | `SLOT_DURATION_SCHEDULE`, 12 s -> 10 s; deadlines stay in basis points; base reward x 5/6, inactivity penalty quotient x 36/25 | Draft, CFI for Hegotá; Ethlabs: "We will withdraw quick slots from Hegotá" | raw `eips/eip-8198.md`; EM 30351 |
| EIP-8288 in-mempool signature/proof aggregation | frame mode with a block-level recursive STARK for EL transactions | Draft | raw `eips/eip-8288.md`, ER 26263 |

Strawmap consensus-layer row (strawmap.org drawing, "updated Nov 2, 2026"; column assignment inferred by me from text x-positions in the PDF export, raw `strawmap_2026-11-02_text_positions.tsv`): forks Glamsterdam (Jan 2027), Hegotá (2027), I* (2028), J* (2028-29), K* (2029), L* (2029-30), "longer term"; north star "fast L1: finality in seconds".
- Glamsterdam: fast confirmation; ePBS (SFI).
- Hegotá: FOCIL (SFI); post quantum registrations; specs in Lean 4 (cryptography).
- I*: decoupled consensus (EIP); tapered issuance / burn.
- J*: quick slots; leanCL; STF in Lean 4; leanXMSS PQ attestations.
- K*-L*: slot duration decreases; 1-round finality (L*); attester-proposer separation; tech debt reset; real-time cl-asm proofs.
- Longer term: return to 1M attesters; distributed block building; 51% attack auto-recovery; secret proposers; CL-enshrined shielded pool. Side notes: 1 ETH includers, 128K attester cap, VDF randomness.
This strawmap predates the pqai27 proposal, which would pull PQ consensus (PQ-Gasper or PQ-DC) into Hegotá.

### 3.10 Comparison of designs

| Design | Votes per slot (≈1M validators) | Vote types | Time to finality | Fault assumptions | Aggregation need | Status |
|---|---|---|---|---|---|---|
| Gasper (BLS) | ~30K attestations; 64 committees, 16 aggregators each | one attestation = head + source + target | 64-95 slots, 12.8-19 min | FFG: < 1/3 for safety, accountable; LMD-GHOST not provably dynamically available | BLS, 96 B aggregate; 2 gossip stages within the slot | mainnet |
| SSF (2302.12745) | whole set, 3 voting phases per slot | head, FFG, acknowledgment | same slot (5Δ for honest block) | 1/3 safety, 1/2 dynamic availability (RLMD-based) | full set per phase; needs 8192-style caps or Orbit | research, stalled |
| 3SF (2411.00558) | whole set, 1 voting phase per slot (5Δ slot) | head+FFG vote | 3 slots (11Δ) for honest block | as SSF | full set per slot | research; basis of lean |
| 3SF-mini (lean `lstar`) | all validators every 4 s slot (`VALIDATOR_REGISTRY_LIMIT = 4096`) | `AttestationData{slot, head, target, source}` | a few slots; justifiable distances ≤5, squares, pronics | 2/3 quorum | XMSS + leanVM proofs at interval 2 | devnets |
| Vitalik 256 + finality gadget (ER 22856) | ~256 heartbeat votes + full set every few slots | LMD vote; separate finality vote | "perhaps 12δ" | — | none for heartbeat | idea (2025) |
| EIP-8453 DC / Goldilocks (BLS) | 512-1024 head votes + N/8 FG attestations | head vote; FG target/timeout + finality pair | ~2 rounds of 8 slots, "under 4 minutes" | AC: 1/2 of awake in sleepy model + locks for bounded asynchrony; FG: 1/3, accountable | BLS for FG; head votes small | Draft EIP, spec WIP, Prysm prototype; strawmap I* |
| PQ-Gasper (`pq`) | ~31K XMSS attestations (2,404 B) in 3 s; 16 committees x 4 aggregators | as Gasper | as Gasper | as Gasper | STARK per committee within 3 s, merged proof per block | spec branch (2026-11-10..17); judged infeasible by terence |
| PQ-DC (`pq-dc`) | 1,024 XMSS head votes (global topic) + ~131K XMSS FG attestations (off critical path) | as EIP-8453 | as EIP-8453 (target 4x faster than Gasper) | as EIP-8453 | STARK for head votes and FG; multi-slot aggregation and aggregator selection TODO | spec branch (2026-11-17), not reviewed |
| Minimmit / one-round finality | n/a (BFT, fixed set) | notarize + finalize in one round | 1 round | n ≥ 5f+1 (f < 20%) | — | academic; "1-round finality" on strawmap L* |

## 4. Decision records

### DR-1. Couple head and finality votes in one attestation (Gasper)
- *Decision*: one attestation per validator per epoch carrying LMD head vote and FFG source/target.
- *Options*: separate votes; full-set voting every slot; coupled per-epoch voting.
- *Why*: with BLS aggregation and ~30K votes per slot, one message per validator per epoch was the cheapest way to get both a fork choice and finality from the whole set (Gasper paper; Edgington blog calls it "a conservative choice").
- *Consequences*: committee size fixes both slot time and finality time (ER 24527); 12.8-19 min finality; a long series of LMD/FFG interaction fixes (3.2); attestation flood on the critical path every slot.
- *Status*: shipped (Phase 0, Dec 2020); to be replaced by DC (proposed).

### DR-2. Patch LMD-GHOST rather than replace it (2021-2026)
- *Decision*: add proposer boost (`PROPOSER_SCORE_BOOST = 40`), equivocation discounting, unrealized justification / pull-up tips, the late-block reorg rule, and the fast confirmation rule.
- *Options*: replace LMD-GHOST with Goldfish (vote expiry + view-merge, 2022) or RLMD-GHOST; view-merge instead of proposer boost (ER 13739).
- *Why*: incremental, low-risk fork-choice changes that clients could ship; Goldfish alone is brittle under asynchrony and RLMD needs the whole set every slot (ER 24527).
- *Consequences*: "remains more complex and less secure than we would desire" (Edgington); LMD-GHOST still not provably dynamically available (ER 24418).
- *Status*: shipped across Phase 0 to Gloas; view-merge never shipped in Gasper.

### DR-3. Single-slot finality with the full validator set (2022-2024) -> stalled
- *Decision*: research SSF, then 3SF, assuming everyone votes every slot.
- *Options*: SSF (3 voting phases per slot), 3SF (1 voting phase, 3-slot finality), cap the set (8192 signatures, ER 17989), rotate it (Orbit, ER 19928), consolidate (EIP-7251).
- *Why*: SSF/3SF give fast finality with known proofs; Vitalik argued to stop expecting ever more signatures per slot; 3SF authors argued "the more voting phases, the longer the block time tends to be".
- *Consequences*: everything hinged on shrinking the active set; "Past attempts ... have foundered on being essentially all-or-nothing: they required that we solve everything before we can solve anything" (Edgington). Consolidation progress is slow.
- *Status*: 3SF-mini lives on in lean consensus devnets; SSF as a mainnet plan was superseded by DC in 2026.

### DR-4. Decouple: small committee heartbeat + full-set finality gadget (2025-2026)
- *Decision*: EIP-8453 Decoupled Consensus: a ~512-1024 member head-vote committee per slot (Goldfish + locks = Goldilocks) and an FG where every validator votes once per 8-slot round.
- *Options*: keep Gasper and tune; SSF/3SF with consolidation; Goldfish + stabilization gadget (ER 24527, March 2026); Goldfish + locks (Cambridge, Oct 2026); VRF vs non-VRF committees (open).
- *Why*: "The tradeoff can be eliminated entirely, and both pipelines can be independently optimized" (D'Amato, ER 24527). Vote expiry removes the withheld-vote attacks; view-merge replaces proposer boost; the FG "can use bandwidth throughout the voting round" (EIP-8453 Rationale); "Decoupled finality is the big unlock" (Edgington). Goldilocks over a stabilization gadget: stabilization latency 1 slot vs 1 round, FG attestations become "pure finality votes", and the PQ available chain "needs PQ committees only" (Goldilocks slides table).
- *Consequences*: a small committee is a sampling risk and a DoS target (EIP-8453 Rationale); confirmations depend on timing assumptions; trustless payments get harder because attestations are no longer in blocks the same way (Potuz); large rewrite of fork choice, state, slasher, rewards and inactivity leak.
- *Status*: Draft EIP (PR #12566), spec WIP on CS branches, formal verification in progress (fradamt/verified-decoupled-consensus), Prysm prototype by terence; strawmap I* (2028) as of 2026-11-02.

### DR-5. PQ-Gasper vs PQ-DC for the first PQ fork (live, Nov 2026)
- *Decision being debated*: which consensus protocol the emergency/first PQ fork (Hegotá in the pqai27 plan) should carry.
- *Option A, PQ-Gasper (`pq` branch)*: keep Gasper, swap to XMSS + STARK aggregation, cut committees to 16 and aggregators to 4 per committee, drop sync committees and payload attestations from blocks.
  - For: smallest change; client code paths mostly unchanged; "the PQ work for Gasper seems to be directly applicable to DC"; "A preliminary exploration we did during Devcon shows that Gasper may be viable. If it is, I believe we should focus on shipping PQ + Gasper, and only later upgrade to DC" (Potuz, 2026-11-09). Ethlabs: "making the current consensus protocol, Gasper, post-quantum is plausibly the easier change and scoping work has already started" (EM 30351).
  - Against: ~30K PQ signatures per slot must be broadcast by 3 s and proven into STARKs by 6 s; final recursion 2-3 s; CL block grows to ≥300 KB. terence: "The aggregation load of PQ-Gasper looks infeasible within a slot" (commit `bde2349e`). Potuz: "if Gasper cannot handle the attestation load with 12-second slots, and we need to start tweaking slots per epoch, slot duration, or any of those parameters that will blow up our codebases, I would rather invest in moving to DC at that point and delay the fork."
- *Option B, PQ-DC (`pq-dc` branch)*: EIP-8453 with XMSS; 1,024 head votes on the hot path, FG attestations off it.
  - For: "Decoupled consensus solves both compute and bandwidth by simply moving the big broadcast out of the hot path ... we can get a stable chain by broadcasting 512 votes instead of the current 30K" (Potuz); "decoupled consensus, which is the desirable end state and where a lot of progress was made recently, for example on aggregators and incentives" (Ethlabs). Zanolini: a PQ heartbeat with ~256 concatenated signatures is "solvable with existing schemes today" (ER 24418).
  - Against: "a very large change affecting every aspect of the clients, and is very likely to require much more effort than Gasper" (Potuz); "If pq-dc is chosen, the CL specs need to be finalized still" (Ethlabs); head-vote proofs, multi-slot FG aggregation and aggregator selection are TODO in `pq-dc`.
- *Consequences*: the choice also decides FOCIL's and quick slots' fate in Hegotá (both proposed for removal/deferral by Ethlabs and Potuz) and whether trustless payments keep relying on attestations in blocks.
- *Status*: open. Both specs exist as unmerged branches as of 2026-11-17; no ACD decision found.

### DR-6. Replace self-selected aggregators with sampled aggregation committees (PQ-Gasper)
- *Decision*: `AGGREGATORS_PER_COMMITTEE = 4`, chosen deterministically by effective balance (commit "Select aggregators deterministically with aggregation committees", 2026-11-17).
- *Options*: BLS-style secret self-selection (needs a unique signature, which XMSS is not); opt-in high-spec aggregators (EIP-8292; lean devnets use statically configured aggregators); builders as aggregators; private vs public aggregation trees (Kamil, Cambridge).
- *Why*: XMSS signatures are not unique, so a signature-based selection proof could be ground (same reason as the VRF RANDAO change); proving is expensive, so fewer but known aggregators (inferred; the spec gives no explicit rationale beyond the commit title).
- *Consequences*: aggregators are known in advance (DoS target); 4 x 16 = 64 proofs per slot instead of up to 1,024 BLS aggregates.
- *Status*: on `pq` branch; `pq-dc` leaves aggregator selection as TODO.

### DR-7. Remove sync committees and light-client protocol in the PQ fork
- *Decision*: drop `current_sync_committee`/`next_sync_committee` and LC topics.
- *Why*: "whose hundreds of signatures per slot serve only light clients" (PQ spec intro); Potuz: "Keeping the sync committee, and with it the current light client protocol, looks unviable in a first PQ iteration".
- *Consequences*: no trustless CL light client until a replacement; bridges relying on sync committees break.
- *Status*: in both `pq` and `pq-dc` branches.

### DR-8. Slot time: quick slots (EIP-8198) in Hegotá vs PQ first
- *Options*: 10 s slots in Hegotá (EIP-8198); 6 s (EIP-7782); defer.
- *Arguments*: Matthew Keil (2026-07-27, Discord `allcoredevs`): "decoupled consensus, will drastically affect timing considerations and should be implemented first before short slots". Barnabé Monnot (2026-07-30): PQ "will not really land with decoupled consensus if that went in I-star, even as it is being prepared actively in parallel for landing on the available chain for J-star", so 10 s slots in Hegotá do not delay PQ; "the PQ crowd at EF generally supports a moderate slot time decrease for Hegotá (eg, 10 seconds)". Potuz (Nov 2026): "there is no way ... that we can have PQ and shorter slots with the current aggregation schemes". Ethlabs (Nov 2026): "We will withdraw quick slots from Hegotá and commit to dedicating our resources to pqai27", "will work towards quicker slots in 2028". Reply by middlemarch (EM 30351, 2026-11-17): "Ethereum cannot win with 12-second slots, and it cannot win unless it's post-quantum. We have to find a way to do both."
- *Status*: quick slots withdrawn by its main sponsor from Hegotá. Correction (2026-11-19): the forkcast summary of ACDC #191 (2026-11-12, `sources/_clones/ethereum_forkcast/public/artifacts/acdc/2026-11-12_191/tldr.json`) records "EIP-8198 (Quick Slots) moved from CFI to DFI; champion Caspar Schwarz-Schilling (Ethlabs) withdrawing it to prioritize PQ", so it was declined for Hegotá on that call. The same summary records "BLS decoupled Consensus declared dead; any DC work must target PQ-DC directly".

## 5. Numbers worth quoting

| Number | Value | Source, date |
|---|---|---|
| Attestations per slot today | ~30,000 | ER 22856 (2025-08); Potuz blog (2026-11-09) |
| Time to finality today | 768 s min, 960 s expected; 64-95 slots | Edgington blog (2026-05-11); ER 20927 |
| Mainnet broadcast+aggregate of 35K attestations | ~6 s (Xatu data, "newer data points to better numbers") | Potuz in ER 22856 (2025-08-08/09) |
| Attestation inclusion rate | "more than 95% of attestations per epoch" | Vonlanthen one-round note (2026) |
| One voting round today | "more than 6 minutes" | Vonlanthen one-round note |
| BLS signature | 96 B; aggregate also 96 B | EIP-8292 |
| XMSS signature (CS PQ spec) | 2,404 B (`XMSS_SIGNATURE_SIZE`) | `pq` branch beacon-chain.md |
| XMSS signature (leanVM instance) | ~1.17 KiB | EIP-8292 |
| PQ signature in Potuz's estimate | "2KB or 1.2KB" | Potuz blog |
| STARK aggregate size | 127-344 KiB measured; ~227 KiB for 1,000 sigs; bound 512 KiB | EIP-8292 |
| Proving 1,000 XMSS sigs | 2.6 s (16 cores), 3.7 s (8), 11.0 s (2) | EIP-8292 |
| Aggregation rate / merge times | 1,000 sigs/s; merge 2->1 0.3 s, 4->1 0.6 s, 8->1 1.2 s | Kamil, Cambridge 2026-10 |
| Final STARK recursion for the block | 2-3 s | Potuz blog |
| CL block with attestation STARK | ≥300 KB; MBs with slashings | Potuz blog |
| Gossip of 1.4-1.5 KB msgs, 1,024 nodes | p50 ~0.95-0.99 s, p95 ~1.70-1.73 s | Kamil, Cambridge |
| PQ-Gasper per-slot load (derived) | ~31K x 2,404 B ≈ 75 MB signatures in 3 s; 64 proofs in next 3 s | my arithmetic from `pq` constants |
| PQ-DC head votes (derived) | 1,024 x 2,404 B ≈ 2.5 MB per slot on one global topic | my arithmetic from `pq-dc` constants |
| PQ-DC FG load (derived) | ~131K attestations per slot at ~1M validators | my arithmetic; matches Kamil's 2^17 assumption |
| DC finality target | "under 4 minutes", ≥4x faster | Cambridge DC overview slides; EIP-8453 |
| Low participation seen in outages | ~33% | ER 24418 citing ePrint 2023/1211 |
| 3SF slot / finality | slot 5Δ; honest block finalized in 11Δ (SSF: 5Δ) | ER 20927 |
| Goldfish/ PQ heartbeat | 256 x 3 KB = 768 KB per slot | ER 22856, ER 24418 |
| lean slot | 4 s, 5 intervals of 800 ms | leanSpec `config.py` |

## 6. Open questions and live debates (Nov 2026)

1. **PQ-Gasper or PQ-DC for the first PQ fork** (DR-5). Potuz: measure Gasper first; Ethlabs: open, scoping started on PQ Gasper; terence's branch: PQ-Gasper infeasible within a slot. Needed: devnet measurements of 30K XMSS attestations at 3 s on gossipsub (Potuz: "We need POCs on the CL right now to see whether gossipsub is even viable").
2. **Who aggregates PQ attestations** (EIP-8292 opt-in aggregators, deterministic aggregation committees in `pq`, builders, public trees) and how they are paid; whether an AATC is needed against proof withholding (Kamil).
3. **PQ-DC TODOs**: proof of head-vote signatures (concatenation vs STARK), FG aggregation across slots (signers must share an XMSS leaf, so aggregates are per round), aggregator selection, head-vote rewards, duty deadlines.
4. **DC design**: Goldilocks vs full stabilization gadget; VRF vs non-VRF committees (selection proofs cannot be aggregated); committee size 512 vs 1024; lock period and thresholds (60% suggested for VRF committees of target 512); instant height advance; fork transition and slasher (Kalinin open questions).
5. **Trustless payments under DC + PQ**: Potuz says they need attestations in blocks, which is harder with DC + PQ; `pq-dc` keeps payments weighted by head-vote seats (`has_builder_payment_quorum`).
6. **FOCIL in Hegotá**: Ethlabs and Potuz argue it slows pqai-readiness and has unclear PQ compatibility.
7. **Light clients after sync committees** (Potuz: needs a replacement, not on the critical path).
8. **Finality threshold and one-round finality**: raising the 2/3 threshold to 80-83% and accepting f < 20% for one-round finality (Vonlanthen, citing Vitalik); no spec yet.
9. **Validator count**: DC FG load scales with the number of validators per round; consolidation (EIP-7251) remains slow; strawmap still lists "return to 1M attesters" and a "128K attester cap" note.

## 7. Terms

- **Gasper**: Ethereum's consensus since 2020: LMD-GHOST fork choice plus the Casper FFG finality gadget, driven by one attestation per validator per epoch.
- **LMD-GHOST**: fork choice that walks from the justified block to the child with the most weight, counting each validator's latest message.
- **Casper FFG**: finality gadget; checkpoints are justified and finalized by 2/3 supermajority links; violations of its two voting rules are slashable.
- **Checkpoint / source / target**: epoch-boundary block; a vote links a justified source to a target.
- **Accountable safety**: if two conflicting blocks are finalized, at least 1/3 of stake can be proven to have broken a rule and slashed.
- **Plausible liveness**: honest validators can always keep voting without being slashed.
- **Inactivity leak**: during long non-finality, inactive validators lose stake (Gasper) or weight (DC) so the active ones regain a 2/3 quorum.
- **Weak subjectivity**: nodes offline too long must trust a recent checkpoint because old keys could build a conflicting history.
- **Proposer boost**: extra fork-choice weight (40% of a committee) for the timely block of the current slot.
- **Equivocation discounting**: ignoring fork-choice weight from validators proven to have equivocated.
- **Unrealized justification / pull-up tips**: fork choice treats a block as if the epoch-end justification it already implies had been processed.
- **View-merge**: honest voters adopt the votes the proposer saw (included in its block) together with their own frozen view, so all honest voters agree with an honest proposer.
- **Vote expiry**: only recent votes (Goldfish: previous slot) count in fork choice.
- **Dynamic availability / sleepy model**: the chain stays safe and live as long as a majority of currently awake stake is honest.
- **Ebb-and-flow / availability-finality dilemma**: no single protocol is both dynamically available and partition-safe, so a live available chain is paired with a finality gadget that yields a safe prefix.
- **SSF / 3SF / 3SF-mini**: single-slot finality; three-slot finality with one voting phase per slot; the simplified 3SF used in lean consensus with justifiable slot distances.
- **Goldfish**: LMD-GHOST variant with vote expiry and view-merge for subsampled committees.
- **RLMD-GHOST / Majorum**: fork choices that keep votes for a window and add asynchrony resilience; Majorum requires a majority of unexpired weight.
- **Stabilization gadget**: an extra voting layer making the available chain resilient to temporary asynchrony; replaced in Goldilocks by locks.
- **Goldilocks**: "Goldfish with locks, composed with a finality gadget", the AC protocol of DC.
- **Fast lock / slow lock**: a lock from half of one committee in one slot / from k consecutive confirmations under low participation; locks expire after a few slots.
- **Decoupled consensus (DC)**: EIP-8453; separate head votes (small committee per slot) and finality attestations (full set per round).
- **Head vote**: AC vote `HeadVoteMessage` by a head vote committee member for the current slot's head.
- **FG attestation, height, round**: finality-gadget vote carrying a height pair (target or timeout) and optional finality pair; heights advance on quorums; a round is 8 slots in which each validator votes once.
- **Timeout**: an FG vote saying "no target at this height yet", which lets the height advance after a delay without justification.
- **PQ-Gasper**: consensus-specs `pq` branch: Gasper with leanXMSS signatures and STARK aggregation.
- **PQ-DC**: consensus-specs `pq-dc` branch: EIP-8453 decoupled consensus with leanXMSS signatures.
- **leanXMSS**: stateful hash-based signature scheme (XMSS variant) used by lean and the PQ specs; each leaf may sign one message.
- **leanVM / leanMultisig**: minimal zkVM proving many XMSS signatures in one STARK.
- **AttestationProof**: the STARK proof object in PQ blocks and aggregates.
- **Aggregation committee**: in PQ-Gasper, 4 balance-sampled aggregators per beacon committee.
- **VRF root / VRFProof**: per-validator Merkle root of per-slot secrets used for RANDAO in the PQ specs instead of BLS signatures.
- **Fast Confirmation Rule (FCR)**: a rule that confirms a block within about one slot under synchrony and an assumed byzantine share (25%).
- **PTC**: payload timeliness committee (512) introduced by ePBS.
- **Strawmap**: EF Protocol's strawman multi-fork roadmap drawing (strawmap.org).
- **pqai27**: Ethlabs proposal (Nov 2026) to make Ethereum post-quantum and "post-AI" in 2027.

## 8. Sources

### Specs and EIPs
- consensus-specs master `2ea9d96` (2026-11-17), https://github.com/ethereum/consensus-specs - phase0 fork choice, FCR, Gloas/Heze timing constants. Raw copy: `gasper/phase0-fork-choice.md`, `gasper/phase0-fast-confirmation.md`.
- consensus-specs branch `pq` @ `ee867e91...` (Justin Traglia, 2026-11-10..17) - **PQ-Gasper** spec. https://github.com/ethereum/consensus-specs/tree/pq/specs/_features/pq ; raw `spec-pq-gasper/`.
- consensus-specs branch `pq-dc` @ `bde2349e...` (terence, 2026-11-17) - **PQ-DC** spec. https://github.com/ethereum/consensus-specs/tree/pq-dc/specs/_features/pq ; raw `spec-pq-dc/`.
- consensus-specs branches `decoupled-consensus` @ `0f4fa3ff...`, `dc-optimistic-confirmation` @ `259b6c73...` - EIP-8453 spec, `specs/_features/eip8453/`; raw `spec-eip8453/`. EIP-8483 PQ registration: raw `spec-eip8483/`. Commit list: raw `SPEC_COMMITS.txt`.
- EIP-8453 Decoupled Consensus (draft), PR https://github.com/ethereum/EIPs/pull/12566 ; raw `eip-8453_decoupled_consensus_draft.md`. Discussion EM 30045 (raw `em_30045_eip8453.md`).
- EIP-8292 PQ Attestation Aggregators; EIP-8288; EIP-7732; EIP-7805; EIP-7782; EIP-8198; EIP-7251; EIP-7549; EIP-8205 - raw `eips/`.
- leanSpec `lstar` fork (commit `0b7d33e`, 2026-09-02), https://github.com/leanEthereum/leanSpec - 3SF-mini; raw `lean/`.

### Forum posts
- ER 24527, D'Amato, "Unblocking faster finality with decoupled consensus" (2026-03-28) - the DC design rationale; raw `er_24527.md`.
- ER 24418, Zanolini, "Why Ethereum Needs a Dynamically Available Protocol" (2026-03-18) - why a heartbeat layer is necessary; PQ heartbeat; raw `er_24418.md`.
- ER 22856, Buterin, "LMD GHOST with ~256 validators and a fast-following finality gadget" (2025) - origin of decoupling, aggregation-time formula, Potuz numbers; raw `er_22856.md`.
- ER 20927, 3SF post (2024-11); ER 17989, 8192 signatures (2023-12); ER 19928, Orbit SSF (2024-06); ER 22052, Paths to SSF revisited (2025-03) - raw `er_*.md`.
- ER 8079, 11853, 11854, 10187, 13739, 19774, 14164 - attacks and view-merge (not saved; cited by id).
- EM 30351, Ethlabs "An Ethlabs view on post-quantum and post-AI timelines: pqai27" (Nov 2026) - PQ Gasper vs pq decoupled consensus, quick slots withdrawal; raw `em_30351_pqai27.md`.
- ER 24622, 26183, 26263 - PQ aggregation/p2p context (raw), marginal for this topic.

### Papers
- arXiv abstracts for 2003.03052 (Gasper), 2009.04987 (Ebb-and-flow), 2102.02247, 2110.10086, 2209.03255 (Goldfish), 2302.11326 (RLMD), 2302.12745 (SSF), 2309.05347, 2405.00549 (FCR), 2411.00558 (3SF), 2601.03862 (Majorum) - raw `papers/arxiv_abstracts.md`.
- Minimmit, arXiv 2508.10862 (Chou, Lewis-Pye, O'Grady) - from search result only.

### Blog posts, notes and talks
- Potuz, "My Thoughts on the PQ Roadmap" (2026-11-09), https://www.potuz.net/posts/pq/ - the strongest primary argument for PQ + Gasper first; raw `potuz_pq.md`.
- Edgington, "Upgrading Finality 1: Decoupling Consensus" (2026-05-11) and "Upgrading Finality 2" - raw `cefblog_*.md`; "Finality Stakeholder Research" raw `cef_stakeholder.md`.
- Vonlanthen, "All You Need to Know About One-Round Finality" - raw `notes_yann_one_round_finality.md`.
- Kalinin, post-Cambridge DC open questions - raw `hackmd_mikhail_dc_open_questions.md`.
- Elowsson, DC rewards sketch - raw `notes_anders_dc_rewards.md`.
- Edgington, "EIP-8453 Decoupled Consensus links" - raw `hackmd_dc_links.md` (index of DC resources, incl. ethereum/dc-networking repo).
- Cambridge Fast Finality Workshop agenda (13-15 Oct 2026) and slides: DC overview, Goldilocks, DC specifications, rewards - raw `cef_cambridge.md`, `cambridge_slides_*.txt`.
- Kamil Salakhiev, "PQ Networking" (Cambridge) - raw `hackmd_kamil_pq_networking_cambridge.md`.
- Strawmap (updated 2026-11-02) - raw `strawmap_page_2026-11-18.md`, `strawmap_2026-11-02_layout.txt`, `strawmap_2026-11-02_text_positions.tsv`.

### Call notes / Discord
- Discord `allcoredevs/2026.md`: Matthew Keil 2026-07-27; Barnabé Monnot 2026-07-30 (PQ vs short slots, DC in I*, PQ heartbeat J*).
- Discord `consensus-dev/2026.md` 2026-08-07: Mikhail Kalinin, "we will have an Att struct redesigned by decoupled consensus".
- Discord `shorter-slot-times.md` 2026-09-19: terence on compatibility of slot proposals with DC.
- forkcast.org and ethereum/pm call notes were not searched (budget).

## 9. Not verified

- **Proposer boost history** (initial value 70, later 40) was not checked against the PR history; only the current value 40 is verified.
- **Signature size conflict**: CS PQ specs use `XMSS_SIGNATURE_SIZE = 2404`; EIP-8292 says the leanVM instance is ~1.17 KiB; Potuz says "2KB or 1.2KB" and disagrees with "supporting native DVTs at the cost of doubling the signature size". The 2,404-byte value may be the DVT-friendly parameter set; not confirmed.
- **Head vote committee size**: EIP-8453 text and ER 24527 say ~512; both spec branches set `HEAD_VOTE_COMMITTEE_SIZE = 1024`; Vitalik and Zanolini say ~256.
- **Strawmap column assignment** is inferred from text coordinates in a PDF export, not from the rendered image; check against strawmap.org before quoting (e.g. that quick slots sit in J* and DC in I*).
- **pqai27 post date**: the saved copy shows 2026-11-17 14:51 for post #1 but replies date from 2026-11-12 and press coverage from 2026-11-12; the post was likely published ~2026-11-11 and edited later.
- **Derived load numbers** (75 MB/slot for PQ-Gasper, ~131K FG attestations/slot for PQ-DC, 2.5 MB head votes) are my arithmetic assuming ~1M active validators and 2,404-byte signatures; no source states them. The validator count (~1M) rests on ER 24418 ("currently around one million") and Potuz/Vitalik's 30K per slot, not on a fresh beacon-chain query.
- **Ex-post reorgs, bouncing attack, avalanche details**: summarized from titles and the Goldfish/ER 24527 framing; original posts (ER 8079, 11854, 10187, bouncing-attack papers) were not re-read.
- **Minimmit** details come from a search-result summary and Vonlanthen's note, not the paper.
- **Whether ACD has decided** anything on PQ-Gasper vs PQ-DC, FOCIL, or quick slots after 2026-11-17 is unknown; forkcast and ethereum/pm were not checked.
- The `pq` branch's "Devcon preliminary exploration" that "shows that Gasper may be viable" (Potuz) has no public data that I found.
