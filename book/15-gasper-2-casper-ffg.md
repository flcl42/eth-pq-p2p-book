# Chapter 15. Gasper II: Casper FFG, finality, attacks and repairs

> **In one paragraph.** Chapter 14 gave us a chain that always has a head but never a guarantee: LMD-GHOST can
> change its mind about any block. This chapter adds the second half of Gasper, the finality gadget Casper FFG. We
> follow justification and finalization on concrete epochs, state the two slashing conditions with an example of
> each, and show why two conflicting final blocks would cost at least one third of all stake. Then we tell the
> history of the seam between the two halves: a series of attacks and repairs, each with the timing it demands from
> the network. At the end you can explain why finality takes about 13 minutes, who will vote for it after the Izar
> fork, and why some designs of Chapter 31 want to replace the whole construction.

**You need:** Chapter 7 (Consensus basics), Chapter 14 (Gasper I: slots, committees, votes, LMD-GHOST).
**You will meet again:** Chapter 16 (the slot deadlines and the late-block re-org rule), Chapter 21 (how
attestations travel), Chapter 29 (3SF-mini), Chapter 31 (PQ Orbit, and the designs that would replace Gasper).

## 15.1 The problem: when may Bob stop worrying?

Bob runs an exchange. Alice deposits 1,000 ETH, and the deposit sits in the block of slot N. Bob wants to credit
Alice's account. Chapter 14 showed how Bob's node picks the head of the chain with LMD-GHOST: it starts at a known
block, and at every fork it walks into the subtree that carries the most weight from the validators' latest votes.
The rule gives Bob a head in every slot. It does not tell him whether the block of slot N will still be in the chain
tomorrow. A new set of votes can always move the head to another branch.

The naive answer comes from proof-of-work: wait for k more blocks. In Bitcoin a block buried under six others is
expensive to remove, because an attacker must redo the work of seven blocks faster than everyone else. The
confirmation is probabilistic, but every extra block raises the price.

In proof-of-stake this argument breaks. A vote costs nothing to produce. A validator can sign votes for two
competing branches at the same time, and nothing physical stops it. A branch with many votes is not expensive to
build; it is only expensive if signing on both sides is *punished*. And a rule of the form "wait for k blocks" gives
no clear moment at which Bob is safe, only a probability that depends on how honest and how well connected the
validators are.

So the problem has three parts:

1. Bob needs a block after which the protocol promises "this will never be reverted", not "this is unlikely to be
   reverted".
2. The promise must hold even when the network is slow or split, because those are the moments when attackers act.
3. If the promise is ever broken, the protocol must be able to name the guilty validators and take their stake. A
   promise without a price is worth nothing in a permissionless system where anyone can buy stake (the fourth
   constraint of Chapter 1: adversaries with money).

Casper FFG (the "Friendly Finality Gadget", published in 2017, arXiv 1710.09437) is Ethereum's answer. It is a
**finality gadget**: a protocol that runs on top of a chain that already produces blocks, and marks a growing prefix
of that chain as **final**, meaning that no honest node will ever revert it. Gasper is the combination of LMD-GHOST
(the part that produces the chain) and Casper FFG (the part that finalizes it). The Gasper paper (Buterin et al.,
March 2020) gives the combined protocol and its proofs; the beacon chain has run it since genesis on 1 December 2020.

## 15.2 Casper FFG on concrete epochs

Casper FFG does not vote on every block. Voting on all blocks of a chain with about 790,000 validators would be far
too expensive (Section 15.5 does the arithmetic). Instead it votes on one block per epoch, and it uses the
attestations that validators already send every epoch (Chapter 14).

### 15.2.1 Checkpoints

A **checkpoint** is a pair (epoch, block root): the block at the first slot of an epoch. If the first slot of the
epoch is empty, the checkpoint is the most recent block before it. The specification writes it as a two-field
container:

```python
class Checkpoint(Container):
    epoch: Epoch
    root: Root
```

An epoch is 32 slots of 12 s, so 384 s or 6.4 minutes. To keep the examples concrete we use epoch numbers close to
today's. The beacon chain started on 1 December 2020; 18 November 2026 is about 2,178 days later, and a day has
86,400 / 384 = 225 epochs, so today's epoch number is about 2,178 × 225 ≈ 490,000. The checkpoint of epoch 490,000
is the block at slot 490,000 × 32 = 15,680,000 (or the latest block before it, if that slot is empty).

### 15.2.2 The FFG vote rides inside the attestation

Recall the attestation from Chapter 14. Its data has five fields:

```python
class AttestationData(Container):
    slot: Slot
    index: CommitteeIndex
    # LMD GHOST vote
    beacon_block_root: Root
    # FFG vote
    source: Checkpoint
    target: Checkpoint
```

The first three fields belong to LMD-GHOST: "in slot `slot`, my head is `beacon_block_root`". The last two fields
are the Casper FFG vote. The FFG vote is a **link** from a source checkpoint to a target checkpoint, written
S → T. It says: "the checkpoint S is justified in my view, and I want the checkpoint T of the current epoch to be
justified next".

Every validator attests once per epoch, so every validator casts exactly one FFG vote per epoch. The FFG vote costs
no extra message and no extra signature: 80 bytes of checkpoints inside a message that the validator sends anyway.
This is the coupling that the rest of this chapter keeps returning to. One signature carries two votes, one for
the fast, slot-by-slot fork choice and one for the slow, epoch-by-epoch finality gadget.

How does an honest validator fill in the two checkpoints? The target is the checkpoint of the current epoch on the
validator's own head chain. The source is the latest justified checkpoint that the validator's head block knows
about (with the refinement of Section 15.7.5). The fork-choice handler checks that the two halves agree: an
attestation is ignored unless its target is the checkpoint of its head block's chain (`validate_on_attestation` in
`specs/phase0/fork-choice.md`: "LMD vote must be consistent with FFG vote target").

### 15.2.3 Justification

A **supermajority link** is a link S → T that is signed by validators whose effective balance adds up to at least
two thirds of the total active balance. A checkpoint becomes **justified** when there is a supermajority link to it
from a checkpoint that is already justified. The genesis checkpoint is justified by definition, so justification
grows forward from genesis like a chain.

The beacon chain does not check this rule after every attestation. It checks it once per epoch, in the epoch
processing function `process_justification_and_finalization` (`specs/phase0/beacon-chain.md`). The function counts
the balance of validators whose attestations in the chain's blocks named the correct target, for the previous
epoch and for the current epoch, and compares each with the total:

```python
if previous_epoch_target_balance * 3 >= total_active_balance * 2:
    state.current_justified_checkpoint = Checkpoint(
        epoch=previous_epoch, root=get_block_root(state, previous_epoch)
    )
    state.justification_bits[1] = Boolean(True)
if current_epoch_target_balance * 3 >= total_active_balance * 2:
    state.current_justified_checkpoint = Checkpoint(
        epoch=current_epoch, root=get_block_root(state, current_epoch)
    )
    state.justification_bits[0] = Boolean(True)
```

Two details matter. First, the state counts only attestations that are **included in blocks** on this chain. An
attestation that floats on the gossip network but never reaches a block does not count. Second, the state keeps a
four-bit history, `justification_bits` (`JUSTIFICATION_BITS_LENGTH = 4`): bit 0 says whether the current epoch is
justified, bit 1 the previous epoch, and so on. The finalization rules read this history.

> **Example.** Justifying epoch 490,000. Take a total active balance of 25,000,000 ETH (a round number for the
> example). Two thirds is 16,666,667 ETH. During epoch 490,000 the committees of all 32 slots attest, and the
> proposers include their aggregates in blocks. Validators with 24,000,000 ETH named the target (490,000, root of slot
> 15,680,000) and the source (489,999, its root), which was justified already. At the end of the epoch the state
> computes 24,000,000 × 3 = 72,000,000 ≥ 25,000,000 × 2 = 50,000,000. The checkpoint of epoch 490,000 becomes
> `current_justified_checkpoint`, and bit 0 is set. Had only 16,000,000 ETH voted, 48,000,000 < 50,000,000, and the
> epoch would stay unjustified for now.

The "for now" is real. Attestations for epoch 490,000 may still be included during epoch 490,001; the
`previous_epoch` branch of the code catches them. An epoch that misses two thirds at its own end can be justified
one epoch later.

### 15.2.4 Finalization

Justification alone is not a promise. A justified checkpoint can be abandoned if the votes move to a conflicting
branch (Section 15.7.1 shows how). The promise comes with the second step. A checkpoint is **finalized** when it is
justified and there is a supermajority link from it to the checkpoint of the very next epoch. In the specification
this is the "k = 1" case:

```python
# The 1st/2nd most recent epochs are justified, the 1st using the 2nd as source
if all(bits[0:2]) and old_current_justified_checkpoint.epoch + 1 == current_epoch:
    state.finalized_checkpoint = old_current_justified_checkpoint
```

> **Example.** Finalizing epoch 490,000. At the end of epoch 490,000 the checkpoint C₀ = (490,000, root of slot
> 15,680,000) is justified, as above. During epoch 490,001 validators vote C₀ → C₁, where C₁ is the checkpoint of
> epoch 490,001 (slot 15,680,032). Again more than two thirds of the balance votes. At the end of epoch 490,001 the
> state justifies C₁, so bits 0 and 1 are both set, and the source of the new justification was C₀, the justified
> checkpoint of the epoch just before. The state sets `finalized_checkpoint = C₀`. The block of slot 15,680,000 and
> all its ancestors are now final.

The specification has four finalization rules in all, and the one above is only the most common. A second k = 1
rule finds the same pattern one epoch later: the 2nd and 3rd most recent epochs are justified, the 2nd using the
3rd as source. It fires when the justification of the newer checkpoint was itself recorded late. Two "k = 2" rules
finalize a checkpoint when the supermajority link skips one epoch: the 1st, 2nd and 3rd most recent epochs are
justified, the 1st using the 3rd as source; or the 2nd, 3rd and 4th, the 2nd using the 4th.

For example: at the end of epoch 490,001 only 490,000 is justified, because many votes for 490,001 arrived late.
During epoch 490,002 those late votes are included, so 490,001 becomes justified after all. The state still names
490,000 as its justified checkpoint, so the votes of epoch 490,002 link 490,000 → 490,002, again with a
supermajority. Epochs 490,000, 490,001 and 490,002 are now all justified, and at the end of epoch 490,002 the state
finalizes 490,000. (In this case two rules fire together: the late link 490,000 → 490,001 satisfies the second k = 1
rule, and the link 490,000 → 490,002 the first k = 2 rule.) These rules repair finality after a disturbed epoch
without waiting for two perfect epochs in a row. They follow the same logic: a justified checkpoint, followed by a
supermajority link from it, with every checkpoint in between also justified.

