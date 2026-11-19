[toc]


## Introduction

This document was written immediately after the Cambridge workshop in October 2026. It outlines open questions in the decoupled consensus design space, with topics at varying levels of analysis.

Note, this is not an exhaustive list of open questions.

## Instant target support

Height is advanced as soon as the target quorum is reached, without waiting for the round to end. Validators who didn’t vote in that round can immediately begin voting on a new target once the height advances. The same applies to finality: whenever this section refers to the target, the statement also applies to the finality target.

For this to work properly, the following are needed:
* Track participation so that no signals are lost to the rewards system.
* Use the most recent stable target across branches.
* Pay rewards for votes for the previous target.

Separating `height_participation` from `round_participation` should likely be sufficient. Use `height_participation` to compute quorums for progress, justification, and finality. Use `round_participation` to process rewards and penalties, including the inactivity leak. `height_participation` could also serve as a fallback participation signal if the height has not advanced for more than one round. In that case, validators that have already performed their duties for the stalled height would not need to cast an attestation in every round.

As soon as the height advances, validators should begin attesting to a new target. Using the target from the most recent Goldilocks `fg_confirmed` provides the necessary stability across branches: `fg_confirmed` represents a fast lock, which implies support from a majority of the Goldfish committee.

Even when validators use the most recent target, attestations supporting the previous target may not yet have been included on-chain, causing honest participation to go untracked. One solution is to record votes for the previous height in `round_participation`.

Having validator committees overlap across round boundaries when voting on the same height would limit the efficiency gains of early advancement. To make the most of this mechanism, committees should either be shuffled infrequently or use only a small number of permutations per round.

Additionally, it would be valuable to count votes from previous rounds that help advance the current height. For these votes, we could record only `height_participation`.

In the case of a mixed certificate, progress should not advance until the end of the next round. This ensures that the entire validator set has had a chance to vote. It remains an open question whether processing a mixed quorum requires any additional records in the beacon state under the proposed mechanism of the instant height advancement.

## Beacon committees

The security of LMD-GHOST committees depends heavily on the shuffling mechanism. An adversary who exploits weaknesses in the shuffling could capture a slot committee. To mitigate this risk, the existing mechanism uses a strong shuffling algorithm and the most recent randomness accumulated by the chain: the RANDAO mix at the end of epoch `epoch(attestation) - 2`.

This creates a tight dependency between retrieving the beacon state that provides the RANDAO mix and validating an attestation signature received over the wire. The more branches the block tree has, the worse this becomes—and during prolonged periods of non-finality, the problem can become particularly severe.

Decoupling implies different committee selection mechanism for available chain and finality gadget.

### FG committees

