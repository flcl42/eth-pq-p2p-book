# Update note: the consensus and execution layers on 23 December 2026

This note replaces the "path" sections (1 to 3) of `update-2026-12-22-consensus.md` where they differ. Clones: `HEAD` = the state the
book described (7 December or older), tag `upd-1223` = 23 December 2026. Read with `git -C sources/_clones/<repo> show upd-1223:<path>`.
Call record: `sources/raw/update-2026-12-23/acdc194/transcript.txt` (machine-made; checked by the coordinator). Forum posts and notes:
`sources/raw/update-2026-12-23/forum/*.md`, `pq-slot-bytes.md`, `pq-slot-over-seacast.md`.

## 1. The plan of the forks

| Fork | State on 23 December 2026 | Contents that matter for the book |
|---|---|---|
| **Glamsterdam** (Amsterdam + Gloas) | Mainnet **26 January 2027, 14:40:23 UTC, epoch 505,600**, in the released specification (consensus-specs v1.7.0 of 17 December; v1.7.2 of 23 December). Sepolia 6 October, **Hoodi 15 December 2026, 19:12:24 UTC, epoch 143,616**. Gas limit 200,000,000 from the fork (EIP-8261 schedule) | ePBS (EIP-7732), block access lists, EIP-8061 churn, EIP-7688, **EIP-8560: attester slashings switched off** |
| **Hegotá** (Bogota + Heze) | No date; the PQAI community call of 15 December said "Q1 2027"; specification freeze aimed at ACDE #252 on 29 December | Scheduled: EIP-8141, 8483, 8015, 8365 (in EIP-8081), 7851, 8151, 8163 (ACDE #251, 17 December; open pull request EIPs #12989), **4758** (ACDC #194). **FOCIL (EIP-7805) declined.** About 20 more declined, among them EIP-8077, 8131, 8148, 8250, 8272, 8279, 8298, 7709, 7668, 8455, 8456 |
| Small fork before Izar | Decided in ACDC #194: about 1,000 epochs (4.4 days) before Izar the consensus layer stops processing registrations | no other change |
| **Izar** | Version `0x09000000`, epoch not set. Main feature **PQ Orbit (EIP-8558), scheduled in ACDC #194, 22 December**; the specification is in `specs/izar/` of consensus-specs `master` | EIP-8530 (XMSS signatures, VRF), 8558 (core and orbit), 8390 (sync committees removed), 8531 (exits as execution requests), 8148 (sweep threshold), 8561 (maximum balance 8,192 ETH) |
| J* | Only an idea in the chat of the call: "J* headliner: leanVM and remove orbit" | aggregation, every validator votes in every epoch again |

Dates for Izar: the authors' slide says about Q1 2027. Greg K (a participant): "I don't see any way that it would be before April 20th, and realistically, beginning of
May" (ACDC #194, 00:59:41; written in the chat as "Q1 2027 for Izar seems unrealistic. End of April / beginning May seems more reasonable", supported by four more).
Barnabé Monnot: "it's still helpful to anchor on end of March" (01:01:30). There is no agreed date. Write exactly that.

Decisions of ACDC #194 with their times:
- EIP-4758 (SELFDESTRUCT becomes SENDALL) scheduled for Hegotá (00:07:21 to 00:09:00). It breaks at least one application; the analysis goes on.
- EIP-8560 becomes a core EIP and is scheduled for Gloas (00:14:24). Merged in the Gloas specification the same day. Proposer slashings stay.
- EIP-8483: the registration fee is **zero** (00:23:09 to 00:23:34); "the structure is frozen" (Justin Traglia, 00:24:40), audits follow. The EIP text at `upd-1223` still
  has 0.0005 ETH ("provisional"); the call is newer. Reason: a simpler contract, less work for staking pools; Maria's analysis (forum/26494.md) recommended
  0.003 ETH, but a small fee "doesn't actually buy us very much" (Ben Edgington, 00:21:59). Defence against a late flood: register early; the consensus layer can take more requests from the queue.
