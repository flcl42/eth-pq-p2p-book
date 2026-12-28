# Chapter 14. Gasper I: slots, committees, votes, LMD-GHOST

> **In one paragraph.** The consensus-layer network exists to carry a small number of message types: blocks,
> attestations and their aggregates, and a few rarer objects. This chapter explains where those messages come from.
> It builds the clock (slots and epochs), the voters (validators weighted by stake), the schedule that tells each
> voter when to speak (randomly shuffled committees), the content of a vote (head, source and target), and the rule
> that turns votes into one chain (LMD-GHOST), with worked examples on small block trees. At the end you can count
> the consensus messages of one slot and say why each one exists. Chapter 15 adds finality; Chapters 16 and 21 put
> the messages on the clock and on the wire.

**You need:** Chapter 2 (signatures, BLS in outline), Chapter 7 (Consensus basics: safety, liveness, the
availability-finality dilemma). **You will meet again:** Chapter 15 (Casper FFG and the attacks on this fork
choice), Chapter 16 (the deadlines inside the slot), Chapter 21 (how attestations travel), Chapters 28, 29 and 31
(the same messages after BLS).

## 14.1 The problem: one chain, chosen by strangers

Bob runs the home node in Lisbon. At the start of slot N his consensus client holds a tree of blocks, not a chain.
Most of the time the tree is a straight line with one new block on top. Sometimes it is not. Alice's block for slot
N arrived late, and Carol, who proposes slot N+1, did not wait for it: she built her block on the block of slot N-1.
Now Bob's node sees two blocks that both claim to continue the chain. Which one is the head?

Every node must answer this question, every slot, and the honest nodes must give the same answer. Otherwise the
next proposer builds on one branch while half of the network builds on another, and the chain never settles. There
is no coordinator to ask. Each node has only the messages that reached it, and some of those messages may come from
Mallory.

Proof-of-work had a simple answer: follow the chain with the most work. Work is expensive to produce, so a long chain
is evidence that many miners supported it. Proof-of-stake removes the work. A block costs its proposer almost
nothing, so the length of a branch says little about how many participants support it. Something else must carry
that evidence. In Ethereum it is the **attestation**: a short message, signed by a validator, that says "this block
is the head of the chain in my view". The rule that turns attestations into a head is called **LMD-GHOST**.

So the problem of this chapter has two halves:

1. **Which votes must exist?** Who votes, how often, about what, and how many messages that makes per slot.
2. **How do votes choose the head?** Which votes count, how much each one weighs, and how a node walks the tree.

Ethereum's answer to both is the protocol called **Gasper**: the LMD-GHOST fork choice plus the Casper FFG finality
gadget, joined by one shared message, the attestation. The name comes from the paper "Combining GHOST and Casper"
(Buterin and others, March 2020), which describes "an idealized version of the proposed Ethereum 2.0 beacon chain"
and proves its safety and liveness properties. This chapter covers the clock, the voters, the vote and the fork
choice. Chapter 15 (Gasper II) covers finality, slashing and the attacks. The answer to the first question is
expensive for the network: about 24,600 signed votes in every slot on today's mainnet. That number is the payload
of most of Part IV, and we derive it step by step.

## 14.2 The clock: slots and epochs

### 14.2.1 Slots

A consensus protocol among strangers needs a shared notion of time, because "the block of slot N arrived late" is
only meaningful if everybody agrees when slot N started. The beacon chain divides time into **slots**: fixed periods
of 12 seconds, numbered from 0 at genesis (1 December 2020). In each slot exactly one validator has the right to
propose a block. A slot can also stay empty, if the proposer is offline or its block does not reach the others in
time; the next slot then builds on the last block that exists.

The clock is pure arithmetic. The specification (`phase0/beacon-chain.md`) defines:

```python
SLOT_DURATION_MS = 12000          # config value, 12 s
SLOTS_PER_EPOCH  = 32             # preset value

def compute_slot_at_time_ms(genesis_time_ms, time_ms):
    return Slot((time_ms - genesis_time_ms) // SLOT_DURATION_MS)

def compute_epoch_at_slot(slot):
    return Epoch(slot // SLOTS_PER_EPOCH)
```

No message carries the time. Each node reads its own clock, subtracts the genesis time stored in the state, and
divides. The fork-choice specification states the assumption plainly: "Honest nodes are assumed to have clocks
synchronized within `SLOT_DURATION_MS` milliseconds of each other." In practice nodes use ordinary network time
synchronisation and stay far closer than 12 seconds, because the deadlines inside a slot are only a few seconds apart
(Chapter 16).

> **Example.** A public beacon API reported slot 15,682,720 as the head of mainnet on 18 November 2026. Since
> 15,682,720 × 12 s = 188,192,640 s ≈ 2,178 days, that is about 5.96 years after genesis, which matches 1 December
> 2020. The epoch is 15,682,720 / 32 = 490,085 exactly, so this was the first slot of epoch 490,085.

### 14.2.2 Epochs

An **epoch** is 32 consecutive slots: 32 × 12 s = 384 s, or 6.4 minutes. The epoch is the beacon chain's slow
clock. Three things happen on it:

- **Every active validator votes exactly once per epoch.** The epoch is the period over which the whole validator
  set is heard from (section 14.5).
- **Duties are assigned per epoch.** Committees and proposers are computed for a whole epoch at a time.
- **Heavy bookkeeping happens at epoch boundaries.** Rewards, penalties, justification and finalization (Chapter 15)
  and validator activations and exits are processed once per epoch, in the state transition of the first slot of
  the next epoch.

The first slot of an epoch has a special role in finality: the block at that slot (or the latest block before it) is
the epoch's **checkpoint**. Chapter 15 builds Casper FFG on checkpoints.

> **Design decision: 12-second slots**
>
> - **The question.** How long should a slot be? Fixed before genesis (2020); earlier designs used other values.
> - **The options.** Shorter slots (6 seconds was the original value); 12 seconds; longer slots.
> - **The choice and the reason.** 12 seconds. Ben Edgington's annotated specification gives the reason: "Network
>   delays are the main limiting factor in shortening the slot length." Three network steps must fit into one slot,
>   and the design supposes that about four seconds is enough for most nodes to complete each: the block spreads,
>   the committee's attestations spread and are collected by aggregators, and the aggregates reach the next
>   proposer. 3 × 4 s = 12 s. Chapter 16 (The slot as a schedule) treats these deadlines in full.
> - **If we had chosen differently.** With 6-second slots each step would have 2 seconds. Measurements from June
>   2024 found that 98 % of blocks arrive before the 4-second mark (ethresear.ch topic 19982, Chapter 16); a
>   2-second mark would leave a large share of committee members voting before they see the block, and their head
>   votes would support the parent instead (section 14.9.2 shows what that does). The honest advantage of shorter
>   slots is real: faster inclusion and less value lost to waiting, which is why shorter slots are proposed again
>   (EIP-7782 for 6 seconds, EIP-8198 for 10 seconds; Chapter 16). Longer slots would make every step safer but
>   lower throughput per minute and slow every confirmation.
> - **Status.** Mainnet since genesis (2020-12-01). EIP-8198 (10-second slots) is declined for the Hegotá fork since
>   the consensus-layer call of 12 November 2026, at the request of its champion. Its main sponsor, Ethlabs, puts its
>   resources into post-quantum consensus instead, because post-quantum signatures compete for the same time budget
>   (Chapter 16).

> **Design decision: epochs of 32 slots**
>
> - **The question.** How many slots should an epoch have, given that every validator votes once per epoch and
>   finality needs two epochs? Fixed before genesis.
> - **The options.** Shorter epochs (16 slots); 32 slots; longer epochs (64 slots, as in earlier designs with
>   6-second slots).
> - **The choice and the reason.** 32 slots. When slots grew from 6 to 12 seconds, the epoch went from 64 to 32 slots
>   so that its length in time stayed the same. The annotated specification names the trade-off: shorter epochs give
>   faster finality, "we need two epochs to finalise, so we prefer to keep them as short as we can"; longer epochs
>   make it more certain that "at least one honest proposer per epoch will make a block to update the RANDAO"
>   (section 14.4); and epoch processing is the heaviest step of the state transition, "another reason for not having
>   them too close together".
> - **If we had chosen differently.** The epoch length also fixes the network load, because the validator set is
>   spread over its slots. With 786,795 validators: 16-slot epochs give 786,795 / 16 ≈ 49,175 attestations per slot,
>   twice today's load, for a best-case finality of 2 × 16 × 12 s = 384 s instead of 768 s. 64-slot epochs give
>   786,795 / 64 ≈ 12,294 attestations per slot, half the load, but finality of at least 2 × 64 × 12 s = 1,536 s,
>   25.6 minutes. Votes per slot and time to finality move in opposite directions; this coupling is the root of the
>   redesigns in Chapter 31.
> - **Status.** Mainnet since genesis (2020-12-01); unchanged.

## 14.3 The voters: validators and their weight

A **validator** is one staking identity in the beacon state: a BLS public key, a balance, and a few epochs that
record when it became active and when it will leave. The phase 0 container (`phase0/beacon-chain.md`) is:

