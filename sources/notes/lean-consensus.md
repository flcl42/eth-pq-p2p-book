# Lean consensus (formerly "beam chain"): spec, devnets, networking

## 1. Scope

Lean Ethereum's consensus redesign ("lean consensus", the `lstar` fork in leanSpec) as specified in `leanEthereum/leanSpec` and as run in the pq-devnet-0 ... pq-devnet-5 interop series, with emphasis on its networking layer, its relation to today's beacon chain, and the 2026 shift of the mainnet post-quantum (PQ) plan toward "PQ Gasper" / decoupled consensus. Research date: 2026-11-18.

**Spec location check (2026-11-18).** The spec has not moved or been renamed. `leanEthereum/leanSpec` is still the canonical home (linked from pq.ethereum.org and leanroadmap.org; `gh search repos leanSpec` finds no successor). Its `main` branch has had no commit since `0b7d33e` (2026-09-02, "refactor(ssz): depend on the released SSZ specification (#1205)"); open PRs/issues continue to Oct 2026. The clone used here: `sources/_clones/leanEthereum_leanSpec` (identical commit to the 2026-11-02 clone in `C:\Temp\ethp2p-research\leanSpec`). The SSZ spec was moved out of leanSpec to `ethereum/ssz-specs` (pqi #49, 2026-07-29). The mainnet-oriented PQ consensus work now happens in `ethereum/consensus-specs` branches (`pq` = "PQ Gasper", `pq-dc` = PQ decoupled consensus; see raw/consensus-evolution/SPEC_COMMITS.txt), not in leanSpec.

## 2. Timeline

| Date | Event | Source |
|---|---|---|
| 2024-11 (Devcon SEA) | Justin Drake proposes the "beam chain", a from-scratch consensus-layer redesign | leanroadmap.org "Learning" list (talk links); `raw/lean-consensus/lr.txt` |
| 2024-11-06 | 3SF post "3-Slot-Finality: SSF is not about Single Slot" (D'Amato, Saltini, Tran, Zanolini) | https://ethresear.ch/t/20927 ; raw/consensus-evolution/er_20927.md |
| 2025-01-? | Hash-based multi-signatures paper (Drake, Khovratovich, Kudinov, Wagner), ePrint 2025/055 | https://eprint.iacr.org/2025/055 |
| 2025-02-14 | Lean (beam) call #1 (social layer); calls #2 (PQ) 02-28, #3 (P2P) 04-04, #6 (3SF) 05-16, #7 (PQ sub-spec) 09-05 | leanroadmap.org "Videos"; ethereum/pm issues 1327, 1336, 1389, 1448, 1717 |
| 2025-04-30 | Last commit to Vitalik's `ethereum/research/3sf-mini` reference code | `gh api repos/ethereum/research/commits?path=3sf-mini`; raw/lean-consensus/3sf-mini/ |
| 2025-07-18 | PQ Interop breakout #1: Zeam and Ream devnet proposals | leanEthereum/pm meetings/meeting-01.md |
| 2025-07-31 | "lean Ethereum" blog post: "lean consensus is beacon chain 2.0 ... formerly branded as beam chain" | https://blog.ethereum.org/2025/07/31/lean-ethereum ; raw/lean-consensus/blog_lean_ethereum_2025-07-31.txt |
| 2025-08-08 | Vitalik, "LMD GHOST with ~256 validators and a fast-following finality gadget" (origin of the "heartbeat") | https://ethresear.ch/t/22856 |
| 2025-08 | Breakouts settle devnet-0 basics: static peers (no discv5), gossipsub v1 (no scoring), 3SF-mini, variable-length 4000-byte signature container | pm meetings 02-06 |
| 2025-10-06 | pq-devnet-0 completed (Ream, Zeam, Qlean; no PQ signatures) | leanEthereum/pm pq-interop/README.md |
| 2026-01-20 | pq-devnet-1 completed (leanSig signing + naive concatenation; 5 clients) | same |
| 2026-01 | EF workshop where the "strawmap" originated | strawmap.org FAQ |
| 2026-02-18 | `lean_consensus.pdf` (87-page educational companion) built | PDF metadata; raw/lean-consensus/lean_consensus_pdf.txt |
| 2026-02-27 | pq-devnet-2 completed (leanMultisig aggregation, no recursion); 24 h+ continuous finality milestone | pm README; pqi #28 |
| 2026-03-26 | pq-devnet-3 completed (separate aggregator role, `attestation_{subnet_id}` + `aggregation` topics, 5 intervals x 800 ms) | pm README; pqi #29-33 |
| 2026-03-11 | Decision: 2 keys per validator (proposer + attester) | pqi #30 |
| 2026-04-08 | "PQ features complete" for the devnet line: Poseidon1, ZK-friendly XMSS encoding, recursive aggregation merged into spec | pqi #34 |
| 2026-04-22 | Decision to name the spec fork "Lean Fork" instead of devnet versions (became `lstar`) | pqi #36 |
| 2026-04-29 | Devnet-5 scope: single block-level proof; binary-tree propagation design replaced by proof disaggregation; PQ heartbeat (Goldfish) proposed | pqi #37 |
| 2026-05-13 | Decision: stay on 3SF-mini, defer Goldfish | pqi #39 |
| 2026-05-20 | Devnet-5 spec merged (single proof per block); discv5 removed from spec; spec freeze | pqi #40 |
| 2026-06-05 | ethresear.ch "Exploring the design space for a PQ public key registry for Ethereum validators" (Coratger, Wambsgans, ...) | raw/discord-post-quantum/ethresearch/pq-pubkey-registry.md |
| 2026-06-07 | EIP-8292 "Post-Quantum Attestation Aggregators" created | raw/lean-consensus/eip-8292.md |
| 2026-06-10 | devnet-4 multi-subnet interop abandoned; all teams on devnet-5 | pqi #43 |
| 2026-06-24 | Decision to raise devnet-5 slot time above 4 s (value TBD); never implemented in spec | pqi #45; leanSpec `config.py` still 4 s |
| 2026-06-27 | pq.ethereum.org FAQ: L* = "PQ attestations, real-time CL proofs, leanVM" | raw/pq-transport/pq-ethereum-org.txt; `raw/lean-consensus/pq.txt` |
| 2026-07-22 | ethlambda adds ethp2p as an extra transport, interoperating with Zeam | pqi #48 |
| 2026-07-29 | Last PQ Interop call (#49); calls paused for August; SSZ spec moved to ethereum/ssz-specs | pqi #49 |
| 2026-09-02 | Last leanSpec `main` commit | git log |
| 2026-09-30 | ethlambda announces Ethereum mainnet (beacon) support | Discord #post-quantum 2026-09-30 |
| 2026-10-10..12 | 2nd PQ Research Workshop, Cambridge | https://pq.ethereum.org/cambridge/ |
| 2026-10-13..15 | Cambridge Fast Finality (decoupled consensus) workshop; session "Lean clients: experience so far, future direction" | raw/consensus-evolution/cef_cambridge.md |
| 2026-10 (bitminetech) | lantern-lean repository archived | `gh api repos/bitminetech/lantern-lean` |
| 2026-11-02 | Strawmap revision: leanXMSS "PQ attestations" CL headliner in J*, decoupled consensus in I*, 1-round finality in L* | raw/pq-transport/strawmap-2026-11-02.png |
| 2026-11-17 | PQ-CL breakout #1 (ethereum/pm #2304): "PQ Gasper" on Glamsterdam; same day `pq-dc` branch "Replace PQ-Gasper with decoupled consensus in the PQ specs" | forkcast pqcl/2026-11-17_001; SPEC_COMMITS.txt |

## 3. How it works

All code references are to leanSpec `main` @ `0b7d33e` (2026-09-02), path prefix `src/lean_spec/`, unless stated otherwise. The fork is called `lstar` (`spec/forks/lstar/spec.py`: `NAME = "lstar"`, `VERSION = 4`, `GOSSIP_DIGEST = "12345678"`), after the strawmap's star naming (L*). The educational PDF `lean_consensus.pdf` (Feb 2026) describes an older devnet-2-era version (4 x 1 s intervals, TCP fallback, discv5); where it disagrees with the code, the code is current.

### 3.1 What lean consensus changes vs. the beacon chain (Gasper), and what it keeps

Design goals as stated by the sources:

- leanroadmap.org "Key ideas": *Lean Consensus*: "a complete redesign of Ethereum's consensus layer, hardened for security, decentralization, and finality in seconds"; *Lean Cryptography*: "hash-based signatures ready for both SNARKs and quantum computers, one simple building block powering everything"; *Lean Governance*: "strategic bundling of protocol upgrades"; *Lean Craft*: "minimalism, modularity, and formal verification".
- Drake, blog 2025-07-31: lean consensus = "beacon chain 2.0: hardened for ultimate security and decentralization, plus finality in seconds"; hash-based aggregate signatures replace BLS in the CL; "fort mode" (survive quantum computers, nation states) and "beast mode" (1 gigagas/s L1, 1 teragas/s L2).
- leanroadmap research tracks (the original beam-chain bundle): hash-based multi-signatures, PQ aggregation with a minimal zkVM, faster finality (3SF), 4-second slots, P2P modernisation (gossipsub v2, set reconciliation, grid topology) "to enable Lean Consensus's 4-second block times and increased validators from reduced staking requirements (32 ETH to 1 ETH)", attester-proposer separation, rainbow staking, formal verification, Poseidon cryptanalysis.
- `lean_consensus.pdf` ch. 1.3: "holistic redesign ... revisit core components (such as validator responsibilities, committee structures, signatures, block production flow, etc) with a bias toward minimality, clearer invariants"; "ossification accelerationism": "batch major architectural changes into one big upgrade, instead of spreading them across many incremental hard forks".
- PDF ch. 3.5: 4-second slots because of (1) confirmation latency for L2 settlement, (2) LVR / price staleness of AMMs, (3) "resource smoothing" (smaller, more frequent blocks). Ch. 3.6: explicit intervals as a counter-measure to timing games.
- pm meeting-01 (2025-07-18), Zeam's proposal: prove PQ signatures work, multi-client interop, "test bed for P2P research ... required in the larger signatures and the kind of validator set that we are trying to target", scale 1,000 -> 1M validator keys, 98% attestation correctness; "whether it's implemented as a Beam hard fork or just absorbed by the normal Beacon research and development. It's a win-win for us in both scenarios."

What the current `lstar` spec actually contains, compared with the beacon chain:

| Aspect | Beacon chain (Gasper, mainnet) | lean `lstar` spec |
|---|---|---|
| Slot | 12 s, 32-slot epochs | 4 s (`SECONDS_PER_SLOT = 4`), no epochs |
| Intra-slot structure | attest at 4 s, aggregate at 8 s | 5 intervals x 800 ms (`INTERVALS_PER_SLOT = 5`) |
| Who votes | each validator once per epoch | every validator every slot |
| Finality gadget | Casper FFG on epoch checkpoints | 3SF-mini on slot checkpoints |
| Fork choice | LMD-GHOST + proposer boost + FFG filters | LMD-GHOST from latest justified root; no proposer boost; "safe target" (2/3) bounds vote targets |
| Signatures | BLS12-381, 96-byte sig, native aggregation | XMSS (leanSig), 2,536-byte prod sig in spec; aggregation by SNARK proof (leanMultisig/leanVM) |
| Keys per validator | 1 BLS key | 2 XMSS keys: `attestation_public_key`, `proposal_public_key` (`Bytes52` each) |
| Proposer selection | RANDAO shuffling, balance-weighted | round robin `slot % num_validators` |
| Validator lifecycle | deposits, exits, slashing, balances, rewards | none: fixed genesis registry, weight 1, no slashing, no rewards; `VALIDATOR_REGISTRY_LIMIT = 2**12` |
| Committees / subnets | 64 committees per slot, 64 attestation subnets, VRF-selected aggregators | `ATTESTATION_COMMITTEE_COUNT = 1` (devnets configure more), subnet = `validator_index % committee_count`, aggregators opt in by configuration |
| Block body | operations + execution payload | only `attestations` (no execution payload in spec; ethlambda demoed Engine API integration outside the spec, pqi #40) |
| Block signature | proposer BLS signature | one `MultiMessageAggregate` proof covering all attestations and the proposer's XMSS signature over the block root |
| Networking | libp2p over TCP and QUIC, Noise, yamux/mplex, discv5, gossipsub v1.1 with scoring | libp2p over QUIC only (TLS 1.3, secp256k1 identity), static bootnodes, gossipsub v1.2 (`/meshsub/1.2.0`), no peer scoring, 3 req/resp protocols |

Kept from the beacon chain: SSZ and snappy, libp2p and gossipsub, the beacon message-id function, LMD-GHOST, Casper-style source/target/head votes with a 2/3 threshold, checkpoints as (root, slot), ENR (EIP-778) with `eth2`/`attnets` keys, and the req/resp wire format.

### 3.2 Containers (`spec/forks/lstar/containers/`)

```
Checkpoint        { root: Bytes32, slot: Slot }                         # 40 bytes
AttestationData   { slot: Slot, head: Checkpoint, target: Checkpoint, source: Checkpoint }   # 128 bytes
Attestation       { validator_index: ValidatorIndex, data: AttestationData }
SignedAttestation { validator_index, data, signature: Signature }      # attestation key
AggregatedAttestation       { aggregation_bits: AggregationBits, data: AttestationData }
SignedAggregatedAttestation { data: AttestationData, proof: SingleMessageAggregate }
SingleMessageAggregate      { participants: AggregationBits, proof: ByteList512KiB }
MultiMessageAggregate       { proof: ByteList512KiB }
BlockBody   { attestations: List[AggregatedAttestation, VALIDATOR_REGISTRY_LIMIT] }
BlockHeader { slot, proposer_index, parent_root, state_root, body_root }
Block       { slot, proposer_index, parent_root, state_root, body }
SignedBlock { block: Block, proof: MultiMessageAggregate }
Validator   { attestation_public_key: Bytes52, proposal_public_key: Bytes52, index: ValidatorIndex }
State { config: GenesisConfig{genesis_time}, slot, latest_block_header, latest_justified, latest_finalized,
        historical_block_hashes: List[Bytes32, 2**18], justified_slots: BitList[2**18],
        validators: List[Validator, 2**12], justifications_roots: List[Bytes32, 2**18],
        justifications_validators: BitList[2**18 * 2**12] }
```

- `AggregationBits` = `BitList[VALIDATOR_REGISTRY_LIMIT]`; empty bitfields are rejected (`EMPTY_AGGREGATION_BITS`).
- `HISTORICAL_ROOTS_LIMIT = 2**18`: "approximately 12.1 days" of 4 s slots (`config.py`).
- `justifications_validators` is the flattened per-root vote bitfield (one N-bit segment per tracked root, roots sorted for determinism).
- Store (`containers/store.py`): `time` (in intervals), `head`, `safe_target`, `latest_justified`, `latest_finalized` (documented as "reorg-mutable ... never a safety guarantee"), `blocks`, `states`, `attestation_signatures` (raw signatures, aggregators only), `latest_new_aggregated_payloads` (pending) and `latest_known_aggregated_payloads` (counted by fork choice).
- The proof wrapper's verifier needs the public keys and messages supplied from outside: "Compact public-key-free representation"; the block verifier rebuilds the key lists from the bitfields and the registry.

### 3.3 Slot timing and duties

Constants (`spec/forks/lstar/config.py`): `SECONDS_PER_SLOT = 4`, `INTERVALS_PER_SLOT = 5`, `MILLISECONDS_PER_INTERVAL = 800`, `GOSSIP_DISPARITY_INTERVALS = 1`, `JUSTIFICATION_LOOKBACK_SLOTS = 3`, `MAX_ATTESTATIONS_DATA = 8`, `ATTESTATION_COMMITTEE_COUNT = 1`.

Interval schedule (`timeline.py` `tick_interval`; `node/validator/service.py`; pq-devnet-3 plan table):

| Interval (offset) | Proposer | Attester (every validator) | Aggregator | Store |
|---|---|---|---|---|
| 0 (0-800 ms) | builds block on current head (ticks to interval 0, `accept_new_attestations`), merges proofs, publishes `SignedBlock` | - | - | if a proposal arrived: pending -> known |
| 1 (800-1600 ms) | - | waits up to 8 x 50 ms for this slot's block, recomputes head, signs and publishes `SignedAttestation` to `attestation_{subnet}` | collects raw signatures | - |
| 2 (1600-2400 ms) | - | - | `aggregate()`: one `SingleMessageAggregate` per distinct `AttestationData`, published to `aggregation` | - |
| 3 (2400-3200 ms) | - | - | - | `update_safe_target` ("fast-confirmation point") |
| 4 (3200-4000 ms) | - | - | - | `accept_new_attestations`, recompute head |

Code rationale (`timeline.py`): "Aggregation waits until interval 2 so a block proposed at the slot start has time to propagate and gather votes before they are bundled. Fast confirmation sits at interval 3, after aggregates exist, so the safe target reflects the freshest votes the node has seen." Votes are held pending and counted at fixed points to reduce the benefit of fine-grained timing (PDF ch. 3.2, 3.6). Vitalik's 3sf-mini simulation (`raw/lean-consensus/3sf-mini/p2p.py`) used four quarter-slot points: propose at 0, vote at 1/4, safe target at 2/4 ("this must be done here to ensure that, assuming network latency assumptions are satisfied, anything that one honest node receives by this time, every honest node will receive by the general attestation deadline"), accept votes at 3/4. Devnet-0 to devnet-2 used 4 intervals of 1 s (devnet-0 `chain.md`: `SLOT_DURATION_MS = 4000`, `INTERVALS_PER_SLOT = 4`); devnet-3 inserted the aggregation interval, giving 5 x 800 ms.

Network delivery budget implied by the schedule:
- block: proposed at t=0, voted on from t=800 ms, so gossip plus proof verification must reach most validators within about 800 ms (the validator waits at most 400 ms more).
- raw attestations: published at about 800 ms, aggregated at 1600 ms: about 800 ms on the subnet mesh.
- aggregates: published at 1600 ms plus proving time; needed by all nodes by 2400 ms (safe target) and 3200 ms (acceptance), and by the next proposer before 4000 ms, who must then build the block-level proof.
- Measured: P95 aggregation 3-4 s against the 0.8 s interval (pqi #40, #41, #48); type-2 (block-level) proof 2.5-2.8 s on 8-core machines (pqi #44, #45); block propagation P95 about 2 s at a 50 Mbps cap with 64 nodes (pqi #43). The interval budget was never met at scale on commodity hardware.

### 3.4 Proposals, attestations, safe target, fork choice

- Proposer: `ValidatorIndex.proposer_for_slot(slot, n) = slot % n`.
- `produce_attestation_data`: head = store head; target = `get_attestation_target`; source = `store.states[head].latest_justified` ("The store can advance its justified from a minority fork the head never extended. Voting with the head's justified keeps the source on the chain the vote extends.").
- `get_attestation_target`: from the head, walk back at most `JUSTIFICATION_LOOKBACK_SLOTS = 3` parents while the block is above `max(safe_target.slot, finalized.slot)`; then keep walking back until the slot is justifiable after the finalized slot.
- `update_safe_target`: LMD-GHOST walk from the latest justified root over the *pending* aggregated votes, only following children with weight `>= ceil(2N/3)`.
- `update_head`: LMD-GHOST from `store.latest_justified.root` over each validator's latest vote taken from *known* aggregated proofs; ties to the lexicographically larger root; equal-slot equivocations to the larger `hash_tree_root(AttestationData)`; votes with head at or below the finalized slot ignored. Block-carried votes enter with an empty proof set and add no head weight until per-vote proofs arrive on gossip ("deferred by up to one slot", `on_block`), because the block's merged proof is never split for fork choice.
- Gossip attestation checks (`validate_attestation`): source/target/head blocks known; `source.slot <= target.slot <= head.slot`; checkpoint slots equal block slots; source ancestor of target and target ancestor of head; head descends from finalized; `data.slot >= head.slot`; `data.slot <= (store.time + 1) // 5` in intervals (one-interval skew margin, not a whole slot: "the early window lets an adversary pre-publish next-slot aggregates"). Keys come from the target block's post-state.
- Block import (`on_block`): parent state known; `block.slot - parent.slot <= HISTORICAL_ROOTS_LIMIT`; `block.slot <= current_slot + 1`; no duplicate `AttestationData`; `verify_signatures`; then `state_transition` (signatures are checked outside the STF).
- Block building (`block_production.py` `build_block`): fixed-point loop, because "a vote may only build from an already-justified source. Yet including votes is the act that justifies those sources": select proofs (greedy set cover), apply STF, re-anchor on newly justified checkpoint, repeat until nothing is added. Same idea as `propose_block` in the 3sf-mini simulation.

### 3.5 3SF-mini: exact rules, example, comparison

Justifiability (`slot.py` `Slot.is_justifiable_after`, from Vitalik's `is_justifiable_slot`): with `delta = slot - finalized_slot >= 0`, the slot is justifiable iff
1. `delta <= 5` (`IMMEDIATE_JUSTIFICATION_WINDOW = 5`), or
2. `delta` is a perfect square (9, 16, 25, 36, ...), or
3. `delta` is pronic `x^2 + x` (6, 12, 20, 30, 42, ...), tested as `4*delta + 1` being an odd perfect square.

Justifiable deltas: 0-6, 9, 12, 16, 20, 25, 30, 36, 42, 49, 56, ... The 3sf-mini comment: "This gives us a backoff technique and ensures finality keeps progressing even under high latency". PDF ch. 6.5.3.2: it "limits the number of candidate links that nodes must track ... and it constrains long-range attacks". The gap between candidates grows like sqrt(delta), so after a long outage honest validators converge on a sparse set of common targets.

`process_attestations` (`state_transition.py`), per `AggregatedAttestation` in the block (more than `MAX_ATTESTATIONS_DATA = 8` distinct `AttestationData` makes the block invalid):
- Ignored (block stays valid) if: source slot not justified; target slot already justified; any of source/target/head roots not on this chain (`historical_block_hashes`; zero hash never matches); `target.slot <= source.slot`; target not justifiable after the finalized slot.
- Otherwise set the voters' bits in the tally for `target.root`.
- Threshold: justified when `3 * count >= 2 * validator_count` (weight 1 each).
- On justification: `latest_justified` only moves forward (`target.slot > latest_justified.slot`); set the `justified_slots` bit; delete the tally.
- Finalization: if `source.slot > finalized_slot` and **no slot strictly between source and target is justifiable** (relative to the current finalized slot), then `latest_finalized = source`; rebase `justified_slots` and drop tallies at or below the new finalized slot.
- Genesis: the first block forces its parent (slot 0) to justified and finalized (`process_block_header`).

**Worked example A (happy path).** 4 validators, so 3 votes are needed (3*3 = 9 >= 8). Genesis G at slot 0 is justified and finalized.
1. Slot 1: block B1 published. In interval 1 of slot 1, V0, V1, V2 vote `source (G,0) -> target (B1,1)` (delta 1, justifiable).
2. Slot 2: block B2 carries these 3 votes. B1 is justified. Finalization check fails (`source.slot 0 > finalized 0` is false). In slot 2 the validators vote `source (B1,1) -> target (B2,2)`.
3. Slot 3: block B3 carries them. B2 is justified; source slot 1 > 0 and no slot lies strictly between 1 and 2, so **B1 is finalized**.
B1 is final once B3 is processed, i.e. 2 slots after its own slot (8 s), assuming every vote is aggregated and included on time; in the spec the next proposer includes the previous slot's aggregates.

**Worked example B (sparse targets after an outage).** Finalized slot F = 100. Justifiable slots: 100-106, 109, 112, 116, 120, 125, 130, 136, ...
- 109 justified, then 2/3 vote `109 -> 112`: slots 110-111 (deltas 10, 11) are not justifiable, so justifying 112 **finalizes 109**.
- 106 justified, then 2/3 vote `106 -> 112`: 112 is justified, but 109 (delta 9) lies between and is justifiable, so 106 is **not** finalized.
- Votes with target 110 or 111 are ignored by the STF; honest validators never cast them because `get_attestation_target` walks back to a justifiable slot.

**Differences from Casper FFG as used in Gasper.**
- Checkpoints are (root, slot) for every slot, not epoch-boundary checkpoints; all validators vote every slot, so the gadget runs once per slot.
- Gasper finalizes on k-epoch links via justification bits (e.g. source justified at epoch e, target e+1). 3SF-mini generalises "adjacent" to "no justifiable slot in between", which only works because the justifiable set is sparse.
- No slashing (no double/surround vote processing) and no balances in lstar, so accountable safety is not enforced.
- Source is the head chain's latest justified checkpoint; no unrealized justification / pull-up logic.

**Differences from Vitalik's 3sf-mini code** (`raw/lean-consensus/3sf-mini/consensus.py`, last change 2025-04-30): the original justifies when `count == (2*N)//3` (floor, fires once), lstar uses `3*count >= 2*N`; lstar requires `source.slot > finalized_slot` before finalizing and never moves justification backward; lstar caps distinct `AttestationData` per block and rejects out-of-registry bits; LMD tiebreak original (weight, slot, hash), lstar (weight, root).

**Differences from full 3SF** (ethresear.ch/t/20927, raw/consensus-evolution/er_20927.md): 3SF uses fast confirmation of the previous slot's block to choose FFG targets, an extended justification rule ("An FFG-vote (Bs,ss)->(Bt,st), provided that the source checkpoint (Bs,ss) is justified, is considered contributing to the justification of any checkpoint (B',st) where Bs <= B' <= Bt"), ordering of same-slot checkpoints by block slot, and a modified finalization rule; it finalizes an honestly proposed block within 3 slots with one voting phase per slot (slot length 4 Delta in 3SF vs. 6 Delta for the earlier SSF protocol). 3SF-mini omits the extended rule and fast-confirmation-based targets and instead uses the safe-target heuristic, the 3-slot lookback and the justifiability backoff. Devnet docs call it "modified 3SF-mini". The leanroadmap "Faster Finality" track lists 3SF as the long-run target; pq-interop meeting-03 (2025-07-30) "debated full 3SF vs. mini ... agreed to use mini for DevNet-0".

### 3.6 Signatures (leanSig / XMSS) and aggregation (leanMultisig / leanVM)

Signature interface (`spec/crypto/xmss/`, `TARGET_SIGNATURE_SCHEME.verify(public_key, slot, message, signature)`): the XMSS leaf index is the **slot** (stateful one-time-per-slot keys); the message is `hash_tree_root(AttestationData)` for votes and `hash_tree_root(Block)` for the proposer.

`PROD_CONFIG` (`xmss/constants.py`): `LOG_LIFETIME = 32` (2^32 slots, about 544 years at 4 s), `DIMENSION = 46` chains, `BASE = 8`, `Z = 8`, `Q = 127`, `TARGET_SUM = 200`, `PARAMETER_LENGTH = 5`, `RAND_LENGTH_FIELD_ELEMENTS = 7`, `HASH_LENGTH_FIELD_ELEMENTS = 8`, `CAPACITY = 9`, KoalaBear field (4-byte elements), Poseidon. The key is split into a top tree and bottom trees of `2^(LOG_LIFETIME/2)` leaves each (only a window of bottom trees must be prepared; the validator service loops `while slot not in scheme.get_prepared_interval(secret_key)`).

Sizes computed from the spec formula (`SIGNATURE_LENGTH_BYTES`): path 32 x 8 x 4 = 1,024 B; randomness 7 x 4 = 28 B; chain ends 46 x 8 x 4 = 1,472 B; SSZ offsets 12 B; **total 2,536 B per signature**. Public key: root 8 x 4 = 32 B + parameter 5 x 4 = 20 B = **52 B** (`Bytes52`). Compare BLS: 96 B signature, 48 B key (EIP-8292).

Size history and conflicts: devnet-1 parameters "64 hash chains, chain length 8, lifetime 2^32, activation 2^18" (pm pq-devnet-1.md); devnet-3 plan "Signature size: ~3100 KiB" (sic; certainly about 3,100 bytes) and "Proof size: ~350 KiB ... expecting ~256 KiB ... possibly closer to 128 KiB"; pqi #48: a "sub-MTU XMSS signature branch (~1KB vs ~3KB)" exists; pqi #49: leanVM main uses sub-MTU XMSS and "clients must switch signing from lean-sig repo to LeanVM-internal implementation"; EIP-8292: "the instance currently used by the leanVM aggregation engine is about 1.17 KiB". leanSpec issue #1210 (2026-10-13): the spec "specifies XMSS over Poseidon, with a public key of root + parameter [52 bytes]. Every client on the shared devnet now runs leanVM's BLAKE2s XMSS, whose public key is the bare 32-byte root ... the spec's generated fixtures cannot be consumed". So the deployed devnet signature (about 1.2 KB, BLAKE2s-based, 32-byte key) differs from the frozen spec (2,536 B, Poseidon, 52-byte key).

Aggregation objects (`containers/aggregation.py`; calls into the Rust `lean_multisig_py` bindings):
- `SingleMessageAggregate.aggregate(children, raw_xmss, message, slot)`: folds fresh XMSS signatures and child proofs over the same message into one proof ("type 1" in call jargon). Participants = union of fresh indices and children's bitfields.
- `MultiMessageAggregate.aggregate(single_message_aggregates, public_keys_per_aggregate)`: merges per-message proofs over distinct messages into one block-level proof ("type 2").
- `MultiMessageAggregate.split_by_message(...)`: recovers a per-message proof from the block proof (proof disaggregation, pqi #37: "Multi-message proof disaggregation confirmed possible; removes binary tree complexity").
- `LOG_INVERSE_RATE = 2` in prod (1 in tests): Reed-Solomon inverse rate of the leanVM/WHIR proof system; higher means smaller proofs and slower proving (pq-devnet-4 plan: valid 1-4).
- Proof field: `ByteList512KiB`, so 512 KiB is the hard bound per proof.

Aggregation flow (devnet-3 onward; EIP-8292):
1. Every validator signs one `AttestationData` per slot with its attestation key and publishes `SignedAttestation` on `attestation_{validator_index % committee_count}`.
2. Aggregator nodes (opt-in: CLI `--is-aggregator`, ENR `is_aggregator`; optional extra `--aggregate-subnet-ids`) subscribe to their subnets, verify and pool signatures, and at interval 2 run `aggregate()`: per distinct data, reuse existing proofs by greedy set cover (new pool first, then known pool), add uncovered raw signatures sorted by index, prove, publish `SignedAggregatedAttestation` on the global `aggregation` topic. Aggregation is skipped if there are no new raw signatures and fewer than two child proofs.
3. All nodes verify aggregates (`on_gossip_aggregated_attestation`) and use them for safe target and fork choice. Non-aggregators never store raw signatures.
4. The proposer selects proofs per data (at most `MAX_ATTESTATIONS_DATA = 8` distinct data, a maximum, not a requirement, pqi #43), wraps its own block-root signature (proposal key) as a singleton aggregate, and merges everything into one `MultiMessageAggregate` carried in `SignedBlock.proof` (`node/validator/service.py` `_sign_block`). The proposal key is separate so the proposer's attestation and block signature at the same slot do not reuse one XMSS leaf (pqi #29: "Short-term: use even/odd XMSS indices; long-term: dual key system with independent lifetimes"; pqi #30 adopted 2 keys).
5. EIP-8292 adds: a node with at least `SUBNET_COMMITTEES * 32 ETH` of stake "SHOULD act as a super-aggregator" covering all subnets (by analogy with PeerDAS supernodes); no rewards yet; liveness requires at least one aggregator per subnet.

Benchmarks quoted by the sources: EIP-8292 single-message proof sizes 125 sigs about 185 KiB, 250 about 194 KiB, 500 about 206 KiB, 1000 about 227 KiB; proving 1000 signatures 11.0 s (2 cores), 3.7 s (8 cores), 2.6 s (16 cores); memory 1.5-6.6 GiB; leanVM soundness "roughly 124-bit classical and 62-bit quantum security". Discord 2026-06-24 (emile17): aggregate for ~31K keys "≈ 256 KiB ... If you are fine waiting a bit (300ms) more in the final recursive aggregation, you can even get to 128 KiB", size grows as O(log n log log n). Kamil, Cambridge 2026-10: signature "~1 MTU", aggregate "~250 KB", 1,000 sigs/s, merge 2->1 0.3 s, 4->1 0.6 s, 8->1 1.2 s. PQ-CL #1 (2026-11-17): 16->1 recursion about 1.3 s on AVX2 (8 threads) in isolation, 2-3 s estimated in real conditions. Devnet-1 retrospective: signing 5-25 ms (up to 50 ms), verification about 5 ms.

### 3.7 Networking specification (leanSpec `node/networking/`)

Transport and identity:
- QUIC v1 over UDP (`aioquic` in the Python reference node), TLS 1.3 with the libp2p certificate extension, ALPN `"libp2p"` (`LIBP2P_ALPN_PROTOCOL`), multistream-select per stream, QUIC native multiplexing (`transport/quic/connection.py`: "QUIC provides native encryption (TLS 1.3) and multiplexing, eliminating the need for Noise and yamux layers").
- Peer identity: secp256k1 keypair (33-byte compressed key), libp2p PeerId from protobuf-encoded key (`transport/identity/keypair.py`, `peer_id.py`).
- Multiaddr example `/ip4/192.168.1.1/udp/9000/quic-v1`. No TCP in the current code (the Feb 2026 PDF still describes "TCP-based fallback ... Noise ... Yamux").

Discovery / peer sourcing:
- No discv5 in the spec; bootnodes are given as multiaddrs or ENRs (`--bootnode`, `cli/bootstrap.py` converts ENR to multiaddr). Devnet-0 spec: nodes listed as ENRs in a `nodes.yaml`. pqi #40 (2026-05-20): "discv5 removed". Several clients (ream, grandine lean, axiom) nevertheless ship discv5 code.
- ENR (`enr/keys.py`, `enr/eth2.py`): required `id`, `secp256k1`; optional `ip`, `udp`, `quic`; `eth2` (16 B: fork_digest 4 + next_fork_version 4 + next_fork_epoch 8); `attnets` (`Bitvector[64]`); new `is_aggregator` (1 byte, 0x00/0x01; introduced by pq-devnet-3: "A boolean ENR record indicating whether the validator has the aggregator duty in its attestation subnet").

Gossip domain:
- Protocol ID `/meshsub/1.2.0` (`GOSSIPSUB_DEFAULT_PROTOCOL_ID`; devnet-0 used `/meshsub/1.0.0`). IDONTWANT sent for messages `>= 1024` bytes (`IDONTWANT_SIZE_THRESHOLD`, `gossipsub/behavior.py`). No peer scoring (meeting-06: "using GossipSub v1 for DevNet-0, as it doesn't require peer scoring yet"). `StrictNoSign` (devnet-0 spec: `from`, `seqno`, `signature`, `key` omitted).
- Parameters (`gossipsub/parameters.py`): `D = 8`, `D_low = 6`, `D_high = 12`, `D_lazy = 6`, `heartbeat_interval = 0.7 s`, `fanout_ttl = 60 s`, `mcache_len = 6`, `mcache_gossip = 3`, `seen_ttl = SECONDS_PER_SLOT * JUSTIFICATION_LOOKBACK_SLOTS * 2 = 24 s`, `PRUNE_BACKOFF = 60 s` (`config.py`). Devnet-0 spec had `seen_ttl = SECONDS_PER_SLOT * SLOTS_PER_EPOCH * 2` (an epoch constant that lean does not have).
- Topic format `/leanconsensus/{network_name}/{topic_name}/ssz_snappy` (`gossipsub/topic.py`). `network_name` is the fork's `GOSSIP_DIGEST` as hex (`"12345678"` for lstar); devnet-0 used `/leanconsensus/devnet{N}/...`.

| Topic name | Payload | Who subscribes / publishes |
|---|---|---|
| `block` | `SignedBlock` | all nodes |
| `attestation_{subnet_id}` | `SignedAttestation` | validators publish to their subnet; only aggregators (and nodes owning validators in it, in the reference node) subscribe |
| `aggregation` | `SignedAggregatedAttestation` | all nodes subscribe; aggregators publish |

  Devnet-0 had `block` and `vote` (`SignedVote`); devnet-3 replaced the global vote topic by subnets + `aggregation`.
- Encoding: SSZ then snappy *block* compression for gossip.
- Message-id: `SHA256(domain + uint64_le(len(topic)) + topic + data)[:20]`, `domain = 0x01000000` (`MESSAGE_DOMAIN_VALID_SNAPPY`) with decompressed data, else `0x00000000` with raw data (`gossipsub/message.py`), identical to the beacon chain Altair+ function.
- Validation: there are no IGNORE/REJECT tables as in the beacon p2p spec; acceptance is the store functions (`validate_attestation`, `on_gossip_attestation`, `on_gossip_aggregated_attestation`, `on_block`). Attestations whose blocks are unknown are buffered (`BUFFERABLE_REJECTION_REASONS`, `MAX_PENDING_ATTESTATIONS = 1024`).
- Max payload `MAX_PAYLOAD_SIZE = 10 MiB` uncompressed (`config.py`).

Req/resp domain (`reqresp/message.py`, `reqresp/codec.py`):

| Protocol ID | Request | Response |
|---|---|---|
| `/leanconsensus/req/status/1/ssz_snappy` | `Status { finalized: Checkpoint, head: Checkpoint }` (80 bytes) | same |
| `/leanconsensus/req/blocks_by_root/1/ssz_snappy` | `BlocksByRootRequest { roots: List[Bytes32, 1024] }` | 0..n chunks of `SignedBlock` |
| `/leanconsensus/req/blocks_by_range/1/ssz_snappy` | `BlocksByRangeRequest { start_slot, count }` (no `step`) | 0..n chunks of `SignedBlock` |

- Wire: request `[varint uncompressed_length][snappy-framed SSZ]`; response chunk `[1-byte code][varint length][snappy-framed SSZ]`; codes `SUCCESS = 0`, `INVALID_REQUEST = 1`, `SERVER_ERROR = 2`, `RESOURCE_UNAVAILABLE = 3` (4-127 treated as server error, 128-255 as invalid request); `MAX_ERROR_MESSAGE_SIZE = 256`.
- `MAX_REQUEST_BLOCKS = 1024`; `RESP_TIMEOUT = 10 s` for the whole response; `MIN_SLOTS_FOR_BLOCK_REQUESTS = 3600` (4 h of 4 s slots; older requests get `RESOURCE_UNAVAILABLE`).
- Status: dialer sends on connect; disconnect if finalized checkpoints are irreconcilable; the side behind requests blocks (devnet-0 networking spec).
- Not present compared with the beacon chain: Ping, MetaData, Goodbye (the reference node has a "Goodbye" connection state but no protocol), BlobSidecars, DataColumns, LightClient protocols. Zeam's July 2025 proposal had expected "ping, metadata, status" (meeting-01).

Sync (`node/sync/`): checkpoint sync from a finalized state (`checkpoint_sync.py`, from the API of a trusted node), head sync via `BlocksByRoot` on unknown parents (`MAX_BACKFILL_DEPTH = 512`, `MAX_CACHED_BLOCKS = 1024`), backfill via `BlocksByRange`, `MAX_CONCURRENT_REQUESTS = 2` per peer. Devnet-2 target: "Out-of-sync clients are able to sync to chain head by requesting BlocksByRoot"; checkpoint sync working for 5 clients by Feb 2026 (pqi #28). Validator duty gates: `SYNC_LAG_THRESHOLD = 4` slots, `NETWORK_STALL_THRESHOLD = 8` (`node/validator/constants.py`).

Differences from the beacon-chain p2p spec (phase0 ... Fulu), with reasons where given:

| Item | Beacon chain | Lean | Reason given |
|---|---|---|---|
| Transport | TCP (Noise + mplex/yamux) mandatory, QUIC optional | QUIC only | Ream proposal and PDF ch. 5.3: no head-of-line blocking across streams, fewer handshake round trips, connection migration; meeting-01: Quadrivium (qlean) argued "go with TCP first" because QUIC "would give a more optimistic picture"; QUIC won (pq-devnet-0 targets "QUIC") |
| Discovery | discv5 | static bootnodes/ENR list | devnet simplicity (meeting-02/04: "whitelisted peers, no full Discv5"); discv5 removed from spec in May 2026 |
| Gossipsub | v1.1 with peer scoring | v1.2 with IDONTWANT, no scoring | v1.0 initially "as it doesn't require peer scoring yet" (meeting-06); IDONTWANT targets large PQ messages |
| Topic prefix | `/eth2/{fork_digest}/...` | `/leanconsensus/{network_name}/...` | separate network |
| Attestations | 64 subnets `beacon_attestation_{n}` + `beacon_aggregate_and_proof` with VRF-selected aggregators and selection proofs | `attestation_{n}` + one `aggregation` topic, opt-in aggregators, no `AggregateAndProof` wrapper or selection proof | SNARK proving is too heavy for random validators (EIP-8292 Rationale) |
| Other topics | `voluntary_exit`, slashings, sync committee, blobs/columns, BLS change, light client | none | no validator lifecycle, no execution payload |
| seen_ttl | `SLOTS_PER_EPOCH * 2` slots | 24 s | no epochs |
| Req/resp | Status (fork digest, finalized epoch, head), Goodbye, Ping, MetaData, BlocksByRange (with legacy step), BlocksByRoot, blobs, columns, LC | Status (checkpoints only), BlocksByRoot, BlocksByRange (no step) | minimal set; Status has no fork digest (network identity is in the topic and ENR) |
| Validation spec | explicit [IGNORE]/[REJECT] gossip rules | store-level checks only | not stated |
| Payload limits | `MAX_PAYLOAD_SIZE` 10 MiB (Fulu) | 10 MiB, proof `ByteList512KiB` | PQ proofs up to 512 KiB |
| Clock disparity | `MAXIMUM_GOSSIP_CLOCK_DISPARITY` 500 ms | one interval (800 ms), slot-granular check | "The early window lets an adversary pre-publish next-slot aggregates" |

### 3.8 Devnet history

| Devnet | Completed | Spec commit | Goals / features | Clients | Problems found |
|---|---|---|---|---|---|
| pq-devnet-0 | 2025-10-06 | leanSpec `4b750f2` | leanSpec framework; 4 s slots; QUIC; gossipsub v1.0; modified 3SF-mini; zero-byte signatures; no aggregation; round-robin proposals; static ENR list | Ream, Zeam, Qlean | "Most hurdles in getting the interop up were around reconciling gossipsub parameter differences between clients"; no test vectors, debugging by comparing state dumps (ReamLabs write-up, raw/discord-post-quantum/hackmd/devnet0-writeup-reamlabs.md) |
| pq-devnet-1 | 2026-01-20 | `050fa4a` | leanSig signing/verification; naive aggregation by concatenation; 1 validator per client; 8-core/16 GB machines | Ream, Zeam, Qlean, Lantern, Grandine (+ Lighthouse fork joined) | finality instability: with 4-5 nodes, losing 2 clients fell below 2/3; hash-sig to leanSig migration bugs causing missing votes; QUIC handshake timeouts and peer loss; req/resp SSZ mismatches; memory/storage; unstable sync (Katya Ryazantseva retrospective) |
| pq-devnet-2 | 2026-02-27 | `4edcf7b` | leanMultisig aggregation (no recursion); target 400 validators (about 400 XMSS/s benchmark); BlocksByRoot sync | + ethlambda | Lantern finalization break after slot 30,000; 24 h+ continuous finality reached (pqi #28) |
| pq-devnet-3 | 2026-03-26 | `be85318` | separate aggregator role; `attestation_{subnet}` + `aggregation` topics; `is_aggregator` ENR; 5 x 800 ms intervals; safe target from aggregates; 1 subnet | Zeam, Ream, Lantern, ethlambda, leanSpec node (5-client interop, pqi #29), Qlean, Grandine | 100K+ slots finalized; but median 2 signatures per aggregate vs. 13 expected, finalization delays of 20-82 slots, 0-12 reorgs per period, stalls (pqi #33); 24 Mbps at 13 validators (pqi #33) |
| pq-devnet-4 | abandoned for multi-subnet interop 2026-06-10 | `0c9528a` | separate proposer/attester keys; recursive per-message aggregation (leanVM); one aggregate per `AttestationData` in block; `MAX_ATTESTATIONS_DATA` (16 planned, 8 shipped); Poseidon1 + ZK-friendly encoding; `log_inv_rate` protocol constant | Lodestar, Lantern, ethlambda, Grandine, Zeam, Ream, gean, Peam, Qlean | aggregator load too high; >2 subnets fail; P95 aggregation 3-4 s vs 0.8 s target; 8-core aggregators insufficient (16-core recommended); container memory caps; snappy decode error traced to Lantern (pqi #40-#44) |
| pq-devnet-5 | spec merged 2026-05-20, ran June-July 2026 | lstar spec (leanSpec main) | single `MultiMessageAggregate` per block (attestations + proposer signature); proof disaggregation; Goldfish heartbeat deferred | Zeam, ethlambda, Qlean, Grandine, Lantern, Ream, gean | type-2 proof 2.5-2.8 s on normal machines, late proposals; finality gaps 30-45 min in a 6-client 32-node run (divergent aggregation strategies); OOM; Hetzner capacity; 64-node sim: "aggregation topic generating ~60 MB/slot per node due to GossipSub duplicates" (pqi #43); decision to lengthen slots (pqi #45) never landed; by late July ethlambda 64-node time-to-finality under 20-25 slots with latest leanVM, 3% reorg rate (pqi #49) |

leanroadmap.org (May 2026) still showed devnet-4 "Target: Mar 26 Active" and listed a pq-devnet-5 goal "Replace 3SF-mini with PQ heartbeat: committee-based voting under Goldfish fork-choice"; the calls decided otherwise (pqi #38 "Devnet 5 ships PQ recursive aggregation first; Goldfish consensus optional"; #39 "Stay on 3SF Mini for now"). ethlambda README (Nov 2026): "We are running the pq-devnet-5 spec".

### 3.9 Client implementations and networking stacks

From manifests in the 2026-11-02 clones (`C:\Temp\ethp2p-research\clients`) plus `gh api` metadata on 2026-11-18; call references where noted. Not every client was re-read at HEAD.

| Client | Team / lang | Status (last push) | Networking stack |
|---|---|---|---|
| ream | ReamLabs, Rust | active (2026-10-26) | rust-libp2p (`libp2p-swarm 0.47.1`, `libp2p-mplex 0.43.1`), own `discv5` crate, `snap 1.1.2`; also a beacon client |
| zeam | blockblaz, Zig | 2026-07-23 | Zig `libp2p` package (zig-libp2p v0.2.90 with a QUIC dependency), `snappyframesz`; Zig ethp2p implementation interoperating with ethlambda (pqi #48; `zen-eth/eth-p2p-z`, `blockblaz/zig-libp2p`); QUIC P2P multi-threaded (pqi #45) |
| qlean-mini | Quadrivium (qdrvm), C++ | 2026-07-20 | own C++23 libp2p `qdrvm/leanp2p` (with C bindings), `lsquic`, snappy; team "maintaining a C++ libp2p library previously used in Polkadot" (leanroadmap) |
| lantern | Pier Two -> bitminetech, C | archived 2026-10 | own C libp2p (`Pier-Two/c-libp2p`), own snappy; "focused on enabling devices with limited compute to follow the consensus" (leanroadmap); new libp2p library Shadow-compatible (pqi #45) |
| ethlambda | LambdaClass, Rust | active (2026-11-18) | fork of rust-libp2p (`lambdaclass/rust-libp2p`), `snap`; libp2p Identify added for Zeam interop (pqi #38); "P2P ported to Rust" (pqi #46); ethp2p as additional transport (pqi #48); since Sept 2026 also an Ethereum mainnet beacon client |
| gean | geanlabs, Go | active (2026-11-13) | go-libp2p v0.48.0, go-libp2p-pubsub v0.16.0, quic-go v0.60.0, golang snappy |
| grandine lean | Grandine, Rust | 2026-08-21 | rust-libp2p, `discv5 0.10.2`, yamux, mplex, `snap` |
| Lighthouse fork | hopinheimer (Sigma Prime), Rust | active | Lighthouse networking (rust-libp2p) |
| Lodestar | ChainSafe, TS/Zig | devnet-4 interop April 2026 (pqi #35) | Lodestar stack; tested leanVM bindings for PQ Gasper (pqcl #1) |
| nlean | .NET | 2026-05-18 | not checked |
| ethean | Rust | 2026-11-09 | rust-libp2p with `quic` feature, `snap` |
| Peam | Rust | 2026-05-29 | rust-libp2p, `snap` |
| axiom | leanEthereum, Rust | 2026-10-28 | own `discv5` and `snappy` crates ("A Rust consensus client for Lean Ethereum research") |
| leanSpec node | Python | 2026-09-02 | aioquic-based libp2p subset written for the spec |

Every stack implements libp2p over QUIC with gossipsub; the diversity is in implementations (rust, go, zig, C++, C, Python). The breadth was itself a goal ("libp2p in C", "libp2p in Zig" are leanroadmap P2P milestones; lean call #3, 2025-04-04). The leanSpec Python node became the Hive orchestrator / source of truth (pqi #35).

### 3.10 From devnets to a mainnet fork: the 2026 shift

- pq.ethereum.org (updated 2026-06-27): CL roadmap "PQ key registry (I*) -> PQ attestations + real-time CL proofs (L*) -> full PQ consensus (longer term)"; fork table: I* PQ key registry; J* PQ sig precompiles; L* "PQ attestations, real-time CL proofs, leanVM"; M* PQ sig aggregation, PQ blobs; FAQ: "L1 protocol upgrades could be completed by 2029". It names leanSpec "used by approximately ten client teams".
- strawmap.org FAQ (fetched 2026-11-18): seven forks by 2029, one per six months; "(L* is an exceptional fork, displaying two headliners tied to the bigger lean consensus fork. Lean consensus landing in L* would be a fateful coincidence.)"
- Strawmap drawing, revision "updated Nov 2, 2026" (text extracted from the PDF export of Google Drawing `1GkcGfQv9kxgrYQMyu0BYGcZya0gIDG_wQ7GsFJEsdzY`, positions read from the PNG `raw/pq-transport/strawmap-2026-11-02.png`). Columns: Glamsterdam, Hegotá, I*, J*, K*, L*, longer term; date labels on the column boundaries "Jan 2027, 2027, 2028, 2028-29, 2029, 2029-30". CL items: fast confirmation and ePBS (Glamsterdam); FOCIL, "post quantum registrations", "cryptography specs in Lean 4" (Hegotá); **decoupled consensus** (CL headliner), tapered issuance burn (I*); quick slots, **leanXMSS PQ attestations** (CL headliner), "leanCL STF in Lean 4" (J*); "slot duration decreases" (K* to longer term); **1-round finality** (headliner), attester-proposer separation, "tech debt reset", "real-time cl-asm proofs" (L*); "return to 1M attesters", 51% attack auto-recovery, secret proposers (longer term). Cross-layer: leanVM PQ proofs (I*), post quantum L1 north star (J*). EL gossip row: "ethp2p unification" in L*. The FAQ text about L* having two lean headliners no longer matches this drawing.
- PQ-CL breakout #1 (2026-11-17, ethereum/pm #2304, forkcast `pqcl/2026-11-17_001`): the PQ spec is "PQ Gasper" built on Glamsterdam ("decided at Devcon as an emergency-preparedness measure"); goal "produce a codeable PQ Gasper spec draft" this week; committees and subnets 64 -> 16 (`ATTESTATION_SUBNET_COUNT_PQ = 16` in the `pq` branch p2p spec); aggregators by RANDAO with lookahead in state (not VRF), about 4 per committee, balance-weighted preferred; "64 proofs on global topic (~6.25 MiB/slot) identified as primary bandwidth concern ... main open blocker"; CL-gossiped voluntary exits removed (EL requests) "to avoid large XMSS signatures on P2P gossip stack"; if timing fails, "move directly to Decoupled Consensus (DC)". Same day the `pq-dc` branch replaced PQ-Gasper with decoupled consensus (SPEC_COMMITS.txt). The PQ-Gasper spec uses leanSpec's XMSS/leanVM and EIP-8292's aggregator concept, but on the beacon chain (epochs, Gasper, balances, execution payloads), not on lstar.
- Cambridge fast-finality workshop (2026-10-13..15) included "Lean clients: experience so far, future direction" (Mihir, Mega, Pablo, Locki) and "PQ networking" (Kev, Kamil); Kamil's slides assume 131,072 (2^17) validators voting per slot, 64 committees of 1,024-4,096, aggregator options "builders", "aggregation rewards", "permissionless aggregation ... advertise aggregation capacity through ENR" (raw/consensus-evolution/hackmd_kamil_pq_networking_cambridge.md).

## 4. Decision records

**D1. Build a new consensus layer and test it in a separate devnet series ("beam chain" / lean consensus).**
- Options: incremental beacon-chain upgrades; a from-scratch redesign shipped in one fork ("ossification accelerationism").
- Why: batch many changes into one upgrade to avoid "living for many years with an increasingly complex intermediate design" (PDF ch. 1.3.1); Zeam (meeting-01): win-win whether "implemented as a Beam hard fork or just absorbed by the normal Beacon research".
- Consequences: about ten client teams built lean clients (pq.ethereum.org); by Nov 2026 the mainnet PQ path is PQ Gasper / decoupled consensus on the beacon chain, and lean pieces (leanXMSS, leanVM, aggregator role) are being transplanted (see D12).
- Status: devnets only; no mainnet fork.

**D2. 4-second slots.**
- Options: 12 s (today), 6-8 s (EIP-7782), 4 s.
- Why: confirmation latency for L2 settlement, LVR reduction, smoother bandwidth (PDF ch. 3.5); Zeam: "this is what we want to target eventually. We don't have any baggage" (meeting-01).
- Consequences: interval budget of 800 ms could not hold PQ aggregation and type-2 proofs on commodity hardware (pqi #40-#45); decision on 2026-06-24 to raise devnet-5 slot time "exact value TBD", Zeam proposal 8 x 0.8 s = 6.4 s (pqi #46), "8-second slot proposal not implemented by any team" (pqi #48). Spec still 4 s.
- Status: in spec/devnets; contested.

**D3. 3SF-mini as the finality gadget (instead of full 3SF or Goldfish heartbeat).**
- Options: full 3SF; 3SF-mini; Roberto Saltini's "perfect consensus" with a predetermined chain to isolate signature tests (meeting-05); Goldfish/PQ heartbeat with a trailing finality gadget (Vitalik, ethresear.ch/t/22856; Zanolini ethresear.ch/t/24418).
- Why 3SF-mini: available reference code, minimal, lets devnets measure head/finality (meeting-03, -05); heartbeat deferred because "PQ testing prioritized over consensus mechanism changes" and "Goldfish incompatible with 3SF; finality gadget research needed" (pqi #38); "do not switch to Goldfish until stability is confirmed" (pqi #39).
- Consequences: one vote per validator per slot means all N signatures per slot must be aggregated within the slot, the main performance problem of the devnets; finality stalls of 30-45 min (pqi #46, #47) led to proposals of implicit ancestor votes and "split-target votes" with no safety argument (pqi #46, #48).
- Status: in spec; long-run finality design open (decoupled consensus / 1-round finality on the strawmap).

**D4. Justifiability backoff (delta <= 5, squares, pronics).**
- Why: "a backoff technique and ensures finality keeps progressing even under high latency" (3sf-mini code); bounds tracked links and long-range paths (PDF).
- Open issue: leanSpec #1211 (2026-09-28) says finalisation and target selection "share one candidate ladder, turning brief justification pauses into hour-long finality stalls".
- Status: in spec.

**D5. QUIC-only transport.**
- Options: TCP+Noise+yamux (beacon default), QUIC, both.
- Why QUIC: stream multiplexing without head-of-line blocking, TLS 1.3 integrated, connection migration (PDF ch. 5.3); Zeam was "most likely okay with QUIC" given rust-libp2p/zig bindings (meeting-01). Against: qdrvm wanted TCP first because QUIC "would give a more optimistic picture ... optimize for the most pessimistic case" (meeting-01).
- Consequences: QUIC handshake timeouts and peer loss in devnet-1 (retrospective); every client needed a QUIC libp2p (lsquic, quic-go, quinn, zig QUIC). PDF (Feb 2026) still lists a TCP fallback; current code has none.
- Status: in spec.

**D6. No discv5: static bootnodes.**
- Why: devnet simplicity, fixed peers in genesis config (meeting-02, -04).
- Consequences: no subnet discovery via `attnets`; removed from spec in May 2026 while some clients keep discv5 code. Not a statement about mainnet.
- Status: in spec (devnet-oriented).

**D7. Gossipsub v1.0 -> v1.2, no peer scoring.**
- Why: v1.0 "doesn't require peer scoring yet" (meeting-06); v1.2 IDONTWANT for large messages (threshold 1,024 B).
- Consequences: duplicates dominate with large PQ objects: "aggregation topic generating ~60 MB/slot per node due to GossipSub duplicates" in a 64-node sim (pqi #43); devnet-0 interop hurdles were "reconciling gossipsub parameter differences". Kamil's 2025 simulator: grid topology faster than gossipsub 1.1 "due to fewer duplicates", subnet size ~668 validators for <2 s, 10% aggregators sufficient, >50 Mbps (meeting-02).
- Status: in spec; ethp2p explored as replacement (D11).

**D8. Separate opt-in aggregator role, subnets + global aggregation topic (devnet-3, EIP-8292).**
- Options: proposer aggregates everything (devnet-2); random committee aggregators as in the beacon chain; opt-in high-spec aggregators; builders; aggregation rewards; permissionless capacity advertised in ENR (Kamil, Cambridge 2026).
- Why: SNARK proving is "far more computationally expensive than the elliptic-curve addition used to aggregate BLS"; "decouples aggregation from block production and gives it to an opt-in, higher-specification participant ... while keeping signature verification cheap" (EIP-8292).
- Consequences: liveness depends on at least one aggregator per subnet; no incentives; centralization risk (EIP-8292 "principal open risk"); potuz: "I'm very skeptical of a system in which the whole finality gadget is gatekeeped by a smaller set of aggregators" and dislikes that "offchain forkchoice may have a different view than onchain forkchoice ... because of aggregators only including some attestations" (Discord #post-quantum 2026-06-24/29). In PQ Gasper the role becomes RANDAO-selected with lookahead (pqcl #1).
- Status: devnets; EIP-8292 Draft.

**D9. Two XMSS keys per validator (attestation + proposal).**
- Options: ZK proof binding block and attestation (rejected: proofs "succinct but not zero-knowledge"; "Do not assume zero-knowledge properties for consensus layer design", pqi #29); even/odd leaf indices (short term); two keys.
- Why: a proposer must sign both its attestation and its block at the same slot; XMSS leaf = slot, so one key would reuse a one-time leaf.
- Status: devnet-4 onward; leanSpec #1203/#1204 still discuss "No durable guard against signing two different messages in one slot".

**D10. One proof per block (MultiMessageAggregate), `MAX_ATTESTATIONS_DATA = 8`.**
- Options: concatenated signatures (devnet-1), one proof per aggregate (devnet-2/3), one per `AttestationData` (devnet-4, block "can reach ~1MB", pqi #30), one per block with disaggregation (devnet-5); binary-tree propagation (replaced, pqi #37).
- Why: proofs are the largest block component; one ~256 KiB proof is near-constant in vote count.
- Consequences: proposer critical path includes a 2.5-2.8 s type-2 proof (pqi #44-45); 8 is a maximum, not a requirement (pqi #43); leanSpec #1209: blocks may carry two `AttestationData` for one slot "which no leanVM proof can express".
- Status: in spec (devnet-5).

**D11. ethp2p as gossip replacement for PQ-sized objects.**
- Context: pqi #30 "Erasure-coded broadcast from EthP2P research should be integrated for proof propagation"; ethlambda added ethp2p as an additional transport interoperating with Zeam, "no benchmark vs libp2p yet" (pqi #48); teams told to contact the EF P2P team (pqi #48). Strawmap Nov 2026: "ethp2p unification" in L*.
- Status: experimental in two clients; not in leanSpec.

**D12. Mainnet path: PQ Gasper / decoupled consensus instead of a lean fork.**
- Options: ship lean consensus as a whole (L*); transplant PQ attestations onto Gasper (PQ Gasper) on Glamsterdam; ship within decoupled consensus (DC).
- Why (as recorded): Glamsterdam base "decided at Devcon as an emergency-preparedness measure" (pqcl #1); strawmap moves "leanXMSS PQ attestations" to J* and decoupled consensus to I*; if PQ aggregation does not fit slot timing, "preference is to skip long-slot workaround and move directly to Decoupled Consensus".
- Consequences: leanSpec is frozen since Sept 2026 and diverges from deployed crypto (#1210); lean clients pivot (ethlambda to mainnet beacon support; Lodestar/Prysm/Lighthouse prototyping PQ via `ethereum/lean-pq-bindings`).
- Status: proposed; specs in `ethereum/consensus-specs` branches `pq`, `pq-dc`.

**D13. Committees/subnets in the PQ mainnet design: 16 x 16 with ~4 aggregators each.**
- Options: 64 subnets/64 committees (beacon), 64 committees on 16 subnets (first PQ draft, "identified as a mistake"), 16/16.
- Why: "the number of proofs scales with committees, not subnets"; 16 removes an intermediate layer, at the cost of 16->1 recursion of about 2-2.5 s (pqcl #1).
- Status: working parameters, "not settled"; bandwidth of 64 proofs (~6.25 MiB/slot) open.

## 5. Numbers worth quoting

| Number | Value | Source |
|---|---|---|
| Slot / interval | 4 s / 5 x 800 ms (devnet-0..2: 4 x 1 s) | leanSpec `config.py`; devnet-0 `chain.md` |
| XMSS signature (spec PROD) | 2,536 B (computed), public key 52 B | `xmss/constants.py`, `containers/validator.py` |
| XMSS signature (leanVM devnet) | ~1.17 KiB; "sub-MTU ~1KB vs ~3KB" | EIP-8292; pqi #48 |
| Lifetime | 2^32 slots | `PROD_CONFIG.LOG_LIFETIME = 32` |
| Proof bound | 512 KiB (`ByteList512KiB`) | `containers/aggregation.py` |
| Proof size | 185 KiB (125 sigs) .. 227 KiB (1,000 sigs); ~256 KiB or 128 KiB for 31K keys | EIP-8292; Discord 2026-06-24 |
| Proving 1,000 sigs | 11.0 s / 3.7 s / 2.6 s on 2 / 8 / 16 cores | EIP-8292 |
| Recursion | 2->1 0.3 s, 4->1 0.6 s, 8->1 1.2 s; 16->1 ~1.3 s (AVX2, 8 threads) | Kamil Cambridge slides; pqcl #1 |
| Type-2 block proof | 2.5-2.8 s on 8-core | pqi #44, #45 |
| Aggregation P95 in devnets | 3-4 s vs 0.8 s target | pqi #40, #41, #48 |
| XMSS signing | 200 ms -> 5 ms after optimisation; devnet-1 5-25 ms, verify ~5 ms | pqi #38; devnet-1 retrospective |
| Bandwidth | 24 Mbps at 13 validators (devnet-3); ~60 MB/slot/node duplicates on aggregation topic (64-node sim) | pqi #33, #43 |
| Block propagation | P95 ~2 s at 50 Mbps cap | pqi #43 |
| Devnet stability | devnet-2 24 h+ finality; devnet-3 100K+ slots / 115 h; devnet-5 finality gaps 30-45 min | pqi #28, #33, #46-47 |
| Message-size sim | 1,500 B vs 1,400 B: p50 991 vs 945 ms, p95 1,731 vs 1,698 ms (1,024 nodes) | Kamil Cambridge slides |
| PQ Gasper | 16 subnets, 64 proofs ~6.25 MiB/slot on global topic | pqcl #1 |

## 6. Open questions and live debates

- **Finality design.** 3SF-mini in spec; heartbeat (Goldfish/RLMD, ~256 sampled validators, concatenated signatures, about 768 KB at 3 KB each) plus trailing finality (Vitalik 2025-08; Zanolini 2026-03) vs. decoupled consensus (Cambridge Oct 2026, EIP-8453) vs. PQ Gasper; strawmap shows 1-round finality in L*.
- **Slot length.** 4 s in spec; 6-8 s proposed for devnet-5; strawmap: quick slots in J*, "slot duration decreases" afterwards.
- **Validator set size.** Lean devnets reached tens to low hundreds of validators; registry limit 4,096; Kamil assumes 2^17 voters per slot; strawmap: 128K attester cap (I*), "return to 1M attesters" longer term; leanroadmap goal of 1 ETH minimum stake.
- **Aggregator role.** Opt-in (EIP-8292) vs. RANDAO-selected (PQ Gasper) vs. builders (potuz; "brittle", soispoke/Pawan/Justin) vs. ephemeral BLS keys derived from PQ keys to avoid aggregators (potuz, Discord 2026-06-24..07-01); incentives undecided.
- **Bandwidth of proofs on global topics** (pqcl #1 "main open blocker"); IGNORE-subset rule "brittle".
- **ethp2p adoption** for PQ objects: prototyped, not benchmarked (pqi #48); strawmap "ethp2p unification" L*.
- **Signature parameters**: Poseidon vs. BLAKE2s/binary fields (pqi #46-#49 Flock, leanVM-b); spec-vs-client divergence (#1210); leanVM soundness 124/62 bits vs NIST L1.
- **Gossip details**: no peer scoring, no Ping/MetaData/Goodbye, no discovery in spec; QUIC streams vs. datagrams for attestations (Kamil Cambridge).
- **Spec maintenance**: leanSpec quiet since Sept 2026; whether lean clients converge on consensus-specs PQ branches (Cambridge "Lean clients: future direction").

## 7. Terms

- **Lean consensus / beam chain**: the from-scratch CL redesign announced Nov 2024 as "beam chain", renamed in July 2025.
- **leanSpec**: Python executable spec and test-vector generator for lean consensus.
- **lstar**: name of the single fork in leanSpec (after the L* strawmap fork).
- **leanSig / leanXMSS**: hash-based XMSS signature scheme (Rust library leanSig; strawmap name leanXMSS).
- **leanMultisig / leanVM**: minimal zkVM proving XMSS signatures and recursively merging proofs.
- **3SF / 3SF-mini**: 3-slot finality protocol; 3SF-mini is Vitalik's simplified per-slot FFG with justifiability backoff.
- **Justifiable slot**: slot at delta <= 5, square or pronic distance from the finalized slot.
- **Safe target**: deepest block with >= 2/3 of the latest votes; upper bound on vote targets.
- **Interval**: 800 ms sub-slot phase (5 per slot).
- **Aggregator / super-aggregator**: opt-in node that proves signatures for a subnet / for all subnets (EIP-8292).
- **SingleMessageAggregate / MultiMessageAggregate ("type 1 / type 2")**: proof over many signers of one message / merged proof over many messages.
- **Proof disaggregation**: recovering a per-message proof from a multi-message proof.
- **PQ heartbeat**: dynamically available chain run by a small sampled committee with PQ signatures, without aggregation.
- **PQ Gasper**: Gasper with XMSS attestations and leanVM aggregation (consensus-specs `pq` branch).
- **Decoupled consensus (DC)**: available chain + separate stabilization and finality gadgets (EIP-8453).
- **Strawmap**: EF Architecture draft L1 roadmap (strawmap.org).
- **pq-devnet-N**: numbered lean interop devnets; **pqi / pqcl / pqts**: forkcast series for PQ Interop, PQ-CL and PQ transaction-signature calls.
- **IDONTWANT**: gossipsub v1.2 control message telling mesh peers not to send a message already received.
- **Shadow**: discrete-event network simulator used for lean devnet simulation.

## 8. Sources

Specs and EIPs
- leanSpec @ `0b7d33e`, https://github.com/leanEthereum/leanSpec (clone `sources/_clones/leanEthereum_leanSpec`): code of record for everything in section 3.
- `lean_consensus.pdf` (leanSpec root, Feb 2026), text in `raw/lean-consensus/lean_consensus_pdf.txt`: rationale chapters (slots, intervals, QUIC, 3SF-mini, aggregation).
- Devnet-0 networking/chain docs `raw/discord-post-quantum/leanSpec/networking-devnet0-4b750f2.md`, `chain-devnet0-4b750f2.md`.
- EIP-8292 PQ Attestation Aggregators (Draft, 2026-06-07): `raw/lean-consensus/eip-8292.md`. EIP-8205 preregistration: `raw/lean-consensus/eip-8205.md`.
- consensus-specs `pq` / `pq-dc` branches: `raw/consensus-evolution/spec-pq-gasper/`, `spec-pq-dc/`.
- 3sf-mini reference code: https://github.com/ethereum/research/tree/master/3sf-mini, copy in `raw/lean-consensus/3sf-mini/`.

Repositories
- leanEthereum/pm (devnet plans, breakout notes 1-10): `raw/lean-consensus/pm/`, clone `_clones/leanEthereum_pm`.
- Client repos listed in 3.9; ReamLabs/leanroadmap (leanroadmap.org data); ethereum/lean-pq-bindings; ethereum/forkcast (call artifacts, clone `_clones/ethereum_forkcast`).

Forum posts
- 3SF, https://ethresear.ch/t/20927 (`raw/consensus-evolution/er_20927.md`).
- LMD GHOST with ~256 validators, https://ethresear.ch/t/22856.
- Why Ethereum needs a dynamically available protocol, https://ethresear.ch/t/24418.
- PQ public key registry (2026-06-05), `raw/discord-post-quantum/ethresearch/pq-pubkey-registry.md`.

Blog posts and talks
- Drake, "lean Ethereum", 2025-07-31: `raw/lean-consensus/blog_lean_ethereum_2025-07-31.txt`.
- leanroadmap.org (May 2026), pq.ethereum.org (2026-06-27), pq.ethereum.org/cambridge: text in `raw/lean-consensus/{lr,pq,cam}.txt`.
- strawmap.org + drawing export (Nov 2, 2026): `raw/lean-consensus/straw.txt`, `straw_pdf.txt`, `straw_pos.txt`; PNG `raw/pq-transport/strawmap-2026-11-02.png`.
- ReamLabs devnet-0 write-up; Katya Ryazantseva devnet-1 retrospective: `raw/discord-post-quantum/hackmd/`.
- Kamil Salakhiev, "PQ Networking", Cambridge Oct 2026: `raw/consensus-evolution/hackmd_kamil_pq_networking_cambridge.md`.

Call notes
- PQ Interop #28-#49 (2026-02-25..07-29) forkcast TLDRs: `raw/lean-consensus/pqi_tldr.txt`, JSON in `raw/discord-post-quantum/forkcast/`.
- PQ-CL breakout #1 (2026-11-17): `_clones/ethereum_forkcast/public/artifacts/pqcl/2026-11-17_001/{tldr,notes}.json`.
- PQ Interop breakouts #1-#10 (2025): leanEthereum/pm meetings.

Discord
- `sources/discord/archive/post-quantum.md` (2025-07-25..2026-09-30): potuz/emile17/TomasGruner aggregation debate 2026-06-24..07-01; ethlambda mainnet announcement 2026-09-30.

## 9. Not verified

- Exact beam-chain announcement contents (Devcon SEA Nov 2024 talk) were not read; the design-goal list relies on leanroadmap, the blog post and the PDF.
- Client networking stacks come from manifests in the 2026-11-02 clones and GitHub metadata, not from reading each client's code at HEAD; nlean, Lighthouse fork and Lodestar lean stacks not checked. The zeam zig-libp2p source repo (blockblaz vs zen-eth) was not pinned down.
- Strawmap: fork placement read from the image; the meaning of the date labels on column boundaries (e.g. whether Glamsterdam = Jan 2027) is an interpretation.
- Conflict: pq.ethereum.org (June 2026) puts PQ attestations in L*; the Nov 2 strawmap drawing puts leanXMSS PQ attestations in J*; the strawmap FAQ still describes L* as the lean consensus fork.
- Conflict: PDF (Feb 2026) describes TCP fallback and discv5; current code has neither.
- Conflict: devnet-3 plan says signature "~3100 KiB" (typo for about 3.1 KB); spec computes 2,536 B; EIP-8292 says 1.17 KiB (leanVM instance).
- Conflict: pq-devnet-4 plan objective says `MAX_ATTESTATION_DATA` of 16, its summary and the spec say 8.
- pm README dates (devnet completion) differ from leanroadmap ("Completed: Oct 25 / Dec 25 / Jan 26 / Feb 26"); pm README used here.
- Forkcast TLDRs are AI-generated summaries of transcripts (names are sometimes garbled, e.g. "Zim", "Reem"); key claims were not checked against the transcripts.
- Whether the Sept 2026 freeze of leanSpec is permanent was not confirmed by any statement.
