## Possible rewards under decoupled consensus

This version considers "Goldilocks", where stabilization is provided by the available chain (AC), without a separate vote for the stabilization gadget (SG). AC votes establish temporary locks that help validators keep building on recently confirmed blocks.

### Avoiding minority discouragement attacks

One aspect we must be attentive to is minority discouragement attacks. An operator that is next in line to propose may withhold its attestation to capture the inclusion reward while denying it to a competing proposer. Likewise, a proposer may omit to include an attestation if the attester incurs much greater losses than the proposer itself.

An AC vote can only be included in the following slot, so its reward should be limited to that slot. If the proposer receives a much lower reward for including the vote than the attester receives, the proposer can omit it at a small cost relative to the loss it imposes. Therefore, the rewards should be rather equal.

The finality attestation, containing the height and finalization votes, can remain useful for longer. Rewarding later inclusion limits the loss a proposer can impose by omitting it from one block, allowing a smaller proposer share. However, the reward must decline, or an operator could withhold its attestation until its own later proposal and collect the inclusion reward without giving up any attestation income.

We would like the first reduction in the attester reward to discourage withholding until one's own next proposal. A gentler decline after that limits the harm from several omitted inclusions. The proposer reward declines faster, reducing what an operator can recover through a later proposal. After the initial reduction, each payment loses a fixed fraction of its remaining amount each slot, giving geometric decay.

### Reward weights and decay

The weights below sum to 64, including 10 for proposer rewards. The decay columns give the fraction of the remaining reward lost per extra slot. Initial and later decay refer to the attester's first extra slot and each subsequent slot, respectively. Ordinary participation penalties are omitted to keep the spec lean and protect solo stakers. They could be included with corresponding adjustments to retain the power balance.

| Vote | Attester | Proposer | Initial decay | Later decay | Proposer decay |
|---|---:|---:|---:|---:|---:|
| AC head | 6 | 4 | 1 | - | - |
| Height | 24 | 3 | 1/8 | 1/24 | 1/2 |
| Finalization | 24 | 3 | 1/8 | 1/24 | 1/2 |

The proposed implementation assigns validators to attest in one of eight slots of the round. When a new vote is needed, their attestation must be included in the following slot to get the full reward. After this, the decay outlined above takes place, whether or not blocks are proposed in the slot. The network should not forward an attestation before its assigned slot, and early inclusion should not establish reward eligibility.

This assumes that we can identify each vote's first assigned inclusion slot, even though Goldilocks attestations contain no round number. The timing would need to allow for propagation and aggregation.

### Griefing factors

The griefing factor is the loss incurred by the other validator divided by your own loss, accounting for any inclusion reward recovered through a later proposal. The factors below count losses from the first inclusion opportunity, assuming a correct AC vote or reward-eligible finality votes. They hold participation fixed and exclude leak penalties, with finality rewards assessed separately for each round.

In the table, O means omit inclusion as a proposer and W means withhold the attestation. A later proposal by the same operator is denoted by P, and one by an independent operator by I. Each step is one slot, so O-O-P means omitting twice before including in one's third consecutive proposal. The final proposal includes the finality attestation.

| Attestation | O-I | O-P | O-O-P | O-O-O-P | W-I | W-P |
|---|---:|---:|---:|---:|---:|---:|
| AC | 1.50 | 1.50 | 1.50 | 1.50 | 0.67 | 0.67 |
| Finality | 1.00 | 2.00 | 1.72 | 1.80 | 1.00 | 2.00 |

For AC, later proposals cannot recover either reward because the inclusion window has expired.

For the finality attestation, a proposer decay of at most 1/2 means O-P and W-P cannot both have griefing factors below 2. The first attester reward reduction equals the initial inclusion reward, reaching this balance when proposer rewards halve. Faster proposer decay can push the factors below 2, but leaves less reward for including delayed attestations.

### Adding penalties

Penalties can be added to strengthen the incentive to perform duties without increasing issuance at full participation. The downside is a slight increase in complexity, that occasional downtime becomes more costly for solo stakers, and that the proposer either needs a faster decay, higher reward or added penalties as well to retain the power balance. A proposer penalty would also apply when the assigned attester was offline or withheld its vote, since the chain cannot generally distinguish this from omission by the proposer.