```python
class Validator(Container):
    pubkey: BLSPubkey                      # 48 bytes
    withdrawal_credentials: Bytes32
    effective_balance: Gwei
    slashed: Boolean
    activation_eligibility_epoch: Epoch
    activation_epoch: Epoch
    exit_epoch: Epoch
    withdrawable_epoch: Epoch
```

A validator is identified on the wire by its **validator index**, its position in the state's list of validators,
not by its 48-byte key. Messages say "validator 412,077 signed this", and the receiver looks up the key.

A validator is **active** in an epoch if that epoch lies between its activation and exit epochs. Only active
validators vote and propose. On 18 November 2026 mainnet had **786,795 active validators** (public beacon API).
The book uses this count in all its arithmetic. The set is shrinking quickly: the same query gave 679,424 on 23
December 2026 (epoch 497,948), which is 21,232 votes per slot instead of 24,587.
Many design documents assume one million; when this book uses one million, it says that it is the design
assumption.

**Weight is stake, not head count.** Each vote in the fork choice counts with the validator's **effective
balance**: its balance rounded down to whole ETH (`EFFECTIVE_BALANCE_INCREMENT` = 1 ETH) and capped. (A hysteresis
rule keeps it from changing on small movements: it falls only when the balance drops 0.25 ETH below it, and rises
only when the balance exceeds it by 1.25 ETH.) In phase 0 the
cap was `MAX_EFFECTIVE_BALANCE` = 32 ETH, so a validator was a 32 ETH unit, and someone with 320 ETH ran ten
validators with ten keys. Ten keys mean ten votes per epoch, ten messages on the network and ten signatures to check.
Why 32 ETH? The annotated specification summarises the design rationale: "we want enough validators to keep the
chain both alive and secure under attack, but not so many that the message overhead on the network becomes too
high". Chapter 7 discusses that choice; for this chapter its consequence matters: the number of messages grows with
the number of validators, not with the amount of stake.

The Electra fork (mainnet since 7 May 2025) changed the unit with EIP-7251. `MIN_ACTIVATION_BALANCE` stays at
32 ETH, but a validator with compounding credentials may now have up to `MAX_EFFECTIVE_BALANCE_ELECTRA` = 2,048 ETH.
EIP-7251's motivation is a network argument: a higher cap should "reduce the validator set size, thereby reducing the
number of P2P messages over the network, the number of BLS signatures that need to be aggregated each epoch, and the
`BeaconState` memory footprint". A large operator can consolidate 64 validators of 32 ETH into one of 2,048 ETH and
send one attestation per epoch instead of 64. The fork choice does not notice the difference, because it counts
effective balance. The network does.

Consolidation takes time, because the protocol limits how much stake may move per epoch. This limit is the **churn
limit**. It depends on the total stake; take 33,554,432 ETH as a round number. Under today's rules 256 ETH per epoch
may then consolidate: 57,600 ETH a day, or 1,800 validators of 32 ETH. Glamsterdam (mainnet on 26 January 2027)
doubles this to 512 ETH per epoch and raises the limit for exits from 256 to 1,024 ETH (EIP-8061); new stake stays at
256 ETH. The Izar fork (Scheduled, no date) raises the maximum effective balance to 8,192 ETH (EIP-8561). Ben Edgington
wrote in May 2026 that "consolidation progress is slow". In December the set was "actually getting much smaller by the
day" (Barnabé Monnot, ACDC #194, 00:34:56): it lost 107,371 validators, 13.6 %, between 18 November and 23 December.

## 14.4 Who speaks when: randomness and duties

Every validator has two duties. It **proposes** a block in the rare slots in which it is chosen, and it **attests**
once per epoch, in a slot and committee chosen for it. Both choices must be unpredictable far in advance, so that
Mallory cannot arrange to hold all the duties of some slot. Both must also be computable by every node from the chain
alone, so that a node can check that a block came from the right proposer and a vote from a real committee member.
The tool for both is a random number that the chain produces itself.

### 14.4.1 RANDAO

Every block carries a field `randao_reveal`: the proposer's BLS signature over the current epoch number, with the
signature domain `DOMAIN_RANDAO`. The state keeps a running value, the **RANDAO mix**, and every block mixes its
reveal into it (`phase0/beacon-chain.md`):

```python
def process_randao(state, body):
    epoch = get_current_epoch(state)
    proposer = state.validators[get_beacon_proposer_index(state)]
    signing_root = compute_signing_root(epoch,
                                        get_domain(state, DOMAIN_RANDAO))
    assert bls.Verify(proposer.pubkey, signing_root, body.randao_reveal)
    mix = xor(get_randao_mix(state, epoch), sha256(body.randao_reveal))
    state.randao_mixes[epoch % EPOCHS_PER_HISTORICAL_VECTOR] = mix
```

A BLS signature is deterministic: for a given key and epoch there is exactly one valid reveal, so the proposer cannot
try many values and pick the one it likes. Its only freedom is to publish its block or not. That is one bit of
influence per proposal. The annotated specification says that validators "are able to bias the RANDAO to a small
extent, but this is not significant problem in practice".

### 14.4.2 The seed and the lookahead

Duties for an epoch come from a **seed**, a hash of the RANDAO mix and the epoch number:

```python
def get_seed(state, epoch, domain_type):
    mix = get_randao_mix(state, epoch + EPOCHS_PER_HISTORICAL_VECTOR
                                - MIN_SEED_LOOKAHEAD - 1)   # avoid underflow
    return sha256(domain_type + uint_to_bytes(epoch) + mix)
```

With `MIN_SEED_LOOKAHEAD` = 1, the seed for epoch E uses the mix as it stood at the end of epoch E-2. So during the
whole of epoch E-1 every node already knows the committees of epoch E. Nobody knows the committees of epoch E+1,
because the randomness for them is still being collected. The honest validator specification
(`phase0/validator.md`) relies on this: a validator calls `get_committee_assignment` "at the start of each epoch to
get the assignment for the next epoch", and uses the time to find network peers on the right attestation subnet
(Chapter 18 explains peer discovery by subnet, Chapter 21 the subnets). The lookahead is therefore a network
requirement as much as a consensus one: about 6.4 minutes to prepare connections before the vote.

A second constant, `MAX_SEED_LOOKAHEAD` = 4, delays every activation and exit: it takes effect at the earliest
in epoch E + 1 + 4 = E + 5, where E is the epoch in which it is processed (`compute_activation_exit_epoch`). An attacker
who could predict the seed a little further than normal still cannot use the knowledge to add or remove validators
in time.

### 14.4.3 Proposers

For each slot the chain picks one proposer, with a seed that also mixes in the slot number:

```python
def get_beacon_proposer_index(state):
    epoch = get_current_epoch(state)
    seed = sha256(get_seed(state, epoch, DOMAIN_BEACON_PROPOSER)
                  + uint_to_bytes(state.slot))
    indices = get_active_validator_indices(state, epoch)
    return compute_proposer_index(state, indices, seed)
```

`compute_proposer_index` walks through the shuffled list of active validators and accepts a candidate with a
probability proportional to its effective balance. Since Electra the test is `effective_balance × 65,535 ≥
MAX_EFFECTIVE_BALANCE_ELECTRA × random_value`, with a 16-bit random value. A 32 ETH validator passes one try with
probability 32 / 2,048 = 1/64; a 2,048 ETH validator always passes. So the chance to propose is proportional to
stake, like the weight in the fork choice. From Glamsterdam slashed validators are left out of the draw (EIP-8045).
In Izar the constant in the test becomes 8,192 ETH, and the chance stays proportional to stake.

> **Example.** If all 786,795 active validators had 32 ETH, each would propose on average once in 786,795 slots:
> 786,795 × 12 s = 9,441,540 s, about 109 days. A consolidated 2,048 ETH validator proposes 64 times as often.
> Proposals are rare; attestations are the everyday duty.

Until Fulu the proposer of a slot could only be computed from the state of its own epoch, so proposers were known at
the start of the epoch, not one epoch ahead like committees. Fulu (mainnet since 3 December 2025) added EIP-7917,
"deterministic proposer lookahead": the state now stores `proposer_lookahead`, a list of (`MIN_SEED_LOOKAHEAD` + 1) ×
32 = 64 proposer indices for the current and the next epoch. Knowing proposers early helps protocols that need to
contact the next proposer. It also tells Mallory whom to attack; Chapter 24 discusses that cost.

## 14.5 Committees: who votes in which slot

### 14.5.1 Why committees exist

Finality (Chapter 15) needs votes from at least two thirds of all stake. The obvious way to collect them is to let
every validator vote in every slot. With 786,795 validators that is 786,795 signed messages every 12 seconds. At the
240 bytes of today's single vote (section 14.6) it is 786,795 × 240 B ≈ 189 MB per slot across the network.
Chapter 21 shows that even 24,600 votes per slot need two stages of gossip and aggregation; thirty-two times as many
would not fit.

So Gasper spreads the work over the epoch. A **beacon committee** is a group of validators assigned to attest in one
slot. In each epoch every active validator belongs to exactly one committee; the committees of an epoch are
disjoint, and together they contain the whole active set. In each slot, then, about 1/32 of all validators vote:

