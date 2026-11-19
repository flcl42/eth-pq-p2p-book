# #Transient_consensus_split_during_fork-transition

Eth R&D Discord, category: Testing. Source: github.com/ethereum/eth-rnd-archive.


### 2026-10-08

**bshastry** 11:44
If last Fulu slot is proposed, and first two post-gloas slots are missed, and third post gloas slot is proposed, it seems CL clients disagree on building on P-FULL vs P-EMPTY.  Related issue was closed as not planned. Is this tolerable and something you are aware of?

https://github.com/ethereum/consensus-specs/issues/5096

**nflaig** 11:47
fork choice bug in clients?

**bshastry** 11:49
Looks like. Some clients vote PENDING/EMPTY on pre-gloas payload availability and some (Prysm/Lodestar) vote FULL

**bshastry** 11:49
I am trying to repro locally 🙏

**nflaig** 11:50
lodestar is passing forkchoice compliance tests, so we should be aligned with spec behavior

**nflaig** 11:51
> Some clients vote PENDING/EMPTY on pre-gloas payload availability
pre-gloas is always FULL, so that doesn't make much sense but it might not be well defined in the spec I suppose cc <@755590043632140352>

**bshastry** 11:52
My AI says lighthouse says pre-gloas is PENDING. Dunno what to make of it

**bshastry** 11:52
We received a bounty report demo ing the transient split but still trying to repro

**nflaig** 11:52
we talked about that before, I am surprised this can cause a split

**nflaig** 11:59
but you can also argue pre-gloas is always `PENDING` 😄 so I believe that is the issue here

**nflaig** 11:59
but if last block is pre-gloas, how can you even build on full vs. empty, maybe I don't understand the report properly

**potuz** 12:04
Isn't it irrelevant? If the vote is for the fulu root PTC is irrelevant

**nflaig** 12:09
thinking the same

**bshastry** 14:51
https://gist.github.com/bshastry/8194d1a10144b85165d6a4d524bc57e0

  Run it with:
 
  python3 repro-prysm-gloas-issue-428.py --replace
 
  The snapshot shows Lighthouse/Teku at slot 10 while Prysm remained at slot 7 from +257 ms through +11.456
  s; canonical recovery occurred by slot 12, around +24 s.

**bshastry** 14:52
My AI made this repro. It is a transient split on the pre-configured schedule

minimal preset, 8 slots per epoch, fork transition at epoch 1, last fulu slot 7, slots 8/9 missed, and 10 proposed

**nflaig** 14:57
what about lodestar?

**bshastry** 18:20
My ai tells me lodestar and prysm behave similarly

**bshastry** 18:21
But I could only repro a 20s transient split, so not sure this is bounty worthy. What do you think?

**potuz** 19:17
the first proposed Gloas block is `0xe6590b597bc5f765c9267639e9673df0a6f5b84340ad76961e61aa67fcc7201c` based on what?

**bshastry** 20:00
based on fulu's final slot (pre fork-transition) parent

**bshastry** 20:03
Updated here: https://gist.github.com/bshastry/8194d1a10144b85165d6a4d524bc57e0

**bshastry** 20:04
slot=7 is final slot of fulu, slots 8 and 9 (first two gloas slots) are intentionally missed. slot 10 builds on slot-7 fulu parent

**nflaig** 20:47
but what's the bug here, sounds correct

**bshastry** 20:52
The claimed bug is the transient fork-choice disagreement after the slot-10 block arrives: the report says the non-Prysm clients select slot 10 while Prysm continues to report slot 7 as head because the post-Gloas attestations for the pre-Gloas root are resolved differently by payload status.

**bshastry** 20:53
My prev run (gist) was buggy because it had inactive stake, am rerunning and will share update 🙏