Figure 15.1 shows the normal rhythm. Each epoch justifies its own checkpoint and finalizes the one before.

Figure 15.1 - Casper FFG in the normal case (J = justified, F = finalized)

```mermaid
flowchart LR
    Cm["<b>C-1</b><br/>epoch 489,999<br/>F at end of 490,000"]
    C0["<b>C0</b><br/>epoch 490,000<br/>J at end of 490,000<br/>F at end of 490,001"]
    C1["<b>C1</b><br/>epoch 490,001<br/>J at end of 490,001<br/>F at end of 490,002"]
    C2["<b>C2</b><br/>epoch 490,002<br/>J at end of 490,002"]
    Cm -- "votes" --> C0 -- "votes" --> C1 -- "votes" --> C2
```

Each box is the checkpoint of one epoch, and each arrow is the supermajority link of the votes from one checkpoint
to the next. A box says at the end of which epoch its checkpoint becomes justified (J) and finalized (F).

> **Common mistake.** "A block is final when two thirds have voted for it." Two thirds voting for a checkpoint make
> it *justified*. Finality needs a second supermajority, one epoch later, that uses the justified checkpoint as
> source. One round says "two thirds saw this"; the second says "two thirds know that two thirds saw this". The
> slashing rules below protect only the second state.

> **Design decision: a finality gadget on top of an available chain**
>
> - **The question.** Should the beacon chain be a classical Byzantine fault tolerant (BFT) protocol, in which every
>   block is final when it is produced, or a chain that always grows plus a separate gadget that finalizes it?
>   Decided in the Casper and Gasper research of 2017-2020.
> - **The options.** (a) A pure BFT chain in the style of PBFT or Tendermint: a block appears only with votes from two
>   thirds of the stake. (b) A longest-chain or GHOST chain with no finality, like proof-of-work. (c) An available
>   chain with a finality gadget that trails it.
> - **The choice and the reason.** Option (c). A BFT chain stops when more than one third of the stake is offline or
>   cut off; a chain of hundreds of thousands of home validators must expect that. A chain without finality gives
>   Bob no moment of safety. The availability-finality dilemma (Neu, Tas and Tse, 2020; Chapter 7) later proved that
>   no single chain can have both properties, so Ethereum runs two ledgers: the available chain keeps growing and
>   the finalized prefix stays safe. Ben Edgington calls the design "a conservative choice" that "has been in place
>   since the beacon chain's genesis in December 2020" (EF blog, May 2026).
> - **If we had chosen differently.** With option (a) the chain would have stopped in every incident in which more
>   than one third of validators went offline. Zanolini (ethresear.ch, March 2026), citing a measurement study
>   (IACR ePrint 2023/1211), notes that real-world outages "have pushed participation down to around 33%". A BFT
>   chain produces no blocks at all in such an outage, while Gasper keeps producing blocks and only finality pauses.
>   Option (a) would have been better in one way: finality
>   in one or two rounds, seconds instead of minutes. With option (b) exchanges and bridges would choose their own
>   confirmation depths, as they did under proof-of-work, and no violation could ever be punished.
> - **Status.** Mainnet since 1 December 2020. PQ Orbit, the design Scheduled for the Izar fork, keeps both layers and
>   their shared vote. Decoupled consensus, not scheduled, would separate the votes of the two layers (Chapter 31).

## 15.3 The two slashing conditions and accountable safety

### 15.3.1 Two rules about one validator's votes

Finality is a promise only if breaking it is expensive. Casper FFG makes it expensive with two rules. Each rule
looks at two attestations signed by the same validator. If the pair breaks a rule, anyone can put both signed
attestations into a block as an `AttesterSlashing`, and the validator is **slashed**: it loses part of its stake
and is forced to exit. The whole check is one short function (`specs/phase0/beacon-chain.md`):

```python
def is_slashable_attestation_data(data_1: AttestationData, data_2: AttestationData) -> bool:
    """
    Check if ``data_1`` and ``data_2`` are slashable according to Casper FFG rules.
    """
    return (
        # Double vote
        (data_1 != data_2 and data_1.target.epoch == data_2.target.epoch)
        or
        # Surround vote
        (data_1.source.epoch < data_2.source.epoch and data_2.target.epoch < data_1.target.epoch)
    )
```

**Rule 1: no double vote.** A validator must not sign two different attestations with the same target epoch.

> **Example.** Mallory's validator signs, in epoch 490,000, the link (489,999) → (490,000, root X), and later the
> link (489,999) → (490,000, root Y), because a second branch with another block at slot 15,680,000 appeared. Both
> targets have epoch 490,000 and the data differ, so `data_1 != data_2` and the target epochs are equal. Any node
> that sees both messages can build the slashing. The rule is wider than "two targets": two attestations with the
> same target but a different `beacon_block_root` are also a double vote, because the data differ. This is why an
> honest validator signs exactly one attestation per epoch.

**Rule 2: no surround vote.** A validator must not sign a link that lies strictly inside another of its own links
on both ends: source later and target earlier.

> **Example.** In epoch 490,002 Mallory signs the link (489,998) → (490,002). Earlier, in epoch 490,001, the same
> validator had signed (490,000) → (490,001). Call the new vote `data_1` and the old one `data_2`. Then
> 489,998 < 490,000 (the source of `data_1` is earlier) and 490,001 < 490,002 (the target of `data_2` is earlier).
> The first link surrounds the second, and the pair is slashable. A validator would sign such a pair only if it
> pretended to have forgotten that 490,000 was justified. That is exactly what an attacker does when it moves its
> votes to a branch that justified less.

Figure 15.2 - The two slashable patterns (epochs on the axis)

```mermaid
flowchart TD
    subgraph dv["double vote: same target epoch"]
        direction LR
        s1["489,999"] --> t1["490,000<br/>(root X)"]
        s2["489,999"] --> t2["490,000<br/>(root Y)"]
    end
    subgraph sv["surround vote: inside on both ends"]
        direction LR
        e98["489,998"] ~~~ e00["490,000"] --> e01["490,001"] ~~~ e02["490,002"]
        e98 --> e02
    end
    dv ~~~ sv
```

Each arrow is one signed vote, from its source epoch to its target epoch; epochs grow from left to right. In the
surround vote, the long arrow from 489,998 to 490,002 encloses the short one from 490,000 to 490,001.

An honest validator never breaks either rule. Its targets move forward one epoch at a time, so no target epoch
repeats. Its sources also only move forward, because the justified checkpoint it knows only grows, so a later vote
never has an earlier source than an older vote. Validator clients still keep a local **slashing protection**
database of everything they signed. It stops honest mistakes, such as the same key running on two machines after a
failover, which is the usual real cause of slashing.

### 15.3.2 Accountable safety in plain words

Now the promise. **Accountable safety** means: if two conflicting checkpoints are ever both finalized, then
validators with at least one third of the total stake have provably broken one of the two rules, and the evidence
is a set of signed attestations that anyone can check. The argument needs no assumption about the network. It holds
during partitions, long delays and attacks.

The core is a counting fact. Two sets of validators that each hold at least two thirds of the stake share at least
2/3 + 2/3 - 1 = 1/3 of the stake. The decoupled-consensus slides of the Cambridge workshop (October 2026) write it in
exactly this form. Every supermajority link is signed by such a set, so any two supermajority links have at least one
third of the stake in common.

Suppose checkpoint A at epoch a is finalized. Then A is justified, and a supermajority link A → A' leads to the
checkpoint A' of epoch a + 1. Suppose also that a checkpoint B on a conflicting branch is finalized, at epoch b ≥ a.
B is justified, so a chain of supermajority links leads from genesis to B. This chain does not pass through A,
because B is not a descendant of A. Look at where its links land:

1. **Some link of B's chain has its target at epoch a or a + 1.** That target is a checkpoint on B's branch, so it
   differs from A or A'. The validators in the overlap signed two different targets in the same epoch: a double vote.
2. **No link of B's chain lands on epoch a or a + 1.** The chain starts at genesis, before epoch a, and ends at B,
   after epoch a + 1. So one link must jump over both epochs: its source is before a and its target after a + 1.
   This link surrounds A → A'. The validators in the overlap made a surround vote.

In both cases at least one third of the stake signed a slashable pair. The protocol cannot prevent the conflict,
but it can always identify who caused it.

> **Example.** What the attack costs. With the example balance of 25,000,000 ETH, a successful finality reversal
> exposes at least 8,333,333 ETH to slashing. The penalty rules make the exposure real. A slashed validator loses
> `effective_balance // MIN_SLASHING_PENALTY_QUOTIENT_ELECTRA` (1/4,096) at once, is exited, and cannot withdraw for
> `EPOCHS_PER_SLASHINGS_VECTOR` = 8,192 epochs, about 36 days (8,192 × 6.4 min = 52,429 min). Halfway through, it
> pays a second, correlated penalty: its balance times three times the stake slashed in that window, divided by the
> total stake, capped at its whole balance (`PROPORTIONAL_SLASHING_MULTIPLIER_BELLATRIX = 3`). One third slashed
> together gives 3 × 1/3 = 1: the attackers lose everything. A single validator slashed by accident loses the
> 1/4,096 and a correlated penalty that is tiny when almost nobody else was slashed. During the 36 days before it
> can withdraw, it also earns no attestation rewards and pays the source and target penalties of a validator that
> misses its votes, because the reward functions treat a slashed validator as not participating. In total that is a
> small fraction of its stake.

Accountable safety comes with a partner property. **Plausible liveness** says that honest validators can always
continue to finalize without breaking a rule themselves: whatever happened before, there is always a vote they can
sign that is not slashable. Together the two properties say: the gadget may stall, but it never reverses itself
without a large, identifiable, punished group behind the reversal.

> **Common mistake.** "Ethereum is safe as long as two thirds are honest." Finality is safe as long as no group with
> one third of the stake is willing to lose that stake. That is a statement about cost, not about honesty, and it
> holds even when the network is partitioned. What *does* depend on an honest majority and on a working network is
> everything that is not yet final: the head of the chain, and whether finality makes progress at all. The rest of
> this chapter is about that weaker part.