```text
786,795 active validators / 32 slots = 24,587.3 votes per slot (~24,600)
1,000,000 (design assumption) / 32    = 31,250 votes per slot
```

Each slot is divided once more, into several committees that vote in parallel. The number per slot is:

```python
def get_committee_count_per_slot(state, epoch):
    return max(1, min(
        MAX_COMMITTEES_PER_SLOT,                           # 64
        len(get_active_validator_indices(state, epoch))
            // SLOTS_PER_EPOCH // TARGET_COMMITTEE_SIZE))  # // 32 // 128
```

With 786,795 validators: 786,795 // 32 = 24,587, and 24,587 // 128 = 192, capped at 64. Mainnet has **64 committees
per slot**, and has had since it passed 32 × 64 × 128 = 262,144 active validators; above that, committees grow
instead of multiplying. The 64 is, in the annotated specification's words, "a relic of previous Eth2 designs": the
committees were meant to map onto 64 shards. Today all committees of a slot vote on the same question and act as one
large group. The split remains useful because each committee is aggregated separately and in parallel, on its own
subnet (Chapter 21).

### 14.5.2 Why committees are random

Committees are small samples of the validator set, and a sample can be unlucky. Suppose Mallory controls one third of
all stake. If she could choose which committee her validators join, she could fill some committees completely. The
defence is to assign validators to committees at random, from a seed that Mallory cannot predict when she decides to
activate or exit validators (section 14.4.2), and to keep committees large enough that chance alone is harmless.

How large is large enough? The phase 0 specification notes that `TARGET_COMMITTEE_SIZE` = 128 "exceeds the
recommended minimum committee size of 111". The annotated specification explains the 111: it is the smallest
committee for which an attacker with one third of the validators has less than a 2⁻⁴⁰ chance (about one in a
trillion) of getting a two-thirds majority in a given committee by luck; 128 is the next power of two. Today's
committees have about 384 members, three times that minimum.

Committees are also short-lived. A beacon committee is formed for one slot, votes once, and is gone. At the next
epoch the whole active set is shuffled again.

### 14.5.3 How the shuffle works

The committees of an epoch come from one permutation of the active validator list. The specification shuffles the
list with the seed and then cuts it into equal consecutive slices, one per committee (`phase0/beacon-chain.md`):

```python
def compute_committee(indices, seed, index, count):
    start = (len(indices) * index) // count
    end = (len(indices) * (index + 1)) // count
    return [indices[compute_shuffled_index(i, len(indices), seed)]
            for i in range(start, end)]

def get_beacon_committee(state, slot, index):
    epoch = compute_epoch_at_slot(slot)
    committees_per_slot = get_committee_count_per_slot(state, epoch)
    return compute_committee(
        indices=get_active_validator_indices(state, epoch),
        seed=get_seed(state, epoch, DOMAIN_BEACON_ATTESTER),
        index=(slot % SLOTS_PER_EPOCH) * committees_per_slot + index,
        count=committees_per_slot * SLOTS_PER_EPOCH)
```

The shuffle itself is a **swap-or-not shuffle** (Hoang, Morris and Rogaway, 2012) with `SHUFFLE_ROUND_COUNT` = 90
rounds. In each round a pivot is derived from the seed, every position is paired with its mirror image around the
pivot, and a hash bit decides whether the pair swaps. The property that matters is that the shuffle can compute where
*one* index goes without shuffling the whole list. A client that needs only one committee computes the positions of
that committee's slice and nothing else. The annotated specification gives light clients as the reason for not using
the textbook Fisher-Yates shuffle, which must process the entire list. Full nodes compute the whole permutation once
per epoch and cache it.

> **Example.** A toy chain has 8 active validators, 4 slots per epoch and one committee per slot. Suppose the seed
> produces the permutation [5, 2, 7, 0, 3, 6, 1, 4]. Then `count` = 4, and each slice has 8 / 4 = 2 members:
>
> ```text
> slot 0, committee 0: positions 0-1 -> validators 5, 2
> slot 1, committee 0: positions 2-3 -> validators 7, 0
> slot 2, committee 0: positions 4-5 -> validators 3, 6
> slot 3, committee 0: positions 6-7 -> validators 1, 4
> ```
>
> Every validator appears exactly once in the epoch. On mainnet the same arithmetic runs with 786,795 indices and
> `count` = 64 × 32 = 2,048 committees. 786,795 / 2,048 = 384.18, so the slice boundaries
> ⌊786,795 × i / 2,048⌋ give slices of 384 or 385 members: 363 committees of 385 and 1,685 of 384
> (363 × 385 + 1,685 × 384 = 786,795). A beacon API query on 18 November 2026 showed exactly this: 64 committees per
> slot with 384-385 members.

> **Design decision: random committees, reshuffled every epoch, known one epoch ahead**
>
> - **The question.** How should validators be assigned to the slots and committees in which they vote? Fixed
>   before genesis.
> - **The options.** (a) Fixed assignments (validator i always votes in slot i mod 32). (b) Random assignments,
>   reshuffled every epoch from on-chain randomness, with a short public lookahead. (c) Secret assignments that only
>   the validator knows until it votes.
> - **The choice and the reason.** (b), with a one-epoch lookahead (`MIN_SEED_LOOKAHEAD` = 1) and committees of at
>   least 128. Randomness stops a minority from concentrating its validators in some committees; the annotated
>   specification warns that with non-random or long-predictable assignments an attacker "might organise them so that
>   they became a supermajority in some committees", for example by timing entries and exits. The lookahead gives
>   each validator one epoch to join the right subnet. Swap-or-not makes single committees cheap to compute.
> - **If we had chosen differently.** With (a), Mallory could activate validators until their indices fill chosen
>   slots, and every observer would know years in advance which validator votes when. With (c), nobody could target
>   a committee member in advance, but the network could not route votes to subnets by committee, and every vote
>   would need extra bytes to prove membership. (The annotated specification names secret leader election for
>   proposers as the ideal; it is not deployed, and its concrete design, Whisk, was removed from the specifications
>   in March 2026; Chapter 24.) With a lookahead of zero, validators would learn their duty too late
>   to find subnet peers; with a much longer lookahead, attackers would get more time for targeted denial of service
>   and for seed prediction.
> - **Status.** Mainnet since genesis (2020-12-01). Fulu (2025-12-03) extended a one-epoch lookahead to proposers
>   (EIP-7917).

> **Design decision: every validator votes once per epoch, instead of a small committee per slot**
>
> - **The question.** Should the whole validator set vote, and how often? Fixed before genesis.
> - **The options.** (a) Every validator votes in every slot. (b) A small random committee votes in each slot, and
>   most validators rarely vote. (c) Every validator votes exactly once per epoch, the set split evenly over the
>   slots.
> - **The choice and the reason.** (c). Casper FFG needs two thirds of all stake to justify a checkpoint (Chapter 15),
>   so every validator must be heard once per round of finality. Option (c) collects the whole set once per epoch
>   while each slot carries only 1/32 of it, and the same votes also feed the fork choice. Ben Edgington calls the
>   resulting design "a conservative choice". It depends on BLS aggregation to make 24,600 votes per slot affordable
>   (Chapter 21).
> - **If we had chosen differently.** (a) means 786,795 votes per slot, about 189 MB of single votes per slot
>   network-wide, 32 times today; this is the single-slot-finality research line, which stalled on exactly this
>   number (Chapter 31). (b) with a committee of 512 makes head votes cheap: 512 votes per slot instead of 24,587. But
>   to hear from every validator once, as finality needs, would take 786,795 / 512 ≈ 1,537 slots, about 5.1 hours,
>   unless finality gets its own separate votes. That separation is what decoupled consensus (EIP-8453) proposes in
>   2026, and it is the honest case for (b): a small committee on the critical path and the full set off it.
>   Gasper's choice puts the full set on the critical path of every slot.
> - **Status.** Mainnet since genesis (2020-12-01). The Izar fork (Scheduled, no date) replaces it with PQ Orbit: the
>   large validators vote once per epoch, and the others only when they are drawn (Section 14.12). Decoupled consensus
>   is a draft EIP and not scheduled (Chapter 31).

## 14.6 The vote: what an attestation says

### 14.6.1 Three votes in 128 bytes

When its slot comes, a committee member runs the fork choice, looks at the result, and signs one small container
(`phase0/beacon-chain.md`):

```python
class Checkpoint(Container):
    epoch: Epoch                 #  8 bytes
    root: Root                   # 32 bytes

class AttestationData(Container):
    slot: Slot                   #  8 bytes
    index: CommitteeIndex        #  8 bytes
    beacon_block_root: Root      # 32 bytes  <- LMD-GHOST head vote
    source: Checkpoint           # 40 bytes  <- Casper FFG vote
    target: Checkpoint           # 40 bytes  <- Casper FFG vote
                                 # 128 bytes in total (SSZ, fixed size)
```

The honest validator specification (`phase0/validator.md`) says how to fill it:

- `slot` is the assigned slot; `index` is the committee index.
- `beacon_block_root` is the root of `head_block`, "the result of running the fork choice during the assigned
  slot". This is the **head vote**: "in slot `slot`, the head of the chain is this block". It is the only field that
  LMD-GHOST reads.
