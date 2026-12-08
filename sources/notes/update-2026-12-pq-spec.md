# Update note: the post-quantum consensus specifications, 26 November to 7 December 2026

## 1. Scope

What changed in the post-quantum (PQ) consensus specifications between the state the book was written from and
7 December 2026, so that chapter authors can update the book from this note alone. Researched on 2026-12-07 from git
clones read at two tags each (`upd-old`, `upd-new`), and from the EIPs repository. The book is NOT yet updated from
this note.

| Clone (`sources/_clones/`) | Branch | `upd-old` | `upd-new` | Commits between |
|---|---|---|---|---|
| `cs-pq` | `ethereum/consensus-specs` `pq` | `b73c695` (2026-11-26) | `67c1688` (2026-12-07) | 64 |
| `consensus-specs` | `master` | `a0d94fd` (2026-12-01) | `02c6914` (2026-12-05) | 8 |
| `cs-decoupled-consensus` | `decoupled-consensus` | | | 1 (`d36376e`, 2026-11-30) |
| `cs-pq-dc` | `pq-dc` | HEAD (unchanged since 2026-11-17) | same | 0 |
| `EIPs` | `ethereum/EIPs` `master` | `68db81b` (2026-11-26) | `b7d5b74` (2026-12-06) | 40 |

The new leanXMSS instance (one tree of height 32, 1,556-byte signatures, 100 Keccak permutations per verification)
is recorded in `sources/notes/update-2026-12-leanxmss.md` and is not repeated here; this note covers only how the
specifications use it.

Status of everything below: **Specified (draft)**. Nothing here is scheduled for a fork with a date. All
`*_FORK_EPOCH` values of Heze, PQ and EIP-8453 are `18446744073709551615` in `configs/mainnet.yaml`.

Line numbers refer to the files at `upd-new`; copies are under `sources/raw/update-2026-12/pq-spec/` (`pq/`,
`eip8453/`, `heze/`, `presets/`, `eips/`; the `heze/` copies were taken from `cs-pq` and are byte-identical to
`consensus-specs` master at `02c6914`). "bc" = `specs/_features/pq/beacon-chain.md`, "val" = `validator.md`,
"p2p" = `p2p-interface.md`, "fc" = `fork-choice.md` of the same folder.

## 2. Timeline

All commits in `cs-pq` unless marked; author and date from `git log`.

