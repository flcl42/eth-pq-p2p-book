# #consensus-specs_specs_gloas_beacon-chain___

Eth R&D Discord, category: Cross-layer. Source: github.com/ethereum/eth-rnd-archive.


### 2026-10-05

**.pinehearst** 16:40
[related article](https://collective.flashbots.net/t/trustless-payments-and-relays/5761) 

if my understanding is correct, the advantages are mostly about widening the bidder pool and giving proposers more options

- currently, relays can accept uncollateralized or under-collateralized bids, which suits occasional builders and large one-off blocks that wouldn't justify a big in-protocol stake
-  sidecar can forward in-protocol bids to a relay or builders, which pays off for the proposer when several competing fast builders exist

**.pinehearst** 16:42
Curious to hear others on their thoughts on this - <@853943247201370112>  if you have any clue on this as well 

q: can PBS blocks exist post gloas?

**potuz** 16:43
What does this have to do with mev boost?

**0w3n6325** 17:28
I think relays will continue for the reasons you state here plus some others.

The sidecar will also likely continue. Primarily because relays and sidecars can work closely together to iterate quickly on custom endpoints and other features the node operator may want.

It functions as an adapter layer over the builder api.

**potuz** 17:30
Can anyone please explain me? it's not an unreasonable ask


### 2026-10-08

**.pinehearst** 14:24
Thanks <@853943247201370112> this is helpful. 

One follow-up question, do you still see mev-rewards being distributed on EL? or will it only solely be Beacon chain


### 2026-10-09

**0w3n6325** 11:13
mev-rewards will be distributed on the EL but tbd how much will be on the CL

**.pinehearst** 11:15
wait - why is that so 

I would expect most blocks to be ePBS so it will be deducted from builder balancer

**potuz** 11:17
We all expect the vast majority to be in the EL

**0w3n6325** 11:18
Yes all blocks will be ePBS as only enshrined builders can bid now. But bids have two fields. One for CL payments and one for EL payments.

**.pinehearst** 11:37
Omg

**.pinehearst** 11:43
Is the el block rewards the relay bids?

**jsign** 13:26
Han is OOO for some days :) 
I can look at this soon.

**jsign** 13:30
Ah, this is rooted at execution-spec must be adjusted now that NewPayloadRequest is progressive too.
Makes sense, I can work on that on the specs, then downstream to ere-guests and that should unlock zkboost.

We can work in parallel in the next release of execution-specs with EL side adjustement for this (not strictly needed for this convo)

**jsign** 13:30
I'll keep you posted.

**manunlp** 13:33
Ha ok makes sense.

**manunlp** 13:34
For information not blocking on Prysm side, I simply compute the hash tree root of the new payload request as a classic SSZ container, to be consistent with ZK boost.
Let me know when a fixed version of ZKboost is out so I'll modify Prysm accordingly.

**jsign** 13:54
<@531934490826768418> <@402080271563751435> how i should think about https://github.com/ethereum/consensus-specs/pull/5643 ?
Better to keep execution-spec not accounting for this  until merged?

**taulepton_** 13:55
I would like input from all on whether payload request should be a classic ssz or progressive as in the spec. Similarly for versioned hashes

**taulepton_** 13:56
I was the one to motivate the migration of new payload request to be progressive and I’m not sure if it was the correct decision

**taulepton_** 13:56
My thinking was that in the future we may want to index specific fields in the new payload request using inclusion proof

**jsign** 13:57
That's possible with and without progressive, no? The diff is just how forward compat that proof is.

**jsign** 13:58
If new_paylaod_request_proof might rollback in CL to not being progressive, then maybe doesn't make sense I adjust EELS now, and maybe better wait?

**jsign** 13:59
Might be good to try to settle consensus-specs on NewPayloadRequest and VersionedHashes reg progressive or not, since this bubbles up to execution-specs and indirectly new releases that forces guest program to adjust. Prefer the least amount of churn since is a long chain of coordination.

**jsign** 14:00
From my side, happy to wait for CL coredevs to decide and after we think all is stable, then do EELS adjustements, ere-guests, ELs/guest-programs, zkboost etc.

**taulepton_** 14:04
Yes correct it’s the forward compatibility that would benefit from this. In any case with recursive proofs maybe this becomes a moot point as the new payload request is no longer a core data structure of the spec as we transition to the beacon block root as the primary commitment

**taulepton_** 14:06
I think we should defer any change in EELS and come to consensus on the CL types first

**jsign** 14:07
Sounds good. I'll wait for that, and then we can adjust EELS and downstream stuff :thru