- `source` is the justified checkpoint in the state of the head block, and `target` is the checkpoint of the current
  epoch on the head's chain: the block at the epoch's first slot, or the latest block before it. These two fields are
  the **FFG vote**, a link from a justified checkpoint to the current one. Chapter 15 explains justification and
  finality; here it is enough that the same 128 bytes carry it.

The validator signs the container with its BLS key. The signing domain `DOMAIN_BEACON_ATTESTER` is taken at the
target epoch, so a vote cannot be replayed on another fork or in another role:

```python
def get_attestation_signature(state, attestation_data, privkey):
    domain = get_domain(state, DOMAIN_BEACON_ATTESTER,
                        attestation_data.target.epoch)
    signing_root = compute_signing_root(attestation_data, domain)
    return bls.Sign(privkey, signing_root)
```

**When** to sign is a timing rule: when the validator "has received a valid block from the expected block proposer
for the assigned slot" or when `get_attestation_due_ms()` has passed since the start of the slot, whichever comes
first. On mainnet today that deadline is 4,000 ms (`ATTESTATION_DUE_BPS` = 3,333 basis points of 12 s). The Gloas
fork (the consensus half of Glamsterdam; mainnet on 26 January 2027) moves it to 3 s. Chapter 16 explains why the
deadline sits where it does and what happens around it.

> **Example.** Bob's validator is in committee 12 of slot N = 15,682,725, which is slot 5 of epoch 490,085
> (15,682,725 - 32 × 490,085 = 5). Alice's block for slot N arrives at t = 1.8 s. Bob's node imports it, runs the
> fork choice, finds Alice's block as head, and signs at once:
>
> ```text
> slot              = 15,682,725
> index             = 0              (since Electra; the committee, 12, travels outside)
> beacon_block_root = root of Alice's block of slot N
> source            = (epoch 490,084, root of the checkpoint block of epoch 490,084)
> target            = (epoch 490,085, root of the block at slot 15,682,720)
> ```
>
> The source assumes that epoch 490,084 is justified in the state of Alice's block, which is the normal case on a
> healthy chain. If Alice's block had not arrived by t = 4 s, Bob would have signed the same data with
> `beacon_block_root` = the block of slot N-1, the head in his view at that moment.

### 14.6.2 The containers on the wire and in the block

The signed vote travels inside one of three containers. Their exact roles belong to Chapter 21; here is what they
hold.

Table 14.1 - Attestation containers (Electra and later; mainnet since 7 May 2025)

| Container | Fields | Size | Where |
|---|---|---|---|
| `SingleAttestation` | `committee_index`, `attester_index`, `data`, `signature` | 8 + 8 + 128 + 96 = 240 bytes | one vote, on an attestation subnet |
| `Attestation` | `aggregation_bits`, `data`, `signature`, `committee_bits` | 128 + 96 + 8 + 4 bytes + one bit per member | an aggregate: in a `SignedAggregateAndProof` (one committee) or in a block (several committees) |
| `IndexedAttestation` | `attesting_indices`, `data`, `signature` | 8 bytes per signer + 228 | inside slashing evidence; the form that is verified |

Electra made two changes here with EIP-7549, "Move committee index outside Attestation". First,
`attestation_data.index` must be 0; the committee is named by `committee_bits` or `committee_index` outside the
signed data. (Gloas gives the free field a new meaning: 0 or 1 says whether the voter saw the payload of an earlier
block; Chapter 16.) Before, two committees that saw the same head produced different signing roots only because of their
different `index` values, so their signatures could not be added together. EIP-7549 computes the effect for the FFG
check: with the index inside, at least ⌈32 × 64 × 2/3⌉ = 1,366 attestations must be verified to see two thirds of an
epoch; with the index outside, ⌈32 × 2/3⌉ = 22, a factor of 62. Second, the network type for a single vote became
`SingleAttestation`, which names the voter directly instead of carrying a bitfield of committee length. Blocks carry
at most `MAX_ATTESTATIONS_ELECTRA` = 8 attestations (it was `MAX_ATTESTATIONS` = 128), each of which may span all
committees of a slot.

### 14.6.3 When a node accepts a vote for its fork choice

A received vote does not enter the fork choice at once. The handler `on_attestation` (`phase0/fork-choice.md`) first
runs `validate_on_attestation`, whose checks show what a vote depends on:

```python
# abridged; data = attestation.data
# Attestations must be from the current or previous epoch (if from gossip)
assert target.epoch in [current_epoch, previous_epoch]
assert target.epoch == compute_epoch_at_slot(data.slot)
# If target block is unknown, delay consideration until block is found
assert target.root in store.blocks
# If block is unknown, delay consideration until the block is found
assert data.beacon_block_root in store.blocks
# Attestations must not be for blocks in the future
assert store.blocks[data.beacon_block_root].slot <= data.slot
# LMD vote must be consistent with FFG vote target
assert target.root == get_checkpoint_block(store, data.beacon_block_root,
                                           target.epoch)
# Attestations can only affect the fork choice of subsequent slots
assert get_current_slot(store) >= data.slot + 1
```

Three consequences matter for the network. A vote for a block that the node has not seen is useless until the block
arrives, so a node that receives such votes must fetch the block by request (Chapter 22). A vote counts in the fork
choice only from the next slot on, so the votes of slot N shape the head that the proposer of N+1 picks. And votes
older than the previous epoch are ignored when they arrive by gossip; the network has about two epochs to deliver
them. After these checks the node verifies the signature against the committee of the target epoch and records the
vote (section 14.8).

> **Design decision: one attestation carries both the head vote and the finality vote**
>
> - **The question.** Should the fork choice and the finality gadget have their own votes? Fixed in the Gasper design
>   (2018-2020).
> - **The options.** (a) Separate messages for the head vote and the finality vote. (b) One message that carries
>   both, sent once per epoch by every validator.
> - **The choice and the reason.** (b). With one BLS signature per validator per epoch, the protocol gets a fork
>   choice from 1/32 of the stake in every slot and a finality vote from all of the stake in every epoch, at the
>   price of one message. The FFG part adds 80 bytes of checkpoints and no extra signature. Given BLS aggregation and
>   tens of thousands of votes per slot, it was the cheapest way to get both a fork choice and finality from the
>   whole validator set.
> - **If we had chosen differently.** (a) with today's set would mean two signed messages per validator per epoch, 2 ×
>   24,587 = 49,174 messages per slot instead of 24,587, and twice the signatures to check and aggregate. The costs of
>   (b) appeared later. Edgington: the coupling "tightly couples the slot-by-slot progress with progress towards
>   finality". The committee size per slot fixes both the speed of the head and the speed of finality, so neither can
>   be tuned alone (the arithmetic of the epoch-length box above), and the interaction of the two halves needed many
>   repairs (Chapter 15).
> - **Status.** Mainnet since genesis (2020-12-01), and PQ Orbit keeps it in the Izar fork. Decoupled consensus
>   (EIP-8453, draft, not scheduled) would separate head votes and finality votes (Chapter 31).

## 14.7 From longest chain to heaviest subtree

### 14.7.1 The naive rule

Back to Bob's tree. The simplest fork-choice rule is the one Bitcoin uses: follow the longest chain. It needs no votes
at all, only blocks. Under proof-of-work it works because length measures work. Under proof-of-stake a block costs
nothing to make, and there is one proposer per slot, so length only counts how many proposers built on a branch. It
ignores the votes, which carry far more information: 1/32 of the whole stake states its view in every slot, while a
block states the view of one proposer.

Here is a tree in which the rule fails. Letters are blocks; every validator has 32 ETH, so we count weight in votes
(1 vote = 32 ETH). The number in brackets is the number of validators whose latest vote names that block directly.
The weight `w` of a block is the sum of the direct votes on the block and on all its descendants: a vote for a block
also supports every ancestor of that block.

```mermaid
flowchart TD
    A["A<br/>w=8"] --- B["B<br/>w=5"]
    A --- C["C<br/>w=3 [1]"]
    B --- D["D<br/>w=3 [3]"]
    B --- E["E<br/>w=2 [2]"]
    C --- F["F<br/>w=2 [1]"]
    F --- G["G<br/>w=1 [1]"]
```

Each box shows the block, its weight w and, in brackets, the number of direct votes; a block without brackets has
none. A is the oldest block, at the top.

Check the weights from the leaves upwards: D = 3; E = 2; B = 0 + 3 + 2 = 5. G = 1; F = 1 + 1 = 2; C = 1 + 2 = 3.
A = 5 + 3 = 8, all eight votes.

- **Longest chain** picks G: A-C-F-G has three blocks after A, A-B-D only two. G's branch is supported by 3 of 8
  votes, 37.5 % of the stake that voted.
- **Heaviest subtree** starts at A and compares the children: B has 5, C has 3, so go to B. At B, D has 3 and E has
  2, so go to D. D has no children: **the head is D**, on a branch supported by 5 of 8 votes, 62.5 %.

### 14.7.2 GHOST