In the case that we wish to reduce issuance substantially at higher stake participation levels, we may wish to use a separate [micro incentive and macro incentive](https://ethresear.ch/t/properties-of-issuance-offsets-and-increased-penalties-under-low-zero-negative-issuance-policies/25292) curve. The micro curve sets the incentives to perform duties, while the macro curve sets net issuance. The resulting offset is deducted whether or not the assigned duty is fulfilled, producing the same net rewards and penalties. There is an [equivalence](https://ethresear.ch/t/properties-of-issuance-offsets-and-increased-penalties-under-low-zero-negative-issuance-policies/25292#p-60932-penalty-regime-5) between this penalty regime and issuance offsets based on assigned duties. This would be another reason for not applying ordinary penalties: we could implement "penalties" through the two curves and their offsets, without separate ordinary penalties.

However, given that penalties still are a viable option for strengthening the incentive to perform duties, we should also consider how they can be implemented. What follows is a simple way to double the incentive to perform attestation and proposer duties while retaining the griefing factors previously outlined. Let $f$ be the fraction retained under the decay schedule, $I$ be the full incentive and $p$ be the maximum penalty. The payment schedule is then

$$
I \times f-p.
$$

Retaining the decay schedules, set $I=48$ and $p=24$ for the attester, and $I=6$ and $p=3$ for the proposer. The penalty $p$ can be varied freely. Thus, the proposer can for example gain a reward of 6 and not incur a penalty, or some penalty can be added, e.g., 5:1, 4:2, or 3:3. To keep the net reward weights at 64 with AC unchanged, we can adjust the attester's reward–penalty mix too, or rescale the attester and proposer amounts by the same factor.

Under 3:3, prompt inclusion would net the proposer 3. If the vote is omitted, the original proposer incurs a penalty of 3, while a later proposer earns 3 after one extra slot, 1.5 after two, and so on. The deduction remains with the original proposer, even if its block was never produced. Later proposers incur no penalty for leaving out that older vote.

Retaining the griefing factors under the same decay schedule requires the attester's reward plus penalty to be eight times the proposer's reward plus penalty. With AC unchanged and the two finality components equally weighted, their initial rewards must sum to 27 per component if total reward weights are to remain at 64. The options below retain the existing decay schedules and griefing factors, with the original allocation in bold. The first avoids proposer penalties, while the second varies both reward–penalty splits. The “Incentive” column gives the multiplier relative to the original design.

**Without proposer penalties**

| Attester reward:penalty | Proposer reward:penalty | Incentive |
|---:|---:|---:|
| **24:0** | **3:0** | **1** |
| 23:9 | 4:0 | 4/3 |
| 22:18 | 5:0 | 5/3 |
| 21:27 | 6:0 | 2 |

---

**Varying the proposer split**

| Attester reward:penalty | Proposer reward:penalty | Incentive |
|---:|---:|---:|
| 24:24 | 3:3 | 2 |
| 23:25 | 4:2 | 2 |
| 22:26 | 5:1 | 2 |
| 21:27 | 6:0 | 2 |

Late inclusion earns the decayed sum of the proposer reward and penalty, with the penalty remaining on the originally assigned proposer.

### Committee selection and reward accounting

The reward calculations assume that the committee for the available chain is selected randomly in proportion to effective balance, with 512 votes per slot on average. Selected validators cast equally weighted votes with equal rewards for correct participation. Larger validators are selected more often, so consolidation preserves expected voting power and income per unit of stake. The Goldilocks model uses the full validator set, so sampling must also define the committee size used for locking thresholds.

The proposer is rewarded for each valid AC vote from the previous slot that it includes, regardless of which head the vote supports. Each validator's vote can earn this inclusion payment only once per slot.

The table assumes that AC attesters earn their reward only for the correct head. This gives a reason to follow fork choice, but an honest vote can still lose out when views differ, and the reward may encourage waiting for more information. We could instead give a smaller participation payment regardless of head, with the remainder conditional on the head vote, though this would also pay something for unhelpful votes. A more drastic alternative to the main proposal would be to omit AC rewards altogether, for both attesters and proposers. Since AC votes also enable new finality attestations, this would rely on validators' wider incentives to keep the chain working.

A validator's round base reward is its effective-balance increments times the base reward per increment. Finality rewards use this amount times the relevant weight divided by 64. An AC vote instead uses the sum of all round base rewards divided by `512 × slots per round`, then applies its weight divided by 64. Its expected allocation therefore stays independent of consolidation.

When a height stalls, a validator may already have supplied all the votes it can usefully send. It seems reasonable that it should continue to receive the corresponding rewards while the same duty remains pending, without repeating those votes, though this would also allow it to earn while offline until a new vote is needed. The proposer of the block following the validator's assigned voting slot in each new round should receive its share as well. If a missing vote is included later, the attester and including proposer could receive the outstanding rewards, with decay measured from each round's assigned inclusion slot and each component paid only once per round.

Votes left out of the block that advances the height or completes finalization should still be able to earn a reward through later inclusion. This requires retaining reward history and allowing older votes into blocks for rewards even when their completed components no longer affect consensus.

### Reward payment and participation scaling

Rewards could scale with participation as they do today, but the same factor would apply to both attester and proposer, preserving the griefing factors at a given participation level. For finality votes, we could measure participation through the end of the following round for each component and pay both rewards then. Any rewards allowed for still later inclusion would use that same factor, without revising earlier payments. For AC proposer rewards, participation would count valid votes regardless of which block they support.

Arguments for removing participation scaling is simplicity and that any hiccups could still affect the value of the underlying ETH. Participants still have an incentive to keep consensus moving forward. At the same time, the incentive for staking service providers that do not own the staked ETH may then become even more indirect.

### Inactivity leak

To keep things simple, it would be beneficial to retain the overall design of the current inactivity leak. Here is an outline of possible adjustments:

- Both attester and proposer rewards should continue during the leak (today, attestations are not rewarded), with the same participation scaling and decay. This would preserve the direct reward incentive to publish promptly, which otherwise disappears when attester rewards are switched off while proposer rewards remain available.
- The participation test would need to cover both required height and finalization votes, according to what the validator was able and supposed to send in its assigned slot. An earlier vote would continue to count while the same duty remains pending, without having to be sent again. The treatment of timeouts and the time allowed for inclusion still need consideration.

Assuming proposers are not penalized for other validators being offline, a proposer could impose larger losses by censoring someone with a high inactivity score, so the griefing factors above would not extend unchanged to the leak. There are various options here, but generally should be acceptable to increase griefing factors under these circumstances, which are "self-ipmosed" by validators being offline.

We could also consider replacing part of the leak with an inactivity purge, where some stake is removed from the active set without being destroyed. This could restore finality with less loss of principal, although the removed stake would need to remain slashable for past votes and could not immediately re-enter. The loss of future staking income would still matter for the griefing analysis.

### Open questions

An open question is whether to set a cutoff beyond which an attestation can no longer earn rewards. This would limit record retention, but the final drop to zero needs its own incentive analysis. A vote could still be included afterward if it remains useful for consensus.

We could begin without a height reward for timeouts and consider a smaller payment if we can identify those needed for recovery. Any smaller allocation should reduce the attester and proposer shares together, and should not reward a target vote where the protocol instead requires a timeout.