- EIP-8558 is the main feature of Izar and scheduled: "PQ orbit, we're going to adopt it as Izar. headliner, we will SFI it today" (Ben Edgington, 01:05:54). "It doesn't mean that it's
  necessarily in its final form." No team objected. EIP-8530 stays as the part that changes the signatures; pull request EIPs #13019 (open) removes aggregation from it.
- The double upgrade for Izar (01:16:41), "Around 1,000 epochs earlier". The alternative was a rule in Hegotá that follows the latest registration.
- No new P2P protocol is required for Izar: gossipsub as today is the base case; optional improvements (partial messages, Waggle, blocks without the signatures) stay open (01:17:55 to 01:25:22).
- leanXMSS is "frozen" except for audit findings; three auditors, the first starts on 23 December, the last on 4 January 2027 (01:02:37).
- On devnets PQ Orbit is active from `IZAR_FORK_EPOCH` (01:25:33).
Next calls: ACDE #252 on 29 December, PQ-CL #12 on 5 January, ACDC on 7 January 2027.

**Is it temporary?** The EIP says so ("intended as an interim design"), Mark (ethDreamer) called it "a stopgap measure" (00:45:34). Dima Gusakov (Lido) asked for a promise to leave it again;
Ben Edgington answered: "we don't bind ... our future selves to anything" (00:49:57). PQ-Gasper (branch `pq`, `specs/_features/pq/`) is now the reference for the aggregation step
that may follow; PQ-DC stays the long-term research line. In the chat some preferred to go from Orbit straight to PQ-DC. None of the three later steps is scheduled.

## 2. PQ Orbit as specified (consensus-specs `master`, `specs/izar/`, 22 December; numbers are configurable)

The EIP text (15 December) is older than the specification. **Use the specification's values** and mention the difference once, in Chapter 31.