The second procedure is **GHOST**, "Greedy Heaviest-Observed Sub-Tree": start at a known root, and at every fork step
into the child whose subtree carries the most weight, until you reach a block with no children. "Greedy" because it
decides at each fork without looking further; "sub-tree" because a child's weight includes every vote below it. The
rule comes from a 2013 paper by Sompolinsky and Zohar about Bitcoin, which showed it to be more stable than the
longest-chain rule when network delay is large compared with the block interval. Bitcoin never adopted it.

The property that matters most is visible when honest validators disagree among themselves. Forks among honest nodes
happen because a block arrives late: two honest proposers build siblings because the second did not see the first in
time. Then honest votes split between the siblings. Under the longest-chain rule, or a rule that compares single
blocks, the split weakens the honest side. Under GHOST, votes for both siblings still count for their common parent.

> **Example.** Mallory controls 3 of 7 validators (43 %, more than she should ever have, to make the point). She
> builds the private branch C-F-G and puts all her votes on G. The honest proposers of D and E did not see each other
> in time, so the four honest votes split 2 and 2:

```mermaid
flowchart TD
    A["A<br/>w=7"] --- B["B<br/>w=4"]
    A --- C["C<br/>w=3"]:::path
    B --- D["D<br/>w=2 [2]"]
    B --- E["E<br/>w=2 [2]"]
    C --- F["F<br/>w=3"]:::path
    F --- G["G<br/>w=3 [3]"]:::path
    classDef path stroke-width:3px,stroke-dasharray:7 4
```

> The blocks with a dashed border, C, F and G, are Mallory's.
> Longest chain: G. The leaf with the most direct votes: also G (3 against 2). GHOST: at A, B has 4 and C has 3, so B;
> at B, D and E tie with 2 each. The specification breaks ties by "favoring block with lexicographically higher
> root", so every honest node picks the same sibling, and the next honest votes all go there. The honest majority
> wins although it was split.

Ties are not rare in practice: a new block with no votes yet often competes with a sibling that also has none. The
deterministic tie-break makes every node choose the same block, and Chapter 15 shows the additional weight, the
proposer boost, that the specification now gives to a timely new block in exactly this situation.

> **Design decision: GHOST instead of the longest chain**
>
> - **The question.** Which rule should pick the head from a tree of blocks? Decided in the beacon chain design,
>   2018; the "mini-spec" of November 2018 already has the rule used today.
> - **The options.** (a) Longest chain, as in Bitcoin. (b) Heaviest subtree weighted by validators' votes (GHOST).
>   (c) Compare only the direct votes on the leaves.
> - **The choice and the reason.** (b). It uses all the information that the votes carry: "Votes for two different
>   children of the same parent block should be taken as confirmation that all those validators favour the parent
>   block's branch, even if there is disagreement about the child blocks" (annotated specification). The rule
>   descends from Vlad Zamfir's Casper work (2015-2017), which combined GHOST with latest messages.
> - **If we had chosen differently.** (a) can let a branch win with a minority of the stake: 3 of 8 votes in the
>   first tree above. It also wastes the votes that Gasper collects anyway. Its honest advantage is large for the
>   network: a longest-chain protocol needs no head votes at all, so the 24,587 attestations per slot would exist only
>   for finality and could be spread out or delayed. (c) fails when honest votes split between siblings: 2 against 3
>   in the second example, although the honest side has 4 of 7.
> - **Status.** Mainnet since genesis (2020-12-01), with repairs (Chapter 15). PQ Orbit keeps the walk and counts only
>   the votes of the large validators (Section 14.12). Decoupled consensus, not scheduled, would keep a GHOST-style
>   walk but let votes expire (Chapter 31).

## 14.8 Latest messages: which votes count

### 14.8.1 The rule

GHOST needs a set of votes to weigh. Validators vote once per epoch, and a day has 86,400 s / 384 s = 225 epochs. So
a node that has run for a year has heard 365 × 225 = 82,125 votes from each validator. Which of them should count?

LMD-GHOST answers with its first three letters, **Latest Message Driven**: for each validator, only the most recent
vote that the node has received counts. The node's fork-choice store keeps one entry per validator
(`phase0/fork-choice.md`):

```python
@dataclass(eq=True, frozen=True)
class LatestMessage:
    epoch: Epoch     # the target epoch of the vote
    root: Root       # the head vote, beacon_block_root

# in Store:  latest_messages: dict[ValidatorIndex, LatestMessage]

def update_latest_messages(store, attesting_indices, attestation):
    target = attestation.data.target
    beacon_block_root = attestation.data.beacon_block_root
    non_equivocating_attesting_indices = [
        index for index in attesting_indices
        if index not in store.equivocating_indices]
    for i in non_equivocating_attesting_indices:
        if (i not in store.latest_messages
                or target.epoch > store.latest_messages[i].epoch):
            store.latest_messages[i] = LatestMessage(
                epoch=target.epoch, root=beacon_block_root)
```

"Latest" is measured by the vote's target epoch, not by arrival time. A vote from epoch 490,085 replaces one from
490,084; a late copy of an old vote changes nothing. Because an honest validator votes once per epoch, the epoch is
enough to order its votes. A validator that signs two different votes for the same epoch has equivocated: it can be
slashed, and once the node has the evidence it puts the validator in `equivocating_indices` and ignores its weight
(Chapter 15). The same vote arrives many times, alone on a subnet, inside aggregates and inside blocks; the rule makes
all copies after the first harmless.

Glamsterdam changes two details. The store orders votes by their slot instead of their target epoch, and it records next
to the root whether the voter saw the block's payload (`payload_present`, Chapter 16). A third change does not wait for
that fork: from 7 January 2027 until Izar, nodes accept no evidence of double votes (EIP-8560), so the set of ignored
validators does not grow; Chapter 15 explains why.

The weight of a block is then the sum of the effective balances of all validators whose latest vote names that block
or one of its descendants. The latest vote keeps its weight until the validator votes again. A validator that goes
offline keeps supporting the last block it voted for.

> **Example.** Memory. The store holds at most one `LatestMessage` per active validator: an 8-byte epoch and a
> 32-byte root, 40 bytes. For 786,795 validators that is 786,795 × 40 B = 31,471,800 bytes, about 31.5 MB, however
> long the node runs. A store of all votes ever received would grow by 786,795 entries every 6.4 minutes.

### 14.8.2 Why only the latest message

Consider three rules for the same input: count every vote ever received, count only the latest vote of each
validator, or count only the votes of the most recent slot. Seven validators, each with 32 ETH, and this tree:

```mermaid
flowchart TD
    A["A"] --- B["B"]
    A --- C["C"]
    C --- F["F"]
```

In epoch e, V1 to V5 vote for B, and V6 and V7 vote for C. In epoch e+1, V1 and V2 vote for F. Why they changed
does not matter for the counting: perhaps C's branch and its votes reached them late, perhaps they belong to Mallory.
Now count:

Table 14.2 - Three counting rules on the same votes (weights in votes of 32 ETH)

| Rule | Weight of B | Weight of C (C + F) | Head | Votes counted |
|---|---|---|---|---|
| All votes ever | 5 (V1-V5 in e) | 2 (V6, V7 in e) + 2 (V1, V2 in e+1) = 4 | B | 9 from 7 validators |
| Latest vote per validator | 3 (V3, V4, V5) | 4 (V6, V7, V1, V2) | F | 7 from 7 validators |
| Only the last slot | 0 | 2 (V1, V2, if they voted in the same slot) | F | 2 from 7 validators |

The first rule counts V1 and V2 on both sides. Its weights no longer mean "how much stake supports this branch now";
they mean "how much stake has supported it at some time, multiplied by how long". A validator's change of mind never
takes full effect, and a branch's weight can exceed the total stake. The third rule is current, but it decides the
head on a small sample: in Gasper, the votes of one slot are 1/32 of the stake. If those votes arrive late, the fork
choice has almost no honest input at all.

The latest-message rule sits between the two. Every validator counts exactly once, with its current view, so a
weight is always a fraction of the active stake. Statements like "this branch has more than half of all stake behind
it" become meaningful, and confirmation rules are built on them (Chapter 15). Memory stays bounded. The history agrees
with this reading: in August 2018 the design still used a rule called IMD GHOST ("Immediate Message Driven"), and the
November 2018 mini-spec replaced it with LMD GHOST, according to the annotated specification "due to concerns about
the stability properties of IMD GHOST".

