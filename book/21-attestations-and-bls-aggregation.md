# Chapter 21. Attestations on the wire: subnets and BLS aggregation

> **In one paragraph.** In every 12-second slot about 24,600 validators sign a vote, and the proposer of the next
> slot needs those votes in its block. Sending every vote to every node would cost each node about 20 Mbit/s and
> tens of thousands of signature checks per slot. This chapter follows the votes of one slot from signing to
> inclusion: 64 committees, 64 subnets, about 1,024 aggregates on one global topic, and eight compact aggregates in
> the next block. It gives the message counts, bytes and deadlines at every stage, for one node and for the whole
> network. It ends with what replaces this pipeline: from the Izar fork 256 votes per slot travel on one subnet and
> nobody aggregates them. Chapter 28 redoes the same arithmetic with post-quantum signatures.

**You need:** Chapter 2 (BLS signatures), Chapter 14 (committees and what an attestation says), Chapter 16 (the slot
deadlines), Chapters 19-20 (gossipsub). **You will meet again:** Chapter 22 (sync committees and light clients),
Chapter 24 (validator deanonymisation through subnets), Chapters 27, 28 and 31 (the same pipeline without BLS).

## 21.1 The problem: 24,600 votes before the next block

Start with the numbers. On 18 November 2026 mainnet had 786,795 active validators. Every active validator votes
once per epoch, and an epoch has 32 slots. So in each slot

```text
786,795 / 32 = 24,587.3   →   about 24,600 votes per slot
```

Chapter 14 explains what such a vote, an **attestation**, says: a head vote for the fork choice (`beacon_block_root`)
and two checkpoint votes for finality (`source` and `target`), packed in one 128-byte `AttestationData` container and
signed with the validator's BLS key. Here we care about the vote as a network object: who creates it, where it goes,
how large it is, and when it must arrive.

Follow slot N. At t = 0 s Alice proposes a block. The 24,587 validators assigned to slot N wait for that block, or
until t = 4 s, whichever comes first, and then sign. Their votes have two consumers:

1. **Every node's fork choice.** A node that does not hear the votes cannot tell which head the network supports.
2. **The proposer of slot N+1.** Bob builds the next block at about t = 12 s. Votes enter the chain only when a block
   includes them, and only included votes earn rewards and count for finality.

So the requirement is: about 24,600 signed votes, created by validators spread over about 8,000 nodes (8,115
consensus-layer nodes in the ProbeLab crawl of 17 November 2026), must reach Bob within about 8 seconds, and a
summary of them must reach every node. This must work on the home node in Lisbon, with 20 Mbit/s of upload, and it
must survive Mallory, who runs some of the nodes and some of the validators.

The rest of the chapter shows how Ethereum does this. The answer has four stages, and each stage exists because a
simpler design fails at a specific number:

```mermaid
flowchart LR
    S1["<b>stage 1: sign</b><br/>t = 0-4 s<br/>24,587<br/>SingleAttestations<br/>to 64 subnets"]
    S2["<b>stage 2: aggregate</b><br/>t = 4-8 s<br/>~1,024 aggregators<br/>collect committee votes"]
    S3["<b>stage 3: publish</b><br/>t = 8-12 s<br/>~1,024 aggregates<br/>to 1 global topic"]
    S4["<b>stage 4: include</b><br/>t = 12 s<br/>at most 8 on-chain<br/>attestations"]
    S1 --> S2 --> S3 --> S4
```

Each box is one stage with its time in slot N; the arrows give the order. Stage 1 sends the votes to 64 subnet
topics, stage 3 sends the aggregates to one global topic, and in stage 4 the proposer of slot N+1 merges them into at
most 8 on-chain attestations. The count falls at each step: from 24,587 single votes to about 1,024 aggregates, and
then to at most 8.

Before we walk through the stages we need the one tool that makes stages 2 to 4 possible.

## 21.2 The tool: signatures that add up

Chapter 2 introduced **BLS signatures** on the BLS12-381 curve. Ethereum's variant has 48-byte public keys and
96-byte signatures. The property that matters here is **aggregation**: given n signatures by n different keys on the
same message, anyone can add them together and get one 96-byte signature. A verifier adds the n public keys and checks
the one signature against the summed key.

Three facts about this operation drive the whole design.

- **Size does not grow.** The aggregate of 384 signatures is 96 bytes, the same as one signature. What grows is the
  description of *who* signed: a bitfield with one bit per committee member.