### 15.3.3 From January 2027 to Izar: evidence without a penalty

One mechanism collects the price of the last section: the attester slashing. From epoch 501,248 (7 January 2027,
06:27:35 UTC on mainnet) until the Izar fork this mechanism is switched off (EIP-8560).

**Why.** An attester slashing holds two votes, each with a list of validators and *one* aggregate signature. The
signature is checked against the sum of the public keys on the list. Suppose Mallory recovers a single secret key, the
one that belongs to such a sum, with a quantum computer or through a weakness of BLS. She can then sign two
conflicting votes for the whole list, up to 131,072 validators, and none of them did anything wrong. EIP-8560 states
the problem in one sentence: "The effort needed to forge such a proof does not grow with the number of validators it
slashes." Slashed validators no longer count towards justification, while their balance still counts in the total.
So a forged proof against more than one third of the stake would stop finality as well.

**The rule.** A block that contains an attester slashing is invalid. The `beacon_block` topic rejects it, the
`attester_slashing` topic ignores every message, and nodes no longer run `on_attester_slashing`. Proposer slashings
stay, because each of them is checked against the key of one validator.

**A soft fork with a date of its own.** The rule changes no data structure and no state transition. It only makes some
blocks invalid that were valid before, and such a change is called a **soft fork**: a node without the rule still
follows the chain of the nodes that have it, as long as those hold a majority of the stake. So the rule does not have to
wait for Glamsterdam on 26 January. It starts 19 days earlier, still under Fulu, at an epoch that each network sets
(`ATTESTER_SLASHINGS_DISABLED_EPOCH`). The danger lies in the other case. If the nodes with the rule were a minority,
one block with an attester slashing would split them from the rest, and any proposer can make such a block with evidence
against a validator of its own. Nobody can measure before the date how many nodes have the rule. Clients therefore
switch it on by default, and they must offer an option that switches it off.

**What it means for accountable safety.** The counting argument does not change. Two conflicting finalized checkpoints
still prove that one third of the stake broke a rule, and the votes in the blocks still name the validators. What is
missing is the automatic cost. Punishing them would take an irregular state change, a fork in which the community
changes the balances by hand. Izar accepts attester slashings again, but not for votes that were signed before it. So
in this window Bob's promise is weaker. The guilty can be named, and people must decide that they pay. The weak
subjectivity period (Section 15.4.3) "rests on that cost as well", as the EIP says.

> **Common mistake.** "Until Izar I can run the same key on two machines." The slashing conditions are unchanged, "and
> validators are expected to keep their slashing protection enabled" (EIP-8560). Two blocks for one slot are still
> slashed, and conflicting votes stay visible on the chain.

> **Design decision: no attester slashings until Izar**
>
> - **The question.** How should the protocol treat evidence against voters while BLS signatures may become forgeable?
>   Agreed in principle at ACDC #193 (10 December 2026) and scheduled at ACDC #194 (22 December 2026); the date was set
>   the day after.
> - **The options.** (a) Change nothing. (b) Accept evidence against only one validator at a time, so that each proof is
>   checked against one key. (c) Reject all attester slashings until the post-quantum signatures arrive, and keep
>   proposer slashings. (d) Reject both. And for the start: at the Glamsterdam fork, or at an earlier epoch as a soft
>   fork.
> - **The choice and the reason.** Option (c). It is one check on the length of a list, and no recovered BLS key can
>   slash a set of voters. Option (b) would keep the penalty after an operator mistake, but a deliberate attacker avoids
>   it, because an aggregate of several votes does not prove the vote of one validator alone. Option (d) is not needed:
>   a proposer slashing uses the key of a single validator, so it gives a forger no such leverage. The rule starts
>   before Glamsterdam, so that it "can take effect before Gloas, as soon as client releases that enforce it are widely
>   deployed" (EIP-8560).
> - **If we had chosen differently.** With (a) an attack on finality would keep its automatic price, which is better as
>   long as nobody can recover a BLS key. With (b) most mistakes would still be punished: for 98 of 110 validators
>   slashed in this way on mainnet (slots 12,523,627 to 15,038,051), both conflicting votes had been seen one by one.
>   With (d) a proposer could publish a second block for its slot at no risk, for example after a builder has revealed
>   its payload.
>   The cost of (c) is a period in which conflicting votes are free unless the community acts.
> - **Status.** Scheduled: part of the Fulu specification since v1.7.3 (24 December 2026), on mainnet from epoch
>   501,248, 7 January 2027, and within five minutes on Sepolia and Hoodi. The EIP is in Last Call until 6 January. The
>   rule ends at the Izar fork, which has no date.

## 15.4 When finality stops: the inactivity leak and weak subjectivity

### 15.4.1 The problem: a third of the stake disappears

Suppose a large cloud provider fails and 40 % of the stake goes offline. LMD-GHOST keeps producing blocks: proposers
who are online still propose, and the remaining votes still choose a head. But no checkpoint can get two thirds of
the total balance, because at most 60 % is voting. A BFT protocol would wait. Gasper cannot wait forever, because
the offline validators might never return.

The repair is the **inactivity leak**. When finality has been missing for more than
`MIN_EPOCHS_TO_INACTIVITY_PENALTY = 4` epochs (`is_in_inactivity_leak`, `specs/phase0/beacon-chain.md`), validators
that do not vote for the correct target lose more and more stake each epoch, until the voting validators hold two
thirds of the remaining balance again and finality resumes.

### 15.4.2 The mechanism and its arithmetic

Since Altair every validator has an `inactivity_score` (`process_inactivity_updates`). In each epoch a validator that
missed the target vote gets `INACTIVITY_SCORE_BIAS = 4` points; one that voted loses 1 point. In each epoch without a
leak every score also falls by `INACTIVITY_SCORE_RECOVERY_RATE = 16`, so outside a leak scores stay near zero. The
penalty of a non-voting validator per epoch is (`get_inactivity_penalty_deltas`, Altair, with the Bellatrix
quotient):

```text
penalty = effective_balance × score / (INACTIVITY_SCORE_BIAS × INACTIVITY_PENALTY_QUOTIENT_BELLATRIX)
        = effective_balance × score / (4 × 2^24)
```

After k epochs offline during a leak the score is 4k, so the penalty in epoch k is the fraction 4k / (4 × 2^24) =
k / 2^24 of the balance. The penalties grow linearly, so the total loss grows with the square of time: after n
epochs the summed fraction is about (n² / 2) / 2^24 = n² / 2^25. A validator keeps about e^(-n²/2^25) of its
balance. The phase0 specification states the same shape: the retained balance is about
`(1 - 1/INACTIVITY_PENALTY_QUOTIENT)**(n**2/2)`.

> **Example.** How long until 40 % offline becomes finality again? Let the online 60 % keep their balance and the
> offline 40 % keep a fraction f. Finality needs 0.6 / (0.6 + 0.4 f) ≥ 2/3, so 0.4 f ≤ 0.3 and f ≤ 0.75. Then
> e^(-n²/2^25) = 0.75 gives n² = 2^25 × ln(1/0.75) = 33,554,432 × 0.288 ≈ 9,653,000, so n ≈ 3,107 epochs. That is
> 3,107 × 6.4 min ≈ 19,900 min, about 13.8 days. With 50 % offline, f must fall to 0.5: n = √(2^25 × ln 2) ≈
> 4,823 epochs, about 21 days. These figures ignore the rounding of effective balance to whole ETH and the forced
> exit of validators whose effective balance reaches the ejection limit, so read them as orders of magnitude.

The quadratic shape is deliberate. An outage of one hour (about 9 epochs) costs an offline validator about
81 / 2^25 of its stake, a few millionths, so honest operators with a bad day lose almost nothing to the leak. A long
absence becomes very expensive, and that restores the quorum.

> **Design decision: a quadratic inactivity leak instead of waiting for a quorum**
>
> - **The question.** What should the protocol do when more than one third of the stake stops voting for a long
>   time? Decided for phase 0 (2020), changed in Altair and Bellatrix.
> - **The options.** (a) Halt finality until the validators return, as a BFT protocol does. (b) Remove inactive
>   validators after a fixed time. (c) Drain inactive stake slowly at first and fast later.
> - **The choice and the reason.** Option (c). The phase0 quotient (2^26) was set so that offline validators keep
>   about 1/√e ≈ 60.6 % after 2^13 epochs, with the note that it "will be upgraded to `2**24` after Phase 0 mainnet
>   stabilizes to provide a faster recovery in the event of an inactivity leak". Bellatrix made that change: with
>   2^24 the same 60.6 % point arrives after 2^12 = 4,096 epochs, about 18 days. The per-validator score of Altair
>   makes the penalty depend on each validator's own record instead of on the global time since finality: a
>   validator that has been offline only briefly pays little even late in a long leak, and one that votes again pays
>   no inactivity penalty in that epoch. After finality returns, every score falls by 16 per epoch; a validator that is
>   still offline gains 4 and loses 16, a net 12. So the penalties of validators still offline fade out instead of
>   stopping at once.
> - **If we had chosen differently.** With (a) a single large outage, or a coordinated refusal by one third of the
>   stake, would stop finality indefinitely, and bridges and exchanges that wait for finality would stop with it.
>   With (b) a fixed cut-off would punish a validator offline for 25 hours as hard as one gone for a month. Option
>   (c) has a cost too. During a long network partition, each side leaks the other side away and, after a few weeks,
>   finalizes its own branch. Two conflicting finalized branches then exist and nobody is slashable, because nobody
>   signed twice. Accountable safety assumes that the validators can see each other; a partition that lasts weeks is
>   outside its promise, and the community would have to choose a branch by social coordination.
> - **Status.** Mainnet since 1 December 2020; score-based form since Altair; current quotient since Bellatrix.

### 15.4.3 Weak subjectivity

Slashing works only while the guilty stake is still locked. A validator that exited and withdrew long ago cannot be
punished, and its old keys could sign a different history from that point on. A node that has been offline for
months cannot tell such a history from the real one by counting votes. This is **weak subjectivity**: a node that
joins, or returns after longer than the **weak subjectivity period**, must obtain a recent finalized checkpoint from
a source it trusts (a friend, a block explorer, several checkpoint-sync servers) and not from the peer-to-peer
network alone.