| Date | Commit | Event |
|---|---|---|
| 2026-11-21 | `4c29678` (before `upd-old`) | "Derive legacy XMSS public keys and VRF roots with `keccak256`" (was `sha256`). Already in the book's base, but Chapter 41 still says `sha256` (Section 6). |
| 2026-11-29 | `241e84f` (Mikhail Kalinin) | "Add EIP-8453 decoupled consensus on top of PQ": `specs/_features/eip8453/` (8 files, 7,082 lines) and `presets/*/eip8453.yaml`. |
| 2026-11-30 | `4619847` (Kalinin, #5896) | "Rebase attester and proposer incentives to PQ:EIP-8453". |
| 2026-11-30 | `cs-decoupled-consensus` `d36376e` (#5806) | "EIP-8453: update fast and slow lock rules". |
| 2026-11-30 | `f21ace4`, `db43ebc`, `a1949f7`, `c8608e5` (Justin Traglia) | Preregistration expiry simplified: `expiry_slot` -> `expiry_epoch`, `PREREGISTRATION_EXPIRY_SLOTS` (2^18 slots) -> `PREREGISTRATION_EXPIRY_EPOCHS` (2^13 epochs), expiry judged by the epoch of the latest payload. |
| 2026-11-30 | EIPs `93a956d` (#12774) | EIP-8526 "SSZ Keccak Merkleization" added. |
| 2026-12-01 | `0a57b5e` (#5910) | "Remove the EIP-8321 feature" (`specs/_features/eip8321/` deleted, 2,324 lines). |
| 2026-12-01 | `a0d94fd` (#5809), on master | "Add PQ registration requests (EIP-8483)": a feature `specs/_features/eip8483/` built on Heze. |
| 2026-12-01 | `66f143e` (ethDreamer, #5879) | `X_COMMITTEE_COUNTS`: devnet rotation of committee counts. |
| 2026-12-03 | `ea95e82` | "Add EIP numbers to fork comments": every `[New in PQ]` becomes `[New in PQ:EIP8530]`, `PQ:EIP8205` (preregistrations) or `PQ:EIPXXXX` (voluntary exit requests, EIP number not yet assigned). |
| 2026-12-03 | `36dccb5` | `syncnets` removed from `MetaData` and the ENR; `GetMetaData` v4. |
| 2026-12-03 | `d61d1d6` | Constants unused in PQ deprecated (sync committee, light client, BLS-to-execution domains). |
| 2026-12-03 | `ff45dcf`, `44e4553`, `0ee8a0e` | Legacy deposits consume churn; fork skips empty builder payments; first PQ block can build on a full pre-fork parent (PQ registration request lists kept in `ExecutionRequests`). |
| 2026-12-03 | `a545950`, `ce96e03` | Attestation votes are credited only to the validators that signed them; `IndexedAttestation` keeps a gap for its removed `signature`. |
| 2026-12-03 | `070cfc8` (#5924), on master | `MAX_BUILDER_PQ_REGISTRATION_REQUESTS_PER_PAYLOAD` 16 -> 1024. |
| 2026-12-03 | EIPs `e8e0f37`, `94433ac`, `edba685` | EIP-8483 "Post-Quantum Material Registration" merged as Draft, then updated; EIP-8530 "Post-Quantum Consensus Signatures" added. |
| 2026-12-04 | `9e6a7e4` | "Stop enforcing which XMSS leaf a message is signed at". |
| 2026-12-04 | `0e087ac` | "Move the XMSS leaf layout to the honest validator guide". |
| 2026-12-04 | `2f2bf71` | "Build EIP-8483 and PQ on top of Heze": chain Heze -> EIP-8483 -> PQ -> EIP-8453. |
| 2026-12-04 | `d84f726` (Toni Wahrstätter, #5916), on master | Gloas: "Require bids to match proposer preferences on selection". |
| 2026-12-05 | `3389435` (Jihoon Song, #5927), on master | "Remove EIP-7805 from Heze": FOCIL moves to `specs/_features/eip7805/`. |
| 2026-12-05 | `02c6914` (#5933), on master | "Move EIP-8483 to Heze": chain Heze (with EIP-8483) -> PQ -> EIP-8453. Merged into `pq` by `fe2a31b`. |
| 2026-12-05 | `60f3e77` | "Replace slot-based XMSS leaves with a leaf counter" (also in EIP-8453). |
| 2026-12-05 | `3105519` | "Reduce the payload timeliness committee to 128 members" (`PTC_SIZE_PQ`; also in EIP-8453). |
| 2026-12-07 | `67c1688` (Thomas Coratger, #5936) | "Update leanXMSS to py-lean-pq 0.22.0": `XMSS_SIGNATURE_SIZE` 2404 -> 1556 and the two SSZ bounds. |

## 3. What changed (old -> new)

### 3.1 Signatures and leaves on branch `pq`

**Verification no longer checks the leaf (`9e6a7e4`, 4 December).** Old: `xmss_verify(pubkey, leaf_index, message,
signature)`, with the verifier computing the leaf the message must use and `xmss_get_leaf_index(signature)` for bids.
New (bc 1101-1112):

```python
def xmss_sign(privkey: Bytes32, leaf_index: Uint64, message: Bytes32) -> XMSSSignature:   # unchanged, bc 1095
def xmss_verify(pubkey: XMSSPubkey, message: Bytes32, signature: XMSSSignature) -> bool:
    """Return True only if signature is a signature of message by pubkey at the leaf that signature carries."""
    return xmss.Verify(pubkey, message, signature)
```

`xmss_get_leaf_index` is removed. The aggregate statement loses its leaf (bc 1079-1084):

```python
@dataclass
class XMSSAggregateStatement:
    pubkeys: Sequence[XMSSPubkey]
    message: Bytes32
```

`stark_verify_aggregates` proves, for each statement and key, "a signature that `xmss_verify(pubkey,
statement.message, signature)` accepts" (bc 1152-1158). Consequence (our reading): one proof can cover signatures made
at different leaves; the signers of one aggregate no longer need a common leaf. The introduction now says (bc
170-174): "Each signature carries its leaf index, and verification accepts a signature at any leaf. An honest signer
picks its leaves so that it never reuses one."

Removed from bc: constants `XMSS_RESERVED_LEAVES` (2^15), `XMSS_ATTESTATION_LEAVES` (2^29), `XMSS_BUILDER_BID_LEAVES`
(2^30), `XMSS_LEAVES_PER_SLOT` (8), the table `LEAF_OFFSET_*` (`BEACON_PROPOSER` 0, `AGGREGATE_AND_PROOF` 1,
`PTC_ATTESTER` 2, `PROPOSER_PREFERENCES` 3, `EXECUTION_PAYLOAD_ENVELOPE` 4), functions
`compute_xmss_attestation_leaf_index`, `compute_xmss_leaf_index`, `is_builder_bid_leaf_index`, `xmss_get_leaf_index`.
The XMSS constants table now holds only `XMSS_SIGNATURE_SIZE = Uint64(1556)` (bc 431). Every verifier call site lost
its leaf: `verify_block_signature`, `verify_execution_payload_envelope_signature`,
`verify_execution_payload_bid_signature` (no bid-range check any more), `process_proposer_slashing`,
`is_valid_indexed_attestation`, `get_attestation_statements`, gossip validation of `beacon_block`,
`beacon_aggregate_and_proof`, `proposer_slashing`, `payload_attestation_message`, `proposer_preferences`,
`beacon_attestation_{subnet_id}`, and `on_payload_attestation_message` in fork choice. The note under the old
`process_proposer_slashing` ("Both headers are signed at the same leaf, which exposes that leaf") and the p2p notes
that a proposer must not sign two preferences for one slot "at the same leaf" are deleted.

**Leaf layout moved, then replaced by a counter (`0e087ac` 4 December, `60f3e77` 5 December).** `0e087ac` moved the
layout constants and helpers into the validator guide ("only used by signers") and changed the builder guide from
"must" to "should" sign bids in the bid range. One day later `60f3e77` deleted the layout altogether: "Each signing
function now takes the leaf to sign at instead of deriving it from the slot. The validator guide defines a simple
counter as an example of how a client could choose leaves, and leaves the details to clients, which must never sign
at the same leaf twice." New in val 128-153:

```python
@dataclass
class XMSSLeafCounter:
    next_leaf_index: Uint64

def get_next_xmss_leaf_index(counter: XMSSLeafCounter) -> Uint64:
    """Return the next unused leaf of an XMSS key and advance counter past it."""
    leaf_index = counter.next_leaf_index
    counter.next_leaf_index += 1
    return leaf_index
```

with the note: "This function is a minimal example of leaf management. Validator clients must make sure a leaf is
never used twice, even across restarts, crashes, concurrent signing requests, and migrations between clients."

Every signing helper gained a parameter `leaf_index: Uint64`: `get_signed_proposer_preferences` (val 348),
`get_block_signature` (594), `get_attestation_signature` (620), `get_aggregate_and_proof_signature` (796),
`get_payload_attestation_message_signature` (826), and in `builder.md` `get_execution_payload_bid_signature` (93,
already had it) and `get_execution_payload_envelope_signature` (116).

**What the validator guide says now** (val 834-844, "Protection best practices", `[Modified in PQ:EIP8530]`):

- MUST: "An XMSS key MUST NOT sign two different messages at the same leaf, because that exposes the leaf and lets
  others forge signatures at it."
- SHOULD: "A validator client SHOULD therefore sign each message at a new leaf, for example one from
  `get_next_xmss_leaf_index`, and record that the leaf is used before releasing the signature. Like the slashing
  protection database, this record must survive restarts and move with the key. It covers every message the key
  signs, including its preregistration, which is signed before the validator exists."
- Old text, removed: the client "keeps a local record of the signing root signed at each leaf, refuses to sign a
  different signing root at a recorded leaf"; reserved leaves "one of the first `XMSS_RESERVED_LEAVES` leaves"; "The
  signer MUST use each reserved leaf at most once, for example by allocating them in increasing order."
- Introduction (val 67-70): "Each signing function takes the leaf to sign at, `leaf_index`, which the validator
  chooses so that it never signs at the same leaf twice."
- Preregistration and voluntary exits: signed "at a new leaf" (was "at a reserved leaf"); the
  `ValidatorPreregistrationRequest`, `BuilderPreregistrationRequest` and `VoluntaryExitRequest` notes in bc now say
  the system contract verifies the binding "is signed by `pubkey`" (the words "at a reserved leaf" are gone).

**Builders** (`builder.md` 21-27): "A builder manages the leaves of its key as a validator does, see the honest
validator guide, so it signs each message at a new leaf." Removed: the bid leaf range, "Its signer MUST use each of
these leaves at most once", "A builder that runs out of bid leaves exits and joins again with a new key", and the
envelope note ("signed at the leaf of the slot of its beacon block ... a builder signs an envelope for at most one of
them").

**VRF tree for RANDAO: unchanged.** `VRF_TREE_DEPTH = Uint64(31)` (bc 439), `VRF_LEAF_DOMAIN = b"VRF_LEAF"`,
`VRFProof` of `VRF_TREE_DEPTH + 1` = 32 `Bytes32` (bc 280), `is_valid_vrf_proof`, `process_randao`, and the validator
functions `compute_vrf_secret`, `compute_vrf_node`, `compute_vrf_root`, `compute_vrf_proof` changed only in their
fork markers. The VRF tree is indexed by slot and is not an XMSS key; it is not affected by the leaf change.

**Size constants that depend on the signature size** (`67c1688`; p2p 73-75, `presets/mainnet/pq.yaml`):

| Constant | Old | New | Difference |
|---|---|---|---|
| `XMSS_SIGNATURE_SIZE` (bc 431) | 2404 | 1556 | -848 |
| `MAX_SIGNED_AGGREGATE_AND_PROOF_SIZE_PQ` (mainnet) | 1055231 | 1054383 | -848 |
| `MAX_SIGNED_AGGREGATE_AND_PROOF_SIZE_PQ` (minimal) | 1052158 | 1051310 | -848 |
| `MAX_SIGNED_EXECUTION_PAYLOAD_BID_SIZE_PQ` | 199240 | 198392 | -848 |
| `MAX_ATTESTER_SLASHING_SIZE_PQ` | 2621720 | 2621720 | unchanged (an attester slashing carries proofs, no XMSS signature) |
| `MAX_ATTESTER_SLASHING_SIZE_EIP8453` (`presets/mainnet/eip8453.yaml`) | (new feature) | 4194506 | - |
| `MAX_STARK_PROOF_SIZE` | 2^20 = 1,048,576 | unchanged | - |

Our arithmetic: 2404 - 1556 = 848, so each changed bound contains exactly one signature. The note under
`MAX_STARK_PROOF_SIZE` (bc 501-503) says the reference concatenation fits at most `MAX_STARK_PROOF_SIZE //
XMSS_SIGNATURE_SIZE` signatures: 1,048,576 // 2,404 = 436 before (2,404 × 436 = 1,048,144), 1,048,576 // 1,556 = 673
now (1,556 × 673 = 1,047,188; 1,556 × 674 = 1,048,744 > 1,048,576). The containers carrying an `XMSSSignature`
(`SignedBeaconBlock`, `SignedBeaconBlockHeader`, `SignedExecutionPayloadBid`, `SignedExecutionPayloadEnvelope`,
`SingleAttestation`, `PayloadAttestationMessage`, `SignedAggregateAndProof`, `SignedProposerPreferences`) are all 848
bytes smaller; their recomputed sizes are in the leanXMSS note, Section 5.

### 3.2 Other normative changes on branch `pq`, by file

**Fork markers.** Since `ea95e82` every change is tagged with its EIP: `PQ:EIP8530` (signatures, committees, PTC,
inclusion delay, sync committee removal), `PQ:EIP8205` (preregistrations), `PQ:EIPXXXX` (voluntary exits as execution
requests; "will get their own EIP"). The PQ spec is the specification of EIP-8530 plus EIP-8205 plus that unnumbered
exit EIP.

#### `beacon-chain.md`

- **Base fork.** "This specification is built upon [Heze]" (bc 237); was "built upon EIP-8483, which is built upon
  Gloas". Consequence of Heze (EIP-8015): `eth1_data` and `deposits` leave `BeaconBlockBody` (`ACTIVE_FIELDS` gaps
  `(7, 8, 9, 11)` -> `(1, 6, 7, 8, 9, 11)`); `eth1_data`, `eth1_data_votes`, `eth1_deposit_index`,
  `deposit_requests_start_index` leave `BeaconState` (gaps `(22, 23, 46, 47)` -> `(8, 9, 10, 22, 23, 28, 46, 47)`);
  `process_eth1_data`, `process_eth1_data_reset` and the `assert len(body.deposits) == 0` check are gone. Consequence
  of Heze (EIP-8365): `apply_pending_deposit` returns without creating a validator whose withdrawal credentials start
  with `BLS_WITHDRAWAL_PREFIX` (bc 1984-1987).
- **PTC.** New preset `PTC_SIZE_PQ = Uint64(2**7)` (= 128) (bc 483); `PayloadTimelinessCommittee` is `Vector[...,
  PTC_SIZE_PQ]` (bc 260-267); `compute_ptc` selects `size=PTC_SIZE_PQ` (bc 1169-1190). Was Gloas `PTC_SIZE = 512`.
  Minimal preset: 8.
- **Committees.** New config `X_COMMITTEE_COUNTS: tuple[Uint64, ...]`, default `()` (bc 539), with a new section
  "Experimental committee rotation" (bc 559-655). A non-empty list makes `get_committee_count_per_slot` return
  `X_COMMITTEE_COUNTS[(epoch // 8) % len(X_COMMITTEE_COUNTS)]` (bc 1572-1580), each entry held for 8 epochs, then
  wrapping. Example from the spec: 65,536 validators and `[16, 8, 4, 2, 1]` give 16 × 128, 8 × 256, 4 × 512, 2 × 1,024
  and 1 × 2,048 validators per committee in epochs 0-7, 8-15, 16-23, 24-31, 32-39. Only for a "fresh
  PQ-from-genesis devnet with immutable configuration" (`PQ_FORK_EPOCH == GENESIS_EPOCH`); entries distinct powers of
  two, each at most `max(1, min(X_MAX_COMMITTEE_COUNT_PER_SLOT, N // SLOTS_PER_EPOCH // TARGET_COMMITTEE_SIZE))`; the
  committee-size limit is "an experimental eligibility limit (2,048 for the mainnet preset)". "No new gossip topics,
  stagger rules or inclusion delays are introduced." Purpose (commit message): "compare proving, aggregate traffic,
  validation and merging costs across committee sizes" on one devnet. Unchanged: `X_MAX_COMMITTEE_COUNT_PER_SLOT =
  16`, `MAX_COMMITTEES_PER_SLOT_PQ = 16`.
- **Unchanged parameters** (checked in the diff): `AGGREGATORS_PER_COMMITTEE = 4` (bc 423),
  `MIN_ATTESTATION_INCLUSION_DELAY_PQ = 2` (bc 491), `MAX_ATTESTATIONS_PQ = 16`, `MAX_STARK_PROOF_SIZE = 2**20`,
  `UNREGISTERED_VALIDATOR_WITHDRAWABILITY_DELAY = Epoch(2**14)` (bc 663), `XMSS_DEPOSIT_PREFIX = Bytes16()`, request
  types `0x07` (validator preregistration), `0x08` (builder preregistration), `0x09` (voluntary exit),
  `MAX_VALIDATOR_PREREGISTRATION_REQUESTS_PER_PAYLOAD = 64`, `MAX_BUILDER_PREREGISTRATION_REQUESTS_PER_PAYLOAD = 4`,
  `MAX_VOLUNTARY_EXIT_REQUESTS_PER_PAYLOAD = 16`, `PREREGISTRATIONS_LIMIT = 2**19`.
- **`XMSSSignature` description**: "A leanXMSS signature: the leaf index, the randomizer, the chain values, then the
  authentication path" (was "the leaf index followed by one signature per layer").
- **`IndexedAttestation`** (`ce96e03`): `ACTIVE_FIELDS = active_fields(width=4, gaps=(2,))` (was `width=3`), so
  `proof` no longer takes the generalized index of the removed `signature`.
- **`ExecutionRequests`** (`0ee8a0e`): keeps `validator_pq_registrations: ValidatorPQRegistrationRequests` and
  `builder_pq_registrations: BuilderPQRegistrationRequests` (`ACTIVE_FIELDS = active_fields(width=10)`, no gaps; was
  gaps `(5, 6)`). Note: "The PQ registration request lists are kept but no longer processed. They let the first PQ
  block carry the requests of a full parent from before the fork, and are empty for every later parent, since the
  execution layer no longer produces them." `apply_parent_execution_payload` asserts their limits again and does not
  process them; `get_execution_requests_list` encodes them again under `VALIDATOR_PQ_REGISTRATION_REQUEST_TYPE` and
  `BUILDER_PQ_REGISTRATION_REQUEST_TYPE`.
- **`process_parent_execution_payload`** (bc 2975-2995): if the parent bid is from before `PQ_FORK_EPOCH`, the
  preregistration and voluntary exit lists must be empty and the root is computed by the new
  `compute_pre_fork_execution_requests_root` (bc 1322), which re-serializes the lists into `heze.ExecutionRequests`.
- **Preregistrations** (`f21ace4`, `db43ebc`, `a1949f7`, `c8608e5`): `ValidatorPreregistration` and
  `BuilderPreregistration` field `expiry_slot: Slot` -> `expiry_epoch: Epoch`; preset `PREREGISTRATION_EXPIRY_SLOTS =
  Slot(2**18)` (262,144 slots) -> `PREREGISTRATION_EXPIRY_EPOCHS = Epoch(2**13)` (8,192 epochs, bc 522; minimal 8).
  Our arithmetic: 8,192 × 32 = 262,144 slots, the same span (about 36.4 days). Removed:
  `is_active_validator_preregistration`, `is_active_builder_preregistration`, `get_validator_preregistration_index`,
  `get_active_validator_preregistration`, `get_builder_preregistration_index`, `get_active_builder_preregistration`,
  in-place replacement of expired records. New: `get_validator_preregistration`, `get_builder_preregistration` (any
  stored record counts). `process_*_preregistration_request` checks, in order, `len(...) >=
  PREREGISTRATIONS_LIMIT`, already preregistered, already a validator (builder), pending deposit (validators only), and
  appends with `expiry_epoch = get_current_epoch(state) + PREREGISTRATION_EXPIRY_EPOCHS`.
  `process_preregistration_expiry` (bc 1945) keeps a record while `compute_epoch_at_slot(
  state.latest_execution_payload_bid.slot) < expiry_epoch`. Guides: renew "after the binding's `expiry_epoch`".
- **Deposits** (`ff45dcf`): `process_pending_deposits` (bc 2024) no longer lets legacy deposits skip churn
  (`if is_validator_withdrawn or is_legacy_pubkey(deposit.pubkey)` -> `if is_validator_withdrawn`). New note:
  "Exempting legacy deposits from churn would let anyone make a regular deposit for the XMSS public key derived from a
  BLS public key, then top up that active validator with legacy deposits without consuming churn."
- **Comments removed** (`ebeb86a`) and docstrings added (`cc39fd2`): no normative effect.

#### `fork-choice.md`

- **PTC store and thresholds** (`3105519`): `on_block` and the new `Modified get_forkchoice_store` allocate `[None] *
  PTC_SIZE_PQ` votes (fc 71-73, 219-221). New `Modified payload_timeliness` and `Modified payload_data_availability`
  (fc 234-280): `threshold = len(store.payload_timeliness_vote[root]) // 2` (resp. data availability), and a payload is
  timely if `sum(vote == timely ...) > threshold`. Was the Gloas constants `PAYLOAD_TIMELY_THRESHOLD =
  DATA_AVAILABILITY_TIMELY_THRESHOLD = PTC_SIZE // 2` (= 256). Now 128 // 2 = 64, so more than 64 of 128 votes; "A
  block from before the upgrade thus keeps the threshold of its larger committee" (256 of 512).
- **`on_attestation`** (`a545950`, fc 100-130): parameter `is_from_block: bool = False` replaced by `block_root: Root |
  None = None` (the root of the including block). If given, `get_shuffling_dependent_root(store, block_root,
  target.epoch)` must equal `get_shuffling_dependent_root(store, target.root, target.epoch)`, otherwise the
  attestation is rejected. Note: otherwise "its votes would go to the target's committee members, who did not sign
  it".
- `on_payload_attestation_message` verifies without a leaf; `get_aggregate_due_ms`, `get_aggregation_cutoff_ms`
  unchanged except markers.

#### `p2p-interface.md`

- **SSZ bounds**: see Section 3.1 (p2p 73-75).
- **`compute_fork_version`**: `EIP8483_FORK_EPOCH`/`VERSION` -> `HEZE_FORK_EPOCH`/`VERSION`.
- **`verify_block_body_operation_limits`**: the "[REJECT] The block contains no deposits" check is gone (the field
  no longer exists, Heze EIP-8015).
- **`verify_execution_requests_limits`**: [REJECT] checks for `validator_pq_registrations` and
  `builder_pq_registrations` against `MAX_VALIDATOR_PQ_REGISTRATION_REQUESTS_PER_PAYLOAD` and
  `MAX_BUILDER_PQ_REGISTRATION_REQUESTS_PER_PAYLOAD` are back (both 1024 in Heze).
- **`MetaData`** (`36dccb5`, p2p 251-263): `(seq_number: Uint64, attnets: Attnets, custody_group_count: Uint64)`,
  `syncnets` removed. New **`GetMetaData` v4**, protocol ID `/eth2/beacon_chain/req/metadata/4/` (p2p 990-1008),
  no request content, response `MetaData`. ENR: "nodes no longer include the `syncnets` field in their ENR after
  `PQ_FORK_EPOCH`" (p2p 1018). `SYNC_COMMITTEE_SUBNET_COUNT` and `Syncnets` deprecated. `Attnets` keeps its 64 bits
  (only the bits of the 16 PQ subnets are used; unchanged).
- **Attestation gossip** (`a545950`): `beacon_attestation_{subnet_id}` and `beacon_aggregate_and_proof` now use
  `state = store.block_states[block_root]` (the state of the block voted for, p2p 454, 930) instead of
  `store.block_states[get_head(store).root]`, advanced by `process_slots` to the attestation epoch if
  `get_current_epoch(state) + MIN_SEED_LOOKAHEAD < attestation_epoch`. In `beacon_attestation_{subnet_id}` the
  committee-index and subnet checks move after the target checks so that they use this state.
- **Topics**: unchanged list (`bls_to_execution_change`, `voluntary_exit`, sync committee and light client topics
  removed; others carry `XMSSSignature`); `ATTESTATION_SUBNET_COUNT_PQ = 16` unchanged. The topics section marker now
  reads `PQ:EIP8530:EIPXXXX` (`e9332b9`).

#### `validator.md`

- Leaf counter and signing parameters: Section 3.1.
- Time parameters unchanged: `AGGREGATION_CUTOFF_BPS = 4000` (40 %), `AGGREGATE_DUE_BPS_PQ = 6000` (60 %),
  `AGGREGATOR_DELAY_BPS = 500` (5 %) (val 93-95). Aggregation selection by aggregation committee, staggered
  broadcast, `get_aggregate_stark`: unchanged.
- New section "Parent execution requests" (val 461-468, `0ee8a0e`): when building on a full pre-fork parent the
  proposer converts the Heze `ExecutionRequests` to the PQ type, leaving the preregistration and voluntary exit lists
  empty.
- `get_execution_requests` parses the PQ registration request types again.

#### `builder.md`

Leaves: Section 3.1. Preregistration: "at a new leaf", `expiry_epoch`. Text "active builder preregistration" -> "a
builder preregistration".

#### `fork.md`

- Pre-state type `eip8483.BeaconState` -> `heze.BeaconState` in `upgrade_to_pq` (fork.md 349) and all helpers;
  registrations are "[Heze] PQ registrations" (fork.md 8-10).
- `upgrade_to_pq` no longer copies `eth1_data`, `eth1_data_votes`, `eth1_deposit_index`,
  `deposit_requests_start_index` (they are not in Heze).
- **PTC window** (`3105519`): `ptc_window=PayloadTimelinessCommitteeWindow(data=[PayloadTimelinessCommittee(
  data=ptc[:PTC_SIZE_PQ]) for ptc in pre.ptc_window])` (fork.md 411-413): "Each committee in the PTC window keeps only
  its first `PTC_SIZE_PQ` members, which are the members that `compute_ptc` selects for the smaller committee"
  (fork.md 74-77), "so assigned duties do not change" (commit message).
- `compute_builder_pending_withdrawals` and `compute_builder_pending_payments` skip payments with `amount == 0`
  before reading the builder (`44e4553`: the upgrade failed for a state without builders).
- Unchanged rules: registered validators take `pq_data[:32]` as XMSS key and `pq_data[32:]` as VRF root and keep
  their exit dates; unregistered validators get `compute_legacy_xmss_pubkey` = `keccak256(pubkey +
  LEGACY_XMSS_PUBKEY_DOMAIN)` and `compute_legacy_vrf_root` = `keccak256(pubkey + LEGACY_VRF_ROOT_DOMAIN)`,
  `exit_epoch = min(exit_epoch, fork epoch)` and, unless slashed, `withdrawable_epoch = min(withdrawable_epoch, fork
  epoch + UNREGISTERED_VALIDATOR_WITHDRAWABILITY_DELAY)` (fork.md 144-190); unregistered builders are exited and
  immediately withdrawable, their pending payments settled if they reached the quorum, dropped otherwise. The TODO on
  registrations that steal new deposits remains (fork.md 79-86), now naming "the PQ registration system contracts".

### 3.3 EIP-8453 (decoupled consensus) on branch `pq`

Paths below are under `specs/_features/eip8453/` at `upd-new` (copies in `raw/.../eip8453/`). Added by `241e84f`
(29 November, Mikhail Kalinin), incentives rewritten by `4619847` (30 November), leaves and PTC changed by `60f3e77`
and `3105519`, signature size inherited from PQ. The comparison with `pq-dc` and `decoupled-consensus` was made by
extracting all three versions and diffing them (scratch copies; the important rows were rechecked in the files).

**Placement and fork order.** "EIP-8453 introduces decoupled consensus on top of [PQ]" (beacon-chain.md 146); "EIP8453
activates decoupled consensus on a PQ chain. Validators and builders retain their PQ registrations, keys, balances and
pending execution requests" (fork.md 18-19). `EIP8453_FORK_VERSION = 0xe1000000`, `EIP8453_FORK_EPOCH` TBD
(fork.md 27-28; `configs/mainnet.yaml`). `upgrade_to_eip8453(pre: pq.BeaconState)` (fork.md 86). `compute_fork_version`
in its p2p file checks EIP8453, PQ, HEZE, GLOAS in that order (p2p 104-132). Fork chain at `upd-new`: Gloas -> Heze
(contains EIP-8483 since `02c6914`) -> PQ -> EIP-8453. (Commit `2f2bf71` of 4 December still had EIP-8483 as a
separate step between Heze and PQ; the merge `fe2a31b` of master's `02c6914` folded it into Heze.) Not settled by the
text: whether PQ and EIP-8453 would activate at the same epoch.

**Files.**

| File | Lines | Covers |
|---|---|---|
| `beacon-chain.md` | 2,577 | introduction (144-229, with three TODOs), types, constants, presets, containers, ticket sampling, FG rewards and penalties, state transition, head-vote processing, heights and dynasties |
| `fork-choice.md` | 292 | AC/FG interface: `get_ac_frame` (FG source), `get_ac_proposal`, `get_ac_vote_head`, `get_confirmed_node`, `get_head` |
| `fork-choice/available-chain.md` | 1,102 | Goldilocks AC: `ACLock`, ticket-weighted tallies, view-merge, confirmation, fast and slow locks, `unlock`, head-vote opening and signature checks |
| `fork-choice/finality-gadget.md` | 162 | `FGFrame`, viability, `update_finality` |
| `fork-choice/local-store.md` | 684 | time parameters, `Store`, `upgrade_store_to_eip8453`, `on_tick`, `on_block`, `on_head_vote_message` |
| `fork.md` | 198 | upgrade |
| `p2p-interface.md` | 1,181 | gossip and req/resp |
| `validator.md` | 727 | honest validator |

No light-client file (the `decoupled-consensus` branch has `light-client/sync-protocol.md`).

**State transition at the fork** (fork.md 86-198): removes `previous_epoch_participation`,
`current_epoch_participation`, `justification_bits`, `previous_justified_checkpoint`, `current_justified_checkpoint`
and the Casper FFG `finalized_checkpoint`; adds `previous_target_checkpoint`, `target_checkpoint` (height 1),
`justified_checkpoint` and `finalized_checkpoint` as `HeightCheckpoint(0, pre.finalized_checkpoint.root)`,
`previous_target_slot`, `target_slot`, `finalized_slot`, `target_participation`, `progress_participation`,
`pending_finality`, `head_vote_participation`, `dynasty` (0), `dynasty_start_slot`, `previous_dynasty_start_slot`,
`ac_snapshots`, `reward_history`, `rewarded_flags`; re-initialises `aggregation_committee_window`. At the fork slot the
PQ gossip topics stop being served (messages IGNOREd, senders not penalised) (fork.md 36-55). Participation in the last
pre-fork epoch is not rewarded (fork.md 63-67).

**How it works now (beacon-chain.md 148-229).** The finality gadget (FG) replaces Casper FFG and finalizes by
*heights*: "the block that opens a height is its target"; an attestation is a target vote or a timeout, with an
optional finality pair; a quorum of target votes justifies the target and opens the next height; target votes plus
timeouts open the next height `TIMEOUT_DELAY_SLOTS` after the target; "A target quorum justifies only if the previous
height is not justified or is already finalized." The available chain (AC) follows the head with head votes: "AC draws
fresh balance-proportional tickets every slot from two frozen balance snapshots. Each new dynasty switches
`HEAD_VOTE_SEATS_PER_DYNASTY` seat indices to the newer snapshot. A block declares the previous slot's votes that its
proposer holds, with one support bit per declaration." A validator learns from its per-slot VRF secret (the same VRF
tree as RANDAO, checked by `is_valid_vrf_proof`) how many tickets it holds and, with at least one, casts one vote
weighted by its tickets (validator.md 144-148; `get_head_vote_weight` 1620-1649). Dynasties advance when a block of
the current dynasty is finalized (2496-2545). FG attesters sit on committee `validator_index %
ATTESTATION_COMMITTEES_PER_ROUND` (fixed; 1454-1489), committees spread over the 8 slots of a round and move "by at
most one slot from round to round" (862-890).

**Presets** (`presets/mainnet/eip8453.yaml`; beacon-chain.md 447-544):

| Preset | Mainnet | Minimal |
|---|---|---|
| `PENDING_FINALITY_WINDOW` | 2 | |
| `DEEP_FG_SOURCE_SLOTS` | 1,024 ("experimental") | |
| `SLOTS_PER_ROUND` | 8 | 4 |
| `ATTESTATION_COMMITTEES_PER_ROUND` | 2,048 (256 per slot) | 8 |
| `MAX_VALIDATORS_PER_AGGREGATE` | 131,072 | |
| `HEAD_VOTE_COMMITTEE_SIZE` | 512 ("The committee size is an expectation, not a bound", 487) | 16 |
| `HEAD_VOTE_SEATS_PER_DYNASTY` | 1 | |
| `HEAD_VOTE_FAST_LOCK_THRESHOLD` | 327 | 11 |
| `HEAD_VOTE_UNLOCK_THRESHOLD` | 277 | 9 |
| `HEAD_VOTE_PAYMENT_TARGET` | 256 | 8 |
| `ROUND_REWARD_FACTOR` | 16 | |
| `MIN_ROUNDS_TO_INACTIVITY_LEAK` | 16 | |
| `EJECTION_INACTIVITY_SCORE` | 65,536 | |
| `MAX_HEAD_VOTES` | 8 | |
| `MAX_ATTESTER_SLASHING_SIZE_EIP8453` | 4,194,506 B | |

On the thresholds (beacon-chain.md 489-495): "The fast-lock threshold is sized against the upper tail of the total
ticket count to make disjoint fast quorums unlikely ... The mainnet lock thresholds use a 10× seed-grinding buffer in
their per-slot risk budget; they do not imply deterministic quorum intersection. Under a Poisson model, two thirds of
stake voting reaches the mainnet fast-lock threshold in about 79% of slots."

**Constants** (beacon-chain.md 400-445): flag indices `PROGRESS` 0, `FINALITY` 1, `TIMEOUT_REWARD` 2, `ACTIVITY` 3;
weights `HEAD_VOTE_WEIGHT` 4, `FG_ATTESTER_WEIGHT` 24, `FG_PROPOSER_WEIGHT` 3 (4 + 4 + 2 × (24 + 3) = 62 of 64);
domains `DOMAIN_HEAD_VOTE` 0x12000000, `DOMAIN_HEAD_VOTE_COMMITTEE` 0x13000000, `DOMAIN_FINALITY_ATTESTER`
0x14000000; `TIMEOUT_DELAY_SLOTS = SLOTS_PER_ROUND`; `FG_REWARD_WINDOW = 16`. Fork choice (available-chain.md 84-89):
`SLOW_LOCK_WINDOW = Slot(2**5)` (32) "Slow-confirmation window and max lock duration", `FAST_LOCK_EXTENSION =
Slot(2)`.

**Timing** (config, local-store.md 66-72): `HEAD_VOTE_DUE_BPS` 2500 (3 s), `SUPPORT_CUTOFF_BPS` 5000 (6 s),
`VIEW_FREEZE_BPS` 7500 (9 s) of a 12 s slot.

**Containers** (beacon-chain.md): `HeadVoteData(slot, beacon_block_root, payload_status)` (806-813);
`HeadVoteMessage(validator_index, data, signature: XMSSSignature, proof: VRFProof)` (828-836; the `proof` is new
against `pq-dc`); `HeadVoteCredential(validator_index, proof: VRFProof)` (798-804); `HeadVote(credentials, data)`, no
signature (815-826); `HeadVoteDeclaration(validator_index, beacon_block_root, payload_status)`, 41 bytes (548-560);
`AttestationData(target: HeightCheckpoint, timeout: Boolean, finality: HeightCheckpoint)` (585-606);
`SingleAttestation(committee_index, attester_index, data, signature: XMSSSignature, round)` (743-753);
`Attestation(aggregation_bits, data, committee_bits, round, epoch)` with a gap for the removed signature (564-583);
`IndexedAttestation` with `epoch`, `round`, `proof` (724-741); `BeaconBlockBody` adds `head_votes`,
`head_vote_support_bits`, `head_vote_declarations` and keeps `proof` (608-628). Limits: credentials per block ≤ 1,024,
declarations ≤ 4 × 512. Our arithmetic with 1,556-byte signatures and a 1,024-byte `VRFProof`: `HeadVoteMessage` = 8 +
41 + 1,556 + 1,024 = 2,629 B; `SingleAttestation` = 8 + 8 + 81 + 1,556 + 8 = 1,661 B.

**Signatures and leaves.** As in PQ: signing helpers take `leaf_index` (`get_head_vote_signature(state, data,
privkey, leaf_index)`, validator.md 342-350; `get_attestation_signature(..., privkey, leaf_index)`, 508-526);
"Protection best practices" identical to PQ (validator.md 716-727); statements without leaf
(`XMSSAggregateStatement(pubkeys=pubkeys, message=signing_root)`, beacon-chain.md 1049; `get_head_vote_statement`,
1417-1427). `60f3e77`: "drops the round tracking from its finality signing record since leaves no longer depend on
the round". The `pq-dc` leaves (attestation at `XMSS_RESERVED_LEAVES + round`, head vote at `LEAF_OFFSET_HEAD_VOTE =
5`) are gone; `round` remains a field.

**PTC and aggregators.** `PTC_SIZE_PQ` = 128 also here (`3105519` changed `fork-choice/local-store.md`); modified
`compute_ptc` samples by balance from all active validators (beacon-chain.md 943-964); PTC votes reach fork choice only
from the wire. FG aggregators are the aggregation committee, 4 per committee (modified `compute_aggregation_committee`,
892-921). "*TODO*: Specify aggregator selection for head votes" (229). Other TODOs: how head-vote signatures are
proven (for now the block `proof` covers them after the attestation statements), and how `AttestationProof` fits
multi-slot aggregates (for now one round, per committee) (222-227).

**Gossip and req/resp** (p2p): topics `beacon_block`, `attester_slashing`, `head_vote` (`HeadVoteMessage`, global),
`attestation_{subnet_id}` (`SingleAttestation`, 16 subnets, subnet = `committee_index % ATTESTATION_SUBNET_COUNT_PQ`);
`beacon_aggregate_and_proof` and `beacon_attestation_{subnet_id}` deprecated; `head_vote_aggregate` and
`attestation_aggregate` still TODO (574-596). No per-topic size bound other than `MAX_ATTESTER_SLASHING_SIZE_EIP8453`.
`head_vote` validation (469-572): REJECT pre-fork slot; IGNORE unless current or previous slot; IGNORE unseen block,
REJECT invalid block or block later than the vote; IGNORE non-descendant of finalized; payload-status checks; IGNORE
beyond two distinct data roots per (slot, pubkey) "so one equivocation can propagate"; REJECT invalid VRF opening;
IGNORE if the key holds no ticket in the local current or previous dynasty; REJECT bad XMSS signature.
`attestation_{subnet_id}` (943-1070): one per (round, validator), `round` must equal the committee slot's round,
signature under `DOMAIN_FINALITY_ATTESTER`. Req/resp: `Status` v3 (`/eth2/beacon_chain/req/status/3/`) with
`finalized_slot` instead of `finalized_epoch` (1076-1112); `BeaconBlocksByRange` v2, `ByRoot` v2, `ByHead` v1 gain
`eip8453.SignedBeaconBlock`.

**Incentives (`4619847`).** Removed: round-end Altair-style flags `PROGRESS_WEIGHT` 40, `FINALITY_WEIGHT` 14,
`PARTICIPATION_FLAG_WEIGHTS_PQ`, `round_participation`, `process_round`, "there are no penalties", and "does not yet
specify rewards for head votes". Added: `process_head_vote_rewards` (2352-2403; previous-slot votes only, `reward =
total_base × HEAD_VOTE_WEIGHT / (WEIGHT_DENOMINATOR × SLOTS_PER_ROUND × 512)` per ticket, nothing for conflicting
votes, proposer paid per included ticket); per-slot FG settlement (`settle_fg_slot`, `open_fg_duties`, 1903-1981);
`get_fg_rewards` (1721-1753) with decay to zero after `FG_REWARD_WINDOW` = 16 slots; "At the end of the first
inclusion slot, the attester and the proposer assigned to that slot each pay a fixed penalty per duty. A prompt
target vote or finality pair pays each party twice its penalty, so a missed duty costs as much as a prompt one earns";
inactivity score updated "once per assigned height vote, when its 16-slot window ends"; voting weight falls with the
square of the score. Builder payments settle when `HEAD_VOTE_PAYMENT_TARGET` = 256 distinct head voters are credited
(1264-1272, 2068-2094).

**Lock rules.** On `decoupled-consensus`, `d36376e` (30 November, `fork-choice.md` only):

| | Before | After |
|---|---|---|
| Storage | `locks: dict[Uint64 deadline, node]`, only the deeper lock kept | `set[ACLock(node, slot, fast, expiry_slot)]`, fast and slow locks recorded separately |
| Expiry | `deadline = time(slot + SLOW_LOCK_WINDOW + 1) + head_vote_due` | at the start of `expiry_slot + 1`; slow: `slot + SLOW_LOCK_WINDOW`; fast: `compute_fast_lock_expiry` = `min(slot + W, max(slot + 2, max(live fast expiries of earlier slots) + FAST_LOCK_EXTENSION))` |
| New constant | - | `FAST_LOCK_EXTENSION = 2` |
| After a confirmation veto | no lock | locks on compatible ancestors still added (`get_viable_ancestor`) |
| Unlock | equivocators not counted; all locks move | equivocators count as opposition; only locks with `lock.slot < slot` move; fallback the finalized node |
| `on_tick` | sets time after duties | sets time first |

That branch keeps `SLOW_LOCK_WINDOW = 2**2` and the "half of all committee seats" tests. The `pq` copy had the new
structure already at `241e84f` (29 November, one day before `d36376e` merged), with differences: `SLOW_LOCK_WINDOW` =
32; fast lock when non-equivocating ticket support ≥ 327 (available-chain.md 826-855); unlock when opposing ticket
weight ≥ 277 (1057); `compute_fast_lock_expiry` = `min(slot + W, max(live fast expiries) + 2)` without the `slot + 2`
floor (569-573); viable-ancestor fallback is the finalized node (501-515); the FG source is `get_ac_frame`
(fork-choice.md 22-66): the deepest viable live fast lock with vote slot ≥ current slot − 2, else an ancestor of the
highest lock received at least `DEEP_FG_SOURCE_SLOTS` ago. `pq-dc` HEAD still has the pre-`d36376e` rules
(`SLOW_LOCK_WINDOW` 4, single deepest lock).

**Differences between the three homes of decoupled consensus.**

| Item | `decoupled-consensus` (`upd-new`; book Ch. 31) | `pq-dc` (17 Nov) | `pq` `eip8453` (7 Dec) |
|---|---|---|---|
| Signatures | BLS | XMSS 2,404 B | XMSS 1,556 B |
| Base / fork | on Heze, `0xe8453000` | folded into the PQ fork (`upgrade_to_pq(pre: eip8483...)`, `0xe0000000`) | separate fork after PQ, `0xe1000000` |
| Head-vote selection | sampled committee, 1,024 seats | `compute_head_vote_committee`, 1,024 seats by balance | private per-slot ticket lottery from frozen snapshots and dynasties, 512 expected tickets |
| `HeadVoteMessage` | BLS signature | XMSS signature | XMSS signature + `proof: VRFProof` |
| View-merge | support bitlists | `head_vote_support` bitlists | `head_vote_declarations` + `head_vote_support_bits` |
| Lock tests | half of committee seats | half of committee seats | 327 (fast) / 277 (unlock) tickets |
| `SLOW_LOCK_WINDOW` | 4 | 4 (old rules) | 32 |
| `PENDING_FINALITY_WINDOW` | 4 | 4 | 2 |
| Rewards | 40/14 flags, no penalties | 40/14, no penalties | head-vote 4, FG 24/3, fixed penalties, 16-slot decay |
| Leaves | - | attestation `XMSS_RESERVED_LEAVES + round`, head vote offset 5 | none (counter) |
| FG committees | 2,048 | active validators split evenly, order rotated by epoch | index mod 2,048, swap schedule |
| Aggregation committees | - | removed | kept for FG aggregators (4) |
| `head_vote` gossip | not compared | first valid for the slot, current slot only, REJECT non-member | current or previous slot, 2 roots per key, IGNORE without a ticket |
| Builder payments | committee-bit quorum | committee-bit quorum | 256 distinct voters |
| Subnets for FG attestations | 64 (`ATTESTATION_SUBNET_COUNT`) | 16 | 16 |
| `MAX_ATTESTER_SLASHING_SIZE_EIP8453` | 2,097,538 | 4,194,506 (as `..._PQ`) | 4,194,506 |
| Body also keeps | `voluntary_exits`, `sync_aggregate`, `payload_attestations`, `legacy_attester_slashings` | - | - |

Shared by all three: timing 25/50/75 %, rounds of 8 slots and 2,048 committees, the three-field `AttestationData`,
`TIMEOUT_DELAY_SLOTS`, topic names, `Status` v3, aggregate topics still TODO.

### 3.4 Heze on `master` (`consensus-specs` `upd-new` `02c6914`)

**Content.** `specs/heze/beacon-chain.md` 54-67 ("HBC" below): "Heze is a consensus-layer upgrade containing a number
of features. Including: EIP-8015 (Remove `deposit` and `eth1data` fields), EIP-8365 (Disallow new `0x00`
validators), EIP-8483 (Post-Quantum Material Registration)", the last pinned to EIPs commit `edba685`; "These EIPs are
in draft and may change or be removed." Heze now defines no gossip topic of its own; its p2p file changes
`verify_execution_requests_limits` (98-130) and adds a fork-context table for `ExecutionPayloadEnvelopesByRange` /
`ByRoot` v1 (199-216).

**EIP-8483 in Heze** (moved from `specs/_features/eip8483/` by `02c6914`; the processing functions are identical to
the feature text at `a0d94fd`):

- Request types (HBC 113-114): `VALIDATOR_PQ_REGISTRATION_REQUEST_TYPE = Bytes1("0x05")`,
  `BUILDER_PQ_REGISTRATION_REQUEST_TYPE = Bytes1("0x06")`.
- Presets (HBC 122-123, `presets/mainnet/heze.yaml`): `MAX_VALIDATOR_PQ_REGISTRATION_REQUESTS_PER_PAYLOAD = 2**10`
  (1,024), `MAX_BUILDER_PQ_REGISTRATION_REQUESTS_PER_PAYLOAD = 2**10` (1,024; was 16 until `070cfc8`, "The EIP-8483
  system contract dequeues up to 1024 builder PQ registration requests per block").
- Containers (HBC 129-174): `ValidatorPQRegistrationRequest(source_address: ExecutionAddress, validator_pubkey:
  BLSPubkey, pq_data: Bytes64)` (132 bytes; 64 bytes are "enough for a new public key and a RANDAO commitment");
  `ValidatorPQRegistration(validator_index, pq_data: Bytes64)`; `BuilderPQRegistrationRequest(source_address,
  builder_pubkey: BLSPubkey, pq_data: Bytes32)` (100 bytes; builders register "only 32 bytes ... since builders do not
  contribute to RANDAO"); `BuilderPQRegistration(builder_pubkey, pq_data: Bytes32)`, keyed by public key "because a
  builder index is reused once its builder has withdrawn". All four list types are `ProgressiveList` (no cap; at most
  one entry per validator or builder).
- State (HBC 203-265): `validator_pq_registrations`, `builder_pq_registrations` at the end of `BeaconState`; the
  material has "no meaning beyond requiring its first 32 bytes to be unique ... These fields are temporary and will be
  removed after that migration." `ExecutionRequests` gains the two lists (width 7).
- `process_validator_pq_registration_request` (HBC 625-685), invalid requests ignored, in order: known BLS key; `exit_epoch
  == FAR_FUTURE_EPOCH` ("Exited validators cannot register"); `has_compounding_withdrawal_credential` ("Validators with
  `0x00` or `0x01` withdrawal credentials cannot register, and must switch to `0x02` credentials before registering");
  `withdrawal_credentials[12:] == source_address`; `pq_data[:32]` not registered by anybody (only the first 32 bytes
  are checked); then overwrite or append. Note: "the predeploy contract checks a proof of possession over them [the
  first 32 bytes] ... this prevents someone from front-running a request".
- `process_builder_pq_registration_request` (HBC 689-723): known builder; `withdrawable_epoch == FAR_FUTURE_EPOCH`;
  `execution_address == source_address`; all 32 bytes unique; overwrite or append.
- Removal: `remove_validator_pq_registration` / `remove_builder_pq_registration` (289-313), called from
  `initiate_validator_exit` (335), `initiate_validator_consolidation` for the source (360) and `initiate_builder_exit`
  (375).
- Processing in `apply_parent_execution_payload` after builder exits (521-523); a full parent from before
  `HEZE_FORK_EPOCH` must have empty PQ lists and its root is computed over `gloas.ExecutionRequests` (549-563).

**Removed from Heze: EIP-7805 (FOCIL)** (`3389435`, 5 December, Jihoon Song; the commit has no explanatory body).
`builder.md`, `fork-choice.md`, `inclusion-list.md`, `optimistic-sync.md` moved to `specs/_features/eip7805/`, which
also gets `beacon-chain.md`, `p2p-interface.md`, `validator.md`, `fork.md` and is "built upon Heze";
`EIP7805_FORK_VERSION = 0xe7805000`. Gone from Heze: `InclusionListBits`, `InclusionListCommittee`,
`DOMAIN_INCLUSION_LIST_COMMITTEE`, `INCLUSION_LIST_COMMITTEE_SIZE` (16), `InclusionList`, `SignedInclusionList`, the
modified `ExecutionPayloadBid` with `inclusion_list_bits`, `MAX_SIGNED_EXECUTION_PAYLOAD_BID_SIZE_HEZE` (196,934, now
`..._EIP7805`), `MAX_SIGNED_INCLUSION_LIST_SIZE` (41,112), `MAX_REQUEST_INCLUSION_LIST` (16),
`MIN_SLOTS_FOR_INCLUSION_LISTS_REQUESTS`, `MAX_TRANSACTIONS_BYTES_PER_INCLUSION_LIST` (8,192), topic `inclusion_list`,
req/resp `inclusion_lists_by_indices/1`. `INCLUSION_LIST_DUE_BPS: 7500` now sits under `# EIP7805` in
`configs/mainnet.yaml`. EIP-8081 (Hegotá meta) at `upd-new` still lists EIP-7805 as Scheduled for Inclusion and does
not list EIP-8483; EIP-8321 is Declined there (its spec feature was removed on 1 December, `0a57b5e`).

**How the PQ fork consumes the registrations** (`specs/_features/pq/fork.md` at `cs-pq` `upd-new`): `upgrade_to_pq(pre:
heze.BeaconState)`; `get_validator_pq_registrations` / `get_builder_pq_registrations` drop registrations whose key
equals a legacy key of any validator or builder (99-137); registered validators take `pq_data[:32]` (XMSS key) and
`pq_data[32:]` (VRF root), registered builders `XMSSPubkey(pq_data)`; unregistered validators and builders get the
`keccak256` legacy keys and are exited as in Section 3.2; the post-state drops `validator_pq_registrations` and
`builder_pq_registrations` and starts empty `validator_preregistrations` / `builder_preregistrations` (EIP-8205). Since
Heze only lets non-exited `0x02` validators register, a `0x01` validator must switch to `0x02` (EIP-7251 consolidation
request to itself) before registering, and a `0x00` validator must first make a BLS-to-execution change; at the PQ fork
a `0x00` validator "has no withdrawal address" and stays locked.

### 3.5 The EIPs (EIPs `upd-old` `68db81b` -> `upd-new` `b7d5b74`)

**EIP-8530 "Post-Quantum Consensus Signatures"** (new, `94433ac`, 3 December). Draft, created 2026-12-03, requires
7732, 8025, 8205, 8483; authors "Justin Traglia (@jtraglia), Mikhail Kalinin (@mkalinin), Kevaundray Wedderburn
(@kevaundray), Potuz (@potuz)". Discussion: ethereum-magicians topic 30592. Specifies, in prose only: XMSS replaces
BLS, STARK proofs replace aggregate signatures; VRF root and VRF-proof RANDAO reveals; aggregation committees of four
sampled by effective balance and kept in the state; one proof per block, attester slashings with proofs; minimum
inclusion delay 1 -> 2 with the timely head reward at exactly 2; 64 -> 16 committees and subnets, staggered
aggregators; key migration and legacy keys; request fields `BLSPubkey` -> `Bytes48`, `BLSSignature` -> `Bytes96`, XMSS
key as 16 zero bytes + 32-byte key, unsigned deposits with the VRF root in the first 32 bytes of the signature field;
removed features. It gives no byte sizes, leaf ranges or timings. Rationale and security text are quoted in Section 4.

Differences between EIP-8530 (3 December) and the branch (7 December):

| Topic | EIP-8530 | Branch `pq` `upd-new` |
|---|---|---|
| Leaves | "Most messages use a leaf derived from their slot and type. Attestations use a leaf derived from their target epoch. Builder bids use any unused leaf from a range reserved for bids ... preregistrations and voluntary exits, use any unused leaf from a general-purpose reserved range ... verifiers reject any signature at a leaf that the message may not use" (line 26) | No enforcement, no ranges; signer-chosen leaf, counter as example (Section 3.1) |
| Rationale "Why XMSS?" | "assigning most messages a fixed leaf makes this manageable" | not applicable any more |
| Security "Leaf Reuse" | signers "must also track which reserved and bid leaves they have used, and a builder that runs out of bid leaves must switch to a new key"; proposer cannot sign preferences for one slot under two dependent roots; builder cannot sign envelopes for two blocks with the same bid | these constraints were deleted from the branch's notes (`9e6a7e4`, `60f3e77`); the general rule (never sign two messages at one leaf) remains |
| PTC | lookaheads unchanged, no size change | `PTC_SIZE_PQ` = 128, window truncated at the fork |
| EIP-8483 lists in requests | "Execution requests no longer carry EIP-8483 registrations" | kept in `ExecutionRequests`, not processed (`0ee8a0e`) |
| Sync committee cost | "about 1.2 MB" per block (512 × 2,404 B) | with 1,556 B: 796,672 B (our arithmetic) |
| Voluntary exits | not covered | execution-layer requests, type `0x09`, marked `PQ:EIPXXXX` |
| Sizes | none | `XMSS_SIGNATURE_SIZE` 1556, `XMSSPubkey` 32 B, bounds in Section 3.1 |
| Inclusion delay, committees, subnets, aggregators | 2, 16, 16, 4 | same |

**EIP-8483 "Post-Quantum Material Registration"** (merged `e8e0f37`, 3 December; `edba685` the same day). Draft,
created 2026-11-02, requires 7002, 7251, 7685, 7732; authors "Potuz (@potuz), Justin Traglia (@jtraglia), Ignacio
Hagopian (@jsign)". Execution-layer constants: `PQ_VALIDATOR_REGISTRATION_REQUEST_TYPE` `0x06` and
`PQ_BUILDER_REGISTRATION_REQUEST_TYPE` `0x07` (both "provisional"; "`0x05` is claimed by the draft proposals EIP-8148
and EIP-8205 ... The final values are coordinated in the consensus-specs repository"); predeploy addresses TBD;
`MAX_PQ_{VALIDATOR,BUILDER}_REGISTRATION_REQUESTS_PER_BLOCK` 1024 / 1024; targets 512 / 2;
`PRE_FORK_PQ_REGISTRATION_REQUEST_FEE` 5 × 10^14 wei (provisional); `EXCESS_PRE_FORK` 2^256 − 2, `EXCESS_INHIBITOR`
2^256 − 1, `MIN_PQ_REGISTRATION_REQUEST_FEE` 1, `PQ_REGISTRATION_REQUEST_FEE_UPDATE_FRACTION` 17. Validator calldata
exactly 2,516 bytes = BLS key 48 + `pq_data` 64 + "2404-byte leanXMSS proof of possession"; builder 2,484 = 48 + 32 +
2,404. Proof of possession: "a leanXMSS signature at leaf index `0` by the public key in `pq_data[0:32]`" over
`keccak256(POP_DOMAIN ++ chain_id.to_bytes(32, 'big') ++ validator_pubkey ++ pq_data[0:32])`, `POP_DOMAIN =
keccak256("leanXMSS registration proof of possession v1")`; the contract "does not check that the BLS public key belongs
to a validator or that `msg.sender` controls it". System call with a 30,000,000 gas limit; dequeuing 1,024 validator
requests costs about 11,000,000 gas, 1,024 builder requests about 8,800,000. New rationale and security sections:
"Replacing instead of dropping", `0x00` validators must first make a `BLSToExecutionChange`, overwriting before the
migration fork (a future fork "MAY decide to ignore requests processed after a certain point"), compromised withdrawal
address, queue-spam cost (1M requests cost 500 ETH and delay others by about 1,000 blocks). `edba685` split constants
by role and renamed `PQ_REGISTRATION_REQUEST_TYPE` -> `PQ_VALIDATOR_REGISTRATION_REQUEST_TYPE` and the per-block limits
likewise. Consensus-layer details are deferred to consensus-specs.

EIP-8483 versus the Heze spec: type bytes `0x06`/`0x07` (EIP, provisional) against `0x05`/`0x06` (Heze); constant
names `PQ_VALIDATOR_...` against `VALIDATOR_PQ_...`; limits agree (1,024 / 1,024); the proof of possession is sized for
the 2,404-byte signature, so the calldata (2,516 / 2,484 B) would become 1,668 / 1,636 B with 1,556-byte signatures
(our arithmetic; not in any source). Since the proof of possession signs at leaf 0, a validator's leaf counter must
start above 0 (our inference; the validator guide only says the record "covers ... its preregistration", which is the
EIP-8205 preregistration, not the EIP-8483 proof).

**EIP-8526 "SSZ Keccak Merkleization"** (new, `93a956d`, 30 November; `4ed6403`, 5 December). Draft, created
2026-11-30, requires 7495, 7916, 8016; authors "Etan Kissling (@etan-status), Ben Adams (@benaadams), Tamaghna
Choudhuri (@RazorClient), Kevaundray Wedderburn (@kevaundray)". An optional `hash` keyword on every composite SSZ type
(`Container(hash=Hasher.keccak256)`; default `Hasher.sha256`), bound to the type and not inherited; tree shape and
generalized indices unchanged; `Hasher.keccak256` is Keccak-256 as in execution-specs, not SHA3-256. Motivation cites
the PQAI #1 call of 2026-11-24 recommending Keccak-256. `4ed6403` changed the notation to `hash=Hasher.keccak256`
(remerkleable form) and replaced the "invokes `hash`" exception with "strict compatibility": a composite type with the
keyword is incompatible with the same type without it.

**Other EIP updates in the window** (from the EIPs diff; one line each):

- EIP-7805 (FOCIL): rebased onto ePBS (`fbc43ec`, 28 Nov): inclusion lists t = 0-9 s, builder adds lists and sets
  `inclusion_list_bits` 9-12 s, proposer of N+1 picks a bid whose bits cover the lists it saw, attesters of N+1 check;
  renames `IL_COMMITTEE_SIZE` -> `INCLUSION_LIST_COMMITTEE_SIZE` (16), `MAX_BYTES_PER_INCLUSION_LIST` ->
  `MAX_TRANSACTIONS_BYTES_PER_INCLUSION_LIST` (8,192, counted over the EIP-2718 encoding, `d2be373`),
  `DOMAIN_IL_COMMITTEE` -> `DOMAIN_INCLUSION_LIST_COMMITTEE` (`0x10000000`); IL transactions that do not fit by size
  are skipped (`fa75b0d`, 2 Dec).
- EIP-8141 (frame transactions, `7188434`, 5 Dec, 690 lines): the `signatures` list is removed from the payload; new
  `PROOF` frame mode 3 (`data = key || msg || proof`, `PROOF_COMMIT_FLAG = 0x8`, opcode `HASCLAIM` 0xb4); protocol
  verifiers `SECP256K1_VERIFIER` 0x81a1 (3,000 gas), `P256_VERIFIER` 0x81a2 (6,900), `LEANSPHINCS_VERIFIER` 0x81a3
  (7,740-byte signature, 13,200 gas).
- EIP-7906: `ASSERT` frame mode 3 -> 4 (same commit, for `PROOF`).
- EIP-8298 (`SETCODEFROM`, 0xA7): code change deferred to the end of the transaction or frame; adoptable only from the
  account's own code; BAL form defined.
- EIP-7851: `SETSELFDELEGATE` deferred update, halts on non-delegated accounts, mempool rules.
- EIP-8425 (quantum freeze and recovery): only seed-proof recovery (`RECOVER` frame mode 0x07, 222,760 bytes of data,
  `SEED_PROOF_GAS` 2,000,000, BIP-32 derivation proof in a RISC Zero STARK of 222,668 bytes); recovery commitments and
  `SAFE_RECOVERY_TIME` removed.
- EIP-6493: now only `compute_signing_hash(ssz_object, domain, H)` with `KECCAK256_SSZ_SIGNING_PREFIX = 0x81`; requires
  8526; native SSZ transactions moved to EIP-6404 (`SSZ_TX_TYPE = 0x1f`, `DOMAIN_TX_SSZ = 0x01000008`,
  `DOMAIN_AUTH_SSZ = 0x02000008`).
- EIP-7688, 7773, 7495, 7916 moved to Last Call (30 Nov); EIP-8282 requires the builder credential prefix; EIP-8016
  mixes the selector in as one 32-byte chunk; EIP-8252, 7928, 8360, 8317, 8250, 8369, 8024, 8455: wording and minor
  rules.

These EIP updates outside the consensus layer were read from a helper's diff summary and spot-checked only for
EIP-8141 (diff size); see Section 10.

## 4. Decision records

**D1. Verifiers stop enforcing the leaf.**
- *Decision*: a signature verifies at whatever leaf it carries; no message type is bound to a leaf (`9e6a7e4`,
  4 December).
- *Options considered*: (a) protocol-enforced leaf per message type and slot/epoch (the November draft, and still the
  text of EIP-8530); (b) leaf chosen freely by the signer, only protected locally.
- *Why*: the commit messages give the mechanics, not a long argument: verifiers no longer check the leaf, "Honest
  signers still follow the leaf layout so that they never reuse a leaf" (`9e6a7e4`); "Verification no longer checks
  leaves, so the leaf constants and the helpers that compute leaves are only used by signers" (`0e087ac`). What the
  enforcement bought and cost can be read from what was deleted: the bid range and `xmss_get_leaf_index` check, the
  notes that made protocol behaviour into signing constraints (a proposer could not sign preferences for one slot
  under two dependent roots, a builder could not sign envelopes for two blocks with the same bid, both listed as
  burdens in EIP-8530's "Leaf Reuse" section), and the requirement that all signers in one STARK statement used the
  same leaf (`XMSSAggregateStatement.leaf_index`). Enforcement did not protect the key holder: a verifier cannot tell
  that a leaf was reused by the signer, it can only refuse a wrong leaf. The reason discussed on the PQ-CL breakout
  of 4 December was not read (Section 10).
- *Consequences*: one STARK statement can cover signatures at different leaves; a lost vote can be re-signed at a new
  leaf (the slashing rules still forbid a *different* vote for the same target); leaf safety is a client duty only,
  like slashing protection; the "one-time rule equals slashing rule" property that the book praises (one leaf per
  target epoch) is no longer a protocol property.
- *Status*: Specified in branch `pq` and in `specs/_features/eip8453/`; EIP-8530 text (3 December) still describes
  enforcement.

**D2. A leaf counter instead of a slot-derived layout.**
- *Decision*: each signing function takes `leaf_index`; the validator guide gives `XMSSLeafCounter` /
  `get_next_xmss_leaf_index` as "a minimal example of leaf management" (`60f3e77`, 5 December).
- *Options considered*: (a) the slot/epoch layout kept as a recommendation in the validator guide (the state for one
  day after `0e087ac`); (b) a counter; (c) client freedom with only a MUST NOT.
- *Why*: "Each signing function now takes the leaf to sign at instead of deriving it from the slot ... leaves the
  details to clients, which must never sign at the same leaf twice." For EIP-8453 the change "also drops the round
  tracking from its finality signing record since leaves no longer depend on the round" (`60f3e77`).
- *Consequences*: a key of 2^32 leaves (leanXMSS height 32) is consumed by the number of messages signed, not by
  elapsed slots; clients need a crash-safe, monotonic, migratable record ("even across restarts, crashes, concurrent
  signing requests, and migrations between clients"). The book's lifetime arithmetic (127.6 years of slot leaves,
  6,500 years of attestation leaves) no longer describes the spec. Our arithmetic for the counter: a validator signs
  about 225 attestations a day (86,400 / 384), so attestations alone use 2^32 leaves in about 52,000 years; the
  number of other messages is small by comparison.
- *Status*: Specified (validator guide, informative example; the MUST NOT is normative).

**D3. PTC of 128 instead of 512.**
- *Decision*: `PTC_SIZE_PQ = 128`; fork choice thresholds = half the committee size of the block; at the fork each
  PTC in the window is cut to its first 128 members (`3105519`).
- *Options considered*: keep Gloas `PTC_SIZE = 512`; shrink. The commit gives no cost argument. EIP-8530 already
  removed payload attestations from blocks ("spares proposers from aggregating them with a second STARK proof").
- *Why (our arithmetic, not in the source)*: 512 votes × 1,606 B = 822,272 B per slot on one global topic against
  128 × 1,606 = 205,568 B. The fork keeps the first 128 members of each committee in the window, "which are the
  members `compute_ptc` selects for the smaller size, so assigned duties do not change" (commit message).
- *Consequences*: a block before the fork keeps a threshold of 256 of 512, a block after it 64 of 128; fewer voters
  make the payload-timeliness signal cheaper to bias by a small coalition (not analysed in the source).
- *Status*: Specified (pq and EIP-8453).

**D4. Unsigned deposits with preregistration** (unchanged decision, new rationale text). EIP-8530 "Why are deposits
no longer signed?": a BLS deposit signature is a proof of possession against rogue-key attacks on aggregate
signatures; "A STARK proof verifies each signature against its own key, so this attack does not apply"; front-running
is prevented by EIP-8205 preregistrations; "Keeping the existing request formats avoids changes to the existing
execution layer contracts." New detail this window: legacy deposits now consume churn (`ff45dcf`) because exempting
them allowed churn-free top-ups of a validator whose XMSS key is derived from a BLS key. Status: Specified.

**D5. Sync committees removed** (unchanged decision, new rationale text and network consequence). EIP-8530: "without
native aggregation, their 512 signatures per slot would add about 1.2 MB to each block, or require a second STARK
proof competing with attestations for prover capacity, solely to serve light clients. Light clients can instead rely
on an alternative such as EIP-8025 optional proofs." (1.2 MB = 512 × 2,404 B; with 1,556 B it would be 796,672 B,
our arithmetic.) New: `syncnets` removed from `MetaData` and ENR, `GetMetaData` v4 (`36dccb5`: "the `syncnets`
bitfield no longer carries any information"). Status: Specified.

**D6. Inclusion delay 2** (unchanged). EIP-8530: "Including attestations from at least two slots earlier gives the
proposer an extra slot to receive aggregates and merge their proofs. Each block has a single proposer, which may run
on modest hardware." Timely head reward only at delay exactly 2. Status: Specified.

**D7. Four assigned aggregators** (unchanged). EIP-8530: "each committee also has four aggregators rather than a
target of sixteen. Self-selection cannot provide this, since with a target of four it would regularly leave a
committee without an aggregator. Aggregators are instead assigned through aggregation committees, which guarantee four
per committee." Status: Specified.

**D8. Fork order Heze -> PQ -> EIP-8453; EIP-8483 inside Heze.**
- *Decision*: registrations ship in Heze (`02c6914`, master, 5 December); PQ (EIP-8530 + EIP-8205 + exit EIP) builds
  on Heze; EIP-8453 builds on PQ as a separate feature (`2f2bf71`, `fe2a31b`).
- *Options considered*: EIP-8483 as its own feature fork on Gloas (the November `pq` state), as a feature on Heze
  (`a0d94fd`, 1 December), inside Heze; decoupled consensus inside the PQ fork itself (branch `pq-dc`, 17 November) or
  as a later fork on top of PQ.
- *Why*: registrations must be on chain one fork before the signature switch (EIP-8530: registrations "only take
  effect at the fork"); EIP-8530 "Why keep the existing consensus mechanism?": "This keeps its scope narrow and allows
  the migration to be specified, implemented, and tested on its own. If the existing mechanism proves unable to
  support post-quantum signatures, this EIP can instead be deployed together with a new consensus mechanism."
- *Consequences*: Heze now carries EIP-8015, EIP-8365, EIP-8483; FOCIL (EIP-7805) left Heze for
  `specs/_features/eip7805/` (`3389435`). Whether the PQ fork ships Gasper (PQ alone) or decoupled consensus (PQ then
  EIP-8453, possibly in one fork) is left open by the structure.
- *Status*: Specified (structure of the repository); no fork is scheduled.

**D9. Keep the PQ registration request lists in `ExecutionRequests`** (`0ee8a0e`). Option lost: drop them at the
fork (the November state), which meant the first PQ block "could only build on the parent if its payload had no
registrations, which is unlikely right before the fork". Kept and unprocessed; "a later upgrade can remove them".
EIP-8530 still says execution requests "no longer carry EIP-8483 registrations". Status: Specified.

**D10. Credit votes only to signers** (`a545950`). Problem: attestations carry no signature, and gossip checked them
against the head state's committees and `process_stark` against the including block's, "so when either chain had a
different shuffling for the target epoch, votes went to validators who never signed them". Fix: gossip uses the state
of the voted block; `on_attestation` takes `block_root` and asserts equal shuffling dependent roots. Status:
Specified.

**D11. FOCIL (EIP-7805) leaves the Heze specification** (`3389435`, 5 December). Options: keep it in `specs/heze/`
or make it a feature on top of Heze. The commit gives no reason; the book already records that FOCIL was "contested"
at ACDC #191 because of its unclear interaction with post-quantum signatures and decoupled consensus. EIP-8081 still
lists it as Scheduled for Inclusion. Status: Specified as a feature; scope decision pending (ACDC #193 on 10 December
was named as the date for Hegotá scope, per the book's Appendix B).

**D12. Registration only for `0x02`, non-exited validators** (Heze `process_validator_pq_registration_request`).
Options: any execution credential (`0x01` or `0x02`, the pull-request version the book describes), only `0x02`. The
spec notes say only that `0x00` and `0x01` validators "must switch to `0x02` credentials before registering" and that
"Exited validators cannot register"; no reason is given in the text read. Status: Specified (Heze, master).

## 5. Numbers worth quoting

| Number | Value | Source |
|---|---|---|
| `XMSS_SIGNATURE_SIZE` | 2404 -> 1556 bytes | `67c1688`, bc 431 |
| `MAX_SIGNED_AGGREGATE_AND_PROOF_SIZE_PQ` | 1,055,231 -> 1,054,383 B (minimal 1,052,158 -> 1,051,310) | `presets/*/pq.yaml` |
| `MAX_SIGNED_EXECUTION_PAYLOAD_BID_SIZE_PQ` | 199,240 -> 198,392 B | `presets/*/pq.yaml` |
| `MAX_ATTESTER_SLASHING_SIZE_PQ` | 2,621,720 B (unchanged) | `presets/mainnet/pq.yaml` |
| Signatures fitting `MAX_STARK_PROOF_SIZE` (reference concatenation) | 436 -> 673 | our arithmetic, bc 501-503 |
| `PTC_SIZE_PQ` | 128 (minimal 8); Gloas `PTC_SIZE` 512 | bc 483 |
| PTC thresholds | > 64 of 128 votes (PQ blocks); > 256 of 512 (pre-fork blocks) | fc 250, 278 |
| PTC bytes per slot | 128 × 1,606 = 205,568 B (was 512 × 2,454 = 1,256,448 B in the book's projection) | our arithmetic |
| `PREREGISTRATION_EXPIRY_EPOCHS` | 8,192 epochs = 262,144 slots (= old `PREREGISTRATION_EXPIRY_SLOTS`) | bc 522 |
| `PREREGISTRATIONS_LIMIT` | 524,288 (minimal 64) | bc 521 |
| `X_COMMITTEE_COUNTS` | `[]` default; example `[16, 8, 4, 2, 1]` with 65,536 validators: committees of 128 to 2,048 | bc 559-580 |
| `GetMetaData` v4 | `/eth2/beacon_chain/req/metadata/4/` | p2p 994 |
| `MAX_BUILDER_PQ_REGISTRATION_REQUESTS_PER_PAYLOAD` | 16 -> 1024 (system contract dequeues up to 1024) | `070cfc8` |
| EIP-8453 timing (config) | `HEAD_VOTE_DUE_BPS` 2500, `SUPPORT_CUTOFF_BPS` 5000, `VIEW_FREEZE_BPS` 7500 | `configs/mainnet.yaml` |
| Fork versions | `HEZE_FORK_VERSION` 0x08000000, `PQ_FORK_VERSION` 0xe0000000, `EIP8453_FORK_VERSION` 0xe1000000, `EIP7805_FORK_VERSION` 0xe7805000 (`EIP8321_FORK_VERSION` 0xe8321000 and `EIP8483_FORK_VERSION` 0xe8483000 removed) | `configs/mainnet.yaml` |
| Waggle header bound if re-derived | 1,054,383 - (1,048,576 + 4) + 32 = 5,835 B (book: 6,683 B) | our arithmetic, Chapter 34 method |

## 6. Stale statements in the book

Grepped on 2026-12-07 in `book/[0-9][0-9]-*.md` (without `42-decision-catalogue.md`), `B-timeline.md`,
`C-message-catalogues.md`, `D-parameters.md`. Plain "2,404" sizes in arithmetic are counted in the leanXMSS note
(Section 6 there, 166 lines); here only spec constants, container sizes and bounds are listed. Sources: "bc", "val",
"p2p", "fc", "fork.md" as in Section 1.

### 6.1 Leaf layout and leaf enforcement

| File:line | Stale statement | Must say now (source) |
|---|---|---|
| 15:886-888 | "PQ-Gasper draft gives each target epoch its own leaf, `compute_xmss_attestation_leaf_index(epoch)` ... Rule 1 becomes a property of the key" | Until 4 Dec 2026 the draft did; since `9e6a7e4`/`60f3e77` the signer chooses the leaf (`XMSSLeafCounter`, val 128-153) and verifiers accept any leaf, so the slashing rule and the one-time rule are separate again. |
| 26:533-548 | "So the leaf index does not need to be a private counter"; "On the beacon chain draft, 'Each signature carries its leaf index, and verification checks that the message may use it'"; "Equivocation and leaf reuse become the same event" | True of leanSpec (leaf = slot) only. The beacon-chain draft now says "verification accepts a signature at any leaf" (bc 170-174) and gives a counter as the example (val 128-153). |
| 26:576-641 | Section 26.6.3 "PQ-Gasper: one key, partitioned leaves", Mermaid range diagram, formulas `compute_xmss_attestation_leaf_index` / `compute_xmss_leaf_index`, `XMSS_RESERVED_LEAVES = 2**15` ..., lifetime arithmetic 127.6 years / 6,500 years / 1,630 years | Describe it as the November 2026 design (until `9e6a7e4`, `0e087ac`, `60f3e77`, 4-5 Dec). Now: one key, any leaf, signer-side counter; a key lasts 2^32 messages, not 2^32 slot-derived positions. The reserved-leaf counter quote is gone. |
| 26:643-661 | Decision box "the leaf index comes from the protocol clock", choice (b), status "Specified ... PQ-Gasper and PQ-DC branches" | Status: lean consensus keeps (b); the beacon-chain draft moved to (a), a private counter kept by the signer, on 5 Dec 2026 (`60f3e77`); no state write per signature (the counter is local). |
| 26:663-679 | Decision box "two keys or one key with leaf ranges", (b) "Specified in branch `pq`" | (b) is now "one key, any leaf, counter"; leaf ranges by message type were dropped on 4-5 Dec 2026. |
| 26:690-694 | Quote: client "keeps a local record of the signing root signed at each leaf, refuses to sign a different signing root at a recorded leaf, and records each new signing root before signing it" | New text: "SHOULD therefore sign each message at a new leaf, for example one from `get_next_xmss_leaf_index`, and record that the leaf is used before releasing the signature" (val 838-844). |
| 26:2420-2422 | Check-yourself 7 and 8 (two ways the drafts solve several messages per slot; slots covered by PQ-Gasper's per-slot range) | Q8 has no answer in the current draft; Q7 should mention the counter. |
| 26:2515-2516 | Glossary: leaf index "in Ethereum's designs derived from the slot, the epoch or a reserved range" | "derived from the slot in lean consensus; chosen by the signer (a counter) in the beacon-chain draft since December 2026". |
| 27:78-80, 101, 114 | Statement "valid for this message at this leaf index"; `XMSSAggregateStatement` with `leaf_index: Uint64`; `xmss.Verify(pubkey, statement.leaf_index, ...)` | `XMSSAggregateStatement` has only `pubkeys` and `message` (bc 1079-1084); `stark_verify_aggregates` checks `xmss_verify(pubkey, statement.message, signature)` (bc 1152-1158). The leaf is part of each signature, not public input. |
| 27:896-899, 976-979 | Summary and glossary "Public input ... message, leaf index" | Public input = public keys (via bitfield) and message. |
| 28:119 | `signature: XMSSSignature  # 2,404 B, aggregator, leaf offset 1` | 1,556 B; no leaf offset (any leaf). |
| 28:183 | Diagram node "leaf = 32,768 + epoch" | "any unused leaf (counter)". |
| 28:233-236 | "PQ-Gasper gives every epoch its own leaf ... Chapter 31 explains how the leaf map makes this rule identical to the slashing rule ... a vote that is lost on the network cannot be signed again with a different message" | The leaf map is gone; the rule against a different vote is the slashing rule only. The same vote could be re-signed at a new leaf. |
| 31:282-310 | "the protocol must say *which leaf* signs *which message*"; table of leaf ranges and offsets; example leaf 522,853 and 1,736,107,264; "about 128 years" | November design. Now the protocol does not say which leaf; the validator guide requires only that no leaf signs twice (val 834-844). |
| 31:312-315 | "Why one leaf per *epoch* ... The one-time rule of the signature and the slashing rule of the protocol now forbid the same thing" | No longer true of the draft (`9e6a7e4`, `60f3e77`). |
| 31:331-333 | "What is proven is a list of statements, one per committee: these public keys, this leaf index, this message" | "these public keys, this message" (bc 1079-1084). |
| 31:802-803, 820-824 (check-yourself 3), 842-845 (answer 3) | "PQ-Gasper uses one leaf per epoch for attestations, so the one-time rule and the slashing rule forbid the same act"; Q3/A3 on leaf 32,768 + epoch | Rewrite as history or drop: the draft dropped the attestation leaf range. |
| 43:212-214 | "hash-based signatures can be aggregated only if the signers used the same one-time leaf, so aggregates are per round" | In the `pq` drafts a STARK statement no longer fixes a leaf (bc 1079-1084, `eip8453/beacon-chain.md` 1049, 1417-1427), so signatures at different leaves can be proven together. |
| D:305-315 | Rows `XMSS_RESERVED_LEAVES`, `XMSS_ATTESTATION_LEAVES`, `XMSS_BUILDER_BID_LEAVES`, `XMSS_LEAVES_PER_SLOT`, `LEAF_OFFSET_*` (0-5) | Removed on 4-5 Dec 2026. Add `XMSSLeafCounter` / `get_next_xmss_leaf_index` (val 128-153, informative). |

### 6.2 Signature size inside spec constants and container sizes

| File:line | Stale statement | Must say now (source) |
|---|---|---|
| 16:1020-1021 | "The PTC. 512 votes ... 512 × (146 - 96 + 2,404) = 1,256,448 bytes, about 1.26 MB ... seventeen times larger than today's 75 KB" | PQ draft: `PTC_SIZE_PQ` = 128 (bc 483) and 1,556 B: 128 × 1,606 = 205,568 B, about 0.21 MB, about 2.75 times today's 74,752 B (our arithmetic). |
| 28:78, 144 | "limit 1,055,231 B"; "`... 1055231` bytes, about 1 MiB" | 1,054,383 B (p2p 73). |
| 28:1038, 1040 | `MAX_SIGNED_AGGREGATE_AND_PROOF_SIZE_PQ` 1,055,231 B; `MAX_SIGNED_EXECUTION_PAYLOAD_BID_SIZE_PQ` 199,240 B (about 195 KiB) | 1,054,383 B; 198,392 B (about 194 KiB) (p2p 73-75). |
| 31:282 | "`XMSSSignature`, 2,404 bytes" | 1,556 bytes (bc 431). |
| 34:1619-1622, 1737, 2424 | `MAX_SIGNED_AGGREGATE_HEADER_SIZE` = 6,683 B derived from 1,055,231; `max_piece_length` 23,276 B | Re-derived with the same method: 1,054,383 - 1,048,580 + 32 = 5,835 B; `max_piece_length` = 8 + (4 + 5,835) + (197 + 16,384) = 22,428 B (our arithmetic; Waggle's own constant must be checked in its spec). |
| 41:527 | aggregates "up to 1,055,231 B" | 1,054,383 B. |
| C:281 | bounds 1,055,231 and 199,240 | 1,054,383 and 198,392 (2,621,720 unchanged). |
| D:299, 302 | "leanXMSS (Keccak) with a 2,404-byte signature"; `XMSS_SIGNATURE_SIZE` `Uint64(2404)` | 1,556 (bc 431, `67c1688`). |
| D:322 | `MAX_STARK_PROOF_SIZE // XMSS_SIGNATURE_SIZE` = 436 | 673 (our arithmetic). |
| D:331, 333 | `Uint64(1055231)`; `Uint64(199240)` | `Uint64(1054383)`; `Uint64(198392)`. |
| D:407 | `MAX_SIGNED_AGGREGATE_HEADER_SIZE` 6,683 = 1,055,231 − (1,048,576 + 4) + 32 | 5,835 if re-derived (see Chapter 34 row). |

### 6.3 PTC, sync committees, `syncnets`, `MetaData`

| File:line | Stale statement | Must say now (source) |
|---|---|---|
| D:155 | `PTC_SIZE` 512 (Gloas) | Correct for Gloas; add `PTC_SIZE_PQ` = 128 (minimal 8) to Table D.14 (bc 483) and the PQ thresholds: more than half of the block's PTC (fc 250, 278). |
| D:299-338 | Table D.14 lacks `PTC_SIZE_PQ`, `X_COMMITTEE_COUNTS`, `PREREGISTRATIONS_LIMIT`, `PREREGISTRATION_EXPIRY_EPOCHS` | Add them (Section 3.2). |
| C:265 | "The branch adds no new topic and no request/response protocol" | It adds `GetMetaData` v4, `/eth2/beacon_chain/req/metadata/4/`, and removes `syncnets` from `MetaData` and the ENR after `PQ_FORK_EPOCH` (p2p 251-263, 990-1018). |
| C:218-219, 22:398, 22:443 | `metadata/3` "Current"; `MetaData` v3 with `syncnets` | Current on mainnet; the PQ draft adds `metadata/4` without `syncnets`. |
| 18:294, 18:1151 | `MetaData` versions v1-v3; `MetaData` fields include `syncnets` | Add: v4 in the PQ draft drops `syncnets` (p2p 251-263). |
| 41 (Table 41.x near 520-530) | network table of the PQ fork lists topics only | Add: `syncnets` leaves ENR and `MetaData`; `GetMetaData` v4. |

### 6.4 Legacy key derivation (stale before `upd-old`)

| File:line | Stale statement | Must say now (source) |
|---|---|---|
| 41:438-439, 879 | unregistered: `pubkey = sha256(BLS pubkey + 0x00)`, `vrf_root = sha256(BLS pubkey + 0x01)`; Terms: legacy key `sha256(...)` | `keccak256(pubkey + LEGACY_XMSS_PUBKEY_DOMAIN)` and `keccak256(pubkey + LEGACY_VRF_ROOT_DOMAIN)` (bc `compute_legacy_xmss_pubkey`, `compute_legacy_vrf_root`; changed on 2026-11-21 in `4c29678`). |
| 41:327-328 | legacy key `sha256(pubkey + LEGACY_XMSS_PUBKEY_DOMAIN)` | `keccak256(...)` (same source). |
| 41:436 | "registered under EIP-8483" | "registered with a Heze PQ registration request (EIP-8483)" (fork.md 8-10). |
| 41:469-470 | "The proposer lookahead and the window of the payload timeliness committee are kept as computed before the fork" | Kept, but each PTC in the window is cut to its first `PTC_SIZE_PQ` = 128 members (fork.md 74-77, 411-413). |
| D:309 | `VRF_TREE_DEPTH` "depth of the tree behind the selection proofs" | The tree behind the RANDAO reveal (`VRFProof`, `is_valid_vrf_proof`), not aggregator selection (bc 439, 1367). |

### 6.5 Decoupled consensus (EIP-8453, PQ-DC) and where it lives

General rule for all chapters: the book treats PQ-Gasper (branch `pq`) and PQ-DC (branch `pq-dc`) as two competing
drafts on two unmerged branches. Since 29 November the `pq` branch holds both: PQ (Gasper with XMSS, EIP-8530) in
`specs/_features/pq/` and EIP-8453 on top of it in `specs/_features/eip8453/`; `pq-dc` has not moved since 17
November and has the old head-vote committee, lock rules and leaves. "PQ-DC" in the book should be re-anchored to
`pq`/`eip8453` at `67c1688`, keeping `pq-dc` as history. `grep -c -E "pq-dc|PQ-DC"` counts: 36 41, 31 34, 28 28, 43
23, D 22, 41 18, 25 11, 27 10, 26 8, 29 9, B 7, 44 5, C 3, and 1-2 in 00, 01, 03, 05, 07, 14, 15, 16, 20, 22, 30, 34,
37. The most important lines:

| File:line | Stale statement | Must say now (source) |
|---|---|---|
| 31:118, 143-144, 879; 31:536; D:326; 14:976; 25:853; 27:822; 28:155, 160 | head-vote committee of 1,024 (`HEAD_VOTE_COMMITTEE_SIZE = 2**10`) | On `pq`: 512 expected tickets, "an expectation, not a bound" (eip8453 beacon-chain 480-487); 1,024 is `pq-dc` and `decoupled-consensus`. |
| 31:144-147 | members are sampled; message = index, slot, root, status, signature | Per-slot ticket lottery from frozen snapshots and dynasties; `HeadVoteMessage` adds `proof: VRFProof` (1,024 B) (164-170, 828-836, 966-1021). |
| 31:149-151 | up to 8 `HeadVote` entries list the previous slot's votes with support bits | View-merge via `head_vote_declarations` (41 B each) + `head_vote_support_bits`; `head_votes` (≤ 8 aggregates, ≤ 1,024 credentials) serve builder payments and rewards (548-560, 608-628, 1187-1213). |
| 31:158-165 | fast lock at half of a committee; `SLOW_LOCK_WINDOW = 4`; lock lives about 4 slots; unlock by half of seats | Fast lock ≥ 327 tickets, unlock ≥ 277 (equivocators count as opposition), `SLOW_LOCK_WINDOW = 32`, fast and slow locks separate, `FAST_LOCK_EXTENSION = 2` (available-chain 84-89, 562-574, 826-855, 1029-1077). On `decoupled-consensus`: `d36376e`. |
| 31:175-178 | 2,048 committees | Still 2,048; membership = index mod 2,048, swap schedule (862-890, 1454-1489). |
| 31:190-191 | two thirds justifies | Only if the previous height is not justified or is already finalized (156-157). |
| 31:194-195 | `PENDING_FINALITY_WINDOW` 4 | 2 (453). |
| 31:199-201 | FG source = deepest fast-locked block | `get_ac_frame` (fork-choice.md 22-66), with `DEEP_FG_SOURCE_SLOTS` fallback. |
| 31:205-208; 31:670 | "There are no penalties"; head-vote rewards not specified | `4619847`: head-vote rewards (weight 4), FG attester 24 / proposer 3, fixed penalty per missed duty, 16-slot decay (183-213, 1721-1753, 2352-2403). |
| 31:247-249, 256-257, 718; 31:883-885, 901-902 | EIP-8453 only as a draft with BLS and `pq-dc` branches; "no spec change records the decision" | `pq` carries EIP-8453 as a fork after PQ since `241e84f` (eip8453 fork.md 18, 27-28). |
| 31:396, 764 | PQ-DC leaves aggregator selection open | FG aggregators = aggregation committee of 4; head-vote aggregators TODO (229; validator 567-573). |
| 31:532, 568-569, 594-595 | 2,404-B signatures; `HeadVoteMessage` 2,453 B; `SingleAttestation` 2,509 B | 1,556 B; 2,629 B (with the new `VRFProof`); 1,661 B (our arithmetic). |
| 31:542-548 | leaf 32,768 + round; head-vote leaf offset 5 | Removed by `60f3e77`. |
| 31:553-557, 849-850 | `head_vote` accepted for the current slot only; REJECT non-member | Current or previous slot; 2 roots per key; IGNORE without a ticket; REJECT a bad opening (p2p 469-572). |
| 31:572, 576-578, 668, 720, 809, 846-848; 28:1155 | 1,024 × 2,453 ≈ 2.5 MB per slot | About 512 × 2,629 ≈ 1.35 MB (upper estimate; our arithmetic). |
| 31:588-590, 854; 28:1152 | finality votes 247 MB, 15.4 MB per subnet (2,509 B) | 98,349 × 1,661 ≈ 163 MB; per subnet ≈ 10.2 MB (our arithmetic). |
| 31:765-771 | committee 256/512/1,024 open; VRF selection open; builder payments open | `pq` picks 512 expected tickets; per-credential Merkle openings verified in `process_head_vote` (2244-2249, 2310-2350); payments at 256 distinct voters. |
| 31:853 | lock = half of a recent committee | 327 tickets. |
| 31:802-806 (summary bullet) | "PQ-DC (branch `pq-dc`) ... 2.5 MB per slot, 25 times less than PQ-Gasper" | Re-derive with 512 tickets and 1,556-B signatures. |
| D:299-338 | `pq-dc only` rows (`HEAD_VOTE_COMMITTEE_SIZE` 1,024, `PROGRESS_WEIGHT`/`FINALITY_WEIGHT` 40/14, `LEAF_OFFSET_HEAD_VOTE`) | Replace by the `presets/mainnet/eip8453.yaml` values (Section 3.3); drop 40/14 and the leaf offset. |
| C:283-296 | Table C.16 "topics and protocols in the `pq-dc` branch" | Same topic names on `pq`/`eip8453`; `head_vote` carries a `VRFProof`; aggregate topics still TODO. |
| B:311 | `241e84f` "PQ-DC is also written on the PQ-Gasper branch" | Correct; add rows for `4619847`, `9e6a7e4`, `60f3e77`, `3105519`, `67c1688`, `02c6914`, `3389435` (Section 2). |
| 07:516-518 | PQ-DC "Specified in an unmerged draft branch" | Now also on `pq` as `specs/_features/eip8453/` (still unmerged into master). |
| 01:549; 25:1141-1142; 27:1032-1033; 28:1437; 41:894 | links to `tree/pq-dc/specs/_features/pq` | Link `tree/pq/specs/_features/eip8453` (and keep `pq-dc` as the 17 November version). |

### 6.6 EIP-8483, Heze, FOCIL, EIP-8321, fork order

| File:line | Stale statement | Must say now (source) |
|---|---|---|
| 41:283-284 | EIP-8483 "a draft in EIPs pull request #12609, proposed for inclusion in Hegotá on 12 November 2026" | Merged 3 Dec 2026 as `EIPS/eip-8483.md` (Draft, created 2026-11-02; updated by `edba685`); specified inside Heze on consensus-specs master since 5 Dec (`02c6914`; HBC 62). EIP-8081 does not list it. |
| 41:287-288 | "The specification draft of the consensus side, built on Gloas" | Part of `specs/heze/` (HBC 54-67); the PQ fork builds on Heze (bc 237). |
| 41:291, 296 | type 0x05 / 0x06 | Correct for Heze (HBC 113-114); the EIP itself uses provisional 0x06 / 0x07. |
| 41:301 | "1,024 validator requests, 16 builder requests" | 1,024 and 1,024 (`070cfc8`; HBC 122-123). |
| 41:304-310 | four checks; `0x01` or `0x02` credentials; "Neither half of `pq_data` may already be registered"; "No status is checked", so exited and slashed validators can register | Five checks (HBC 625-685): known key; no exit initiated (so exited and slashed validators cannot register); `0x02` only ("must switch to `0x02` credentials before registering"); source = withdrawal address; first 32 bytes unique. Registrations are removed at exit, consolidation (source) and builder exit (HBC 289-375). |
| 41:314-316 | "requiring each 32-byte part to be unique" | "requiring its first 32 bytes to be unique" (HBC 203-206). |
| 41:320-325 | proof of possession described from the call; 20,000-45,000 gas | Specified in the EIP: leanXMSS signature at leaf 0 over `keccak256(POP_DOMAIN ++ chain_id ++ bls_pubkey ++ xmss_pubkey)`, 2,404 bytes; no gas figure for verification in the EIP (the call's estimate stays an estimate). |
| 41:354-359 | "the contract interface is not published in the sources we used"; 2,404-byte proof | Published: 2,516-byte calldata (48 + 64 + 2,404). With 1,556-byte signatures it would be 1,668 B (our arithmetic). System call: about 11,000,000 gas per 1,024 validator requests. |
| 41:386-388 | "EIP-8483 has no path for them [0x00]"; "consensus-specs feature `eip8483`; proposed for inclusion in Hegotá" | Still no path for `0x00`, and Heze also excludes `0x01` (must move to `0x02`); the feature folder is gone, the rules are in `specs/heze/`. |
| 41:403 | quote "A validator that registers again must change both" halves | Only the first 32 bytes (the key) must be new; the VRF half may repeat (HBC 661-664). |
| 41:413 | "The draft does not argue for it" (overwrite) | The EIP now has "Replacing instead of dropping" in its rationale. |
| 41:484 | "EIP-8483 system contracts" (TODO quote) | "PQ registration system contracts" (fork.md 79-86). |
| 41:170, 784-786, 897-898 | "proposed for Hegotá"; "EIPs pull request #12609"; local `spec-eip8483/` | Also "specified in Heze (master, 5 Dec 2026)"; cite `EIPS/eip-8483.md` and `specs/heze/beacon-chain.md`. |
| 31:265-266 | PQ branch "built on top of the Gloas fork and of ... EIP-8483" | Built on Heze, which contains EIP-8483 (`2f2bf71`, `02c6914`; bc 237). |
| 25:813 | Hegotá: "post quantum registrations" ... EIP-8483 proposed; PQ consensus proposed | EIP-8483 specified in Heze; the PQ consensus change now has its own EIP, EIP-8530 (Draft, 3 Dec). |
| 43:250-252 | EIP-8483 open: rotation | Overwrite is specified and argued in the EIP. |
| 43:872 | `specs/_features/` examples "`eip8198`, `eip8025`, `eip8483`"; branches `pq` and `pq-dc` (`specs/_features/pq`) | `eip8483` is now in `specs/heze/`; add `specs/_features/eip7805/` and `pq`'s `specs/_features/eip8453/`. |
| 43:1007-1010, 1025-1027 | "the key registry (EIP-8483) Proposed"; "a registry EIP (EIP-8483) proposed for Hegotá" | Add: specified in Heze; merged as Draft EIP. |
| 01:362 | Heze / Hegotá: "inclusion lists (FOCIL)"; "Specified in parts (Heze)" | Heze spec = EIP-8015, EIP-8365, EIP-8483; FOCIL is the feature `specs/_features/eip7805/` on top of Heze since 5 Dec (`3389435`); still Scheduled for Inclusion in EIP-8081. |
| 16:6, 16:601-620, 16:680, 16:864, 16:999, 16:1041, 16:1126 | "Hegotá (Heze, with FOCIL)"; "FOCIL on top of ePBS (Heze specification)"; "Specified (Heze)"; `specs/heze/` (FOCIL) | FOCIL is `specs/_features/eip7805/` ("built upon Heze"), `EIP7805_FORK_VERSION = 0xe7805000`. |
| 16:667-670, 16:682 | "The EIP's own schedule: lists by 8 s ... attesters checking at 4 s"; "EIP-7805 itself still describes the older timing" | EIP-7805 was rebased onto ePBS on 28 Nov (`fbc43ec`): lists t = 0-9 s, builder 9-12 s with `inclusion_list_bits`. |
| 16:76; D:34 | `INCLUSION_LIST_DUE_BPS` "Heze" | Under `# EIP7805` in `configs/mainnet.yaml`. |
| 22:406; C:201, C:231 | `inclusion_lists_by_indices/1` and topic `inclusion_list` "Heze" | EIP-7805 feature (`specs/_features/eip7805/p2p-interface.md`). Heze defines no topics now. |
| 12:682-683; 22:985 | `specs/heze/optimistic-sync.md` | `specs/_features/eip7805/optimistic-sync.md`. |
| C:186-201 | Heze rows `execution_payload_bid` (modified), `inclusion_list` | Move to EIP-7805. |
| D:106, 112-114, 157 | `MAX_REQUEST_INCLUSION_LIST`, `MAX_SIGNED_EXECUTION_PAYLOAD_BID_SIZE_HEZE` (196,934), `MAX_SIGNED_INCLUSION_LIST_SIZE`, `MAX_TRANSACTIONS_BYTES_PER_INCLUSION_LIST`, `INCLUSION_LIST_COMMITTEE_SIZE` with source `heze/...` | Source `_features/eip7805/...`, `presets/mainnet/eip7805.yaml`; the bid bound is now `MAX_SIGNED_EXECUTION_PAYLOAD_BID_SIZE_EIP7805`. Add Heze rows `MAX_VALIDATOR_PQ_REGISTRATION_REQUESTS_PER_PAYLOAD` / `MAX_BUILDER_...` 1,024 / 1,024 and types 0x05 / 0x06. |
| B:57 | Hegotá: FOCIL and EIP-8141 Scheduled | Still Scheduled in EIP-8081; add that the Heze spec now carries EIP-8015, 8365, 8483 and FOCIL left it on 5 Dec. |
| B (after 311) | no rows after 2 Dec | Add the rows of Section 2. |

No hand-written book file mentions EIP-8321 any more in a stale way, and none mentions EIP-8530 or EIP-8526 (grep
by a helper; EIP-8321 is Declined in EIP-8081 and its spec feature was deleted on 1 Dec).

### 6.7 Other chapters (found while checking; not exhaustive)

| File:line | Stale statement | Must say now (source) |
|---|---|---|
| 39 (11 lines on EIP-8141's `signatures` list, ARBITRARY, SIGDATACOPY) | frame-transaction signatures in a `signatures` list | Removed on 5 Dec (`7188434`); signatures go into `PROOF` frames (mode 3) checked by protocol verifiers, `LEANSPHINCS_VERIFIER` 0x81a3, 7,740-byte signature, 13,200 gas. Line numbers not collected. |
| 39:940-972 | EIP-8425 recovery commitments, `SAFE_RECOVERY_TIME` | Removed; only seed-proof recovery (`RECOVER` frame 0x07, RISC Zero STARK of 222,668 bytes, `SEED_PROOF_GAS` 2,000,000). |
| 41:702-703 | recovery "a commitment registered earlier or a proof of knowledge of the seed" | EIP-8425 keeps only the seed proof. |
| 41:694-695 | "The draft does not discuss this case [compromised withdrawal address]" | EIP-8483 now has "Compromised withdrawal address" and "Overwriting before the migration fork" (a future fork "MAY decide to ignore requests processed after a certain point"); still no freeze rule. |

## 7. Open questions

- **Why leaf enforcement went.** The commit messages state the change, not the debate; the PQ-CL breakout of
  4 December (#7) was not read for it. EIP-8530 (3 December) still argues for "assigning most messages a fixed leaf".
  Will EIP-8530 be updated to the counter model, and will client teams agree on a leaf-record format (an extension of
  EIP-3076 slashing protection, or EIP-8310's high-water mark)?
- **Voluntary exit EIP.** Changes marked `PQ:EIPXXXX` have no EIP number yet (`ea95e82`).
- **EIP-8453 TODOs**: aggregator selection for head votes; how head-vote signatures are proven; multi-slot
  `AttestationProof`; `head_vote_aggregate` and `attestation_aggregate` topics (eip8453 beacon-chain.md 222-229,
  p2p 574-596).
- **One fork or two?** The repository puts EIP-8453 after PQ with its own fork version; nothing says whether both
  could activate together.
- **Deposit theft at the fork.** The `fork.md` TODO (79-86) on registrations that steal new deposits is still open
  ("One option is for the PQ registration system contracts to require a proof of possession").
- **PTC of 128 and its security margin**: no analysis published with `3105519`.
- **`X_COMMITTEE_COUNTS` measurements**: the devnet study it enables (128 to 2,048 per committee) has no published
  results yet.
- **Leftover leaf wording in EIP-8530**: Section 3.5 lists the conflicts.

## 8. Terms (new in this window)

- **Leaf counter** (`XMSSLeafCounter`, `get_next_xmss_leaf_index`) - the validator guide's example of leaf management:
  the signer keeps the next unused leaf index and advances it after each signature; informative, the normative rule is
  that no leaf signs two different messages.
- **`PTC_SIZE_PQ`** - the size of the payload timeliness committee after the PQ fork, 128 (Gloas: `PTC_SIZE` 512).
- **`X_COMMITTEE_COUNTS`** - a devnet-only config list of committee counts per slot, each held for 8 epochs, to measure
  several committee geometries on one network.
- **`GetMetaData` v4** - the req/resp protocol `/eth2/beacon_chain/req/metadata/4/` returning `MetaData` without
  `syncnets`.
- **`compute_pre_fork_execution_requests_root`** - recomputes the root of a pre-fork parent's execution requests in the
  Heze type so that the first PQ block can verify them.
- **Ticket (EIP-8453 on `pq`)** - a balance-proportional share in the per-slot head-vote lottery, drawn privately from
  the validator's VRF secret; a validator with at least one ticket casts one head vote weighted by its tickets.
- **Dynasty (EIP-8453 on `pq`)** - the period between finalizations of blocks of the current dynasty; each new dynasty
  switches `HEAD_VOTE_SEATS_PER_DYNASTY` seat indices to the newer of two frozen balance snapshots (`ACSnapshot`).
- **Head vote declaration** - a 41-byte record (`validator_index`, `beacon_block_root`, `payload_status`) by which a
  block declares a previous-slot head vote its proposer holds, with one support bit; used for view-merge.
- **Height (FG)** - the unit of progress of the EIP-8453 finality gadget; the block that opens a height is its target.
- **`ACLock`** - a fast or slow lock of the available chain with its own expiry slot (after `d36376e`).
- **`EIPXXXX`** - placeholder fork marker for voluntary exits as execution-layer requests.

## 9. Sources

Specifications (all read with `git show <tag>:<path>`; copies under `sources/raw/update-2026-12/pq-spec/`):

- `sources/_clones/cs-pq` `upd-new` `67c1688`: `specs/_features/pq/{beacon-chain,fork-choice,p2p-interface,validator,
  builder,fork}.md`; `specs/_features/eip8453/*` (8 files); `specs/heze/{beacon-chain,fork,p2p-interface,validator}.md`;
  `presets/mainnet/{pq,eip8453,heze}.yaml`; `configs/mainnet.yaml`. Compared with `upd-old` `b73c695` by `git diff`.
- Commits (all `cs-pq`, messages quoted above): `241e84f`, `4619847`, `f21ace4`, `db43ebc`, `c8608e5`, `0a57b5e`,
  `a0d94fd`, `66f143e`, `ea95e82`, `12c1559`, `36dccb5`, `d61d1d6`, `ff45dcf`, `44e4553`, `0ee8a0e`, `a545950`,
  `ce96e03`, `070cfc8`, `9e6a7e4`, `0e087ac`, `2f2bf71`, `3389435`, `02c6914`, `fe2a31b`, `60f3e77`, `3105519`,
  `67c1688`, `4c29678` (21 Nov).
- `sources/_clones/consensus-specs` `master` `upd-old` `a0d94fd`, `upd-new` `02c6914`.
- `sources/_clones/cs-decoupled-consensus` `d36376e`; `sources/_clones/cs-pq-dc` HEAD (`bde2349` line).
- EIPs (`sources/_clones/EIPs`, `upd-new` `b7d5b74`): EIP-8530, EIP-8483, EIP-8526 (copies in `raw/.../eips/`), and
  the updates listed in Section 3.5.

Related notes: `sources/notes/update-2026-12-leanxmss.md` (the leanXMSS instance and recomputed sizes).

## 10. Not verified

- The reasons for removing leaf enforcement beyond the commit messages; the PQ-CL breakout #7 (4 December) recording
  was not available locally and was not read.
- Whether PQ and EIP-8453 may activate at the same epoch.
- Whether `MAX_ATTESTER_SLASHING_SIZE_EIP8453` (4,194,506, unchanged since `241e84f`) is meant to stay; it contains no
  XMSS signature, so the size change does not touch it.
- The EIP-8453 comparison table (Section 3.3) rests on extracted copies diffed by a helper; the main rows (512, 327,
  277, `SLOW_LOCK_WINDOW` 32, `PENDING_FINALITY_WINDOW` 2, `HeadVoteMessage.proof`, fork version, `upgrade_to_eip8453`)
  were rechecked in the files.
- Waggle's header bound (Chapter 34) is the book's derivation re-run with the new number, not a value from the Waggle
  specification.
- The execution-layer EIP updates in Section 3.5 (EIP-7805, 8141, 7906, 8298, 7851, 8425, 6493, 6404 and the Last Call
  moves) come from a helper's reading of the EIPs diff; the EIP-8483, EIP-8530 and EIP-8526 statements were checked in
  the saved copies. Line numbers in Chapter 39 for the EIP-8141 `signatures` list were not collected.
- Why FOCIL left Heze and why Heze requires `0x02` credentials for registration: no reason in the commits or spec text.
- Final request type bytes for EIP-8483 (Heze `0x05`/`0x06` against the EIP's provisional `0x06`/`0x07`).
- Whether the EIP-8483 proof of possession will be resized to 1,556-byte signatures, and how a validator's leaf counter
  accounts for the proof's leaf 0.