| | Specification (use this) | EIP-8558 text of 15 December |
|---|---|---|
| `CORE_SIZE` / `ORBIT_SIZE` | **7,168 / 1,024** | 6,144 / 2,048 |
| Key / signature / VRF proof | 40 B / 2,264 B / 33 × 40 = 1,320 B | 36 B / 1,894 B |
| Orbit signatures per block | at most `MAX_ORBIT_ATTESTATION_SIGNATURES_PER_BLOCK` = 128 | no such limit |
| Entry budget of the core per epoch | the exit churn limit; an entrant costs its balance, plus twice the balance of the member it displaces; a departure adds nothing | half of the consolidation churn, plus what left |
| Preregistration (EIP-8205) | removed (22 December, #6056) | adapted to XMSS |

Other values: `ATTESTING_SET_EPOCHS` 3, `ATTESTING_SET_LIMIT` 16,384, `MAX_ATTESTATIONS_IZAR` 16, `MAX_ATTESTATION_SIGNATURES_PER_BLOCK` 1,024 (attestations and attester slashings together),
`MAX_ATTESTER_SLASHING_SIGNATURES_PER_BLOCK` 128, `MAX_ATTESTER_SLASHINGS_IZAR` 64, `MAX_EFFECTIVE_BALANCE_IZAR` 8,192 ETH, `PTC_SIZE_IZAR` 32, `ATTESTATION_SUBNET_COUNT_IZAR` 1, `SUBNETS_PER_NODE_IZAR` 1,
`UNREGISTERED_VALIDATOR_WITHDRAWABILITY_DELAY` 16,384 epochs (72.8 days).

- **Attesting set** of an epoch = core + orbit, fixed one epoch ahead (`process_attesting_set_update` sets the epoch after next). Candidates: active and not slashed.
- **Core**: rank by effective balance, ties by a hash of the epoch seed and the index. A member stays while it is active (a slashed one until its exit epoch). An entrant takes a free seat or displaces the
  lowest-ranked member; the budget left over is kept only while somebody waits. In an inactivity leak nobody enters a non-empty core. So tied validators rotate slowly.
- **Orbit**: `ORBIT_SIZE` of the other candidates, uniform, without regard to balance, drawn anew each epoch.
- **What counts**: justification and finality: target votes of the core against the total balance of the core. Fork choice and fast confirmation: latest messages of the core of the justified state. Orbit votes: included and paid.
- **Rewards**: base reward from *all* active stake. Orbit validator: flag rewards and penalties × (candidates outside the core / orbit size); inactivity penalties are not multiplied. Weights: source 15, target 26, head 15, proposer 8 (sum 64;
  the 2 of the sync committee went to source and head).
- **Proposers**: drawn from all candidates by effective balance. PTC: 32 seats from the committees of the slot; its votes are no longer put in blocks (`payload_attestations` is gone), and fork choice overrules a proposer that built on
  an empty payload only if the votes in favour exceed those against by more than `PROPOSER_SCORE_BOOST` percent (40 %) of the 32.
- **Block**: `randao_reveal` is a VRF proof; mix = sha256(old mix ‖ secret ‖ DOMAIN_RANDAO). Removed fields: voluntary exits, sync aggregate, BLS changes, payload attestations (and deposits, eth1 data in Heze). Attester slashings are allowed again.
- **Keys**: any leaf is accepted; the validator client keeps a counter. No way to change a key after the fork; pull request consensus-specs #6040 (open) proposes one rotation by an execution request.
- **Network**: topics `beacon_attestation_0` (every node subscribes; whole `SingleAttestation`s of 2,408 B), `beacon_block`, `proposer_slashing`, `attester_slashing`, `payload_attestation_message`, `execution_payload_bid`, `proposer_preferences`,
  payload and data columns as in Gloas/Heze. **Removed topics**: `beacon_aggregate_and_proof`, `voluntary_exit`, `bls_to_execution_change`, both sync committee topics; the light-client protocol is gone. `MetaData` v4 without `syncnets`;
  no `syncnets` in the node record. A node that backfills does not check signatures of envelopes from before Izar.
- **Weak subjectivity**: counts the core's stake; core entry churn enters with weight 1/3.

Our arithmetic (say so in the book): 8,192 / 32 = **256 votes a slot** (224 core, 32 orbit). Signatures 256 × 2,264 = 579,584 B; whole votes 256 × 2,408 = **616,448 B**. Largest block 1,024 × 2,264 = **2,318,336 B**
of signatures, the votes of four slots. Orbit part at most 128 × 2,264 = 289,792 B. PTC 32 × 2,314 = 74,048 B. With 200,000 candidates outside the core a validator is in the orbit once in about 195 epochs, 20.8 hours, and its reward factor is 195.
The core can hold 7,168 × 8,192 = 58,720,256 ETH, or 14,680,064 ETH if nobody goes above 2,048 ETH.

The price, from the presentation (ACDC #194): economic finality in the middle scenario falls "from 14 million to 9 million" ETH (Caspar Schwarz-Schilling, 00:27:50); the optimistic scenario has 85 % of the voting stake in the core (Barnabé Monnot, 00:34:29).
Two entities instead of two to three reach a third of the votes. An orbit validator that misses its one vote loses as much as a core validator that misses all votes of that time (Dima Gusakov, 00:48:13).
Why not a higher maximum balance: with few, large votes in a committee a big staker sometimes controls a whole committee and can reorganise the chain. Potuz in the chat (01:05:47), for a staker with 33 % (01:06:02; the 20 % is his spoken estimate at 00:51:59): at 8,192 ETH "~8 per year" with 43.8 million ETH staked and
"~8 per day" with 18.4 million; at 2,048 ETH "effectively never". So 8,192 is "actually the limit" (00:51:59).

Light clients: nothing replaces the sync committee in Izar. One proposal with two numbers: EIP-8576, first written as EIP-8566 (forum/26515.md, forum/30895.md; EIPs #13007; consensus-specs #6054 `core_root`, #6055).

## 3. The switch at Izar (`specs/izar/fork.md`)

- A registration counts only if its **latest write is finalized**: "The last update must therefore occur by the first slot of epoch `IZAR_FORK_EPOCH - 2`, or earlier if finality lags." An update after that also cancels the earlier one. The small fork before Izar removes this trap in practice.
- An unregistered validator gets a key derived from its BLS key, which nobody can sign with, exits at the fork epoch without using churn, and can withdraw 16,384 epochs later. A slashed one keeps its dates. `0x00` credentials: the balance stays locked for good, so
  change them before Izar (EIP-8365 stops new ones at Hegotá).
- Consolidations registered through EIP-8483 (and pending ones) are applied at once, without churn, up to the target's sweep threshold; the rest stays with the source. The target must be registered for itself.
- Proposers and PTCs of the fork epoch and the next are drawn again; no proposer preferences are sent for the fork epoch. No attestation with a target before the fork epoch enters a block after it.
- Registration record (EIP-8483): validator 150 B = address 20, BLS key 48, `pq_data` 80 (leanXMSS key 40 + VRF root 40, or 32 zero bytes + target's BLS key), sweep threshold 2. Builder 108 B. Call data 2,394 B (with the 2,264 B proof of possession) or 128 B for a consolidation.
  At most 1,024 requests leave the queue per block; about 200 a block can get in (Potuz, 00:19:17). `0x01` validators can register. An exit no longer removes a registration.

## 4. Gloas and Heze since 7 December

- EIP-8560: `on_block` fails for a block with an attester slashing; gossip REJECTs such a block and IGNOREs the `attester_slashing` topic. Reasons and price: `update-2026-12-22-consensus.md`, Section 3.
- The hand-written limits on list lengths (`verify_block_body_operation_limits`, `verify_execution_requests_limits`) and the type-specific size constants (`MAX_SIGNED_AGGREGATE_AND_PROOF_SIZE`, `MAX_ATTESTER_SLASHING_SIZE`,
  `MAX_SIGNED_EXECUTION_PAYLOAD_BID_SIZE`) are gone; each SSZ list type now has a `LIMIT` that decoding enforces.
- PTC thresholds are fractions of the committee size (`PAYLOAD_TIMELY_THRESHOLD_DENOMINATOR` = 2) instead of 256. `PTC_SIZE` in Gloas stays 512.
- `get_checkpoint_state`; `execution_payload_envelope_matches_block`; new rules to verify backfilled envelopes. The Gloas documents lost the note "work-in-progress".
- Hoodi after its fork: about 3.6 % of first slots of an epoch reorganised, 1.1 % before (chat of ACDT #108, 00:18:24, first look, cause open; missed blocks unchanged).

## 5. Execution layer and networking specifications

- The devp2p repository is now `ethereum/network-specs` (old URLs redirect): files moved to `execution/eth.md`, `execution/snap.md`, `transport/rlpx.md`, `discovery/…`, `broadcast/waggle.md`, `transport/libp2p.md`, `consensus/beacon.md`. `eth.md` and `snap.md` say `status: current`.
  Merged on 11 December, among others: the ECIES tag covers `AUTHDATA`; the node key in Hello must equal the handshake key, else disconnect with `0x09`; `skip` leaves out blocks (step `skip + 1`); receipts limit "10 MiB". Open: #340 (QUIC between nodes), #341 (snap/3), #338 (topic discovery), #322 to #324 (eth/74 to eth/76), #343.
- execution-apis: see `git -C sources/_clones/execution-apis log HEAD..upd-1223` (engine: null payload attributes, `newPayloadV4` checks, blob base fee, `eth_simulateV1`).
- QUIC is mandatory from Glamsterdam; the end of TCP with Noise and of mplex is planned for the fork after it (P2P call #13, 01:20:27).
- Clients: geth, besu, erigon, reth and nethermind have an `upd-1223` tag. Where a chapter quotes code with a line number and a commit, the quotation stays true for its commit; change it only if the behaviour changed.

## 6. New measurements and models (use with their assumptions)

- Csaba Kiraly, "What a node must receive in a post-quantum slot" (`pq-slot-bytes.md`, updated 23 December; https://notes.ethereum.org/@cskiraly/pq-slot-bytes): a node with 8 columns receives at least **1.26 MB a slot today, 2.70 MB under PQ Orbit, 9.47 MB under PQ-Gasper, 19.0 MB under EIP-8453**;
  with PQ Orbit's largest block and the largest payload at 200M gas, 9.0 MB.
- The same author, "Efficient networking for a post-quantum slot" (`forum/26514.md`, 22 December; https://ethresear.ch/t/26514): 1,000 simulated nodes. In the PQ Orbit slot plain gossipsub falls behind on 50/25 Mbit/s links; Gossipsub-Plus (one request at a time, paced announcements) and SEACAST met every deadline with a 1 MiB payload.
- "Post-quantum blocks and payloads: how large can they get" (`forum/26527.md`, 23 December). EIP-8554 "Fast Beacon Block Broadcast" (`forum/30908.md`).
- Devnets 2 to 4 with aggregates: `update-2026-12-22-consensus.md`, Section 5.

## 7. Signature repositories, 22 to 23 December

- The schemes themselves did not change. Only the quantum theorems did: ethereum/lean-xmss `85ea0cc` (23 December) and ethereum/lean-sphincs `395169f` (22 December). Rounds (depth `d`) and signing requests (budget `q`) are now separate limits.
- leanXMSS: (1,560·P·d² + 288,000,000·P·d) / 2^160 + 1/2^84 for one user with 2^32 requests; + 1/2^44 for 2^40 users with 2^72 requests. The 1/2 guarantee (d ≤ 2^40, P·d ≤ 2^109) is unchanged.
- leanSPHINCS, 2^40 users: first coefficient 768,759,040 (`standard`) and 69,234,809 (`automated`); one user unchanged. Chapters 25 (25.4.4) and 26 (26.8.8, 26.11) carry the new values.
- Old file URLs of `ethereum/devp2p` (`/blob/master/rlpx.md` and so on) now answer 404, because the redirect keeps the old path. Links must use the new paths.

## 8. Active validators on 23 December 2026

- Source: public beacon API `https://ethereum-beacon-api.publicnode.com/eth/v1/beacon/states/head/committees`, read on
  23 December 2026, epoch 497,948 (first slot 15,934,336, 14:27:35 UTC): 679,424 validators in the committees of the
  epoch, 64 committees per slot, 21,232 votes per slot.
- 18 November 2026: 786,795. Kiraly's note counts 736,480 at slot 15,818,016 (7 December).
- The worked examples of the book keep the count of 18 November; Chapters 1, 14, 21, 24 and Appendix D name the new one.

## 9. The plan page of the Ethereum Foundation's post-quantum team (read 23 December 2026)

- https://pq.ethereum.org/plan/ replaces the fork table of June 2026. "The target for Ethereum's post-quantum transition is H1 2027." Placements: **Hegotá Q1 2027**, **Izar "Q1/Q2 2027", "date open"**, leanVM ready at the end of July 2027 (code freeze, formal verification, external audits), then "a later fork" (J* is a placeholder) with full attestation (PQ-Gasper or PQ-DC, "Undecided"), leanDA sampling and leanSPHINCS aggregation. "Everything that needs leanVM starts after that."
- The roadmap on that page is marked "Review draft of 23 December 2026 ... Other dates and placements are not yet checked against published sources." So: a plan, not a schedule. Only ACDC/ACDE decisions are a schedule.
- Preregistration contract (EIP-8483): deployment "about mid-January 2027, a date that is not decided yet".
- 0x00 withdrawal credentials are disabled at Hegotá (holders must move to 0x01 or 0x02 to preregister); what happens to the stake of those who do not is open.

## 10. orb-devnet-0 is running (correction)

- On ACDT #108 (21 December, 00:12:13) Justin Traglia said "I saw that it was, shut down, I think"; Parithosh Jayanthi answered only that nodes "ran out of disk" because blob expiry was not set. **The devnet was not shut down.** The plan page lists it as live, and its public explorer https://dora.orb-devnet-0.ethpandaops.io shows new epochs on 23 December.
- Read on 23 December 2026, 14:40 UTC, epoch 1,486 (genesis 17 December 00:04:48 UTC, PQ Orbit from epoch 0, `MAX_EFFECTIVE_BALANCE` still 2,048 ETH):
  - 45,116 active validators with 22,782,183 ETH. Core 7,168 of 7,168 with 13,917,537 ETH (61.09 % of the active stake); orbit 1,024 of 1,024 with 254,386 ETH (1.12 %). Core entry balance 726 ETH. Changes at this epoch: 1 validator in and 1 out of the core, 1,005 in and 1,005 out of the orbit.
  - The 98 epochs before (about 10.5 hours): all finalized; median 29 blocks per 32 slots (22 to 32; mean 91 %); target votes 88.4 to 92.2 % of the attesting stake, median 92.1 %; head votes 77.5 to 89.2 %.
  - About 40 to 53 nodes of Lighthouse, Lodestar, Prysm, Teku, Nimbus and ethlambda (and one more name, "silver"), all with geth; four Lighthouse nodes and two Prysm nodes were still synchronizing.
- It is a devnet on servers: these numbers show that the rules work, not that home links carry them. No delivery times across the network are published; the explorer shows only when a block arrived at its own node.

## 11. The strawmap of 14 December 2026

Read as an image and as a PDF export of the drawing behind https://strawmap.org (copy: `sources/raw/update-2026-12-23/strawmap-2026-12-14.png`). The dates stand on the lines after a fork's column, so a date is the end of the column: Glamsterdam early 2027, Hegotá mid 2027, I* late 2027, J* early 2028, K* late 2028, L* mid 2029.

- Hegotá: leanXMSS registrations, leanVM proofs, leanSPHINCS frame, frame transactions, account migration.
- I* (= Izar): leanXMSS attestations, leanDA sampling, mempool aggregation, recent roots, leanPCS frame, keyed nonces; the milestone "PQAI L1". Arrows lead from leanVM to the first three. PQ Orbit does not appear; it was scheduled eight days later.
- J*: decoupled consensus, FOCIL, distributed blob reconstruction, fast payload broadcast, partitioned binary tree, data repricing.
- K*: quick slots, tapered issuance burn, leanCL, remove blob transactions, payload sampling, mandatory 1-of-1 proofs.
- L*: 1-round finality, attester-proposer separation, tech debt reset, real-time cl-asm proofs, "p2p unification" (called "ethp2p unification" in the version of 2 November), native rollups; "slot duration decreases" from here on.
- Longer term: return to 1M attesters. The note "128K attester cap" of November is gone.

The strawmap contradicts pq.ethereum.org/plan on two points: leanDA sampling and aggregation (I* against "a later fork"), and the date of Hegotá (mid 2027 against Q1 2027). The book gives both and calls neither a schedule.

## 12. The carriers for pieces (read 23 December 2026)

- Waggle: `broadcast/waggle.md` in ethereum/network-specs, merged 11 December 2026 as #334 (`5c424d4`), status experimental. `ObjectPieces` has the fields `objectID` = 1, `piecesMetadata` = 2, `pieces` = 3. The August draft (libp2p/specs #732, still open) has 2, 3, 4 under the same protocol ID `/waggle/1.0`. The main branches of sigp/waggle (Rust) and go-waggle (Go) still have the old numbers; nim-libp2p moved on 19 December.
- WOOF is EIP-8529 (EIPs #12792, head `2d8a596`) and, since 22 December, also `consensus/woof.md` in network-specs #343. Both are open.
- EIPs #12674 (Wildcomb) changed by 10 December (head `921fae2`): messages and their meanings are required, SEACAST's schedule is a recommendation.