> **Design decision: count only each validator's latest message**
>
> - **The question.** Which of a validator's votes should the fork choice count? Decided in November 2018.
> - **The options.** (a) All votes ever received (IMD GHOST). (b) The latest vote of each validator, kept until it
>   is replaced (LMD GHOST). (c) Only recent votes, which expire after a slot or a few epochs (FMD, RLMD GHOST,
>   Goldfish).
> - **The choice and the reason.** (b). Each validator weighs exactly its effective balance, a change of view takes
>   full effect at once, and the store needs one 40-byte entry per validator.
> - **If we had chosen differently.** (a) double-counts validators that change their view (9 votes from 7 validators
>   in Table 14.2) and lets weight grow with time instead of stake. (c) with one-slot expiry rests the head on 1/32 of
>   the stake per slot and is, in Francesco D'Amato's words about Goldfish, "vulnerable to temporary asynchrony: if the
>   network experiences delays and honest votes arrive late, the fork-choice becomes devoid of honest contributions".
>   The honest case for (c) is strong, and it is why the newer designs adopt it: under (b) old votes keep their weight
>   indefinitely, so an attacker "can accumulate votes across many slots and use them to reorg the chain later"
>   (D'Amato, 2026). Chapter 15 shows those attacks and the repairs that Gasper received instead.
> - **Status.** Mainnet since genesis (2020-12-01), and kept by PQ Orbit. Vote expiry with view-merge is part of
>   decoupled consensus (EIP-8453, draft, not scheduled; Chapter 31).

## 14.9 LMD-GHOST in the specification

### 14.9.1 The walk

Put the two halves together. The specification's `get_head` (`phase0/fork-choice.md`, consensus-specs master of
22 December 2026, which wraps block roots in a `ForkChoiceNode` "to support upgradability") is short:

```python
def get_head(store):
    # Get filtered node tree that only includes viable branches
    nodes = get_filtered_node_tree(store)
    # Execute the LMD-GHOST fork choice
    head = ForkChoiceNode(root=store.justified_checkpoint.root)
    while True:
        children = [child for child in get_node_children(store, head)
                    if child in nodes]
        if len(children) == 0:
            return head
        # Ties broken by favoring block with lexicographically higher root
        head = max(children,
                   key=lambda child: (get_weight(store, child), child.root))
```

and the weight of a block is the attestation score plus, in one case, a proposer score:

```python
def get_attestation_score(store, node, state):
    unslashed_and_active_indices = [
        index for index in get_active_validator_indices(
            state, get_current_epoch(state))
        if not state.validators[index].slashed]
    return Gwei(sum(
        state.validators[index].effective_balance
        for index in unslashed_and_active_indices
        if (index in store.latest_messages
            and index not in store.equivocating_indices
            and is_ancestor(store,
                            get_supported_node(store,
                                               store.latest_messages[index]),
                            node))))
```

Read it against sections 14.7 and 14.8:

- **Where the walk starts.** Not at genesis but at the root of the **justified checkpoint**, a block that Casper FFG
  has already marked as protected (Chapter 15). Blocks before it are not reconsidered. `get_filtered_node_tree`
  also removes branches whose view of justification and finality disagrees with the store; that too belongs to
  Chapter 15.
- **What a vote supports.** `is_ancestor(vote, node)` is true when the voted block is `node` or a descendant of it.
  This is the subtree rule.
- **What a vote weighs.** The validator's effective balance, read from the state of the justified checkpoint, so all
  nodes with the same justified checkpoint use the same weights.
- **Which votes are ignored.** Slashed validators and validators in `equivocating_indices`.
- **The extra term.** `get_weight` adds `get_proposer_score` to every ancestor of `store.proposer_boost_root`, the
  block of the current slot if it arrived on time. That is the **proposer boost**, 40 % of one slot's committee
  weight (`PROPOSER_SCORE_BOOST` = 40). It is a repair for attacks that Chapter 15 describes, with the exact
  conditions.

The specification's version recomputes every weight from scratch, which is slow; it states that it is "constructed
for ease of understanding rather than for optimization" and points to optimized alternatives. Production clients keep
the weights in incremental structures and apply only the changes when latest messages move.

The handlers make the store change over time: `on_block` adds blocks, `on_attestation` adds votes through
`update_latest_messages`, `on_attester_slashing` adds equivocators, and `on_tick` advances the clock. A node calls
`get_head` whenever it needs the head: to attest, to propose, or to tell its execution client which block is the head
(Chapter 13).

### 14.9.2 A worked example over two slots: the late block

Now follow the case from section 14.1 with real proportions. Write c for the weight of one slot's votes,
about 24,587 validators. The tree before slot N is a line ending in P, the block of slot N-1.

**Slot N.** Alice's block X is published late. Suppose 30 % of the committee of slot N receive it before the 4-second
deadline and vote for X; 70 % have not seen it and vote for P, their head at that moment. Bob's node receives X at
t = 5 s. Its view at the end of slot N:

```mermaid
flowchart TD
    anc["...<br/>(older votes on<br/>P's ancestors)"] --- P["P<br/>[0.7c from committee N]"]
    P --- X["X<br/>[0.3c]"]
```

The numbers in brackets are the direct votes from the committee of slot N. The older votes sit on the ancestors of
P, at the top.

A vote for P is not a vote against X. P has one child, so the walk reaches P and steps into X, the only child. The
head is X.

**Slot N+1, case 1.** Carol received X in time and builds Y on X. The tree is still a line, the walk ends at Y, and
the 0.7c votes for P cost nobody anything. This is the normal case: late blocks rarely create forks.

**Slot N+1, case 2.** Carol did not see X before she proposed, so she builds Y on P. Now P has two children:

```mermaid
flowchart TD
    P["P"] --- X["X<br/>[0.3c]"]
    P --- Y["Y<br/>[0]<br/>Carol's timely block<br/>of slot N+1"]
```

Without any boost, X weighs 0.3c (about 7,376 validators) and Y weighs 0. Every node that has both blocks walks from
P into X, so the committee of slot N+1 votes for X, and Carol's timely block is orphaned by a late one. With the
proposer boost, Y weighs 0.4c until the end of slot N+1, more than X's 0.3c, so the committee of N+1 votes for Y.
Their votes then make Y heavy enough without the boost. Which outcome is right, and how Mallory exploits each version,
is the subject of Chapter 15; the late-block re-org rule that lets Carol deliberately build on P is in Chapter 16.

The lesson for a network engineer is that the fork choice is only as good as the delivery of blocks and votes before
the deadlines. A block that misses the 4-second mark loses most of its committee's votes to its parent. A vote that
misses the next proposer's view does not shape the next block.

## 14.10 Block proposal

The proposer is the one validator per slot whose message is a block. The honest validator specification gives the
procedure. At the start of its slot the proposer runs `on_tick`, applies the queued attestations of the previous slot,
and computes `head = get_head(store)`. It may then replace the head by its parent with `get_proposer_head`, the
late-block re-org rule (Chapter 16), and it builds a block whose parent is the result; the parent's slot must be
strictly lower than the new block's slot. The block is a `BeaconBlock` with five fields:

```python
class BeaconBlock(Container):
    slot: Slot
    proposer_index: ValidatorIndex
    parent_root: Root
    state_root: Root
    body: BeaconBlockBody
```

The proposer signs it with domain `DOMAIN_BEACON_PROPOSER` and publishes the `SignedBeaconBlock` on the gossip topic
for blocks (Chapter 19). The body is where the network's other messages end up. In Electra and Fulu it contains:

- `randao_reveal` (section 14.4.1) and `graffiti`, 32 free bytes;
- `attestations`: at most 8 aggregates, which the proposer builds from the aggregates it received (Chapter 21);
- `proposer_slashings` and `attester_slashings`: evidence of equivocation (Chapter 15). From 7 January 2027 to Izar the
  second list must be empty (EIP-8560);
- `voluntary_exits` and `bls_to_execution_changes`: validator management;
- `deposits` and `eth1_data`: the old deposit mechanism, unused since Fulu. Hegotá removes both fields (EIP-8015,
  Scheduled);
- `sync_aggregate`: the signatures of the sync committee, for light clients (Chapters 21 and 22);
- `execution_payload`: the execution-layer block, obtained from the execution client through the Engine API
  (Chapter 13) or from an external builder (Chapter 16);
- `blob_kzg_commitments` and `execution_requests`: commitments to blob data (Chapter 23) and requests such as
  deposits and withdrawals that come from the execution layer.

Why put votes into blocks at all, when every node already receives them by gossip? There are three reasons. First,
only votes recorded in the chain count for finality and earn rewards (Chapter 15); a vote that exists only in gossip
leaves no trace in the state. Second, the fork choice also reads votes from blocks (`on_attestation` with
`is_from_block = True`), so a node that missed a vote on the network still learns it from the next block. Third, a
node that syncs later (Chapter 22) can rebuild the history of votes from blocks alone. A vote of slot N can be
included from slot N+1 on (`MIN_ATTESTATION_INCLUSION_DELAY` = 1).

Producing two different blocks for the same slot is an equivocation like a double vote: anyone who sees both signed
headers can build a `ProposerSlashing`, and the proposer loses part of its stake (Chapter 15). From Gloas (mainnet on
26 January 2027) the proposer's block no longer contains the execution payload itself; a builder publishes it
separately. Chapter 16 describes that change.

## 14.11 The payload of the consensus network

We can now list the consensus messages that a slot produces and say why each one exists. Table 14.3 uses the
reference validator set of 18 November 2026. The first three rows are produced by the mechanisms of this chapter.

Table 14.3 - Consensus messages per slot on mainnet (Fulu rules, 786,795 active validators)