FG committees are needed to schedule attestation broadcasts and balance load at the P2P layer. They can also bind each validator’s attestation to a specific time window (a sub-round), reducing the potential for the minority discouragement attacks. See the [rewards proposal](https://notes.ethereum.org/@anderselowsson/DC_rewards_noSG) document for details.

If slots are decoupled from sub-rounds, network load from beacon blocks, payloads, and blobs may vary between sub-rounds. Validators may therefore prefer to vote in sub-rounds that put less stress on the network, since their attestations are more likely to reach a proposer in time. Keeping FG committees stable for too long, or selecting committees without relying on the chain’s randomness, could increase the attack surface.

In summary, FG committees could still be selected through shuffling, using a distant RANDAO mix that remains stable across branches during periods of non-finality. Committee lifetimes should also be extended to make the [Instant height support](#Instant-height-support) mechanism more efficient.

The encoding of `aggregation_bits` is also tightly coupled to beacon committee selection.

In Gasper, an attestation’s `aggregation_bits` can refer only to validators active at `epoch(attestation)`. Under the state transition, validators that have only recently activated or have exited cannot be included in `aggregation_bits`. This behavior is enforced by taking `MAX_SEED_LOOKAHEAD` parameter into account when computing activation and exit epochs.

Because of the `aggregation_bits` encoding, divergence of a validator set becomes another input to committee selection.

It is highly desirable for newly activated validators to become eligible for inclusion in `aggregation_bits` as soon as possible to avoid penalties. A separate `MAX_SEED_LOOKAHEAD` parameter could also be used for activations to extend the grace period between the epoch used for the encoding and the validators’ activation. Because activations are gated by finality, all epochs after the most recently finalized epoch have the same set of newly activated validators. Thus, using the most recently finalized epoch would make sense from the activations perspective.

In addition to `aggregation_bits`, an attestation could include the epoch used to determine the validator set represented by those bits. This epoch should not be signed, but the state transition function must constrain its value to prevent the use of epochs that are too far in the past.

Validators who have exited since the epoch used to determine the committee set for `aggregation_bits` can be excluded from participation, regardless of whether their bit is set. This would allow older aggregates to be included on-chain (suggested by Terence).

As a side effect, `MAX_SEED_LOOKAHEAD` may no longer need to apply to exit epoch computation, potentially speeding up exits slightly.

Using the same `epoch` for RANDAO mix selection and `aggregation_bits` encoding would be beneficial. During prolonged non-finality, advancing the `epoch` would help prevent committees from remaining unchanged for too long.

### Goldfish committees

Using VRF-based committee selection for Goldfish is highly desirable, as it can prevent attacks that rely on knowing committee members in advance.

There is also a desire to make the number of seats assigned to each validator dependent on its balance. The proposed algorithm is as follows:

```python
def get_committee_seats_per_validator(slot_signature: bytes,
                                      balance: Gwei,
                                      total_balance: Gwei,
                                      TARGET_COMMITTEE_SIZE: uint64) -> int:

    balance_per_committee_seat = max(1, total_balance // TARGET_COMMITTEE_SIZE)
    seats = balance // balance_per_committee_seat
    random_value = bytes_to_uint64(hash(slot_signature)[:8]) % balance_per_committee_seat
    remainder_balance = balance % balance_per_committee_seat
    seats += 1 if random_value < remainder_balance else 0
    return seats
```

VRF-based selection has the following implications:
* Committee sizes vary from slot to slot.
* Goldfish committees may differ across branches.
* Validators could precompute public keys to increase their chances of securing a seat on a committee for a particular slot.

When a committee is larger than its target size, an adversary may be able to meet the majority threshold without controlling a majority of the validator set. This could be mitigated by raising the confirmation, fast lock and lock retreat thresholds, though further analysis is needed. Preliminary calculations suggest a 60% threshold with `TARGET_COMMITTEE_SIZE = 512`.

The idea is to mix RANDAO into the selection proof computation to prevent public key precomputation attacks, and to use a reasonably recent `epoch` to determine each validator’s `balance` and the `total_balance`. If possible, Goldfish and FG committee selection should use the same RANDAO mix and epoch. Both issues require further analysis.

#### Selection proof inclusion

Goldfish votes are included on-chain for view-merge, rewards and builder payments. Under the proposed algorithm, selection proofs cannot be aggregated. At 96 bytes per BLS proof, a 512-member committee would require 48 kB of proofs. It would therefore be highly beneficial to avoid including these proofs on-chain.

An honest proposer has all the selection proofs and can broadcast them alongside the block or include them in the block’s network message. A block can then be applied to the `Store` only if every vote has a valid selection proof.

After applying a block, a node can discard the selection proofs. Proofs that are not associated with any known block can be discarded after a relatively short period.

### DoS protection

With the new committee selection mechanism, we need to define P2P rules for attestations and Goldfish votes that meet all the requirements for preventing DoS attacks on the network.

## Rewards

There is a proposal on the rewards computation:
* https://notes.ethereum.org/@anderselowsson/DC_rewards_noSG

Note that this proposal requires tracking the inclusion distance of target votes, unlike the mechanism in the existing protocol. The first step in calculating rewards is to ensure that the beacon state contains all the information needed to distribute them:
* Inclusion distance
* `prev_round_participation`
* `curr_round_participation`
* `height_participation`

Rewards should be round-based when the height advances every round. If the height stalls, `height_participation` may be used to process rewards, avoiding both repeated attestations from validators who have already participated and penalties for validators who attested to that height in one of the previous rounds.

Rewards for the previous target should also be tracked, potentially until the end of the next round – that is, `round(attestation) + 1`.

Finality and target rewards seem clear, but timeout rewards still need to be worked out.

Attestations need to track `sub_round` to disincentivize the minority discouragement attack described in the rewards document.

## Builder payments

The builder payment mechanism introduced by ePBS should switch from epoch-based to slot-based. Given the security properties of Goldfish fork choice, having at least one honest proposer in a subsequent slot should be enough to ensure that all Goldfish votes cast during a given slot are included. The problem therefore boils down to identifying a slot interval in which an honest proposer appears with a hight probability.

Proposers who include those votes should likely be rewarded, even if they include them several slots after the votes were cast.

## Transition

Preserving accountable safety during the transition requires the chain to remain capable of processing attester slashings from the previous protocol. This does not seem like a major issue, as support for them could be removed in a subsequent hard fork.

The fork-choice transition still needs to be worked out.

## Slasher

Slasher needs new logic.

## Fast confirmation

What to expose to a user in case of low participation?

## Goldilocks parameters
* Locking period
* Threshold
* Honest leaking under low participation

## Finalize a payload?

> [name=potuz]
> A payload associated with the block can still be finalized nonetheless.

We can finalize a status of a payload associated with the beacon block. Needs evaluation of the full set of changes.