The specification computes the period from the total active balance, from the churn limits (Chapter 14) and from a
tolerated loss of safety margin (`SAFETY_DECAY = 10` per cent). Today's rule (`specs/electra/weak-subjectivity.md`)
gives about 3,532 epochs, 15.7 days (3,532 × 6.4 min = 22,605 min), for every total above 8.4 million ETH. Glamsterdam
raises the churn limits, so less time is needed to change the same share of the stake. For 33,554,432 ETH the Gloas
table gives 1,566 epochs, about 7 days (1,566 × 6.4 min = 10,022 min). Chapter 7 explains the concept and Chapter 22
the checkpoint sync that uses it on the wire.

## 15.5 Why finality takes about 13 minutes

### 15.5.1 The timeline of one block

Follow the block of slot 15,680,000, the checkpoint of epoch 490,000, from proposal to finality.

Figure 15.3 - From proposal to finality in the best case (12 s slots)

```mermaid
%%{init: {"gantt": {"fontSize": 14, "sectionFontSize": 14, "barHeight": 24, "leftPadding": 130}}}%%
gantt
    dateFormat x
    axisFormat %s s
    tickInterval 2minute
    section Epoch 490,000
    C0 proposed, t = 0 (slot 15,680,000)             :milestone, 0, 0
    votes C-1 → C0, included in blocks               :0, 384000
    section Epoch 490,001
    C0 justified, t = 384 s (slot 15,680,032)        :milestone, 384000, 384000
    votes C0 → C1, included in blocks                :384000, 768000
    section Epoch 490,002
    C0 finalized, C1 justified, t = 768 s (slot 15,680,064) :crit, milestone, 768000, 768000
```

The axis shows seconds from the proposal of C0. The diamonds are the three moments in the life of C0, the red one
its finality; the bars are
the two epochs in which the votes are made and included.

1. During epoch 490,000 every validator attests once. All of them name C₀ as target. Their aggregates enter blocks
   one slot or more after they are made (`MIN_ATTESTATION_INCLUSION_DELAY = 1`).
2. At the first slot of epoch 490,001 (t = 384 s), epoch processing counts the included target votes and justifies
   C₀.
3. During epoch 490,001 every validator votes C₀ → C₁.
4. At the first slot of epoch 490,002 (t = 768 s), epoch processing justifies C₁ and, by the k = 1 rule, finalizes
   C₀.

So the best case is two epochs: 2 × 32 × 12 s = 768 s = 12.8 minutes. This is the "about 13 minutes" in the title of
this section. Ben Edgington (EF blog, May 2026) computes the same 768 s and adds: "the average (expected) TTF for a
transaction is another half an epoch, giving 960 seconds". A transaction does not land in the checkpoint block. If it
lands in the middle of epoch 490,000, it becomes final only when checkpoint C₁ is final, at the end of epoch 490,002:
2.5 epochs = 80 slots = 960 s = 16 minutes after it was included. The papers on Gasper give the range as "64 to 95
slots" (the 3SF post on ethresear.ch, 2024), about 12.8 to 19 minutes, and the Fast Confirmation Rule paper says "13
to 19 minutes" for a transaction in the best case.

### 15.5.2 Why not faster?

Finality needs two rounds of votes from two thirds of all stake. This is not special to Ethereum; every protocol
in the Casper and PBFT family needs one round to agree and one round to make the agreement known. What is special
is the length of a round. A round is an epoch because one epoch is the time it takes for *every* validator to vote
once.

The arithmetic: with 786,795 active validators (18 November 2026) and 32 slots per epoch, each slot carries
786,795 / 32 ≈ 24,600 attestations. Chapter 21 shows that this is already a heavy load: 64 subnets, aggregators,
and two gossip stages inside each 12-second slot. To finalize in two slots instead of two epochs, every validator
would vote in every slot: 786,795 attestations per slot, 32 times today's load, all needing aggregation before the
next block. Edgington describes the job: "collecting well over 600,000 votes, aggregating them down to a minimal size,
and inserting them into blocks. In fact, this has to be done twice."

A round could be shorter only with fewer validators, with fewer slots per epoch at the cost of more votes per slot,
or with a different protocol. Chapter 31 follows the research that tried all three.