| Message | Produced by | Count per slot | Size | Why it exists | Details |
|---|---|---|---|---|---|
| `SignedBeaconBlock` | the proposer | 1 (0 if the slot is empty) | about 80 KiB compressed on average (see the note below) | extends the chain; records votes and evidence | 16, 19 |
| `SingleAttestation` | every member of the slot's 64 committees | 786,795 / 32 ≈ 24,587 | 240 bytes | head vote for LMD-GHOST, FFG vote for finality | 21 |
| `SignedAggregateAndProof` | about 16 aggregators per committee | 64 × 16 ≈ 1,024 | about 493 bytes | compresses each committee's votes for the next proposer and all nodes | 21 |
| `SyncCommitteeMessage` and contributions | the 512-member sync committee | 512 messages, plus contributions | 144 bytes per message | lets light clients follow the head | 21, 22 |
| `DataColumnSidecar` | the proposer | up to 128 columns | depends on blob count | blob data, sampled by columns (PeerDAS) | 23 |
| slashings, exits, BLS credential changes | anyone who has them | rare | small | evidence and validator management | 15 |

The sizes of the vote containers are SSZ sizes before compression and gossip framing; with the framing, a
`SingleAttestation` is about 297 bytes and an aggregate about 555 bytes on the wire (Chapter 21). The block size
needs care, because two different figures circulate. The execution payload dominates the block. A measurement of
1,000 mainnet blocks at the 60M gas limit (October 2026, in the EIP-7928 size analysis) found a mean
snappy-compressed execution block of 79.0 KiB (RLP encoding). That is the "about 80 KiB" of Chapter 1. It is a
size of the execution block, not a measured size of the whole `SignedBeaconBlock`. The consensus part adds at most
eight aggregates of about 3.3 KB each before compression (section 14.11.1), mostly bitfields that compress well,
plus a sync aggregate and some fixed fields. A consensus-specs pull
request of May 2026 (#5181) gives "~150 KiB/slot post-Deneb" for full blocks as streamed over request/response.
That is a developer's rough estimate with no stated method or encoding, not a measurement. The ceiling is much
higher: a gossip message may be up to `MAX_PAYLOAD_SIZE` = 10 MiB.

Look at the second row. It is the only row whose count grows with the number of validators, and it dominates the
table by two orders of magnitude in count. Its size follows directly from the decisions of this chapter:

```text
votes per epoch  = active validators              = 786,795
votes per slot   = active validators / 32          = 24,587
bytes per slot   = 24,587 × 240 B                  = 5,900,880 B ≈ 5.9 MB
checks, one node seeing all = 24,587 / 12 s        ≈ 2,049 per second
votes per subnet = 24,587 / 64 committees          ≈ 384 (92,160 B)
```

All 24,587 votes of a slot are due at the same moment, the 4-second mark, so they arrive as a burst, not as a steady
stream (Chapter 16). And the next proposer needs them within about 8 seconds.

### 14.11.1 The first look at aggregation

Suppose the next proposer put every vote of slot N into its block as it is. The signatures alone would take
24,587 × 96 B = 2,360,352 bytes, about 2.36 MB, in every block, and every node importing the block would check 24,587
signatures. This is where BLS aggregation enters. All members of the slot who saw the same head signed the same
`AttestationData` (since Electra, across all 64 committees), and BLS signatures on one message add up into one
96-byte signature (Chapter 2). The block then needs one signature plus one bit per voter:

```text
bits for one slot: 24,587 bits + 1 end bit = 24,588 bits -> 3,074 bytes
one on-chain attestation:
    3,074 (bits) + 128 (data) + 96 (signature)
  + 8 (committee_bits) + 4 (offset)  = 3,310 bytes, about 3.3 KB
instead of 24,587 × 240 B, about 5.9 MB of single votes
```

The same addition happens earlier, inside each committee, so that the network carries about 1,024 aggregates to every
node instead of 24,587 single votes. Chapter 21 (Attestations on the wire) follows that pipeline stage by stage, with
subnets, aggregator selection and the arithmetic for one node. For this chapter the conclusion is enough: Gasper's
"everyone votes once per epoch" is affordable only because signatures can be added together. That property is the
first thing the post-quantum transition removes.

## 14.12 What changes in the post-quantum era

Nearly every message in this chapter is authenticated by a BLS signature on the BLS12-381 curve: attestations,
blocks, the RANDAO reveal, aggregator selection proofs and sync-committee messages. Validator identities are 48-byte
BLS public keys. A large quantum computer would break this cryptography (Chapter 25), and anyone could then forge
votes, with the weight of other people's stake, for any branch. LMD-GHOST would follow the forger.

The structures themselves (slots, epochs, committees, the fork-choice walk) do not depend on elliptic curves. What
depends on them is the arithmetic of section 14.11. The post-quantum signatures in the specification of the Izar fork
are leanXMSS signatures of 2,264 bytes (`XMSS_SIGNATURE_SIZE`, 23 December 2026; the scheme is under audit; Chapter 26,
Section 26.8.4). They cannot be added together. A proof can replace the signatures of a committee, but it takes about
250 KiB and a proof system that is not finished (Chapter 27). With today's validator set, the single votes of one slot
would carry 24,587 × 2,264 B = 55,664,968 bytes, about 55.7 MB of signatures, against 2.36 MB with BLS. leanXMSS is
also stateful: each key leaf may sign only one message, so the number of a validator's votes and the record of its
used leaves become part of key management.

**PQ Orbit: fewer voters, and only the large ones count.** The design Scheduled for Izar (EIP-8558, 22 December 2026,
no date) keeps the slots, the epochs, the 128-byte vote and LMD-GHOST. It changes who votes. In each epoch a **core** of
7,168 validators with the largest balances votes, and an **orbit** of 1,024 others, drawn anew for every epoch
without regard to balance. That makes 8,192 / 32 = 256 votes per slot, in two committees of 128 on one subnet, and
256 × 2,264 = 579,584 bytes of signatures. The proposer puts these signatures into its block one by one, so nothing
waits for a proof system. The fork choice counts the latest votes of the core only: `get_attestation_score` sums over
the core of the justified state, and the proposer boost is 40 % of one slot's share of the core's stake. Votes of the
orbit are included in blocks and paid, but they have no weight. Every active validator that is not slashed can still
be drawn as a proposer, in proportion to its balance. Section 31.6 has the full description and the price.

Two other designs keep the vote of every validator. Neither is scheduled (Chapter 31):

- **PQ-Gasper** (branch `pq` of the consensus specifications) keeps everything in this chapter: 12-second slots,
  32-slot epochs, once-per-epoch votes, LMD-GHOST and Casper FFG. It reduces the committees per slot from 64 to 16,
  selects 4 aggregators per committee deterministically, and compresses the votes with proofs. It is the reference
  for an aggregation step that may follow PQ Orbit.
- **PQ-DC** is the post-quantum version of decoupled consensus (EIP-8453): a small group of head voters per slot, with
  vote expiry instead of latest messages, and separate finality votes of the whole set, off the critical path. It
  replaces three decisions of this chapter at once: the coupled attestation, the once-per-epoch vote of every
  validator, and the latest-message rule. It is a long-term research line.

Chapter 28 redoes the attestation pipeline with aggregated post-quantum signatures, Chapter 29 shows a fork choice
built from scratch for them (lean consensus), and Chapter 31 compares the designs with full load arithmetic.

## Summary

- Time on the beacon chain is arithmetic on each node's clock: 12-second slots with at most one block each, and
  32-slot epochs of 6.4 minutes; no message carries the time.
- Weight in the fork choice is effective balance, but the number of messages grows with the number of validators;
  this is why EIP-7251 (Electra) raised the maximum effective balance to 2,048 ETH.
- Duties come from the chain's own randomness (RANDAO): committees are fixed one epoch ahead so that validators can
  join the right subnet, and proposers are drawn with probability proportional to stake.
- Every active validator votes exactly once per epoch, in one randomly assigned committee; with 786,795 validators
  this gives 64 committees of 384-385 members per slot and about 24,587 votes per slot.
- Committees are reshuffled every epoch with a swap-or-not shuffle and have at least 128 members, so that a
  one-third attacker almost never controls two thirds of a committee by chance.
- One 128-byte `AttestationData` carries the head vote (`beacon_block_root`) for LMD-GHOST and the source and target
  checkpoints for Casper FFG; since Electra the committee index travels outside the signed data.
- GHOST picks the head by walking from the justified checkpoint into the heaviest subtree, because votes for siblings
  still support their parent and the longest chain can be held by a minority.
- Only each validator's latest vote counts, so every validator weighs exactly its effective balance once; the price
  is that old votes keep their weight indefinitely, which attackers exploit (Chapter 15).
- A block or vote that misses its deadline loses its effect on the fork choice; the consensus rules make delivery
  time part of correctness.
- About 24,600 signed votes per slot are affordable only with BLS aggregation; post-quantum signatures remove that
  property. The scheduled answer, PQ Orbit, lets 256 validators vote per slot and counts only the large ones.

## Check yourself

1. A node's clock is 15 seconds fast. Which of the fork-choice checks in section 14.6.3 will make it behave wrongly,
   and how?
2. Compute the number of committees per slot and the committee size for 200,000 active validators, and for
   1,000,000.
3. In the first tree of section 14.7.1, two validators that voted for D change their vote to G. Recompute all weights
   and the head.
4. Why does the shuffle use a construction that can place a single index, instead of Fisher-Yates?
5. A validator voted for B in epoch 100 and for C in epoch 101; the vote of epoch 100 arrives at a node after the vote
   of epoch 101. What does the node store, and why?
6. Why is a vote for the parent P not a vote against Alice's late block X, as long as nobody builds a sibling of X?
7. If every validator consolidated from 32 ETH to 2,048 ETH, how many attestations per slot would the same total
   stake produce? What would not change?
8. Why do blocks carry attestations, although every node receives the attestations by gossip?
9. What would a longest-chain fork choice save the network, and why did Ethereum not take that saving?

### Answers

1. The node believes it is one slot later than everyone else. The check `current_slot >= data.slot + 1` lets the
   votes of slot N into its fork choice while honest nodes are still in slot N. At epoch boundaries the check
   `target.epoch in [current_epoch, previous_epoch]` can make it discard valid votes from the previous epoch as too
   old. Its own validators attest and propose a slot early, before the block they should vote on exists. The
   specification assumes clocks within one slot (12 s) of each other; 15 s breaks that assumption.
2. 200,000 // 32 = 6,250; 6,250 // 128 = 48 committees per slot, of 6,250 / 48 ≈ 130 members. 1,000,000 // 32 =
   31,250; 31,250 // 128 = 244, capped at 64, so 64 committees of 31,250 / 64 ≈ 488 members.
3. D = 1, E = 2, B = 3; G = 3, F = 4, C = 5. At A, C (5) beats B (3); C has one child F, F one child G: the head is G.
4. Light clients and other nodes often need only one committee; swap-or-not computes the position of each needed
   index directly, while Fisher-Yates must process the whole list of 786,795 indices.
5. It keeps the epoch-101 vote for C. `update_latest_messages` replaces an entry only if the new target epoch is
   higher, so the late epoch-100 vote is ignored.
6. GHOST only compares siblings. P's single child X is chosen whatever P's weight is; the votes for P only matter
   when P has two children.
7. The number of validators would fall by a factor of 64 for that stake, so 24,587 / 64 ≈ 384 votes per slot. Fork
   choice weights and finality thresholds would not change, because they count stake.
8. Only on-chain votes count for finality and rewards; blocks deliver votes that a node missed; and a syncing node can
   rebuild the votes from blocks alone.
9. It would need no head votes, so no burst of 24,600 votes before each block. Ethereum needed the votes anyway for
   finality, and the longest chain lets a minority branch win and ignores what the votes say about honest views.

## Terms introduced

- **Slot** - a 12-second period in which at most one block may be proposed.
- **Epoch** - 32 slots (6.4 minutes); the period in which every active validator votes once and duties are assigned.
- **Checkpoint** - the block at the first slot of an epoch, or the latest block before it; the unit of Casper FFG.
- **Validator** - a staking identity in the beacon state with a BLS public key, an effective balance and an index.
- **Validator index** - a validator's position in the state's validator list, used on the wire instead of its key.
- **Active validator** - a validator whose activation epoch has passed and whose exit epoch has not.
- **Effective balance** - a validator's balance rounded down to whole ETH and capped (32 ETH, or 2,048 ETH for
  compounding validators since Electra); the weight of its votes.