- **Aggregation is cheap and needs no cooperation.** Adding signatures is one elliptic-curve point addition per
  signature. Any node can do it, at any time, without talking to the signers. An estimate on ethresear.ch puts the
  aggregation of 10,000 public keys at about 10 ms and the check of the aggregate at about 1 ms ("essentially two
  pairings"). These are estimates, not measurements, but they show the orders of magnitude.
- **Aggregates combine only if their signer sets are disjoint.** If Carol's aggregate contains validators {1, 2} and
  Dave's contains {2, 3}, their sum contains validator 2 twice. A bitfield cannot express "twice", so the two cannot be
  merged into one valid aggregate. Aggregates with disjoint signer sets add up without problems.

The bitfield is called **aggregation bits**. A set bit at position i means "the i-th member of this committee signed".
The verifier needs the committee list to turn bits into public keys, so it must know the committee shuffling for the
slot.

> **Example.** Committee 12 of slot N has 384 members. An aggregator has seen 380 of their votes, all with the same
> `AttestationData`. It sets 380 bits in a 384-bit field and adds 380 signatures into one. The result carries 380
> votes in 128 bytes of data, 96 bytes of signature and 49 bytes of bitfield (384 bits plus one end-marker bit,
> rounded up to whole bytes). Without aggregation the same votes would need 380 × 96 = 36,480 bytes of signatures.

> **Design decision: BLS aggregation as the foundation of attestation traffic**
>
> - **The question.** Which signature scheme should validators use, given that every validator votes every epoch?
>   Decided during the beacon chain design, 2018-2019; shipped at genesis on 1 December 2020.
> - **The options.** (a) An ordinary signature (ECDSA, Ed25519, 64-65 bytes) with every vote carried and checked
>   separately. (b) A smaller voting set, so that individual signatures stay affordable. (c) BLS signatures, whose
>   aggregation turns many votes into one signature and one bitfield.
> - **The choice and the reason.** BLS (c). With aggregation, one message per validator per epoch gives both a fork
>   choice and finality from the whole validator set, and the cost on chain stays one signature per group of equal
>   votes. Gasper's design (Chapter 15), with about 30,000 votes per slot at one million validators, depends on it.
> - **If we had chosen differently.** With (a), a block would carry 24,587 separate signatures for one slot, about
>   24,587 × 64 = 1.57 MB with Ed25519, and every node would check 24,587 signatures per slot to follow the chain.
>   With (b), the chain would have had to cap or rotate validators from the start. This is the road that the first
>   post-quantum fork takes: in PQ Orbit 256 validators vote per slot and every signature stays separate (section
>   21.13). The honest advantage of (a) and (b): no pairing-based cryptography, so nothing that a quantum computer
>   breaks beyond ordinary elliptic curves, and no dependency on one fragile algebraic trick. Chapter 25 explains why
>   that dependency is now the problem.
> - **Status.** Mainnet since genesis (2020-12-01). Its replacement, PQ Orbit (EIP-8558), is Scheduled for the fork
>   Izar since 22 December 2026; Izar has no date (Chapter 31, section 31.6).

## 21.3 Three simple designs that fail

Before the real design, try the obvious ones. Each fails at a number we can compute.

**Naive design 1: one global topic for all votes.** Every validator publishes its vote on one gossipsub topic, and
every node receives and checks every vote. A vote is about 300 bytes on the wire (we derive this in section 21.5).
Gossipsub with mesh degree 8 delivers each message to a node several times: the first copy plus duplicates.
Table 19.3 in Chapter 19 collects the estimates. About four copies (the first one and three duplicates) is ProbeLab's
measured value for small messages and the low end of the range; the corrected model and the one independent
measurement give 7 to 8 copies, the upper bound. This chapter uses four copies throughout, so its per-node figures
are lower estimates. With four copies each node receives

```text
24,587 votes × 297 bytes × 4 copies = 29.2 MB per slot
29.2 MB / 12 s = 2.43 MB/s ≈ 19.5 Mbit/s
```

and forwards about as much. With 8 copies the figure doubles to about 39 Mbit/s. The home node's uplink is 20 Mbit/s.
The votes alone would fill it, before blocks and blob data. Each node would also verify 24,587 BLS signatures per
slot, about 2,050 per second. In 2020 this was more than a hypothetical: before the long-lived subnets existed,
clients subscribed to all subnets as a workaround, and client developers reported that verifying all unaggregated
attestations was "the biggest bottleneck".

**Naive design 2: send every vote directly to the proposer.** Bob alone needs the votes for the block, so why
broadcast them? Three reasons break this. First, nobody knows which node hosts Bob's validator; the network does not
map validator keys to IP addresses, and Chapter 24 shows why publishing that map would be dangerous. Second, if it
were known, Bob's node would receive 24,587 connections or messages in a few seconds, and Mallory would know exactly
whom to flood. Third, every other node also needs the votes for its fork choice; a design that delivers them only to
Bob gives the rest of the network no view of the head.

**Naive design 3: gossip on many small topics, put every vote in the block.** Split the votes over topics so that
each node sees only a part, and let Bob put all votes he receives into the block one by one. This fixes the node load
but moves it into the chain: 24,587 signatures of 96 bytes are 2.36 MB per block, and every node that imports the
block checks 24,587 signatures. It also does not help the fork choice: a node subscribed to 2 of 64 topics sees only
1/32 of the votes before the block arrives.

The real design keeps the good part of design 3, the split into topics, and adds aggregation in the middle: nodes
that see a topic's votes compress them into one aggregate, and only the aggregates go to everybody.

> **Design decision: subnets plus aggregators, instead of one global topic or direct delivery**
>
> - **The question.** How should about 24,600 votes per slot (30,000 at the design assumption of one million
>   validators) reach the next proposer and every node's fork choice? Decided in 2019 with the phase 0 networking
>   specification.
> - **The options.** (a) One global topic for all votes. (b) Direct delivery to the next proposer. (c) Votes on
>   per-committee subnets, then a selected few aggregate each committee and publish the aggregates on one global topic.
>   (d) Tree aggregation in several levels (the research notes say that a tree protocol called Handel was discussed
>   in 2019, but that discussion is not in this book's sources).
> - **The choice and the reason.** (c), a two-stage pipeline. Each node pays full price only for the votes of the
>   subnets it serves, and everybody pays a small price for about 1,024 aggregates. The phase 0 specification
>   motivates the global stage with proofs of selection: without them "the global channel can trivially be spammed".
> - **If we had chosen differently.** (a) costs every node about 19.5 Mbit/s and 2,050 signature checks per second
>   at today's validator count (section 21.3), more than the home node's upload. (b) needs a public map from validators
>   to nodes and gives other nodes no fork-choice input. (d) can need fewer messages, but each extra level adds at
>   least one network delay, and the 4 seconds between the attestation and aggregate deadlines leave room for about one
>   level of aggregation. The cost of (c): two gossip stages inside every slot, and about 1,024 mostly redundant
>   aggregates on the global topic, which today are the largest message count on the network (section 21.8).
> - **Status.** Mainnet since genesis (2020-12-01); unchanged apart from the message types (Electra, 2025).

## 21.4 Committees and subnets

The first split is by committee. Chapter 14 explains how the shuffling assigns every active validator to exactly one
slot and one **committee** per epoch. The number of committees per slot follows from one function in the phase 0
specification:

```python
# phase0/beacon-chain.md
def get_committee_count_per_slot(state, epoch):
    return max(1, min(
        MAX_COMMITTEES_PER_SLOT,                           # 64
        len(get_active_validator_indices(state, epoch))
            // SLOTS_PER_EPOCH // TARGET_COMMITTEE_SIZE,   # // 32 // 128
    ))
```

With 786,795 active validators: 786,795 // 32 = 24,587, and 24,587 // 128 = 192. The cap of 64 applies, so there are
**64 committees per slot**. Mainnet reaches the cap at 32 × 64 × 128 = 262,144 validators; above that, committees
grow instead of multiplying. Today each committee has 24,587 / 64 = 384.2 members, so 384 or 385. A public beacon API
query on 18 November 2026 confirmed 64 committees of 384-385 members.

The second split is by topic. An **attestation subnet** is one of `ATTESTATION_SUBNET_COUNT` = 64 gossipsub topics,
named `beacon_attestation_{subnet_id}`, that carry unaggregated votes. A validator computes its subnet with:

```python
# phase0/validator.md
def compute_subnet_for_attestation(committees_per_slot, slot,
                                   committee_index):
    slots_since_epoch_start = slot % SLOTS_PER_EPOCH
    committees_since_epoch_start = (committees_per_slot
                                    * slots_since_epoch_start)
    return ((committees_since_epoch_start + committee_index)
            % ATTESTATION_SUBNET_COUNT)
```

With 64 committees per slot, `committees_since_epoch_start` is a multiple of 64, so the subnet id equals the
committee index. Committee 12 of every slot uses subnet 12. Each subnet carries exactly one committee in every slot,
so about 384 votes per slot. With fewer than 262,144 validators there would be fewer committees, and the formula
would spread the committees of consecutive slots over different subnets so that all 64 topics stay in use.

A full topic name contains the fork digest (Chapter 19) and the encoding, for example
`/eth2/<fork digest>/beacon_attestation_12/ssz_snappy`.

> **Design decision: 64 attestation subnets**
>
> - **The question.** Into how many topics should the unaggregated votes be split? Fixed in the phase 0 specification
>   (2019) and unchanged since.
> - **The options.** One subnet per committee of a slot (64); fewer and larger subnets (16 or 32); more and smaller
>   ones (128).
> - **The choice and the reason.** 64, equal to `MAX_COMMITTEES_PER_SLOT`. The specification's own rationale is
>   modest: grouping "might provide better stability", and the value is "currently set to be equal to
>   `MAX_COMMITTEES_PER_SLOT` if/until network tests indicate otherwise". The Discord record adds two reasons from
>   December 2019: the subnets were meant to map onto the 64 shards planned at the time, and a 64-bit field "fits into
>   ENR", so a node can advertise its subnets in its record (`attnets`, Chapter 18).
> - **If we had chosen differently.** The load on a node that serves two subnets is 2 × 24,587 / S votes per slot for
>   S subnets. With S = 16: 3,073 votes per slot per node, four times today's 768, and four committees would share
>   each subnet. With S = 128: 384 votes per node, but only about 8,115 × 2 / 128 ≈ 127 backbone nodes per subnet,
>   a thinner mesh that is easier to eclipse, and a 128-bit ENR field. The shards never came (the sharding plan was
>   replaced by data availability sampling, Chapter 23), so the original reason is gone; the number stayed because
>   nothing forced a change. Izar reduces it to 1, because 256 votes per slot need no split (section 21.13).
>   PQ-Gasper, the unscheduled design on the `pq` branch of the specifications, uses 16 (Chapter 28).
> - **Status.** Mainnet since genesis (2020-12-01).

## 21.5 Stage 1: one vote, one message

### 21.5.1 Timing

The honest validator specification tells the validator to sign and publish "when either (a) the validator has
received a valid block from the expected block proposer for the assigned `slot` or (b) `get_attestation_due_ms()`
milliseconds has transpired since the start of the slot -- whichever comes first". On mainnet today
`ATTESTATION_DUE_BPS` = 3333 basis points of the 12,000 ms slot, which rounds to 4,000 ms. So the vote leaves at block
arrival or at t = 4 s. Chapter 16 explains why the deadline sits at one third of the slot.

The validator knows its duty one epoch ahead (`get_committee_assignment(state, next_epoch, ...)`). It uses this
lookahead to make sure its node has peers on the right subnet: it searches discovery for records whose `attnets`
bit for that subnet is set, and confirms with a `GetMetaData` request (Chapter 18). A validator that is not an
aggregator does not need to subscribe. The specification says it "only needs sufficient number of peers on the topic
to be able to publish messages". It publishes through gossipsub's **fanout**: a set of peers on a topic that a node
sends to without joining the topic's mesh (Chapter 19). The specification explains the gossipsub parameter
`fanout_ttl` = 60 s by exactly this use: committees publish once per epoch, each time to a different subnet.

### 21.5.2 The message

Since the Electra fork (Pectra, mainnet 7 May 2025) the vote travels as a `SingleAttestation`:

```python
# electra/beacon-chain.md
class SingleAttestation(Container):
    committee_index: CommitteeIndex   # uint64,  8 bytes
    attester_index: ValidatorIndex    # uint64,  8 bytes
    data: AttestationData             # 128 bytes
    signature: BLSSignature           # 96 bytes
```

`AttestationData` is `slot` (8 bytes), `index` (8 bytes), `beacon_block_root` (32 bytes) and the two checkpoints
`source` and `target` (each an 8-byte epoch plus a 32-byte root). The `index` is always 0 since Electra; from the
Glamsterdam fork it says 0 or 1, and 1 means that the voter saw the payload of the block (Chapter 16). All fields
have fixed size, so the SSZ encoding is exactly 8 + 8 + 128 + 96 = **240 bytes**.

On the wire the message gets three layers (Chapter 19 shows them in detail). The sizes below are our derivation from
the protobuf definitions, for a two-digit subnet number:

```text
SSZ SingleAttestation                              240 B
Snappy block compression                          ~240 B  (192 B are roots
                                                           and a signature)
protobuf Message: data field (tag + length)         +3 B
protobuf Message: topic field (tag + length)        +2 B
  "/eth2/xxxxxxxx/beacon_attestation_12/ssz_snappy" +47 B
protobuf RPC: publish field, frame length prefix    +5 B
                                                  ------
gossipsub frame, per copy                         ≈ 297 B
```

Snappy can shorten the zero bytes of the small integer fields a little, but 192 of the 240 bytes are hashes and a
signature, which do not compress. We use 297 bytes per copy and ignore the transport, encryption and packet headers
below gossipsub. The topic name alone is 47 bytes, a fifth of the payload.

### 21.5.3 Validation before forwarding

Gossipsub nodes check a message before they forward it (Chapter 19). For `beacon_attestation_{subnet_id}` the Electra
specification lists the conditions in order; the most important ones are:

- `[IGNORE]` no other valid attestation was seen for this target epoch and this validator (one vote per epoch);
- `[REJECT]` `data.index` is 0 (from Glamsterdam: 0 or 1); the committee index is in range; the attestation is on the
  correct subnet;
- `[IGNORE]` the voted block has been seen (the message "MAY be queued until block is retrieved");
- `[IGNORE]` the slot is not in the future, and the epoch is the current or the previous one;
- `[REJECT]` the attester is a member of the committee; the signature is valid; the target is an ancestor of the
  voted block.

Each vote therefore costs every receiving node one BLS signature check. `REJECT` lowers the sender's peer score;
`IGNORE` only drops the message (Chapter 20).

> **Common mistake.** "An unaggregated attestation is gossiped to the whole network." It is not. It lives on one of
> 64 subnets, and only nodes subscribed to that subnet receive it. A typical node sees about 768 of the 24,587 votes
> of a slot. Everything else it learns about the votes comes from aggregates.

> **Design decision: a separate network type for one vote (`SingleAttestation`)**
>
> - **The question.** EIP-7549 (Electra) moved the committee index out of the signed `AttestationData`, so that votes
>   of different committees with equal data can be aggregated on chain (section 21.9). How should a single vote
>   travel after that change? Decided in October 2024 (consensus-specs PR #3900), shipped in Electra.
> - **The options.** (a) Keep the old form: an `Attestation` whose `aggregation_bits` has exactly one bit set, now
>   with a 64-bit `committee_bits` field. (b) A new network-only container that names the committee and the validator
>   directly.
> - **The choice and the reason.** (b). The pull request argued that "placing the validator index directly in the
>   attestation allows verifying the signature without computing a shuffling - this closes a loophole where clients
>   either must drop attestations or risk being overwhelmed by shuffling computations". A fixed-size container also
>   allows strict size limits and removes the need to interpret bits against a committee.
> - **If we had chosen differently.** With (a) the message would be 4 + 128 + 96 + 8 + 49 = 285 bytes instead of
>   240, about 1.1 MB more unique bytes per slot network-wide (24,587 × 45 bytes), and every node would need the
>   committee shuffling before it could find the signer's public key. An attacker could send votes for a rarely used
>   state and force that work. Option (a) had one advantage: the same type on the wire and on chain, so less code.
> - **Status.** Mainnet since Electra (2025-05-07). A specification fix in October 2026 (PR #5768) made the text
>   compute the subnet from `committee_index`.

## 21.6 Who listens on a subnet: the backbone

A vote published through fanout reaches its subnet only if enough nodes are *subscribed* to that subnet and form a
healthy mesh. The validators of committee 12 change every slot, and aggregators subscribe only for their slot. So
somebody must stay on subnet 12 all the time. In the specification's words, phase 0 "does not have shards and thus
does not have Shard Committees, there is no stable backbone to the attestation subnets". The repair is a set of
**long-lived subnets**: subscriptions that a node keeps for many hours, independent of its duties. Together these
subscriptions form the **subnet backbone**.

Today the rule is per node, not per validator. Every beacon node, with or without validators, subscribes to
`SUBNETS_PER_NODE` = 2 subnets computed from its node ID:

```python
# phase0/p2p-interface.md (abridged)
def compute_subscribed_subnet(node_id, epoch, index):
    prefix_bits = 6                        # ceillog2(64) + 0 extra bits
    node_id_prefix = node_id >> (256 - prefix_bits)   # top 6 bits
    node_offset = node_id % 256            # EPOCHS_PER_SUBNET_SUBSCRIPTION
    permutation_seed = sha256(
        uint_to_bytes(Uint64((epoch + node_offset) // 256)))
    permutated_prefix = compute_shuffled_index(
        node_id_prefix, 64, permutation_seed)
    return (permutated_prefix + index) % 64           # index = 0, 1
```

The two subnets are adjacent (`p` and `p + 1`). They rotate every 256 epochs, 256 × 6.4 min ≈ 27.3 hours, and the
`node_offset` spreads the rotations so that not all nodes switch in the same epoch. Anybody can compute which subnets
a given node ID should serve. The node also sets the two bits in the `attnets` field of its record and its
`MetaData`, so that others can find it (Chapter 18).

How thick is the backbone? With 8,115 consensus-layer nodes (17 November 2026) and 2 subnets each:

```text
8,115 nodes × 2 subnets / 64 subnets ≈ 254 backbone nodes per subnet
```

Some nodes subscribe to all 64 subnets (a reviewer of consensus-specs PR #3545 speaks of "subscribe-all-subnets
nodes"), and each slot's aggregators join for a short time. The sources give no current count of such nodes, so take
254 as the floor.

> **History.** At genesis the rule was per validator: each validator picked `RANDOM_SUBNETS_PER_VALIDATOR` = 1 random
> subnet for 256 to 512 epochs and advertised it. Before that rule worked in practice, clients in early 2020
> subscribed to every subnet, and verifying every unaggregated vote became their main bottleneck. Random
> subscriptions also had a privacy motive: a client developer noted in 2020 that it was "very easy to identify
> validating nodes by their attestation subnetwork subscriptions". Consensus-specs PR #3312 (Age Manning, merged
> 10 May 2023) replaced the rule with the node-ID backbone above.

> **Design decision: a deterministic per-node backbone instead of random per-validator subscriptions**
>
> - **The question.** Who keeps every subnet populated, and how is that checked? Changed in 2023 (PR #3312), after
>   two and a half years of the genesis rule.
> - **The options.** (a) Random long-lived subnets per validator (genesis). (b) A fixed number per node, derived from
>   the node ID. (c) A pure node-ID-prefix mapping, so that discovery can search the DHT by prefix (PR #3545, closed
>   unmerged in 2024). (d) Every node subscribes to everything.
> - **The choice and the reason.** (b). The pull request argued that "there currently is no way to enforce validators
>   to subscribe to long-lived subnets"; a node-ID rule can be checked by anybody, is tunable through one constant,
>   removes the extra load on nodes with many validators, and could one day let the `attnets` field go. Its crawl of
>   4,200 mainnet nodes found 45% "not subscribed to any long-lived subnets" and 7% "subscribed to 64 or more".
> - **If we had chosen differently.** Under (a) the backbone depended on honest reporting: nearly half of the nodes
>   served nothing, and a node with 1,000 validators served all 64 subnets and carried 32 times the load of a node
>   with 2. Under (c), reviewers worried that pure prefixes make it easier to grind node IDs that capture one subnet.
>   (d) is naive design 1 of section 21.3. The cost of (b): about 254 nodes per subnet instead of the roughly 500
>   that PR #3312 counted under (a), every non-validating node now pays for two subnets, and the mapping is known in
>   advance, which the PR itself lists as a possible new denial-of-service vector.
> - **Status.** Mainnet since 2023 (client releases after the spec merge of 2023-05-10). Down-scoring of nodes that
>   do not follow the rule was deferred to "a subsequent hard fork" and is not specified.

## 21.7 Stage 2: who aggregates

### 21.7.1 Selection by lottery

Of the 384 members of committee 12, about 16 become **aggregators**: validators that subscribe to the committee's
subnet, collect its votes and publish an aggregate. Nobody appoints them. Each member runs a private lottery:

```python
# phase0/validator.md
def get_slot_signature(state, slot, privkey):
    domain = get_domain(state, DOMAIN_SELECTION_PROOF,
                        compute_epoch_at_slot(slot))
    return bls.Sign(privkey, compute_signing_root(slot, domain))

def is_aggregator(state, slot, index, slot_signature):
    committee = get_beacon_committee(state, slot, index)
    # today: 384 // 16 = 24
    modulo = max(1, len(committee) // TARGET_AGGREGATORS_PER_COMMITTEE)
    return bytes_to_uint64(sha256(slot_signature)[0:8]) % modulo == 0
```

The validator signs the slot number. The signature, called the **selection proof**, is hashed, and the validator is an
aggregator if the first 8 bytes of the hash are divisible by `modulo`. Two properties of BLS make this a fair lottery:

- **Only the validator can compute it.** The signature needs the private key, so nobody else knows in advance who
  will aggregate. Mallory cannot target the aggregators of committee 12 before they act.
- **The result is unique and verifiable.** A BLS signature on a given message is deterministic: each key has exactly
  one valid signature on the slot. So a validator cannot try several signatures until one wins, and anybody can check
  the claim with the public key. A function with these properties is called a **verifiable random function (VRF)**;
  the BLS signature serves as one here.

The arithmetic for today's committees:

```text
modulo = 384 // 16 = 24          P(a member is selected) = 1/24
expected aggregators per committee = 384 / 24 = 16
P(no aggregator in a committee) = (23/24)^384 ≈ 8.0 × 10⁻⁸
committees per epoch = 64 × 32 = 2,048
expected committees without aggregator
        = 2,048 × 8.0 × 10⁻⁸ ≈ 1.6 × 10⁻⁴ per epoch
        → about one every 6,100 epochs ≈ 27 days
aggregator duties per epoch = 786,795 / 24 ≈ 32,800  → about 1,024 per slot
```

These numbers assume that every selected aggregator is online and honest. If one third of the validators are offline
or controlled by Mallory, a committee has no honest, online aggregator with probability
(1 - (2/3)/24)^384 ≈ 2.0 × 10⁻⁵, which means about 2,048 × 2.0 × 10⁻⁵ ≈ 0.04 committees per epoch: one committee's
votes lost about every 24 epochs (2.6 hours). If half are offline, it becomes 0.63 committees per epoch.

### 21.7.2 Collecting and aggregating

The selected validator's node subscribes to the subnet during the lookahead, so it is in the mesh when the votes
arrive. From block arrival (or t = 4 s) until the aggregate deadline it receives the committee's votes: about 384
unique messages, each in about four copies. It groups them by `AttestationData`. Honest validators that saw the same
block have identical data. At `get_aggregate_due_ms()`, which is `AGGREGATE_DUE_BPS` = 6667 basis points of the slot,
**8,000 ms**, it takes its best group, ORs the bits and adds the signatures:

```python
# phase0/validator.md
def get_aggregate_signature(attestations):
    signatures = [attestation.signature for attestation in attestations]
    return bls_aggregate_signatures(signatures)
```

`bls_aggregate_signatures` calls `bls.Aggregate` and returns `None` in one rare case: the sum is the point at
infinity, because the signers' public keys cancel out. No verifier accepts such an aggregate, so the validator does
not publish it.

For 384 votes this is 383 point additions. Compared with the network time on either side, the computation cost is
close to zero. Remember this: post-quantum signatures have no such step. PQ Orbit drops the stage (section 21.13), and
the designs that keep it replace the additions by a proof that takes seconds (Chapter 28).

> **Design decision: secret self-selection of aggregators**
>
> - **The question.** How are the aggregators of a committee chosen, so that the global topic is not flooded and the
>   aggregators cannot be attacked in advance? Decided in the phase 0 design (2019).
> - **The options.** (a) Anyone may aggregate and publish. (b) A public, deterministic list per committee, computed
>   from the state. (c) A private lottery with a publicly verifiable proof, based on the unique BLS signature.
> - **The choice and the reason.** (c). The specification gives two reasons. First, "the dominant strategy for an
>   individual validator is to always broadcast an aggregate containing their own attestation to the global channel";
>   with 384 members per committee that would be 24,587 aggregates per slot on the global topic. Second, "an
>   attacker can create any number of honest-looking aggregates", so "without some sort of proof of selection as an
>   aggregator, the global channel can trivially be spammed". The proof is the slot signature, checked during gossip
>   validation. Privacy comes on top: the result is unknown until the aggregator publishes.
> - **If we had chosen differently.** (a) puts up to 24,587 aggregates of about 555 bytes on the global topic per
>   slot, about 54.6 MB per node with four copies, and gives Mallory unlimited valid-looking traffic. (b) is cheap to
>   verify and needs no signature in the message, but Mallory learns the aggregators of every committee an epoch in
>   advance and can flood their nodes during their slot. Option (b) is what PQ-Gasper uses on the `pq` branch
>   (`AGGREGATORS_PER_COMMITTEE` = 4 sampled by balance), because a hash-based signature is not unique and cannot
>   serve as a lottery ticket (Chapter 28). PQ Orbit has no aggregators at all.
> - **Status.** Mainnet since genesis (2020-12-01). Note: the text of EIP-7251 (Electra) says that it "changes the VRF
>   lottery to consider weight", but the Electra specification does not modify `is_aggregator`; the lottery still
>   counts validators, not balance.

> **Design decision: about 16 aggregators per committee**
>
> - **The question.** How many aggregators should each committee expect? Set in phase 0 as
>   `TARGET_AGGREGATORS_PER_COMMITTEE` = 16.
> - **The options.** Any target; the table below compares 1, 4, 16 and 64 at today's committee size of 384.
> - **The choice and the reason.** 16, for redundancy against offline and malicious aggregators. The specification
>   gives no derivation. A specification author remarked in 2020 that the probability that nobody is selected had been
>   checked and "wasn't particularly significant to worry about".
> - **If we had chosen differently.**
>
>   Table 21.1 - Aggregator target versus risk and load (384-member committees, all members online)
>
>   | Target | Modulo | P(no aggregator) | Committees lost per epoch | Aggregates per slot |
>   |---|---|---|---|---|
>   | 1 | 384 | 0.37 | 752 | 64 |
>   | 4 | 96 | 0.018 | 37 | 256 |
>   | 16 | 24 | 8.0 × 10⁻⁸ | 0.00016 | 1,024 |
>   | 64 | 6 | 3.9 × 10⁻³¹ | ≈ 0 | 4,096 |
>
>   With a target of 4, about 37 of 2,048 committees per epoch would lose their votes even with every validator
>   online. With 64, the global topic would carry four times today's load. The honest case for fewer: the 1,024
>   aggregates are the largest message count on the network (section 21.8), and most of them repeat each other, so
>   a target near 8 (P ≈ 3 × 10⁻⁴, 0.6 committees lost per epoch) would halve that load at a visible cost in lost votes.
> - **Status.** Mainnet since genesis (2020-12-01); the role ends at Izar. PQ-Gasper, which is not scheduled, uses 4
>   sampled aggregators per committee (Chapter 28).

## 21.8 Stage 3: the global aggregate topic

### 21.8.1 The message

At t = 8 s about 1,024 aggregators publish on one topic, `beacon_aggregate_and_proof`, to which nodes normally
subscribe (the specification says "subscribing nodes (typically validators)"). The message wraps the aggregate in two
signatures:

```python
# electra/validator.md, electra/beacon-chain.md
class SignedAggregateAndProof(Container):
    message: AggregateAndProof
    signature: BLSSignature            # aggregator's signature

class AggregateAndProof(Container):
    aggregator_index: ValidatorIndex
    aggregate: Attestation
    selection_proof: BLSSignature      # the lottery ticket of section 21.7

class Attestation(Container):
    aggregation_bits: AggregationBits  # Bitlist, one bit per committee member
    data: AttestationData
    signature: BLSSignature            # the aggregate of up to 384 signatures
    committee_bits: CommitteeBits      # Bitvector[64]; exactly one bit set on the wire
```

Its size, counted field by field for a 384-member committee (variable-size fields cost a 4-byte offset in SSZ):

```text
SignedAggregateAndProof: offset 4 + signature 96                       100 B
  AggregateAndProof: aggregator_index 8 + offset 4 + selection_proof 96  108 B
    Attestation: offset 4 + data 128 + signature 96 + committee_bits 8   236 B
      aggregation_bits: 384 bits + 1 end bit = 385 bits → 49 bytes        49 B
                                                                       -------
SSZ total                                                                493 B
gossipsub frame (topic "/eth2/xxxxxxxx/beacon_aggregate_and_proof/ssz_snappy"
                 = 52 B, plus tags, lengths, prefix)                   ≈ 555 B
```

Three BLS signatures, 288 bytes, make up 58% of the 493 bytes. One aggregate stands for up to 384 votes, so the
global topic carries about 1.3 bytes per vote, against 240 bytes per vote on the subnets.

### 21.8.2 Validation

The Electra specification checks, in order (abridged):

- `[REJECT]` `data.index` is 0 (from Glamsterdam: 0 or 1) and exactly one bit is set in `committee_bits`;
- `[IGNORE]` no valid aggregate with a superset of these aggregation bits has been seen for this `AttestationData`;
- `[IGNORE]` this is the first valid aggregate for this target epoch from this aggregator;
- `[IGNORE]` the voted block has been seen (MAY be queued); the slot is not in the future and the epoch is the
  current or the previous one;
- `[REJECT]` committee index in range; bitfield length equals committee size; at least one participant;
- `[REJECT]` `is_aggregator` holds for the selection proof; the aggregator is a member of the committee;
- `[REJECT]` the selection proof, the aggregator signature and the aggregate signature are valid;
- `[REJECT]` the target is an ancestor of the voted block.

So each new aggregate costs **three BLS verifications**: the selection proof, the aggregator's signature, and the
aggregate signature, for which the node first adds up to 384 public keys. For 1,024 aggregates that is 3,072
verifications per slot, plus about 768 for the votes on the node's own two subnets.

The superset rule matters for bandwidth. If Carol's aggregate for committee 12 has bits {1..380} and Dave's arrives
later with bits {1..379}, the node ignores Dave's and does not forward it. But two aggregates with *different*
bitfields, such as {1..380} and {1..379, 381}, both pass, because neither contains the other. And gossipsub cannot
remove repeats on its own: its message ID is a hash of the content (Chapter 19), and two aggregates of the same votes
by different aggregators carry different signatures, so their IDs differ. A client developer summarised it in 2024:
"As soon as we add a signature, then the messages are unique and gossipsub cannot de-duplicate them (this is an
annoying thing that is currently happening on the aggregate topics)."

### 21.8.3 What it costs a node

If every aggregate reaches every node (an upper bound, because the superset rule stops some of them), the home node
receives per slot:

```text
unique:        1,024 aggregates × 555 B = 568 kB
with copies:   × 3 to 4 copies          = 1.7 to 2.3 MB per slot
averaged:      2.3 MB / 12 s            ≈ 190 kB/s ≈ 1.5 Mbit/s
```

Three to four copies is the measured range for small messages (Table 19.3). At the upper bound of 7 to 8 copies the
same aggregates cost 4.0 to 4.5 MB per slot, about 3 Mbit/s on average.

The traffic is not spread over the slot: it starts at t = 8 s and must be done before t = 12 s, so the real rate in
those seconds is about three times the average. The measurements agree with the order of magnitude. ProbeLab's
gossipsub traces on the Holesky test network (2024) found that `beacon_aggregate_and_proof` made up "over 90% of the
tracked unique messages" at their node.

There is a second, less visible cost: the lazy gossip of Chapter 19. At every heartbeat (0.7 s) a node sends
`IHAVE` messages that list the 20-byte IDs of recent messages to some peers outside the mesh. The libp2p gossipsub
v1.1 specification suggests a gossip factor of 0.25 (one quarter of the eligible peers); Ethereum's specification
does not fix it. For an estimate, take a node with 100 peers, all subscribed to the global topic, 8 of them in the
mesh. It announces each ID in 3 heartbeats (`mcache_gossip` = 3) to about 0.25 × 92 = 23 peers:

```text
3 heartbeats × 23 peers × 20 B = 1,380 B of IHAVE per aggregate,
more than the 555-byte aggregate itself;  × 1,024 = 1.4 MB per slot
```

This is our estimate, not a specified value. ProbeLab measured that `IHAVE` messages used 23% of a node's total
bandwidth (Holesky, 2024, a node with about 250 peers). The point for later chapters: lazy gossip costs per message,
not per byte. Many small messages are expensive even when each one is small. The gossipsub v1.2 `IDONTWANT` message
does not help here: the go-libp2p implementation does not send it for messages under 1 KB.

> **Design decision: gossip complete signed votes, not the data and the signatures separately**
>
> - **The question.** All honest votes of a committee carry the same 128-byte `AttestationData`. Should the network
>   send it once and then only signatures? Proposed on ethresear.ch (post 19157) and discussed in March-April 2024.
> - **The options.** (a) Keep complete signed messages on every topic. (b) Gossip `AttestationData` separately and
>   send signatures that refer to it. The proposer claimed attestations were "responsible for 90% of the traffic" and
>   that the change "would halve attestation's related traffic".
> - **The choice and the reason.** (a), no change. Client developers objected that a signature without its data
>   cannot be checked, so the node must wait for the second message: "Need a DA layer for the signed messages ...
>   Need some anti-dos mechanism ... Definitely more complex on a critical time path". Another reply explained that
>   today a node can "get them, check if they are good to send to others, then immediately send them", which happens
>   "95+% of the time", and that coupling two topics in the propagation rules has no precedent. In short: "You
>   tradeoff bandwidth for increased latency."
> - **If we had chosen differently.** With (b), each subnet would carry one 128-byte data message plus about 384
>   messages of a 96-byte signature, an 8-byte validator index and a short reference to the data, so roughly half
>   the payload bytes per vote, as the proposal said. But
>   every vote whose data message arrived late would wait, or be dropped, and an attacker could send signatures that
>   refer to data nobody has. Note what (b) does not change: the message count, which drives the `IHAVE` overhead and
>   the per-message processing.
> - **Status.** Rejected for the BLS design (2024). Two related ideas came back in 2026. "Bundled Attestation
>   Propagation" removes duplicate bytes on the subnets (EIPs pull request #11905, open on 23 December 2026). In
>   EIP-8243, one operator sends one batch for several of its validators (Draft, declined for Hegotá). PQ Orbit with its
>   256 votes per slot makes both less urgent.

## 21.9 Stage 4: into the block

### 21.9.1 The proposer's merge

Bob, the proposer of slot N+1, has listened to the global topic since t = 8 s. Before he builds his block at about
t = 12 s, he holds about 64 groups of aggregates, one group per committee. Before Electra, a block carried up to
`MAX_ATTESTATIONS` = 128 attestations, each for one committee. That is two slots' worth of committees, and the same
`AttestationData` appeared 64 times per slot, once per committee, because the committee index was inside the signed
data.

EIP-7549 (Electra) took the committee index out of the signed data. Now votes of different committees with equal data
are signatures on the same message, so they aggregate. Within each committee Bob picks the aggregate with the best
coverage (the specification leaves the choice to the client; overlapping aggregates cannot be added, section 21.2).
Across committees the signer sets are disjoint by definition, so he merges them:

```python
# electra/validator.md (abridged)
def compute_on_chain_aggregate(network_aggregates):
    def first_committee(a):
        return get_committee_indices(a.committee_bits)[0]
    aggregates = sorted(network_aggregates, key=first_committee)
    aggregation_bits = AggregationBits()
    for a in aggregates:              # concatenate the committees' bitfields
        for b in a.aggregation_bits:
            aggregation_bits.append(b)
    signature = bls_aggregate_signatures(
        [a.signature for a in aggregates])
    if signature is None:             # the sum is the point at infinity
        return None
    committee_indices = [first_committee(a) for a in aggregates]
    committee_bits = [i in committee_indices
                      for i in range(MAX_COMMITTEES_PER_SLOT)]
    return Attestation(aggregation_bits, aggregates[0].data,
                       signature, committee_bits)
```

A block now carries at most `MAX_ATTESTATIONS_ELECTRA` = 8 attestations. When all honest validators of slot N voted
for the same head, one of them covers the whole slot:

```text
aggregation_bits: 24,587 bits + 1 end bit → 3,074 bytes
Attestation: offset 4 + data 128 + signature 96 + committee_bits 8
             + aggregation_bits 3,074 = 3,310 B
before Electra, the same votes: 64 × (4 + 128 + 96 + 49) = 64 × 277 = 17,728 B
```

The other seven places hold votes with different data: votes for a different head, late votes of earlier slots, or
votes whose aggregates arrived late. To check one included attestation, a node adds up to about 24,600 public keys and
verifies one aggregate signature. The EIP-7549 text gives the motivation in its own terms: before the change, at
least ⌈32 × 64 × 2/3⌉ = 1,366 attestations had to be verified to see two thirds of an epoch's votes, which made
proofs of Casper FFG expensive, in particular inside zero-knowledge circuits.

> **Design decision: aggregate across committees only in the block (EIP-7549)**
>
> - **The question.** Votes of 64 committees in one slot are mostly identical except for the committee index. Where
>   should they be combined? Decided for Electra; mainnet since 7 May 2025.
> - **The options.** (a) Never combine across committees (phase 0 to Deneb). (b) Combine in the block only: network
>   aggregates stay per committee, the proposer merges them. (c) Add a third network stage that merges committees
>   before the proposer.
> - **The choice and the reason.** (b). EIP-7549's goal was fewer signature verifications for consensus rules and
>   proofs, and moving the index out of the signed data was enough for that. Network aggregates stay per committee
>   because each aggregator sees only its own subnet: the Electra gossip rules require exactly one bit in
>   `committee_bits`.
> - **If we had chosen differently.** With (a), the block spends 17,728 bytes instead of 3,310 on one slot's votes,
>   and a verifier needs 64 pairing checks instead of 1. With (c), the network would need one more gossip round inside
>   a 12-second slot that has no free time (section 21.11). The cost of (b): `AttestationData.index` lost its meaning
>   (Glamsterdam gives it a new one), and the network needed the new `SingleAttestation` type (section 21.5).
> - **Status.** Mainnet since Electra (2025-05-07).

### 21.9.2 Deadlines after the slot

Inclusion has its own clock. `MIN_ATTESTATION_INCLUSION_DELAY` = 1, so slot N's votes can enter the chain from block
N+1 on. Since Deneb (EIP-7045, March 2024) they can be included until the end of the next epoch, and the gossip window
follows: attestations of the current or the previous epoch propagate. The reward rules (Altair, modified in Deneb)
make speed count:

- the **head** part of the vote is rewarded only with inclusion delay 1, that is, in the next block;
- the **source** part needs a delay of at most √32 → 5 slots (`integer_squareroot(SLOTS_PER_EPOCH)`);
- the **target** part needs inclusion within the window.

So the real deadline for full rewards is block N+1. A study of mainnet data in July 2024 found that 95.85% of
attestations were included in the next slot and about 1.2% one slot later. If block N+1 is missed, the votes wait for
N+2 and lose the head reward.

The fork choice does not wait for the block. Each node also feeds the attestations it receives by gossip, the
aggregates and the votes on its own subnets, into its fork choice. The specification only adds a delay:
"Attestations can only affect the fork choice of subsequent slots", so slot N's votes count from slot N+1.

### 21.9.3 Consolidation: fewer validators, fewer votes

EIP-7251, also in Electra, raised the maximum effective balance from 32 ETH to `MAX_EFFECTIVE_BALANCE_ELECTRA` =
2,048 ETH, so that one operator can merge many 32-ETH validators into one. One aim, in the EIP's words, is "reducing
the number of P2P messages over the network, the number of BLS signatures that need to be aggregated each epoch". Each
vote's weight in the fork choice and in finality is its effective balance, so a consolidated validator still sends one
240-byte message per epoch. The EIP recorded "over 830,000 validators" in October 2023; the reference count of
November 2026 is 786,795. Then the decline became fast: on 23 December 2026 the beacon API showed 679,424 active
validators, so 21,232 votes per slot, 14 % less than the numbers of this chapter. The sources do not separate how much
of the difference comes from consolidation and how much from exits, so this book does not claim a number.

### 21.9.4 Evidence against double voters, and why it pauses

A block carries one more object made of votes. A validator that signs two conflicting votes can be punished
(Chapter 15). The evidence is an `AttesterSlashing`: two conflicting votes, each with the list of its signers and one
aggregate signature. It travels on the global topic `attester_slashing`, and a block holds at most
`MAX_ATTESTER_SLASHINGS_ELECTRA` = 1 of them.

Here the aggregate signature becomes a risk. The verifier adds the public keys of all listed validators and checks the
signature against that one sum. Whoever finds the private key of the sum can forge a vote in the name of all of them,
and section 24.4.6 follows this attack. EIP-8560 therefore stops the evidence from the Glamsterdam fork
until Izar: a node `IGNORE`s every message on the `attester_slashing` topic, and it `REJECT`s a block that contains an
attester slashing. The votes themselves do not change. Izar allows the evidence again, because there each listed
validator has its own signature.

## 21.10 The second pipeline: sync committees

The Altair fork (27 October 2021) added a smaller, faster pipeline for light clients, which Chapter 22 explains. A
**sync committee** is a group of `SYNC_COMMITTEE_SIZE` = 512 validators that signs the head block root in every slot
for a period of `EPOCHS_PER_SYNC_COMMITTEE_PERIOD` = 256 epochs (about 27 hours). Its network shape copies the
attestation pipeline at a smaller scale:

Table 21.2 - The sync committee pipeline per slot

| Stage | Message | SSZ size | Count per slot | Deadline |
|---|---|---|---|---|
| sign | `SyncCommitteeMessage` (slot, block root, validator index, signature) on `sync_committee_{subnet_id}`, 4 subnets of 128 positions | 144 B | up to 512 | block arrival or 4 s |
| aggregate | `SignedContributionAndProof` on `sync_committee_contribution_and_proof` | 360 B | about 64 (16 per subnet) | 8 s |
| include | `SyncAggregate` in the block: `Bitvector[512]` + one signature | 64 + 96 = 160 B | 1 | next block |

The aggregator lottery is the same idea with `TARGET_AGGREGATORS_PER_SYNC_SUBCOMMITTEE` = 16:
`modulo = max(1, 512 // 4 // 16) = 8`. Framed for gossip, the 512 messages are about 512 × 196 B ≈ 100 kB per slot
network-wide in unique bytes and the 64 contributions about 64 × 433 B ≈ 28 kB. Members know their duty 256 epochs
ahead, advertise the subnet in the `syncnets` record field, and join a few epochs before their period starts. Without
aggregation, light clients would need 512 signatures and 512 × 96 = 49,152 bytes per slot instead of 160 bytes. This
pipeline ends at Izar: "Sync committees are removed in Izar, and with them the light client protocol"
(`specs/izar/p2p-interface.md`; Chapter 22, section 22.11).

## 21.11 The full ledger of one slot

We now have every piece. This section puts them together: first the clock, then one node, then the whole network.
All counts use the reference numbers: 786,795 validators, 8,115 consensus-layer nodes, mesh degree 8 with about four
copies of each message received (one first copy and about three duplicates). Four copies is the low end of Table 19.3
(Chapter 19); 7 to 8 copies is the upper bound, and it would roughly double every "with copies" figure below.

### 21.11.1 The clock

```mermaid
%%{init: {"gantt": {"fontSize": 14, "sectionFontSize": 14, "barHeight": 24, "leftPadding": 110}}}%%
gantt
    dateFormat x
    axisFormat %s s
    tickInterval 1second
    title Slot N (12 s, mainnet, Fulu)
    section Proposer
    Alice proposes block N                      :milestone, 0, 0
    block gossip, most nodes have it at 1-2 s   :0, 2000
    section Attesters
    stage 1 - attesters sign, votes on 64 subnets :1000, 4000
    ATTESTATION_DUE (3333 bps) - last votes leave :crit, milestone, 4000, 4000
    section Aggregators
    stage 2 - aggregators collect the votes     :1000, 8000
    AGGREGATE_DUE (6667 bps)                    :crit, milestone, 8000, 8000
    stage 3 - about 1,024 aggregates to every node :8000, 12000
    section Next block
    Bob includes at most 8 attestations in block N+1 :milestone, 12000, 12000
```

Time runs from left to right, in seconds from the start of slot N. A bar is a stage of the pipeline or the block's
gossip; a diamond is a moment, and the two deadlines stand out from the other diamonds. The bars of stages 1 and 2
start when most nodes have the block, between seconds 1 and 2; the picture starts them at second 1. Stage 1 ends when
the last votes leave at 4 s; the aggregators collect from block arrival until 8 s (Section 21.7.2).

Each stage owns about 4 seconds, and each consists mostly of network time. The compute steps are short: signing one
message, adding 384 signatures, merging 64 aggregates. Measurements fill in the picture:

- Blocks: a ProbeLab study with data from June 2024 found 98% of blocks arriving before the 4-second mark; a mainnet
  study of July 2024 saw most blocks first between second 1 and 2.
- Votes: the same July 2024 study found that "80% of the attestations are seen 5 seconds into the slot", and that a
  block first seen at t = 4 s "will likely miss out on at least ~40% of all possible attestations".
- The whole pipeline: a client developer, citing Xatu data in an ethresear.ch discussion of 2025, put broadcast plus
  aggregation of about 35,000 attestations at about 6 s, adding that "newer data points to better numbers".

In the same discussion Vitalik Buterin described the general pattern: aggregation takes about log_C(number of
validators) network rounds, where C is "how many signatures can be safely simultaneously broadcasted within a single
subnet", with realistic C "in the hundreds or low thousands". With C ≈ 384 and 24,587 votes per slot,
log₃₈₄(24,587) ≈ 1.7, so two rounds: the subnet round and the global round. That is the pipeline of this chapter.

> **Status (23 December 2026).** The Gloas fork (ePBS, Chapter 16) moves the deadlines to `ATTESTATION_DUE_BPS_GLOAS`
> = 2500 (3 s) and `AGGREGATE_DUE_BPS_GLOAS` = 5000 (6 s), so stage 1 and stage 2 each lose one second and the payload
> uses the second half of the slot. Gloas is the consensus part of Glamsterdam: on Sepolia since 6 October and on Hoodi
> since 15 December 2026, Scheduled for mainnet on 26 January 2027. The message counts and sizes of this chapter do not
> change. A vote for the block of its own slot always has `data.index` = 0, so the votes of a normal slot still merge
> into one on-chain attestation.

### 21.11.2 One node

Take the home node in Lisbon: no aggregation duty in this slot, two backbone subnets, subscribed to the global
aggregate topic, about 100 peers.

Table 21.3 - Attestation traffic of the home node in one slot (derived)

| Item | Unique messages | Unique bytes | Received, ~4 copies | BLS verifications |
|---|---|---|---|---|
| votes on 2 backbone subnets | 2 × 384 = 768 | 768 × 297 B = 228 kB | 912 kB | 768 |
| aggregates, global topic | 1,024 | 1,024 × 555 B = 568 kB | 1.7-2.3 MB (upper bound) | 3 × 1,024 = 3,072 |
| sync contributions | 64 | 64 × 433 B = 28 kB | 111 kB | 3 × 64 = 192 |
| own validator's vote (sent) | 1 per epoch | 297 B | - | - |
| `IHAVE` announcements (sent, estimate) | - | - | about 1.4 MB for aggregates | - |
| **total received** | **about 1,860** | **about 824 kB** | **about 3.3 MB** | **about 4,030** |

Averaged over 12 s, 3.3 MB is about 2.2 Mbit/s inbound for attestation traffic, and the node sends a similar amount,
because every copy received by one node was sent by another. With the upper bound of 7 to 8 copies (Table 19.3) it
becomes about 5.8 to 6.6 MB per slot, 3.8 to 4.4 Mbit/s. That fits on the 20 Mbit/s uplink, but the traffic comes
in bursts: subnet votes mostly between seconds 1 and 5, aggregates between seconds 8 and 12. The ProbeLab measurement
of available bandwidth (December 2024) found a mean of 18-23 Mbit/s during seconds 1-4 of the slot, 9-13% less than
in the rest of the slot, because the block uses the same seconds.

If one of the node's validators is an aggregator in this slot, the node joins one more subnet for the slot:
+384 votes, +456 kB with copies, +384 verifications, and it publishes one aggregate.

> **Try it.** The arithmetic of this table fits in a few lines of Python. Change the inputs (validators, nodes,
> copies) and see how the load moves.
>
> ```python
> V, NODES, COPIES = 786_795, 8_115, 4   # validators, nodes, copies
> per_slot = V // 32                      # attestations per slot
> committees = max(1, min(64, V // 32 // 128))
> size = per_slot // committees           # members per committee
> aggs = committees * 16                  # expected aggregates per slot
> SA, AGG = 297, 555                      # framed bytes per message
> home = 2 * size * SA * COPIES           # home node, 2 subnets
> glob = aggs * AGG * COPIES              # global aggregate topic
> print(f"attestations/slot {per_slot}, committees {committees},"
>       f" size {size}")
> print(f"aggregates/slot {aggs}")
> print(f"home node: subnets {home/1e3:.0f} kB/slot,"
>       f" aggregates {glob/1e3:.0f} kB/slot")
> print(f"home node total {(home+glob)*8/12/1e6:.2f} Mbit/s"
>       " averaged over the slot")
> print("one global topic instead:"
>       f" {per_slot*SA*COPIES*8/12/1e6:.1f} Mbit/s")
> ```
>
> Output:
>
> ```text
> attestations/slot 24587, committees 64, size 384
> aggregates/slot 1024
> home node: subnets 912 kB/slot, aggregates 2273 kB/slot
> home node total 2.12 Mbit/s averaged over the slot
> one global topic instead: 19.5 Mbit/s
> ```

### 21.11.3 The whole network

Now count every copy that crosses a link anywhere in the network during one slot.

Table 21.4 - Attestation traffic of the whole network in one slot (derived)

| Stage | Unique messages | Unique bytes (framed) | Receivers per message | Copies moved | Bytes moved |
|---|---|---|---|---|---|
| 1. votes on subnets | 24,587 | 7.3 MB | ≈ 254 backbone nodes | 24,587 × 254 × 4 ≈ 25 million | ≈ 7.4 GB |
| 3. aggregates | ≈ 1,024 | 0.57 MB | all 8,115 nodes | 1,024 × 8,115 × 4 ≈ 33 million | ≈ 18 GB (upper bound) |
| sync messages | ≤ 512 | 0.10 MB | sync subnet members | - | - |
| sync contributions | ≈ 64 | 0.03 MB | all nodes | 64 × 8,115 × 4 ≈ 2.1 million | ≈ 0.9 GB |
| 4. in block N+1 | 1 (of ≤ 8) | 3.3 kB | all nodes, inside the block | - | - |

Three observations follow from the table.

1. **Compression across the stages is huge.** 24,587 votes of 240 bytes, 5.9 MB of SSZ, become one 3,310-byte
   attestation in the block, a factor of about 1,800. The 96-byte aggregate signature is the reason.
2. **The global stage costs more than the subnet stage.** The aggregates are 24 times fewer than the votes, but every
   node receives them, and there are 16 per committee. Network-wide they move about 2.5 times the bytes of the
   subnet stage. This matches ProbeLab's finding that aggregates dominate the message count.
3. **The cost per message matters as much as the cost per byte.** About 26,000 unique messages per slot each pay
   validation, a signature check, a seen-cache entry and their share of `IHAVE` gossip, whatever their size.

## 21.12 What fails when aggregation is slow or subnets are thin

The pipeline has no spare stage. Each failure below removes votes from block N+1, from every node's fork choice, or
from both.

**A late block.** Attesters who have not seen block N at t = 4 s vote for its parent. The July 2024 study estimated
that a block first seen at t = 4 s misses at least about 40% of the possible votes, and that blocks whose relay bid
arrived more than 1.7 s into the slot lost on average more than 4,000 head votes (12.5% of the committee). Every
second the block loses is a second taken from stage 1, and Gloas moves the attestation deadline earlier, to 3 s.

**A thin subnet.** A validator that has no peers on its subnet cannot publish, because it uses fanout. A subnet with
few honest backbone nodes can be eclipsed (Chapter 20): if Mallory controls the mesh of subnet 12, she decides which
votes reach the aggregators. Node IDs decide the backbone, so an attacker who generates many node IDs can place nodes
on a chosen subnet. PR #3312 listed "sybil attacks by setting node-ids to specific values to hijack subnets" as a
downside, and noted that this vector already existed through forged `attnets` values.

**Votes before the block.** A vote that arrives at a peer before the block it votes for is `IGNORE`d there ("MAY be
queued"). In 2026 client developers found that fanout peers that had not yet seen the block ignored early votes and
"won't forward the attestation to the mesh again". One team reported "We were badly affected by this". Clients
handle it differently: one delays the validation result until the block arrives, another does not, and go-libp2p
changed in July 2026 to re-validate a locally re-published message. The specification does not settle it.

**A missing or late aggregator.** If no honest aggregator of committee 12 is online, its 384 votes reach only the
nodes on subnet 12. They miss the block unless the proposer's node happens to be on that subnet. Section 21.7 gives
the probabilities: negligible with all validators online, one committee every 2.6 hours with a third offline. An
aggregate that leaves after t = 12 s misses block N+1, and its votes lose the head reward even if block N+2 includes
them.

**Slow verification.** A node checks about 4,000 BLS signatures per slot for attestations. In 2021 a client developer
measured 14-16 ms to validate one aggregate on the Prater test network; at that speed 1,024 aggregates would need
1,024 × 15 ms ≈ 15 s of one CPU core per 12-second slot, so the work had to be parallel. A node that falls behind
forwards late, and a late forward is a lost forward in a pipeline with 4-second stages.

**Too many or too large messages.** The home node's attestation traffic is about 2 Mbit/s on average and several
times that in the bursts. Any change that multiplies the number of votes per slot or the size of each vote multiplies
these numbers. Section 21.3 showed that a factor of about 10, one global topic, already fills the home node's uplink.
Post-quantum signatures are such a change.

## 21.13 What changes in the post-quantum era

BLS signatures rest on pairings over an elliptic curve. A large quantum computer running Shor's algorithm would
recover private keys from public keys, so every BLS signature in this chapter could be forged (Chapter 25). The
replacement is leanXMSS, a hash-based signature scheme of the XMSS family (Chapter 26). Its signatures have 2,264
bytes instead of 96 (the scheme is under audit), and they **cannot be added together**. A design then has two ways
out: let fewer validators vote and keep every signature, or turn aggregation into a zero-knowledge proof.

### 21.13.1 The scheduled way: 256 votes and no aggregation

On 22 December 2026 the core developers scheduled **PQ Orbit** (EIP-8558) for Izar, the fork after Hegotá. Izar has no
date. Section 31.6 of Chapter 31 describes the design; this is what it does to the pipeline of this chapter.

- **256 votes per slot.** At most 8,192 validators vote in an epoch: a core of 7,168 and an orbit of 1,024. That makes
  8,192 / 32 = 256 votes per slot, in 8,192 // 32 // 128 = 2 committees.
- **One subnet.** `ATTESTATION_SUBNET_COUNT_IZAR` and `SUBNETS_PER_NODE_IZAR` are both 1. Every node subscribes to
  `beacon_attestation_0` and receives every vote. This is naive design 1 of section 21.3. It works now because a slot
  has 24,587 / 256 ≈ 96 times fewer votes.
- **No aggregators.** The topic `beacon_aggregate_and_proof` disappears, "because XMSS signatures cannot be aggregated
  like BLS signatures" (`specs/izar/p2p-interface.md`). Stages 2 and 3 and the lottery go with it.
- **Whole signatures in the block.** The proposer builds the block's attestations from the single votes that it
  received. An attestation keeps its bitfields and carries a list with one signature for each set bit.
- **No second pipeline.** The sync committee topics of section 21.10 disappear too.

```text
votes, one copy         256 × 2,408 B = 616,448 B ≈ 0.62 MB per slot
votes, four copies      4 × 616,448 B ≈ 2.47 MB per slot ≈ 1.6 Mbit/s
signatures in a block   256 × 2,264 B = 579,584 B ≈ 0.58 MB
largest block           1,024 × 2,264 B = 2,318,336 B ≈ 2.32 MB
```

These are SSZ sizes without the gossip frame, and our arithmetic. The third line replaces the 3,310 bytes of one
slot's on-chain attestation today. The fourth line can occur after missed slots, when the votes of several slots wait
for one block; `MAX_ATTESTATION_SIGNATURES_PER_BLOCK` = 1,024 is the limit. So the votes cost the home node about as
much as today's pipeline (about 2.2 Mbit/s inbound, Table 21.3), and the block becomes the large message. The price of
the design is not in the network: fewer validators stand behind each vote count (Chapter 31, section 31.6.6).

### 21.13.2 The other way: aggregation by proof

The second way lets every validator keep its vote. PQ-Gasper, the design on the `pq` branch of the specifications,
takes this way, and no fork has it scheduled. Its aggregation is a zero-knowledge proof that takes about a second to
compute on a good machine and about 250 kilobytes to send (Chapter 27).

The list below shows why this is hard, and Chapter 28 works through it. Every item is a place where today's design
depends on BLS aggregation being cheap, small or unique:

1. **Small votes.** A `SingleAttestation` is 240 bytes because its signature is 96 bytes. With a 2,264-byte signature
   it is 240 - 96 + 2,264 = 2,408 bytes in SSZ, ten times as much. If all validators vote, the 5.9 MB of unique vote
   bytes per slot becomes 24,587 × 2,408 B = about 59.2 MB. PQ-Gasper also cuts the subnets from 64 to 16, so each
   subnet carries about 1,537 votes instead of 384. A node keeps one of them (`SUBNETS_PER_NODE_PQ` = 1). With four
   copies it receives 1,537 × 2,408 B × 4 ≈ 14.8 MB per slot instead of 0.9 MB. That is about 9.9 Mbit/s on average
   (14.8 MB × 8 / 12 s), half of the 20 Mbit/s uplink, before any block, aggregate or blob data.
2. **Size that does not grow.** One aggregate signature stands for any number of votes, so an aggregate is 493 bytes
   and the on-chain attestation for a whole slot is 3,310 bytes. A proof of about 250 kilobytes per committee
   changes both the global topic and the block.
3. **Aggregation as a free step.** Stage 2 adds 384 signatures in a negligible time and leaves the 4 seconds between
   deadlines to the network. A proof that needs one to two and a half seconds to compute takes that time away from the
   network.
4. **Anyone can aggregate, at any time.** BLS aggregation needs no special hardware, so 16 aggregators per committee
   and 1,024 aggregates per slot are affordable. Proof generation needs strong machines, which is why PQ-Gasper has
   only 4 aggregators per committee (64 per slot).
5. **Merging aggregates.** The proposer merges 64 disjoint aggregates by adding 64 signatures
   (`compute_on_chain_aggregate`). Without BLS this merge becomes a recursive proof.
6. **Cheap verification of many signers.** One pairing check plus public-key additions verifies 384 or 24,587 votes.
   Every node does this about 1,000 times per slot on the global topic and again for the block.
7. **The aggregator lottery.** `is_aggregator` uses the BLS signature as a verifiable random function, which works
   only because the signature is unique. Hash-based signatures are not unique, so secret self-selection disappears and
   aggregators become public in advance.
8. **Redundancy as the defence.** Sixteen aggregators per committee protect against offline and malicious ones only
   because extra aggregates are cheap to send and to check. With expensive proofs, redundancy has to be bought another
   way.
9. **Sync committees.** 512 signatures per slot become one 160-byte `SyncAggregate` that a light client checks with
   one pairing operation. No post-quantum design keeps them.
10. **The time budget.** Two network rounds of about 4 seconds each fit into the slot only because computing between
    them costs nothing. Chapter 16 showed that shorter slots are already under pressure. On 12 November 2026 quick slots
    (EIP-8198) were declined for Hegotá at their champion's request, "to prioritize PQ" (published summary of
    ACDC #191).

Outside the attestation pipeline, two more BLS uses depend on uniqueness: the RANDAO reveal of the proposer and the
selection proofs of the sync committee. Izar replaces the reveal with a hash-based verifiable random function
(Chapter 31, section 31.6.5) and has no use for the selection proofs.

## Summary

- About 24,600 validators vote in every slot (786,795 / 32, November 2026), and their votes must reach the next
  proposer and every node's fork choice within about 8 seconds.
- Sending every vote to every node would cost about 19.5 Mbit/s per node and about 2,050 signature checks per second,
  more than the home node's uplink, so the network splits the votes over 64 subnets, one per committee of the slot.
- Every node keeps two long-lived subnets chosen from its node ID, which gives about 254 backbone nodes per subnet;
  validators without aggregation duty publish to their subnet through fanout.
- About 16 members per committee win a private lottery based on their unique BLS signature of the slot, collect the
  committee's votes, and publish about 1,024 aggregates of 493 bytes on one global topic at t = 8 s.
- The global stage moves about 2.5 times the bytes of the subnet stage across the network, because every node
  receives every aggregate and the aggregates of one committee mostly repeat each other.
- Since Electra the proposer merges the per-committee aggregates into at most 8 on-chain attestations; one slot's
  agreeing votes take 3,310 bytes instead of 17,728.
- Sync committees repeat the same pattern at a smaller scale: 512 messages, 64 contributions, one 160-byte aggregate.
- The design works because BLS signatures are small, unique, and add up cheaply without coordination. Post-quantum
  signatures remove all three properties, and Chapter 28 redoes this ledger with them.
- PQ Orbit, Scheduled for the fork Izar, answers with fewer votes: 256 per slot on one subnet that every node follows,
  no aggregators, and whole signatures in the block (about 0.58 MB per slot).

## Check yourself

1. Compute the number of committees per slot and the committee size if the active validator count fell to 200,000.
   Which subnets would slot 1 of an epoch use?
2. Why does a non-aggregating validator publish through fanout instead of subscribing to its subnet? What would
   change in the home node's traffic if every validator subscribed for its slot?
3. What would go wrong if aggregators were chosen by `sha256(validator_index, slot) % 24 == 0` instead of by a
   signature?
4. Carol's aggregate for committee 12 has bits {1..300}; Dave's has bits {250..384}. Can the proposer put both into
   one attestation? What does he do instead?
5. Network-wide, why do about 1,024 aggregates move more bytes than 24,587 votes?
6. A proposal says "replace the 16 aggregators per committee by one". Give the probability that a committee of 384
   loses its votes, and the expected number of such committees per epoch.
7. Why did the 2024 proposal to gossip `AttestationData` separately fail, even though it would have halved the bytes?
8. Name three items in section 21.13.2 that do not depend on the signature size but on other properties of BLS.
9. Naive design 1, one global topic for all votes, fails today. PQ Orbit uses it with votes that are ten times larger.
   Which number changed, and what does a node receive per slot with four copies?

### Answers

1. 200,000 // 32 = 6,250; 6,250 // 128 = 48 committees per slot, each of about 6,250 / 48 ≈ 130 members. Slot 1
   uses subnets (48 × 1 + i) % 64 for i = 0..47, that is subnets 48-63 and 0-31.
2. It sends one message per epoch, so it only needs peers on the topic, not every message. If every validator
   subscribed for its slot, its node would receive about 384 votes × 4 copies ≈ 456 kB extra and do 384 extra
   signature checks for each duty, for no benefit to the network.
3. Everyone could compute the aggregators in advance, so Mallory could attack them before their slot. The rule
   would still be verifiable and spam-proof, which is why public selection is a real option (PQ-Gasper uses it), but
   it loses the privacy of the lottery.
4. No: validators 250-300 would be counted twice, and a bitfield cannot express that. Within one committee the
   proposer picks the aggregate with the better coverage; he merges only aggregates of different committees.
5. Every one of 8,115 nodes receives every aggregate, while a vote reaches only about 254 subnet nodes. 1,024 × 8,115
   is larger than 24,587 × 254, and an aggregate is about twice the size of a vote.
6. modulo = 384, P = (383/384)^384 ≈ 0.37, so about 0.37 × 2,048 ≈ 750 committees per epoch would have no aggregator.
7. A signature without its data cannot be checked, so the node must wait for and match two messages on the critical
   path. That adds latency and a new attack (signatures for unknown data), and it does not reduce the message count.
8. The aggregator lottery (uniqueness), the merge by the proposer (aggregation without coordination), and the
   cheap verification of many signers (one pairing check). Sync committees and redundancy of aggregators are also
   acceptable answers.
9. The number of votes per slot: 256 instead of 24,587. A node receives 256 × 2,408 B × 4 ≈ 2.47 MB per slot, against
   29.2 MB for naive design 1 with today's small votes.

## Terms introduced

- **Attestation** - a validator's signed vote, once per epoch, containing a head vote and two checkpoint votes.
- **Aggregation (BLS)** - adding BLS signatures by different keys on the same message into one 96-byte signature.
- **Aggregation bits** - a bitfield with one bit per committee member that records who signed an aggregate.
- **Committee** - the validators assigned to vote in one slot under one committee index; 64 per slot on mainnet.
- **Attestation subnet** - one of 64 gossipsub topics `beacon_attestation_{subnet_id}` that carry unaggregated votes.
- **`SingleAttestation`** - the 240-byte network container for one vote since Electra, with explicit committee and
  validator index.
- **Fanout** - gossipsub peers on a topic to which a node publishes without being subscribed to the topic.
- **Long-lived subnets / subnet backbone** - the two attestation subnets each node keeps for 256 epochs, derived from
  its node ID, which keep every subnet populated.
- **Aggregator** - a committee member selected by lottery to collect the committee's votes and publish an aggregate.
- **Selection proof** - the aggregator's BLS signature of the slot, whose hash decides and proves its selection.
- **Verifiable random function (VRF)** - a function whose output only the key holder can compute and anybody can
  verify; the BLS slot signature serves as one.
- **`SignedAggregateAndProof`** - the signed message on the global topic `beacon_aggregate_and_proof` that carries one
  committee's aggregate and the selection proof.
- **On-chain aggregate** - an attestation in a block that merges per-committee aggregates with equal data
  (`compute_on_chain_aggregate`, at most 8 per block since Electra).
- **Inclusion delay** - the number of slots between a vote's slot and the block that includes it; head rewards need 1.
- **Sync committee** - 512 validators that sign the head block root in every slot for 256 epochs, for light clients.

## Sources and further reading

Primary sources:

- `ethereum/consensus-specs` at commit `b0ed6f5` (22 December 2026),
  https://github.com/ethereum/consensus-specs - `specs/phase0/validator.md` (committee assignment, lookahead,
  `is_aggregator`, aggregation and deadlines), `specs/phase0/p2p-interface.md` (topics, validation, subnet backbone,
  the design rationale section), `specs/electra/beacon-chain.md`, `validator.md` and `p2p-interface.md`
  (`SingleAttestation`, `compute_on_chain_aggregate`, Electra validation), `specs/altair/validator.md` and
  `p2p-interface.md` (sync committees), `specs/gloas/p2p-interface.md` (`data.index`, attester slashings),
  `specs/izar/` (PQ Orbit), `configs/mainnet.yaml` and `presets/mainnet/` (all constants).
- EIP-7549, "Move committee index outside Attestation", https://eips.ethereum.org/EIPS/eip-7549 - the motivation
  for on-chain aggregation across committees.
- EIP-7251, "Increase the MAX_EFFECTIVE_BALANCE", https://eips.ethereum.org/EIPS/eip-7251 - consolidation and its
  network motivation; read its aggregator-selection paragraph against the specification.
- Consensus-specs PR #3312, "Attnet revamp", https://github.com/ethereum/consensus-specs/pull/3312 - the deterministic
  backbone, with the 2023 crawl data and the listed downsides.
- EIP-8558 (PQ Orbit), https://eips.ethereum.org/EIPS/eip-8558 - the pipeline without aggregation.
- EIP-8560, https://ethereum-magicians.org/t/eip-8560-temporarily-disable-attester-slashings/30800 - why attester
  slashings pause until Izar.
- EIP-8292, https://eips.ethereum.org/EIPS/eip-8292 - the post-quantum aggregator role (Draft); read for the contrast
  with this chapter's BLS assumptions.
- Vyzovitis et al., "GossipSub: Attack-Resilient Message Propagation in the Filecoin and ETH2.0 Networks",
  https://arxiv.org/abs/2007.02754 - the gossipsub v1.1 design under the subnets.

Measurements and discussion:

- ProbeLab, "Number Duplicate Messages in Ethereum's Gossipsub Network",
  https://ethresear.ch/t/number-duplicate-messages-in-ethereums-gossipsub-network/19921 - duplicate model and the
  share of aggregate messages.
- ProbeLab, "Ethereum Node Message Propagation Bandwidth Consumption",
  https://ethresear.ch/t/ethereum-node-message-propagation-bandwidth-consumption/19952 - the `IHAVE` share of
  bandwidth.
- "Deep Diving Attestations - A quantitative analysis",
  https://ethresear.ch/t/deep-diving-attestations-a-quantitative-analysis/20020 - inclusion delays, vote timing and
  the cost of late blocks (July 2024).
- "LMD GHOST with ~256 validators and a fast-following finality gadget",
  https://ethresear.ch/t/lmd-ghost-with-256-validators-and-a-fast-following-finality-gadget/22856 - the
  log_C(validators) argument and the measured pipeline time.
- The proposal to gossip `AttestationData` separately, https://ethresear.ch/t/19157 - and its rejection (Discord
  `#networking`, March-April 2024, summarised in this chapter).
- "Lattice-based signature aggregation", https://ethresear.ch/t/lattice-based-signature-aggregation/22282 - includes
  the estimate of BLS aggregation and verification cost used in section 21.2.