> **Design decision: about 13 minutes to finality in exchange for a very large validator set**
>
> - **The question.** How long may finality take? Decided with the choice of 32-slot epochs and a 32 ETH minimum
>   stake for the beacon chain launch of December 2020.
> - **The options.** (a) A small validator set (a few hundred or thousand) that votes in every slot and finalizes in
>   seconds, as BFT chains do. (b) A very large set in which everybody votes once per epoch and finality takes two
>   epochs. (c) A large set with shorter epochs, so more votes per slot.
> - **The choice and the reason.** Option (b). The low 32 ETH stake lets home validators take part (Chapter 1's
>   home-node constraint), and the price is paid in time, not in exclusion. BLS aggregation (Chapter 21) makes about
>   30,000 votes per slot cheap, and one vote per validator per epoch is the most that the network carries with
>   comfort. Because the attestation carries both votes, the finality vote costs no extra message: one signed message
>   per validator per epoch gives both a fork choice and finality from the whole set.
> - **If we had chosen differently.** With (a) finality would take seconds, and Bob would not need the Fast
>   Confirmation Rule of Section 15.7.7. But the set would be closed to most home stakers, or the minimum stake would
>   be in the thousands of ETH; Vitalik Buterin later argued for exactly such a cap ("Sticking to 8192 signatures
>   per slot post-SSF", December 2023). With (c), say 8-slot epochs, finality would take about 3.2 minutes but each
>   slot would carry four times today's votes, about 98,000 at today's count, which the BLS pipeline of Chapter 21
>   was not dimensioned for. The cost of (b) is that 64 or more blocks are always unfinalized, and every one of them
>   can be re-organized by the attacks of Section 15.7.
> - **Status.** Mainnet since 1 December 2020. EIP-7251 (Electra, May 2025) lets operators consolidate up to 2,048
>   ETH per validator, which would allow faster finality if many did. Edgington (May 2026): "consolidation progress is
>   slow". Glamsterdam doubles the rate limit (Chapter 14). The Izar fork (Scheduled, no date) lets only 8,192
>   validators vote per epoch (Section 15.9), but it keeps the epoch of 32 slots, so the time to finality stays.

## 15.6 The seam between the two halves

Gasper is two protocols that share one message. To see where the attacks enter, we need the four places where they
touch.

**1. The fork choice starts at the justified checkpoint.** `get_head` in `specs/phase0/fork-choice.md` does not start
at genesis. It starts at `store.justified_checkpoint` and runs LMD-GHOST from there. So Casper FFG decides where the
fork choice begins, and a change in the justified checkpoint can move the head to a different branch at once.

**2. The fork choice filters branches by their FFG view.** `filter_node_tree` removes a leaf from consideration
unless its "voting source" agrees with the store's justified checkpoint, or is at most two epochs old, and unless it
descends from the finalized checkpoint. A branch that would make honest validators cast votes that conflict with
justification is not viable.

**3. The fork choice decides what FFG votes for.** The validator takes its target and source from its head chain. If
honest validators see different heads, they vote for different targets, and no target reaches two thirds. Finality
depends on the fork choice agreeing.

**4. The two halves see time differently.** LMD-GHOST reacts to every vote as soon as it arrives. The beacon state
updates justification only at epoch boundaries, from votes that are inside blocks. For up to an epoch, the chain can
contain enough votes to justify a checkpoint while the state does not yet say so.

Every attack in the next section uses one of these four seams together with one property of LMD-GHOST: a validator's
latest vote counts until it is replaced, however old it is. Edgington wrote in May 2026: "The interaction between LMD
GHOST and Casper FFG has been a rich source of issues, requiring various fixes and hacks over time, and remains more
complex and less secure than we would desire." And: "The source of many issues is the ability of an attacker to store
up attestations and release them at strategic times of their own choosing."

## 15.7 Attacks and repairs, in the order they happened

This section tells seven stories. Each has the same shape: a researcher finds a way for a small attacker to stall
finality or to remove honest blocks; the specification receives a repair; the repair has a price, usually a new
assumption about time. Table 15.1 at the end collects them.

A remark before the stories. Most repairs change only the fork choice, `specs/phase0/fork-choice.md`. The fork choice
is not part of the state transition, so a change needs no hard fork: clients ship it in a normal release, and nodes
with old and new rules still agree on which blocks are valid. This is why the fork choice could be patched so often.
The dates below are the dates of the specification changes, taken from the pull requests in `ethereum/consensus-specs`.

### 15.7.1 The bouncing attack (2019): justification that jumps between branches

**Problem.** Seam 1 says that the fork choice starts at the latest justified checkpoint. Alistair Stewart had found
earlier that an attacker can exploit this, and Ryuya Nakamura analysed the attack on ethresear.ch in September 2019
("Analysis of bouncing attack on FFG"). The attacker holds less than one third of the stake. It waits for a checkpoint
C' on a side branch that is *justifiable*: it has fewer than two thirds of the votes, but enough that the attacker's
withheld votes would complete the two thirds. Honest validators, on the main branch, vote towards a new checkpoint
C''. Just before C'' is justified, the attacker publishes its saved votes for C'. Now C' is justified and is later
than the old justified checkpoint, so every honest fork choice jumps to the branch of C'. The honest votes for C''
are left as a new justifiable checkpoint on the other branch, and the attacker can repeat the move. Justification
"bounces" between two branches and finality never comes. Nakamura called it a potential "permanent liveness failure
of FFG".

**Repair.** Nakamura's companion post ("Prevention of bouncing attack on FFG") proposed that a node switches its
starting point to a conflicting justified checkpoint only in the first few slots of an epoch, and otherwise waits
until the next epoch. The specification adopted this on 7 November 2019 (PR #1465, "Bounce attack resistance") as
`SAFE_SLOTS_TO_UPDATE_JUSTIFIED`, so the beacon chain launched with it.

**What it demanded from the network.** The fix assumed that all honest nodes learn about the new justification on
the same side of the cut-off slot. An attacker who releases votes just before the cut-off can again split honest
views. This is what later killed the fix (Section 15.7.5).

### 15.7.2 The balancing attack (October 2020): keeping honest validators split

**Problem.** Joachim Neu, Ertem Nusret Tas and David Tse published the balancing attack in September 2020 (the
"Ebb-and-flow protocols" paper) and explained it step by step on ethresear.ch on 6 October 2020. It attacks
LMD-GHOST, not FFG, and its goal is to keep honest validators split between two branches, "Left" and "Right", so that
neither target ever gets two thirds and finality stalls forever.

The attacker waits for an epoch in which it proposes the first block and has a few validators in every committee.
Its proposer **equivocates**: it signs two different blocks for the same slot, Left and Right, and shows each to one
half of that slot's committee. The committee votes half for Left, half for Right. In each following slot the
attacker releases some of its withheld votes in a targeted way, so that half of the next committee sees Left ahead
and the other half sees Right ahead. Each half votes for the branch it sees leading, and the tie persists. Because
LMD-GHOST counts each validator's *latest* vote, old withheld votes keep their full weight, and the attacker can keep
feeding the balance from votes it saved in earlier epochs.

The authors list three capabilities the attacker needs: it knows when honest validators run the fork choice (the
4-second attestation deadline tells it); it can deliver a message to chosen validators "just before a certain point
in time"; and honest validators "cannot update each other arbitrarily quickly about messages they have just
received". They estimate that an epoch suits the attack with probability about f/n, the attacker's share, so "even an
adversary controlling only 1% of validators would have to wait on average only 100 epochs to be able to launch the
attack". A hundred epochs is about 11 hours.

**Repair: proposer boost.** Vitalik Buterin proposed giving extra fork-choice weight to the proposer's block, and the
specification adopted it on 23 November 2021 (PR #2730, "Proposer LMD Score Boosting"). A block that a node
receives in its own slot and before the attestation deadline is **timely** (`record_block_timeliness`). The first
timely block of a slot becomes `store.proposer_boost_root`, if its branch gives the same committees and proposers as
the node's head (the same "dependent root"). Until the slot ends, every branch that contains that block gets extra
weight:

```python
def compute_proposer_score(state: BeaconState) -> Gwei:
    return calculate_committee_fraction(state, PROPOSER_SCORE_BOOST)
```

`calculate_committee_fraction` takes the total balance of the active validators that are not slashed, divides it by 32
to get the weight of one slot's committees, and takes `PROPOSER_SCORE_BOOST` per cent of it. The value was 70 at first.

> **Example.** The size of the boost. With the example total of 25,000,000 ETH, one slot's committees weigh
> 25,000,000 / 32 = 781,250 ETH. Today's `PROPOSER_SCORE_BOOST = 40` gives 312,500 ETH of extra weight to the timely
> block, as if 40 % of a full committee had already voted for it. An attacker who wants to tip the balance against
> the timely block with a few withheld votes now needs withheld votes worth more than that.

Why does it help against balancing? The attacker's tool was to make honest halves see different leaders with a small
number of votes. A timely honest block now outweighs those few votes, so the honest committee of the slot sees the
same leader, the proposer's block, and votes for it together. The tie breaks.

**What it demands from the network.** Timeliness is judged by each node on its own clock. If the block reaches half
of the nodes before 4 s and the other half after, the halves disagree about the boost, and the attacker has a new
seam. Proposer boost therefore assumes that an honest block reaches nearly all nodes before the attestation deadline.
Chapter 16 shows how close real blocks come to that deadline.

### 15.7.3 Ex-ante re-orgs (2021): taking the next honest block away

**Problem.** Michael Neuder and co-authors ("Low-cost attacks on Ethereum 2.0 by sub-1/3 stakeholders", February
2021) and Caspar Schwarz-Schilling and co-authors ("Three Attacks on Proof-of-Stake Ethereum", October 2021) showed
that an attacker can remove honest blocks for profit. In an **ex-ante re-org** the attacker plans the re-org before
the honest block exists. Mallory proposes at slot N + 1 and does not publish her block; her validators in the slot
N + 1 committee vote for it in private. Alice, the honest proposer of slot N + 2, does not know the block and builds
on the block of slot N. When Alice's block appears, Mallory publishes her block together with the withheld votes. To
the honest attesters of slot N + 2, Mallory's block now carries more votes than Alice's new block, so they vote for
Mallory's branch, and Alice's block is orphaned. Mallory can collect the transactions and fees of two slots. The
"Three Attacks" paper refines this re-org and the balancing attack, and then combines the two into a third attack.
In that third attack "an adversary with vanishingly small fraction of stake and no control over network message
propagation" can cause even long-range re-orgs, in a model where messages spread with random delays.

**Repair.** The same proposer boost. Alice's block is timely, so it gets 40 % of a committee's weight during slot
N + 2. Mallory's withheld votes from slot N + 1 must be worth more than that boost, which means that Mallory must
control a large part of one committee. The boost turned a cheap attack into an expensive one.

**What it demands from the network.** Again that Alice's block arrives before the 4-second deadline at most nodes. A
proposer on a slow link loses the boost, and its block becomes easier to take away.

### 15.7.4 The boost cuts both ways (2022): from 70 to 40

**Problem.** Every timely block gets the boost, including a block from an attacker. Suppose honest Bob's block at
slot N was published late or received few votes. Mallory, proposing at slot N + 1, builds on the parent of Bob's
block. Her timely block gets the boost, and with her own committee votes it can outweigh Bob's block: an **ex-post
re-org**, decided after the honest block is seen. The larger the boost, the cheaper this is. The boost must be large
enough to break balancing ties and to protect the next honest block, and small enough not to hand a proposer the
power to remove the previous one.

In January 2022 Neu, Tas and Tse added a further warning ("Balancing Attack: LMD Edition"): with equivocating votes,
the balancing attack works even with a 70 % boost (their example uses a proposal weight of 0.7 of a committee). A
boost large enough to overpower such an attacker would "eliminate the purpose of committees".

**Repair.** The specification lowered the boost in May 2022 in two steps: first to 33 % (PR #2888, merged 16 May),
then to 40 % (PR #2895, merged 20 May 2022, "Update PROPOSER_SCORE_BOOST to 40 percent"). The pull requests point to
an analysis by Caspar Schwarz-Schilling for the motivation and the choice of the number; we do not reproduce it here.

> **Design decision: proposer boost, and how heavy it is**
>
> - **The question.** How can honest validators of a slot converge on one block when an attacker times votes to split
>   them, and how much weight should that convergence tool have? Decided in November 2021 and revised in May 2022.
> - **The options.** (a) No boost; accept balancing and ex-ante re-orgs. (b) A boost of 70 % of a committee
>   (PR #2730). (c) A boost of 40 % (PR #2888 and #2895). (d) View-merge (Section 15.7.7): make honest views
>   identical instead of adding weight. (e) Replace LMD-GHOST with a fork choice without long-lived votes.
> - **The choice and the reason.** A boost, first 70 %, then 40 %. It was a small change to the fork choice that
>   clients could ship without a hard fork, and it stopped the published balancing attack and cheap ex-ante re-orgs.
>   The reduction to 40 % reflects the trade-off above: an attacker who proposes also gets the boost.
> - **If we had chosen differently.** With (a) an attacker with about 1 % of stake could have stalled finality after
>   waiting about 100 epochs, according to the balancing-attack authors. With a larger boost, ex-post re-orgs by any
>   proposer become cheaper; with a smaller one, ex-ante re-orgs do. With 40 % an ex-ante attacker needs withheld
>   votes worth more than 40 % of a committee, about 312,500 ETH in the example above. With (d), proposer boost would
>   not be needed at all, but view-merge needs a view freeze before the attestation deadline and a block that lists
>   the votes its proposer saw; it was never specified for Gasper. Option (e) became the research line of Chapter 31.
> - **Status.** Mainnet; `PROPOSER_SCORE_BOOST = 40` in `specs/phase0/fork-choice.md` since May 2022. Gloas (mainnet
>   on 26 January 2027) measures timeliness against its earlier 3-second attestation deadline. It also withholds the
>   boost in one case: the block builds on a weak block of the previous slot whose proposer published a second block
>   early (`should_apply_proposer_boost`).

### 15.7.5 Equivocating votes and the avalanche (2022): ignore the liars

**Problem.** The LMD edition of the balancing attack (ethresear.ch, 24 January 2022) uses equivocating *votes*. Under
the latest-message rule, a node keeps a validator's newer vote only if it is from a strictly later epoch. If a node
receives two votes from the same validator for the same epoch, it keeps the one it received first. So the attacker
signs two votes per validator, one for Left and one for Right, and releases them so that half of the honest nodes
receive Left first and the other half Right first. Both halves soon hold both votes, but each half keeps a different
one, and the split view lasts.

The obvious idea, "count all votes instead of the latest", fails too. The same authors published the **avalanche
attack** on the same day: in proof-of-stake GHOST without the LMD rule, an attacker withholds a set of blocks and
releases them as a wide subtree that outweighs the honest chain; through equivocation the withheld blocks can be
reused again and again. In their small example 6 withheld blocks displace 12 honest ones. They note that "PoS
Ethereum as-is is not susceptible to this attack (due to LMD, which comes with its own problems)". The LMD rule
protects against the avalanche and enables the LMD balancing attack.

**Repair: equivocation discounting.** The specification stopped counting equivocators at all (PR #2845, "Remove
equivocating validators from fork choice consideration", merged 8 March 2022). When a node sees an `AttesterSlashing`,
from a block or from the `attester_slashing` gossip topic, `on_attester_slashing` adds the guilty indices to
`store.equivocating_indices`. From then on `get_attestation_score` and `update_latest_messages` skip those validators,
whatever votes they sent. The fork-choice upgrade of March 2023 (PR #3290) widened the rule to validators that are
already slashed in the state of the justified checkpoint.

**What it demands from the network.** The evidence must spread. An equivocation counts as discounted only at the
nodes that have seen both votes as a slashing. Until that happens, the split views exist. The specification therefore
asks clients to keep the set of equivocators from at least the latest finalized checkpoint, also while syncing.

**A pause.** From 7 January 2027 to Izar nodes do not process this evidence (Section 15.3.3). EIP-8560 names the
consequence: a validator that sends different votes to different nodes "keeps its weight in the fork choice of each".

### 15.7.6 When the fork choice and the state disagree (2023): unrealized justification

**Problem.** Seam 4: the state updates justification only at epoch boundaries. Imagine that by slot 20 of epoch
490,001 the blocks already contain votes for C₁ from more than two thirds of the stake. Every node can see that C₁
will be justified, but until the epoch ends the state still says C₀. Fork choice decisions in the meantime use old
information, and the filter of seam 2 can even exclude a branch that holds more justification than the others. The
bouncing fix of Section 15.7.1 added more such corner cases: it could still be split "around the
`SAFE_SLOTS_TO_UPDATE_JUSTIFIED` mark", as the pull request that removed it says.

**Repair: pull-up tips.** The "Fork choice upgrade" (PR #3290, merged 15 March 2023) removed the bouncing fix and
added **unrealized justification**. For every new block, `compute_pulled_up_tip` copies the block's post-state, runs
`process_justification_and_finalization` on the copy as if the epoch ended now, and stores the result:

```python
def compute_pulled_up_tip(store: Store, block_root: Root) -> None:
    state = store.block_states[block_root].copy()
    # Pull up the post-state of the block to the next epoch boundary
    process_justification_and_finalization(state)

    store.unrealized_justifications[block_root] = state.current_justified_checkpoint
    ...
```

A block from an earlier epoch is then judged by its unrealized ("pulled-up") justification (`get_voting_source`),
and at the start of each epoch the store adopts the best unrealized checkpoints it has seen (`on_tick_per_slot`). In
plain words: the fork choice now believes justification as soon as the votes are on chain, and does not wait for the
state to catch up. Applications use the same signal. Edgington reports that Arbitrum waits for "unrealised
justification" on Ethereum, which "can be reached 8.5 minutes quicker than full finality", though it "lacks its full
guarantees".

> **Design decision: unrealized justification instead of the bouncing fix**
>
> - **The question.** How should the fork choice react to justification that is visible in blocks but not yet
>   processed by the state? Decided in the fork-choice upgrade of March 2023.
> - **The options.** (a) Keep the 2019 rule: accept a conflicting justified checkpoint only in the first
>   `SAFE_SLOTS_TO_UPDATE_JUSTIFIED` slots of an epoch. (b) Pull up each block's justification eagerly and use it in
>   the filter and at epoch boundaries. (c) Process justification after every block in the state transition, which
>   changes consensus rules and needs a hard fork.
> - **The choice and the reason.** Option (b). The pull request says that the old mitigation "still allow[s] for an
>   attacker to split views around the `SAFE_SLOTS_TO_UPDATE_JUSTIFIED` mark", and that removing it leads "to a
>   massive simplification of the fork choice spec". Option (b) stays inside the fork choice, so clients could ship
>   it without a fork.
> - **If we had chosen differently.** With (a) the cut-off slot remained a timing target where an attacker with good
>   network position could split honest nodes. With (c) the fork choice and the state would agree by construction,
>   but every client would pay for epoch-style justification work in every block, and the change would have needed
>   to wait for a hard fork. The cost of (b) is complexity of another kind: every client keeps two sets of
>   checkpoints, realized and unrealized, and many fork-choice tests exist only for the difference.
> - **Status.** Mainnet; in `specs/phase0/fork-choice.md` since March 2023.

### 15.7.7 Late blocks, and the repairs that never shipped

**Late blocks (2023).** The fork choice also gained a rule for honest proposers. If the block of slot N arrived late
(after the attestation deadline) and received less than 20 % of a committee's weight (`REORG_HEAD_WEIGHT_THRESHOLD =
20`), while its parent holds more than 160 % (`REORG_PARENT_WEIGHT_THRESHOLD = 160`), the proposer of slot N + 1 may
build on the parent and orphan the late block (`get_proposer_head`, PR #3034, merged 2 November 2023). Further
conditions keep it safe: only one-slot re-orgs, not at an epoch boundary (Gloas drops this condition), only while the
chain finalizes normally (`REORG_MAX_EPOCHS_SINCE_FINALIZATION = 2`), and only if the re-orging proposer acts within
the first 2 s of its slot (`PROPOSER_REORG_CUTOFF_BPS = 1667`, about 17 % of 12 s). The pull request explains the
numbers: 20 % is half of the boost, so an attacker who tries to defeat the re-org by releasing hidden votes for the
late block needs "up to `PROPOSER_BOOST_SCORE - REORG_WEIGHT_THRESHOLD` = 20% of attester weight", and 160 % protects
against an attacker who hoards votes for the parent. The current text also re-orgs more readily when the late block's
proposer equivocated (`is_proposer_equivocation`). The specification marks the helpers "optional". Chapter 16 explains
what this rule does to proposers who play timing games.

**The root cause.** All the attacks above use the same lever: votes that the attacker can hold back and release at a
chosen moment, and that keep their weight because LMD-GHOST never forgets a latest vote. Two cleaner repairs were
designed in 2022:

- **View-merge** (Francesco D'Amato, "View-merge to replace proposer boost", ethresear.ch, September 2022). Each
  validator stops adding votes to its view at a fixed moment, the view freeze. The next proposer puts into its block
  the votes it saw, and attesters merge that list into their own view before they vote. With an honest proposer, all
  honest attesters then compute from the same votes and agree.
- **Vote expiry**, as in Goldfish (D'Amato, Neu, Tas, Tse, September 2022): only the votes of the previous slot count,
  so there is nothing to hoard.

Neither shipped in Gasper. Goldfish alone is "vulnerable to temporary asynchrony: if the network experiences delays
and honest votes arrive late, the fork-choice becomes devoid of honest contributions" (D'Amato, ethresear.ch, March
2026). The variant that keeps votes for a window, RLMD-GHOST (2023), needs the whole validator set to vote in every
slot, which brings back the load problem of Section 15.5.2. So Gasper kept LMD-GHOST and its patches, and both ideas
moved to decoupled consensus (Chapter 31).

**A faster answer for Bob, without finality.** The Fast Confirmation Rule (Saltini, Kalinin, Zanolini, D'Amato,
Asgaonkar, Zhang, May 2024; merged into the specifications as `specs/phase0/fast-confirmation.md` on 16 April 2026,
PR #4747) lets a node declare a block confirmed after about one slot. It assumes that "attestations created by
honest validators in any slot are received by the end of that slot" and that at most
`CONFIRMATION_BYZANTINE_THRESHOLD = 25` per cent of the stake is adversarial. Edgington: it confirms in "about 13
seconds", but it "is not tolerant of network delays, and is not backed by economic security"; when the network is in
trouble, "it will fall back to finality, putting safety over 13 minutes away again". It is a rule each node may run;
no message changes. The strawmap of 14 December 2026 lists fast confirmation under Glamsterdam.

Table 15.1 - Attacks on Gasper and the repairs that shipped (dates of the published attack and of the merged
specification change)

| Problem (published) | What the attacker does | Repair (specification) | Timing the repair assumes |
|---|---|---|---|
| Bouncing attack (analysed Sep 2019) | releases saved FFG votes so justification jumps between branches | `SAFE_SLOTS_TO_UPDATE_JUSTIFIED` (Nov 2019); replaced by unrealized justification (Mar 2023) | all honest nodes see new justification on the same side of a cut-off slot (did not hold) |
| Balancing attack (Sep-Oct 2020) | equivocating proposal plus targeted release of withheld votes keeps honest validators split | proposer boost, 70 % (Nov 2021) | honest block reaches almost all nodes before the 4 s deadline |
| Ex-ante re-org (Feb and Oct 2021) | withholds own block and votes, releases them to orphan the next honest block | proposer boost | same as above |
| Boost misuse, ex-post re-org (2022) | uses its own boosted block to orphan a weak previous block | boost lowered to 40 % (May 2022) | same as above |
| LMD balancing; avalanche (Jan 2022) | equivocating votes delivered in a different order to each half | equivocation discounting (Mar 2022; widened Mar 2023; paused from 7 January 2027 to Izar) | slashing evidence spreads to all nodes quickly |
| FFG and fork choice out of step (2019-2022) | exploits justification that is on chain but not yet processed | unrealized justification, pull-up tips (Mar 2023) | votes reach blocks within the epoch |
| Late blocks (2023) | none; honest proposers clean up blocks that missed the deadline | `get_proposer_head` (Nov 2023, optional) | the re-orging proposer acts in the first 2 s |
| Withheld votes as a lever (root cause) | stores votes, releases them later | view-merge, vote expiry: never shipped in Gasper | (Chapter 31) |

## 15.8 What Gasper demands from the network

### 15.8.1 Two kinds of guarantee, two kinds of network

The chapter has shown two very different guarantees, and they ask very different things of the network.

Finality asks almost nothing. Accountable safety holds with any delay, even during a partition. Liveness of finality
needs only that votes eventually reach blocks: since Deneb (EIP-7045) a vote counts for its target if a block
includes it before the end of the following epoch, so a vote has between one and two epochs, 6.4 to 12.8 minutes, to
arrive. A network that delivers messages in seconds is a hundred times faster than finality needs.

The head of the chain asks a lot. Every repair in Section 15.7 sets a deadline measured in seconds, and every attack
works by making honest nodes see the same messages at different times. Table 15.2 collects these assumptions.

Table 15.2 - Timeliness assumptions of Gasper (mainnet, Fulu; Gloas values where they differ)

| Mechanism | What must arrive | By when | What fails if late |
|---|---|---|---|
| Attestation (LMD vote) | the block of slot N, at every attester | 4 s (Gloas: 3 s) | attesters vote for the parent; the block may be re-orged |
| Proposer boost | the block, at almost every node | 4 s (Gloas: 3 s), judged on each node's clock | nodes disagree about the boost; balancing and ex-ante re-orgs reopen |
| Aggregation (Chapter 21) | single attestations at aggregators, aggregates at the next proposer | 8 s (Gloas: 6 s), then the next block | votes reach blocks later; head weight lags |
| Late-block re-org | the re-orging proposer's block | 2 s into its slot | the re-org may fail and leave a fork |
| Equivocation discounting (paused from 7 January 2027 to Izar) | `AttesterSlashing` evidence, at all nodes | as fast as possible | split views from equivocating votes persist |
| Unrealized justification | votes inside blocks | within the epoch | the fork choice acts on old justification |
| FFG justification | votes inside blocks | end of the following epoch | finality is delayed; after 4 epochs the leak starts |
| Fast Confirmation Rule | honest attestations of slot N, at the confirming node | end of slot N | the rule declines to confirm and Bob waits for finality |
| Weak subjectivity | a recent finalized checkpoint, out of band | before the node falls behind by the period (about 15.7 days; Gloas: about 7 days) | the node cannot tell the real chain from a long-range fork |

### 15.8.2 The attacker's window, in milliseconds

The balancing and re-org attacks need the attacker to deliver a message to some honest nodes before a deadline and
to other honest nodes after it. How wide is that window? Take the reference network of Chapter 1: about 10,000
nodes, a gossip mesh of degree 8, and 50-100 ms per hop. A message needs about log₈(10,000) ≈ 4.4 hops to reach
everyone, so about 4.4 × 75 ms ≈ 330 ms plus validation time at each hop. An attacker who publishes a block or a set
of withheld votes about 200 ms before the 4-second mark, from nodes placed close to one part of the network, reaches
roughly half of the nodes in time and the rest too late. The attacker needs no control of the internet, only many
well-placed peers, which the permissionless constraint of Chapter 1 allows anyone to have. The authors of the LMD
balancing post make the same point: delivering two messages so that each half of the honest nodes sees a different
one first is "quite feasible", both with bounded adversarial delay and with random delay.

This is the deepest reason why the slot deadlines of Chapter 16 matter for security and not only for performance. A
network that spreads blocks and votes in 300 ms with little variance leaves a narrow window; a network in which some
blocks arrive at 3.9 s leaves a wide one.

> **Design decision: one attestation carries both votes**
>
> - **The question.** Should the head vote for LMD-GHOST and the finality vote for Casper FFG be separate messages,
>   or one message? Decided in the Gasper design (2018-2020).
> - **The options.** (a) One attestation per validator per epoch carrying `beacon_block_root`, `source` and `target`.
>   (b) Separate messages: a head vote in every slot by a small committee, a finality vote by everyone at its own
>   pace. (c) Everybody sends both votes in every slot.
> - **The choice and the reason.** Option (a). With BLS aggregation and about 30,000 votes per slot at one million
>   validators (the design assumption; about 24,600 today), one signed message per validator per epoch was the
>   cheapest way to get both a fork choice and finality from the whole validator set.
> - **If we had chosen differently.** With (b) at today's count, a separate finality message would double the signed
>   messages per validator per epoch, to about 49,200 per slot, unless the head committee were small. The gain would
>   have been independence: Francesco D'Amato (ethresear.ch, March 2026) explains that under coupling a smaller
>   committee "would enable faster slots, but it would slow down finality", and a larger one does the reverse. With
>   (c) finality would come in a few slots, but each slot would carry 786,795 votes. The cost of (a) is the seam of
>   Section 15.6: every attack on the fork choice is also an attack on finality, because the same vote feeds both.
> - **Status.** Mainnet since 1 December 2020, and PQ Orbit keeps option (a) in the Izar fork. Decoupled consensus
>   (EIP-8453, draft, not scheduled) adopts option (b); Chapter 31. Chapter 14 describes the attestation and its two
>   votes.

## 15.9 What changes in the post-quantum era

Casper FFG itself contains no cryptography beyond signatures. Checkpoints are hashes; the two slashing conditions
compare epochs; the inactivity leak is arithmetic. What a quantum computer breaks is the signature under every
attestation. Validators sign with BLS over the BLS12-381 curve, which Shor's algorithm breaks (Chapter 25). An
attacker who can forge BLS signatures can produce supermajority links that nobody signed, and the slashing evidence
would then prove nothing about anyone. Accountable safety depends on unforgeable signatures. This is why slashing for
votes pauses before the signatures change (Section 15.3.3).

Everything in this chapter also rests on aggregation. A BLS signature is 96 bytes, and any number of signatures over
the same data add up to 96 bytes (Chapter 21). That is what makes about 24,600 attestations per slot and one
finality vote per validator per epoch affordable. Hash-based signatures cannot be added together. In the specification
of the Izar fork a leanXMSS signature is 2,264 bytes (`XMSS_SIGNATURE_SIZE`, 23 December 2026; the scheme is under
audit; Chapter 26, Section 26.8.4). At today's count that is 24,600 × 2,264 bytes = 55,694,400 bytes ≈ 55.7 MB of
signatures per slot before aggregation, against 2.4 MB with BLS. Proofs can compress them, but one proof covers one
committee and takes about a second on a good machine (Chapters 26 and 27).

**Finality under PQ Orbit.** The scheduled answer asks fewer validators to vote (EIP-8558, Izar, no date; Section 31.6).
The rules of this chapter stay: checkpoints, links, the four finalization rules, the leak, and the epoch of 32 slots.
What changes is who is counted. `process_justification_and_finalization` compares the target votes of the **core**, up
to 7,168 validators with the largest balances, with the total balance of the core. The votes of the **orbit**, 1,024
others drawn for each epoch, are included and paid, but they justify nothing. So accountable safety becomes a
statement about the core: two conflicting finalized checkpoints prove that one third of the core's stake broke a rule.
In the middle scenario of the authors that third is 9 million ETH instead of 14 million (ACDC #194, 00:31:41). The weak
subjectivity period also starts from the stake of the core, and the exchange of core members counts as one more churn.
The churn limits shrink too, because Izar computes them from the attesting set and not from all stake. For 27 million
ETH in the core, three times that third, the formula of `specs/izar/weak-subjectivity.md` gives about 1,275 epochs,
about 5.7 days (our arithmetic).

**Slashing returns with smaller steps.** In Izar each validator in an attester slashing carries its own two signatures,
2 × 2,264 = 4,528 bytes, and nothing is aggregated. A block takes at most 128 signatures of such evidence
(`MAX_ATTESTER_SLASHING_SIGNATURES_PER_BLOCK`), so it can slash at most 64 validators for conflicting votes; today one
proof can cover 131,072. To slash one third of a full core, 2,390 validators, takes at least 38 blocks, about 7.6
minutes (our arithmetic).

**Two rules about signing.** A leanXMSS key may sign only once per leaf. The specification accepts a signature at any
leaf, and the validator client takes the next unused one from a counter (`get_next_xmss_leaf_index`). This one-time rule
and the slashing rules are independent. A client may sign the same vote again at a new leaf, and only Rule 1 forbids a
different vote for the same target. Chapter 26, Section 26.6, explains which leaf signs.

## 15.10 Back to Bob

Bob asked when he may stop worrying about Alice's deposit. He now has an exact answer. When the checkpoint that follows
the deposit block is finalized, about 13 to 16 minutes later, reverting the deposit would require validators with at
least one third of the stake to sign slashable votes and lose that stake (from 7 January 2027 to Izar the loss is not
automatic, Section 15.3.3). That promise holds even if the network splits. If Bob wants an answer in seconds, he can run
the Fast Confirmation Rule and accept that it relies on a timely network and on an attacker with at most a quarter of
the stake.

Three problems remain, and they are the subject of the rest of the book's consensus thread. First, 13 minutes is
long, and it is long *because* every validator votes once per epoch over a network that can carry only so many votes
per slot. Second, the seam between LMD-GHOST and Casper FFG has needed a patch every year or two, and the root cause,
votes that never expire, is still there. Third, a vote from everybody in every epoch depends on adding signatures
together, which post-quantum signatures cannot do.

Chapter 29 shows a clean-slate answer on a small validator set: 3SF-mini in lean consensus. Chapter 31 takes up all
three problems for the beacon chain. It follows the research line from single-slot finality to decoupled consensus,
in which a small committee votes on the head in every slot while a finality gadget collects everyone's votes more
slowly, off the critical path. It then compares three post-quantum designs. PQ Orbit, the scheduled one, keeps the
rules of this chapter and lets fewer validators vote. PQ-Gasper keeps every voter and compresses the signatures.
PQ-DC separates the two votes that this chapter showed riding in one message. The last two are not scheduled.

## Summary

- Casper FFG is a finality gadget on top of LMD-GHOST: it votes on one checkpoint per epoch, and its vote (a source →
  target link of two checkpoints) rides inside the attestation that every validator sends once per epoch.
- A checkpoint is justified when validators with at least two thirds of the total active balance link a justified
  source to it; it is finalized when it is justified and a supermajority link leads from it to the next epoch's
  checkpoint.
- The state checks justification once per epoch, from votes included in blocks; the fork choice repairs the delay
  with unrealized justification ("pull-up tips"), in the specification since March 2023.
- The two slashing conditions forbid two different attestations with the same target epoch (double vote) and a link
  that surrounds another link of the same validator (surround vote).
- Accountable safety follows from counting: two supermajorities share at least 2/3 + 2/3 - 1 = 1/3 of the stake, so
  two conflicting finalized checkpoints prove that one third of the stake broke a rule, whatever the network did.
- The inactivity leak drains non-voting validators quadratically (score +4 per missed epoch, penalty proportional to
  the score), so that a large offline group shrinks until the online validators hold two thirds again, after about
  two to three weeks for 40-50 % offline.
- Finality takes two epochs at best, 2 × 32 × 12 s = 768 s, and about 960 s for an average transaction, because one
  round of votes from all about 790,000 validators takes an epoch.
- The attacks on Gasper (bouncing, balancing, ex-ante and ex-post re-orgs, LMD balancing) all exploit honest nodes
  seeing votes at different times, together with LMD-GHOST's votes that never expire.
- The repairs (proposer boost of 40 %, equivocation discounting, unrealized justification, the late-block re-org rule)
  each add a timeliness assumption, mostly "the block reaches nearly everyone before the attestation deadline".
- Finality needs only that votes reach blocks within an epoch or two; the head of the chain needs sub-second spread,
  and that is where network quality becomes a security property.
- From 7 January 2027 to Izar conflicting votes are provable but not slashed (EIP-8560), because one recovered BLS key
  could forge evidence against up to 131,072 validators.
- PQ Orbit, scheduled for Izar, keeps these rules but counts the stake of a core of up to 7,168 validators, so
  one third of a smaller stake stands behind finality.

## Check yourself

1. Epoch 490,010 ends with target votes from 64 % of the balance for its checkpoint. During epoch 490,011, 70 % vote
   for the checkpoint of 490,011 with source 490,009. What is justified and what is finalized at the end of 490,011,
   assuming 490,009 was justified?
2. A validator signed (490,003) → (490,004) and later (490,002) → (490,005). Is this slashable? Which rule? What about
   (490,003) → (490,004) and (490,004) → (490,005)?
3. Why does accountable safety need no assumption about network delay, while the balancing attack needs only small,
   well-timed delays?
4. Compute the proposer boost in ETH for a total active balance of 32,000,000 ETH.
5. Why could proposer boost and unrealized justification be shipped without a hard fork?
6. An engineer proposes to fix the LMD balancing attack by counting every vote a validator ever sent, not only the
   latest. Which published attack does this invite?
7. During a 30-day network partition into two halves, each half finalizes its own branch. Why is no validator
   slashable, and which mechanism made finality possible on each side?
8. Why would finality in two slots, with the same validator count and BLS aggregation, multiply the per-slot vote load
   by 32?
9. The proposer of slot N publishes its block at 3.8 s. Name two mechanisms of this chapter that now behave
   differently at different nodes.

### Answers

1. Epoch 490,010 is not justified (64 % < 66.7 %). Checkpoint 490,011 is justified by the link from 490,009, which was
   justified. Nothing new is finalized: 490,009 is not finalized because the link skips 490,010 and 490,010 is not
   justified (the k = 2 rule needs every checkpoint in between justified).
2. Yes: 490,002 < 490,003 and 490,004 < 490,005, so the second link surrounds the first (surround vote). The second
   pair is not slashable: different target epochs, and neither link surrounds the other.
3. Safety is a counting argument over signed messages: conflicting finality needs overlapping supermajorities, and the
   signatures exist whatever the delays. Balancing attacks liveness and the head: they need honest nodes to see
   different votes at the moment they vote, which small, targeted delays achieve.
4. 32,000,000 / 32 = 1,000,000 ETH per slot's committees; 40 % of that is 400,000 ETH.
5. Both change only the fork choice, which each node runs locally. Nodes with old and new fork-choice rules still agree
   on which blocks and states are valid.
6. The avalanche attack: without the LMD rule, withheld blocks and equivocations can be reused to outweigh honest
   chains again and again.
7. Nobody signed two conflicting votes; each half voted only on its own branch. The inactivity leak drained the
   other half's stake on each side until each side held two thirds of its own view of the balance. Accountable safety
   does not cover this case.
8. Today each validator votes once per 32 slots. Finality in two slots needs two rounds of everyone's votes in two
   slots, so every validator votes every slot: 786,795 instead of about 24,600 votes per slot.
9. Proposer boost (nodes that receive it after 4 s do not consider it timely) and the attestation itself (attesters
   that do not have it at 4 s vote for the parent); in the next slot, the late-block re-org rule may also apply at
   the next proposer.

## Terms introduced

- **Casper FFG** - the finality gadget of Gasper; validators vote for links between checkpoints, and supermajority
  links justify and finalize them.
- **Finality gadget** - a protocol that runs on top of a block-producing chain and marks a growing prefix of it as
  final.
- **Final (finalized)** - a block that honest nodes will never revert; reverting it would require slashable votes
  from at least one third of the stake.
- **Checkpoint** - the pair (epoch, block root) of the block at the first slot of an epoch, or the latest block before
  it.
- **Link (source → target)** - the FFG vote inside an attestation: a justified source checkpoint and the current
  epoch's target checkpoint.
- **Supermajority link** - a link signed by validators holding at least two thirds of the total active balance.
- **Justified checkpoint** - a checkpoint reached by a supermajority link from a justified checkpoint; genesis is
  justified by definition.
- **Slashing** - the forced exit and loss of stake of a validator that signed a pair of attestations forbidden by the
  FFG rules.
- **Double vote** - two different attestations by one validator with the same target epoch.
- **Surround vote** - two attestations by one validator in which one link's source is earlier and its target later
  than the other's.
- **Slashing protection** - a validator client's local record of what it signed, kept to avoid accidental slashable
  pairs.
- **Accountable safety** - the property that two conflicting finalized checkpoints imply provable rule-breaking by at
  least one third of the stake.
- **Plausible liveness** - the property that honest validators can always continue toward finality without making a
  slashable vote.
- **Inactivity leak** - the quadratically growing penalty on non-voting validators after more than four epochs without
  finality, which restores a two-thirds quorum.
- **Inactivity score** - a per-validator counter that grows by 4 per missed target vote and sets the size of its
  inactivity penalty.
- **Weak subjectivity period** - the time after which a node must obtain a recent finalized checkpoint out of band,
  because exited validators could sign an alternative history without penalty.
- **Bouncing attack** - an attack in which justification moves back and forth between two branches, stopping
  finality.
- **Balancing attack** - an attack that keeps honest validators split between two branches with well-timed votes, so
  that no target reaches two thirds.
- **Equivocation** - signing two conflicting messages for the same slot or epoch (two blocks, or two votes).
- **Ex-ante re-org** - a re-org planned before the honest block exists, by withholding a block and votes and releasing
  them later.
- **Ex-post re-org** - a re-org of a block that is already published, decided after seeing it.
- **Avalanche attack** - an attack on proof-of-stake GHOST without the latest-message rule, in which withheld blocks
  are reused through equivocation to displace honest chains.
- **Proposer boost** - extra fork-choice weight (`PROPOSER_SCORE_BOOST = 40` % of one slot's committee weight) for the
  first timely block of the current slot.
- **Timely block** - a block received in its own slot before the attestation deadline.
- **Equivocation discounting** - removing from the fork choice all weight of validators proven to have equivocated.
- **Unrealized justification (pull-up tip)** - the justification a block's votes would produce if the epoch ended now,
  used by the fork choice before the state processes it.
- **View-merge** - a proposed repair in which attesters merge the votes listed by the proposer into their own frozen
  view, so honest views agree; never shipped in Gasper.
- **Vote expiry** - a fork-choice rule in which only recent votes count; part of Goldfish, never shipped in Gasper.
- **Fast Confirmation Rule** - a local rule that confirms a block after about one slot under synchrony and at most 25 %
  adversarial stake.

## Sources and further reading

Specifications

- `specs/phase0/beacon-chain.md`, consensus-specs, https://github.com/ethereum/consensus-specs - `Checkpoint`,
  `AttestationData`, `is_slashable_attestation_data`, `process_justification_and_finalization`,
  `weigh_justification_and_finalization`, `is_in_inactivity_leak`, the slashing constants and the comment on the
  inactivity quotient.
- `specs/altair/beacon-chain.md` and `specs/bellatrix/beacon-chain.md` - inactivity scores and today's penalty
  quotients; `specs/electra/beacon-chain.md` for today's slashing quotients; `specs/deneb/beacon-chain.md` for the
  EIP-7045 inclusion window. All read at commit `b756863` (25 December 2026).
- `specs/phase0/fork-choice.md` - `get_head`, `filter_node_tree`, proposer boost, `equivocating_indices`,
  `compute_pulled_up_tip`, `get_proposer_head`.
- `weak-subjectivity.md` in `specs/electra`, `specs/gloas` and `specs/izar` - the weak subjectivity period and its
  tables.
- `specs/gloas/fork-choice.md` - `should_apply_proposer_boost`, the check of `on_block` for attester slashings;
  `specs/izar/beacon-chain.md` - justification from the core, the limits on slashing evidence.
- EIP-8560, "Temporarily Disable Attester Slashings", https://eips.ethereum.org/EIPS/eip-8560 - reasons,
  alternatives and price of the pause; EIP-8558 (PQ Orbit), https://eips.ethereum.org/EIPS/eip-8558.
- `specs/phase0/fast-confirmation.md` - the Fast Confirmation Rule, merged in
  https://github.com/ethereum/consensus-specs/pull/4747.

Papers

- Buterin et al., "Combining GHOST and Casper" (Gasper), https://arxiv.org/abs/2003.03052 - the protocol and its
  proofs of safety and plausible liveness.
- Neu, Tas, Tse, "Ebb-and-Flow Protocols", https://arxiv.org/abs/2009.04987 - the availability-finality dilemma and
  the balancing attack.
- Neuder et al., "Low-cost attacks on Ethereum 2.0 by sub-1/3 stakeholders", https://arxiv.org/abs/2102.02247 -
  re-orgs and finality delays by withholding.
- Schwarz-Schilling et al., "Three Attacks on Proof-of-Stake Ethereum", https://arxiv.org/abs/2110.10086 - ex-ante
  re-orgs and refined balancing.
- D'Amato, Neu, Tas, Tse, "Goldfish", https://arxiv.org/abs/2209.03255 - vote expiry and view-merge.
- D'Amato, Zanolini, "RLMD-GHOST", https://arxiv.org/abs/2302.11326 - why LMD-GHOST is not dynamically available.
- Saltini et al., "A Fast Confirmation Rule for the Ethereum Consensus Protocol", https://arxiv.org/abs/2405.00549 -
  confirmation in one slot and its assumptions.
- D'Amato et al., "3-Slot-Finality Protocol for Ethereum", https://arxiv.org/abs/2411.00558 - source of the "64 to 95
  slots" figure.

Specification changes (pull requests in ethereum/consensus-specs)

- https://github.com/ethereum/consensus-specs/pull/1465 - bounce attack resistance (2019).
- https://github.com/ethereum/consensus-specs/pull/2730 - proposer boost, 70 % (2021).
- https://github.com/ethereum/consensus-specs/pull/2845 - equivocation discounting (2022).
- https://github.com/ethereum/consensus-specs/pull/2895 - proposer boost lowered to 40 % (2022).
- https://github.com/ethereum/consensus-specs/pull/3290 - fork-choice upgrade: unrealized justification, removal of
  the bouncing fix (2023).
- https://github.com/ethereum/consensus-specs/pull/3034 - honest re-orgs of late blocks (2023).

Forum and blog posts

- Nakamura, "Analysis of bouncing attack on FFG", https://ethresear.ch/t/analysis-of-bouncing-attack-on-ffg/6113,
  and "Prevention of bouncing attack on FFG", https://ethresear.ch/t/prevention-of-bouncing-attack-on-ffg/6114.
- Neu, Tas, Tse, "A balancing attack on Gasper",
  https://ethresear.ch/t/a-balancing-attack-on-gasper-the-current-candidate-for-eth2s-beacon-chain/8079 - the attack
  step by step, with the attacker's three capabilities.
- Neu, Tas, Tse, "Balancing Attack: LMD Edition", https://ethresear.ch/t/balancing-attack-lmd-edition/11853, and
  "Avalanche Attack on Proof-of-Stake GHOST", https://ethresear.ch/t/avalanche-attack-on-proof-of-stake-ghost/11854.
- D'Amato, "View-merge to replace proposer boost",
  https://ethresear.ch/t/view-merge-as-a-replacement-for-proposer-boost/13739.
- Edgington, "Upgrading Finality 1: Decoupling Consensus" (May 2026),
  https://consensus.ethereum.foundation/blog/upgrading-finality-edition-1 - time to finality, and the "Skeletons in
  the Closet" section on the LMD-GHOST/FFG interface.