- **Churn limit** - the amount of stake that may enter, leave or consolidate per epoch.
- **RANDAO mix** - a random value in the state, updated by every block with the hash of the proposer's RANDAO reveal.
- **RANDAO reveal** - the proposer's BLS signature over the epoch number, carried in every block.
- **Seed** - the hash of a RANDAO mix and an epoch number from which committees and proposers are computed.
- **Lookahead** - how far in advance duties are known: one epoch for committees, and since Fulu also for proposers.
- **Beacon committee** - a randomly chosen group of validators that attests in one slot; 64 per slot on mainnet.
- **Swap-or-not shuffle** - the permutation used to form committees; it can place a single index without shuffling the
  whole list.
- **Attestation** - a validator's signed vote, containing a head vote and an FFG vote.
- **Head vote** - the `beacon_block_root` field of an attestation: the block the validator sees as head.
- **FFG vote** - the `source` and `target` checkpoints of an attestation, used by Casper FFG.
- **`AttestationData`** - the 128-byte signed content of an attestation.
- **`SingleAttestation`** - the 240-byte network container for one unaggregated vote (since Electra).
- **Fork choice** - the rule that selects one head block from a tree of blocks and votes.
- **GHOST** - Greedy Heaviest-Observed Sub-Tree: at each fork, follow the child whose subtree has the most weight.
- **LMD-GHOST** - GHOST in which each validator's weight counts only for its latest message.
- **Latest message** - the most recent vote (by target epoch) received from a validator, stored as epoch and root.
- **Subtree weight** - the sum of the effective balances of validators whose latest vote names a block or one of its
  descendants.
- **Proposer boost** - extra weight, 40 % of one slot's committee weight, given to the timely block of the current
  slot (explained in Chapter 15).
- **Gasper** - Ethereum's consensus protocol: LMD-GHOST plus Casper FFG, joined by the attestation.

## Sources and further reading

Primary sources:

- Consensus specifications, <https://github.com/ethereum/consensus-specs> (commit `b756863`, 25 December 2026):
  `specs/phase0/beacon-chain.md` for the time constants, `Validator`, `AttestationData`, `get_seed`,
  `compute_committee`, the shuffle and proposer selection; `specs/phase0/fork-choice.md` for `get_head`,
  `get_weight`, `validate_on_attestation` and `update_latest_messages`; `specs/phase0/validator.md` for duties,
  lookahead and how to fill an attestation; `specs/electra/beacon-chain.md` for `SingleAttestation`,
  `committee_bits` and the 2,048 ETH cap; `specs/fulu/beacon-chain.md` for `proposer_lookahead`;
  `specs/gloas/beacon-chain.md` and `fork-choice.md` for the changes of Glamsterdam; `specs/izar/beacon-chain.md` and
  `fork-choice.md` for the core, the orbit and what counts.
- Buterin et al., "Combining GHOST and Casper" (the Gasper paper), <https://arxiv.org/abs/2003.03052> - the protocol
  with proofs.
- EIP-7549, "Move committee index outside Attestation", <https://eips.ethereum.org/EIPS/eip-7549> - the 1,366 to 22
  argument.
- EIP-7251, "Increase the MAX_EFFECTIVE_BALANCE", <https://eips.ethereum.org/EIPS/eip-7251> - fewer validators for
  fewer messages.
- EIP-7917, deterministic proposer lookahead, <https://eips.ethereum.org/EIPS/eip-7917> - proposers known one epoch
  ahead (Fulu).
- EIP-8061, <https://eips.ethereum.org/EIPS/eip-8061>, and EIP-8045, <https://eips.ethereum.org/EIPS/eip-8045> - churn
  limits, and no slashed proposers (Glamsterdam).
- EIP-8558 (PQ Orbit), <https://eips.ethereum.org/EIPS/eip-8558>, and EIP-8561,
  <https://eips.ethereum.org/EIPS/eip-8561>
  - who votes in Izar, and the maximum effective balance of 8,192 ETH.
- Neu, Tas and Tse, "Ebb-and-Flow Protocols", <https://arxiv.org/abs/2009.04987> - why an available chain is paired
  with a finality gadget, and the first attack on Gasper.
- D'Amato, Neu, Tas and Tse, "Goldfish", <https://arxiv.org/abs/2209.03255> - the vote-expiry alternative to latest
  messages.

Explanations and discussion:

- Ben Edgington, *Upgrading Ethereum*, "LMD Ghost", <https://eth2book.info/latest/part2/consensus/lmd_ghost/> - the
  clearest prose account of GHOST, latest messages and their history.
- Same book, "Committees", <https://eth2book.info/latest/part2/building_blocks/committees/>, and "Shuffling",
  <https://eth2book.info/latest/part2/building_blocks/shuffling/> - committee sizes and swap-or-not.
- Same book, "Randomness", <https://eth2book.info/latest/part2/building_blocks/randomness/> - RANDAO and the seed
  lookahead.
- Same book, preset and configuration notes, <https://eth2book.info/latest/part3/config/preset/> and
  <https://eth2book.info/latest/part3/config/configuration/> - the reasons for 32 ETH, 32-slot epochs and 12-second
  slots.
- Ben Edgington, "Upgrading Finality 1: Decoupling Consensus" (11 May 2026),
  <https://consensus.ethereum.foundation/blog/upgrading-finality-edition-1> - why the coupled attestation is now seen
  as a limit.
- Francesco D'Amato, "Unblocking faster finality with decoupled consensus" (28 March 2026),
  <https://ethresear.ch/t/unblocking-faster-finality-with-decoupled-consensus/24527> - the trade-off between committee
  size, slot time and finality.
- Vitalik Buterin, "LMD GHOST with ~256 validators and a fast-following finality gadget" (2025),
  <https://ethresear.ch/t/lmd-ghost-with-256-validators-and-a-fast-following-finality-gadget/22856> - the origin of
  the small-committee alternative.
- Optimised fork-choice implementations referenced by the specification, <https://github.com/protolambda/lmd-ghost>.

