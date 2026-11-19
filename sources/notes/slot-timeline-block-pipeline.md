# The slot timeline and the block production pipeline, as a networking problem

## 1. Scope

What has to cross the network in each part of an Ethereum slot, who sends it, on which gossip topic or API, by which deadline, and how big it is: today's 12 s slot (Fusaka mainnet), the MEV-Boost pipeline, Glamsterdam (Gloas + Amsterdam: ePBS, BALs), and the forks after it (Hegotá = Heze + Bogotá: FOCIL, fast payload broadcast, quick slots; zk proofs; the strawmap "fast L1" track), plus the physical limits that bound a shorter slot and the Engine API calls inside the slot.
Research date: 2026-11-18. Spec state: `ethereum/consensus-specs` commit `2ea9d96a` (2026-11-17), copies in `sources/raw/slot-timeline/specs/`. EIP texts fetched 2026-11-18 from `ethereum/EIPs` master into `sources/raw/slot-timeline/eips/`.
The Discord side of shorter slots, quick slots and fast payload broadcast is already digested in `sources/notes/discord-el-networking-blobs-slots.md` (sections 3.5, 3.6, 4.15-4.18); this file refers to it instead of repeating it.

Status vocabulary used below: **mainnet** (shipped on Ethereum mainnet), **testnet** (live on a public testnet), **spec** (in consensus-specs/execution-apis or a devnet), **proposed** (EIP draft, PFI/CFI), **idea** (forum/roadmap only).

## 2. Timeline

| Date | Event | Source |
|---|---|---|
| 2014-07-11 | Vitalik Buterin, "Toward a 12-second Block Time" (origin of the 12 s figure for Ethereum) | https://blog.ethereum.org/en/2014/07/11/toward-a-12-second-block-time |
| 2021-10-28 | Proposer boost proposed (Schwarz-Schilling, Beekhuizen et al.) to mitigate balancing and ex-ante reorg attacks | https://ethresear.ch/t/change-fork-choice-rule-to-mitigate-balancing-and-reorging-attacks/11127 (`raw/slot-timeline/ethresearch/er_11127.md`) |
| 2022 | Proposer boost set to 40% (consensus-specs PR 2895, linked from the timing-games post) | https://github.com/ethereum/consensus-specs/pull/2895 |
| 2022-09-15 | The Merge; execution payload travels inside the beacon block; Engine API (Paris) introduced | forkcast `src/data/upgrades.ts`; `raw/slot-timeline/engine-api/paris.md` |
| 2022-12-02 | Barnabé Monnot, "Timing games in Proof-of-Stake" (ROP-0) | https://ethresear.ch/t/timing-games-in-proof-of-stake/13980 |
| 2023-05 | Schwarz-Schilling, Saleh, Thiery, Pan, Shah, Monnot, "Time is Money: Strategic Timing Games in PoS Protocols" | https://arxiv.org/abs/2305.09032 (cited in er_17612, er_20309) |
| 2023-12-05 | Caspar Schwarz-Schilling and Mike Neuder, "Timing Games: Implications and Possible Mitigations" | https://ethresear.ch/t/17612 |
| 2024-03-13 | Dencun (blobs, EIP-4844) on mainnet | forkcast `upgrades.ts` |
| 2024-06-11 | Terence Tsao, "Block proposing & validating timelines for MEV-Boost, ePBS, ePBS with MEV-Boost" | https://ethresear.ch/t/19782 |
| 2024-06-28 | EIP-7732 (ePBS) created | `eips/eip-7732.md` |
| 2024-07-05 | ProbeLab: 98% of blocks arrive before 4 s (Xatu data, 14-16 June 2024) | https://ethresear.ch/t/19982 |
| 2024-08-14/20 | Toni Wahrstätter: attestations vs block propagation; proposer timing games and economies of scale | https://ethresear.ch/t/20272, https://ethresear.ch/t/20309 |
| 2024-10-05 | EIP-7782 "Reduce Block Latency" (12 s to 6 s) created | `eips/eip-7782.md` |
| 2024-11-01 | EIP-7805 FOCIL created | `eips/eip-7805.md` |
| 2024-11-27 | samcm (ethPandaOps): block arrivals for home stakers support 6/9 blobs | https://ethresear.ch/t/21096 |
| 2025-01-23 | ProbeLab: gossipsub diameter of Ethereum = 7 hops (D=8, N≈9,000) | https://ethresear.ch/t/21561 |
| 2025-01-26 | EIP-7870 hardware and bandwidth recommendations created | `eips/eip-7870.md` |
| 2025-02-18 | EIP-7886 delayed execution created (now Stagnant) | `eips/eip-7886.md` |
| early 2025 | Mainnet gas limit 30M → 36M (EIP-7935, created 2025-04-22, says "currently 36M") | `eips/eip-7935.md` |
| 2025-03-31 | EIP-7928 BALs created | `eips/eip-7928.md` |
| 2025-04-16 | EIP-7934 10 MiB RLP block size limit created | `eips/eip-7934.md` |
| 2025-05-07 | Pectra mainnet (EIP-7623 calldata floor 10/40; EIP-7691 blobs 6/9) | `eips/eip-7600.md`, forkcast |
| mid-2025 | Gas limit 45M "post-Berlinterop" | EF "Protocol Update 001" 2025-08-05, `raw/slot-timeline/blog/2025-08-05-protocol-update-001.txt` |
| 2025-09-03 | Maria Silva, "An analysis of attestation timings in a 6-s slot" | https://ethresear.ch/t/23016 |
| 2025-09-04 | Decipher: post-Pectra reorg rate 0.1224% → 0.1121% | https://ethresear.ch/t/23018 |
| 2025-09-17 | EIP-8025 optional execution proofs created | `eips/eip-8025.md` |
| by 2025-11-06 | Gas limit at 60M ("today's 60M", Fusaka announcement); EIP-7935 default 60M | `blog/2025-11-06-fusaka-mainnet-announcement.txt` |
| 2025-12-03 21:49:11 UTC | Fusaka mainnet (PeerDAS, EIP-7934 10 MiB RLP cap, EIP-7825 tx gas cap 2^24) | `eips/eip-7607.md` |
| 2025-12-09 / 2026-01-07 | BPO1 (blobs 10/15) and BPO2 (14/21) | `eips/eip-7607.md`, forkcast `bpoUpgrades` |
| 2026-01 | Strawmap originates at an EF workshop | https://strawmap.org FAQ |
| 2026-01-29 | EIP-8142 Block-in-Blobs created | `eips/eip-8142.md` |
| 2026-03-17 | EIP-8198 Quick Slots (12 s → 10 s) created | `eips/eip-8198.md` |
| 2026-09-05 | EIP-8411 Fast Execution Payload Broadcast created | `eips/eip-8411.md` |
| 2026-09-25 | EIP-8198 feature specs merged into consensus-specs (`specs/_features/eip8198`) | `notes/discord-el-networking-blobs-slots.md` §4.16 |
| 2026-09-28 | EF "Glamsterdam Testnet Announcement" (Sepolia epoch 353,024) | `blog/2026-09-17-glamsterdam-testnet-announcement.txt` |
| 2026-10-06 13:53:36 UTC | **Glamsterdam live on Sepolia**; gas limit ramped to 200M after the fork; 4-5 active builders | EIP-7773; ACDE #247 (`calls/acde_2026-10-08_247-tldr.json`) |
| 2026-10-15 | ACDC #189: EIP-8025 Declined for Hegotá | `calls/acdc_2026-10-15_189-tldr.json` |
| 2026-10-22 | ACDE #248: **Hoodi Glamsterdam fork postponed indefinitely** over EIP-8037/8038 contract-invariant breakage; mainnet December 2026 "very unlikely" | `calls/acde_2026-10-22_248-tldr.json`; https://blog.ethereum.org/en/2026/10/22/glamsterdam-hoodi-delay |
| 2026-10-26 | ACDT #102: `getPayload` timeout removed (execution-apis PR #958); shorter-slot machinery stays a feature branch, not merged into Heze | `calls/acdt_2026-10-26_102-tldr.json` |
| 2026-10-29 | ACDC #190: EIP-8411 CFI for Hegotá; competing bid-gossip PRs 5774 vs 5776 | `calls/acdc_2026-10-29_190-tldr.json` |
| 2026-11-02 | Strawmap revision: Glamsterdam "Jan 2027", Hegotá "2027", quick slots in J* (2028-29) | `raw/slot-timeline/strawmap-2026-11-02.png` |
| 2026-11-12 | ACDC #191: EIP-8198 moved CFI → DFI; "BLS decoupled consensus declared dead"; malicious ePBS payloads can cause up to 12 s EL execution on devnet 8 | `calls/acdc_2026-11-12_191-tldr.json` |
| 2026-11-16 | ACDT #103: Glamsterdam mainnet "targeting January 2027"; decision deferred to ACDE | `calls/acdt_2026-11-16_103-tldr.json` |

### Fork calendar

