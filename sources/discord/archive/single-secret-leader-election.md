# #single-secret-leader-election

Eth R&D Discord, category: Consensus R&D. Source: github.com/ethereum/eth-rnd-archive.


### 2023-05-18

**hsiaowei** 15:00
I opened a channel for SSLE. The recent active work: https://github.com/ethereum/consensus-specs/pull/3342

/cc <@688748669268132001> <@862973562243252234>

**dapplion** 16:34
There are only a couple nitpicks left on the PR that may be faster to discuss on real time chat:

**dapplion** 16:34
<@415109946682769408> brings up a concern over this function's computational complexity

```python
def is_k_commitment_unique(state: BeaconState, k_commitment: BLSG1Point) -> bool:
    return all([validator.whisk_k_commitment != k_commitment for validator in state.validators])
```

However yes on a deposit this requires a full loop over the validator list. But a naive implementation of the beacon chain already requires that to check if the pubkey of a deposit has been seen before or not. This addition will require clients to mantain cached set of k_commitment to avoid that loop if they choose. AFAIK spec should not be concerned with computational efficiency but correctness, and the current whisk spec new k_commitment to be unique.

**dapplion** 16:36
<@862973562243252234>  original whisk spec PR prefixed everything with `whisk_`, makes it clear which properties are related to the feature but looks verbose compared to the rest of the spec. I would vote to remove the `whisk_` prefix from everything, any objections?


### 2023-05-23

**asn_d6** 09:01
No objections from my side. I thought it would be easier for reviewing purposes, but fine to remove it.


### 2023-07-21

**namngrg** 12:11
hey <@688748669268132001> I am looking to learn more about SSLE. Do you have any resources? I gave a read to https://ethresear.ch/t/secret-non-single-leader-election/11789.
Would love to connect with you and work on this for EPF 🙏

**dapplion** 12:50
<@&595685821026271242> please ban

**dapplion** 12:55
Sure! The intent on this proposal is to explore in greater depth its safety. This particular implementation would be preferred above Whisk since it's much simper, but it's possible that is vulnerable to attacks and causes issues to the fork-choice. I would suggest to explore how our fork-choice handles multiple valid blocks per slot. <@862973562243252234> would you suggest any different direction to explore first?


### 2023-07-29

**teri7434** 17:21
Hello <@688748669268132001> , I would like to discuss my possible contribution and I just sent you a friend request, would you please accept so that I can send a message? Thank you!


### 2023-07-30

**namngrg** 06:25
The above message might answer your ques


### 2024-07-19

**mratsim** 08:11
I've implemented Gt multiexp to evaluate how fast we can make Whisk/Curdleproofs.
Overhead is 3x over G1 for single exponentiation and 5x for MSM/multiexp (due to batch affine transformation)

15ms for a 256 Gt multiexp on a Ryzen 7840U (low power 15W~30W CPU)

Details: https://ethresear.ch/t/the-return-of-torus-based-cryptography-whisk-and-curdleproof-in-the-target-group/16678/3?u=mratsim
And for single exponentiation constant-time only costs 10% vs vartime.


### 2026-05-04

**nixo.eth** 07:12
this channel hasn't been used in ~21 months. if no one has any objections, will archive in ~48 hours