| Fork (CL/EL) | Mainnet date | Slot-pipeline content relevant here | Status 2026-11-18 |
|---|---|---|---|
| Phase 0 | 2020-12-01 (beacon genesis) | 12 s slots, deadlines at 1/3 and 2/3 | mainnet |
| Bellatrix/Paris (The Merge) | 2022-09-15 | payload in beacon block; Engine API; MEV-Boost era begins | mainnet |
| Capella/Shanghai | 2023-04-12 | withdrawals | mainnet |
| Deneb/Cancun | 2024-03-13 | blob sidecars on 6 subnets; block+blobs must arrive by 4 s | mainnet |
| Electra/Prague | 2025-05-07 | EIP-7623 calldata floor, EIP-7691 blobs 6/9, EIP-7549 smaller attestations | mainnet |
| Fulu/Osaka | 2025-12-03 | PeerDAS data columns (128 subnets), EIP-7934 10 MiB block cap, EIP-7825, EIP-7935 (60M default), BPO forks | mainnet |
| BPO1 / BPO2 | 2025-12-09 / 2026-01-07 | blobs target/max 10/15 then 14/21 | mainnet |
| Gloas/Amsterdam (Glamsterdam) | not scheduled; "January 2027" target (ACDT #103); forkcast `projectedActivation: 2026-12-02` is stale | ePBS (EIP-7732), BALs (EIP-7928), new deadlines 25/50/50/75%, gas schedule (EIP-8261) to 200M | **Sepolia since 2026-10-06; Hoodi postponed; mainnet TBD** |
| Heze/Bogotá (Hegotá) | forkcast projection 2027-06-16 (planning assumption, not announced) | FOCIL (EIP-7805, SFI), frame tx (EIP-8141, SFI), EIP-8411 fast payload broadcast (CFI), EIP-8334 bundled attestation propagation (CFI); quick slots now DFI | scoping; devnets |
| I* (2028 on strawmap) | - | decoupled consensus, distributed blob reconstruction (strawmap) | idea |
| J* (2028-29) | - | quick slots, leanXMSS PQ attestations, leanDA | idea |
| K*, L* (2029-30) | - | "slot duration decreases", 1-round finality, attester-proposer separation, real-time CL proofs; north star "fast L1: finality in seconds" | idea |

Sources: EIP-7607, EIP-7600, EIP-7773, EIP-8081, forkcast `src/data/upgrades.ts` (clone `sources/_clones/ethereum_forkcast`, commit 8ea6ae9, 2026-11-18), strawmap 2026-11-02.

## 3. How it works

### 3.1 How slot time is expressed in the specs

- Since the 2025 refactor the slot length is `SLOT_DURATION_MS: 12000` and every intra-slot deadline is a basis-point fraction of it (`BASIS_POINTS = 10000`):
  `get_slot_component_duration_ms(bps) = (bps * SLOT_DURATION_MS + BASIS_POINTS // 2) // BASIS_POINTS` (`specs/phase0_fork-choice.md`, l.~573).
  Mainnet config (`specs/configs_mainnet.yaml`, commit 2ea9d96):

| Constant | bps | ms at 12 s | Fork / meaning |
|---|---|---|---|
| `PROPOSER_REORG_CUTOFF_BPS` | 1667 | 2000 | phase0: a proposer may re-org a late head only if it is itself proposing within this time |
| `ATTESTATION_DUE_BPS` | 3333 | 4000 | phase0 |
| `AGGREGATE_DUE_BPS` | 6667 | 8000 | phase0 |
| `SYNC_MESSAGE_DUE_BPS` / `CONTRIBUTION_DUE_BPS` | 3333 / 6667 | 4000 / 8000 | Altair |
| `ATTESTATION_DUE_BPS_GLOAS` | 2500 | 3000 | Gloas |
| `AGGREGATE_DUE_BPS_GLOAS` | 5000 | 6000 | Gloas |
| `SYNC_MESSAGE_DUE_BPS_GLOAS` / `CONTRIBUTION_DUE_BPS_GLOAS` | 2500 / 5000 | 3000 / 6000 | Gloas |
| `PAYLOAD_DUE_BPS` | 5000 | 6000 | Gloas: PTC "payload present" cut-off |
| `PAYLOAD_ATTESTATION_DUE_BPS` | 7500 | 9000 | Gloas: PTC vote deadline |
| `INCLUSION_LIST_DUE_BPS` | 7500 | 9000 | Heze: FOCIL IL deadline |
| `SLOT_DURATION_MS_EIP8198` | - | 10000 | EIP-8198 feature: same bps applied to 10 s give 2.5 / 5 / 5 / 7.5 s |

- Other timing constants used by gossip: `MAXIMUM_GOSSIP_CLOCK_DISPARITY: 500` ms; `ATTESTATION_PROPAGATION_SLOT_RANGE: 32`; `MAX_PAYLOAD_SIZE: 10485760` (10 MiB cap for gossip and req/resp messages); fork choice `PROPOSER_SCORE_BOOST: 40` (%), `REORG_HEAD_WEIGHT_THRESHOLD: 20`, `REORG_PARENT_WEIGHT_THRESHOLD: 160`, `REORG_MAX_EPOCHS_SINCE_FINALIZATION: 2`.
- Attesting rule (`specs/phase0_validator.md` l.~606): broadcast "when either (a) the validator has received a valid block from the expected block proposer for the assigned `slot` or (b) `get_attestation_due_ms()` milliseconds has transpired since the start of the slot -- whichever comes first". The 4 s is a latest time, not a fixed send time, which is why attestation arrival spreads over seconds 1-5 (er_20309: "~80% of all attestations are seen until second 5"; "The 40% threshold is reached somewhere around second 3.8").
- Timeliness, proposer boost, late-block re-org (`specs/phase0_fork-choice.md`): `record_block_timeliness` marks a block timely if it is from the current slot and arrives before `get_attestation_due_ms()`. The first timely block of the slot becomes `proposer_boost_root` and its branch gets an extra 40% of one slot's committee weight until the slot ends. A late block gets no boost; attesters who did not see it by 4 s vote for its parent; the next proposer may build on the parent (`get_proposer_head`) if the late head is weak (< 20% of committee weight), the parent is strong (> 160%), the re-org is single-slot, finalization is recent, and the re-orging proposer is on time (≤ 2 s into its own slot). This is how network latency becomes reorg risk, and why timing-game players must reach ~40% of attestations (er_20309).

### 3.2 Today's slot (Fulu/Osaka mainnet, 12 s, since 2025-12-03)

Sizes are spec bounds or measured averages; "≈" marks my arithmetic from SSZ containers.

| When | Who | What | Topic / channel | Size | Source |
|---|---|---|---|---|---|
| slot N-1, as soon as inputs are known | next proposer CL → own EL | `engine_forkchoiceUpdatedV3` + `payloadAttributes` starts a local build ("call `prepare_execution_payload` as soon as input parameters become known") | Engine API (JSON-RPC over HTTP, JWT) | small | `specs/bellatrix_validator.md` l.203 |
| every epoch | validator (via MEV-Boost) → relays | `registerValidator` (fee recipient, gas limit), `EPOCHS_PER_VALIDATOR_REGISTRATION_SUBMISSION` = 1 | builder API (HTTP) | small | `pbs/builder-specs-validator.md` |
| continuously | builders → relays | full blocks + blobs bundles; relay simulates, keeps best bid | relay HTTP (off-protocol) | full payload | not fetched (§9) |
| t≈0 (later with timing games) | proposer CL → MEV-Boost → relays | `getHeader`; MEV-Boost default timeout 950 ms; built-in "timing games" mode: `target_first_request_ms`, `frequency_get_header_ms`, `late_in_slot_time_ms` (default 2000 ms: after it, skip relays and build locally) | builder API | header + bid | `pbs/mev-boost-README.md` l.278-283; `pbs/mev-boost-timing-games.md` |
| t≈0+ | proposer → relay | `submitBlindedBlock`; relay unblinds and publishes the full block and blobs. MEV-Boost `getPayload` timeout default 4000 ms; builder-specs give builders `BUILDER_PROPOSAL_DELAY_TOLERANCE` = 1 s before falling back to the local build; "circuit breaker" forces local building when the chain is unhealthy | builder API | blinded block | same |
| t≈0+ | proposer or relay | `SignedBeaconBlock` with full `ExecutionPayload` | `beacon_block` | mean 79.0 KiB snappy-compressed execution block at 60M gas (1000 blocks, Oct 2026); worst-case data-heavy EL payload ~1.07 MB at 45M with EIP-7623 (EIP-7976); ≤ 10 MiB gossip; ≤ 8 MiB RLP (EIP-7934) | `eips/eip-7928-bal_size_analysis_60m_2026_10.md`; `eips/eip-7976.md`; `eips/eip-7934.md` |
| t≈0+ | proposer/relay, plus any node that has the blobs in its EL mempool (`engine_getBlobsV2`) | `DataColumnSidecar` × 128; one 2 KiB cell + 48 B proof per blob; custody ≥ `CUSTODY_REQUIREMENT` 4 groups (validators ≥ 8), `SAMPLES_PER_SLOT` 8 | `data_column_sidecar_{0..127}` | ≈ 2.1 KB per blob per sidecar; ≈ 44 KB at 21 blobs (BPO2 max) | `configs_mainnet.yaml`; `specs/fulu_p2p-interface.md` |
| on receipt | each node CL → EL | `engine_newPayloadV4` (timeout 8 s) then `engine_forkchoiceUpdatedV3` | Engine API | full payload | `engine-api/cancun.md`, `osaka.md` |
| ≤ 4.0 s | 1/32 of validators per slot | `SingleAttestation` | `beacon_attestation_{0..63}` | ≈ 240 B | `specs/phase0_validator.md`; EIP-7549 |
| ≤ 4.0 s | 512 sync-committee members | `SyncCommitteeMessage` | `sync_committee_{0..3}` | small | Altair |
| ≤ 8.0 s | aggregators (target 16 per committee) | `SignedAggregateAndProof` | `beacon_aggregate_and_proof` | ≤ 16,829 B (Gloas bound) | `specs/gloas_p2p-interface.md` |
| ≤ 8.0 s | sync aggregators | `SignedContributionAndProof` | `sync_committee_contribution_and_proof` | small | Altair |
| 8-12 s | next proposer's EL / builders | payload keeps improving until `getPayload` | Engine API / relays | - | `engine-api/paris.md` "Payload building" |

The critical path is t=0 → 4 s: block plus all needed columns must reach most attesters, and each attester must run the CL state transition and EL execution (`newPayload`) before 4 s. Propagation and execution share one budget; this coupling is what ePBS breaks.

### 3.3 Glamsterdam (Gloas/Amsterdam) slot, 12 s — live on Sepolia only

Mechanism (EIP-7732; `specs/gloas_*`): the beacon block carries a builder's `SignedExecutionPayloadBid` (commitment to `block_hash`, `blob_kzg_commitments`, `execution_requests_root`, `value`) instead of the payload. The builder, a staked non-validator in a separate `builders` registry ("can be staked for as little as 1 ETH"), reveals the `SignedExecutionPayloadEnvelope` afterwards. A 512-member Payload Timeliness Committee (`PTC_SIZE = 2**9`) votes whether the envelope was seen before `PAYLOAD_DUE_BPS` and whether blob data is available. Execution validation is deferred: per EIP-7732 Rationale the next proposer gets "half a slot (from `PAYLOAD_DUE_BPS` to the end of the slot)" and other validators "three quarters of a slot (until `ATTESTATION_DUE_BPS_GLOAS` into the next slot)".

| When (12 s) | Who | What | Topic | Size | Spec |
|---|---|---|---|---|---|
| up to `MIN_SEED_LOOKAHEAD` epochs ahead | proposer | `SignedProposerPreferences {dependent_root, proposal_slot, validator_index, fee_recipient, target_gas_limit}`; no message = "will not accept any trustless bids for that slot" | `proposer_preferences` | ≈ 172 B | `gloas_validator.md`; `gloas_p2p-interface.md` |
| slots N-1 and N (bid slot must be current or next) | builders | `SignedExecutionPayloadBid`; forwarded only if highest value seen per `(slot, parent_block_hash, parent_block_root)`; ≤ `get_builder_bid_limit` (= builder balance in whole ETH) bids per builder per slot/parent; fee recipient and gas limit must match proposer preferences; `execution_payment` must be 0 on gossip | `execution_payload_bid` | ≤ `MAX_SIGNED_EXECUTION_PAYLOAD_BID_SIZE` 196,932 B; ≈ 330 B + 48 B per blob commitment | `validate_execution_payload_bid_gossip` |
| off-protocol | proposer ↔ builder | Builder API post-ePBS: `submitBuilderPreferences` with `max_execution_payment` (trusted EL payment), bid request; "The external builder network broadcasts the `SignedExecutionPayloadEnvelope` ... to the PTC committee" | HTTP | small | `pbs/builder-specs-gloas-validator.md` |
| t=0 | proposer | `SignedBeaconBlock` with `signed_execution_payload_bid`, `payload_attestations` (≤ 4 aggregates for slot N-1), `parent_execution_requests` | `beacon_block` | small (no transactions) | `gloas_beacon-chain.md` |
| ≤ 3 s | attesters | `Attestation` with `data.index` ∈ {0,1}: same-slot votes use 0; for an older block 1 = FULL, 0 = EMPTY; block timeliness/boost now measured against 3 s | `beacon_attestation_{subnet}` | ≈ 240 B | `gloas_validator.md`; `gloas_fork-choice.md` |
| after seeing its bid in the block, target < 6 s | builder | `SignedExecutionPayloadEnvelope {payload, execution_requests, builder_index, beacon_block_root, parent_beacon_block_root}`; payload now has `block_access_list`, `slot_number` | `execution_payload` | the whole EL payload: Oct 2026 averages 79 KiB block + 92.1 KiB BAL compressed at 60M (p99 BAL 185 KiB); Glamsterdam aims at 200M | `gloas_beacon-chain.md`; BAL analysis |
| with the envelope | builder (no longer the proposer) | `DataColumnSidecar {index, column, kzg_proofs, slot, beacon_block_root}` (header and inclusion proof removed) | `data_column_sidecar_{subnet}` | ≈ 2.1 KB × blobs | `gloas_p2p-interface.md`; `gloas_validator.md` |
| ≤ 6 s | aggregators | aggregates | `beacon_aggregate_and_proof` | ≤ 16,829 B | config |
| 6 s | PTC | cut-off: envelope seen before 6 s → `payload_present = True` | - | - | `gloas_validator.md` |
| ≤ 9 s | 512 PTC members | `PayloadAttestationMessage {validator_index, data{beacon_block_root, slot, payload_present, blob_data_available}, signature}`; `blob_data_available` may be False only after 9 s | `payload_attestation_message` | ≈ 146 B; ≈ 75 KB per slot | `gloas_beacon-chain.md` |
| 6 s → next slot | all nodes | `engine_newPayloadV5` (timeout 6 s); next proposer re-runs `prepare_execution_payload` "once the parent's payload attestations are in" | Engine API | full payload | `engine-api/amsterdam.md` |
| repair | any | `ExecutionPayloadEnvelopesByRange/ByRoot v1` (`MAX_REQUEST_PAYLOADS` 128) | req/resp | - | `gloas_p2p-interface.md` |

Fork choice (`gloas_fork-choice.md`): nodes are `(root, payload_status)` with `PAYLOAD_STATUS_EMPTY/FULL/PENDING`; `PAYLOAD_TIMELY_THRESHOLD = DATA_AVAILABILITY_TIMELY_THRESHOLD = PTC_SIZE // 2` (256); `should_build_on_full` lets the next proposer skip a payload that the PTC saw as late or unavailable; `should_apply_proposer_boost` withholds the boost when the parent is weak and its proposer equivocated. Builder payment is pending until the payload is included, or paid anyway if the block got ≥ 60% of same-slot attestation weight (`BUILDER_PAYMENT_THRESHOLD_NUMERATOR/DENOMINATOR` 6/10). An honest builder whose bid appears in a block that is not its head may withhold (`gloas_builder.md` "Honest payload withheld messages").

Gossip validation of the envelope checks it only against the bid (builder index, `block_hash`, `gas_limit`, `prev_randao`, withdrawals, execution-requests root, signature) before forwarding; no execution. Attestations with `index == 1` are IGNOREd until the envelope is seen and the EL verdict is known. ACDT #102 proposed an extra cheap check "reject payloads where tx count exceeds gas_limit / MIN_TRANSACTION_GAS"; ACDC #191: malicious oversized/invalid payloads "can cause up to 12s EL execution time" on devnet 8; PR #5770 (fork-choice checks in payload gossip validation) deferred.

BALs (EIP-7928): the RLP `blockAccessList` travels inside `ExecutionPayload` (SSZ `ProgressiveList[Byte]`; Engine `ExecutionPayloadV4.blockAccessList`); header carries `block_access_list_hash`. Bound: `bal_items <= block_gas_limit // ITEM_COST`, `ITEM_COST = 2000`. Measured (blocks 26,095,544-26,096,543, Oct 2026, 60M limit, avg 30.3M gas used, 305 txs): full BAL 136.6 KiB raw / 92.1 KiB snappy (1.48x); 1.17x the compressed block (79.0 KiB); reads add 31.0 KiB; max 234.6 KiB compressed; +27% vs the Dec 2025 sample at the same gas used. BALs also cross the EL network in eth/71 (EIP-8159) and snap/2 (EIP-8189): `notes/discord-el-networking-blobs-slots.md` §3.2, §4.3.

Engine API, Amsterdam (`engine-api/amsterdam.md`): `engine_newPayloadV5` (timeout 6 s; BAL mandatory), `engine_getPayloadV6` (no timeout: removed by execution-apis PR #958, "EL should respond immediately, not delay for better block", ACDT #102), `engine_forkchoiceUpdatedV4` (8 s; `PayloadAttributesV4` adds `slotNumber`, `targetGasLimit`; optional 16-byte `custodyColumns` for the EIP-8070 sparse blobpool), `engine_getBlobsV4` (1 s; cells by `indices_bitarray`), `engine_getPayloadBodiesByHash/RangeV2` (10 s; with BAL). Builders build with `engine_getPayloadV6` (`gloas_builder.md`).

Gas limit control moves to the CL: `ProposerPreferences.target_gas_limit` → `PayloadAttributesV4.targetGasLimit`, plus EIP-8261 `GAS_LIMIT_SCHEDULE` (advisory, epoch-keyed, CL-only). Sepolia went to 200M at the fork (ACDE #247); Hoodi's 200M step was cancelled with the fork (`blog/2026-10-22-glamsterdam-hoodi-delay.txt`).

### 3.4 Hegotá (Heze/Bogotá) with FOCIL, 12 s — spec and devnets

| When | Who | What | Topic | Size |
|---|---|---|---|---|
| slot N, after the slot-N block is processed (or on local head) | 16 IL committee members (`INCLUSION_LIST_COMMITTEE_SIZE = 2**4`) | `SignedInclusionList {slot, validator_index, dependent_root, transactions}` from `engine_getInclusionListV1` (timeout 1 s; "SHOULD NOT include any blob transaction") | `inclusion_list` (global) | txs ≤ `MAX_TRANSACTIONS_BYTES_PER_INCLUSION_LIST` 8,192 B; message ≤ `MAX_SIGNED_INCLUSION_LIST_SIZE` 41,112 B; ≤ 128 KiB of txs per slot |
| ≤ 9 s | IL members | `INCLUSION_LIST_DUE_BPS` 7500; later ILs are not timely (`on_inclusion_list`) | - | - |
| gossip | all | "[IGNORE] This is the first or second valid message from this validator" (second copy = equivocation evidence) | - | - |
| N → N+1 | builders for N+1 | `ExecutionPayloadBid.inclusion_list_bits` (16 bits) must cover all timely ILs the relaying node has, else IGNORE; payload built with `PayloadAttributesV5.inclusionListTransactions` | `execution_payload_bid` | ≤ 196,934 B |
| N+1 | all | `engine_newPayloadV6(..., inclusionListTransactions)` → `PayloadStatusV2.inclusionListSatisfied`; `should_extend_payload` also requires IL satisfaction | Engine API (`engine-api/bogota.md`) | - |
| repair | any | `InclusionListsByIndices v1` (`MAX_REQUEST_INCLUSION_LIST` 16; served `MIN_SLOTS_FOR_INCLUSION_LISTS_REQUESTS` = 1 slot) | req/resp | - |

EIP-7805's own text still describes the pre-ePBS timeline (ILs by t=8 s, view freeze t=9 s, builder freeze t=11 s, attesters check at N+1 t=4 s; `MAX_BYTES_PER_INCLUSION_LIST = 8 KiB`); the Heze spec moved FOCIL onto the ePBS pipeline with the IL deadline at 75%. ACDC #190: "some ELs rebuild payload entirely on inclusion list update at 6s, causing missed blocks; CL expects append-only". ACDC #191: "FOCIL status contested ... PQ interaction and DC compatibility unclear".

### 3.5 Fast payload broadcast (EIP-8411) — CFI for Hegotá

Replaces `execution_payload` with `execution_payload_chunks`: the serialized envelope is cut into `TOTAL_EXECUTION_PAYLOAD_CHUNKS = 64` unpadded chunks (≤ `MAX_PAYLOAD_CHUNK_SIZE` 163,840 B), Merkle-committed by `payload_chunks_root` in the bid; each `PayloadChunk` carries a depth-6 proof and is forwarded right after a Merkle check, even before the beacon block arrives; `beacon_block_root` leaves the envelope. EIP Motivation: with whole-message gossip "a peer must download the full message before it can forward any of it, so each hop adds a full transfer, leading to increased latency proportional to message size multiplied by hop count", and in-flight duplicates of large messages cannot be cancelled. Details, Discord arguments and the simulation claims are in `notes/discord-el-networking-blobs-slots.md` §3.5, §4.15; design posts `ethresearch/er_25913.md`, `er_26025.md`, `er_26151.md` (Kiraly, Sept-Oct 2026). ACDC #190: "simulation shows 3× propagation improvement; Potuz suggested SFI immediately".

### 3.6 Shorter slots

- **EIP-8198 Quick Slots** (Draft; `specs/_features/eip8198`, built on Heze): `SLOT_DURATION_SCHEDULE` replaces `SLOT_DURATION_MS`; entries only at fork epochs and multiples of 1000 ms; mainnet entry at `HEZE_FORK_EPOCH` = 10,000 ms. Deadlines stay in bps but are "pinned to the fork" because "propagation, aggregation, and block building carry fixed overheads". `MAXIMUM_GOSSIP_CLOCK_DISPARITY`, `TTFB_TIMEOUT`, `RESP_TIMEOUT` "MUST NOT be rescaled"; `seen_ttl` on the piecewise timeline; retention `MIN_BLOB_DATA_RETENTION_MS = 1572864000`. EL decoupled: max base-fee change `min(slot_duration, 12)/96` from header spacing; gas target coordinated down ×5/6 before the fork (else ≤ 20% gas/s overshoot). Status: CFI → **DFI** at ACDC #191 (2026-11-12); EIP-8081 still lists it as CFI.
- **EIP-7782** (Draft, 2024-10-05): 6 s via `SLOT_SCHEDULE`, gas limit and blob target/max halved, deadlines "Block proposal at 0 ms / Attestations at 3000 ms / Aggregates at 4500 ms". Motivation: "It is impractical to increase block sizes beyond 10MiB without substantial networking changes", "Bandwidth Smoothing". Not in Hegotá lists.
- 6 s measurements and the Discord debate: `ethresearch/er_23016.md` (Silva) and `notes/discord-el-networking-blobs-slots.md` §4.16-4.17.

### 3.7 After Hegotá: execution proofs, Block-in-Blobs, fast L1

- **EIP-8025 Optional Execution Proofs** (Draft; `specs/_features/eip8025` on Gloas; **Declined** for Hegotá at ACDC #189 for lack of CL-team support). Altruistic provers sign proofs of `NewPayloadRequest` validity and gossip them on global topic `execution_proof`; ENR key `eproof` (uint8) marks proof-aware peers. Gossip rules: payload must be known; IGNORE if a valid proof for `(beacon_block_root, proof_type)` is already known; one attempt per prover per `(block, proof_type)`; then signature and proof verification. Sizes: EIP `MAX_PROOF_SIZE = 409600` (400 KiB), `MAX_EXECUTION_PROOFS_PER_PAYLOAD = 4`, "worst-case in-flight proof bandwidth per slot is 4 × 400 KiB = 1.6 MiB — of a similar order to existing per-slot blob-sidecar traffic"; spec feature `MAX_PROOF_SIZE = 4194304` (4 MiB, "not definitive"), `MAX_SIGNED_EXECUTION_PROOF_ENVELOPE_SIZE = 4194449`. Provisional `ProofType(1..7)`: ethrex/reth/zesu guests × OpenVM/SP1/ZisK. Timing: provers start on the block event, so optional proofs land after the slot's deadlines; mandatory proofs need real-time proving (strawmap: "mandatory 1-of-1 proofs" in K*).
- **EIP-8142 Block-in-Blobs** (Draft; Proposed for Hegotá): with proof-based validation attesters stop downloading payloads, so the first `payload_blob_count` blob commitments must carry the RLP of `[BAL, transactions]` (31 usable bytes per field element), made available by PeerDAS. Networking: payload-blobs "will not have been propagated before block building, which may imply higher bandwidth requirements from builders"; nodes missing `execution_payload` gossip can rebuild from blobs and re-seed. Why not let zk-attesters fetch the payload: "The execution payload grows linearly with the gas limit."
- **Strawmap** (`raw/slot-timeline/strawmap-2026-11-02.png`; EF Architecture: Drake, Thiery, Wahrstätter, Buterin): CL slots row: quick slots (J*, 2028-29) → "slot duration decreases" (K*, L*) → north star "fast L1: finality in seconds". Finality row: fast confirmation (Glamsterdam) → decoupled consensus (I*, 2028) → 1-round finality (L*, 2029-30). EL gossip row: fast payload broadcast (CFI, Hegotá) → "ethp2p unification" (L*). zkEVM row: optional proofs (Hegotá, offchain) → mandatory 1-of-1 proofs (K*). FAQ: "seven forks by 2029 based on a rough cadence of one fork every six months"; "gigagas L1: 1 gigagas/sec (10K TPS) at L1, via zkEVMs and real-time proving".

### 3.8 Physical limits (from sources already collected; no new simulation)

- Hop count: ProbeLab's stochastic model for a random D-regular broadcast mesh, `D = 8`, `N ≈ 9,000`: 8,999.68 of 9,000 nodes reached after 7 rounds → "the Gossipsub diameter of the Ethereum network is seven"; duplicates peak in rounds 5-6, ≈ 4.83 per node (`ethresearch/er_21561.md`, 2025-01-23). At ~10k nodes the answer stays ~7 (8^4 = 4096 < N < 8^5 with heavy overlap in late rounds; my reading of the model).
- Store-and-forward cost: whole-message gossip pays validation + a full transfer per hop (EIP-8411 Motivation). Illustration (my arithmetic): a 2 MB payload (potuz's estimate of an average contended block at 200M gas, Discord notes §4.15) from a node with 25 Mbps upload (EIP-7870 attester) takes 0.64 s per copy and ≈ 5 s to push to 8 mesh peers one after another; over several store-and-forward hops this exceeds a 6 s `PAYLOAD_DUE_BPS` window. Chunking pipelines the hops; this is the core argument for EIP-8411.
- Measured propagation: 98% of blocks before 4 s; maxima "from 4 seconds to almost 12 seconds" (ProbeLab, Xatu sentries FI/US/AU, 14-16 June 2024, `er_19982.md`). Median block first-seen 1887 → 1832 ms, median latest-blob 1877 → 1744 ms across Pectra (Xatu, 2025-01-01..08-27, `er_23018.md`); slots with block/blob arrival > 3.9 s have ~26.7% reorg probability; blocks > 400 kB more often exceed 4 s.
- Bandwidth: EIP-7870 recommends 50/15 Mbps (full node), 50/25 (attester), 100/50 (local block builder); "Minimum tested: 15 Mbps" upload (ethPandaOps simulation, 40% gigabit / 60% 15 Mbps). ProbeLab via samcm (2024-11): median non-cloud node ~20 Mbps upload (`er_21096.md`). Regional study: `er_21138.md` (not digested here).
- Geography: nodes in or near NA/EU receive messages sooner (`er_19982.md`); potuz: "rewards suck in the southern hemisphere"; Monnot: target "the lowest possible given physical constraints of round-the-world latencies" (Discord notes §4.16). Intercontinental RTT tables were not collected (§9).
- Synthesis (mine, labeled): ePBS at 12 s gives the payload 6 s and the PTC 9 s; EIP-8198's 10 s keeps the fractions (5 s / 7.5 s); a 6 s slot leaves ~3 s for a multi-MB payload to cross ~7 hops, which whole-message store-and-forward on 25 Mbps uplinks cannot do. Every source on sub-10 s slots ties them to chunked/erasure-coded propagation and to per-block load scaled down with slot time (EIP-8198 Rationale; Monnot on Discord: "something like 8411 is likely on the critical path of much shorter slots"; Wahrstätter: "shorter slots is not a scaling EIP").

## 4. Decision records

### 4.1 12 s slots with deadlines at 1/3 and 2/3
- *Decision:* 12 s slots, attest at 4 s (or on block receipt), aggregate at 8 s. Mainnet since beacon genesis.
- *Options:* other slot lengths (the 2014 PoW-era discussion "Toward a 12-second Block Time"); later 6 s (EIP-7782), 10 s (EIP-8198), or uneven splits.
- *Why:* the 1/3 split gives equal phases to propagation+validation, attestation aggregation, and aggregate propagation. Dankrad Feist on Discord later: "the times don't really scale proportionally" (Discord notes §4.17), which is why later forks moved to uneven splits.
- *Consequences:* execution, blob availability and propagation all compete for the first 4 s; proposers can trade lateness for MEV (timing games, §4.3). Deadlines became configurable bps (`*_DUE_BPS`), see §4.9.
- *Status:* mainnet; changed by Gloas (§4.6).

### 4.2 Proposer boost (40%) and late-block re-orgs
- *Decision:* a timely block gets a temporary boost of `PROPOSER_SCORE_BOOST` = 40% of a slot's committee weight; honest proposers may re-org weak late blocks (`get_proposer_head`, cutoff 2 s).
- *Options:* no boost (vulnerable to balancing/ex-ante reorgs); view-merge (https://ethresear.ch/t/13739) as a replacement; different boost sizes.
- *Why:* boost was introduced "to mitigate balancing and reorging attacks" (er_11127). Late-block re-orgs punish proposers that publish after the attestation deadline.
- *Consequences:* the 40% threshold defines how late a timing-game player can publish: "The 40% threshold is reached somewhere around second 3.8" and "An entity with 30% market share can delay 0.8s longer than a 5% entity" (er_20309, 2024-08), so timing games favour large operators. Gloas adds `should_apply_proposer_boost` to remove boost after proposer equivocation on a weak parent.
- *Status:* mainnet; modified in Gloas.

### 4.3 Timing games: tolerate, mitigate, or redesign
- *Debate:* proposers delaying blocks (or MEV-Boost `getHeader`) to capture more MEV.
- *Positions:* Schwarz-Schilling and Neuder (er_17612, 2023-12): timing games are "individually rational to play and cause negative externalities"; "The equilibrium where everyone maximally plays timing games is not more favorable to any one validator than if everyone follows the protocol specifications honestly"; zero-sum vs the next proposer; consensus degradation (missed slots, wrong head votes). They define honest behaviour as requesting a header (or local payload) at t=0. Wahrstätter (er_20309, er_20272): economies of scale; large operators' attesters behave differently around the 4 s mark. samcm (er_21096): timing games "obfuscated block arrival timing data", so capacity decisions (blob bump) had to use home-staker data.
- *Mitigations discussed:* social/client defaults; shorter deadlines; protocol redesigns (ePBS separates payload timing; MEV-burn). MEV-Boost now ships an opt-in timing-games mode with per-relay `target_first_request_ms` (`pbs/mev-boost-timing-games.md`), i.e. the practice is institutionalised in the reference sidecar.
- *Status:* open; ePBS changes the game to a builder reveal timing game (https://ethresear.ch/t/19424, not read).

### 4.4 Bounding block size: calldata floor, RLP cap, then gas limit up
- *Decision sequence:* EIP-7623 (Pectra) calldata floor 10/40 gas per byte; EIP-7934 (Fusaka) RLP block cap `MAX_BLOCK_SIZE - SAFETY_MARGIN` = 10 MiB - 2 MiB; EIP-7976 (Glamsterdam) floor 64/64; gas limit 30M → 36M → 45M → 60M → (200M planned with Glamsterdam).
- *Why:* EIP-7623: "The current calldata pricing permits EL payloads of up to 7.15 MB, while the average size is much smaller at around 100 KB"; worst case drops to ~0.72 MB at 30M (data-heavy) and "approximately 1.26MiB" non-compressible adversarial. EIP-7934: "blocks exceeding 10 MiB are not propagated by the consensus layer's (CL) gossip protocol, potentially causing network fragmentation or denial-of-service". EIP-7935: worst-case size research "should not be a factor below 150M gas because this is close to where the current worst-case block size of 1.79 MiB would reach the current 10MiB CL gossip limit". EIP-7976: "a 10 MiB uncompressed execution payload would require ~671M gas instead of ~105M gas under 10/40 pricing".
- *Consequences:* big blocks (> 400 kB) became rarer after EIP-7623 and reorg rate fell ~10% (er_23018). Gas-limit raises were gated mainly by execution worst cases, not propagation (EF Protocol Update 001; nflaig on Discord: "the bottleneck has by far been execution time"). At 200M the average contended block may be ~2 MB (potuz), which revives propagation as a constraint (§4.8).
- *Status:* EIP-7623, 7934, 7935 mainnet; 7976 and 200M schedule in Glamsterdam (Sepolia).

### 4.5 Outsourced building: MEV-Boost relays vs enshrined PBS
- *Decision:* Glamsterdam enshrines PBS (EIP-7732) with staked builders, bids on gossip and a PTC, while keeping an off-protocol Builder API for trusted payments.
- *Options:* keep MEV-Boost (trusted relays unblind and broadcast); ePBS with block auctions (chosen); slot auctions (EIP-7732 "Compatible designs": drop the block-hash commitment); execution tickets (https://ethresear.ch/t/19232); payments enforced on the EL instead of builder stake on the CL.
- *Why (EIP-7732 Motivation):* "trust-free fair exchange between the beacon block proposer and the builder"; "By removing the full execution payload size from the consensus block, it allows for faster network propagation on the critical path"; validators only run the CL state transition before attesting, execution and DA are deferred; removes "the increased reorg likeliness of including blob transactions"; the builder can broadcast column sidecars "even before attestations for the beacon block have been released". CL stake vs EL payment: EL payments avoid periodic deposits but need a balance check that is only cheap "if it the first transaction of the block".
- *Consequences:* new topics `execution_payload_bid`, `execution_payload`, `payload_attestation_message`, `proposer_preferences`; columns published by builders; attestation deadline moved to 25%. Sepolia had only "4-5 active builders (Titan, Nico; rest unidentified), large players absent" (ACDE #247). Under MEV-Boost the relay already broadcasts the block, and EIP-7870 notes that MEV-Boost validators need less upload because "the relay will do the same"; under ePBS the builder is the publisher of the payload and columns. Lido raised a builder-onboarding race at the fork; fix (only `0x0B`-prefixed deposits credited to builders, PR #5736) approved at ACDT #102.
- *Status:* Sepolia; mainnet TBD.

### 4.6 Gloas deadlines: 25% / 50% / 50% / 75%
- *Decision:* `ATTESTATION_DUE_BPS_GLOAS` 2500, `AGGREGATE_DUE_BPS_GLOAS` 5000, `PAYLOAD_DUE_BPS` 5000, `PAYLOAD_ATTESTATION_DUE_BPS` 7500.
- *Why:* with no payload in the beacon block, the block only needs a CL state transition before attesting, so 3 s suffices and the remaining time goes to the payload reveal (by 6 s) and PTC vote (by 9 s), giving the next proposer half a slot and others three quarters of a slot to execute (EIP-7732 Rationale "Delayed validation"). Terence's timelines post (er_19782) compares the MEV-Boost and ePBS slot budgets; er_25338 (2026-07, "Is the slot-0 reorg cost fixable? EPBs attestation deadline study") studies the attestation deadline under ePBS (not digested here).
- *Consequences:* the payload's propagation window becomes [block seen, 6 s] ≈ 3 s after a timely block; that is the window EIP-8411 tries to widen in effect. Builders who see their bid late may withhold.
- *Status:* Sepolia.

### 4.7 Bid gossip anti-spam: highest-bid-only vs minimum increment
- *Decision (spec):* forward only bids strictly higher than the best seen per slot/parent; cap per-builder bids at balance-in-ETH; implementations "SHOULD include DoS prevention" (minimum increment, or periodic best-bid forwarding). Proposers "SHOULD accept higher-value bids from a builder regardless of how many bids it has already seen", else a builder could show low bids to the proposer and a high bid to everyone else.
- *Options:* PR 5774 (Potuz/Justin: proposer accepts any bid) vs PR 5776 (Nico: 3% minimum increment with DoS protection). Potuz: "prefers leaving gossip filtering to client implementations to avoid over-specifying; Prysm likely won't enforce it" (ACDC #190).
- *Status:* open as of ACDC #190 (2026-10-29).

### 4.8 Fast payload broadcast now or later (EIP-8411)
- See `notes/discord-el-networking-blobs-slots.md` §4.15 for all arguments. In short: for (Kiraly, Salakhiev, potuz, builders): 3-4x lower latency in simulation, needed for 200M-gas payloads, FOCIL and PQ traffic; against (Lodestar, Teku): "premature optimization", "we have 0 data so far that shows that payload propagation will be the bottleneck". Merkle commitment chosen over KZG because KZG puts proof generation "on the builder's critical path"; erasure coding deferred.
- *Status:* CFI for Hegotá (ACDC #190, 2026-10-29); not yet in EIP-8081 (stale).

### 4.9 Deadlines as configuration in basis points, pinned to the fork
- *Decision:* deadlines moved from presets to `config.yaml`, then from ms to bps of `SLOT_DURATION_MS`; EIP-8198 pins the bps to the fork's slot length.
- *Why:* testability of different timings (barnabasbusa), and non-proportional scaling of propagation/aggregation (EIP-8198: deadlines "may need individual tuning when the duration changes"). Details: Discord notes §4.17.
- *Status:* bps in specs; pinning only in the EIP-8198 feature.

### 4.10 Shorter slots: 6 s vs 10 s vs none (for now)
- *Options:* EIP-7782 6 s (halve gas and blobs per block; deadlines 50%/75%); EIP-8198 10 s with schedule infrastructure; keep 12 s and do "quick blocks without quick slots" (potuz); strawmap path of repeated reductions after J*.
- *Why 10 s:* EIP-8198: "Nobody knows the safe minimum slot duration"; first remove the hard-coded 12 s assumption, then characterize CL performance, then reduce; 10 s "threads a good needle" (Monnot). Against 6 s: "6 second-slots is possibly too much alongside FOCIL" (Beekhuizen). Networking arguments (propagation p95, aggregation, southern-hemisphere rewards) in Discord notes §4.16.
- *Consequences/status:* 10 s machinery stays a feature branch (ACDT #102: "No consensus to merge shorter-slots machinery into Heze main spec"); EIP-8198 moved CFI → DFI at ACDC #191 (2026-11-12). Transcript (`_clones/ethereum_forkcast/public/artifacts/acdc/2026-11-12_191/transcript_corrected.vtt`): Caspar Schwarz-Schilling (Ethlabs) said EIPs "pushed by us, like quick slots" would be withdrawn from Hegotá to focus on PQ; Ben Edgington: "Caspar, as champion of QuickSlot's EIP8198, has proposed to DFI it"; Potuz: "If we had 10-second slots, I'm pretty certain that Gasper and PQ would not work with 10 seconds", and "FOCIL with ILs that are kilobytes and several kilobytes, it's very unlikely to be able to be possible with Gasper. We are already not sure if we can actually make Gasper with 12 seconds." So the slot-length decision is now coupled to the size and verification cost of post-quantum signatures, not only to payload propagation. Strawmap places quick slots in J* (2028-29). EIP-8198 Fallback: the schedule entry can be set to 12 s and still deliver the infrastructure.

### 4.11 FOCIL timing on top of ePBS
- *Decision (spec):* IL committee of 16, ILs for slot N due at 75% of slot N, enforced on the bid for N+1 via `inclusion_list_bits` and on the payload via `newPayloadV6`.
- *Options:* EIP-7805 pre-ePBS timeline (ILs by 8 s, freeze 9 s, builder freeze 11 s); forward ILs (EIP-7547, one-slot delay) rejected because FOCIL is "same-slot"; IL size 8 KiB to bound bandwidth ("restricting IL proposals to a small committee ... thereby tightly bounding bandwidth").
- *Consequences:* IL traffic ≤ 16 × 8 KiB per slot; builders must update payloads late in the slot (append-only expected; some ELs rebuild, ACDC #190); FOCIL raises the value of fast payload propagation (potuz: 8411 "Probably a **must have** for FOCIL includers").
- *Status:* SFI for Hegotá (EIP-8081) but "contested" at ACDC #191 because of PQ and decoupled-consensus interaction.

### 4.12 Execution proofs: optional gossip topic first
- *Decision (proposed then declined for Hegotá):* opt-in `execution_proof` gossip with altruistic provers before any mandatory proofs.
- *Why:* "constant time" stateless verification; "allowing the proving stack to mature in production" without changing validity rules (EIP-8025). Size cap chosen as a bandwidth budget (4 × 400 KiB per slot ≈ blob traffic).
- *Against:* ACDC #189: "no CL team consensus for CFI; suggestion to improve EL spec branching process instead; CL feature spec already exists".
- *Consequences:* Block-in-Blobs (EIP-8142) is the DA prerequisite for proof-only validators; proof size budget conflict (400 KiB vs 4 MiB) unresolved.
- *Status:* DFI for Hegotá; strawmap keeps "optional proofs" offchain in Hegotá and "mandatory 1-of-1 proofs" in K*.

### 4.13 Glamsterdam schedule after the EIP-8037/8038 findings
- *Decision:* Hoodi fork (2026-10-26) postponed indefinitely (ACDE #248); mainnet date deferred; default path "affected contracts fix themselves; spec changes only as last resort" (ACDT #102).
- *Arguments:* ChainSecurity/Dedaub/EF found contracts relying on hard-coded gas (152 + 12 high/70 medium + 3 high findings, ACDT #103); "~10-15K contracts affected out of ~90M"; "No silver bullet: any 2D gas version breaks something"; "Glamsterdam is a precondition for Hegota (PQ); removing it delays post-quantum accounts by ~4 months"; affected protocols signal "a January Glamsterdam date is acceptable".
- *Relevance here:* the slot-pipeline changes (ePBS, BALs, 200M schedule) are ready on Sepolia but blocked by a non-networking EIP.
- *Status:* decision expected at ACDE on 2026-11-19.

## 5. Numbers worth quoting

| Number | What | Data date | Source |
|---|---|---|---|
| 98% | blocks arriving before 4 s (EF Xatu sentries in FI, US, AU) | 2024-06-14..16 | er_19982 (ProbeLab) |
| 4 s → ~12 s | range of per-window maximum block arrival times | 2024-06 | er_19982 |
| 7 hops | gossipsub diameter, D=8, N≈9,000 (8,999.68/9,000 reached after round 7); ≈ 4.83 duplicates/node | model, 2025-01 | er_21561 |
| 0.1224% → 0.1121% | reorg rate before/after Pectra | 2025-01-01..08-27 | er_23018 |
| 1887 → 1832 ms; 1877 → 1744 ms | median block first-seen; median latest-blob arrival, before/after Pectra | same | er_23018 |
| 26.7% | reorg probability when max(block, blob) arrival > 3.9 s | same | er_23018 |
| 85.2% → 74.9% | share of blob-carrying slots where blobs, not the block, arrived last | same | er_23018 |
| ~3.8 s / ~5 s | time by which 40% / ~80% of attestations are seen | 2024 | er_20309 |
| 0.8 s; 0.03 s per 1% | extra safe delay of a 30% vs 5% operator; per 1% market share | 2024-08 | er_20309 |
| ~20 Mbps | median upload of non-cloud nodes (ProbeLab, cited) | 2024-11 | er_21096 |
| 50/15, 50/25, 100/50 Mbps | EIP-7870 recommended down/up for full node, attester, local builder; 15 Mbps minimum tested | 2025-01 | eip-7870 |
| 7.15 MB / 1.79 MB / 2.54 MB | pre-7623 max zero-byte EL payload; max at 30M/16; max compressed incl. blobs post-4844 | 2024 | eip-7623 |
| ~0.72 MB; ~1.26 MiB | post-7623 data-heavy max at 30M; non-compressible adversarial | 2024 | eip-7623 |
| ~1.07 MB → ~0.67 MB | data-heavy max at 45M under 10/40 vs 64/64 floor | 2025 | eip-7976 |
| 150M | gas limit at which the 1.79 MiB worst case would approach the 10 MiB gossip cap | 2025-04 | eip-7935 |
| 10 MiB / 8 MiB | gossip `MAX_PAYLOAD_SIZE`; RLP execution block cap (EIP-7934) | - | config; eip-7934 |
| 30M → 36M → 45M → 60M | mainnet gas limit steps (36M by 2025-04; 45M mid-2025; 60M by 2025-11) | 2025 | eip-7935; blog 2025-08-05, 2025-11-06 |
| 200M | Glamsterdam gas-limit target ("200M gas limit floor established", May 2026 update); Sepolia at 200M after 2026-10-06 | 2026 | blog 2026-05-11; ACDE #247 |
| 79.0 KiB | mean snappy-compressed execution block at 60M (avg 30.3M gas used, 305 txs) | 2026-10 | BAL analysis |
| 92.1 KiB (p50 89.5, p99 185.1, max 234.6) | snappy-compressed BAL; 1.48x compression; reads 31.0 KiB | 2026-10 | BAL analysis |
| ~2 MB | potuz's estimate of an average contended block at 200M gas | 2026-10 | Discord notes §4.15 |
| ~800-900 ms; ~4 s to 95% | propagation of ~200 KB blocks today; simulated time to reach 95% of EIP-7870-class nodes | 2026-10 | Discord notes §4.15 |
| 3x / 3-4x | EIP-8411 propagation improvement in simulation | 2026-10 | ACDC #190; Discord notes §4.15 |
| 512; 256 | PTC size; timeliness threshold | spec | gloas specs |
| 16; 8,192 B; 41,112 B | FOCIL committee; IL tx bytes; signed IL bound | spec | heze specs |
| 196,932 B | max signed bid | spec | gloas p2p |
| 64 × ≤ 163,840 B | EIP-8411 chunk count and max chunk size | 2026-09 | eip-8411 |
| 400 KiB vs 4 MiB | `MAX_PROOF_SIZE` in EIP-8025 vs consensus-specs feature | 2026-11 | eip-8025; specs |
| 1.6 MiB/slot | EIP-8025 worst-case proof bandwidth budget | 2026 | eip-8025 |
| 4-5 | active ePBS builders on Sepolia after the fork | 2026-10 | ACDE #247 |
| ≤ 12 s | EL execution time caused by malicious ePBS payloads on devnet 8 | 2026-11 | ACDC #191 |
| 950 ms / 4000 ms / 2000 ms | MEV-Boost defaults: getHeader timeout, getPayload timeout, `late_in_slot_time_ms` | 2026-11 | mev-boost README, timing-games doc |
| 1 s | `BUILDER_PROPOSAL_DELAY_TOLERANCE` (builder-specs) | - | builder-specs |
| 8 s / 6 s / 1 s | Engine API timeouts: `forkchoiceUpdated`, `newPayloadV5`/`V6`, `getBlobs`/`getInclusionList`; `getPayload` none | 2026-11 | execution-apis |

## 6. Open questions and live debates (as of 2026-11-18)

- **Glamsterdam mainnet date.** Sepolia live; Hoodi postponed; "January 2027" signalled at ACDT #103; decision at ACDE 2026-11-19. Possible spec changes to EIP-8037/8038 remain on the table.
- **Is payload propagation the next bottleneck?** EIP-8411 proponents (Kiraly, Salakhiev, potuz, builders) vs Lodestar/Teku voices who see no data yet and want FOCIL first (Discord notes §4.15). CFI but not scheduled.
- **Bid gossip filtering** (PR 5774 vs 5776) and further envelope gossip checks (PR 5770; tx-count bound; "payload-root-in-bid" alternative by cayman, ACDC #191).
- **Malicious-payload execution time** under ePBS (up to 12 s on devnet 8) and whether PTC/fork-choice rules need tightening.
- **FOCIL's future** given PQ priorities and the death of BLS decoupled consensus (ACDC #191); EL append-only vs rebuild semantics at the IL deadline.
- **Shorter slots.** EIP-8198 withdrawn to DFI; strawmap still plans quick slots in J* and continuing reductions. Unknowns: CL performance characterization ("phase 2"), aggregation limits, geography, proving times.
- **Execution proof sizes and transport.** 400 KiB vs 4 MiB caps; whether EIP-8142 payload-blobs plus PeerDAS can carry the payload DA when attesters stop downloading payloads; when real-time proving makes proofs mandatory.
- **Timing games under ePBS.** The builder reveal timing game (when to publish the envelope within [block, 6 s]) replaces proposer timing games; MEV-Boost's built-in timing-games mode shows the pre-ePBS practice is mainstream.
- **Who propagates?** Under MEV-Boost relays publish most blocks; under ePBS builders publish payloads and columns. Measurements of relay share in block propagation were not collected here (§9).

## 7. Terms

- **Slot / epoch:** 12 s time unit with one proposer; 32 slots = 1 epoch.
- **Basis points (bps):** deadline expressed as 1/10,000 of the slot duration (`*_DUE_BPS`).
- **Attestation deadline:** latest time (4 s today, 3 s in Gloas) by which committee members vote for the head.
- **Aggregate:** a signature-aggregated attestation sent by selected aggregators, due at 8 s (6 s in Gloas).
- **Proposer boost:** temporary fork-choice weight (40% of a committee) given to a timely block of the current slot.
- **Late-block re-org:** an honest next proposer building on the parent of a weak late block (`get_proposer_head`).
- **Timing games:** deliberately delaying a block (or header request) within the slot to capture more MEV.
- **MEV-Boost:** sidecar letting proposers buy blocks from external builders through relays (getHeader/submitBlindedBlock).
- **Relay:** trusted intermediary that escrows builder payloads, serves headers and broadcasts unblinded blocks.
- **Builder:** party that builds execution payloads; under ePBS a staked, non-validator protocol entity.
- **ePBS (EIP-7732):** enshrined proposer-builder separation: bid in the beacon block, payload revealed later in an envelope.
- **Bid (`SignedExecutionPayloadBid`):** builder's signed commitment to a payload hash, blob commitments, requests root and payment.
- **Envelope (`SignedExecutionPayloadEnvelope`):** the revealed payload plus execution requests, signed by the builder.
- **PTC (Payload Timeliness Committee):** 512 validators per slot voting whether the payload was revealed on time and blob data was available.
- **FULL / EMPTY / PENDING:** fork-choice payload status of a block (payload included, missing, or not yet decided).
- **Proposer preferences:** proposer's signed fee recipient and target gas limit, gossiped ahead of its slot.
- **BAL (EIP-7928):** block-level access list of touched accounts/slots and post-values, carried in the payload.
- **FOCIL (EIP-7805):** fork-choice enforced inclusion lists built by a 16-member committee.
- **IL committee / inclusion list:** committee members' signed lists of mempool transactions (≤ 8 KiB) that the next payload must include if valid and there is room.
- **Data column sidecar:** PeerDAS unit carrying one column (one cell per blob) with KZG proofs.
- **Engine API:** JSON-RPC interface between CL and EL (`forkchoiceUpdated`, `getPayload`, `newPayload`, `getBlobs`, `getInclusionList`).
- **Gossipsub mesh degree (D):** target number of full-message peers per topic (8).
- **Network diameter:** hops needed for a broadcast to reach all nodes.
- **Store-and-forward:** a node must receive and validate a whole message before forwarding it.
- **Chunked / segmented propagation:** splitting a message into independently verifiable pieces forwarded as they arrive (EIP-8411).
- **Quick slots (EIP-8198):** slot-duration schedule infrastructure plus a 12 → 10 s reduction.
- **Gas limit schedule (EIP-8261):** advisory epoch-keyed default/maximum gas limit in CL config.
- **BPO fork:** blob-parameter-only fork (EIP-7892).
- **Optional execution proofs (EIP-8025):** opt-in gossip of zk proofs of payload validity.
- **Block-in-Blobs (EIP-8142):** putting payload transactions and BAL into blobs for DA when validators verify proofs.
- **Strawmap:** EF Architecture's strawman multi-fork roadmap (strawmap.org).
- **DFI / CFI / SFI / PFI:** Declined / Considered / Scheduled / Proposed for Inclusion (EIP-7723 process).

## 8. Sources

### Specs and EIPs
- consensus-specs @ 2ea9d96 (2026-11-17): `raw/slot-timeline/specs/` — phase0 validator/fork-choice/p2p, bellatrix/deneb/fulu validator, fulu p2p, gloas beacon-chain/p2p/validator/builder/fork-choice, heze beacon-chain/p2p/validator/inclusion-list/fork-choice/builder, `_features/eip8198`, `_features/eip8025`, `configs/mainnet.yaml`. Primary source for every constant and gossip rule above.
- EIPs (fetched 2026-11-18, `raw/slot-timeline/eips/`): 7732 (ePBS, Last Call), 7928 (BALs, Last Call) + `eip-7928-bal_size_analysis_60m_2026_10.md`, 7773 (Glamsterdam meta, activation table), 8081 (Hegotá meta), 7805 (FOCIL), 7782 (6 s), 8198 (Quick Slots), 8411 (fast payload broadcast), 7886 (delayed execution, Stagnant), 8142 (Block-in-Blobs), 8025 (optional proofs), 7870 (hardware/bandwidth), 7623, 7976 (calldata floors), 7934 (RLP cap), 7935 (60M default), 8261 (gas limit schedule), 7607/7600 (Fusaka/Pectra meta), 7892, 8134/8135 (BPOs), 8070, 8136, 8159, 8189 and others.
- execution-apis `src/engine/` (main, 2026-11-18): `raw/slot-timeline/engine-api/` paris, cancun, osaka, amsterdam, bogota, common. Method versions, payload attributes, timeouts.
- builder-specs (main): `raw/slot-timeline/pbs/builder-specs-validator.md` (Bellatrix flow, 1 s tolerance, circuit breaker), `builder-specs-gloas-validator.md`, `builder-specs-gloas-builder.md`, `builder-specs-fulu-builder.md`.

### Repositories
- flashbots/mev-boost README and `docs/timing-games.md`: `raw/slot-timeline/pbs/` — default timeouts, built-in timing-games mode.
- ethereum/forkcast clone (`sources/_clones/ethereum_forkcast`, 2026-11-18): `src/data/upgrades.ts` (fork dates, statuses, projections), call artifacts (`public/artifacts/acd*/`); TLDRs copied to `raw/slot-timeline/calls/`.

### Forum posts (ethresear.ch, raw copies in `raw/slot-timeline/ethresearch/er_<id>.md`)
- 11127 Schwarz-Schilling et al., proposer boost (2021-10). Origin of boost.
- 13980 Monnot, Timing games in PoS (2022-12).
- 17612 Schwarz-Schilling & Neuder, Timing Games: Implications and Possible Mitigations (2023-12). Definitions, externalities, options.
- 20309 Wahrstätter, Proposer timing games and economies of scale (2024-08). 40% threshold timing, market-share effect.
- 20272 Wahrstätter, Attestations, block propagation, timing games (2024-08).
- 20020 Wahrstätter, Deep diving attestations (2024-07).
- 16333 Wahrstätter, The second-slot itch: reorgs (2023-08); 19783 Blobs, reorgs and MEV-Boost (2024-06).
- 19982 ProbeLab, Gossipsub message propagation latency (2024-07). 98% < 4 s.
- 21561 ProbeLab, Gossipsub network diameter estimate (2025-01). Diameter 7.
- 21096 samcm, Block arrivals, home stakers & bumping the blob count (2024-11).
- 21138 cortze & yiannisbot, Bandwidth availability, regional differences (2024-12). Not digested.
- 18567 Wahrstätter, On increasing the block gas limit (2024-02); 17346 Kiraly & Bago, Big block diffusion (2023-11). Not digested.
- 23018 Decipher, Post-Pectra effects: reorg rate, propagation, block size (2025-09).
- 22665 ProbeLab, Pectra data-driven analysis (2025-06). Not digested.
- 23016 Silva, Attestation timings in a 6-s slot (2025-09).
- 19782 Tsao, Proposing/validating timelines MEV-Boost vs ePBS (2024-06).
- 21877 Tsao, Delayed execution design tradeoffs (2025-03); 22687 Wahrstätter, Slot restructuring (2025-06); 22760 Elowsson, The Glamsterdam equation (2025-07); 23008 Wahrstätter, Payload chunking (2025-10); 21370 potuz, Faster block/blob propagation (2025-01). Saved, only partly digested.
- 25913, 26025, 26151 Kiraly, fast payload broadcast series (2026-09/10); 26236 Kiraly, Elastic Ethereum (2026-11). Saved; see Discord notes for the digest.
- 25338 Perez, slot-0 reorg cost / ePBS attestation deadline study (2026-07); 24528 Grundei, latency reduction and staking revenue (2026-03); 18257 relays and missed slots (2024-01). Saved, not digested.

### Papers
- Schwarz-Schilling, Saleh, Thiery, Pan, Shah, Monnot, "Time is Money: Strategic Timing Games in Proof-of-Stake Protocols", arXiv 2305.09032 (2023). Cited via er_17612/er_20309; not fetched.

### Blog posts and roadmaps
- EF blog (`raw/slot-timeline/blog/`): Glamsterdam testnet announcement (2026-09-28), Hoodi announcement (2026-10-16), Hoodi postponed (2026-10-22), EIP-8037/8038 (2026-11-06), Protocol Update 001 (2025-08-05, 45M), Fusaka mainnet announcement (2025-11-06, 60M), Protocol priorities (2026-02-18, 2026-09-07), Protocol update May 2026 (200M floor), Hegotá timeline (2025-12-22), Hegotá EIP tier list (2026-09-07).
- Strawmap, updated 2026-11-02: https://strawmap.org; PNG export of the Google Drawing saved as `raw/slot-timeline/strawmap-2026-11-02.png`.

### Call notes (forkcast TLDRs, `raw/slot-timeline/calls/`)
- ACDE #247 (2026-10-08), ACDC #189 (2026-10-15), ACDE #248 (2026-10-22), ACDT #102 (2026-10-26), ACDC #190 (2026-10-29), ACDC #191 (2026-11-12), ACDT #103 (2026-11-16). These are LLM-generated summaries in forkcast; full transcripts are in `sources/_clones/ethereum_forkcast/public/artifacts/<series>/<date>/transcript_corrected.vtt`.

### Discord
- Digest: `sources/notes/discord-el-networking-blobs-slots.md` (channels 8198-quick-slots, 8411-fast-payloads, shorter-slot-times, delayed-execution, p2p calls). Raw: `sources/discord/archive/`.

## 9. Not verified

- **Glamsterdam Hoodi status:** EIP-7773 still lists Hoodi activation 2026-10-26 17:42:48 UTC; the EF blog (2026-10-22) and ACDE #248 say it was postponed with no new date. The EIP table is stale. forkcast `projectedActivation: '2026-12-02'` is a planning assumption contradicted by ACDT #103 ("targeting January 2027").
- **Hegotá lists:** EIP-8081 lists EIP-8198 as CFI and does not list EIP-8411; ACDC #190 CFI'd 8411 and ACDC #191 moved 8198 to DFI. The meta EIP lags the calls.
- **EIP-8198 champion:** the EIP author list is Beekhuizen, Monnot, Busa, but at ACDC #191 Caspar Schwarz-Schilling acted as champion and proposed the DFI (confirmed in the transcript; see §4.10).
- **EIP-8025 sizes and req/resp:** EIP says `MAX_PROOF_SIZE` 400 KiB and defines `ExecutionProofsByRange/ByRoot/ExecutionProofStatus`; the consensus-specs feature says 4 MiB and "No EIP-8025-specific Req/Resp protocol is defined"; container names differ (`SignedExecutionProof` vs `SignedExecutionProofEnvelope`). Spec wins for implementers; record both.
- **FOCIL timing:** EIP-7805 text (8 s / 9 s / 11 s, pre-ePBS) vs Heze spec (`INCLUSION_LIST_DUE_BPS` 7500 on ePBS). Spec wins.
- **Gas-limit dates:** exact mainnet dates for 36M, 45M and 60M were not pinned to block numbers; sources only say 36M "currently" (EIP-7935, April 2025), 45M "post-Berlinterop" (blog 2025-08-05) and "today's 60M" (blog 2025-11-06).
- **Message sizes marked ≈** (attestation ~240 B, bid ~330 B + 48 B/blob, PTC message ~146 B, preferences ~172 B, column ≈ 2.1 KB per blob) are my arithmetic from container definitions, not measured; progressive-container encoding may change them by a few bytes.
- **Not collected (budget):** MEV-Boost relay share of block publication and bloXroute BDN measurements; proposer IP privacy studies; intercontinental RTT tables and home-bandwidth distributions beyond EIP-7870/ProbeLab; ethPandaOps gas-limit analysis posts (https://ethpandaops.io/posts/gaslimit-scaling/); full reading of er_18567, er_17346, er_21138, er_22687, er_22760, er_25338, er_26236; the "Time is Money" paper text.
- **Snappy ratios:** only the BAL analysis gives ratios (BAL 1.48x; component ratios 1.0-4.2x); no current measurement of whole-beacon-block snappy ratios was collected.
- **Forkcast TLDRs** are machine-generated summaries; numbers quoted from them (e.g. "3× propagation improvement", "up to 12s EL execution", audit counts) should be checked against transcripts before publication.

