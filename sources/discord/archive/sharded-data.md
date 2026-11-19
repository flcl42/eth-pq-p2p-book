# #sharded-data

Eth R&D Discord, category: Cross-layer. Source: github.com/ethereum/eth-rnd-archive.


### 2019-09-15

**gregthegreek** 21:38
Is there a rational primer for the constants?


### 2019-09-16

**gregthegreek** 00:20
in the custody game - is `hash()` sha256?

**protolambda** 01:31
> Is there a rational primer for the constants?
Justin Drake was working on something like this, and put most of the constants in himself. Ask in the general chat, he's on telegram only, and this chat is not bridged.

> in the custody game - is hash() sha256?
Yes. But beware, `Hash()` is an empty bytes32 (all zero). Whereas `hash(input)` is a SHA-256 call. I think they are in the process of changing it, it's an unfortunate side-effect of naming the type

<@322222239850168331>

**gregthegreek** 01:32
Understood, thanks <@203220829473996800>


### 2019-09-24

**gregthegreek** 21:37
why do we chunkify the custody bits in `custody_subchunkify()`


### 2020-03-26

**s1na** 09:34
quick question: will `ShardState.data` be the root of the cross-linked object?

**.vbuterin** 12:55
I think `ShardState.data` is the "real" state root

**.vbuterin** 12:55
ie. not including the protocol-level auxiliary stuff

**s1na** 12:59
ah okay, so it's only the state root, it wouldn't include directly a reference to a receipt tree. i.e. for that we should use `ShardState.latest_block_root` and then reference it through the shard block header?

**.vbuterin** 13:00
aaah, sorry, it would include a receipt root too

**s1na** 14:45
another question i had was: let's say we want to prove a receipt from one shard to a second shard. is it okay to prove against the hash of an old beacon block? i.e can we expect people will store beacon blocks for some time, or we'll have to go through `BeaconState.state_roots` or `BeaconState.historical_roots` of a *very recent* block?

**axic3354** 14:51
https://github.com/ethereum/eth2.0-specs/blob/dev/specs/phase1/beacon-chain.md#shardstate

<@!273808422753796097> in here you mean `data` is the real state root, while `latest_block_root` is some protocol wrapped version of the same?

It is a bit confusing to me, because the `apply_shard_transition` only cares about `latest_block_root`.

**protolambda** 20:16
The phase2 spec draft PR has some initial take on the use of the shard data roots and updating of phase1 code to do execution. Should be useful to you <@259648573401071617>

**.vbuterin** 22:30
> It is a bit confusing to me, because the apply_shard_transition only cares about latest_block_root.

**.vbuterin** 22:31
This is because the beacon chain code itself does not verify the shard transitions

**.vbuterin** 22:31
That's up to the committees and the fraud proof mechanism


### 2020-04-04

**m.kalinin** 07:30
A question about custody game. Validator that has correctly computed custody bit may not store the block it's been attesting to. Would it be considered as honest behaviour? If not, what incentives validator has to behave the other way?

**protolambda** 10:55
Custody challenges are currently missing from the spec, refactored out to hastily after the devcon changes. But expect another version of that back, and then being able to call out those who are not holding their data

**m.kalinin** 11:10
thanks Proto


### 2020-04-08

**chaserxy** 00:23
where in the specs can I find the planned shard count and total data bandwidth?

**kiwi.eth** 02:07
Is there anything formal for bandwidth? https://notes.ethereum.org/@vbuterin/HkiULaluS Vitalik details it mildly at the top here

**ralexstokes** 02:10
You can back into bandwidth with slot time, shard blocks per slot (shard count), and shard block size

**ralexstokes** 02:10
Latest numbers from memory are 2.8Mb/s but we should double check

**chaserxy** 13:48
yeah, I remember that doc from Devcon. was any of that decided/formalized, or is it still a proposal?

**djrtwo** 14:55
Those estimates are still valid, but final numbers won't be available until phase 1 implementations have been tested on live networks


### 2020-04-10

**chaserxy** 06:03
I see, thank you!


### 2020-05-24

**0xalizk** 22:02
What is the compute and bandwidth overhead that an ETH2.0 validator incurs for "switching view" from Shard A to Shard B (or Beacon) when it gets re-assigned to B after shuffling? Links to relevant resources -if any- would be appreciated


### 2020-05-25

**.vbuterin** 00:03
Basically none

**.vbuterin** 00:04
Processing a shard block requires only on-beacon chain state

**.vbuterin** 00:04
It was deliberately designed this way

**0xalizk** 01:22
Where does it obtain Shard B's state from?


### 2020-05-26

**terencechain** 05:32
From the beacon chain state

**djrtwo** 17:00
There is some requisite system data for jumping into a shard from the beacon state. The actually shard's user-level state is currently assumed to not be required to process the shard blocks due to the planned shift to statelessnesss

**0xalizk** 21:30
I can see the current validators of Shard B posting a commitment to the state changes they enacted during current epoch, and the beacon chain accepting that optimistically (similar to how an OptiRollup chain posts on ETH1.0) ... but then the new validators need the actual state before starting their shift .. I don't see how this requirement can be circumvented through statelessness because validators need _write_ access while lightclients only need _read_ access.

**0xalizk** 21:32
data: how much state gets shuttled around at the beginning and end of epochs to see how much that would cost

**0xalizk** 21:39
compute: do new validators of Shard B, for example, execute some kind fo `APPLY(diff(s1,s2))` where `s1` is the last state they had of Shard B (at some point in the past when they last validated for it) and `s2` is the most recent state


### 2020-05-27

**s1na** 08:17
If block proposers are also stateless they wouldn't need to store shard state at all. Users will be required to attach witnesses to their txes

**0xalizk** 14:20
so the full state is somewhere, and users / shard proposers / beacon all rely on these (optimistically-accepted?) proofs for state mutation?

**0xalizk** 14:21
where **is** that state though

**0xalizk** 14:22
(if there is documentation I missed around this issue please share)

**s1na** 15:12
this post provides a good overview imo on this topic:
https://ethresear.ch/t/state-provider-models-in-ethereum-2-0/6750
but basically yeah, some 3rd party entities store the whole state and provide proofs on request to users. Not sure what you mean by optimistically accepted? they prove the parts of the state that are needed for a given tx against the current state root

**0xalizk** 15:20
Thanks <@!259648573401071617> , optimistically accepted in the sense that the block producer may be including a valid but stale state for example, which can be included but it can also be detected and the bp punished later (same flow as optimistic rollups)


### 2020-07-07

**m.kalinin** 14:00
`SHARD_BLOCK_OFFSETS` starts from `1` which results in attester is not being able to crosslink a shard block proposed in _current_ slot. Is this by design?

**djrtwo** 14:17
yes, beacon blocks are created at the start of a slot, shard blocks are created partway through a slot. That shard block can then optimally be crosslinked at the start of the next slot

**djrtwo** 14:17
beacon block -> shard block (refs beacon) -> attestations (including vote for shard block) - > | NEW SLOT | -> beacon block (include attestations from prev slot)

**djrtwo** 16:30
so an attester assigned to slot `S` _votes_  on a shard block from slot `S`. This can be included in the beacon block at slot `S + 1`


### 2020-07-08

**m.kalinin** 10:20
I see, thanks! it seems to be an off-by-one kind of error that I have faced with, related to genesis slot. As my code starts Phase 1 since genesis and there the slot of the shard state is equal to the slot of the beacon state which is equal to `0`. In all other cases beacon chain slot will be further than shard state slot at least by `1`

**djrtwo** 13:06
Genesis is not clean

If you assume genesis is non zero (whihc phase 1 in mainnet will be) and shard states start at genesis-1, it works fine. Otherwise you have to step genesis forward  1 without making shard blocks at genesis 0

**m.kalinin** 14:46
In my particular case genesis slot is `0` and attestations in that slot are produced with Phase1 spec which is going to be common setup for networks starting with Phase 1, e.g. testnets. In the mainnet we may initiate shard states with `beacon_state.slot - 1` to avoid this off-by-one issue.

**djrtwo** 14:53
Yeah, agreed its not clean
I think we have an arbitrary  `next_slot` at the start of phase 1 tests

Will see if we can come up with a cleaner way that handles genesis fine

**m.kalinin** 14:54
I will spend a little time on discovering this way by my own, probably it will succeed 🙂

**m.kalinin** 15:55
I've managed to do this with only three crutches 😆

**djrtwo** 15:58
just having vals skip attestation if beacon_state.shard_transitions[shard].slot < current_slot?

**djrtwo** 15:58
or what?

**m.kalinin** 16:03
1) `get_shard_transition` returns empty shard transition if `GENESIS_SLOT`
2) `validate_attestation` allows for empty shard transition root if `GENESIS_SLOT`
3) `process_shard_transitions` skips crosslink processing if `compute_previous_slot(state.slot) == GENESIS_SLOT`

**m.kalinin** 16:07
actually 2nd is only needed when `GENESIS_SLOT == 0`, otherwise `validate_attestation` would be OK with `ShardTransition(start_slot = GENESIS_SLOT)`

**djrtwo** 16:51
yeah, something along those lines makes sense to me


### 2020-07-10

**hsiaowei** 16:38
(Sorry for being late for this party) <@!425572898787426305> https://github.com/ethereum/eth2.0-specs/issues/1877 is about the initial shard slot issue. The cases you listed looks correct to me. 👍👍


### 2020-07-14

**m.kalinin** 09:33
Thanks <@!415109946682769408> for the link! I've put that list of patches in the comment https://github.com/ethereum/eth2.0-specs/issues/1877#issuecomment-658078745


### 2020-07-17

**80raghavendra** 02:38
Is there an explainer or any kind of documentation on phase 1 specs?

**hsiaowei** 03:38
<@!689635476826619924> I'm writing phase 1 explainer of the latest phase 1 shard chain spec but the spec itself is still unstable. Although the core shard chain logic still follows V's this docs: https://notes.ethereum.org/@vbuterin/HkiULaluS

**80raghavendra** 03:40
Yes, would love to read

**hsiaowei** 03:40
For the proof of custody spec, you can read Dankard's post as a reference: https://ethresear.ch/t/a-0-001-bit-proof-of-custody/7409

**80raghavendra** 04:24
Thanks <@!415109946682769408> When are you planning to publish your write up?

**hsiaowei** 04:41
<@!689635476826619924> yes! but it's currently just some draft notes. I'll find time to finish it after fixing more phase 1 known issues.

**80raghavendra** 05:02
<@!415109946682769408> I am from Automated Verification team of Consensys. We are planning to start formally verifying phase 1 specs. So, I need to understand at a high-level, the phase 1 specs first. So, it would help me immensely if you can give access to your notes. I don't require the notes to be really polished or anything of that sort. I am also not too bothered about the issues. It is only for my understanding.

**hsiaowei** 05:20
<@!689635476826619924> DM'd you 🙂


### 2020-07-23

**80raghavendra** 06:48
I have some basic beginner-level questions on Phase 1. Q1) Since shard state transition is deferred to Phase 2, what do shard's state contain in Phase 1? Am I correct in saying that they will never change?

**hsiaowei** 15:58
<@!689635476826619924> there will be `gasprice` to track the gas price for proposing the next shard data block. And `slot` number & `latest_block_root` to record the info of the latest shard block.

**hsiaowei** 15:59
But no account-level states on shard chain


### 2020-10-20

**nrryuya** 01:01
Hi. My team is researching the economics/users' behavior of Eth2 in a project called Shargri-La. 
https://ethresear.ch/t/shargri-la-a-transaction-level-sharded-blockchain-simulator/7936
Motivated by the Rollup-centric roadmap, we are now looking at the economics of Phase 1.

Since there is no "transaction" in the Phase 1 spec, I'm curious about whether only block proposers are assumed to put data on shards, or there is some off-chain mechanism for users to request validators to put their data on shards. For example, users and Eth2 validators can use Eth1 to make a contract like "if a validator *V* puts the data whose hash is *h* on Eth2 within *N* slots, *V* can receive *X* ETH." Without such a mechanism, Rollup operators must be Eth2 validators.
https://ethereum-magicians.org/t/a-rollup-centric-ethereum-roadmap/4698/43

I found a related issue that mentions the out-of-band fee mechanism, but it seems discussing about Phase 2.
https://github.com/ethereum/eth2.0-specs/issues/1280

**djrtwo** 01:12
Yes, there must be a fee market for shard data. Likely this would need to be resolved in the eth1 shard (before a merge, eth1 can learn about eth2 via a contract based light client)

I wrote a simple contract based fee market proposal the other day

https://notes.ethereum.org/-_I3i4uNRTeGRUc73zVTTQ

This requires a relatively high load of on chain txs so thats not desirable on L1

**djrtwo** 01:13
Vitalik proposed a more sophisticated system a couple of days ago

https://ethresear.ch/t/a-fee-market-contract-for-eth2-shards-in-eth1/8124

**djrtwo** 01:15
Some of the details there are specific to the pre-merge phase 1, but most of the mechanics can be reused when eth1 is natively integrated into the beacon chain consensus

**nrryuya** 01:54
Thank you! These are exactly what I want. We will learn them and think about what kinds of research we can do.


### 2020-10-29

**alon.ssv.network** 07:03
**Including transfers - Debate**
I wanted to bring back up the suggestion of including transfer between validator accounts in phase 1.
As i understood the main argument against it was it could be considered a taxable event, are there any other arguments against including transfers to phase 1?

**alon.ssv.network** 07:03
<@!550420431744794624> thanks for the initial discussion

**halfinney.** 21:51
Hi <@!291925846556540928> <@!425572898787426305> <@!353136597522448385> , given the current plan to completely move to PoS at Phase 1.5, what incentives would miners have to support the ETH1 PoW chain till the very last minute(time at which ETH1 is hotswapped as a shard in to ETH2). If miners decide to shut down their operations what actions could be taken to prevent 51% attacks etc? I guess this question might be addressed later on, but was curious to know if you guys had any strategy in mind for this scenario

**shamatar** 21:53
Is there any reasonable estimate for number of validators per-shard? Would like to do a simple gas estimate for a light client in Eth1.0 if it would be required

**schone_wizard** 21:57
better question is if any headaway in terms of a spec that can be programmed into the clients have even been made on phase 1

**schone_wizard** 21:58
we're all waiting and rooting for phase 0 (myself included) but once it launches what then?... everybody is going to feel a real fire under their behinds wanting to be able to transact their locked ETH... even tho everybody knows its locked and have clicked "I agree" 100 times to the locking status

**jgm** 22:20
> better question is if any headaway in terms of a spec that can be programmed into the clients have even been made on phase 1
<@!489217181104734219> There has been a lot of work on phase 1.  You can find the current specs at https://github.com/ethereum/eth2.0-specs/tree/dev/specs/phase1

**schone_wizard** 22:55
<@144468805697929216> how far or hard would it be to go from the spec as it is to implementation


### 2020-10-30

**sky.cactus** 03:01
> Hi, given the current plan to completely move to PoS at Phase 1.5, what incentives would miners have to support the ETH1 PoW chain till the very last minute(time at which ETH1 is hotswapped as a shard in to ETH2). If miners decide to shut down their operations what actions could be taken to prevent 51% attacks etc? I guess this question might be addressed later on, but was curious to know if you guys had any strategy in mind for this scenario
<@487281155679191041> I'm not terribly worried about miners forgoing money out of spite.  Right up until the end, if Ethereum is the most profitable use of their assets then I suspect the vast majority will continue to mine Ethereum.  We may see a reduction in investment, and as hardware dies it won't be replaced, but those things don't introduce 51% attack opportunities.

**ryg9705** 15:30
<@!489217181104734219> I think some clients already have implementations of phase 1 (probably partially) in another branch.

**m.kalinin** 17:15
<@!487281155679191041> We want miners to keep mining slightly beyond the point of merge to solidify the transition block. One of the options to achieve this is to subsidise mining of these blocks, look here https://ethresear.ch/t/the-eth1-eth2-transition/6265/20

**halfinney.** 17:32
Thank you for the reply <@301186049323958275> <@425572898787426305>


### 2020-10-31

**terencechain** 18:01
> <@!144468805697929216> how far or hard would it be to go from the spec as it is to implementation
<@!489217181104734219> Prysm already has implementations that attempts to align with latest phase1 progress. https://github.com/terencechain/prysm-phase1  Basically my weekend project over the last couple months

**benjaminion** 18:10
There's also a Teku fork with Phase 1 implemented (https://github.com/txrx-research/teku/tree/phase1). The Ph1 state transition is actually automatically transpiled into Kotlin directly from the Phase 1 specification, I believe. <@425572898787426305> knows much more about this: he has been using it for his Phase 1.5 simulations and demonstrations.


### 2020-11-01

**schone_wizard** 13:44
Thank you both!

**mrlnbehera** 13:44
You're welcome!

**schone_wizard** 13:45
Does the spec and implementation really need another two years of baking before they’re ready?

**ryg9705** 13:54
<@489217181104734219> Who said this?

**schone_wizard** 13:54
Seems to be the common saying that after phase 0 launches, phase 1.5 is at least a year or two away

**ryg9705** 13:56
Haven’t heard anyone say that. Vitalik commonly mentioned that Phase 1 should follow relatively soon after Phase 0.

**ryg9705** 13:57
And working on how the merge will happen is something that can be done today.


### 2020-11-06

**emansipater** 02:41
> <@!487281155679191041> I'm not terribly worried about miners forgoing money out of spite.  Right up until the end, if Ethereum is the most profitable use of their assets then I suspect the vast majority will continue to mine Ethereum.  We may see a reduction in investment, and as hardware dies it won't be replaced, but those things don't introduce 51% attack opportunities.
<@!301186049323958275> It's also worth saying that we will probably use the beacon chain as a "checkpoint" mechanism long before the actual switch, so that will put a maximum length on any attacks.


### 2020-11-16

**.vbuterin** 05:05
BTW I want to suggest that we rename this channel "sharding". The latest roadmap implies no necessary order between light client support, sharding and the merge so calling them phases is misleading

**ryg9705** 09:29
<@!273808422753796097> Can you explain why there is no order in which things need to happen? I thought that "The merge" implies that ETH1 is moved into a shard, which would imply that sharding needs to be deployed before that.

**m.kalinin** 10:53
<@!134118181710200833> Embedding Eth1 execution into the Beacon Chain is another way to merge Eth1 into Eth2. We're actively evaluating it at the moment. This approach removes the dependency on shards.

**.vbuterin** 10:53
Indeed

**.vbuterin** 10:54
And the "shards are just data" approach makes that a more natural choice

**ryg9705** 10:54
Thanks both!

**gwintery** 12:23
Is it referrencing to this thread? Just wanted to read up more https://ethresear.ch/t/alternative-proposal-for-early-eth1-eth2-merge/6666

**djrtwo** 14:22
<@!140789012276183040> Also this thread https://ethereum-magicians.org/t/a-rollup-centric-ethereum-roadmap/4698

**gwintery** 14:39
thanks!


### 2020-11-17

**halfinney.** 06:55
Hey <@291925846556540928> are there any rough timelines being targeted for Phase 1 and 1.5?


### 2020-11-18

**howd2333** 16:47
<@487281155679191041> No phases.


### 2020-12-12

**howd2333** 17:15
EIP-1559 implementation pull request created.

https://github.com/ethereum/go-ethereum/pull/21971


### 2020-12-28

**radekkapka** 21:49
Hey <@!273808422753796097>, I found https://hackmd.io/@HWeNw8hNRimMm2m2GH56Cw/B1YJPGkpD the other day, read it a few times and a couple of questions popped up to my mind. I added them in the form of comments - I hope you don't mind and will find some time to go through them.

The doc itself is very, very nice.


### 2020-12-30

**protolambda** 19:53
https://github.com/protolambda/go-kate
Part of the work on DAS, *experimental*. Full Go version based on the research python code, and with pre-computation + other optimizations + more utils.
Includes an integration test that does the A-Z, a long list of features: create data, convert to polynomial, bit-reverse ordering, data-extension, proof multi-generation with FK20 method (thanks to Dankrad and others for research/python work), building samples, verifying their proofs, losing 1/2 of the samples, data-recovery, reconstruction of original data.


### 2020-12-31

**terencechain** 01:41
From prysm side, we have started experimenting some of the DAS changes. Currently it's split into three parts, 1.) extend beacon chain objects to satisfy das 2.) new helper methods 3.) new processing methods

https://github.com/prysmaticlabs/prysm/pull/8178
https://github.com/prysmaticlabs/prysm/pull/8175
https://github.com/prysmaticlabs/prysm/pull/8179

They are still experimental but was able to help us raise some good questions and concerns


### 2021-01-02

**nrryuya** 09:59
Hi, the new sharding design for DAS looks cool.
Regarding the new spec, are my understandings below correct?
- There is no notion of shard chain or shard block anymore. We only have blobs of data. (Essentially, we don't divide the blockchain itself, but the data availability work.)
- In the previous design, the shard chain's data is ordered even before crosslinked in the beacon chain. OTOH, in the new design, the order of the blobs in each shard is only decided when they are included in the beacon chain. There is no need for "ShardTransition" containers.
- There is only one gas-price globally. In the previous design, we had a fee market on each shard to incentivize users to move to a shard with a low fee so that we can use the full capacity of the system.
- For the Eth2 light client contract in Eth1 used for rollups, Eth1 need BLS12-381 (i.e., EIP-2537).


### 2021-01-03

**djrtwo** 15:39
The notion of shard block is essentially a container of data (maybe some header properties, e.g. a proposer signature) and attempted links back into the beacon chain by committees that say the adta is available. The notion of "chainedness" of the shard independent of hte beacon chain is no longer there. It isn't really needed for data availability-first applications and greatly reduces consensus complexity.

Yes, there isn't really an ordering of shard data. Applications that might want to use the shard data would provide its own ordering.
Example: rollup chain wants to get in *ordered* blocks A, B, and C. They submit data-TXs to get these included in some shard. Once these blocks are confirmed as available, they send rollup transition TXs to the rollup smart contract, transitioning the state root from A to B to C. If B and C were confirmed, but A wasn't, then the rollup (depending on their contract design) would likely have to wait until A also got confirmed to then trigger the transitions.

**djrtwo** 15:40
.
It is still possible that there would need to be a data gas-price on each shard. The data-tx mempools for shards will likely need to be "sharded", otherwise nodes would have to process and store 64 shards worth of data-txs in the mempool and gossip network. So when a data-tx with a tx-fee commitment is sent, it likely needs to be for a particular shard.

That said, shard-data fee mechanics are still being discussed

**djrtwo** 15:41
> For the Eth2 light client contract in Eth1 used for rollups, Eth1 need BLS12-381 
yes this is the case until the <#692062809701482577>


### 2021-01-04

**radekkapka** 09:09
> They submit data-TXs to get these included in some shard. Once these blocks are confirmed as available, they send rollup transition TXs to the rollup smart contract, transitioning the state root from A to B to C.

Please let me know if I understand the above correctly. In Eth1, the rollup chain would submit 3 state-transition TXs to the eth1 chain, which would transition the Eth1's state root (pre-A -> A, A -> B, B -> C). In Eth2 they would submit 3 data TXs first, wait for the data to become available and then submit 1 state-transition TX, which would transition the Eth1's state root (pre-A -> C).

If this is correct, then we have 3 state-transition TXs vs 3 data TXs + 1 state-transition TX. Asumming a state-transition TX takes `s` time to complete and a data TX takes `d` time to complete, we have `3s` vs `(3/16)*d + s` in the best-case scenario when each of the three data TXs is sent to a different shard. The worst-case scenario, sending all data TXs to the same shard, would take `3d + s`.

Is this is more or less accurate?

**nrryuya** 14:06
Thank you for clarifying!

**nrryuya** 14:06
> So when a data-tx with a tx-fee commitment is sent, it likely needs to be for a particular shard. 
That makes sense, but such a sharded data-tx and fee market system is totally fine even if there is only one gas-price globally? To have one global gas-price seems quite nice for simplicity.

**nrryuya** 14:07
BTW we have started to develop an emulator of data sharding (i.e., "ganache for Eth2") and build a proof-of-concept of rollup in Eth2 with the emulator (based on our prior work called Shargri-La). The purpose of this is to understand how rollups look like in Eth2 at the implementation-level. It is still at a very early stage. We will share updates here!

**nrryuya** 14:21
I think before the merge, we also need to consider the latency for the Eth2 light client contract on Eth1 to verify the shard data. IIUC, it takes a few epochs for the shard data to be linked by a beacon block B, and the beacon block B becomes verifiably finalized on the state of a later beacon block B', and the light client committee signs B'.

**djrtwo** 15:19
> To have one global gas-price seems quite nice for simplicity
when you say gas-price, do you mean 1559 style base-fee? or just the market price for data?
I'm not sure if we get to decide if the latter is fixed across shards if the markets are independent in any way (e.g. separate mempools)

**djrtwo** 15:21
In a pre-merge world, it would likely be 1 to 2 epochs if the light client contract gets updated on a per-epoch basis, but the light client protocol could be updated per slot which would give a minimum latency of ~3 slots (shard data proposed, data included in beacon chain, light client on eth1 updated)

**djrtwo** 15:22
Latencies would probably be best considered in terms of "slots".

If I can include some batch of data in a single slot and do a state transition in the following slot, it would be a 2 slot latency

**nrryuya** 23:48
Ah, I meant the 1559 style base-fee. I should have made it clear.

**nrryuya** 23:59
Is it assumed that the light client contract accept a beacon block which is not yet finalized by FFG optimistically here?


### 2021-01-05

**djrtwo** 04:29
Ah, you're right. Integrating  a notion of reorg is probably not viable or that valuable for the complexity

**djrtwo** 04:29
So you'd just transition from finalized root to finalized root in that case

**djrtwo** 04:30
Could do block by block transitions but such a root wouldnt be safe in this context because contract wouldnt natively be reorgd if beaxon chain were reorg'd


### 2021-01-21

**ethdreamer** 17:53
I'm trying to understand the new rollup-centric roadmap. I remember a year ago, the eth2 roadmap had a concept of multiple execution environments, which would abstract the execution semantics of any conceivable programmable blockchain.

It kind of looks like (in this rollup-centric roadmap) that rollups take the place of execution environments, so to the experience is basically the same to the end user?

**ethdreamer** 17:59
In other words, this roll-up direction can provide the same UX in terms of composability and the same security guarantees as L1 (in the non-optimistic case)?

**ralexstokes** 19:23
pretty much -- as long as the L2 is secure then it can host whatever VM/execution semantics it wants

**ralexstokes** 19:23
e.g. someone could write an optimistic rollup that uses webassembly instead of the EVM


### 2021-02-03

**ajsutton** 03:31
I think it was <@!476250636548308992> that mentioned it in a chat comment on the call this morning, but I missed the response so will ask here.  With sharding introducing a lot more libp2p topics nodes will need to be able to much more reliably find peers on the topic they need.  The experience with attestation subnets is that finding peers is hard enough that the only really reliable strategy is to ensure you have some peers that are subscribed to all subnets, even if you aren't subscribed to them yourself yet.  Then when you switch subnets you just change your subscriptions but don't need to disconnect peers and find new ones on the subnet you need.

Given that is unlikely to scale to the number of topics required for sharding data, is there any work being done to improve discovery?
Also on MainNet, it seems that a lot of nodes don't have port forward setting correctly so can't accept inbound connections which makes it hard to find peers you can actually connect to. Do we need to factor in the impacts of that?

**nishant0** 03:34
+ 1 ,Thanks for raising this here

**protolambda** 03:34
There are some ideas to improve the subnet situation for DAS. The primary being one that makes nodes subscribe to a few vertical subnets in a deterministic way based on their identity and the slot time (to rotate it out slowly over time). That way other nodes don't need advanced discovery, and can find these "backbone" nodes to join a subnet if they couldn't otherwise. It's similar to the attestation subnets backbone

**nishant0** 03:35
Would this be similar to what we have now for shard subnets ?

**nishant0** 03:36
where each attached validator subscribes to 1 subnet for an extended period

**protolambda** 03:39
Current attestation backbone is not predictable in the same way, but we do have ENR data "attbits" that includes the backbone. For vertical subnets we can change it to not use ENR, just identity, since we only really need the backbone to be known (and preferably not more than that at the same time, for randomness in sampling)

**protolambda** 03:41
So yes, it has some similarity. Just some more stable subscriptions, that can be found via discovery (and starting with a quick search through peerstore), to make moving around easier

**protolambda** 03:45
This part is relatively complete though, it definitely needs testing and review still, but for sharding we have more difficult open problems: historical block retrieval and non-gossip sampling (gossip-sampling isn't sufficient, and if it's not perfect, this would be backup anyway). We've looked at discv5 topic discovery, and now at an alternative "data carousel" for block retrieval, but it's not a clear-cut problem. Lots of pros/cons with bandwidth and incentives

**nishant0** 03:49
What would the exact method be on determing which peer is subscribed to which vertical subnet . And would non validating nodes also be subscribed to the subnet ? 

My main concern is the size here with 1024 vertical subnets, you might at most only have 4/5 peers in that subnet in the whole network. Lets say any majority of those peers are behind a NAT or simply are 'full' you would have no way to access that subnet then

**protolambda** 03:55
You also don't have to switch every subnet at the same time, you just have to keep things continuously unpredictable. It's a trade-off, and we try to get the best security (pushing subnet limits). Gossip is for the "happy case", where if you can do your random sampling in a direct, low-latency way, you can keep moving fast, and reduce load on the remaining random sampling work. If something misses, the query approach may still work well.

**nishant0** 04:19
Gotcha, so it is a backup of sorts. Is there a particular reason 1024 was chosen here ? Could the same goals be achieved with a smaller number

**protolambda** 04:45
Smaller = less sampling precision, lower security if not increasing query count, bigger samples (more bandwidth). Higher = more networking complexity. 1024 seemed balanced enough but can (and should) definitely be experimented with

**terencechain** 04:47
These are also samples per block right? And with extended data, the actual data will be half of that?

**protolambda** 04:52
Right, samples are e.g. slices of 8 points, out of 2N points you get from extending block contents of N points.


### 2021-02-26

**radekkapka** 06:24
Hey guys, is Proof of Custody still in scope now that we have DAS and KZG? I'm trying to wrap my head around https://ethresear.ch/t/1-bit-aggregation-friendly-custody-bonds/2236 and having a very hard time with this. I wouldn't want to spend my precious brain cycles on something that's no longer relevant.

**ralexstokes** 19:11
it is still very much in scope

**ralexstokes** 19:12
the proof of custody scheme guarantees consensus actors have certain data over some time frame

**ralexstokes** 19:12
namely the beacon committees

**djrtwo** 19:12
make sure to check out dankrad's 0.001 extension of that original piece. something like this we expect to go to mainnet
https://ethresear.ch/t/a-0-001-bit-proof-of-custody/7409

**ralexstokes** 19:12
DAS is layered on top to let clients decide locally if some data is available and complements the custody games


### 2021-02-27

**radekkapka** 21:25
big thanks for the responses!


### 2021-03-01

**radekkapka** 08:25
OK, so I think I am finally starting to understand the Proof of Custody idea. In order to confirm that, I would like to ask a few questions based on the original proposal https://ethresear.ch/t/1-bit-aggregation-friendly-custody-bonds/2236:

1. Assume validator V commits data D and doesn't keep it. Because of this V won't be able to respond to a challenge, right?
2. Does a validator need to keep data for anything else than the blocks that it proposed?
3. What happens when D becomes unavailable for some reason (from the point of DAS) after the custody secret `s` has been revealed? If V is able to respond to challenges, should it republish D? Do challenges themselves make D available again? What if D becomes unavailable *before* `s` is revealed?

**radekkapka** 09:26
btw it's super exciting to learn about this stuff - kudos to everyone involved!


### 2021-03-03

**ralexstokes** 00:22
1. they can w/ probability 1/2, so they could commit and toss data and half of the time be fine. however, if this is their typical strategy we realize the expected value here which is losing half of their stake (and/or being slashed)

**ralexstokes** 00:22
2. for just the proof of custody scheme, the validator only needs the data they have committed to -- think a particular shard block

**ralexstokes** 00:23
the validator can be challenged on this, having to ultimately put some part of the shard data on-chain to prove they in fact have the data

**ralexstokes** 00:25
if by proposed you mean "shard block proposal" then the way the specs are currently laid out, the beacon committee is responsible for the proof of custody game

**ralexstokes** 00:25
so the shard proposer can just publish whatever and then separately the beacon committee only signs off on it (including the custody commitment) if they in fact deem it available

**ralexstokes** 00:26
3. i believe after the custody secret has been revealed the period of the custody is over for the given `D`

**ralexstokes** 00:27
so the validator is no longer responsible for responding to challenges or keeping custody of the data

**ralexstokes** 00:27
the idea w/ the proof of custody game is to only ensure availability for a fixed window of time at the consensus layer

**ralexstokes** 00:27
we will need separate mechanisms at other layers to ensure the data can be found some way, outside the custody period, etc

**ralexstokes** 00:28
ideas along the line of some kind of DHT have been proposed (i can go find links if you'd like)

**ralexstokes** 00:28
but this is separate to the custody game

**ralexstokes** 00:29
DAS is happening in parallel to the custody game and AIUI is happening in real-time

**ralexstokes** 00:29
so you would be following the network and its gossip and be able to do DAS on current shard blocks/data

**ralexstokes** 00:31
we could imagine some kind of DAS scheme for historical data but that point you (assumedly) have a recent consensus you trust so have more efficient ways to verify authenticity of historical data

**ralexstokes** 00:32
(again assuming we have some medium for getting that historical data -- which is where some kind of DHT (?) solution comes in)

**radekkapka** 09:35
In https://ethresear.ch/t/1-bit-aggregation-friendly-custody-bonds/2236 Vitalik wrote:
> If the value that they compute is not the same, then they can play a game, where they publish a series of challenge values to the chain, each representing some intermediate step in the computation, and the validator is required to respond to all challenges, and the responses are checked for compliance with the bit that they published. If the published bit is wrong, then there is a strategy that anyone can follow to zero in on the precise point in the computation where it went wrong, and prove to the chain that it actually was wrong, and by doing so steal that validator’s deposit.

From this I understand that the more challenges are published, the less likely it is for the validator to not get slashed (1/2 to the power of [number of challenges]). Is this true?

**radekkapka** 09:54
OK, so let me please make sure I understand it correctly.

DAS happens in real time to make sure that the chain can advance. The role of Proof of Custody is to incentivize validators to keep the data they have committed to for some period of time, and the beacon committee is responsible for signing off on the availability of the data and/or challenging the validator.

If this is correct, what is the main benefit of Proof of Custody? Having the data available for some longer period in case when it fails DAS? (let's say the data had been originally properly published to subnets, but somehow got lost in the meantime)

**ralexstokes** 20:09
> From this I understand that the more challenges are published, the less likely it is for the validator to not get slashed (1/2 to the power of [number of challenges]). Is this true?

**ralexstokes** 20:10
if they have committed to the correct value then they won't get slashed

**djrtwo** 20:10
So (1) is a bit off. The correct bit comes at the time of signing. It matters that yuo had the data to compute your bit at time of signing (that can be found out later and proved as fraud)

**djrtwo** 20:12
> Assume validator V commits data D and doesn't keep it. Because of this V won't be able to respond to a challenge, right?
they can't get rid of their data with probability 1/2 because again a challenge on your custody of the data during the period is unrelated to the bit. The probability you can do it is related to probability of getting challenged (which is far less than 1/2) but the penalties are maximal so in expectation if you toss out some or all of your ata, you will eventually get caught

**djrtwo** 20:12
note -- you aren't certain to be slashed if you get rid of the data, you instead are taking on counterparty risk that yuo can find the data if it were requested by the consensus

**djrtwo** 20:17
there are three games in some sense

1. bit challenge/fraud proof
2. chunk challenge
3. custody key reveal

(1) ensures that you had the data at time of making the claim that it was available. You need to run a computation on the data along with your secret and that will tell you the "bit". If later, it is found out you got the bit wrong -- slashed

(2) ensures that you keep the data during the custody period. at any point in the custody period you can be challenged for part or all of the block data you made a commitment to. If you can't show up with the challenged data in the challenge window -- slashed

(3) ensures that you reveal your secret so previous commitments can be checked. at the end of a period, you must reveal your custody secret for that period. after you do this, other validators can see if your previous bits were correct (and challenge if not). If you don't reveal your key in a timely manner, you are preventing the bit-challenge from being checked so it is assumed you did something nefarious and are trying to hide thus -- slashed

**terencechain** 20:23
> bit challenge/fraud proof
The assumption of fraud proof is going away in the latest DAS proposal right? With polynomial commitment, erasure coding and some minority honesty assumption, the fraud proof  is no longer needed

**djrtwo** 20:25
DAS and proof of custody are separate

you can run DAS without PoC or PoC without DAS, but if you run PoC, my understanding is that a fraud proof after secret key is revealed is critical to the construction

**terencechain** 20:26
I see. So we cant skip bit challenge part and solely rely on DAS

**djrtwo** 20:26
you can in theory but the schemes can compliment eachother nicely

**djrtwo** 20:28
Committee based confirmations (with a cryptoeconomic commitment that the data was avaailbe -- PoC) provide a faster confirmation on chain that data is available and can be used

**djrtwo** 20:28
The custody period of PoC also provides a safety mechanism that there is a subset of the network taht will store the data for some period

**djrtwo** 20:29
DAS allows for the beacon chain to not be corrupted (before finality) even if there is a corrupted committee

**djrtwo** 20:29
and also allows for the entire network to take part in vetting availability at each step of the way

**terencechain** 20:35
Makes sense. I can see how L2 operators and dapps that use data will like faster confirmation better.

When we say committee based confirmation, it's really just when `ShardHeader` gets the support of 2/3 of the committee right?

**djrtwo** 20:35
in the beacon chain, yes. I mean actual confirmations on chain

**djrtwo** 20:36
whereas the DAS process that utlimately dictates the fork choice of the beacon chain might take more time to resolve

**djrtwo** 20:36
also, without a committee based mechanism, you'd probably just have the beacon chain proposer proposer the shard headers directly and rely entirely on the fork choice DAS filter

**djrtwo** 20:37
but this puts too much power in a single validator's hands

**djrtwo** 20:37
for things like censorship


### 2021-03-05

**radekkapka** 07:19
Thank you for this great explanation!

a. How (1) works is clear, although it's weird to me that we take only a single bit. Increasing the number of bits reduces the probability of guessing the bit exponentially, so it would seem that using e.g. 8 bits is better. 7 more bits of data is next to nothing and you reduce the guess to a mere 1/(2^8). Given that Dankrad proposed a better solution, which I have glanced over and saw that the bit is no longer required, this question might be not relevant anymore. 

b. Just to confirm - in (2) you have to present the actual data, not some hash/bit/whatever? If so, then I guess it's a way out in a scenario where there are issues with getting the data from DAS.

**djrtwo** 13:53
(a) yes, more bits would actually be "better" wrt catching the offender earlier. Because we use signature aggregation only of *like* messages, having a single bit induces two messages types for the same attestation (the message that is the primary vehicle for info from the validator). Attestations are produced once per epoch by each validator (once per 6.4 minutes) so the idea with a single bit is that in expecation, if the validation is shirking this duty, they will guess the bit incorrectly very quickly. Yes, if they just do this every once in a while, they might get away with it, but even then, it's a coin flip!

note, the bit scheme (although similar to the 1 custody bit) is actually going to use something like this in production -- https://ethresear.ch/t/a-0-001-bit-proof-of-custody/7409
This makes it so your chances of getting 1 (True) is 100 or 1000x more likely than getting a 0 (False). In the event that you get a 0, you just don't broadcast a message at all! This ensures that all *like* attestations from a committee are aggregatable and greatly reduces consensus complexity in dealing with two message types. If you sign a message when the bit says False, then you get slashed (similiar to the previous scheme when signing a message with the incorrect bit). In expectation, this doesn't happen to often, but in expectation if you are shirking this duty frequently, you'll lose all your money at some point. Note, the "downside" here is that 1% or 0.1% (however you tune it) of attestations just will not broadcast included on chain. This reduces participation marginally but this is tiny wrt to the whole validator set and so can be swept under the rug

**djrtwo** 13:55
(b) In practice, you would be asked to present a subset of the block you committed to. an actual "chunk" of the data. and yuo would prove it against the commitment to the data (hash or kate commitment)

**djrtwo** 13:55
> f so, then I guess it's a way out in a scenario where there are issues with getting the data from DAS.
I'm not sure I understand this statement

**djrtwo** 13:56
.
as for going and getting the data from the p2p network upon getting requested by the consensus. You *can* do this but you take on counterparty risk that the data will actually be avaialble


### 2021-03-08

**radekkapka** 07:05
Hey <@!291925846556540928>  , thanks again for responding.

1.
> at the end of a period, you must reveal your custody secret for that period. after you do this, other validators can see if your previous bits were correct (and challenge if not)
Is the challenge part necessary? Don't incorrect bits make the validator immediately slashable?

2.
> Committee based confirmations (with a cryptoeconomic commitment that the data was avaailbe -- PoC) provide a faster confirmation on chain that data is available and can be used
This seems counter-intuitive to me. Don't we have to wait until the secret is revealed before we can be sure that the data is correct, which is a looong time compared to e.g. an epoch?

3.
> I'm not sure I understand this statement
What I meant is that if a validator cannot find a piece of data through DAS they could challenge the proposer for that piece of data.

4.
> In practice, you would be asked to present a subset of the block you committed to. an actual "chunk" of the data. and yuo would prove it against the commitment to the data (hash or kate commitment)
Is this commitment the same commitment that Dankrad talked about during the workshop (KZG) or are we talking about yet another commitment here?

**radekkapka** 07:20
5.
> Because we use signature aggregation only of like messages, having a single bit induces two messages types for the same attestation (the message that is the primary vehicle for info from the validator). Attestations are produced once per epoch by each validator (once per 6.4 minutes) so the idea with a single bit is that in expecation, if the validation is shirking this duty, they will guess the bit incorrectly very quickly
Unfortunately I don't understand this part at all. Firstly, I don't know what a "like" message is (sorry...). Secondly, why use PoC on attestations at all? Is this because we want to start slashing validators for invalid attestations, where invalid means something else than the current double/surround vote?

**radekkapka** 07:22
One thing I got from (5) is that guessing the bit for every attestation will get the validator slashed sooner or later, which is kind of equivalent to using more bits.


### 2021-03-09

**djrtwo** 17:08
(1) the secret must in fact be secret during the time period  that blocks were signed with a slash for early reveal, otherwise you can outsource this job "for free"

**djrtwo** 17:09
and thus you need the reveal and later public checking

**djrtwo** 17:10
(2) committee based confirmations are for confirming data into the beacon chain. The bit being correct or not does not signal the correctness of the data for each validator but instead is a crypto-economic guarantee that the committee validators honestly did their job (way before the key is revealed)

**djrtwo** 17:10
(4) yes, whatever "commitment" is being used for blocks, hash or kzg

**djrtwo** 17:11
(5) attestations are the primary message that conveys what the validator sees as the state of the work. in the future, attesters are assigned not only to a slot for beacon attestation but also to a shard to signal what the data is in the shard. the PoC/shard vote is contained in the attestation

**djrtwo** 17:12
so attestations are the vehicle for the custody commitment (block data and custody bit)

**djrtwo** 17:12
we rely upon aggreagtion of attestations for an efficient protocol. we only aggregate attesations with the exact same data ("like" attesttions)

**djrtwo** 17:13
if you have 8 bits, then you now have 8 possible attestations for teh same underlying data so you reduce aggregatability by a factor of 8

**djrtwo** 17:13
and yes, you will catch consistently lying validators faster but in expectation, the lazy validator is going to trip up in a few epochs even with a single bit


### 2021-04-22

**nashatyrev** 09:37
Hello! 
Didn't understand the following check in `update_pending_votes`:
```python
    # Check if the PendingShardHeader is eligible for expedited confirmation
    # Requirement 1: nothing else confirmed
    all_candidates = [
        c for c in pending_headers if
        (c.slot, c.shard) == (pending_header.slot, pending_header.shard)
    ]
    if True in [c.confirmed for c in all_candidates]:
        return
```
https://github.com/ethereum/eth2.0-specs/blob/d09a0c2bce8c663571d855e743b6a24c98604707/specs/sharding/beacon-chain.md#update_pending_votes

Shouldn't the `ShardHeader` be unique with respect to `(slot, shard)`? There is just one shard proposer for `(slot, shard)` who may publish just one `ShardHeader` (else he is subject to be slashed). Why we are looking for other `pending_header`s with the same `(slot, shard)` then? 

Please point me what I'm missing

**protolambda** 12:35
<@!425567222635954178> not sure, that code is older than the shard-blob slashings, so we may be able to improve it indeed. I'll look into it, thanks

**nashatyrev** 18:05
Oh, probably I was missing another possible candidate: `default empty ShardHeader` which could become confirmed (voted for with 2/3 of attesters) earlier. That way I suppose  `all_candidates` could contain only 2 elements: the `pending_header` itself and `default empty ShardHeader`
Does it make sense?

**protolambda** 19:05
Good point about the no-header case. We don't have shard rewards yet, but we should ensure the design makes reward calculations easy. I think we can move to a more direct state representation (e.g. a vector with reserved spots for each slot/shard combination) if we track the right data (e.g. inclusion slot) for rewards. The current thing works, but it makes merkle-proofs for early confirmation data difficult, and it's just messy to search for candidates during the state transition.

**nashatyrev** 19:14
Yep, agree 👍  
The similar redesign ideas were flying around for me.


### 2021-04-23

**.vbuterin** 19:06
> Shouldn't the ShardHeader be unique with respect to (slot, shard)? There is just one shard proposer for (slot, shard) who may publish just one ShardHeader (else he is subject to be slashed). Why we are looking for other pending_headers with the same (slot, shard) then?

**.vbuterin** 19:06
It's to cover the possibility that there is a dishonest shard proposer that made two headers (and ended up getting slashed)

**.vbuterin** 19:07
Basically, we want it to be the case that if you see some shard header H1 along with 2/3 votes for it published in the network but not yet included in a beacon block, you can still treat it as confirmed, because even if the shard proposer also proposes H2, and the next beacon proposer is compliant and includes H2 first, H1 and its votes can still get in and win


### 2021-04-29

**nashatyrev** 13:37
Vitalik, thanks for explanation! On the last call <@!203220829473996800> confirmed that this case may affect liveness, though not sure I got details on that.

**nashatyrev** 13:55
I have another question : 

`Block import -> process_attestation -> update_pending_votes` has the following condition check: 
```py
assert pending_header.slot == attestation.data.slot
```
Does it mean that all `ShardHeader` attestations should be made on the same slot as this `ShardHeader` ? 
And no more attestations could be produced for this `ShardHeader` at later slots?


### 2021-05-04

**protolambda** 15:37
<@!425567222635954178> exactly, attestations attest to 1 shard blob at a time, and do not require "chaining" of shard blobs (unlike the older more complex phase1 design with shard-transitions). Instead, the shard blob references the latest beacon-block-root (before the slot of the blob itself) to ensure shard-data users can pin what beacon state they are working with.


### 2021-05-05

**nashatyrev** 11:01
I'm rather concerning about timing here. If a blob (plus its header) is broadcasted at slot N, then it's header needs to be included to the block N and attesters should attest this blob and broadcast the attestation within the same N slot time frame. Sounds a bit tight on timing to me. Probably I'm missing something here?

**nashatyrev** 11:10
May be it makes sense to:
1. Allow blob publication for a slot up to `M` slots in the future. I.e. peers should forward Gossip messages on `shard_blob` and `shard_header` topics which are up to `M` slots in the future
2. Allow future (up to `N` slots)  `shard_header` inclusion to a block. I.e. the `shard_header` for slot `K + N` could be included earlier to the block `K`

**protolambda** 12:02
Attestations and headers can still be included late like they can now

**protolambda** 12:06
And thanks to the new sharding design, if any shard blob header arrives a bit late on chain, or is not immediately confirmed, then later in-flight shard blobs can still be confirmed first. And the slow shard blob can be confirmed as soon as all those attestations surface.

**protolambda** 12:08
So the non-happy case where everything is delayed is not likely a problem. The happy case, with the 1-slot window, is where timing gets tricky

**nashatyrev** 13:06
> And the slow shard blob can be confirmed as soon as all those attestations surface.
Not sure I'm getting how the blob for a slot `N` can be confirmed 'later'. From my understanding of the current spec the blob at slot `N` could only be confirmed with attestations at slot `N` . Attestations for slot `N + 1` or later no more can confirm that blob (is that correct assumption?)

So if a blob `N` is published with some (not too significant) delay it has all the chances to be never accepted as attesters would rather produce attestations for the slot `N` with empty blob than would wait for this blob to potentially arrive.

**nashatyrev** 13:09
>  if any shard blob header arrives a bit late on chain
Just to be exact, under 'arriving on chain' do you mean including a blob header to a block ?

**ralexstokes** 15:16
>  attesters would rather produce attestations for the slot N with empty blob than would wait for this blob to potentially arrive.
this is worth looking into more closely but we could conceivably paper over this w/ rewards, so that it becomes rational for validators to wait

**nashatyrev** 16:21
Attester needs to attest both beacon block and shard blob in a single `Attestation` and thus excessive waiting for a potential blob would delay beacon chain attestation.

**ralexstokes** 16:22
yeah i don't think we want to encourage it

**ralexstokes** 16:23
but possible to scale rewards so you ideally attest in the same slot

**ralexstokes** 16:23
reduced rewards the further away you are

**ralexstokes** 16:23
same thing w/ attesting today and beacon head votes

**ralexstokes** 16:24
but, in line w/ what i think you are getting at, validators will just put the incorrect head in order to be more timely

**ralexstokes** 16:28
worth noting the attestation reward for "timely head" actually gets tighter in `altair`

**ralexstokes** 16:28
implying its more of an issue

**.vbuterin** 21:42
I would say that if 12 seconds it too tight it may well be more worthwhile to just increase the slot duration

**.vbuterin** 21:43
What's the point of ultrafast headers if shard data takes multiple slots to arrive anyway


### 2021-05-06

**nashatyrev** 12:11
I'm sure the things would work perfectly fine within a slot fraction timeframe 99.9% of time ('happy case' as <@!203220829473996800> mentioned). 
I'm a bit concerned regarding 'non-happy case': if for example blobs dissemination across the network starts lagging (for whatever reason) then I'm not sure about the mechanism of including those blobs into the beacon chain at later time. I.e. attester has no means to attest a late blob besides of delaying his slot attestation production. So it looks like the lack of some asynchrony.
One possible solution in theory could be attesting beacon chain and blobs separately (i.e. producing distinct  `Attestation`s for them) but that I guess would double overall network load, so is not feasible. 
Just wanted to note that I'm probably missing something in the current design and my assumptions are just incorrect

**.vbuterin** 16:06
What's wrong with attestations just getting included a few slots later in the unhappy case?

**.vbuterin** 16:06
The shard blocks still get confirmed if that happens

**nashatyrev** 16:50
No problems with attestation _inclusion_ to block, I was meaning the situation with attestation _production_. I.e. the attester normally publishes its attestation for the slot `N` at the time `N + 1/3`. Within this time frame it should receive both `blob` and `blob_header`  and validate them. If there is any delay with one of them the attester will most likely vote for the 'empty' blob and the blob would be dropped without any chance to be attested at later time. 
Am I correctly getting the intention?

**nashatyrev** 16:59
There is another closely related concern. If my understanding is correct an attester would vote for a blob as soon as it is gossiped and _before_ he sees its `blob_header` in a block. If this `blob_header` is eventually not included into any block the attestation would be just lost (attestation is not valid if the state doesn't contain referenced `blob_header`) and so a valid vote for a beacon block would be lost. Couldn't it potentially be a problem?

**nashatyrev** 17:04
For the latter issue <@!425572898787426305> proposed potential solution: Include the full `blob_header`  (instead of just its `root`) to the Attestation (and don't include it separately to the block). But that would increase the `Attestation` size more than twice


### 2021-05-07

**m.kalinin** 08:13
The other consideration is the responsibility of `blob_header` dissemination. If proposers are responsible for that then they may cheat and disseminate only a `blob` while attesters have an incentive to disseminate a header of a blob they are attesting to. Since `blob_header` dissemination is a one-step process wrt `attestation` (which is two-step) the former should go smoother in most of the cases.

**m.kalinin** 08:13
So, we probably don't need to attach `blob_header` to the attestation messages. It probably won't make much sense, but definitely an option for reaching consistency between attestation and bits of attesting data

**nashatyrev** 12:46
BTW what is the purpose of `grandparent_epoch_confirmed_commitments`? It seems to me that it's too long for L2 to wait till a confirmed blob is included there. Couldn't L2 publish a confirmed blob reference from `current/previous_epoch_pending_shard_headers` lists?

**protolambda** 16:22
It's just so that the path to the shard blob commitments is deterministic, easy and efficient. Think of it like a batch that packs all the important information, and then it is reachable through the state history accumulator for long-term usage.


### 2021-05-11

**nashatyrev** 17:29
May be it's worth considering to use a cycle buffer (indexed with `slot % BUFFER_SIZE`) in place of `grandparent_epoch_confirmed_commitments` to make promptly validated blobs (optimistic case with 2/3 of attestations) instantly available for referring? 
My impression could be incorrect but I believe L2 operators may want to refer a blob through the state as soon as it's confirmed instead of waiting 2 additional epochs (in the worst case) for inclusion to `grandparent_epoch_confirmed_commitments`

**terencechain** 18:30
Something like?
- Increase `[DataCommitment, SLOTS_PER_EPOCH]` to `2 x SLOTS_PER_EPOCH` for `previous` and `current` 
- Insert the `confirmed` `data_commitment`to `grandparent_epoch_confirmed_commitments` within `update_pending_votes`
- Side note, we probably should change `grandparent_epoch_confirmed_commitments` from `Vector` to `List`


### 2021-05-12

**nashatyrev** 14:21
Right, something like this. 
> - Side note, we probably should change `grandparent_epoch_confirmed_commitments` from `Vector` to `List`
Yes, and probably change `Vector[DataCommitment, ...]` to `Vector[Union[null, DataCommitment], ...]` to denote the absence of confirmed commitment. (we need to use the `Union` somewhere finally 😄 )

**terencechain** 14:24
Not looking forward to that, we dont have generics in Go 😢  Although it'll be fun though!

**protolambda** 14:25
In ZRNT I worked around it by not putting the limit/max type info in there, and instead make it accessible as argument in the SSZ functions

**protolambda** 14:27
Then specify an interface for it, and define a struct that wraps the configurable SSZ interface with a config instance, to get an SSZ interface that doesn't require configuration when you call it

**nashatyrev** 14:39
Oh, BTW `List[DataCommitment, 1]` could be used instead of `Union` to denote `Optional`

**nashatyrev** 15:28
Little stuck on another thing: if `committee_count_per_slot` < `active_shard_count` then at some `slotN` for a `shardM` there would be no committee to attest a blob. Is it correct? 
If yes then two questions here:
1. Should we include such blob headers to the state? 
2. Should we reject/ignore such blobs and headers on Gossip level?

**nashatyrev** 16:21
Another idea here: what if replace all state structures `current/previous_epoch_pending_shard_headers` and `grandparent_epoch_confirmed_commitments` with a single ring buffer of 2 or 3 epochs:
```py
class BeaconState:
    shard_headers: Vector[List[ShardHeaders, MAX_SHARDS], 2 (or 3) * SLOTS_PER_EPOCH]

ShardHeaders = NewType('ShardHeaders', 
    Union [
        # Not yet confirmed competing headers
        List[PendingShardHeader, MAX_SHARD_HEADERS_PER_SHARD] 
        # Confirmed commitment
        DataCommitment
    ])

class PendingShardHeader(Container):
    # KZG10 commitment to the data
    commitment: DataCommitment
    # hash_tree_root of the ShardHeader (stored so that attestations can be checked against it)
    root: Root
    # Who voted for the header
    votes: Bitlist[MAX_VALIDATORS_PER_COMMITTEE]
```
(sorry for maybe incorrect Python code)

All the blob headers are first appended to the `List[PendingShardHeader]` to the Union element corresponding to `(slot, shard)`. Once confirmed (with either optimistic or non-optimistic case) the list is replaced by the `DataCommitment` in the `Union`. BTW an 'empty' `PendingShardHeader` might be included to a pending headers list 'lazily' (only when an attestation with empty blob root is included)

The path to the `DataCommitment` is static. One thing to be additionally checked is that containing  `Union`  type index `== 1`

This structure seems to be more space and performance efficient (especially for optimistic scenario) and straightforward.


### 2021-05-19

**.vbuterin** 20:33
I like the idea of replacing the `PendingShardHeader` lists with `Optional` wrappers!

**.vbuterin** 20:33
Definitely makes things cleaner


### 2021-05-24

**terencechain** 17:45
Same. I'm a fan. Much cleaner than before

**protolambda** 18:13
Will look into making a PR for this to the specs repo, maybe with the updated `Union` (see issue https://github.com/ethereum/eth2.0-specs/issues/2270)


### 2021-05-25

**.vbuterin** 13:56
Actually, wait

**.vbuterin** 13:56
One issue

**.vbuterin** 13:56
There could be two pending shard headers for one (shard, slot) pair

**.vbuterin** 13:57
We can't just adopt a "accept the first, reject the second" rule, because then there would be no way to get assurance that some shard header is winning before it gets included into the chain

**.vbuterin** 13:57
(which is a ~2x latency increase)

**.vbuterin** 13:57
So realistically we would just need lists for the pending section

**.vbuterin** 13:58
But it could be a list for each (shard, slot) pair

**nashatyrev** 16:17
<@!273808422753796097> thank for feedback! 
What do you think regarding single ring buffer proposal above? 
It would optimize state storage and make headers available for reference immediately after confirmation

**.vbuterin** 16:17
Sorry what's the single ring buffer idea?

**nashatyrev** 16:18
This one (https://discord.com/channels/595666850260713488/595701195843174434/842073979896070175)

**nashatyrev** 16:32
👆

**.vbuterin** 20:09
hmm how would that work when the "previous" and "pre-previous" are two different data structures?

**.vbuterin** 20:09
Also, I think we should stick to current/previous because we use current/previous everywhere else too

**.vbuterin** 20:10
The other thing is that perhaps pre-previous also needs to be modified (eg. store a rotating array of 1024 of them or something like that) depending on what the opcodes/precompiles for accessing shard header data end up being

**.vbuterin** 20:11
I personally am leaning toward a precompile that implements a function `check_header_proof(shard, slot, byte_from, byte_to, data, proof)`

**.vbuterin** 20:11
And that function grabs the correct root from the state, checks the Kate proof, etc etc

**.vbuterin** 20:12
the idea of the abstraction is so that if we ever upgrade how shard header proving is done, applications can handle that seamlessly as the precompile would just upgrade automatically and it would even handle pre-boundary vs post-boundary correctly depending on the slot


### 2021-05-26

**nashatyrev** 07:58
If I got your question right then the `Union` was intended to handle this: 
```py
    Union [
        # Not yet confirmed competing headers
        List[PendingShardHeader, MAX_SHARD_HEADERS_PER_SHARD] 
        # Confirmed commitment
        DataCommitment
    ])
```
The intention was 
a) Immediately 'publish' the commitment as soon as it is confirmed (i.e. make it accessible via fixed path in the state tree). That could still be done with a dedicated rotating array though (not to be named 'pre-previous' or 'grandparent' in this case)
b) When commitment is confirmed get rid of unnecessary `PendingShardHeader` list for state size efficiency

**.vbuterin** 15:14
> Immediately 'publish' the commitment as soon as it is confirmed (i.e. make it accessible via fixed path in the state tree). That could still be done with a dedicated rotating array though (not to be named 'pre-previous' or 'grandparent' in this case)

**.vbuterin** 15:14
aaaah interesting

**.vbuterin** 15:14
that's definitely.... creative!

**.vbuterin** 15:14
I guess I can see the value of doing it that way

**.vbuterin** 15:15
So have a rotating array of some big size (eg. 1 eek or whatever) and then just clear the current and previous just in time to start refilling them?


### 2021-05-27

**nashatyrev** 09:02
Yep I believe this is the right interpretation. 
Though not quite sure why do we need such a big array size (1 week or whatever) while the original 'buffers' are just of 3 epochs size (current/previous/grandparent epochs)

**.vbuterin** 13:03
The reason I'm suggesting a big array is that if we want to have a `check_header_proof` opcode, then all the slots that headers need to be checked against would have to be in the state

**.vbuterin** 13:03
I guess the other option is sticking a Merkle proof into the proof

**.vbuterin** 13:04
But the problem there is that we don't want proofs to become invalid after one epoch


### 2021-05-28

**protolambda** 19:33
Implemented the proposed changes by <@!425567222635954178> , with some additions/imporovements here and there: https://github.com/ethereum/eth2.0-specs/pull/2455
- It's small reduction in line count
- It addresses some related issues (non-committees for shard/slot combinations)
- It makes merkle-proofs to confirmation data very direct (since the union selector asserts that it's confirmed)
- It unifies the pending and grandparent structures
- It reduces state-size (lists instead of vectors, just capture active shards)
- It looks more like a state-machine thanks to the union-selector.

**protolambda** 19:36
One thing though: how should slow confirmation of shard data work? I.e. if there is no `2/3` majority of the committee voting for the shard header? Previously it would mark the shard-data with the most votes as confirmed, but I'm uncertain if that's right. I can re-introduce that easily if necessary.

**terencechain** 19:47
If we don't introduce das in the first iteration, wouldnt that make 2/3 a hard requirement?

**protolambda** 19:48
<@!273808422753796097> what do you think about minimum shard data confirmation requirements?

**protolambda** 20:04
I implemented this functionality separately for now, for the new headers representation in the state; https://github.com/ethereum/eth2.0-specs/pull/2457


### 2021-05-29

**.vbuterin** 02:09
I was thinking to confirm the shard data with the most votes

**.vbuterin** 02:09
So the idea would be that in the >1/3 offline case it trusts the online majority


### 2021-05-30

**brockzillla5849** 04:55
Will shard data aka blocks sent to nodes be set up into different parts to be sent to validator client pool with the first validator that sends the info gets the reward? also do the validators vote on the first answer or is it picked by the quickest response like mining rewards the miner by being the first solution creating the block?

**.vbuterin** 14:43
The committee votes on the answer and ultimately the votes are decisive but I imagine most validators will just vote as soon as they see a block

**.vbuterin** 14:43
(remember that the only time when there are two competing proposals are:

1. When a proposer makes a proposer right on the boundary of "too late", so there is a conflict between the proposal and nothing
2. When a proposer maliciously makes two proposals, and gets slashed)


### 2021-06-02

**pipermerriam** 19:18
Can anyone validate/reject/contextualize the links that are being aggregated here for the CDAP program, specifically for sharding.  Are they still relevant?  If there are better reading materials, maybe you could comment as much in the PR: https://github.com/ethereum-cdap/cohort-zero/pull/39/files

**.vbuterin** 19:20
For PoS, would the beacon chain annotated spec be relevant?

**.vbuterin** 19:20
https://github.com/ethereum/annotated-spec

**.vbuterin** 19:21
Also this for sharding

**.vbuterin** 19:21
https://vitalik.ca/general/2021/04/07/sharding.html

**potuz** 20:12
I think a link to the specs themselves should be relevant for PoS
https://github.com/ethereum/eth2.0-specs
In particular the description of what changes with the merge I suspect will be the most relevant to your program. And both it is great in what are the changes to the beacon-chain
https://github.com/ethereum/eth2.0-specs/blob/dev/specs/merge/beacon-chain.md
And also the old research post by Buterin with the description is great (it is linked there in the specs) 
https://ethresear.ch/t/the-eth1-eth2-transition/6265
But also the proposal by <@!425572898787426305> and the documents that inspired the quick merge that is most likely going to happen
https://notes.ethereum.org/m9IX3OkkTveXCCOSzGkUiw
https://github.com/ethereum/eth2.0-specs/pull/2257


### 2021-06-04

**potuz** 11:02
Hello, I want to get in-depth acquainted with the theory behind data-availability and the sharding branch of the repo. But I am facing a little problem which is lack of language. Many of the introductory posts are written towards devs or coders and are very basic in their mathematical content but filled with jargon that I assume is basic for the CS oriented person.  As an example, the post by Vitalik:
https://vitalik.ca/general/2017/01/14/exploring_ecp.html
Sketches on very basic algebraic geometry, but has sentences like `And going up to quadratic is enough to let us work with deterministic threshold signatures` that require me to look everywhere to understand.  I would **highly** appreciate some help finding some technical documents for me to start reading. I already read in some detail `Kate, Zaverucha and Goldbert`,  but besides that and Vitalik's post above, I only read the documents linked in the repo, that is Dankrad's https://dankradfeist.de/ethereum/2020/06/16/kate-polynomial-commitments.html and https://hackmd.io/G-Iy5jqyT7CXWEz8Ssos8g 
What would you indicate to someone that knows nothing of cryptography besides the basics of RSA and ECC?

**lightclient** 13:35
<@755590043632140352> here are a couple of the more rigorous ones discussing DA I’m aware of
* https://arxiv.org/abs/1809.09044
* https://arxiv.org/abs/1905.09274

**potuz** 13:39
Thanks a lot, just browsing a little bit them it seems that those have much more CS jargon even. My problem is that I am not even a first year undergrad in CS so I feel that what I am requiring is perhaps an introduction to proofs, just to get used to the language. I think I'll grab something basic on Merkle trees and see what's the language that's being used there.

**lightclient** 13:48
have you read this FAQ? https://eth.wiki/sharding/Sharding-FAQs

**potuz** 13:58
I hadn't! thanks

**_tachyonic** 14:48
verkle tree

**potuz** 15:51
I rather start with the basics of  Merkle trees since I need basic Jargon anyway


### 2021-06-05

**Deleted User** 17:48
sharding has a small paradox because its meant to speed up the chain but because the chance of reorgs are likely higher you have to wait for more confirmations before you can reasonably safely work the transaction in question. but lets see 🙂


### 2021-06-06

**.vbuterin** 18:42
yeah, sharding definitely increases latency as a side effect of its increase to bandwidth


### 2021-06-07

**potuz** 12:08
Hi, the `reverse_bit_order(n, order)` of the current specs in https://github.com/ethereum/eth2.0-specs/blob/dev/specs/das/das-core.md  literally writes the integer `n`  in binary representation, using `log_2(order)` bits, and then reverses this list of bits. 
This does not match with the equally named recursive function in https://hackmd.io/G-Iy5jqyT7CXWEz8Ssos8g that I copy here
```
def reverse_bit_order(bits):
    if bits == 0:
        return [0]
    return (
        [x*2 for x in reverse_bit_order(bits-1)] +
        [x*2+1 for x in reverse_bit_order(bits-1)] 
    )
```
What does this latter one do?

**potuz** 12:28
Ahh nevermind, the latter is `reverse_bit_order_list(range(order))`


### 2021-06-12

**Deleted User** 13:55
it seems that sharding will inadvertently fix layer1 MEV because it loses its atomic composability


### 2021-06-13

**ghosts_in_the_code** 16:25
Block producers across shards may still find it profitable to collaborate and get atomicity

**ghosts_in_the_code** 16:26
Even if the cooperation incentives are maintained off-band


### 2021-06-23

**nashatyrev** 12:35
Probably a dumb question: what is the goal of using a _secret_ round key for custody bit calculation? 
To avoid piggy backing of custody bit by other attesters (validator dilemma) it seems that using a publicly available round key is enough. 
Is it just to mitigate custody bit calculation outsourcing?

**ralexstokes** 15:02
right, the round key should be secret, otherwise someone else (like infura) can manage the custody for you -- anyone who has this key other than the validator imposes counterparty risk to that validator and moreover, there are even slashing conditions around key reveal

**ralexstokes** 15:02
without this, the actual "custody" property of this construction would be a lot weaker

**ralexstokes** 15:03
validators can proceed to outsource custody of shard data under this game but they are certainly taking on a large amount of counterparty risk

**nashatyrev** 18:05
<@!539495253418180618> thanks for explanation! 
BTW what is the major drawback of custody outsourcing? Centralization? Weakening data availability guarantees? 
I mean why we aim to prevent it?

**ralexstokes** 20:16
yeah, all of the above -- if i can outsource my data custody then fewer distinct entities contribute to the data availability, so the system overall becomes weaker

**ralexstokes** 20:17
the proof of custody game is meant to incentivize validators to hold data relevant for consensus (the subtext being these nodes can also host/share the data on demand)


### 2021-06-24

**m.kalinin** 06:36
What is the incentive to keep that data after submitting the attestation?

**nashatyrev** 08:46
>  meant to incentivize validators to hold data
Agree with <@!425572898787426305>: from my understanding, the custody game at its current implementation may just 'guarantee' that validator _received_ the data. If a custody bit is correct no one would challenge validator to discover his data because challenge initiator would be slashed if looses. Thus validator may safely dispose the data right after custody bit calculation

**ralexstokes** 16:12
i'm not up to date on the latest spec but i believe this is handled w/ random chunk challenges

**ralexstokes** 16:13
so you may need to produce some chunk (along w/ a proof that it is correct) of the data under custody at any point during the custody period (which is distinct for each piece of data)

**ralexstokes** 16:14
i also believe we have moved to a "0.001 bit custody construction": https://ethresear.ch/t/a-0-001-bit-proof-of-custody/7409

**ralexstokes** 16:15
where basically you only need to sign a subset of the relevant attesations (and blindly signing all will result in a slashing)

**ralexstokes** 16:16
(although this is more about the incentives to sign in the first place and less about _keeping_ the data over time)

**nashatyrev** 16:41
Yep, I saw the mention in some paper regarding random chunk challenge from a block producer and it totally makes sense to me. Though I'm not sure whether it's in the current custody spec, may be just missed it there.

**ralexstokes** 20:27
https://github.com/ethereum/eth2.0-specs/blob/dev/specs/custody_game/beacon-chain.md#chunk-challenges

**ralexstokes** 20:27
https://github.com/ethereum/eth2.0-specs/blob/dev/specs/custody_game/beacon-chain.md#custody-chunk-response

**ralexstokes** 20:28
it isn't clear right now how/who produces the chunk challenges


### 2021-06-29

**brockzillla5849** 23:24
where is the chain being hosted?


### 2021-06-30

**brockzillla5849** 03:11
if yall wanna shard i can ask about letting that happen but if its gonna be a nightmare forget about it


### 2021-07-15

**seth_weidman** 12:19
Hey all, I loved the debate here: https://blockdebate.buzzsprout.com/767033/8842016-motion-security-is-about-maximizing-the-minimum-set-of-colluding-miners-anatoly-yakovenko-vs-dankrad-feist Dankrad did a fantastic job explaining ETH2. 
Is this an accurate set of "bullet points" comparing ETH2 to Solana, based on that interview?

Solana, it seems:

* Has a core set of “full nodes” which are constantly generating the proof of history and all listening to each other.
* It has a set of “secondary nodes” that simply “listen” to the proof of history chain generated by the other chains.
* The secondary nodes are thus dependent on the “full nodes” not colluding and having a mojority of them produce false transactions.

ETH2, by contrast:

* Will receive transactions and send them out to shards.
* Each shard will process the transactions and publish a fraud proof - some sort ot a hash that proves that a set of valid transactions were processed by that shard.
* If any shard receives an invalid transaction, it wll send reject it and possibly send some sort of message to the network that the transaction was invalid.
* If any shard publishes an invalid fraud proof, it will immediately be detected by the network.

**seth_weidman** 12:19
Thanks for helping me understand!

**seth_weidman** 12:20
<@!555483069038198827> - great job, and thanks for doing this debate!


### 2021-07-30

**nashatyrev** 15:27
Hey! Trying to understand `degree_commitment`. 
Didn't find anything besides validation in the spec 
```
    assert (
        bls.Pairing(body_summary.degree_proof, G2_SETUP[0])
        == bls.Pairing(body_summary.commitment.point, G2_SETUP[-body_summary.commitment.length])
    )
```
Is my logic correct: 
1. If the data has `k` points then the polynomial `p(x)` would be of degree `< k`
2. Max polynomial degree is `N`
3. To prove the `p(x)` degree `<k` we are committing to polynomial `q(x) = p(x) * x^(N - k)` (`q(x)` degree would be `<N`)
4. If `p(x)` degree is `>=k` then the above commitment is impossible as  the resulting `q(x)` would have degree `>N` (above max degree)

<@!555483069038198827> have I correctly reverse engineered the logic?

**nashatyrev** 15:31
Thus the `body_summary.degree_proof` is effectively `[q(s)]` ?


### 2021-08-01

**.vbuterin** 23:42
yep!


### 2021-09-08

**nashatyrev** 14:56
Thinking about the following DAS ForkChoice case: 
- suppose we have late (unhappy) shard header confirmation case (when < 2/3 of committee attested a shard header) 
- suppose the shard header gets confirmed on epoch transition (say at slot `N`) due to majority of votes 
- suppose DAS sampling fails for that shard header for some reason 
Due to the current DAS ForkChoice spec no blocks at the slot `>= N` could be considered as a head anymore since 'new dependencies' for any block would include the `DataCommitment` with unavailable DAS sampling. The ForkChoice appears to be stuck. 
Am I missing anything here probably?


### 2021-09-10

**nashatyrev** 12:47
Regarding DAS fork choice: I have an impression that ForkChoice should verify DAS for headers earlier: when they just appear in blocks. I.e. a block is only eligible for consideration in the fork choice when all shard headers in it are DAS available 

When DAS check is performed later (e.g. when header is confirmed) a bunch of iffy cases arises (including the one above)

**.vbuterin** 12:47
> - suppose the shard header gets confirmed on epoch transition (say at slot N) due to majority of votes

**.vbuterin** 12:47
The key thing is that an individual node should not accept a block as confirmed if it sees a majority of votes

**.vbuterin** 12:48
A node should only accept a block as confirmed if (i) it seems a majority of commits, and (ii) it personally has made a successful DAS check of the block

**nashatyrev** 12:51
I suppose under 'block' you mean 'shard blob' here?

**.vbuterin** 12:51
Ah yes, though also transitively a block: a node should only "see" a block if it has successfully done DAS on all blobs that the block has declared confirmed

**nashatyrev** 12:55
Yes, confirming shard blob in isolation works well as you described, but it is not mapped well to beacon block fork choice 'confirmation'.

**.vbuterin** 12:57
Why not?

**.vbuterin** 12:58
A shard blob is formally a dependency of a beacon block if that beacon block pushes that shard blob into the confirmed bucket

**.vbuterin** 12:58
In the same way that a beacon block's parent is formally a dependency of that block

**.vbuterin** 12:59
So the core principle is exactly the same as fork choice in hashgraph/DAG-style systems, where a block can have multiple dependencies that must be already accepted into the block tree for that block itself to be eligible for acceptance in the block tree

**.vbuterin** 13:00
Except here it's easier because the shard blobs themselves don't have dependencies of their own 😆

**nashatyrev** 13:10
At least the case I described above (the late pending blob header confirmation) has no explicit block 'guilty' for confirming a blob, thus ForkChoice just has no options to exclude anything from the block tree

**.vbuterin** 13:11
The block that's guilty is the first block where in the post-state of that block the blob is confirmed, and in the pre-state it's not confirmed

**.vbuterin** 13:11
Ooooh you're saying the under 2/3 case

**.vbuterin** 13:11
ok I think I see what you mean now

**nashatyrev** 13:11
It's epoch transition guilt 🙂

**.vbuterin** 13:12
ok this is actually an important bug in the current spec at least wrt its ability to long-term execute 😆

**.vbuterin** 13:12
One possible fix is to say "if all slots in epoch N are inactive, then the end-of-epoch confirmations at the beginning of epoch N are skipped"

**.vbuterin** 13:12
So the chain would get stuck for only one epoch, but then continue

**nashatyrev** 13:16
Even in optimistic case: when a block 'brings' just the last single attestation to confirm a blob with > 2/3 (say other attestations were included in earlier blocks), then assuming this block as 'guilty' for confirming a DAS unavailable blob doesn't look 'fair'

**nashatyrev** 13:17
> ForkChoice should verify DAS for headers earlier: when they just appear in blocks. I.e. a block is only eligible for consideration in the fork choice when all shard headers in it are DAS available 
<@!273808422753796097> what do you think on this option?

**.vbuterin** 13:17
I don't think of it as a moral judgement on the block, I think of it as just, that's the point of no return, so that's the point where the fork choice should get applied

**.vbuterin** 13:18
The problem I have with this approach is that it ends up putting a lot more pressure on the DAS mechanism

**.vbuterin** 13:19
Like, a malicious block producer could publish a block in weird ways (eg. making only 90% of the data available and causing a temporary disagreement between DAS query results)

**.vbuterin** 13:19
And this would cause the network to disagree for a few extra seconds, and hurt the fork choice for 1-2 slots

**.vbuterin** 13:19
Whereas with the current approach, the attestation gating ensures that you need an entire committee to be corrupted for such a thing to happen

**nashatyrev** 13:24
I think I see what you mean. Makes sense

**.vbuterin** 13:25
Basically, because DAS has its own risks, we want to give nodes as much time as possible to do the sampling, to reduce the chance that a DAS sampling result disagreement persists long enough to cause a temporary chain split. And so we want to delay making a DAS check a fork choice dependency until the last possible moment. And the last possible moment is... the block right before the block which admits that shard blob into the confirmed set (at which point it's irreversible)

**nashatyrev** 13:26
Is it an option just to remove the possibility of late blob confirmation (<2/3)? I.e. only >2/3 or blob is just not confirmed

**.vbuterin** 13:26
The reason why late blob confirmation exists is so that the chain can still do something useful in the >1/3 offline case

**nashatyrev** 13:27
It could just keep trying to survive in this case 😀

**.vbuterin** 13:28
Right, though I think we have made an explicit design choice to be not just safe but also live in the >1/3 offline case

**.vbuterin** 13:28
eg. it's a big part of the motivation for the whole hybrid Casper + LMD GHOST mess, instead of "just using a BFT algo"

**.vbuterin** 13:29
(not the whole motivation obviously, there's also the whole "support 1m+ validators" thing, but a big part)

**.vbuterin** 13:29
And so for that design choice to be a reality, it needs to also apply to sharding

**nashatyrev** 13:33
Got it. That makes things a bit more clear for me


### 2021-10-31

**ralexstokes** 13:44
i think a helpful way to think about it is that we want L1 to be the "ground truth" for what has happened on the network. we get this "ground truth" by the process of consensus. there is a bit of "timeliness" to the protocol in that in terms of *consensus*, validators only need a lens/focus/cursor over the *recent* state of the protocol

**ralexstokes** 13:44
part of the consensus outcome for validators on ethereum is that they will agree on the *availability* of some data (organized into shards but thats almost an implementation detail at this point)

**ralexstokes** 13:47
we design the consensus protocol such that you have crypto-economic guarantees towards trusting what the output of the consensus process is (e.g. my eth balance at block N is X wei) and these guarantees are the "security" "protecting" your on-chain assets.

**ralexstokes** 13:48
if you as a user are following the chain, then you can also follow this consensus process and know what is going on, along with everyone else

**ralexstokes** 13:48
and, if this is all you need to do, you don't need any history so far... and to that end i don't think we should view shards as "persistent storage"

**ralexstokes** 13:49
it is not sustainable for consensus nodes to hold such a persistent storage as it will just grow over time

**ralexstokes** 13:49
and there are certainly ongoing research efforts towards changing the guarantees of the network wrt history

**ralexstokes** 13:50
now, _separately_ to consensus, you may need network history for some reason, but i'd frame that as a separate question to the working of the consensus protocol

**ralexstokes** 13:51
one example i can point you to right now is r&d on the portal network, which is prototyping some ideas around decentralized network storage

**ralexstokes** 13:51
https://github.com/ethereum/portal-network-specs


### 2021-11-01

**ralexstokes** 11:45
a rollup operator will likely have all of their own chain state (including the L2 blocks) locally

**ralexstokes** 11:45
if there are several operators and there aren't more efficient ways to get the data then yes you can find nodes on that shard's subnet and sync the latest from them

**ralexstokes** 11:46
i expect blobs to be available for at least as long as the extent of the proof-of-custody game

**ralexstokes** 11:46
which is on the order of weeks, not days

**ralexstokes** 11:47
not even just validating nodes, even *full* nodes will want to also take part in the DAS

**ralexstokes** 11:48
so one thing i would like to see in the first consensus fork after the Merge is the addition of an opcode to provide the latest beacon state root `BEACONSTATEROOT` or something like this

**ralexstokes** 11:49
from there a rollup contract at L1 can verify some L2 block (as calldata) via some state root -> shard header root -> shard data inclusion proof

**ralexstokes** 11:50
no worries, you are asking all the right questions! there is certainly still some design space to explore here to figure out how to best fit all the moving parts together

**yblue19** 22:00
Hi folks. I'm new to Eth. I have a question about sharding. I read through this and a few things are not that clear to me. https://ethereum.org/en/eth2/shard-chains/ Let's assume we are talking about the "State execution not needed" case for simplicity. 1) what's the sharding "key"? do we automatically shard transactions by transaction_hash? from address? to address? or entirely manual? 2) can a transaction be executed cross multiple shards? 

Just by reading the document it feels to me like manual: let's say agree arbitrum on shard 1, optimism on shard 2, dydx on shard 3.. and cross shards are not supported. is that right?


### 2021-11-02

**ralexstokes** 08:35
sounds about right

**ralexstokes** 08:36
the first deployment of sharding will not have any execution -- so users of the shards will just post a sequence of bytes when they need to post data to some shard

**ralexstokes** 08:36
validators in the system propose shard blocks and other validators confirm those shard blocks are available

**ralexstokes** 08:37
if i know some data is available then i can do things like e.g. build a rollup on top of it

**ralexstokes** 08:38
so yeah you can imagine arbitrum, optimism, etc. will post L2 blocks as shard blobs which are confirmed by the L1 validators

**ralexstokes** 08:38
these L2 sequencers will follow the L1 consensus to know what has been confirmed (i.e. letting them compute the latest L2 state)

**ralexstokes** 08:39
details of the networking are still to be determined but any user of a shard should be able to get any data onto any particular shard and it won't really matter as long as that user can track which blobs are where

**ralexstokes** 08:40
e.g. arbitrum posts to shards 1, 2, 7, optimism posts to shards 4, 5, 6, dydx posts to shard 2 but just in a different part of the shard chain than arbitrum (note: users can even share a given shard block, they don't need to be in distinct shard blocks)

**ralexstokes** 08:41
there is no higher-level structure like a "transaction hash" or a "addresses" so you don't need to worry about sharding on those "keys"

**ralexstokes** 08:41
and bc there is no execution  we don't have to worry about the complexities of cross-shard execution (kind of the point to go for data sharding before execution sharding)

**ralexstokes** 08:42
so its better to think about the shards as just a uniform data layer that applications can use for availability

**ralexstokes** 08:43
there will be details/mechanics to resolve like which data gets into which shard at which block but at this point it is more just like "punctuation" that a user of the shards doesn't really need to worry about


### 2021-11-03

**yblue19** 01:25
Thanks for the information. Is there document that I can read more?

**yblue19** 01:29
Technical details, roadmap, etc..

**chair1233** 14:23
Could someone help me understand the concept of shard blobs please? So at a high-level, it's my understanding that for every slot there is a proposer on each committee which corresponds to a shard. That proposer then broadcasts the shard blob, which contains the signatures from the majority of the validators in the committee as well as the shard header, which stores some information about the current state of the shard. The following is the part I'm less sure about: From there, all the validators on the network vote on which shards attestation to include in the beacon chain block and if it gets 2/3 of the votes then it is included. Can multiple shards be included in one block? Or are they constantly competing to be included in the block? If so, how do we ensure that a shard header will be included in the block if 64 shard blobs are being proposed every slot?

**chair1233** 14:31
From the annotated spec "In the normal case, each shard can be crosslinked into the beacon chain once per slot" So that means each slot contains a link to all 64 slots? How is this possible? Is there some aggregation of the shard blobs from each committee to form a beacon block?


### 2021-11-04

**dtb_** 02:17
each block can contain *up to* 64 crosslinks (i.e., can be empty) through a similar attest+aggregate mechanism using beacon chain committees plus data availability sampling (DAS) -- every slot has beacon chain committees assigned to different shards to crosslink in beacon blocks. each validator in a beacon chain committee provides an attestation to both beacon chain block and a shard blob for their assigned shard (where the shard blob is bundled by a blob builder and chosen by a randomly selected, shard-specific blob proposer). there's also a subset of a beacon chain committee's validators used to aggregate attestations (beacon block & shard blob roots, etc.) for beacon block proposers where inclusion follows the same 2/3 & consensus logic. here's vitalik's explanation (re-posted link from above) & the sharding-specific specs for more details: https://hackmd.io/@vbuterin/sharding_proposal#How-does-sharding-work-on-the-P2P-layer & https://github.com/ethereum/consensus-specs/blob/dev/specs/sharding/beacon-chain.md#updated-containers & https://github.com/ethereum/consensus-specs/blob/dev/specs/sharding/p2p-interface.md


### 2021-11-14

**Deleted User** 01:03
To what level, if any, does data sharding reduce composability when transacting on the base layer? I’d imagine it’s not as damaging as sharded computation.


### 2021-11-15

**ralexstokes** 15:03
right there isn't anything to compose if you only have data shards

**ralexstokes** 15:04
if you have a robust L2 you can even have "more" composability as a single rollup could publish data to multiple shards in one go -- so could imagine something silly like executing a huge route of swaps across uniswap w/in one rollup block


### 2021-11-18

**_prefontaine** 08:55
In a sharded chain, validators commit transactions to specific shards. Are validators forever assigned to one shard, or do they ever get reassigned? For example, what happens if a validator is online, goes offline for a while (1 year let's say), then comes back online. Does it still commit transactions to the same shard as before?

**pietjepuk** 09:34
What article/post are you basing your questions on? My understanding of how shard might work in Ethereum is that _users_ choose what shard to publish transactions to. Validators are assigned to random committees, and the shard that a validator has to attest to changes over time. That "shuffling/randomizing over time" part is implied by a statements like _"They may get lucky once in a while by random chance, but only if they control a very large fraction (> 1/3) of all validators."_ , so not entirely sure about that.

Check out https://github.com/tvanepps/EthereumDiscordGuidebook/blob/main/README.md#sharded-data for an overview of sharding docs if you haven't yet


### 2021-11-19

**_prefontaine** 08:21
thanks -  I was going off of this https://near.org/blog/the-authoritative-guide-to-blockchain-sharding-part-1/

**pietjepuk** 08:25
That one also says that validators will be shuffled randomly from shard to shard. (Under "Validator partitioning and Beacon chains")


### 2022-01-11

**joshuaisbuilding** 15:00
https://github.com/ethereum/ethereum-org-website/pull/5037/files

**joshuaisbuilding** 15:00
Can I get some input on changes made in this PR 🙏

**joshuaisbuilding** 15:03
My understanding is that with cross-shard execution things like cross-shard account balance/smart contract are abstracted away — so with that in mind this change seems potentially misleading/confusing.

**ralexstokes** 23:17
things don't necessarily get abstracted away

**ralexstokes** 23:18
abstraction or not, they exist and dealing w/ them is a large part of complexity that drives us towards a simpler solution like "data sharding" and not having execution on the shards


### 2022-01-18

**chaserxy** 02:22
should I treat that as the abandonment of the plan to have execution shards?

**ralexstokes** 02:30
no


### 2022-02-13

**.vbuterin** 21:56
short/medium term abandonment; long term (at the earliest once we have a good zk-EVM) execution shards are very much an open option


### 2022-02-25

**spartucus** 02:47
Hi Vitalik, when you do Q&A discussion in 02/14 workshop, someone asked a question about cross-rollup synchronous,it seems like you have some thoughts of cross-rollup communication, I'm curious about your thoughts on that? Reference: https://youtu.be/e9oudTr5BE4?t=6994

**lightclient** 16:50
<@!657416424062582784> he's also written a fair bit about this over the years on ethresearch under the topic "cross-shard": https://ethresear.ch/search?expanded=true&q=cross-shard%20%40vbuterin


### 2022-02-28

**spartucus** 02:08
That's great, thanks!


### 2022-03-04

**djrtwo** 15:21
Please use this channel to discuss the recent "shard blob transactions" proposal
https://github.com/ethereum/EIPs/pull/4844


### 2022-03-10

**protolambda** 15:18
The engine API options for EIP-4844 to retrieve blob data:
1. First the CL asks the execution payload with `getPayload(payloadID) -> ExecutionPayload`, then it retrieves all blobs with `getBlobs(payloadID) -> {kzgs: []KZGCommitment, blobs: []Blob}`
2. First the CL asks the execution payload with `getPayload(payloadID) -> ExecutionPayload`, then it scan the `execution_payload.transactions` for those of `BLOB_TX_TYPE`, extracts the `versioned_hashes`, and calls `getBlob(payloadID, versioned_hash) -> (KZGCommitment, Blob)` to retrieve everything
3. Change `getPayload` to `getPayloadAndBlobs(payloadID) -> {payload: ExecutionPayload, kzgs: []KZGCommitment, blobs: []Blob}`, i.e. bundle everything in a single response

1. Seems good because it doesn't break `getPayload`
2. Is quite extreme, high-overhead, but does key every blob individually. Assuming the EL is pruning the blobs afterwards, I do expect it to keep them bundled, so this keying by versioned hash does not really help.
3. Is super simple, and least amount of overhead, but involves a breaking change

cc <@!363800010518822915> <@!607055410104500244> what do you think, what do you prefer in your prototypes? Also cc <@!291925846556540928>; I'll open an engine APIs PR with the best option, likely formatted as a feature-dir type of thing there too.

**terencechain** 15:22
Agree. No on (2). I like (1) for the short-term prototype and (3) for the long-term

**realbigsean** 15:58
This is good with me


### 2022-03-14

**protolambda** 15:54
https://hackmd.io/@protolambda/eip4844-meta
New EIP-4844 meta spec to help everyone find all the resources

**timbeiko** 19:49
<@!415548822983278593> re: 

> btw, could be interesting to explore if this could possibly be solved by a market / pricing mechanism: have txs specify the availability time & pay proportionally for it. expose it in the EVM, so L2 management contracts could enforce minimum availability time.
> if that seems at all feasible, we could trivially make 4844 forward compatibly by introducing an additional TTL opcode that for now just statically pushes 3 weeks (or whatever we end up with) on the stack

I think this is interesting, and I would assume that if we eventually want to do this, whatever we hardcode today should be expected to be a lower bound in the future, otherwise we'll be in the situation where things have relied on it, even though we told them not to

**timbeiko** 19:50
One thing I like a lot about these types of constructions is giving users the flexibility to pay ETH to have the network store things forever (and reduce their dependencies) or (likely by default) manage things out of band

**ansgar.eth** 19:51
not sure I understand the lower bound point: L2s that want to use 4844 could just include a "require TTL >= 3 weeks" check, then their system would be safe, even if at some point later we allow for shorter TTLs

**ansgar.eth** 19:51
or are you saying it is unrealistic to expect they would remember to add that check?

**ansgar.eth** 19:51
it seems like the number of L2s is small enough that we could just manually make sure they do that

**protolambda** 19:52
The problem is that fees right now are adjusted for the price at inclusion-time. This is for a short-lived piece of work. And why permanent state-storage is so broken. If we have a dynamic time for blobs to live (i.e. some expiry time, paid for in advance), I'm afraid it becomes more broken the higher the max bound is.

**ansgar.eth** 19:53
right, that is certainly a concern. the nice thing is that with an initially hard-coded TTL we would only commit to always allowing at most that TTL

**ansgar.eth** 19:54
but that could then be an argument for keeping a relatively low TTL cap

**timbeiko** 19:54
ah, that makes sense, yes. I guess there is no case of an unupgradeable contract which would break if TTL was less than 3 weeks

**ansgar.eth** 19:55
right, we would of course have to make sure that 3 weeks would always remain an allowed TTL, later on introducing a 2 week cap would break all these contracts

**ansgar.eth** 19:56
but we already wanted to give blobs their own fee market, so I think this is one of the aspects that should be part of the relevant considerations there (sorry, that comment was again in reference to Proto's point about paying for future services)

**protolambda** 19:57
If the TTL was very low, and costs were cheaper, does that also increase the blob throughput? Each Blob uses a constant amount of bandwidth, regardless of TTL

**ansgar.eth** 19:59
right, so this only makes sense if the final mechanism is able to constrain both bandwidth and data-guaranteed-available-at-any-point-in-time to whatever limits we want to set

**ansgar.eth** 19:59
not sure yet that works, but interesting enough to explore imo

**protolambda** 20:00
I think storage is very cheap compared to bandwidth in blockchains.

**protolambda** 20:00
Still needs to be bounded, but the difference between 2 weeks and 3 weeks might not matter much compared to increase/decrease in blob size


### 2022-03-17

**trent_vanepps** 16:57
<@!851595749581127740> re: your question for FAQs

- how much will 4844 increase disk/ bandwidth requirements for validators? ie. are there centralizing concerns for block producers?

**liamethereum** 17:14
I think the "security considerations" section of the EIP answers this reasonably well. Do you agree?

**liamethereum** 17:16
Potential good FAQ: "How does this relate to EIP-4444?"

**liamethereum** 17:20
For that one tbh I'd appreciate if someone else wrote an answer; I haven't spent as much time on 4444

**dzack23** 17:29
More generally,  something rollup data availability guarantees, now vs. with 4444 vs with 4844  (as Karl suggested elsewhere)

**dzack23** 17:29
Also something about the trusted setup situation would be good for the FAQ

**ralexstokes** 17:33
re: 4444, not sure we need to call out on FAQ until it is actually a frequently asked question -- but either way the short answer is that 4444 has a similar philosophy around history guarantees although the 4444 window will be *much* longer than the blob window (by design)


### 2022-03-18

**timbeiko** 13:45
Well done on the EIP website! https://www.eip4844.com/


### 2022-03-21

**yperbasis** 09:42
Is there definite buy-in from L2 of EIP-4844?

**timbeiko** 15:25
<@!583892532644151312> Optimism is leading the implementation, so I’d say yes from ORs, but I’m not sure how much ZK teams are aware/involved. That said, I saw in one of the documents about it that some things were designed to be friendlier towards ZK rollups too

**tokey1475** 16:24
I think it would be helpful to more concretely address the sustained bandwidth implications.  This came up for 4488 and I don't recall it being addressed.   I realize its difficult to address concretely without trying to predict the avg size of blocks with/without the EIP, but if 4844 has the potential to 10x+ network data usage, it is a concern for nodes with data caps.


### 2022-03-22

**edfelten** 17:38
The Arbitrum team supports EIP-4844 and has been talking with the community about how to implement and use it. We'll be writing more about this....


### 2022-03-26

**taulepton_** 01:06
<@!552133098075193354> <@!583892532644151312> ZK will also benefit massively from EIP-4844.  On-chain DA will be a fraction of current price, this is great for rollups.  The reason I don't think we are hearing lots of noise from zk teams is because many of them use off-chain DA solutions like DA committees.  I'm planning to build out a L2 rollup platform that uses blob data in the not too distant future 🤞


### 2022-03-30

**chaserxy** 02:11
how would you define "good"?


### 2022-04-10

**.vbuterin** 06:32
Works, has some kind of sensible approach for how proofs could be generated (if proving takes 12 hours or whatever on a single machine then this would of course be required), and has been security-tested and well-understood


### 2022-04-14

**frozenfire.eth** 23:59
Are there any estimates about how computationally expensive converting blobs to KZG commitments is likely to be? Is there any likelihood that, on minimal beacon node hardware, the process of doing so would ever become a bottleneck?

If such a problem might occur, would it be worthwhile to start looking into how beacon node operators might need to plan for that, such as with hardware acceleration through attached FPGAs?


### 2022-04-15

**.vbuterin** 00:16
It's an elliptic curve fast linear combination

**.vbuterin** 00:17
So, at realistic block sizes equivalent to around ~1/10 ECMUL per 32 bytes

**.vbuterin** 00:17
So around 10 us per 32 bytes, or 300 ns per byte?

**frozenfire.eth** 18:05
I'm fairly out of my depth on this, working my way in, but how does that relate to the stated disadvantage in this document:

https://notes.ethereum.org/@dankrad/new_sharding

>Compute KZG proofs for 32 MB of data in ~1s. This requires a 32-64 core CPU. I think a machine that is capable can be built for <5,000$, proof of concept to be implemented. According to conversations with Dag Arne Osvik, it’s likely possible to do this on a GPU much cheaper

**frozenfire.eth** 18:08
Does that only become an issue when PBS/full sharding becomes a thing?


### 2022-04-29

**.vbuterin** 08:31
For proto-danksharding, this is not a concern at all

**.vbuterin** 08:31
For full danksharding, yes, either block producing nodes have to be specialized, or we need distributed block builders

**potuz** 11:50
I'm looking for estimates in bandwidth increase with 4844, are there some available? I see that the blob is targeted at 1MB per slot, but it's not clear to me about how many times it will have to be uploaded to peers. Assuming just one download and two uploads per slot it adds 2Mbps of bandwidth to validators


### 2022-05-06

**djrtwo** 16:06
naively, 1MB blocks will be subject to gossip amplification factor

**djrtwo** 16:06
episub and/or tuning announcement vs download might help reduce the amp factor

**djrtwo** 16:07
I wrote up some notes on DAS requirements and the various tools to explore 
https://notes.ethereum.org/GXEonbG3SQayOfsZ91GJ6Q?view


### 2022-05-13

**liamethereum** 02:38
As <@552133098075193354> mentioned (and <@420951281910284289> has been advocating for ...), let's move technical 4844 discussions into here and out of Telegram so give more people visibility into what's being discussed 🙏

**daniellehrner** 09:56
Is there any timeline for 4844? Are there for example plans to include it in Shanghai?

**liamethereum** 14:33
Yeah that is the current objective. We're going to do our best to get production-ready implementations and analysis done to help others understand and test it. Trying to avoid distracting anyone from The Merge right now which is P0 for Ethereum, but generally that's the goal 🙂

**jessepollak** 17:53
Hi all - Jesse from Coinbase here, going to bring in a few folks on our side who are interested in collaborating to support EIP-4844.

**john.p.cb** 18:08
Hi all - John here from Coinbase. As <@561275259454619659> mentioned, I'm happy to collaborate to support EIP-4844

**jessepollak** 18:08
Also just to set context here - we're going to start small and build up, we haven't officially allocated resources to this at Coinbase just yet, so this will be motivated folks nights and weekends.

**donaldinho.eth** 22:24
Hi all. 
Don from Coinbase here too. Excited to see where we can help out


### 2022-05-14

**arpit.srivastava0309** 04:05
Hi All, Arpit from Coinbase here too.I am happy to collaborate and support EIP-4844.

**liamethereum** 18:39
👋 hey everyone!

**liamethereum** 18:40
Relevant panel from yesterday with some notes on 4844 and sharding in general: https://www.youtube.com/watch?v=N5p0TB77flM

**protolambda** 19:07
Hey everyone, thank you for the support! The current open tasks to get to a testnet are:

- Implementing the latest optimization (bring blob verification from 40ms to <4ms):
    - Review EIP-4844 optimization technique (from devconnect workshop discussion and prior ideas from Dankrad): https://github.com/ethereum/EIPs/pull/5088
    - Port over the above optimization to the consensus-specs (for fast verification of synced blobs in the network layer)
    - Implement the above optimization in the Geth prototype (https://github.com/protolambda/go-ethereum/pull/1)
    - Implement the above optimization in the Prysm prototype (blocked by consensus specs update)
- Transaction fee parameter improvement:
    - The spec can has an over-simplified fee, as well as a more complex fee. This should be unified in a simplified and more general fee structure, to reduce complexity and also be more useful in L2 contexts.
    - The prototypes currently implement the simplified fee payment for data, but this is not viable for production.
- Finish implementation of blobs-sidecar sync in Prysm prototype; serve blobs by range from db, and request missing blobs for span of required blob data (a backfill process after regular beacon sync)
- Add new API endpoint to Prysm to read the blobs from storage (blobs sidecar keyed by beacon block root, slot)
- Rebase Geth prototype on latest Merge work
- Rebase Prysm prototype on latest Merge work
- Continue compatibility testing between updated Prysm/Geth prototypes
- Set up a testnet with the above prototypes (primarily devops work)

**protolambda** 19:07
And when a tesntet is ready:
- Modify L2 implementations to try out the scaling on above EIP-4844 testnet. Optimism will definitely work on this, other L2s are welcome too (we need to ship the above testnet first though).
    - In general this means that rollups that want to experiment need to adapt their way of deriving L2 blocks from L1 data. Instead of scanning transactions for calldata input to the rollup, it should scan for referenced blobs, and load them via API from Prysm.
- Build/Extend tooling for testnet:
    - We have some tooling to build blob txs as a user for testing, see https://github.com/asn-d6/blobbers but we can extend this (e.g. better interface to pick data and sign a full blob tx to submit to the tx pool)
    - Visualization/Indexing: any tooling to track the blob data nicely, like a block explorer, but just for raw L2 data

Once the above optimization and fee parameter improvement lands in specs+prototypes I think we can move the EIP from "draft" to "review" status.

And then to get to a testnet we'll primarily have to work on the Prysm prototype to be ready.

**timbeiko** 19:19
> And when a tesntet is ready:
At this point, it also makes sense to start looking at non-Geth/Prysm prototyping.

**timbeiko** 19:19
If people do have experience with other codebases and want to get started even earlier, that's good too. There are a lot of learning going from a single to multi client implementation.


### 2022-05-15

**ralexstokes** 19:29
i would like to consider a small modification to 4844 so that it exposes the underlying BLS curve arithmetic as precompiles, rather than the currently monolithic "point evaluation" precompile (cf. `verify_kzg_proof` in the EIP spec)

**ralexstokes** 19:31
the downside is expanded scope and corresponding requirements for more testing, review, etc.

but on the upside we will have something like EIP-2537 which has been "almost to mainnet" for some time and unlocks a lot of use cases around both consensus layer (e.g. more staking pool designs) and zk rollups (which can use the more secure curve over the existing altbn256)

**ralexstokes** 19:32
the underlying code will already be required for 4844 so this is mainly about exposing the logic via the 4844 interface, rather than adding new functionality


### 2022-05-16

**sky.cactus** 03:08
I wonder if it would help with client diversity if the developers implemented new features in other clients first, rather than Geth first?

**sky.cactus** 03:08
I'm not sure if Geth's usage within the core dev community is driving user adoption or not.  🤔

**ajsutton** 03:18
I don't think it's a simple answer here.  On the one hand when people default to prototyping on the majority clients those clients wind up with "free" development and all the other clients have to play catch up. That means the design tends to suit the majority client better and the majority client dev team winds up with more time available for optimisation/other features etc rather than just trying to keep up with specs.

However, when it is the core team doing the prototyping work then that's just them contributing to the ecosystem like all clients do (which works well because we often have different focusses so prototype different stuff and Ethereum as a whole advances faster).

So generally yes it would be helpful if researchers/non-client-developers used minority clients for prototyping more but it also depends on whether the client team has the bandwidth/priorities to give them the assistance they need at that time (plus preferences for languages etc). I'm not sure it makes enough of a difference in final adoption to be worth much advocacy.

**sky.cactus** 03:20
Excellent insight.  I hadn't considered that, but I agree.

**protolambda** 03:44
Geth has a reasonably accessible design (i.e. no complex db/sync access patterns, lots of forks, tests and well documented code), and Golang is quite popular too. I don't think we should be surprised it's used for prototyping so often. I like the other clients too, and would like to support them in the testnets, but the story is different there. In general there needs to be some momentum to create more forks/prototypes with other clients to build that non-client-dev expertise in the codebase before large EIPs will start with something else than Geth. And Prysm is there in the list because the team is a relatively active contributor to the EIP / sharding roadmap (which is a good thing, all clients should be encouraged to experiment with new ethereum things), no EIP-4844 author touched it. I would be happy to include any other client that has the bandwidth to bridge the gap between technical outsider and client-dev.

**sky.cactus** 04:50
Nethermind has a plugin system, which makes adding features quite easy.  I'm surprised no one uses it.

**asn_d6** 09:50
Hey Alex. I've heard this request before and in some ways it makes sense. Can you please expand on the downsides part (since I think the upsides are pretty clear)? How much additional design/engineering overheard do you think it's gonna be? Thanks!

**ralexstokes** 15:58
it would depend on what we want to expose but in the limit we just say EIP-2537 is a dependency for EIP-4844

so everyone has to add those precompiles, test them, etc

we could still have the single precompile for `kzg_verify` and it can call out to the 2537 precompile implementations if it made sense

**ralexstokes** 16:00
if anyone is strongly against this then i'd like to hear about it

otherwise i may bring this to ACD for a temperature check once we return to more seriously doing shanghai planning

**timbeiko** 16:29
In my experience, championing 1559 with Besu, I think it's more or less "marketing" early on for the minority client team, but from the EIP champion PoV, it's more about making sure the spec works with >1 codebase, which means you will need to use at least one more client 🙂

**timbeiko** 16:31
it definitely does make sense to discuss at some point on ACD. I would also suggest not coupling them too quick because there is a world where we have either of 4844/2537 in Shanghai and not the other

**ralexstokes** 16:32
thats certainly a path forward

**ralexstokes** 16:33
if we ship 4844 and don't have BLS arithmetic exposed then i will wonder if there is a way to emulate BLS signature verification using KZG point verification

**ralexstokes** 16:34
i think you could start to do some polynomial math and get the result you want but i'm not a cryptographer

**ansgar.eth** 16:34
Unrelated question: is there any case for not unrestricting the max blobs per tx to the same as per block? mempools are of course still free to have size restrictions for gossip, but seems unnecessary to enforce that on the consensus level. am I missing anything?


### 2022-05-17

**bridge-bot** 00:21
<pjickling> ok, bridge is up

**bridge-bot** 14:03
<recklessengineer> Thanks @pjickling!

**djrtwo** 14:37
yeah,  I don’t see an issue, I think gossip rules can restrict safe TX networking limits


### 2022-05-24

**bridge-bot** 11:25
<asn_d6> Wrote a post with @adietrichs on aggregated verification of EIP-4844 blobs: https://github.com/ethereum/EIPs/pull/5088#issuecomment-1135788024

Questions welcome!

**bridge-bot** 11:26
<adietrichs> To be clear, that was all George writing it. We just worked through the math together 🙂

**bridge-bot** 14:51
<ralexstokes> this may be getting too deep into the weeds but why do you use multiple powers of `r`, rather than just use a single `r`?

i'm guessing if don't use powers of `r` then the result is not an actual polynomial?

**bridge-bot** 14:51
<ralexstokes> (e.g. each row `i` is combined w/ `r**i`)

**bridge-bot** 14:54
<asn_d6> hmm. that's how the random linear combination things usually works. you basically want all the random factors of the linear combination (the powers of r in our case) to be unpredictable so that an adversary cannot do evil things. evil things could include stuff like "make commitment C_2 be the inverse of C_1" such that it cancels out in the lincomb (this is an outrageous implausible example). that attack couldbe possible if all the random factors are the same (a single `r`).

**bridge-bot** 14:54
<gakonst> Cuz you need a random linear combination of all elements?

**bridge-bot** 14:54
<gakonst> right

**bridge-bot** 14:55
<asn_d6> i actually tried to find and cite a blog post or something that cleanly explains random lincombs for proof aggregation and i didnt find something nice.

**bridge-bot** 14:55
<asn_d6> so your confusion is definitely reasonable

**bridge-bot** 14:56
<asn_d6> for another example see `Groth16 Aggregated Verification` section in https://research.protocol.ai/blog/2021/snarkpack-how-to-aggregate-snarks-efficiently/

**bridge-bot** 14:59
<adietrichs> Basically the intuition is that checking the one combined proof is supposed to be equivalent to checking each individual one separately. If the relative weights of the commitments to each other would be predictable, you could construct fake data where the deviation of the individual blobs from the correct ones is constructed so that in the aggregate it cancels out and the check passes

**bridge-bot** 15:05
<ralexstokes> i hear you but in that case it seems like you need N different random scalars for N elements

I could still compute “adversarial inverses” in the “r, r, …” case as I could in the “r, r^2, …” case

I’m assuming the powers scheme is resistant to such attacks bc it is used widely and i’m just missing something g

**potuz** 15:10
In the linear case you could make it vanish for all r, but not in the polynomial case

**bridge-bot** 15:11
<adietrichs> > <adietrichs>  I think (really not an expert) using powers of one value is just a quick way of generating linearly independent scalars. You do indeed know that they will have this multiplicative property, but that doesn’t help with manipulating the sum in a predictable way. (re @ralexstokes: i hear you but in that case it seems like you need N different random scalars for N elements

I could still compute “adversarial inverses” in the “r, r, …” case as I could in the “r, r^2, …” case

I’m assuming the powers scheme is resistant to such attacks bc it is used widely and i’m just missing something g)

**bridge-bot** 15:15
<gakonst> Forwarded from pratyush795: The reason why is because a univariate polynomial of degree d has at most d+1 roots. Assume the linear combination sums to zero, and let the elements being combined be a_i. Then the polynomial a_0 + a_1•x + … + a_d x^d is zero at the random challenge r with probability at most d/|F|, where F is the field.

Since r is chosen randomly after the a_i’s have been committed, it’s independent of them

**bridge-bot** 15:16
<gakonst> (Slightly more formal explanation from Pratyush)

**bridge-bot** 15:20
<gakonst> Forwarded from pratyush795: You can take many independent r’s, that’ll get you the same result but via the Schwartz-zipper lemma

**bridge-bot** 15:28
<amvlasov> Getting multiple challenges is usually trickier than just getting powers, but both will work


### 2022-05-31

**yahgwai** 15:01
What are the methods for increasing data throughput of danksharding?

If the coding remains 2D, increasing the size of either rows or columns would result in a linear increase in the amount of work done by each validator. Also, plotting this function: https://notes.ethereum.org/@dankrad/minimum-reconstruction-validators shows a linear relationship between area (n^2) and number of validators. So an increase in area would have a linear increase in work done by each validator, and a linear increase in number of validators which is an O(d^2) increase overall. 

Another option would be to add more data as planes in a 3rd dimension (but validators still on sampling in 2 random dimensions) then more data can be added without increasing the amount of work done per validator. The total number of validators required also seems to be linear w.r.t to volume. So the overall increase by adding a 3rd dimension would be a O(d) increase in work done by the system - which is good. However adding a 3rd dimension increases the redundant data ratio from 1:3 to 1:7, meaning that for every piece of data the block producer would need to propogate more data. 

Are there other ways to increase data throughput? Ideally an increase in throughput would only correspond to a linear increase in work done by the system, and wouldn't adversly affect other resources like bandwidth.

**bridge-bot** 18:27
<dankrad> This does not seem quite accurate. A linear increase in the data would case an sqrt(n) increase in the side length of the square

**bridge-bot** 18:27
<dankrad> But this is for 4844 so this discussion is off topic here

**bridge-bot** 18:29
<protolambda> <@555483069038198827> this telegram group is being bridged to the sharded-data discord channel, so it’s not really off topic

**ralexstokes** 18:32
(sorry i fat fingered the audio record in telegram)

**bridge-bot** 18:34
<amvlasov> Is there a plan to have stricter implementation requirements for 4844? E.g. some trivial precomputations for miller loop due to fixed G2 point can have another 15% I believe

**bridge-bot** 18:35
<dankrad> > <dankrad>  I'm going by the title of the telegram group (re @protolambda: <@555483069038198827> this telegram group is being bridged to the sharded-data discord channel, so it’s not really off topic)

**liamethereum** 18:37
Sorry for the confusion. Changed name of Telegram group to clarify.


### 2022-06-01

**yahgwai** 08:13
<@555483069038198827> yeah, true. So individual validators may be able to keep up with sqrt(d) even as d gets large. But the system as a whole would be O(d^3/2), wouldn't that mean that the security budget/issuance would also need to be O(d^3/2)?


### 2022-06-02

**timbeiko** 21:22
Would there be appetite from folks here for a 4844 community call, say, two weeks from now (June 17, 14UTC)? There are a lot of diff groups looking into this, and it might be good to have a public call to share the progress across teams and align on the open questions regarding the EIP


### 2022-06-03

**radekkapka** 10:04
Hi there, I have a pretty simple question. If we want to reconstruct sharded data, which is encoded as `m` shard blobs in `m` KZG commitments, then we need `m*k` samples in the naive solution. So far, so good. In the 2D KZG scheme, if a validator observes rows, then it still needs `m*k` samples for reconstruction. Where is the benefit here? What can be done with the 2D scheme that is not possible with the 1D scheme?

**potuz** 11:57
It's not the same number of samples. The 2D scheme requires more samples per blob, more than twice since in the 1D scheme an attacker needs to make 50% of the blob unavailable while in the 2D scheme it needs only 25%, so validators need to check that 75% is available. However, the difference is that in the 1D scheme you need to do this on every shard, giving you an extra factor of 64 (assuming 64 shards) while in the 2D scheme the full block is sent at once


### 2022-06-04

**jessepollak** 16:15
Yes, let's do it!


### 2022-06-06

**radekkapka** 08:19
Well. couldn't we just extend the blob without extending commitments, i.e. perform a 1D scheme o a non-sharded blob? Then we would need only 50%

**timbeiko** 16:34
Cool - I've put together a draft agenda here: https://github.com/ethereum/pm/issues/543 

Feel free to add comments/topics to it. I'll post the zoom link here before the call. If anyone wants a calendar invite, please send me a DM with the email to add 😄


### 2022-06-07

**jessepollak** 01:22
Awesome - also tagging in <@918333659327655968> who is going to be leading efforts from the Coinbase side.

**protolambda** 15:56
EIP-4844 update:
After some review of applications and discussion with authors it looked like no L2 actually plans to use the blob-verification precompile. The other precompile, aka point-evaluation precompile, to proof a single value is part of a blob, is sufficient for the ZK rollup construction proposed in the EIP/docs so far, as well as optimistic rollups with an interactive fraud-proof (like arbitrum and optimism). So we decided to drop it from the EIP to simplify things. If we really need it, we can still add it in a later upgrade without changing anything about the current EIP implementation.

PR to EIP: https://github.com/ethereum/EIPs/pull/5140
Update to geth prototype: https://github.com/protolambda/go-ethereum/pull/1/commits/b58bd6ede515d2f7628cda58d2b6bf71e07659ac


### 2022-06-08

**radekkapka** 09:15
Another question about Danksharding. According to https://youtu.be/e9oudTr5BE4?t=1635, validators attest to rows/columns only if the assigned row/column is available for the entire epoch. I would like to know:
1. What does the term `entire epoch` mean? My understanding is that if I am assigned to attest at slot 20 of epoch 1, then I attest only when the row/column is available since slot 21 of epoch 0. Is this correct? However, https://members.delphidigital.io/reports/the-hitchhikers-guide-to-ethereum (apparently discussed with Dankrad) says:
> I attest to the availability of my rows and columns in slot 26 of epoch 2, but I only do this if my assigned rows and columns were also available for every slot since the last block I attested to
2. A more important question: why is this designed in such a way?

**radekkapka** 09:34
Another question from the same slide. Can anyone please explain this calculation:
> An unavailable block (<75% available) cannot get more then `2^(-2s) = 1/16` attestations

**radekkapka** 09:37
Another one: Why do we even need to sample these rows and columns when we have DAS?

**protolambda** 10:28
<@308223150725005322> the vid is already half a year old, I'm not sure if I understand the context of your question. And the article might have small mistakes (can't find your quoted text in there either).

Regarding question 1: I think there are two important things there to get:
- Attesting something is available implies that the previously included things are available, so hence the "but only do this if ... is available for every slot since the last attestation". Every validators attests once per epoch, so you may as well say "entire epoch" (although not as clear, and not quite correct if a validator misses an epoch)
- An attester may be assigned to columns and rows to recover them individually. This is much less work than recovering the full block, so it gives some robustness to the system to allow participants to recover pieces without downloading 50% of the full thing.

Regarding question 2: the 2D construction increases the threshold to 75% required, but does so for all "shards" (really just the collection of blobs confirmed in the same beacon block) at once, as opposed to individually. So even though it requires more samples to be queried vs a single 1D construction, it's still much better than doing the 1D check of every blob in the beacon block. And you get the benefits of being able to reconstruct data in 2 ways.

Regarding question 3: "Why do we even need to sample these rows and columns when we have DAS?"
That doesn't quite sound right. Sampling smaller pieces from rows or columns is DAS (Data Availability Sampling). If you mean "why are we pulling complete rows or columns"? We're not necessarily (some non-validating nodes might only pull samples, and not participate in gossip of rows or columns), but we can afford to do a small amount of work like gossiping 2 rows and 2 columns per slot per validator, to ensure the data is published to the whole network. Having the full columns/rows of something allows the validator to seed samples on overlapping rows/columns, where others might be missing data.

**radekkapka** 10:36
> the vid is already half a year old, I'm not sure if I understand the context of your question. And the article might have small mistakes (can't find your quoted text in there either)
Context-wise, I just wanted to share the slide thinking it might be helpful in some way. I believe the article does have some mistakes, and you can't find the text because it's embedded in an image (you have to look for an image of row/column sampling).

**radekkapka** 10:49
> Attesting something is available implies that the previously included things are available
> (...)
> is available for every slot since the last attestation
Let me give an example. Let's say that we are at the beginning epoch 1 and I am to attest for slot 20. I get assigned rows `R1` and `R2`, and columns `C1` and `C2`. At epoch 2 I am to attest for slot 30. I get assigned rows `R3` and `R4`, and columns `C3` and `C4` (I suppose we get new rows/columns for each epoch). This means that I need to fetch information about `R3`,`R4`,`C3`,`C4` since slot 20 of epoch 1 because that's when my previous attestation happened.

**radekkapka** 10:50
The above is how I understand it

**radekkapka** 10:50
> Regarding question 2
My question was specifically how to get to the number `1/16` intuitively


### 2022-06-16

**timbeiko** 22:02
Reminder: 4844 breakout room <t:1655474400:R>
Agenda here: https://github.com/ethereum/pm/issues/543
Will post the zoom here shortly 🙂


### 2022-06-17

**radekkapka** 08:43
will this be recorded?

**abcoathup** 11:10
From the pm issue: "Youtube Recording: to be uploaded after the call"

**timbeiko** 13:28
Call in 30 minutes 😄! Zoom: https://ethereumfoundation.zoom.us/j/81450148113?pwd=dXBaNnpyV2t3dWdJaVgxdnJiQWo4QT09

**bridge-bot** 14:12
<recklessengineer> Repo that Carl shared today on KZG ceremony specs: https://github.com/ethereum/kzg-ceremony-specs

**carlbeek** 14:13
and discussions best directed towards <#974028042257190933> channel ( <@851595749581127740> )

**protolambda** 14:16
Demo code by <@159152274659082240> and <@918333659327655968> : https://github.com/Inphi/eip4844-interop

**bridge-bot** 15:03
<recklessengineer> Notes document: https://docs.google.com/document/d/1KgKZnb5P07rdLBb_nRCaXhzG_4PBoZXtFQNzKO2mrvc/edit#heading=h.qalxl5autws8

**bridge-bot** 15:05
<asn_d6> Didnt get time to get into that but there is two open PRs (one for the EIP, the other for consensusspecs) that slecify optimized tx/block verification and need to be merged (or rejected). Any reviews/comments would be great to bring the spec to sync.

https://github.com/ethereum/consensus-specs/pull/2915
https://github.com/ethereum/EIPs/pull/5088

**timbeiko** 22:36
I put together the following HackMD to track the various open issues that got discussed on the call today: https://notes.ethereum.org/@timbeiko/4844-open-issues

If I've missed something, please let me know and I'll add it. Not a great place to put this on GH yet, but I'll add it to eip4844.com

**radekkapka** 22:43
Thanks for the call, it was very interesting. I have a question about sidecars: in EIP-4844 will beacon nodes be required to download all sidecars? Some sidecars? No sidecars? My gut feeling is that data in sidecars is only interesting to rollups, but on the other hand without some form of sidecar validation you could put whatever you want as the blob reference, and the beacon node would just accept it.

**terencechain** 22:51
We'll download everything with a prune threshold


### 2022-06-19

**bridge-bot** 16:46
<ralexstokes> is there any written rationale for why we keep the blob gas price in the state vs having it in the header like the current base fee?

this came up on the call friday and i think the EIP would be a bit stronger w/ some discussion

i could also see it living elsewhere ("meta-spec") but can't find anything right now

**bridge-bot** 16:57
<ralexstokes> update: there is one line here:

> It also starts the trend toward using the state to store system state instead of having “implied state” such as historical blocks and hashes.

**bridge-bot** 17:17
<ralexstokes> i have one more question: how are rollups expected to retrieve kzgs for prior blob transactions?

if i need to evaluate a fraud proof for an optimistic rollup, i'll need to use the kzg verification precompile along with the `DATAHASH` opcode given in the EIP against a blob that has already been published

but the opcode only refers to committments in the current transaction it looks like

**bridge-bot** 18:12
<karlfloersch> > <karlfloersch>  There are two primary approaches: 1) store the current KZG commitment in EVM state when posting your blobs; or 2) evaluate the KZG commitments in the fault proof itself, using the preimage oracle to load relevant block & blob data for your challenge. This 2nd approach doesn’t require the opcode (re @ralexstokes: i have one more question: how are rollups expected to retrieve kzgs for prior blob transactions?

if i need to evaluate a fraud proof for an optimistic rollup, i'll need to use the kzg verification precompile along with the DATAHASH opcode given in the EIP against a blob that has already been published

but the opcode only refers to committments in the current transaction it looks like)

**bridge-bot** 18:20
<ralexstokes> and for (2) you would need to make a proof-of-inclusion in a past block for the correct blob transaction (...this is part of constructing the oracle output)

**bridge-bot** 18:23
<karlfloersch> > <karlfloersch>  This isn’t a question right? It’s just adding onto #2 for clarity? Lol just wanna make sure I’m answering correctly (re @ralexstokes: and for (2) you would need to make a proof-of-inclusion in a past block for the correct blob transaction (...this is part of constructing the oracle output))

**bridge-bot** 18:24
<ralexstokes> sorry haha, it was a question

**bridge-bot** 18:24
<ralexstokes> but also a statement

**bridge-bot** 18:24
<ralexstokes> if the question was correct then it was ambiguous

**bridge-bot** 18:24
<karlfloersch> Ohhh got it. Your statement is correct, but the unintuitive bit is that you do the proof of inclusion _inside_ the fault proof itself

**bridge-bot** 18:26
<ralexstokes> so there is this here:

> To load data into the L1 VM, an “oracle” is used. The execution starts with a commitment to L1 data, and then digs into the history to retrieve previous transactions, L1 block headers, and L2 data from blobs.

(from https://hackmd.io/@protolambda/blobs_l2_tx_usage )

**bridge-bot** 18:26
<ralexstokes> at the risk of being a bit off-topic, what "committments to L1 data" do rollups usually start with?

**bridge-bot** 18:26
<ralexstokes> (even if this is just the optimism impl @karlfloersch )

**bridge-bot** 18:29
<karlfloersch> Ah the L1 blockhash when the challenge is initiated is what we’re currently thinking. So you initiate the challenge and then afterwards you’re able to generate the execution trace based on whatever blockhash you started it with

**bridge-bot** 18:31
<ralexstokes> makes sense, thank you!


### 2022-06-28

**timbeiko** 15:26
Is anyone working on 4844 going to EthCC? If so, please ping me / react to this message. We're trying to put together at least one working session on the EIP there 😄

**bridge-bot** 15:58
<zypherpunk> @terencechain


### 2022-07-01

**rabia7933** 08:24
What is the exact reason that the L2 are not wiling to use blob-verification  precompile in comparison to point evaluation precompile?

**edfelten** 09:19
Speaking for the Arbitrum team here (though I think it's the same for other L2s), the point evaluation precompile is what we need for our protocol. We don't have any need for the blob-verification precompile. The part of our protocol that runs on L1 never needs to look at an entire blob, only at a single word from a blob.


### 2022-07-05

**bridge-bot** 15:51
<hwwang> Hello!
We are working on executable EIP-4844 CL specs (https://github.com/ethereum/consensus-specs/pull/2901). Some bugfixes of the minor errors will be backported to EIP-4844 itself once it’s merged.

Besides the bugs, some presentation suggestions that I want to check with EIP authors. Listed here: https://hackmd.io/UPfit4yWR5WRBEz7N8rSdQ

mainly around keyword “kzg”, which is a bit ambiguous in different cases.

**bridge-bot** 15:58
<asn_d6> > <asn_d6>  I fully approve of all these suggested changes!

Not fully sure about the last question. Need more thinking or tradeoff analysis. (re @hwwang: Hello!
We are working on executable EIP-4844 CL specs. Some bugfixes of the minor errors will be backported to EIP-4844 itself once it’s merged.

Besides the bugs, some presentation suggestions that I want to check with EIP authors. Listed here: https://hackmd.io/UPfit4yWR5WRBEz7N8rSdQ

mainly around keyword “zkg”, which is a bit ambiguous in different cases.)

**bridge-bot** 16:11
<dankrad> Yeah changes seem sensible to me


### 2022-07-12

**timbeiko** 15:31
Thoughts on organizing another community call on July 29th? there's been some progress on the implementation for both the prototypes and KZG, and it seems like there will be some spec-stuff discussed during EthCC. Week after EthCC would allow people to travel back and we can use the call to share the progress across the spec/kzg/implementation work + highlight any new issues.


### 2022-07-18

**bridge-bot** 10:35
<recklessengineer> If anyone is interested in doing an in-person 4844 workshop, we're holding one tomorrow in Paris. Message me on Telegrem (@recklessengineer) for an invite 🙂

**bridge-bot** 10:38
<protolambda> *we're coworking with EIP-4484 focus tomorrow afternoon, and hosting various scaling workshops/talks with Optimism this Wednesday, including EIP-4844

**timbeiko** 16:52
Placeholder agenda up for the next 4844 breakout: https://github.com/ethereum/pm/issues/581


### 2022-07-19

**inphi** 16:59
I'm working on implementing EIP-4844 for clients and recently implemented <@862973562243252234> 's optimization (https://github.com/ethereum/EIPs/pull/5088) for blob verification using KZG proofs.
As expected this improves single transaction verification time by a factor of 2-3x:
```
BenchmarkVerifyBlobs-8             57      20378432 ns/op     2195321 B/op       33389 allocs/op
BenchmarkVerifyBlobsWithoutKZGProof-8             15      73560186 ns/op     1628573 B/op        4377 allocs/op
```
Prior to using KZG proofs for blob verification, we had an optimization for verifying multiple transactions as a batch. This was done by aggregating blobs and commitments into single polynomials and then doing verifying the aggregate as usual. Doing so had a profound speedup where verification time becomes sublinear in the number of blob transactions.
However, with KZG proofs, we can no longer do this. We can't simply apply the same technique prior to KZG proofs to optimize batch transaction verification since the points for the proof has already been selected proof using the (blob,commitment) root heuristic. (And I'm guessing doing otherwise would break security). So the proofs are not readily aggregable across blob transactions.
Thus, my implementation verifies blobs iteratively. But doing so takes much longer than batch-verfication without KZG proofs:
```
BenchmarkBatchVerifyWithoutKZGProofs/2-8           15      73008533 ns/op     1035821 B/op        4353 allocs/op
BenchmarkBatchVerifyWithoutKZGProofs/4-8           15      74046119 ns/op     1071456 B/op        4617 allocs/op
BenchmarkBatchVerifyWithoutKZGProofs/8-8           15      75317150 ns/op     1142760 B/op        5145 allocs/op
BenchmarkBatchVerifyWithoutKZGProofs/16-8                   14      78850306 ns/op     1285345 B/op        6201 allocs/op
BenchmarkBatchVerifyIterative/2-8            5     202556858 ns/op    21962900 B/op      333884 allocs/op
BenchmarkBatchVerifyIterative/4-8            5     201514508 ns/op    21959921 B/op      333886 allocs/op
BenchmarkBatchVerifyIterative/8-8            5     204940358 ns/op    21962918 B/op      333884 allocs/op
BenchmarkBatchVerifyIterative/16-8                    5     204348308 ns/op    21960270 B/op      333881 allocs/op
```
While we technically can still run the batch verification using KZG proofs, doing so means that a client may accept a blob transaction with an invalid aggregate proof. Anyone have ideas on how to verify multiple blob transactions in a batch using KZG proofs? Perhaps the single transaction verification time improvements are sufficient and maybe we don't need to optimize this even further.

**kevaundray** 22:15
If you are iteratively verifying N kzg proofs, which is costing you a pairing per verification, you can change this to batch verify all N kzg proofs by using randomness

**kevaundray** 22:15
Here is some code that does this: https://github.com/arkworks-rs/poly-commit/blob/master/src/kzg10/mod.rs#L305


### 2022-07-20

**inphi** 01:18
Thanks Kev! This looks promising

**bridge-bot** 14:45
<asn_d6> > <asn_d6>  Hey @inphi ! We looked at this here in ethcc with @adietrichs carl and @protolambda .

Two points:

a) Your benchmark code of the KZG proof technique looks sane, but it's also much slower than expected. We did some benchmarks and it seems like most of the time is spent on the barycentric formula and specifically on calculating modular divisions. In particular it spends about 20ms calculating 4096 modular divisions which seems kinda excessive based on some napkin calculations. Please do check if bls kilic has a batch inversionn operation because that would make things much much faster.

Also, in the spec we are using ssz merkle hashing of the fiat-shamir random evaluation point which causes thousands of extra hashes. We should remove that and replace it with straight hashing.

We hope that these changes will decrease the verification cost to something more reasonable.

b) In terms of batching, we did some analysis of verifying multiple transactions at the same time. You can indeed get some savings: e.g. verifying N transactions, can be done with N+1 pairings instead of 2N pairings, etc. but you are not gonna get any crazy gains.

Also, @adietrichs believes that you will not get enough blob transactions on the mempool to make multi-transaction verification worth it under honest conditions. Under malicious conditions, you want to do individual verification so that you can detect bad transactions and penalize your peer with peer scoring to avoid DoS.

——

Let me know if the above did not make sense. (re @sharded_data_bot: <Inphi> I'm working on implementing EIP-4844 for clients and recently implemented @asn (George Kadianakis) 's optimization (https://github.com/ethereum/EIPs/pull/5088) for blob verification using KZG proofs.
As expected this improves single transaction verification time by a factor of 2-3x:
```
BenchmarkVerifyBlobs-8             57      20378432 ns/op     2195321 B/op   <clipped message>

**bridge-bot** 14:51
<asn_d6> > <asn_d6>  Hey Kev! What does that code do? In our case all KZG proofs are opening to different evaluation points, so it's harder to group the pairings together. Is there a trick around that? (re @sharded_data_bot: <Kev> [reply]: If you are iteratively verifying N kzg proofs, which is costing you a pairing per verification, you can change this to batch verify all N kzg proofs by using randomness)

**kevaundray** 20:49
Hey 🙂 yeah this works with different evaluation points, as it’s doing batch verification, for N kzg proofs, it verifies all of them with 1 pairing instead of N by swapping those pairings out for a random linear combination of the proofs. Where the randomness is private to the verifier , which differs from prover side aggregation where the verifier needs to know the randomness being used, this is usually done via the fish Shamir

**kevaundray** 20:51
Not sure how many malicious transactions you are expecting, but you can always do batch and then halve each batch each time to find the bad tx. This might be okay for you, I don’t know the circumstances


### 2022-07-21

**bridge-bot** 12:39
<asn_d6> @ke

**bridge-bot** 12:40
<asn_d6> > <asn_d6>  @Kev oh yes! it's indeed possible just did it on paper and it works. will update my comment above. it's possible to indeed amortize verify multiple transactions efficiently! thanks for the link to the code! (re @asn_d6: @ke)

**bridge-bot** 12:41
<asn_d6> > <asn_d6>  Hey @inphi ! We looked at this here in ethcc with @adietrichs carl and @protolambda .

Two points:

a) Your benchmark code of the KZG proof technique looks sane, but it's also much slower than expected. We did some benchmarks and it seems like most of the time is spent on the barycentric formula and specifically on calculating modular divisions. In particular it spends about 20ms calculating 4096 modular divisions which seems kinda excessive based on some napkin calculations. Please do check if bls kilic has a batch inversionn operation because that would make things much much faster.

Also, in the spec we are using ssz merkle hashing of the fiat-shamir random evaluation point which causes thousands of extra hashes. We should remove that and replace it with straight hashing.

We hope that these changes will decrease the verification cost to something more reasonable.

b) In terms of batching, we can indeed aggregate verify multiple transactions at the same time in an efficient way; paying only two pairings instead of 2N pairings (see Kev's link, or I can try to summarize later). If the above optimizations for KZG proof verification are not enough we can see if aggregate verification helps.

Also, @adietrichs believes that you will not get enough blob transactions on the mempool to make multi-transaction verification worth it under honest conditions. Under malicious conditions, you want to do individual verification so that you can detect bad transactions and penalize your peer with peer scoring to avoid DoS.

——

Let me know if the above did not make sense. (re @sharded_data_bot: <Inphi> I'm working on implementing EIP-4844 for clients and recently implemented @asn (George Kadianakis) 's optimization (https://github.com/ethereum/EIPs/pull/5088) for blob verification using KZG proofs.
As expected this improves single transaction verification time by a factor of 2-3x:
```
BenchmarkVeri <clipped message>

**timbeiko** 17:42
Talking with <@159152274659082240> and <@918333659327655968>, there are a few potential mempool concerns we wanted people's thoughts on:

1. Is it possible to spam the txn pool with blob txns to cause the node to use a ton of memory? IIRC Geth's default mempool stores 4000 transactions. At 256kb per blob txns, that's 1GB of memory if someone spams the mempool. If this is an issue, is an acceptable simple solution to simply cap the # of blob txns in the mempool?

**timbeiko** 17:42
2. Re: building good blocks, do we have high confidence that there is a "good enough" sorting algorithm we can implement in clients? If not, should we have someone research this further?

**timbeiko** 17:43
3. Would it be valuable to consider a design with more, smaller, blobs per slot? Do we have a good idea of how "full" the blob txns from ORs and ZKRs will be? For example, if we expect them to be <50% full, could we simply double the # of blobs and halve their size?

**bridge-bot** 17:48
<adietrichs> Good q‘s!
1. blob txs are larger, so it’s reasonable to cap their number in the mempool. Realistically, that is not an issue though. the dynamic fee for blobs targets an average of 8 blobs per block. Say that’s 4 blobs txs. per 12s, so 1 tx per 3s. So you could cap super aggressively even at something like the highest paying 40 blob txs or something, that’s 10 MB required memory

**bridge-bot** 17:48
<ralexstokes> re: building, there aren't any execution semantics so it should be as simple as just picking the highest fee right?

**bridge-bot** 17:49
<adietrichs> > <adietrichs>  execution semantics as in? (re @ralexstokes: re: building, there aren't any execution semantics so it should be as simple as just picking the highest fee right?)

**bridge-bot** 17:50
<ralexstokes> i just mean for the blobs the only thing you have to go on is the fee for the data

**bridge-bot** 17:50
<ralexstokes> so you can just sort all the blobs by fee and pick the top MAX_BLOBS_PER_BLOCK

**bridge-bot** 17:51
<ralexstokes> no need to "poke into" a blob to do any sort of block packing

**bridge-bot** 17:51
<adietrichs> Depends slightly on how we end up doing the fee market

**bridge-bot** 17:52
<adietrichs> In the current version it’s floating gas amount, then it is indeed still one-dimensional, so no added complexity at all

**bridge-bot** 17:52
<adietrichs> But we would only change that in a way we were confident would not introduce unreasonable extra complexity

**bridge-bot** 17:53
<adietrichs> > <adietrichs>  For 3. btw: changing the blob size is not really practical imo, because we then lose forward compatibility with full Danksharding (re @sharded_data_bot: <timbeiko> 3. Would it be valuable to consider a design with more, smaller, blobs per slot? Do we have a good idea of how "full" the blob txns from ORs and ZKRs will be? For example, if we expect them to be <50% full, could we simply double the # of blobs and halve their size?)

**timbeiko** 17:55
I would nudge towards that unless there's a strong reason to change it then 🙂

**bridge-bot** 17:57
<adietrichs> > <adietrichs>  I personally think people are too scared of slight increases in block building complexity, but I generally agree that it’s a relevant design consideration. Also there aren’t any plans right now to deviate from the specs in that regard, I just wanted to point out that it would be a possibility (re @sharded_data_bot: <timbeiko> [reply]: I would nudge towards that unless there's a strong reason to change it then 🙂)

**timbeiko** 17:57
ok, this is good to know! so, cap the blob txns in the mempool, keep the blob size, and keep the fee market one dimensional 😄

**bridge-bot** 18:48
<EdFelten> At current blob size, Arbitrum’ blobs would be mostly full.  If blobs were half as large we would probably use them in pairs.

**bridge-bot** 18:51
<protolambda> There will probably be markets similar to flashbots that bundle data into full blobs. A protocol using less than a full blob can still be efficient


### 2022-07-28

**timbeiko** 15:39
**4844 Breakout Room tomorrow (July 29, 14:00 UTC)**
Agenda: https://github.com/ethereum/pm/issues/581
Recording will be posted to YT afterwards, zoom link will be shared here before the call


### 2022-07-29

**timbeiko** 13:47
Zoom link for the call - starting in ~13 min 🙂 https://ethereumfoundation.zoom.us/j/87339357206?pwd=N1VxV01YWFJRMk5jazFpRXlsUDNGdz09

**protolambda** 15:03
In case anyone missed any links in the zoom chat, most is listed on eip4844.com, but we also maintain this list of resources: https://hackmd.io/@protolambda/eip4844-meta

**sky.cactus** 15:05
I think I have convinced myself that having the gas cost be variable is more reasonable than having the gas price be reasonable.

**sky.cactus** 15:06
I think I would *rather* have a separate unit entirely, which can have fixed cost and variable price.

**sky.cactus** 15:06
<@552133098075193354> Can you share the next meeting time here, I missed it on the call.

**bridge-bot** 15:08
<adietrichs> > <adietrichs>  yes, I think having it be completely separate is reasonable. reason against it was just to save one field in the tx (basically some sort of blob fee cap), and to make it forward compatible with multiple dimensions (can’t really expect a user to set limits for 10 dimensions individually). but again, maybe the more pragmatic 4844 choiche would be to separate them for now. (re @sharded_data_bot: <Micah> I think I would *rather* have a separate unit entirely, which can have fixed cost and variable price.)

**sky.cactus** 15:08
I don't think the user would need to set multiple limits. They would set one only.

**sky.cactus** 15:09
User would just say, "I don't want to pay more than X" and that is it.  Either their transaction costs less than that and is included or it costs more and it isn't.

**bridge-bot** 15:09
<timbeiko> Notes from the call: https://docs.google.com/document/d/1KgKZnb5P07rdLBb_nRCaXhzG_4PBoZXtFQNzKO2mrvc/edit#

**bridge-bot** 15:09
<timbeiko> Next call scheduled for Aug 17, 14:00 UTC - will share an agenda link here 🔜

**sky.cactus** 15:10
We *would* need a `base_fee` field for each of the  units in the block header, but assuming they all followed EIP-1559 style I think that is the only new header field per new pricing unit.

**sky.cactus** 15:11
And you would always be able to calculate the price from the previous block.  With a second item in the header per unit we could narrow that to requiring only the parent header (not the body).

**sky.cactus** 15:11
It feels like this would scale with `n-dimensional` pricing pretty well, and is generalized enough that it should be able to work with any new pricing mechanics we may want in the future.

**sky.cactus** 15:12
And the overhead here seems small enough to be worth it IMO.

**bridge-bot** 15:12
<adietrichs> right, I think I generally agree

**timbeiko** 15:50
Call recording: https://www.youtube.com/watch?v=t8B7NBRPBfg&feature=youtu.be

**booklearner** 16:32
re: test coverage, I generated coverage reports for both geth and prysm: https://booklearner.org/ethereum/geth-coverage and https://booklearner.org/ethereum/prysm-coverage from the eip-4844 branches

**booklearner** 16:34
a bit overwhelming to browse, but hope it's useful to others. I'll try to keep them up-to-date as the branches advance - I'll also start glancing over anything that might look important that's missing coverage

**inphi** 16:37
excellent! Thanks for doing this. Will take a look.

**bridge-bot** 18:38
<inphi> re: blob tx fees. We should keep in mind that, unlike eip-1559, the network incurs the cost of blob storage and distribution. There's no fast sync analog for blob distribution. All participating nodes have to make blobs available or get penalized. So we should establish bandwidth limits that the network can tolerate, and then target some measure _less than_ the limit.

**sky.cactus** 19:04
*target some measure less than half the limit (since worst case scenario we can end up with 2x over some arbitrary period of time).

**bridge-bot** 19:29
<inphi> yeah makes sense

**ryanleeschneider** 21:51
Random 4844 thought: have the clients considered supporting an argument to let us store the blobs in a different path than the main data?  It'd be nice to be able to host that on cheaper HDDs instead of SSDs since I assume the latency wouldn't be as big of a factor?  Or would that potentially make DAS too slow?

**protolambda** 21:54
Clients are not that far yet to start optimizing, but what you suggest is definitely possible, good idea.

**ryanleeschneider** 21:58
Yup I recognize clients are still very early in development, but wanted to mention it now before I forgot especially if it influences any client devs that are just starting on implementation to considering storing the blobs separately from the rest of the chain state to facilitate this. 🙂

**terencechain** 23:48
Blob is sequential data too, one may argue that HDD is a natural candidate for storing it.


### 2022-07-30

**sky.cactus** 07:04
Is there a humanized version of the blob gas costing formula anywhere?

**sky.cactus** 07:25
I'm not a fan of this:
```py
    if actual_total_blobs < targeted_total_blobs:
        return 0
    else:
        2 ** ((actual_total_blobs - targeted_total_blobs) / 64)
```

**sky.cactus** 07:27
This feels like an enshrining of Goodhart's Law.  It ensures that we always have at least target_total_blobs, even if there is absolutely nothing valuable to put into blobs which isn't what we *actually* want.

If someone has a blob that isn't quite ready, but will be ready next block, this code is saying that someone should throw garbage data at Ethereum in the form of blobs in the current block just so we hit our target, even though next block there may be more than enough demand to make up for the loss in the current block.

**sky.cactus** 07:30
Our goal shouldn't be "to ensure that we have a certain number of blobs on-chain".  Our goal should be to ensure that we blobs are priced appropriately by the market such that those who demand blob space the most get in.

**sky.cactus** 07:30
It shouldn't be that we are simply trying to guarantee that we hit a particular target.

**.vbuterin** 07:35
So are you also not a fan of the EIP 1559 rule?

**.vbuterin** 07:37
Like, if we don't aim for a target, then the only alternative is to set some minimum fee, and that minimum fee is denominated in ETH or gas, and gas itself is set based on a target

**.vbuterin** 07:39
ok on second thought, if blob usage is very low, then the blob fee will just hug 0

**.vbuterin** 07:39
And priority fees will be the rate limiting factor

**.vbuterin** 07:39
> Moving from using contract to block header to storing base fee -> seems everyone is in agreement (except Vitalik 😅)  PR for the change: https://github.com/ethereum/EIPs/pull/5353

**.vbuterin** 07:39
I'm fine with removing the contract is people really dislike it

**.vbuterin** 07:47
Added a couple comments to https://github.com/ethereum/EIPs/pull/5353/files

**sky.cactus** 07:56
1559 scales up and down, while 4844 goes to 0 immediately.

**.vbuterin** 07:56
How does it "go to 0 immediately"?

**sky.cactus** 07:56
```py
    if actual_total_blobs < targeted_total_blobs:
        return 0
```

**.vbuterin** 07:56
Right beside 0 is 1

**.vbuterin** 07:56
So if you're at actual = targeted + 1, then the blob fee is 1 wei

**.vbuterin** 07:56
There is  no discontinuity

**sky.cactus** 07:57
I agree there isn't discontinuity, but it functionally disallows "banking".

**sky.cactus** 07:58
That is, the system is effectively not allowed to go below the target, even if there is no legitimate use for blobs at the moment.

**sky.cactus** 07:59
Another angle to approach this: Even if there is no demand for blobs, there is still a cost to the network for processing them and blobs shouldn't ever be free (relative to other things that could happen on-chain).

**.vbuterin** 07:59
So do you want a minimum price for blobs?

**.vbuterin** 07:59
We could just rely on prio fees for that

**sky.cactus** 07:59
I think there should be a minimum gas cost for blobs, just like we have for every opcode.

**.vbuterin** 08:00
btw I forget, have we decided to go with charging for blobs in gas rather than ETH?

**sky.cactus** 08:00
Yeah.

**sky.cactus** 08:00
And their gas cost goes to 0.

**.vbuterin** 08:00
I know both options  are available; are we just passively sliding toward gas, or were there good arguments for it

**sky.cactus** 08:01
I think this problem would be alleviated if we actually split operational pricing into different units rather than trying to do this weird hybrid thing.

**.vbuterin** 08:01
what do you mean by "split operational pricing into different units"

**sky.cactus** 08:01
I would *love* to see multiple units of operational cost: storage, network, cpu.

**.vbuterin** 08:01
So like option 2 in https://ethresear.ch/t/multidimensional-eip-1559/11651 ?

**.vbuterin** 08:01
Or option 1?

**sky.cactus** 08:01
Any given opcode would have a `storage_cost, network_cost, cpu_cost` and in any given block we have `price_per_storage, price_per_network, price_per_cpu`.

**sky.cactus** 08:03
Closer to option 2 I think, but I disagree on the priority fee being a percentage (though I don't have a concrete argument against it at the moment, and it is tangential to this discussion).

**sky.cactus** 08:05
Blobs would have a network_cost and a cpu_cost associated with them, and maybe some kind of transient_storage_cost.  Many other resources would also have these costs, and so you can't really end up with blobs being free while the `add` opcode still has a cost (because both have an associated cpu_cost).

**.vbuterin** 08:06
hehe prio fees are tough in a multidimensional context

**sky.cactus** 08:07
Luckily, they shouldn't really change over time so wallets can largely abstract them away from the user (if they do things right).

**.vbuterin** 08:07
I'm not super opposed to blobs having a fixed cost on top of the exponential cost, though I guess I don't mind much in either directio

**.vbuterin** 08:07
yeah, agree

**sky.cactus** 08:08
Priority fee for network is probably fairly high (relatively speaking), while priority fee for CPU is low and priority fee for storage is likely epsilon since block builders/proposers aren't the class of users who are negatively impacted by state growth.

**sky.cactus** 08:11
Circling back to my complaint above, I think the root of it is that it seems a bit ridiculous to me that an `ADD` operation can be more expensive than a blob.  The fact that this is possible suggests to me that something is fundamentally wrong with the incentives.


### 2022-08-01

**terencechain** 00:49
Update: one of my action items was to rebase the prysm prototype with the latest upstream. I've completed it here: https://github.com/terencechain/prysm/pull/1  cc <@159152274659082240> 
I'll spend more cycles this week on detail review and clean-up


### 2022-08-05

**bridge-bot** 09:56
<vbuterin> BTW, did anyone end up having any thoughts on any of my last few comments here https://github.com/ethereum/EIPs/pull/5353 ?

**bridge-bot** 15:56
<dankrad> @protolambda given your comments, I'm not sure if you understand the equivalence between the two version of EIP1559? I did write an explainer a while ago: https://dankradfeist.de/ethereum/2022/03/16/exponential-eip1559.html

**bridge-bot** 15:58
<dankrad> > Excess blobs (i.e. over target) that were included long ago, and already pruned, will cause the blob price to be higher even if all blocks within the non-pruned period perfectly match the target.

This is actually exactly the same in the linear EIP1559 (original version)

**bridge-bot** 15:58
<dankrad> The maths is just written down in a different way

**bridge-bot** 16:35
<protolambda> That's nice, but doesn't mean it's not worth considering the new questions we should ask for pricing blob resource usage:
- Do we prefer blobs to be batched in spikes of resource usage, or spread over time?
- If blobs are underutilized for a period of time, and then used at max capcity for a period of time, can we handle it for long periods of time?
- Can we define how pruning affects pricing, or be explicit it should not?


### 2022-08-07

**bridge-bot** 10:27
<dankrad> Yeah I don't think it's worth complicating the formula for these

**bridge-bot** 10:28
<dankrad> point 2 is something that should already be addressed? We did already introduce a floor as far as I can remember, so under-target usage can't accumulate forever


### 2022-08-10

**0x_osprey** 17:23
https://twitter.com/theo_diamandis/status/1557411932407140352?s=20&t=ji4Dr9NUTC0IfbJdQL9lrw

"formalize the multi-dimensional resource pricing problem in blockchains and propose a simple price-setting mechanism"


### 2022-08-12

**timbeiko** 21:28
Reminder, we have a 4844 breakout scheduled next week: https://github.com/ethereum/pm/issues/586

There were a few issues standing the devnet up, but hopefully we can have it before/around the call. Since the last call, we've also had a lot of people reach out to contribute, so we can hopefully take time to discuss what tasks would be most helpful to get help with 🙂


### 2022-08-16

**timbeiko** 13:46
Call tomorrow 😄  See agenda above, and zoom link for the call: https://ethereumfoundation.zoom.us/j/83288945150?pwd=bVJFTUQ0T3NVVFErcUFxVEplY1dnZz09

**bridge-bot** 17:43
<asn_d6> @inphi hey hey. any news on the proof verification side? fwiw, kilic does have a batch inversion function: https://github.com/kilic/bls12-381/blob/master/fp.go#L193

**bridge-bot** 20:34
<inphi> hey asn. I'm just getting back into it after some time off. Thanks for the pointer. Gonna take a closer look this week.

**bridge-bot** 20:45
<asn_d6> no worries! let me know if you find any issues.


### 2022-08-17

**timbeiko** 13:47
**4844 Breakout in ~15 minutes**
Agenda: https://github.com/ethereum/pm/issues/586
Zoom: https://ethereumfoundation.zoom.us/j/83288945150?pwd=bVJFTUQ0T3NVVFErcUFxVEplY1dnZz09

**timbeiko** 14:56
Notes from the call: https://docs.google.com/document/d/1KgKZnb5P07rdLBb_nRCaXhzG_4PBoZXtFQNzKO2mrvc/edit?usp=sharing

**tbenr** 15:03
<@363800010518822915> the current prysm branch for 4844 implements the loosely coupled sidecar\block, right? it means that it is already implementing the dedicated p2p gossip topic and `BlobsSidecarsByRange` ?

**terencechain** 15:05
That's correct!


### 2022-08-18

**mattkunke** 19:12
Is this still accurate or has this been deprecated? Trying to better understand sharding and this explains a lot of the details I couldn't grasp out of newer posts but realizing it was made some time ago.

**mattkunke** 19:13
https://hackmd.io/@vbuterin/sharding_proposal

**mattkunke** 19:13
Is the design still using committees + DAS as described in here where DAS is sampling portions of each individual blob?

**bridge-bot** 19:14
<asn_d6> mostly deprecated

**bridge-bot** 19:14
<asn_d6> maybe check https://members.delphidigital.io/reports/the-hitchhikers-guide-to-ethereum

**mattkunke** 19:14
Apologies if I'm in the wrong place - would be appreciate being redirected if so? Tried posting a few semi-technical Qs in the Eth.org chat to no response

**bridge-bot** 19:15
<asn_d6> you are in the wrong place indeed (this is more of a technical dev channel) but not sure what's the right place for these kind of questions😅


### 2022-08-19

**bridge-bot** 12:12
<asn_d6> @inphi hello! opened a ticket about the merkle hash improvement we discussed yesterday: https://github.com/ethereum/consensus-specs/issues/2980

**bridge-bot** 16:06
<asn_d6> @inphi BTW, can you send us some more profiler information on how expensive all those `hash_to_bls_field()` hashes are? just want to make sure we are only considering hashes from `hash_to_bls_field()` and not from other places.

**bridge-bot** 16:08
<asn_d6> I remember that when we looked at it with proto those hashes floated to the top of the profiler, but I don't remember how much overhead they were in terms of milliseconds

**bridge-bot** 16:08
<asn_d6> to compare it with other operations

**bridge-bot** 17:49
<inphi> hey asn. iirc it was about 20-30% of the runtime. Im mostly afk today, but i can get more precise profiles later.

btw, batching the modular inverse operations in the barycentric formula loop is quite effective. We're seeing a 3x improvement in blob verification. For transaction batches under 8, this is as fast as verifying aggregated blobs (without kzg proofs). While performance still falls behind as the mempool gets bigger, I'm pretty happy with this performance.

**bridge-bot** 17:50
<inphi> I still would like to consider changing the hashing procedure though. The less compute for verification the better.

**bridge-bot** 17:51
<asn_d6> @dankrad  did some eyeballed estimates and said that even with straight hashing the performance would not get that much better over hash_to_root. he says about 2x maybe.

**bridge-bot** 17:52
<asn_d6> it should be an easy-ish change on your side. so perhaps try it out and let us know if it's worth it :)

**bridge-bot** 17:52
<inphi> yup, will do

**bridge-bot** 17:52
<asn_d6> cheers

**bridge-bot** 23:49
<amvlasov> bls12-381 only offers 31 byte to encode per element, that is just miss by one. This is a popular curve, and implementations can be reused, but one can easily generate one that fits 32 bytes and as secure. Of course it would lead to more expensive operations (1 extra limb for both base field and scalar field), but it naturally matches EVM element length. Curious if it makes any inconvenience for anyone?


### 2022-08-20

**bridge-bot** 19:52
<asn_d6> @inphi Hello. Since you have fully implemented the KZG verification feature, can you please give me a list of KZG/polynomial functions that you would expect blst to expose so that you can fully replace go-kzg?

I have already passed an initial list to the supranational people, but I want to make sure that I'm not missing any functions.

As a side question, I'm curious at where you would draw the line of blst. For example, looking at validate_blobs_sidecar() (https://github.com/ethereum/consensus-specs/blob/dev/specs/eip4844/validator.md#validate_blobs_sidecar) do we want blst to provide us with `evaluate_polynomial_in_evaluation_form()` and `verify_kzg_proof()` and have the client devs piece everything together, or would we prefer that blst implements the entire function in its entirety? Same goes for `compute_proof_from_blobs()` and `validate_blobs_and_kzg_commitments()`.

Thanks!

**bridge-bot** 19:53
<asn_d6> @terencechain I would ask you too, but IIRC you haven't fully implemented the KZG proof verification yet. Do let me know when you get to it :)


### 2022-08-21

**bridge-bot** 02:15
<inphi> I was hoping blst would have generic functions to check pairings. But the API is specific to verifying BLS signatures.

In general, the client should piece together whatever basic functionality blst offers with exceptions made for performance sensitive functions.  blst already contains functions to operate on field elements. So we can implement alot of non performance critical functions in the spec using blst right now. For example, blst should only provide a `bls.pairing` function rather than `verify_kzg_proof` as it can then be reused later for other purposes such as vector commitments.

`evaluate_polynomial_in_evaluation_form` seems outside the scope of blst, but if they are willing to implement that for us that'll be great, but this isn't a hard requirement imo. I'd also like a blst implementation of `lincomb`.

In summary, I'd like to see the following supported by blst:
-  A function to compute a pairing
-  `LinCombG1` in go-kzg
-  `evaluate_polynomial_in_evaluation_form` in the spec

**bridge-bot** 10:50
<asn_d6> @inphi Thanks for the feedback!

Supranational agreed that the current interface for pairings is very troublesome and they would improve documentation etc.
I'm wondering if improving the interface is also possible, or the troublesome externl interface is needed for internal optimizations (I haven't checked).

**bridge-bot** 10:54
<asn_d6> FWIW, if we decide to let client devs implement functions like `compute_kzg_proof()` on their own (instead of having blst expose it), then blst would need to expose functions like `bls_modular_inverse()` etc.

**bridge-bot** 16:28
<inphi> I think that's ok to expose those functions. OTOH, the cgo overhead of calling into exposed functions may be non-negligible. Would they be willing to provide functions for primitive operations and a `compute_kzg_proof()` implementation?

**potuz** 16:28
I'm outside of this, but since there's a small chance that I'll be implementing some of this on Prysm I want to leave a vote towards having BLST exposing a minimal but complete lower level interface and clients implementing the higher level functions leaving the option to expand these later on

**bridge-bot** 16:49
<asn_d6> ack thanks for the feedback

**bridge-bot** 16:49
<asn_d6> makes sense

**bridge-bot** 17:08
<protolambda> From experience with previous go-KZG BLS library integrations: the CGO overhead can be quite bad, exposing only the lowest level operations like multiplying will mean thousands of CGO calls for some operations. Even if computationally there’s no optimization possible with a vector operation, practically reduced CGO overhead still counts. This is part of the reason why Kilic BLS performs better than Herumi BLS: kilic BLS is Go asm, while Herumi uses CGO. Or maybe we end up wrapping the C BLST library, like C-KZG, and creating CGO bindings for that somehow. Would much prefer they support the functionality directly. To avoid conflicts of linking the same BLST shared object twice, possibly even different versions.

**potuz** 17:30
We've had pretty bad overhead with cgo on SHA libraries to the point of having to port them entirely to Go assembly. I think BLST itself may be such a case. In general any function that needs to be called on a loop should be implemented internally by BLST


### 2022-08-22

**bridge-bot** 09:19
<asn_d6> ACK on the FFI overhead.

Have you had experience with doing low-level field operations in blst? Like `x = a * b % MODULUS` and then passing `x` as an argument to some blst function? Does that work?

**potuz** 12:32
I haven't dealt with BLST at all, but CGO's overhead is per function call, independent of the function essentially, so in that case, if you want to keep BLST's interface lean, a Go project would be better off writing the higher level `x = a * b % MODULUS; call_BLST(x);` in C, and then call that C function only once.

**potuz** 12:33
I think it's easy and fine to write a wrapper in C for all higher level functions which is independent of BLST.

**kevaundray** 13:03
My 2 cents is that the current blst library should be split into two libraries:

C_blst_ECC which contains only the low level Elliptic curve operations.

C_blst_bls which depends on C_blst_ECC and additionally implements the signature API needed 

Then based on skimming the conversation above a new C_blst_kzg library would be created which depends only on C_blst_ECC

The CGO bindings would then only be for the higher level functions in C_blst_kzg

**bridge-bot** 16:16
<asn_d6> @dankrad https://github.com/ethereum/consensus-specs/issues/2980#issuecomment-1222562583 enjoy 😛

**bridge-bot** 16:16
<asn_d6> @inphi excellent. so now with batch inverse and with this, what verification times are we looking at?

**bridge-bot** 16:26
<inphi> It takes about 5ms to verify a blob tx. An improvement from 25ms without the optimizations.

**bridge-bot** 17:43
<asn_d6> @inphi great! that's much better. we can do more profiling in sbc if you'd like.

same technique will work for blocks too where the benefits are greater because of 16 blobs

**bridge-bot** 19:17
<dankrad> > <dankrad>  Yeah this is missing the absolute numbers though (re @asn_d6: @dankrad https://github.com/ethereum/consensus-specs/issues/2980#issuecomment-1222562583 enjoy 😛)

**bridge-bot** 19:17
<dankrad> Always important to add the baseline

**bridge-bot** 19:36
<inphi> > <inphi>  in what context would it be better for block verification? (re @asn_d6: @inphi great! that's much better. we can do more profiling in sbc if you'd like.

same technique will work for blocks too where the benefits are greater because of 16 blobs)


### 2022-08-23

**inphi** 15:26
EIP-4844 Devnet Update: A publicly available execution client JSON-RPC is now available at https://eip-4844.optimism.io. You no longer have to run your own node to interact with the network.
The devnet user guide contains some more info more publicly available endpoints https://hackmd.io/@inphi/SJMXL1P6c#Endpoints.

**kanagwa** 22:54
Hi, I wonder if there was progress with the creation of a Faucet for the network. From the last breakout notes seems Carlos & Georgios were the stakeholders of that initiative. Happy to help or take on that task

**kanagwa** 22:56
My plan is to fork the pradigm MutiFaucet (https://github.com/Anish-Agnihotri/MultiFaucet) and deploy the contracts and front-end only for the eip4844 devnet for now.

**kanagwa** 22:56
<@159152274659082240> I'll send you a pm with my address to get some test ETH.

**bridge-bot** 23:06
<inphi> Hi gabi! AFAIK, the faucet isn't being worked on right now. Could check with @gakonst to confirm this.
Thanks a ton for looking into this! Feel free to pm me for some dank ETH.

**bridge-bot** 23:09
<gakonst> > <gakonst>  that seems reasonable (re @sharded_data_bot: <gabi> My plan is to fork the pradigm MutiFaucet (https://github.com/Anish-Agnihotri/MultiFaucet) and deploy the contracts and front-end only for the eip4844 devnet for now.)

**kanagwa** 23:46
Cool, I'll start working on this task tomorrow 👍


### 2022-08-24

**parithosh** 06:21
In case it's useful, we used this faucet for all the merge testnets: https://github.com/komputing/FaucETH


### 2022-08-26

**taipan303** 06:37
Hi guys, to build prysm for a devnet node (this https://github.com/Inphi/prysm/tree/inphi/clean-slate) is it still OK to use Bazel as recommended by the Prysm team? The reason I ask is because it's trying to import some files from the main build instead of the fork, e.g. "import of "github.com/prysmaticlabs/prysm/beacon-chain/core/blob"" and "import of "github.com/prysmaticlabs/prysm/beacon-chain/core/blocks".
If we can't use Bazel, is someone able to share the method to get go to compile everything, without having to compile each subfolder individually? I'm not familiar with go

**nishant0** 06:55
you can just download/install go , then do 
```
go run ./cmd/beacon-chain
```
and you should be able to run prysm

**nishant0** 06:55
https://go.dev/doc/install

**nishant0** 06:55
although would recommend running go 1.18.5 for now, we arent fully compatible with 1.19

**taipan303** 07:00
Great thanks, I wasn't sure how go would work with the dependencies without some sort of file. I'm on 1.18.1 which seems ok so far.
I assume I'll do the same for the validator build.

**nishant0** 07:01
the source code has a go.mod file, so that tells go everything it needs

**nishant0** 07:01
yeap, validatot should work the same

**nishant0** 07:01
*validator

**taipan303** 07:03
Great thanks!

**lightclient** 14:00
Hey, last call on this change: https://github.com/ethereum/EIPs/pull/5353

**lightclient** 14:00
will merge soon unless any other issues are found

**lightclient** 14:00
cc <@415548822983278593>


### 2022-08-27

**kanagwa** 07:09
Hey, here is a first version of the faucet for the devnet v1: https://eip4844-faucet.vercel.app/

I decided to use a simple Discord auth requirement instead of twitter. And I didn't include spam prevention requirements for now.
The deployed contracts that drips tokens were:

MultiFaucet: https://github.com/0xGabi/MultiFaucet/blob/master/contracts/src/MultiFaucet.sol

WETH: https://github.com/gnosis/canonical-weth/blob/master/contracts/WETH9.sol

DAI: Openzeppelin ERC20Permit

**kanagwa** 07:12
<@456226577798135808> let me know if it's all right to keep a similar look to the paradigm site.


### 2022-08-28

**terencechain** 02:23
Hello. Do you know if the coinbase bootnode is up? Trying to sync beacon node to debug some issues.

**inphi** 02:32
I'm not aware of any CB bootnodes. But the other bootnodes for the devnet 1 are up.

**terencechain** 02:35
Ah. I was still using the old bootnode. Just got the new one. Thanks!


### 2022-08-29

**bridge-bot** 08:29
<gakonst> this might be a basic q, are there any links to the consensus client forks which implement 4844?

**bridge-bot** 08:29
<gakonst> is this the latest? https://github.com/Inphi/prysm/tree/inphi/clean-slate

**inphi** 15:35
the latest implementation is at https://github.com/Inphi/prysm/tree/inphi/terencechain-rebase. It's on a different branch for the time being because it contains changes that are incompatible with the current devnet.

We use  https://github.com/Inphi/prysm/tree/inphi/clean-slate for the devnet.


### 2022-08-30

**bridge-bot** 19:08
<inphi> hey asn. iirc it was about 20-30% of the runtime. Im mostly afk today, but i can get more precise profiles later.

btw, batching the modular inverse operations in the barycentric formula loop is quite effective. We're seeing a 3x improvement in blob verification. For transaction batches under 8, this is as fast as verifying aggregated blobs (without kzg proofs). While performance still falls behind as the mempool gets bigger, I'm pretty happy with this performance.


### 2022-08-31

**booklearner** 22:31
feel free to redirect me since this might not be the right channel, but in support of 4844 I want to get some continuous profiling going for both geth and prysm -- I'll add some of this instrumentation in my own fork but is there any general guidance for adding dependencies and tools that most likely will not be used in production (i.e. on mainnet nodes)?
I was looking at Pyroscope which has a really nice and intuitive UI (https://pyroscope.io/docs/golang/) which I'll expose on my own servers and make available as a dev resource

specifically, there's some config that needs to go in code that will be off by default but it's still extra code 🤷‍♂️

**terencechain** 22:42
prysm supports profling with `--pprof` flag, then you can use the UI like `go tool pprof -http localhost:7078  http://localhost:6060/debug/pprof/profile`

**terencechain** 22:42
not as pretty as Pyroscope though


### 2022-09-04

**mrabino1** 14:51
quick question.. for 4844.. has the expiration for the blobs been locked to 1 month or still an open point?

**roberto.bayardo** 15:43
It's still open I believe.


### 2022-09-08

**bridge-bot** 16:39
<gakonst> is there any eip4844 rust tooling? eg for crypto or for blob generation/retrieval etc

**bridge-bot** 16:41
<asn_d6> i wrote this tool that takes bytes and spits out blobs by packing the bytes to field elements near optimally: https://github.com/asn-d6/blobbers/blob/main/src/packer_tight.rs

**bridge-bot** 16:41
<asn_d6> i haven't seen any other rust tooling for 4844

**bridge-bot** 16:42
<asn_d6> i know that @inphi and team have tooling for golang

**bridge-bot** 16:42
<inphi> yeah. other than that, it's all golang atm

**lightclient** 20:24
FYI, this PR removing the system contracts was finally merged: https://github.com/ethereum/EIPs/pull/5353

**axic3354** 20:25
We'll never get system contracts at this rate, they always get shut down 😦

**lightclient** 20:36
what were the other system contract use cases you had in mind?

**axic3354** 20:37
There were multiple attempts over the years, the first one was for blockhash history. Though reading through 4844 again, `excess_blobs` doesn't feel like a good "system contract" candidate.

**lightclient** 20:39
Yeah I think in my mind the situation with 2935 was always that it would be unneeded post-merge because we can just access the history accumulator in the beacon state

**axic3354** 20:39
We could think about a generic data system contract however, if we think querying this data from within the system is beneficial. Because in that case we can avoid adding new opcodes for querying said data.

**axic3354** 20:40
I actually meant that attempt in 2017 (EIP-210), that was before even the separate beacon chain idea was conceived.

**axic3354** 20:42
I think so too, but independently of that it would be neat (gimmick?) having the complete mapping of hash -> blocknumber in the state.

**axic3354** 20:43
And the point of system contracts would be more in line with the thinking whether we can "move more of the system into contracts", which I think is a good question to explore. It could reduce client complexity.

**gakonst** 20:49
What is the current tempcheck on sidecar vs tightly coupling the blobs with the header?

**axic3354** 21:00
Left a bunch of questions regarding the opcode/precompile here: https://ethereum-magicians.org/t/eip-4844-shard-blob-transactions/8430

**lightclient** 21:04
I think sidecar is more appropriate. It is future compatible and CL clients already need to deal with getting out-of-order data (like attestations to blocks they haven't received)

**inphi** 21:04
We briefly looked into it last week with <@898563924440543283> @asn1 and <@415548822983278593>. I think we were in agreement that blobs should be included in the beacon block. And <@363800010518822915> shares a similar sentiment.

However, there's still some room in how to design the coupling. We could as you say, add the sidecar blob fields alongside the beacon block header. But we could also wrap the existing Beacon Block in a p2p message that includes the blob fields, so we avoid adding new fields to the beacon block.

**inphi** 21:07
<@543900561460822016> it's true clients already deal with out of order data. Though i think in the case of sidecars, it's more critical because block processing cannot proceed without the sidecar and vice versa. Terence illustrates a couple more implementation challenges with the sidecar model here - https://hackmd.io/_3lpo0FzRNa1l7XB0ELH7Q?view

**gakonst** 21:10
Is the concern that you're blocking on the sidecar? What are its failure modes?

**terencechain** 21:18
I think there were two things, and they are code implementation complexities: 
1. block cant be accounted for in forkchoice until the blob is seen, so client will implement a queue for it. Similar to attestation can't be processed today until the block is seen
2. sync a node start check point state syncing, it needs to back track N period of blobs. This becomes easier to reason if blob is part of the block

**bridge-bot** 21:22
<adietrichs> > <adietrichs>  I think the network wrapper for block + blobs makes most sense, keeping them separate from chain rules point of view, but bundling them in practice on the p2p (re @sharded_data_bot: <Inphi> [reply]: We briefly looked into it last week with @Roberto Bayardo @asn1 and @ansgar.eth. I think we were in agreement that blobs should be included in the beacon block. And <@363800010518822915> shares a similar sentiment.

However, there's still some room in how to design the coupling. We could as you say, add the sidecar blob fields alongside the beacon block header. But we could also wrap the existing Beacon Block in a p2p message that includes the blob fields, so we avoid adding new fields to the beacon block.)

**terencechain** 21:27
yeah. I kinda like that too

**gakonst** 22:54
Should there be an endpoint on the Consensus Client in a private API call which allows force-pruning the blobs?

**gakonst** 22:54
That way I can run an indexer on all my blocks (& expose them in whatever way) and immediately prune my Consensus Layer from redundant blobs

**bridge-bot** 22:58
<timbeiko> Couldn't that lead to people just deleting them without indexing/exposing them 😅?

**bridge-bot** 22:59
<timbeiko> (of course, people could do that anyways, but providing an API might make it more common)


### 2022-09-09

**bridge-bot** 03:05
<inphi> What was the reason for changing the base intrinsic gas from 21000 to 20000?

**bridge-bot** 08:00
<protolambda> > <protolambda>  It could encourage wider adoption, hopefully getting the majority of all users to use the same latest tx type. (the tx can have 0 blobs). Which offers fixed size tx fields/offsets, and merkleized contents. Can’t find rationale info in spec or website however. We should add that if we go for this change. And maybe I’m missing something. (re @inphi: What was the reason for changing the base intrinsic gas from 21000 to 20000?)

**sky.cactus** 10:53
We should not be using gas pricing as an incentivization tool.  Gas prices should represent operational costs.

**sky.cactus** 10:54
There are a bunch of behaviors we would like to encourage/discourage, but we shouldn't hijack operational cost pricing to achieve that.

**sky.cactus** 10:55
If two operations have the same operational cost, then they should have the same gas price.

**bridge-bot** 10:55
<adietrichs> I’m with Micah there, but at the very least a controversial step like that should have clear justification in the EIP.

**sky.cactus** 10:56
Though, reading over the EIP it appears the proposal is to change `G_transaction` to `20000`, but this is only mentioned in passing in a comment in the specification so at best the specification is underspecified.

**sky.cactus** 10:58
If the intent is to change `G_transaction`, then that should be a separate EIP that includes justification just like every other gas cost change.

**bridge-bot** 11:11
<protolambda> Agreed, it's not critical to the EIP, happy to remove it.

**bridge-bot** 14:08
<inphi> thanks for the clarification. We should remove it then.

**gakonst** 17:48
+1 on removing

**gakonst** 17:50
https://github.com/ethereum/EIPs/pull/5636


### 2022-09-12

**bridge-bot** 08:07
<asn_d6> So today I took a stab at updating EIP-4844 to bring the cryptography up-to-date with consensus-specs: https://github.com/ethereum/EIPs/pull/5649

For those who did not know, the cryptography of the EIP has been outdated for the past months (not wrong, but the code was ugly and would not run).

Anyhow, I took the controversial approach of linking to consensus-specs to avoid code dup, which I invite feedback on. Also, the PR won't merge even if we wanted it to, because eth-bot considers it an error to have non-relative links.


### 2022-09-17

**mariusvanderwijden** 20:01
We're trying to connect LH to the testnet, but the genesis.ssz doesn't parse correctly

**mariusvanderwijden** 20:03
Is there something we need to add to parse the genesis state?

**inphi** 20:03
which genesis.ssz are you using?

**mariusvanderwijden** 20:04
https://raw.githubusercontent.com/Inphi/eip4844-testnet/master/genesis.ssz

**mariusvanderwijden** 20:04
From the hackmd

**inphi** 20:08
You shouldn't have to do anything special to parse it. not sure why that's the case with the LH client. I can take a closer look at the problem in a couple of hours.

**mariusvanderwijden** 20:09
The issue LH has is: `Unable to parse genesis state SSZ: OffsetIntoFixedPortion(0)`

**inphi** 20:11
check if your copy has the correct checksum - https://github.com/Inphi/eip4844-testnet/blob/master/README.md

**mariusvanderwijden** 20:12
Yeah :/

**mariusvanderwijden** 20:24
Did you take the mainnet config and modify it to use 8 slots per epoch?

**inphi** 20:26
that's right. The full set of changes is in here - https://github.com/Inphi/prysm/blob/inphi/clean-slate/config/params/testnet_eip4844_config.go

**danielknopik** 20:39
That was the issue - we saw the 8 slots per epoch and decided to use the minimal specs (instead of mainnet specs but with 8 slots per epoch)

**danielknopik** 20:40
switching back to mainnet specs fixed the genesis loading 🙂

**inphi** 20:41
weird that the issue manifests as a parsing error.

**mariusvanderwijden** 22:09
Do you have an ENR for the bootnodes, or a UDP address? The hackmd only has a tcp one and lh needs udp apparently

**mariusvanderwijden** 22:11
Or can I somehow turn this `/ip4/34.123.216.69/tcp/13000/p2p/16Uiu2HAm1u3vdfHLVnHRJtHDxSMYhHgrRVhKxBXLbQ99b4deM8Yq` into udp?

**bridge-bot** 22:24
<inphi> here's one `enr:-JG4QExcHW3vzBcE0f_r-93nSA4iBy4qNLthSyTw7p0tlPwjMl1JVTAgLSNHLLZJzOGtelJO4sw37LliuHyJ55zN5J6GAYJLWTvzgmlkgnY0gmlwhCKq1cmJc2VjcDI1NmsxoQJT2d4jtKQbHNw3tZPLhoMlR73o5LNdi-bk_bYq6siwuIN0Y3CCdl-DdWRwgnZf`

**mariusvanderwijden** 22:24
Thanks!

**mariusvanderwijden** 22:28
Hmm still can't find peers, the enr looks good though

**bridge-bot** 22:30
<inphi> hmm try this one `enr:-JG4QK27MZvV3QbwdLt055Yhei27SjAsDXMFGCdl-Q7SDiCgR_qbiW3BmcOClehFVJgMa6IfjHeJBdbC0jvrr2NycOqGAYJLWb5kgmlkgnY0gmlwhCJE_eeJc2VjcDI1NmsxoQIecO7Y9C7J2Bs7RNxXaUkU6BfmPKIhEsDScKAoxENaRYN0Y3CCdl-DdWRwgnZf`

**mariusvanderwijden** 22:32
Nah, maybe just the hotel wifi though, will test in the morning, thanks for all the help!

**inphi** 22:37
note that the network id is not the same as mainnet's.


### 2022-09-18

**mariusvanderwijden** 03:51
It's 69 right?

**inphi** 03:54
yup

**mariusvanderwijden** 03:55
Hmm we have that

**inphi** 04:45
sent you a dm

**danielknopik** 08:35
now libp2p can't connect due to this: https://docs.rs/libp2p/latest/libp2p/core/upgrade/enum.NegotiationError.html#variant.Failed
we suppose you didnt do anything special with libp2p protocol negotiation?

**bridge-bot** 08:37
<protolambda> The fork digest, computed from configuration and genesis state, is part of the protocol id used in negotiation and exchange of messages. Looking at previous configuration issues, that’s likely the problem here

**mariusvanderwijden** 08:41
```
Sep 18 08:40:32.283 DEBG Handshake Failure                       reason: Incompatible forks Ours:02328408 Theirs:9c671128, peer: 16Uiu2HAmBQRRuf7dZYgoXDcafzdyGzsrA5Gtbet6gyP4r3w7zfkv
```

**bridge-bot** 08:42
<protolambda> The forkdigest is a mix of fork version, and genesis validator set hash tree root

**bridge-bot** 08:43
<protolambda> Probably just need to correct the fork versions in config or change the fork epoch numbers so the node uses the right one

**mariusvanderwijden** 08:45
> cfg.Eip4844ForkVersion = []byte{0x83, 0x00, 0x0f, 0xfd}

**mariusvanderwijden** 08:45
it's 83 not 03 ^^

**mariusvanderwijden** 08:46
We have 14 minutes left until submission :D getting kinda stressed bc of rust

**mariusvanderwijden** 08:57
Weird changing that did not change our fork digest

**mariusvanderwijden** 10:20
Found and fixed it, we're now getting a bunch of "NonLinearParentRoot" errors

**bridge-bot** 10:33
<dankrad> @xrchz and I are working on extending Ben Edgingtons c-kzg to include high-level functions that will do all the cryptography needed to implement 4844. The implementation work is actually pretty much done (thanks to excellent prior work by Ben), so we now need help to create the right interfaces for clients

**bridge-bot** 10:34
<dankrad> If you are interested this please join https://t.me/+R677gbCrlVoyYTk0 for discussion

**bridge-bot** 10:34
<dankrad> Current state of the work is here: https://github.com/dankrad/c-kzg/tree/lagrange_form

**Deleted User** 13:41
i was reading Vitalik's DAS/Sharding post (https://hackmd.io/@vbuterin/sharding_proposal#Why-not-just-use-DAS-and-not-committees) and it seems to me that the P2P layer would become extremely complex and potentially easier to disrupt. Is this the plan also for Danksharding?

**bridge-bot** 15:10
<dankrad> yes. This is definitely one of our biggest concerns right now with full sharding and data availability sampling. we're doing very active research into building robust DAS solutions

**bridge-bot** 15:17
<protolambda> Thinking about a leaner sampling network solution too, planning to present at devcon :)


### 2022-09-19

**timbeiko** 15:27
It seems there has been a decent amount of activity on 4844 over the past month - should we set up a community call sometime next week to debrief and align on next steps?

**timbeiko** 15:27
If there's interest, I'd propose Wed 14:00 UTC

**bridge-bot** 15:37
<tyneslol> We should be sure to include worldcoin because they have a trusted setup coordinator implemented

**bridge-bot** 15:41
<timbeiko> Are they in this channel?

**sauliusgrigaitis** 19:07
FYI if anyone looking for Rust port of c-kzg you can check https://github.com/sifraitech/kzg . There are also experiments with a few different ECC libraries besides blst. This semester we are going to update the codebase  for the 4844. There are also plans to write bindings for other languages.

**bridge-bot** 19:08
<gakonst> > <gakonst>  i also had seen https://github.com/proxima-one/kzg (re @sharded_data_bot: <Saulius Grigaitis> FYI if anyone looking for Rust port of c-kzg you can check https://github.com/sifraitech/kzg . There are also experiments with a few different ECC libraries besides blst. This semester we are going to update the codebase  for the 4844. There are also plans to write bindings for other languages.)

**bridge-bot** 19:09
<gakonst> > <gakonst>  this looks rly nice (re @sharded_data_bot: <Saulius Grigaitis> FYI if anyone looking for Rust port of c-kzg you can check https://github.com/sifraitech/kzg . There are also experiments with a few different ECC libraries besides blst. This semester we are going to update the codebase  for the 4844. There are also plans to write bindings for other languages.)

**sauliusgrigaitis** 19:40
Thanks, I wasn’t aware of proxima-one/kzg, but it doesn’t look similar to c-kzg, so it would take more efforts for 4844 compared to sifraitech/kzg.

**bridge-bot** 20:02
<tyneslol> > <tyneslol>  Not that I'm aware of, cc @protolambda (re @timbeiko: Are they in this channel?)

**bridge-bot** 20:05
<protolambda> > <protolambda>  There’s a separate channel focused on the KZG ceremony part, also with a discord-telegram bridge (re @tyneslol: Not that I'm aware of, cc @protolambda)


### 2022-09-20

**timbeiko** 15:24
Next 4844 breakout call has been scheduled for Friday Sept 30, 14:00 UTC - info here: https://github.com/ethereum/pm/issues/628


### 2022-09-22

**__flcl** 08:56
Hi guys! One more EL-side eip-4844 implementer here
<@159152274659082240> the clean-slate branch crashes on windows for me, on other side I saw a new branch - eip-4844. Is there any chance it's better to work on the eip using that branch?

**bridge-bot** 11:34
<adietrichs> I think it was <@539495253418180618> who pointed out that the new transaction type in the EIP do not follow EIP-1559 (e.g. it uses `max_basefee_per_gas` instead of `max_fee_per_gas`, which is a significant difference)

**bridge-bot** 11:35
<adietrichs> I assume this is not on purpose? I am about to open a PR for the fee market changes, could add a fix to the tx fields to that, unless people would prefer a separate PR for a fix

**bridge-bot** 12:41
<adietrichs> I went ahead with including it in my PR, which is now published:

**bridge-bot** 12:41
<adietrichs> https://github.com/ethereum/EIPs/pull/5707

**bridge-bot** 12:41
<adietrichs> would appreciate feedback, most of the changes are the result of a discussion with @vbuterin during SBC.

**protolambda** 12:50
<@415548822983278593> Changes look good to me, thank you. One small syntax nit though

**inphi** 12:56
hey <@277500722655002624> . Yes, please build on top of the eip-4844 branch as it's the most recent development branch. The clean-slate branch is old and is only used for the current devnet.

**__flcl** 13:07
Thanks! By the way, is the any chance some nodes of some *testnet* support the eip?

**inphi** 13:14
Do you mean if there are nodes running on a testnet right now that also supports the eip? If so, there aren't.

**danielknopik** 14:05
<@159152274659082240> , I suspect that there is a bug in the generated block types here: https://github.com/Inphi/prysm/blob/aee1a2db4e6c78c77e38949d2345c364fc5b41ee/proto/prysm/v1alpha1/generated.ssz.go#L5655 The size parameter to ssz.CalculateLimit is 0 for some reason, so ssz.CalculateLimit is returning numSize (or 1 if numSize is zero), so the limit provided to MerkleizeWithMixin is incorrect, as it should be 16, right? (this might be the cause why our Lighthouse fork disagrees with the parent roots in the devnet chain, but I am not 100% sure)

**inphi** 14:17
Yeah that's like a bug for sure in eip4844 prysm. The roots won't match if there are no kzgs commitments. Thanks for looking into this.
I'd love to add the Lighthouse fork to https://github.com/Inphi/eip4844-interop so we can better spot these issues.

**danielknopik** 14:31
I still need to clean it up a little and finish at least proper syncing of the sidecars 😅  but that is a fantastic resource for further testing, thx! I'll let you know when I'm happy with the fork, then you can add it.

**danielknopik** 14:34
(also, this fork might not make it as I am unsure how much time I can dedicate to it in the future and if the implementation nice enough to be continued by sigp or someone)


### 2022-09-23

**potuz** 22:03
Hi, a bit off topic but I couldn't find a better place to ask. I'm thinking on writing an informal essay on cultural shock and need some help. Can you give me a reference for the usage of the term "linear combination" in the context of elliptic curves? I can even settle for "scalar multiplication" in this context. An old or original reference would be great, but otherwise some big renowned person using this terminology would be good too. I know Vitalik uses it, but I'm looking for some pure mathematician and specifically not from the cryptography environment.

**bridge-bot** 22:24
<dankrad> most pure mathematicians would call it an "exponentiation" rather than a "multiplication" because they are used to a different notation for groups/elliptic curves (this is just a matter of definition, rather than one or the other being correct)

**kevaundray** 23:02
As dankrad mentioned, linear combination is another way to say multi-scalar multiplication or multi-exponentiation. Depending on whether you define your group using additive or multiplicative notation. 

If you want to look for references for the term "linear combination" and "elliptic curves" , there are some papers whom use the terminology "vectors" and "matrices" when referring to a set of group elements. You can see usage of this in section 1.1 of this paper <https://eprint.iacr.org/2019/944.pdf>

Section 2/2.1 also describes the dlog in terms of vector terminology, though this may be out of scope for the informal essay.

**kevaundray** 23:06
Another reference is Bootle's thesis on the _Ideal Linear Commitment Model_ where the prover and verifier send vectors in this ideal model, which is then instantiated using groups.

<https://discovery.ucl.ac.uk/id/eprint/10079416/1/Bootle_000_Thesis.pdf> Skimming that paper or grepping for "linear combinations" should yield a ton of results concerning linear combination of group elements


### 2022-09-24

**potuz** 12:24
Do you have a reference for this? No pure mathematician I know would use this term either. Thanks <@427491045308235776> for the references. Both are in computer science or applied sciences and both help in my view of this culture shock. Wondering if there's someone in mathematics that uses this terminology

**kevaundray** 12:38
Oh that’s surprising, what would they call the action of repeatedly applying the group operation to the same element?

**potuz** 12:40
Oh that's the Z action on any abelian group, so we would call that a multiplication. But I've seen the term "scalar multiplication" being used here a lot for  `a P` where `a` is in the base field (interestingly enough called here also the "scalar field " because of this reason I assume) and P being a point in the curve

**kevaundray** 12:56
Oh I think that’s where the disconnect is, as that’s usually called an exponentiation by cryptographers.


So given a group (G, *) we define an exponentiation to the power of k as:

X* X* X* X <- k times 

This would be written as X^k 

Since X is a group element, you can think of it as an elliptic curve point.

If I follow your additive notation. I could define the group as (G, +)

Instead of exponentiation, we define a multiplication of X k times as:

X+X+X+X <- k times

This would be written as ‘k X’

A lot of people tend to use additive notation, so multiplication means to apply the group operation to an element k times in this context

**potuz** 13:02
`X+...+X`(k times) would be written as `k X` the same way in any Abelian group and this is fine. No need to explain me the concept, I'm not asking to what the operation is, I'm asking where can I find references for it. But notice that I'm referring explicitly to the situation where `k` above is not in Z (which is correct) but the situation where `k` is in `F_q` and a "representative" is used. I can find you a lot of references for people in this community  using this terminology.

**kevaundray** 13:03
The term scalar multiplication comes from the fact that given a field of prime characteristic F_p, I can define the elliptic curve group as E(F_p) or E/F_p , not quite sure what the convention is with pure mathematicians.

E(F_p) is a group and in particular we choose E(F_p) such that it has a large prime order subgroup. This subgroup has order ‘r’ so we define another field F_r called the scalar field. 

Since we only want to operate over the prime order subgroup, we then just use the term scalar multiplication to denote repeatedly applying the group operation r or more times

**kevaundray** 13:04
Since the group of prime order is cyclic

**potuz** 13:07
Again, the Z-module structure on the abelian group `E(F_p)` is clear, I don't want you to explain me what do you mean by "scalar multiplication". I am looking for original references or big names calling "scalar multiplication" when they abuse the notation and act by elements in the base fields, represented as integers. I can show you documents by Vitalik or Dankrad using explicitly this. I want some names/papers from other areas perhaps.

**potuz** 13:18
By the way this is just a tiny bit of what I am planning to write about what someone coming from math has to relearn when entering the world of crypto. Things like "polynomial evaluations" on points of elliptic curves gives me the shivers still

**kevaundray** 13:20
Ah I was doing some accounting to confirm that I understood your question correctly.

It’s the scalar field and not the base field in this case.

F_p is referred to as the base field and F_r the scalar field

It’s a good question as to where the notation originated from, I can’t quite scratch where I originally saw it being used (it was quite an old paper, where they explicitly noted that they were abusing the notation)

**kevaundray** 13:23
Does this help any with the polynomial evaluation topic?
[attachment: Screenshot_2021-11-22_at_17.56.53.png]

**potuz** 13:24
It does not matter if you take F_p or F_r as "scalar field", E(F_p) is not a module over either, the multiplication from F_p or F_r is not well defined on either.

**potuz** 13:25
right, that notation for polynomials giving rise to points on curve is another instance of this abuse of notation

**kevaundray** 13:26
Yep I was not refuting that, just noting that in line with the abuse of notation, they would have used scalar field and not base field

**bridge-bot** 20:50
<dankrad> Wait where is the abuse of notation here?

**bridge-bot** 20:51
<dankrad> if r is the order of the elliptic curve (subgroup) E, then E is an Z_r module. (A vector space in fact since F_r is a field)

**bridge-bot** 20:51
<dankrad> I don't think there is any abuse of notation whatsoever

**potuz** 20:57
This is false, an Fp module is a rational variety (think P1 in dimension one, so genus zero) not genus one

**bridge-bot** 20:59
<dankrad> I am going by this definition: https://en.wikipedia.org/wiki/Module_(mathematics)

**bridge-bot** 20:59
<dankrad>
[attachment: file_1.jpg]

**bridge-bot** 20:59
<dankrad> Does it not fulfill that?

**bridge-bot** 21:05
<dankrad> It is however not an F_p module, that is correct

**bridge-bot** 21:06
<dankrad> It is only an F_r module if you define the addition as the elliptic curve group operation and the scalar multiplication as the repeated addition x times for x*G

**potuz** 21:08
Sure, I don't dispute that as mere "sets" when you take points of an elliptic curve they form an abelian group, so they are always a Z-module. IF moreover you take torsion points these are a finite Abelian group and therefore they will be Z_n modules for some n... I don't dispute this at all. Just that I do not know math literature that uses this linear structure referred that way. Specifically, in a bunch of articles related to 4844 that I am reading now, there's an identification of this Z_n with F_q, the base field of the curve, and this is what brought me here

**bridge-bot** 21:12
<dankrad> That would be a mistake, can you point to where this happened? F_q != F_r

**bridge-bot** 21:14
<dankrad> But why is it important whether a "pure mathematician" has spoken of an elliptic curve subgroup as an F_r module/vector space? You do agree that it is one, and therefore there is nothing wrong with calling it a scalar multiplication.

**potuz** 21:16
I didn't want this to become a math discussion since I just wanted to have some references. But just to be precise: mathematicians view elliptic curves as geometric objects. If they are defined over a field F_q, you can take points E(R) over any other F_q algebra R. The group operations of E make E(R) a group, but as a group this is just a set, while E, the underlying geometric object is more than a group, the group operation is nice with the geometry (it's a morphism of schemes). This "linear" operation is not compatible with the geometry, that's why I don't recall seeing explicitly anything like this, nor polynomials with values on E, etc... I don't think there's anything wrong in the literature here, just is a suprising terminology and I'm trying to track references to see if there are branches of algebraic geometry that use this, or if this is contained to cryptography.

**potuz** 21:18
This is just a tiny point of the things that I find a "culture shock" in that there are intersections of topics with different notations, I'm just writing a little essay with these diverging branches and I want to know if this particular one is really a divergence or is my lack of knowing the literature (since I'm not a pure geometer per se and when I do I work in characteristic zero).

**bridge-bot** 21:21
<dankrad> I mean maths is all about abstraction and we are just abstracting away the geometry because it is not relevant for using the elliptic curve group in this way. To us it is just an F_r module. We have definitions like this in maths exactly for the reason that we can talk about objects independently from their underlying structure.

**bridge-bot** 21:22
<dankrad> For this reason I am pretty sure that pure mathematicians have talked about this structure as an F_r module as well, since it is just a natural thing for them to do, but I could not give you a reference

**bridge-bot** 21:22
<dankrad> anyway if you find places where we've incorrectly identified F_q and F_r I would still be highly interested

**potuz** 21:33
yep, trying to refind some early writings on this, but I looked at yours and Vitalik and you use correctly F_p for the order of the group...

**jimmygchen** 23:03
hi all, I'm having some issues running a node on the devnet following the instructions from here https://hackmd.io/@inphi/SJMXL1P6c#Peering
For some reasons, my CL and EL seem to be waiting on each other infinitely:
- geth: `Local chain is post-merge, waiting for beacon client sync switch-over...`
- prysm: `INFO powchain: terminal difficulty has not been reached yet latestDifficulty=0 terminalDifficulty=40`

I'm also having issues getting a peer on prysm, getting some goodbye messages from peers due to fault error. 
I'm running the node on Ubuntu 22 on MacOS with intel CPU. Any help appreciated!
[attachment: unknown.png]

**inphi** 23:59
the beacon chain bootnodes were updated recently. We added a new bootnode with better connectivity. In case you haven't already, try updating your prysm node using the latest changes at https://github.com/Inphi/prysm/tree/inphi/clean-slate and let me know if that works.


### 2022-09-26

**jimmygchen** 04:46
Thanks <@159152274659082240> , looks like they're now syncing

**bridge-bot** 13:42
<asn_d6> @inphi and everyone else implementing 4844. Here are some crypto updates for EIP4844. Just a different way of ordering the roots of unity around the code. The aim is to bring the cryptography closer to the danksharding, and to make the commitments between 4844 and danksharding compatible.

Please see https://github.com/ethereum/consensus-specs/pull/3006 .

**bridge-bot** 13:42
<asn_d6> Got merged in https://github.com/ethereum/consensus-specs/commit/f4ba8b55ee833cc9e1be014fb2fd06ea682f2d53

**bridge-bot** 13:42
<asn_d6> Let us know if you have any questions.

**bridge-bot** 14:44
<inphi> thanks for the heads-up asn. will take a look in a bit.

**abdel.stark** 15:58
<@973581740734050334> are you working on the blob spammer tool ?
If yes I am curious to know what stack you will use to implement it. Specifically on how you plan to send transactions since the new format is only available in the forks of Geth and Prysm for the devnet.
Maybe you could implement the spammer as a wrapper of <@159152274659082240> blob-utils tool (in Go).
<@456226577798135808> I created an issue in `ethers-rs` for the support of EIP-4844 transaction format, I saw you posted a comment in another issue about that. I added some open questions in the issue, like what lib to use for SSZ encoding: https://github.com/gakonst/ethers-rs/issues/1742

**abdel.stark** 16:13
<@486501030046203915> did you start looking at the economic incentives side of things regarding EIP-4844 ? I would be curious to hear your thoughts on the new fee market for blobs.

**abdel.stark** 16:15
For example <@301186049323958275> suggested during the breakout room #3 that we could tune the constants of EIP-1559 model to have it less agressive in terms of adjustment for the blob market base fee. I think it would be an interesting approach, and that your 1559 simulators could be tweaked to evaluate different scenarios
https://docs.google.com/document/d/1KgKZnb5P07rdLBb_nRCaXhzG_4PBoZXtFQNzKO2mrvc/

**timbeiko** 17:23
Ansgar has been looking at this, and after a bunch of discussions, this is the latest PR:  https://github.com/ethereum/EIPs/pull/5707

**barnabemonnot** 20:29
I have not looked at it in a while, but checked the PR that <@552133098075193354> just sent, will also check with <@415548822983278593> if more analysis is helpful!

**bridge-bot** 21:12
<asn_d6> > <asn_d6>  yep let me know!! (re @inphi: thanks for the heads-up asn. will take a look in a bit.)

**bridge-bot** 21:12
<asn_d6> i also updated the EIP PR that brings the EIP cryptography up to date: https://github.com/ethereum/EIPs/pull/5649#issuecomment-1258635375

**bridge-bot** 21:12
<asn_d6> not much to do there from our side, it's mostly on the side of the EIP editors to accept/merge it

**gakonst** 21:20
Responded in the issue, thx. We could easily write a tx spamming tool then. I personally also like the idea of using https://github.com/tsenart/vegeta + https://github.com/shazow/ethspam/. I tried doing a variant of that for raw eth transactions with https://github.com/gakonst/eth-vegeta/ + https://github.com/gakonst/spammers. So we'd generate a bunch of json rpc requests and then submit them en masse with vegeta, which is a well optimized load testing tool.

**booklearner** 22:24
👋 hey, not actively working on it yet (been knocked out by covid for the last month) but yeah it's something I have in my backlog to look at -- I have `blob-utils` as a reference so yeah that was the idea! I'd probably just use Go (if that's what you meant by stack?). I'm going to be running devnet nodes along with some observability tools I'll make available (basic monitoring + I want to run some continuous profilers so we can get granular perf results from blob txs)
https://github.com/mdehoog/eip4844-testnet <- this to join the existing devnet
happy to chat further, just lmk

**booklearner** 22:32
I'll look through these tools -- thanks for sharing!


### 2022-09-27

**abdel.stark** 05:58
Awesome, let's do that!

**abdel.stark** 06:01
Ok great. Yeah that's what I meant by stack. I think that's fine if we have 2 different spamming tools in 2 different languages.  Or you could contribute to the Rust spammer if you prefer, just take whatever you are more comfortable with. And this is a good thing that you plan to add observability tools and profiling, this will be very helpful.I hope you are doing better now and that you totally recovered from Covid, take care mate.

**abdel.stark** 06:01
Cool, thanks Barnabé.

**abdel.stark** 15:41
<@486477492434239488> here are some test vectors:
[attachment: eip4844_test_vectors.json]

**abdel.stark** 15:41
I also forked blob-utils of <@159152274659082240> to add a test file to generate some test vectors in case you need more scenarios: https://github.com/abdelhamidbakhta/blob-utils/tree/feature/test-vectors
To generate new test vectors you can simply add test cases and run:
```bash
go test
```
It will generate new JSON file under `/tmp/eip4844_test_vectors.json`

**abdel.stark** 15:46
Btw <@552133098075193354> that makes me think that the effort regarding reference tests should start sooner rather than later, it will simplify onboarding new EL and CL teams to work on their implementation. What do you think ?

**bridge-bot** 15:47
<timbeiko> > <timbeiko>  yep, that's definitely something w'e've been blocked on, at least on the EL side. On the CL, I think Danny and others have started writing spec tests? (re @sharded_data_bot: <Abdel | StarkWare> Btw <@552133098075193354> that makes me think that the effort regarding reference tests should start sooner rather than later, it will simplify onboarding new EL and CL teams to work on their implementation. What do you think ?)

**bridge-bot** 15:48
<timbeiko> That said, there are stil open PRs to the spec, so it might be worth resolving those first, or at least starting with coverage of areas unchanged by those

**abdel.stark** 15:55
Makes sense, thanks Tim

**abdel.stark** 15:56
you can use directly <@159152274659082240> canonical repo: https://github.com/Inphi/blob-utils
It contains now the test file to generate test vectors

**bridge-bot** 17:07
<protolambda> invite link of the telegram channel this is bridged to, if anyone likes telegram better than discord: https://t.me/+QmETxijHPZcwYTgx

**gakonst** 17:36
Sweet - thx


### 2022-09-28

**sky.cactus** 04:54
Why anyone would prefer TG over Discord is beyond me.  TG is just strictly worse on all fronts for group chats.

**bridge-bot** 09:42
<dcbuild3r> > <dcbuild3r>  Many people have an aversion to how cluttered discord is. Telegram is barebones and just having a group chat you can easily access for a specific topic is a much better UX than a discord server for most things. (re @sharded_data_bot: <Micah> [reply]: Why anyone would prefer TG over Discord is beyond me.  TG is just strictly worse on all fronts for group chats.)

**timbeiko** 14:39
Friendly reminder - we have a 4844 breakout room scheduled for Friday 14:00 UTC. Agenda & zoom link here: https://github.com/ethereum/pm/issues/628 will be recorded and uploaded to YT afterwards.

**bridge-bot** 14:41
<asn_d6> <@552133098075193354> I will unfortunately not be able to attend that one. I think @dankrad can give all the updates on the reverse bit ordering PR and KZG client libs though!

**bridge-bot** 14:42
<timbeiko> Cool! main question about that PR that I wanted to make sure we cover is whether we should block the next devnet on it or not.

**bridge-bot** 14:43
<asn_d6> I think it shouldn't be too hard to hack that PR on the clients. But if it seems like too much work, probably not worth delaying a devnet for it. It can be done on the next one.

**bridge-bot** 14:48
<timbeiko> right, it's both a question of implementation and also overhead of restarting things and "timing" - if the PR is merged in 3 days then it makes sense to hold off the devnet a few more days to implement it, but if we expect a week or two of back and forth on it, then probably best to wait

**bridge-bot** 14:48
<timbeiko> we also definitely want to have https://github.com/ethereum/EIPs/pull/5707 merged before the next version of the devnet

**bridge-bot** 14:50
<asn_d6> > <asn_d6>  the PR has been merged on the spec side (re @timbeiko: right, it's both a question of implementation and also overhead of restarting things and "timing" - if the PR is merged in 3 days then it makes sense to hold off the devnet a few more days to implement it, but if we expect a week or two of back and forth on it, then probably best to wait)

**bridge-bot** 14:55
<timbeiko> > <timbeiko>  oh, right! (re @asn_d6: the PR has been merged on the spec side)

**bridge-bot** 14:55
<asn_d6> it's all about the impl side now

**inphi** 20:13
With the possibly upcoming harforks for eip4844 (and withdrawals), has there been any discussion on how the upgrade will be scheduled and triggered? Either proposal affect both EL and CL at the same time and would need some coordination to avoid compatibility issues.
<@360491619402776577> drafted a PR for geth to move to a slot-based fork in EL. Is that all that'll be needed?

**bridge-bot** 20:14
<timbeiko> It's still TBD, and there were discussions of potentially using timestamps on the EL, but I guess that would be pretty independent of any single EIP?

**bridge-bot** 20:26
<inphi> Using timestamps would be the easiest to implement fwiw. With eip4844 anyways, it introduces new payloads post-fork So doing this will simplify block building interactions by alleviating the need to support multiple payload types in a beacon client.

**timbeiko** 20:28
That is my (non engineer) intuition as well, but <@360491619402776577> seemed to disagree!

**mariusvanderwijden** 20:35
I implemented it just in case. We (geth) would like to go back to a blocknumber based fork system

**bridge-bot** 20:36
<timbeiko> Is there a way to do block nubmers without having slot -> block gaps for the fork?


### 2022-09-29

**daniellehrner** 08:31
Do we know already how much the minimum bandwidth for nodes will increase with 4844? I saw some discussions on Twitter, but I don't know if anybody was yet able to do some real world measurements.

**sky.cactus** 09:20
Why?

**bridge-bot** 09:21
<asn_d6> why what?

**sky.cactus** 09:21
It *feels* super trivial to just have `if (block.timestamp >= X) ... else ...`, which feels almost identical to `if (block.number >= X) ... else ...`.

**sky.cactus** 09:22
Hmm, does the bridge not include details of what I replied to?

**bridge-bot** 09:22
<asn_d6> oh it doesn't . thought you were questioning the use of metrics wrt bandwidth usage.

**sky.cactus** 09:22
Ah, no.  Was questioning Geth's desire for block number based forking.

**bridge-bot** 09:23
<asn_d6> ack ack

**mariusvanderwijden** 09:23
The problem is that we won't have `if (block.timestamp >= X) ... else ...`, but rather `if (block.timestamp >= X) ... else if (block.number >= X) ... else if (!config.ismerged && block.terminaltotaldifficulty >= X) ...`

**sky.cactus** 09:24
I am pretty strongly in the camp that we should try extremely hard to not require EL/CL forks to happen at the same time.  One of the two should always come first and be compatible with new and old versions of the other, then the other would come second once the first is running smoothly.

**mariusvanderwijden** 09:24
We still need to support full syncing as well as testnets/private networks

**sky.cactus** 09:26
Is the difference just that the first of these two is more consistent internally?
```ts
if (block.number >= cancun) ...
else if (block.number >= shanghai) ...
else if (block.number >= merge) ...
else if (block.number >= berlin) ...
else if (block.number >= london) ...
...
```
```ts
if (block.timestamp >= cancun) ...
if (block.timestamp >= shanghai) ...
else if (block.number >= merge) ...
else if (block.number >= berlin) ...
else if (block.number >= london) ...
```

**sky.cactus** 09:27
You could just update geth to retroactively use timestamps for all past upgrades.  Would be a one time task of collecting all of the upgrade timestamps for all of the currently supported testnets and mainnet and swapping them out in config files.  Of course, this will break anyone with a custom testnet config as they'll need to do the same thing.  Feels like it could be a good one-time-breakage for reduced long term maintenance?

**sky.cactus** 09:28
For example, I would do the same for The Merge so The Merge doesn't have this weird custom fork logic in it and instead it just forks on the first block with timestamp >= X.

**inphi** 14:26
<@301186049323958275> What's your actual argument here against EL and CL forking at the same time?
I'm not opposed to having one of EL/CL forking first. But like you said, once we commit to a particular upgrade dependency, then future forks must be bound by it. Otherwise, if we later decide to flip the upgrade dependency, the newly dependent network will now have to maintain both backwards and  *forwards* compatibility. Perhaps this will never be a concern (my thinking is that the CL always upgrades first).

**sky.cactus** 15:53
Changing two things at once is more risky than changing one thing at a time.

**sauliusgrigaitis** 16:23
This applies more in the cases where CL and EL hardforks do not introduce features that needs both CL and EL changes. Otherwise it becomes much more complex situation where hardfork actually doesn’t activate new features until the other side hardforks. At the code level it’s also ugly. Hardforks are often pretty nicely organised via pattern matching or so, but with CL/EL hardforking at different times we will need to have either PreForkName and PostForkName hardforks instead of ForkName hardfork, either a sea of if/else statements inside ForkName fork code.

**sky.cactus** 16:48
I think that the risk of changing two things at once is higher than the risk of increased complexity in one of the two clients.

**sky.cactus** 16:48
I also think we likely can often take measures to reduce the complexity risk, while it is much harder to reduce the "changing two things at once" risk because it is unknowns.

**bridge-bot** 16:49
<timbeiko> Is it? In the case of withdrawals, for example, allowing them on the CL side before they activate on the EL means they "pile up"  between the CL epoch activation and EL block activation.

**bridge-bot** 16:49
<timbeiko> For 4844 it's less of a problem because the EL is the side initiating blob txns, so it's fine for the CL to be ready "before", but if anything is initiated by the CL, you need to deal with the "lag", which also introduces complexities/risks

**sauliusgrigaitis** 17:01
I think that’s undervaluing the risk that comes from the complexity introduced in the clients. This complexity alone is high enough and  may be higher than the changes itself. Also, the felling of “EL (or CL) hardfork went fine” will often be false, as most of the features will not be activated until the other side hardforks. So big bang will actually be when the second hardfork activates the features in the first hardfork. So if hardforks are related I would strongly advice to do it at once.

**bridge-bot** 17:04
<timbeiko> To argue against myself - one thing that was nice with The Merge is that Bellatrix allowed us to see what % of the network validators had upgraded correctly before the actual code changes kicked in. So perhaps if we want to keep things separate with cross-layer functionality, we re-use the same pattern of the CL side waiting for a trigger on the EL before activating new functionality.

**bridge-bot** 17:05
<timbeiko> So, in the case of withdrawals, you have something like Capella go live on the CL at Epoch X, and ping the EL to see if it's reached the Shanghai fork block Y and only begin to process withdrawals then.

**sky.cactus** 17:06
We can enable withdraws on the EL side first, without any backward compat issues.

**sky.cactus** 17:07
EL adds code to handle withdrawals, but CL doesn't yet send any withdraws.  Then the CL activates and starts sending withdraws.

**sky.cactus** 17:07
API versioning is the bigger issue here I think.

**bridge-bot** 17:09
<timbeiko> > <timbeiko>  The challenge with that is if validators are offline, and the CL activation ends up happening before the EL has reached the correct block height (which is fixed by using timestamps on both sides, but that was contentious earlier). If CL is always first, you can keep using Epoch + Blocks (re @sharded_data_bot: <Micah> [reply]: We can enable withdraws on the EL side first, without any backward compat issues.)

**sky.cactus** 17:10
Oh, I'm proposing you don't schedule CL until EL is released.

**bridge-bot** 17:10
<timbeiko> Ah, right

**sky.cactus** 17:10
1. Schedule EL to accept withdraws.
2. Hardfork EL.
3. Verify no problems.
4. Schedule CL to send withdraws.
5. Hardfork CL to send withdraws.

**sky.cactus** 17:11
It has a nice clean ordering, with minimal need for backward compatibility code (and the little there is can be removed after the CL fork).  Very minimal complexity risk introduced, and maximal protection against unknowns of changing two things at the same time.

**bridge-bot** 17:11
<timbeiko> Yeah, the comms/coordination overhead around this is a bit worse, but it's not the end of the world.

**bridge-bot** 17:12
<timbeiko> I don't like it, but don't dislike it enough to die on the hill against it 😅

**sky.cactus** 17:12
It also allows us to test withdraws in mainnet shadow forks that *only* involve CL changes, rather than needing to have shadow forks that change both EL and CL.

**bridge-bot** 17:12
<inphi> Just want to point out that with 4844, the CL has to be ready first so that it can handle 4844 payloads provided by the EL.

**bridge-bot** 17:13
<timbeiko> Right, so that's the "easy" case because it's like The Merge

**bridge-bot** 17:13
<timbeiko> but if it's bundled with Withdrawals in a fork, we need to ensure both "directions" work

**sky.cactus** 17:58
CL's next fork can add 4844, EL's next fork can add withdraws.  Then EL's second fork adds 4844, and CL's second fork adds withdraws.  They don't need to be coordinated other than ordering (CL and EL forks can happen mostly in parallel other than scheduling the fork dates).

**bridge-bot** 18:03
<timbeiko> If those forks happen two weeks apart, sure. If they happen 6 months apart, that seems like a logistical nightmare, and leave users without anything of value until the second fork kicks in.

**sauliusgrigaitis** 18:25
I’m wondering why we can’t embrace (virtual) single client concept. Life would be much easier. The idea is to design upgrades assuming that CL/EL is a single client. This should help to avoid a lot of mumbo jumbo that is associated with such dual client approach. This excitement of dual client different forking possibilities should fade out after the first unsuccessful hardfork.

**bridge-bot** 18:39
<timbeiko> I think we want to retain the possibility of having only one side fork, so that it is easier in case of emergency fixes, but agreed that ideally we hide as much of that complexity in the default case from users. Simultaneous, timestamp based forks seem like the "cleanest" option for that, but clearly they come at some costs.

**potuz** 21:36
I don't think doing block height is possible if we're doing both upgrades at the same time <@360491619402776577> , at least I don't see how. However if the upgrade is **only withrawals** on the CL side, then I think we can do  EL first and then CL without much more trouble. But I imagine that this will force the EL to consider blocks with missing withrawals as blocks with zero withrawals until the CL upgrades, and that seems to me more problematic than doing timestamp

**timbeiko** 21:39
> But I imagine that this will force the EL to consider blocks with missing withrawals as blocks with zero withrawals until the CL upgrades, and that seems to me more problematic than doing timestamp

I don't understand this - the EL can't assume each block has a withdrawal no matter what?

**potuz** 21:44
We won't send withrawals in the blocks between the EL HF height and the CL one. So the EL needs to treat those blocks as having no withrawals

**potuz** 21:45
Then when we do fork we will start sending an empty list of withrawals instead

**ajsutton** 21:46
And the CL will have to be updated to handle the EL suddenly returning an empty list of withdrawals before the CL hard fork.

**ajsutton** 21:46
From any get payload body type methods.

**inphi** 21:47
Sounds like we've got the upgrade backwards. Shouldn't the CL upgrade first then to avoid this?

**ajsutton** 21:48
No can’t do it the other way because the EL has to process withdrawals the CL sends. Otherwise we’d withdraw and burn validator funds.

**timbeiko** 21:49
Unless we use a timestamp and can assume they happen at the same time 😅

**ajsutton** 21:50
Fundamentally you can’t say wether it’s simpler and/or safer to do separate or coordinated upgrades until you actually look at the specific changes required for a particular feature.
I’m all for decoupling things and doing frequent small releases but there is huge danger in “decoupling” things that are really coupled.

**inphi** 21:50
I'm thinking, like we have a HF in CL first so it can handle withdrawals, but block that functionality until the EL HFs. Then we have another soft/pseudo fork to unlcok withdrawals.

**inphi** 21:50
but again, this is just convoluted

**ajsutton** 21:50
Now we’re doing three hard forks - two decoupled and one coupled. Better to do one coupled fork

**ajsutton** 21:52
I’m all for forks happening by timestamp. So much simpler to reason about.

**ajsutton** 21:52
We still don’t have to do them at the same time but we can. And everyone knows exactly when the fork will happen

**djrtwo** 22:09
Some quick notes on coupling (or not) BeaconBlocks and Blobs in 4844 networking
https://notes.ethereum.org/RLOGb1hYQ0aWt3hcVgzhgQ?view


### 2022-09-30

**sky.cactus** 03:48
> I imagine that this will force the EL to consider blocks with missing withrawals as blocks with zero withrawals until the CL upgrades
Why do you think this would be problematic?

**sky.cactus** 03:49
This is an API issue, not a consensus issue.  API changes don't happen with forks (I don't believe EL clients have the ability to have the API change based on the current block height/timestamp).

**ajsutton** 03:50
That's not really relevant - we still need it to happen ahead of the EL upgrade or stuff breaks.  So we have to make sure all users upgrade their CL, then upgrade their EL, then upgrade their CL again. And we failed to decouple the upgrades because the EL upgrade required changes on the CL side.

**sky.cactus** 03:51
I think this gets to a real problem that we need to address which is API versioning.

**ajsutton** 03:51
So we wind up with more complexity and more interaction models to test which increases risk when we were trying to reduce it.

**sky.cactus** 03:51
We have been hand waving over this problem for a while, but it really does need a solution.

**sky.cactus** 03:53
Unless we want to require users to update both of their clients simultaneously, we will need the EL to be able to function with a CL that doesn't support receiving empty withdraw lists (assuming that is how the spec works out).

**ajsutton** 03:53
API versioning doesn't really help though - you have to get the CL upgraded to the new version or do the testing to ensure the required changes are actually backwards compatible for all real implementations.  The bottom line is that the EL will change behaviour in a way that affects the CL. The changes are not actually decoupled. So the simplest option is just to do them at the same time.  Pretending they're decoupled when they're not introduces a lot of complexity and risk.

**sky.cactus** 03:53
I don't think it is pragmatic to require *users* update two clients in lockstep.

**ajsutton** 03:53
If we omit empty withdrawal lists then that's a weird quirk we have to live with in the API forever.

**ajsutton** 03:54
Why not? It's much simpler for them to do both updates at the same time and monitor a single hard fork than it is to do them at different times.

**sky.cactus** 03:54
This gets to Peter's point argument in ACD (I think) a while ago where we really need to have a process for API versioning and deprecation specifically so we *don't* have to continue supporting this stuff indefinitely.

**sky.cactus** 03:55
This is a broad problem that extends well beyond the topic of hard forks that needs to be solved, and once we have solved it we can use that solution for decoupled forks.

**ajsutton** 03:55
But then we just have a separate upgrade cycle somewhere which is the original problem.  We don't *have* a versioning issue if we upgrade both at once because we know they will both activate the new field at the same time.

**ajsutton** 03:56
Not saying that having a clear approach to migrating APIs is a bad thing, but it doesn't solve this issue.

**sky.cactus** 03:57
This solution adds complexity to release processes for clients because now they need to maintain a security fixes for old versions because you **cannot** upgrade to new version X until all EL/CL clients are ready for a massive simultaneous release since there is an API change included.

**ajsutton** 03:57
As a client dev I can say that's not true.  We didn't do it for Altair or Bellatrix, both of which involved significant API changes.

**sky.cactus** 03:58
API changes that are backward incompatible?

**sky.cactus** 03:58
Meaning, you could not update either side of the API without updating the other; they had to update in lockstep?

**ajsutton** 03:59
Yes. Blocks changed in both upgrades and the API between the validator and the beacon node had to adapt to that.  Because the change happened in lock step, it just worked.

**ajsutton** 03:59
There's already a hard dependency because you can't work with an Altair block after the Bellatrix upgrade so it's quite natural for the API to also handle that change.

**sky.cactus** 04:00
It will work until it doesn't.  e.g., if you have a security vulnerability you need to fix and you already implemented the backward incompatible API change, now you need to apply the security fix to both head and an old version without the API change.

**ajsutton** 04:01
Again, I'm a client dev.  I have been living this and dealing with these issues.  You're wrong.

**sky.cactus** 04:01
Or you keep the API change in a feature branch and spend resources constantly maintaining it until it is released, but even that has some raciness if the security vulnerability shows up during the 1-2 month long release process.

**ajsutton** 04:01
Sorry to be blunt but you're making up issues that just don't come up.

**sky.cactus** 04:02
These are issues that aren't specific to Ethereum.  There is a good reason that companies try to avoid lockstep API changes in production systems.

**sky.cactus** 04:03
And while I don't write an Ethereum client, I *have* had to maintain production code with an exposed or consumed API where turning off the system to do lockstep upgrades wasn't a viable option, and the option of trying to update both simultaneously is always brought up as the "easy" solution and it never ends up actually being easy.

**ajsutton** 04:04
The book "Continuous Delivery" by Jez Humble and Dave Farley would be excellent reading on how to make this work without feature branching and backporting etc.

**sky.cactus** 04:05
Is there a TL;DR version (e.g., blog post) that doesn't require me to buy and read a book?

**sky.cactus** 04:06
In my experience in the industry, "continuous delivery" *never* involves lockstep upgrades because it creates coupling in your release pipeline between disparate components (often developed by different teams).

**ajsutton** 04:06
You can start with https://continuousdelivery.com but I'd read the book before arguing that you can't manage this stuff effectively.

**sky.cactus** 04:07
I think one *can* pull it off, but it requires significantly more effort than designing systems that don't require as much coordination to deliver/deploy.

**sky.cactus** 04:07
i.e., API versioning and negotiation

**ajsutton** 04:09
Shrug. What would I know? I'm just a client dev who's been dealing with this exact issue...

**sky.cactus** 04:11
Just to make sure I understand correctly: the Altair and Bellatrix upgrade both required users to update their consensus client and validator client to specific versions simultaneously, and if they updated either their consensus or validator client without updating the other their setup would break?

**terencechain** 04:15
This is true for prysm. With hard forks we typically advertise it as a major release meaning it's not backwards compatible between BN and VC

**sky.cactus** 04:18
How many different validator clients are there?  Does each consensus client team produce their own validator client, or is it mix and match like EL/CL combinations?

**ajsutton** 04:27
No this wasn’t the case for Teku. You needed to have upgraded both by the time the fork happened but that’s required anyway because the hard fork changed behaviour not just the API. 
But you could upgrade one before the other before the fork and it would work because neither side added or expected the new fields in the blocks.

The hard fork activated at the same time (same epoch start) for both the beacon node and validator client and then they both added and expected the new fields.

**ajsutton** 04:28
So the deployment is decoupled and the activation occurs in lock step. Just like we do for every hard fork.

**sky.cactus** 04:29
Is the API Teku serves coupled with the current epoch?

**ajsutton** 04:30
The block data is.

**ajsutton** 04:30
Because blocks are inherently coupled to a hard fork.

**terencechain** 04:30
Ah I think I missspoke. We are the same as Teku

**ajsutton** 04:31
That’s slightly new for EL clients who have gone to rather extreme lengths to avoid changing data structures in the past but new transaction types have started that change already so it’s not unheard of.

**sky.cactus** 04:34
IIRC with the new transaction types, various clients on the gossip network added support for them over gossip prior to the hard fork, and it was just that no one was using them until after the fork.

**sky.cactus** 04:35
There was no need to sync the different client releases as they all added support at their own leisure prior to London (including users being able to submit new transaction types to their local node and whatnot).  You just couldn't include them in a block prior to London, and *some* subset of the clients on the network may reject them if they were received via gossip prior to London.

**sky.cactus** 04:36
Some clients *may* (I'm not sure) have not allowed them in their mempool prior to London (since they weren't yet valid transactions) but that was a per-client decision and nothing that needed to be done in lockstep between clients.

**ajsutton** 04:36
Yes exactly. Then they activated in lock step. 🙂

**sky.cactus** 04:37
They activated the consensus changes in lockstep, as with every hard fork.

**sky.cactus** 04:37
They did not activate API or gossip changes in lockstep.

**ajsutton** 04:37
I don’t think that’s true exactly. They could only start using the new transaction type after the hard fork so that’s when those changes actually activated.

**sky.cactus** 04:38
I *think* you could gossip (to a limited extent) new transactions prior to the hard fork that enables them for a block.

**ajsutton** 04:38
We’d do the same for withdrawals. The clients get new versions deployment which are ready to activate the changes and then at the specific slot/timestamp those changes activate.

**sky.cactus** 04:39
What do CL clients do with unknown extra parameters in API responses from the EL?

**ajsutton** 04:40
I’d guess there’s a mix of things. But it doesn’t matter if you activate the hard fork at the same time. If you activate at different times you have to handle that complexity and test the combinations.

**sky.cactus** 04:41
I argue that we need to handle that problem for other reasons anyway, and once we have handled it we can just use that solution.  I forget what it was, but there is already talk of needing to update the EL/CL API for something (<@425572898787426305> probably remembers what).

**ajsutton** 04:42
Even if we handle it we don’t need the extra complexity and risk in this case. Activating at separate times was meant to make it simpler but it actually makes it more complex.

**sky.cactus** 04:43
I don't think activating at different times makes the code simpler.  I think it reduces risk though.

**sky.cactus** 04:44
Coordination, for example, is simpler when you only have to coordinate timing with 4 teams rather than 8.

**ajsutton** 04:45
You have to coordinate with EL and CL anyway because you need them to ultimately work together. There is no option here of activating at different times. You can’t do withdrawals with only one side. 
The question is how we trigger activating at the same time.

**sky.cactus** 04:47
You *can* activate at different times.  EL has a hard fork where blocks can now contain withdraw lists provided by the CL.  This list would be empty, but everything would be present for them to work.

**sky.cactus** 04:47
Then at a future date (doesn't matter when from the EL perspective), the CL can start actually sending withdraws.

**sky.cactus** 04:49
If we assume that we have an API versioning system (because we need one anyway), then we would just leverage that system to support the fact that some CL clients may not be providing any list in their API responses yet.

**ajsutton** 04:49
But you don’t use withdrawals until the CL updates. Ie you activate at the same time. The feature is only available when both sides have it. 

Your describing one possible way of separating deployment from activation. It’s not the only way and it’s definitely not the simplest way.

**sky.cactus** 04:50
It would activate for the EL as the block structure would change with the EL fork.

**sky.cactus** 04:51
There would be no user facing "feature" at this time, but there would be block structure (and thus consensus change) with the EL fork.

**sky.cactus** 04:52
And the EL would (likely) start shipping that new block structure to its API clients (JSON-RPC), so tooling can start depending on it from that point (even though it is empty).

**sky.cactus** 04:57
I took your advice and was reading over this site, and it seems the author here agrees with me and not you, which suggests that perhaps we are misunderstanding each other's position.  https://continuousdelivery.com/implementing/patterns/#patterns-for-low-risk-releases
> Low-risk Releases are Incremental. Our goal is to architect our systems such that we can release individual changes (including database changes) independently, rather than having to orchestrate big-bang releases due to tight coupling between multiple different systems. This typically requires building versioned APIs and implementing patterns such as circuit breaker.

**sauliusgrigaitis** 05:00
Those books typically talk about traditional deployments that are done with a single button push.

**sauliusgrigaitis** 05:00
I’m wondering do you also argue for hardforks that include only one feature/change?

**sky.cactus** 05:01
I'm personally a fan of having regularly scheduled forks and whatever is ready goes in at the scheduled time.

**sky.cactus** 05:01
This is specific to Ethereum, and not my general policy on all things though.

**sauliusgrigaitis** 05:02
Then you are contradicting yourself.

**sky.cactus** 05:02
I tend to prefer continuous deployment when it makes sense.  In the case of Ethereum though, we need to coordinate deployment with thousands of users and stakeholders so CD doesn't work.

**sauliusgrigaitis** 05:02
You should argue for the smallest chances possible. That means you should argue for single change/feature hardforks

**sky.cactus** 05:03
In my perfect imaginary world of unicorns and rainbows, ELs and CLs would both be on a 6 month release cadence, but they would be offset from each other by 3 months.  The EL fork that enables withdraws would happen, and then the CL fork that enables withdraws would happen on their next scheduled HF at the earliest (though they could choose to delay 6 months).

**ajsutton** 05:03
Again, the risk is when you treat something as decoupled when it actually isn’t. That increases complexity and risk rather than reducing it. 

There’s no silver bullet for doing continuous delivery well, it’s about understanding each situation and using a suite of tools to speed up feedback loops and reduce risk.

**sky.cactus** 05:04
I agree with this, but I disagree that this change is actually coupled.

**sauliusgrigaitis** 05:17
This actually means that hardforks effectively activates on each side every three months. So when CL activates real hardfork it actually triggers EL virtual hardfork that was waiting for the feature activated in CL. Such short periods are not very realistic given historical performance.

So overall I don’t really see how this approach helps in really.

**sky.cactus** 05:18
The EL hard fork would activate, it just wouldn't be fully utilized.

**sky.cactus** 05:18
This is similar to Berlin (I think) where consensus support for new transaction types was added but those new transaction types didn't actually show up on the network until sometime later (I think intentionally by a dev to validate the feature).

**sky.cactus** 05:19
I wouldn't say that there was a "virtual hardfork" when those transactions were the feature was first used.

**sauliusgrigaitis** 05:21
In general case I see this as a virtual hardfork as before it’s activated the new code isn’t really used.

**sky.cactus** 05:22
I'm not a fan of that use of the term hard fork personally, but I can accept it for the context of this discussion.  In that case it is not at all uncommon for us to have "virtual hard forks".

**sky.cactus** 05:23
And I don't think having these "virtual hard forks" is a problem.

**sauliusgrigaitis** 05:33
I think you don’t see this as a problem bc you are not developing a client. From dev perspective thats problems everywhere. Just a small example, in Rust types are pretty strict. So there may be some new feature in the hardfork that needs some field in the container to be set. So instead of having this field always set in the new CL hardfork we would need to make it optional so it handles both pre and post virtual hardfork modes on EL. That’s a mess that doesn’t help in any way.

**m.kalinin** 09:07
A couple of changes not related to hard forks:
* `getPayloadV2` with `feeRecipientBalance` field
* `getPayloadBodiesByRoot`, `getPayloadBodiesByRange` where the latter method is *optional*

We likely need versioning for it in order to avoid try-and-fallback pattern on CL side to understand whether a certain method is supported by EL or not.

**sky.cactus** 09:09
For the case of withdraws, EL would come first so the CL wouldn't need to deal with this.  However, I think your general point applies if you just flip EL and CL in your statement.  I still argue that we have to solve this problem anyway for other reasons, and once solved we can leverage that solution.

**m.kalinin** 09:09
If CL would need to switch to the new `newPayloadV2` method because of changes in the data structure then we have coordinated update even though CL isn't activating withdrawals at the same time.

If EL exposes `newPayloadV2` but CL uses `newPayloadV1` until the upgrade epoch then we can't check whether stakers have updated their ELs or not.

**potuz** 09:30
Ok, so I finished reading the hundreds of messages in this channel since last night that I went to sleep, the cycle goes about every 20-30 messages and then the same arguments are repeated 😉 I don't think we'll get far here. From what I can gather there are three camps. On one camp there's Micah claiming that this update is not coupled. On the other hand there's every CL client dev (that participated here) saying it is. And the third camp is Marius that wants the upgrade to be on block height. The only agreement seems to be that in order to do block height then the upgrade can't happen simultaneously, so it's safe to assume that there's a camp with Micah and Marius and then there's every other CL client dev.

**m.kalinin** 09:50
They could be decoupled only if CL keeps using the previous version of Engine API after EL upgrades which would be complexity on EL side (EL will have to e.g. append empty withdrawals list to every payload fed by CL)

**m.kalinin** 09:52
If CL switches to the new Engine API version then the upgrade becomes slightly coupled, slightly means synchronous data structure upgrade but async logic upgrade (CL may enabled withdrawals logic after EL does the same)

**m.kalinin** 09:54
I am wondering what does the latter buy us?

**potuz** 10:05
yeah that's what I said in the original post, that the EL would have to treat differently the empty withdrawal list from the no list at all. I suspect that any sort of artificial decoupling like this ends up in much more complexity than the one Marius is trying to avoid by not using timestamps

**sauliusgrigaitis** 11:28
I think that my general point is that I just don't see why a regular upgrade needs to be split into separate EL/CL hardforks at different times. While your suggestion is to split it because it arguably is safer etc. In my opinion, the only case when an upgrade should be split is that it's so complex that it's too large for a single release. I don't think that's the case generally, it's the opposite usually, hardforks involve a few features. 

I really would like to think about upgrades assuming that EL/CL is a single piece. You know, just like normal people are doing client dev elsewhere. So then we even wouldn't need to discussions we have now. I'm afraid if we keep splitting things, then soon hardforks that involve only one side will be split further. For example, the first hardfork will add optional fields to the containers without actually using it and the second hard fork will start to use it (and it can be split further this way until hardfork consists of a single code line change). Wait, that's pretty much the same as suggesting 6 months hardforks with 3 months offsets 🙂

My point is that this separation of EL and CL is not a desired thing. Life would be much easier if it was a single piece. So further building on the weaknesses of not ideal concept isn't the best idea.

**sky.cactus** 12:24
I don't think we should be using API sniffing as a mechanism for determining what version remote client/server is running.  This gets back to the need for a status endpoint and/or a "ping" (which could contain version information).

**sky.cactus** 12:25
Eh, we are in "vacation mode" so not everyone is paying attention/participating at the moment.  As much as I hate the whole idea of vacations, I do think since we are currently in one we should not make any decisions nor assume we have full participation in discussions.

**potuz** 12:26
what does "vacations" mean? looking at the concept in the dictionary seems something interesting. I should try that

**sky.cactus** 12:28
I think this gets to the core of our disagreement.  I think that the separation of EL/CL was a great thing and we should leverage it.  I have lobbied in the past (and I know I'm not alone) for breaking apart the EL into even more components that can be extracted into separate services.  From a user standpoint, I *do* think there is value in people creating bundles/packages/launchers that hides this complexity from users, but from an architecture/engineering standpoint I'm a big fan of splitting things up and decoupling them.

**sky.cactus** 12:29
Its a trap!  It sounds great, but then when you return from this "vacation" you just have way more work!

**sauliusgrigaitis** 12:47
Yes, that's the core disagreement. I hear you, but it's possible to have a well-designed monolith that will have similar benefits to a split system without the hassle of a split system. This actually starts to remind monolith vs microservices debates we had back then in web 2.0.

**sky.cactus** 12:47
Yes, it is essentially that exact debate.

**sky.cactus** 12:48
I'm of the belief that once a piece of software gets bigger than can be reasonably maintained by 4-5 people, it is time to break it apart into smaller pieces that *can* be maintained by around 4-5 people.  Human coordination is very hard, and having very clear/well defined coordination boundaries helps facilitate it.

**terencechain** 12:54
Some notes on CL client implementation considerations
https://hackmd.io/hZefl5F5RgWXeibgWflRQQ?view

**bridge-bot** 13:09
<asn_d6> wrt kzg functions terence here is the latest list that the lib should provide:


-     compute_powers()
-     matrix_lincomb()
-     g1_lincomb()
-     bytes_to_bls_field()
-     evaluate_polynomial_in_evaluation_form()
-     verify_kzg_proof()
-     compute_kzg_proof()

**bridge-bot** 13:15
<asn_d6> im not sure where to write this list down so that client devs can see it

**bridge-bot** 13:20
<timbeiko> 4844 Breakout in ~40m! https://github.com/ethereum/pm/issues/628

**booklearner** 13:35
not sure about a comparison, but as part of the observability work related to 4844 I could collect network metrics as well -- if this is helpful I'm happy to get you access to some dashboards (aiming to have the setup complete early next week)

**booklearner** 13:41
so this would be real world measurements from nodes in the testnet, open to any suggestions you might have/if there's specific data you'd like to see measured let me know!

**jimmygchen** 13:47
would the existing geth / prysm grafana dashboards help with these?

**booklearner** 13:50
probably! if that stack is collecting network data from the nodes, though the challenge I think is adding granularity i.e. showing bandwidth breakdowns by specific rpc or something like that

**booklearner** 13:52
<@466006586477772831> are those dashboards publicly accessible? I'd be interested in taking a look

**jimmygchen** 14:00
Yes they are.

this one is for Geth (screenshot available on the page)
https://grafana.com/grafana/dashboards/13877-single-geth-dashboard/

Prysm
https://docs.prylabs.network/docs/prysm-usage/monitoring/grafana-dashboard

**jimmygchen** 14:02
I think there are some more detailed dashboards used for the merge by some client dev teams

**bridge-bot** 14:15
<xrchz> > <xrchz>  one version is here https://github.com/dankrad/c-kzg/blob/4844/min-src/c_kzg_4844.h (re @asn_d6: im not sure where to write this list down so that client devs can see it)

**bridge-bot** 14:34
<abdelhamidbakhta> @dankrad do we have data about what has been done in terms of analysis of other commitment schemes ? like numbers showing what you were saying about FRI being far from practical

**bridge-bot** 14:36
<abdelhamidbakhta> I do agree that Quantum resistance is not the major problem, but I am not sure about transparent vs practical efficiency tradeoff to be honest. I don't know what you mean by far for being practical, but for example if it is like x2 in terms of data or even x10 I still think this is not enough to disqualify, compared to requiring a trusted setup on the L1, which is a huge precedent IMO

**sauliusgrigaitis** 14:43
Do you think that a trusted setup on the L1 is an issue if the trusted setup is updatable and anyone can join?

**bridge-bot** 14:44
<abdelhamidbakhta> > <abdelhamidbakhta>  is it updatable right now ? will future participants in 100 years be able to participate ? otherwise yes I think it is an issue (re @sharded_data_bot: <Saulius Grigaitis> [reply]: Do you think that a trusted setup on the L1 is an issue if the trusted setup is updatable and anyone can join?)

**bridge-bot** 14:44
<abdelhamidbakhta> > Fwiw, I'm currently investigating partially-STARK/FRI-based proofs of block execution.  Can someone point me to the analysis comparing different commitment schemes which says FRI is far from usable at the moment?
@prylabsjames is it you ?

**bridge-bot** 14:47
<abdelhamidbakhta> from the FAQ: Additionally, any KZG-related risks are contained: a KZG failure would only affect rollups and other applications depending on blob data, and leave the rest of the system untouched.

**bridge-bot** 14:48
<abdelhamidbakhta> I don't think this argument is valid, because on one hand Ethereum moves to a rollup centric approach and on the other hand we say if it breaks it will break only rollups...

**bridge-bot** 14:50
<abdelhamidbakhta> Also to be honest I think it is bad to assume that it is fine to use KZG and a trusted setup right now. Maybe it is the only solution. But, all the attention was on The Merge those past months, and now that the attention is on 4844 we already assume such important design choice. I just feel that spending more brain cycles to evaluate alternatives would be useful given the implication of a trusted setup.

**bridge-bot** 14:50
<prylabsjames> > <prylabsjames>  I’m not the right person for pointing you to that commitment scheme 😅 (re @abdelhamidbakhta: > Fwiw, I'm currently investigating partially-STARK/FRI-based proofs of block execution.  Can someone point me to the analysis comparing different commitment schemes which says FRI is far from usable at the moment?
@prylabsjames is it you ?)

**bridge-bot** 14:51
<abdelhamidbakhta> I don't know who is Jamie on the zoom call right now haha, sorry

**bridge-bot** 14:54
<abdelhamidbakhta> > <abdelhamidbakhta>  It makes me think about laws voted during summer when no one pays attention. Obviously I am not saying it is intentional to force this choice. Just saying that the implications on the neutral credibility and security of Ethereum are huge (re @abdelhamidbakhta: Also to be honest I think it is bad to assume that it is fine to use KZG and a trusted setup right now. Maybe it is the only solution. But, all the attention was on The Merge those past months, and now that the attention is on 4844 we already assume such important design choice. I just feel that spending more brain cycles to evaluate alternatives would be useful given the implication of a trusted setup.)

**bridge-bot** 15:03
<abdelhamidbakhta> @dankrad regarding the question you asked me to put asynchronously: due to the efficiency of KZG could we improve security consensus by proving random sample in subsequent slot ?

**bridge-bot** 15:05
<abdelhamidbakhta> rather than relying on honest validators

**bridge-bot** 15:09
<dankrad> No, that does not improve security. Data availability sampling has to be done based on local randomness. The chain querying a random sample adds no security as an attacker can always release a small number of samples to satisfy the chain, but still withhold the rest of the data

**bridge-bot** 15:15
<dankrad> > <dankrad>  On that we have to agree to disagree. I think the trusted setup is a price worth paying for a 10x improvement in the proof size. as well as a >10x improvement in prover performance to generate all samples. Both would be very significant costs and I think trusted setups can be done extremely well.
You also misunderstood me. I think post-quantum would be a more important property than not having a trusted setup. (re @abdelhamidbakhta: I do agree that Quantum resistance is not the major problem, but I am not sure about transparent vs practical efficiency tradeoff to be honest. I don't know what you mean by far for being practical, but for example if it is like x2 in terms of data or even x10 I still think this is not enough to disqualify, compared to requiring a trusted setup on the L1, which is a huge precedent IMO)

**bridge-bot** 15:16
<abdelhamidbakhta> Oh ok, indeed I understood the opposite. Well, ok, let's agree to disagree on that then

**jimmygchen** 15:16
I'm interested to help with the explorer / visualizer work if no one has pick it up yet. I'm still quite new to 4844 so will be asking some newbie questions here. let me know if  anyone is interested to work on it together. Will start with focusing on getting some of these data suggested by <@203220829473996800> on the call:
> An explorer that just focuses on blobs, and indexes them by blob datahash, KZG commitment, slot number, tx hash, execution block hash and beacon block root would be great. 
> We can then update existing explorers to just point to the blobs explorer site for any block, blob tx or blob sidecar to find the full data

**protolambda** 15:18
Updated the EIP-4844 meta-spec with some of the newer links and added an ideas section: https://hackmd.io/@protolambda/eip4844-meta

**jimmygchen** 15:18
<@159152274659082240> happy to help with documenting some issue i had with setting up the devnet as well - where's the best place for this?

**bridge-bot** 15:19
<abdelhamidbakhta> Can you explain me why you think it is worth paying 10x improvement on proof size ? I am genuinely curious. I mean, with a rollup centric Ethereum we aim to scale much more than that with rollups. In my view the settlement layer should focus to have best security, decentralization, and censorhip resistance. Of course you can tell me that more data hurts decentralization, and yes somehow I agree. But I am really surprised that we accept that easily a trusted setup to be honest. Of course I dont have all the context and don't know all the work that has been done on 4844, but still, for me this is SO important.

**bridge-bot** 15:22
<dankrad> what is your concern about the trusted setup? Maybe you can look more into the efforts around making this secure. I am extremely confident that we will be able to get an extremely good setup. I am much more worried about other attacks on elliptic curves and pairings than that

**bridge-bot** 15:22
<abdelhamidbakhta> And also I agree the trusted setup can be done extremely well, that it can be very open and inclusive and easy to participate and somehow censorship resistant, but unless future generations can participate to it (and IIUC this is not the case)

**bridge-bot** 15:22
<dankrad> it is an updatable setup. It's just powers of tau

**bridge-bot** 15:22
<abdelhamidbakhta> My concern is that the sovereignty of users, the opportunity to know with 100% certainty that Ethereum is secure

**bridge-bot** 15:22
<abdelhamidbakhta> > <abdelhamidbakhta>  ok, then it changes a lot (re @dankrad: it is an updatable setup. It's just powers of tau)

**bridge-bot** 15:23
<abdelhamidbakhta> but is it updatable dynamically, in a permissionless manner ? just to make sure I understand the implications

**inphi** 15:24
Thanks <@466006586477772831> . The devnet guide is open for edit with a hackmd account  - https://hackmd.io/@inphi/SJMXL1P6c#. We can add a "Troubleshotting" section here documenting the issues you ran into and what you did to resolve.

**bridge-bot** 15:24
<abdelhamidbakhta> > Maybe you can look more into the efforts around making this secure: sure, I would love to. this is why I am asking resources

**bridge-bot** 15:24
<dankrad> https://github.com/ethereum/kzg-ceremony-specs

**bridge-bot** 15:27
<abdelhamidbakhta> Yes I have seen the specs. Well maybe we dont mean the same thing when we say updatable. I will ask more clearly just to be sure. The ceremony has a start and an end ? What happens after the end, the final output cannot be changed anymore. And as a user, let say in one year I discover Ethereum, could I do something to affect the final output of the ceremony dynamically ? I don't think this is the case. And this is my main concern

**bridge-bot** 15:30
<abdelhamidbakhta> What I am saying is that, if you are aware of the ceremony and you have the opportunity to participate to it, then that's fair. But if you were not aware of it, or did not get the chance to participate, or simply you were not born. Then you have to believe the behaviour of the past generation ? I am not comfortable with that. I mean obviously among the likely thousands of participants there will be at least one honest person, and that's enough to guaranty the security. But still, philosophically this is bad for future generations.

**bridge-bot** 15:32
<dankrad> It is very possible to update it after say 5 years. But no, we aren't planning a continuous update

**bridge-bot** 15:32
<abdelhamidbakhta> > <abdelhamidbakhta>  with a hard fork then ? (re @dankrad: It is very possible to update it after say 5 years. But no, we aren't planning a continuous update)

**bridge-bot** 15:32
<dankrad> yes

**bridge-bot** 15:33
<abdelhamidbakhta> ok, not perfect, but way better than what I thought, thanks for the clear answer

**bridge-bot** 15:38
<sauliusgr> https://github.com/benjaminion/c-kzg/compare/main...dankrad:c-kzg:4844?expand=1looks like part of algos are in Python and the other part in C. Was there a particular reason for that? Or the Python code is going to be converted to C? @dankrad @xrchz

**bridge-bot** 15:57
<xrchz> > <xrchz>  everything is C - only tests are Python (re @sauliusgr: https://github.com/benjaminion/c-kzg/compare/main...dankrad:c-kzg:4844?expand=1looks like part of algos are in Python and the other part in C. Was there a particular reason for that? Or the Python code is going to be converted to C? @dankrad @xrchz)

**bridge-bot** 16:01
<sauliusgr> hm... seems not only tests https://github.com/benjaminion/c-kzg/compare/main...dankrad:c-kzg:4844?expand=1looks#diff-92f6e64eb202e517a067db185cb6ba78e5341a6acc1eb77de202ee6b6720c39b and https://github.com/benjaminion/c-kzg/compare/main...dankrad:c-kzg:4844?expand=1looks#diff-75291c3678d3f2e88a03d721c744d7f3e10dce61cfb3439de902ed34732d0632 ?

**bridge-bot** 16:04
<sauliusgr> > <sauliusgr>  I was refering to bindings/python directory, files bindings/python/fft.py bindings/python/kzg_proofs.py bindings/python/multicombs.py . (re @sauliusgr: hm... seems not only tests https://github.com/benjaminion/c-kzg/compare/main...dankrad:c-kzg:4844?expand=1looks#diff-92f6e64eb202e517a067db185cb6ba78e5341a6acc1eb77de202ee6b6720c39b and https://github.com/benjaminion/c-kzg/compare/main...dankrad:c-kzg:4844?expand=1looks#diff-75291c3678d3f2e88a03d721c744d7f3e10dce61cfb3439de902ed34732d0632 ?)

**bridge-bot** 16:05
<xrchz> they are only used for tests - there is a python implementation whose outputs we compare the C implementation against to test the C

**bridge-bot** 16:07
<xrchz> also note that I'm working on a minimal for 4844 version of this under `min-src` and `min-bindings` directories. the rest of the repo (`src`, `bindings` etc.) is still there because it has more tests and benchmarks and functionality (which will be useful after 4844), but for 4844 auditing and usage I expect we'll go with the minimal version first.

**bridge-bot** 16:08
<sauliusgr> > <sauliusgr>  Thanks, then it's not relevant for us, we will test our lib against your C. (re @xrchz: they are only used for tests - there is a python implementation whose outputs we compare the C implementation against to test the C)

**bridge-bot** 16:09
<sauliusgr> > <sauliusgr>  Are you going to restructure the API for the existing c-kzg functions? (re @xrchz: also note that I'm working on a minimal for 4844 version of this under min-src and min-bindings directories. the rest of the repo (`src`, bindings etc.) is still there because it has more tests and benchmarks and functionality (which will be useful after 4844), but for 4844 auditing and usage I expect we'll go with the minimal version first.)

**bridge-bot** 16:10
<xrchz> no. just implementing the API in `min-src/c_kzg_4844.h`, which tries to mirror the specs. (of course anything could still change if the specs change, or if it becomes clear clients need a different API.)

**bridge-bot** 16:12
<xrchz> the implementation is actually done (but very under-tested - I would not be surprised if it's broken). next steps are creating bindings for higher-level languages. I am hoping to do most testing via the high-level interfaces, since that's ultimately what matters.

**bridge-bot** 16:14
<sauliusgr> > <sauliusgr>  we may find some bug when we will port your version to Rust https://github.com/sifraitech/kzg/ , but it's more likely that we will just port the bugs :) (re @xrchz: the implementation is actually done (but very under-tested - I would not be surprised if it's broken). next steps are creating bindings for higher-level languages. I am hoping to do most testing via the high-level interfaces, since that's ultimately what matters.)

**bridge-bot** 16:18
<xrchz> the good thing is that by depending on blst, what's needed extra for 4844 is <1k SLOC, so auditing and porting should be a low burden

**bridge-bot** 16:21
<sauliusgr> > <sauliusgr>  Yea, I check your min-src/c_kzg_4844.c and it looks tiny. Are you planning to do any parallelisation at lib level (it's a bit tricky with C)? (re @xrchz: the good thing is that by depending on blst, what's needed extra for 4844 is <1k SLOC, so auditing and porting should be a low burden)

**bridge-bot** 16:24
<xrchz> possibly - depends on benchmarking results. not initially.

**bridge-bot** 16:52
<abdelhamidbakhta> wen stark prover @vbuterin ? re: your last tweet 🤣https://twitter.com/dimahledba/status/1575891204540989440


### 2022-10-01

**bridge-bot** 16:52
<gakonst> QQ: If a client wants to submit a blob transaction, they need to compute the commitment + aggregate proof for all blob elements right? So they need to have the KZG params stored locally. How many powers of Tau do we think we’ll need to produce kzg proofs?

**kevaundray** 17:43
Proto posted a link: <https://hackmd.io/@protolambda/eip4844-meta>  it states that `Blobs are 4096 field-elements` so 2^12 G1 elements would definitely be needed.

I'm not familiar with 4844 specs/implementations so I can't answer your question with certainty


### 2022-10-02

**jgm** 11:18
Just been having a read through this, and the store requirements are pretty large.  Rather than each beacon node hold its own copy of the data, would there be any appetite in having an option to use an external data store accessed through a simple API?  This would allow for sharing the storage between trusted nodes, or even handing it off to external services (which I know isn't ideal, but adding another 500GB to storage requirements could result in further loss of solo stakers).

**terencechain** 13:28
We also can reduce the duration and/or reduce the target/max size. I personally think one month is too long. 2 weeks or even 9.6 days (2048 epochs) still seem reasonable bound. L2 challenge is one week

**bridge-bot** 14:44
<dannyryan> Note, that doc claims 2MB but the economics of a 1/2 (target/max) will result in an average of 1MB over a long period. So that number can be halfed

Additionally, I'm not convinced 1/2 is realistic with current networking so we either need more networking complexity or lower tuned value (value could be lower until more advanced networking in subsequent upgrade)
So maybe another 50% there

And agreed on month being the upper bound of what has been considered. 2 weeks seems sufficient for any use case we are aware of. And some argue even shorter


### 2022-10-03

**kevaundray** 12:07
<@159152274659082240> you note that `compute_proof_from_blobs` takes 25ms for geth. Can you specify how many blobs are in this proof and whether the blobs are all of size 4096?

**inphi** 14:44
Yeah each blob are all 4096s, as they have to be. It takes that look to compute 2 blobs; was going for the worst case of 2 blobs per transaction ( `MAX_BLOBS_PER_TX` ). For a single blob, it's about 18ms (not sure why the nonlinearity)

**kevaundray** 15:02
Does this include committing to the blobs?

**inphi** 15:02
yup, it does.

**kevaundray** 15:03
Do you remember the specs you were using and is it possible to see the code?

**inphi** 15:07
here's the spec - https://github.com/ethereum/consensus-specs/blob/dev/specs/eip4844/validator.md#compute_proof_from_blobs.
Geth's implementation - https://github.com/mdehoog/go-ethereum/blob/eip-4844/core/types/data_blob.go#L354

**kevaundray** 15:24
Thank you, how did you know that you needed to use sha256 in `sszHash` ?

**bridge-bot** 15:27
<xrchz> the executable specs use sha256 i think, but it may be hidden away in remerkleable

**kevaundray** 15:30
In the specs, it just says `hash(ssz_serialize(x))`  , does `hash` need to be defined?

**inphi** 15:30
Ah, the eip is out of date here. I think <@862973562243252234> may have a PR to update it though. The `sszHash` is what we use to implement `hash_to_bls_field` in the consensus-specs (https://github.com/ethereum/consensus-specs/blob/dev/specs/eip4844/validator.md#hash_to_bls_field). We changed the hashing from root to a simple sha256 for performance reasons.

**bridge-bot** 15:31
<asn_d6> yeah the EIP is indeed out of date

**bridge-bot** 15:31
<asn_d6> this is where i'm attempting to bring it up to date: https://github.com/ethereum/EIPs/pull/5649

**bridge-bot** 15:31
<asn_d6> but there are dark forces scheming against the unification

**bridge-bot** 15:54
<asn_d6> seems like pr5649 just got merged. eip and consensussspecs parity!

**kevaundray** 17:22
<@159152274659082240> 

I get ~28ms on 2.4 GHz 8-Core Intel Core i9 so the numbers are at least consistent.

The impl I used is here: https://github.com/crate-crypto/proto-danksharding-crypto

The breakdown is roughly 43% to compute the two commitments (12ms) and 57% to compute the proof (16ms).  I have not checked that hard for optimisation strategies though so there might be something there

**roberto.bayardo** 18:54
Following up on <@427491045308235776>'s question, is "hash()" from the 4844 CL spec always understood to be sha256?

**bridge-bot** 18:55
<dannyryan> yes

**bridge-bot** 19:20
<dcbuild3r> https://twitter.com/DCbuild3r/status/1577015638840647680?s=20&t=-TFu2ksx1wJRLwQ8VsfxOg

**bridge-bot** 19:20
<dcbuild3r> I'm also working on mapping out eip4844 contributors and all teams that need to integrate it so that we have a better overview of the EIP progress status

**bridge-bot** 19:29
<timbeiko> FYI, I shared this last week: https://github.com/ethereum/pm/blob/master/Breakout-Room/4844-readiness-checklist.md

To avoid duplication, it'd probably be best to open a PR against that - it already links all the current implementations, open issues (though perhaps not all!) and folks working on them.

**bridge-bot** 19:30
<timbeiko> Re: Worldcoin contributing, one obvious spot is perhaps another client implementation to interop with Geth/Prysm. Lighthouse had a prototype started, but it's unclear whether it will keep being worked on post EthBerlin

**bridge-bot** 19:31
<timbeiko> Testing is also a big chunk of it, and there's work happening on c-kzg. IDK if they need more contributors there, though!

**bridge-bot** 19:33
<timbeiko> Re: testing, one thing we discussed on the community call was to run this experiment: https://notes.ethereum.org/lQ_75o64R9q8ddt3M9M3tg?edit

Terence said Prysm could look into it, and has the monitoring infra already, but having more teams monitor, esp. with different client combos, would be very valuable. Especially with gas prices being low now 😊

**bridge-bot** 19:35
<timbeiko> Also, if anyone here feels the checklist misses something we should be looking into, please open a PR as well 😁! You don't need to "propose a solution", and it's valuable to track all the potential issues in one place.


### 2022-10-05

**bridge-bot** 19:49
<gakonst> big yikes

**bridge-bot** 19:50
<adietrichs> ironic that we run into spam issues while trying to increase the data throughput of our system 🙂

**bridge-bot** 19:51
<timbeiko> lmao

**bridge-bot** 19:52
<timbeiko> Banning as much as I can

**terencechain** 20:04
how can we solve sybil resistance for DAS if we haven't solved Discord yet...

**bridge-bot** 20:10
<timbeiko> don't ask those type of questions or we're going to make you pay a transaction fee to send a message here!

**bridge-bot** 20:16
<trent_vanepps>
[attachment: file_2.jpg]


### 2022-10-06

**jessepollak** 18:44
Hey all - just wanted to share this blog post from Coinbase discussing our support and contributions to EIP-4844: https://www.coinbase.com/blog/supporting-eip-4844-reducing-fees-for-ethereum-layer-2-rollups. 

We see EIP-4844 as a key enabler for bringing our customers into the cryptoeconomy with a secure, easy to use experience that is faster and cheaper. And we've been dedicating significant engineering resources to the effort to make it happen as quickly and safely as possible. Really excited to keep building with y'all.


### 2022-10-07

**bridge-bot** 16:43
<inphi> @adietrichs The introduction of data gas got me thinking about whether data gas is still replenished when a transaction fails. I think it should be for the same reasons as regular gas. Which means the included blobs do not get accepted into the DA layer.


### 2022-10-09

**bridge-bot** 20:59
<dankrad> No, because in this case, the cost (data being distributed) has already be incurred by the network

**bridge-bot** 20:59
<dankrad> so data gas should just be a fixed function of the blobs


### 2022-10-10

**bridge-bot** 01:40
<inphi> The cost here incurred by the network; are you referring to the cost of including data to the mempool. I'm proposing that we make the data unavailable if it's associated with a failed tx, while still burning data fees. The data fee burned should "cover" the cost induced by the mempool.

**bridge-bot** 03:40
<dankrad> how do you make the data "unavailable"

**bridge-bot** 04:51
<protolambda> I think the thought is that we could make the data retention conditional based on the tx EVM execution, but IMO we should keep those things independent.

**kanagwa** 12:45
Hi, this was our ETHBogota project. I’m sharing here as might be of interest to the chat: https://ethglobal.com/showcase/blobscan-explorer-5bmqk

**kanagwa** 12:46
As a hackathon project it is an early prototype and not syncing with existing 4844 devent. We saw interest on the tooling so we plan to continue working on it, ping me if you want to collaborate or have ideas

**mrabino1** 13:00
fwiw, RE the notion of spending gas to get a data blob on the DA layer...  from my lens, we need to defend against spam attacks and mempool overflows.. and at the same time generally leave the EL aside.. maybe a solution would be commit a transaction (that includes the size of the payload and a hash of it, but NOT the actual payload).. and then provided that transaction was accepted, thereafter the payload would be gossip'ed and accepted.. point being is that the clients would have a heads-up to reject blobs accordingly.... (note: the above is just brainstorming fwiw)thx..

**bridge-bot** 13:22
<inphi> > <inphi>  yeah that's my thinking. It will complicate kzg verification in CL though and leak more of the EVM there. (re @protolambda: I think the thought is that we could make the data retention conditional based on the tx EVM execution, but IMO we should keep those things independent.)

**roberto.bayardo** 14:15
I think I prefer the existing proposal of charging for datagas regardless of execution success. More spam disincentive, less EVM leakage into CL, less complexity overall.


### 2022-10-12

**_kirag_** 19:33
I'm trying to get involved in 4844 development with absolutely zero knowledge of how the RPC connections to blockchains work.

so, should I be able to do this? 

./blob-utils tx -rpc-url https://eip-4844.optimism.io/ip4/34.171.161.213/tcp/13000/p2p/16Uiu2HAm3fx3hL8EEzu4rvW2y74FFcgq3nFoU5Dau1JdpS2JHF9W  -blob-file ~/Downloads/33870a53-9ef2-452b-bd5c-8acd7b37e44b.csv -to <address_removed> -value 0x2 -private-key <privatekey_removed>


I get a nonce error, when I run the above command :
2022/10/12 12:26:53 Error getting nonce: 404 Not Found: 404 page not found


### 2022-10-13

**roberto.bayardo** 02:08
<@918333659327655968> is this the issue you were looking at?

**mdehoog** 02:14
Unrelated... i was getting a 404 when downloading blobs, not uploading. Was fixed with https://github.com/Inphi/prysm/pull/26.

<@693680016893935618> looks like you are using the P2P URL to upload blobs... you should just be able to use the https://eip-4844.optimism.io URL directly to submit a tx

**__flcl** 06:57
Hi guys! Geth panics on gas estimation, let me know if there is better place to report
[attachment: SPOILER_gas_estimation_panic.txt]

**__flcl** 06:58
(interop repo, I can make an issue)

**kevaundray** 07:02
If it’s not related to 4844, then <#688075293562503241> may be a better place

**__flcl** 07:04
Seems to me it's quite related. Another trace leads to the FakeExponential
``` github.com/ethereum/go-ethereum/rpc.(*callback).call.func1()
       /app/go-ethereum/rpc/service.go:200 +0x89
 panic({0x1337fa0, 0x228e1a0})
       /usr/local/go/src/runtime/panic.go:838 +0x207
 math/big.(*Int).Mul(0xc00213c468, 0xc00213c468, 0x0)
       /usr/local/go/src/math/big/int.go:168 +0x9f
 github.com/ethereum/go-ethereum/consensus/misc.FakeExponential(0xc00213c4c0?, 0x87d7ce?, 0x1?)```

**__flcl** 07:10
[attachment: fake_exponential.txt]

**__flcl** 07:10
May it be something wrong with my config?

**_kirag_** 07:23
Unrelated i was getting a 404 when

**__flcl** 08:08
May it be something wrong with my config

**roberto.bayardo** 17:10
Please make an issue preferrably w/ repro steps, as it shouldn't be panicking. Looks like the excessDataGas being passed in must be nil.

**roberto.bayardo** 17:39
<@277500722655002624> I suspect this PR will take care of it:  https://github.com/mdehoog/go-ethereum/pull/37


### 2022-10-14

**bridge-bot** 14:10
<asn_d6> @kevaundray wanna meet today to merge the latest (and maybe final) cryptography api refactor?

**bridge-bot** 14:11
<dankrad> I would join that meeting

**bridge-bot** 14:11
<asn_d6> for sure

**bridge-bot** 14:13
<asn_d6> let me suggest 1500 as a time if it works for both of u

**bridge-bot** 14:21
<kevaundray> Yep works

**bridge-bot** 18:10
<asn_d6> @dankrad and @kevaundray  , let's meet at 15:00 in meeting point 2 of floor 2? and we can find a table to do stuff.

**bridge-bot** 18:10
<asn_d6>
[attachment: file_3.jpg]

**bridge-bot** 18:14
<kevaundray> Sounds good for me

**bridge-bot** 18:23
<dankrad> collides with the pbs roundtable

**bridge-bot** 18:24
<asn_d6> 1430?

**bridge-bot** 18:26
<asn_d6> what time is pbs?

**bridge-bot** 18:26
<kevaundray> > <kevaundray>  Works for me too (re @asn_d6: 1430?)

**bridge-bot** 20:01
<dankrad> it's until 5

**bridge-bot** 20:02
<dankrad> maybe I'll try to join later or just look over your changes


### 2022-10-15

**bridge-bot** 02:41
<asn_d6> Hello. Pushed a PR with @kevaundray today which specifies the new cryptography public API. This new API will be pleasant for client devs because more tasks are shoved into the crypto lib, and hence there is less stuff to do on the actual client impl.

While I predict that this new API is quite final (there is not much that can be done to improve it), there are some review comments by Dankrad that should be resolved.

I won't be around much the next two weeks, so if it's not resolved in the meanwhile, I will fix the PR up when I come back.

https://github.com/ethereum/consensus-specs/pull/3038

**kanagwa** 20:55
Hi, I'm looking to sync with the eip4844 devnet on a VM and I belive I can't find peers because my network policies. I wonder if someone has a guideline on how to properly setup ports. I was following: https://docs.prylabs.network/docs/prysm-usage/p2p-host-ip#configure-your-firewall

**kanagwa** 20:56
But I think I'm missing some extra configuration.


### 2022-10-18

**protolambda** 18:42
Lmk if you still have p2p issues. Me or <@159152274659082240> may be able to help

**protolambda** 18:43
PSA: we have a new <#1031999860997619843> channel to discuss things like CL spec tests (soon!), hive tests, client tests, etc. in. The sharded-data channel here will continue to be used for sharding spec discussion and higher level interop / coordination things.

**timbeiko** 18:48
<@86976728848687104> can we create a TG bridge for <#1031999860997619843> as well?

**paulj** 19:00
Yeah, will coordinate with Becca (I'm out of bot tokens) on setting that up

**timbeiko** 19:01
Awesome, thanks!

**bridge-bot** 19:28
<xrchz> is there a telegram bridge for #4844, or what discord is that on?

**bridge-bot** 19:28
<xrchz> oh you were just asking about that

**bridge-bot** 19:32
<protolambda> https://discord.gg/7cCZVXRedE
invite link to the discord side of this channel (The eth R&D server, sharded-data channel in Sharding category)

**bridge-bot** 19:34
<protolambda> https://t.me/+nGDpaLk5QY40MmMx new 4844 testing telegram channel. (bridge to discord is being deployed. You can join, but people on discord may miss your message until it's fully set up)

**xrchz** 19:36
(I'm on the discord now 🙂 -- am xrchz on tg)


### 2022-10-19

**bridge-bot** 21:09
<adietrichs> I saw that there is a 4844 implementers’ call scheduled for next week. are they supposed to replace the breakout rooms? afact we didn’t schedule another one of those

**bridge-bot** 21:12
<adietrichs> (i.e. would that also be the right place to talk about the specs?)

**bridge-bot** 21:18
<timbeiko> I would say so, yes. We’ll have them weekly, though, so I’d expect regular attendance to generally be lower than the breakouts where we bundles all the stuff that had been pending for a while? Spec issues are very much welcome, though!

**bridge-bot** 21:19
<timbeiko> The goal with the call though is to make sure things are progressing well on all fronts, so I expect they will be more “granular” than the breakouts


### 2022-10-20

**inphi** 15:05
Hello,
The Capella upgrade will contain Withdrawals and potentially EIP-4844. Client teams have already begun implementing Withdrawals so we expect/hope EIP-4844 to follow. As such, it makes sense to integrate EIP-4844 with the Capella spec. I assume client teams are branching EIP-4844 off of their mainline Capella implementation. However, Capella is still early in development and we'd like to *initially* be able to implement and test EIP-4844 without being blocked by Capella specific bugs. A EIP-4844 testnet will be setup *soon*, with sufficient client implementations, prior to the main Capella testnet. It'll be easier for us to evaluate issues and narrow down client bugs in the testnet if we can avoid withdrawals altogether.

To do this, I've drafted a spec that rebases EIP-4844 on top of Capella. It also introduces a "feature flag" consensus parameter that'll allow implementers to disable withdrawals. This feature flag only comes into effect when processing withdrawals specific state transitions. The idea here is to minimize issues in withdrawals that are most likely to arise when testing multi-client interop, i.e. the state transition function. All existing Capella containers and structures will remain inherited by the EIP-4844 spec, irrespective of the feature flag setting.

Looking for feedback from core devs on this approach. I hope that this'll minimize the code changes needed to disable withdrawals during testing.
Once the (future) EIP-4844 testnet is mature enough, we remove the feature flag completely and completely integrate EIP-4844 with the full Capella spec for the next round of testnets.

Please take a look at the updated EIP-4844 spec for the details - https://github.com/ethereum/consensus-specs/pull/3052.

**jgm** 16:39
Are these testnets going to be public?  If not then an easier (no-code) approach would be to ask that all validators on the testnet are created with BLS withdrawal credentials.  This could also be enforced by creating validators for the genesis state and not having a deposit contract.

**inphi** 16:58
The testnets will be public.
I'd like to avoid having any withdrawal logic being triggered. Does having preset validators in the genesis state prevent this from happening?

**jgm** 18:39
Well they could be set with BLS withdrawal credentials so that the withdrawal logic would not come in to play initially. This would not stop people from sending withdrawal credential change operations, but someone would need to actively be trying to disrupt the chain this way to do so.

**inphi** 21:18
oh i see. So nonpublic in the sense that the validator set is restricted. That could work! Not totally yet sure if we'll do that. <:thinkFish:851582798426931210>


### 2022-10-21

**supernovahs** 17:29
I have a query. Does EIP 4844 work at each transaction level or at a block level?

**supernovahs** 17:31
If there' s an L2 tx on optimism  and I have the calldata, How to calculate the change in proof size as against the current calldata.

**bridge-bot** 17:35
<protolambda> The L1 blob pricing is changing per-block and expressed in data-gas per blob, the opcode that refers to the batch datahash by index is per-transaction (to avoid txs having conflicts/dependencies with blobs).

**bridge-bot** 17:37
<protolambda> A L2 tx gets bundled with other L2 txs, compressed together, and split between potentially multiple data-transactions that use 4844 blob data. It's quite disconnected from the availability layer. L2 tx pricing would use L1 cost averages per L2 tx byte to approximate the cost of the L2 tx.

**bridge-bot** 21:49
<xrchz> how does the packing into blobs get done so there isn't space left over? i.e., the buffering of data up till the 4096*32 byte boundaries

**bridge-bot** 21:59
<protolambda> > <protolambda>  We batch txs into block tx lists with metadata, encode those as rlp stream, and compress that stream. The stream is then cut up in pieces based on available space in data transactions. And we do some multi-plexing like thing to handle when txs go missing. The result is that we can fill data txs pretty efficiently, and compress a lot together if we don’t submit too frequently. This is all coming in next upgrade though (currently on testnet), mainnet optimism today doesn’t pack that efficient yet, and can only fit whole txs (although compressed with others) in the L1 data tx. (re @xrchz: how does the packing into blobs get done so there isn't space left over? i.e., the buffering of data up till the 4096*32 byte boundaries)


### 2022-10-22

**supernovahs** 10:07
Currently reading the eip4844.com to understand it more. So to simulate I would have to compare block by block if it's correct

**bridge-bot** 15:38
<EdFelten> Rollups already have to do efficient packing of data into batches with a fixed max size, and pricing of L1 calldata for L2 transactions, so they should be able to handle this without needing to invent anything.


### 2022-10-23

**jeffprestes** 11:27
Same here

**kevaundray** 19:15
Added a golang version of proto danksharding using gnark-crypto and based off of the new cryptography API in 3038 (still changing).

One question I have for client devs; now that your code essentially does no cryptography except compute version hashes. Is it more convenient to pass the blob as `[]byte` instead of `[][]byte` ? Same question re commitments

**kevaundray** 19:17
Link to the two possible APIs : 

API_1 : <https://github.com/crate-crypto/go-proto-danksharding-crypto/blob/master/api.go#L29>

API_2 : <https://github.com/crate-crypto/go-proto-danksharding-crypto/blob/master/alt_api.go#L10>

The APIs were quickly hashed together as I'm mostly trying to get feedback on what input structure is desired

**terencechain** 19:22
I dont really have a strong preference here but `[][]byte` is slighly nicer for us. The differences between the two isn't that much so I'll let someone else decide 🙂

**kevaundray** 19:31
Ahh thanks for the input 🙂 , I guess it depends on what you are going to do with it outside of using it with those cryptography functions

**kevaundray** 19:31
----

I also added a check to make sure that blobs were canonical (this now stops someone from committing to two blobs where the byte representation differs by the modulus). 

I ran a quick benchmark on my laptop and this adds ~1ms to the algorithm per polynomial when done sequentially, so the cost over many threads will probably be insignificant.

The tracking issue is here for discussion : <https://github.com/ethereum/consensus-specs/issues/3057>

**bridge-bot** 19:40
<kevaundray> > <kevaundray>  This check was actually already being done by go-kzg using ValidFr in From32 but it didn’t seem to be a part of the spec and not every library will check that the input is canonical (gnark-crypto does not) (re @sharded_data_bot: <Kev> ----

I also added a check to make sure that blobs were canonical (this now stops someone from committing to two blobs where the byte representation differs by the modulus). 

I ran a quick benchmark on my laptop and this adds ~1ms to the algorithm per polynomial when done sequentially, so the cost over many threads will probably be insignificant.

The tracking issue is here for discussion : <https://github.com/ethereum/consensus-specs/issues/3057>)


### 2022-10-24

**bridge-bot** 15:49
<timbeiko> Friendly reminder about our 4844 implementers' call tomorrow 14:30 UTC 😁 https://github.com/ethereum/pm/issues/647

Will share a zoom link here shortly before starting!

**potuz** 22:51
Oh that's bad timing for <@363800010518822915> 🙂

**terencechain** 22:54
it's ok, already gave our updates in the pm issue 😄
we'll schedule the internal meetings better next time

**bbuddha.xyz** 22:54
would adding ecAdd/ecMul/ecPairing precompiles for bls12-381 and abstracting evaluation with a solidity library replace the need for the point evaluation precompile? it seems like the `versioned_hash` thing disappears... could someone shed some light on the design choice there?


### 2022-10-25

**timbeiko** 14:09
4844 Implementers' call in 20 minutes 😄 
Agenda: https://github.com/ethereum/pm/issues/647
Zoom: https://ethereumfoundation.zoom.us/j/88332629239?pwd=YmNpVVpaVy93RXhOTS9DYmNtWGtLdz09

**ralexstokes** 14:31
we want the versioned hash construction in any case as it is likely the commitment scheme will change over time

this EIP is much simpler to ship if it is one thing to add to the EVM-level, rather than a set of precompiles like EIP-2537 so that would be the preferred path all other things being equal

i will separately bring up the bls precompiles on ACDs to see what appetite there is

**kanagwa** 18:55
Hi I have a few open questions related to 4844. I decided to ask here, let me know if it's not the right place:

- What it means `seeding the DHT`? In the context of 4844 Gossip.
- What are the rows/columns comparison with blobs? Also mentioned in some documents like `full danksharding row/column dissemination`.
- What’s the difference of push vs poll on distribution of blobs. In the context of Gossip.
- What’s the `forkchoice store`?

**bridge-bot** 20:38
<dankrad> <@665236020312145930> in 4844 there are no DHTs, no rows/colums. Your questions are about full sharding


### 2022-10-26

**kanagwa** 00:03
Oh make sense, thank you Dankrad

**logarithmicrex** 05:05
In the danksharding scheme does data get split up and distributed across the network in a horizontal/vertical subnet structure? Or was that just a component of a previous design.

**bridge-bot** 10:02
<dankrad> This is likely part of the design but nothing is 100% fixed yet

**logarithmicrex** 13:24
Thank you much appreciated!


### 2022-10-27

**roberto.bayardo** 03:28
hi all, I've started a todo list of all the work we want to get into our next version of the EIP-4844 devnet (v3):  https://github.com/Inphi/eip4844-interop/issues/43
Please provide input as appropriate.

**bbuddha.xyz** 04:25
smart, ty. also thanks for testing the waters on the other precomps 🙂


### 2022-11-01

**bridge-bot** 10:18
<asn_d6> gm. im back in the office.

I will start looking at all the various 4844 cryptography tickets that have been progresing the past two weeks. if there is anything i should look at before the call today, lmk.

cheers!

**timbeiko** 13:21
on that note 🙂 

**4844 Implementers' Call in ~1h (14:30 UTC)**
Agenda: https://github.com/ethereum/pm/issues/650
Zoom: https://ethereumfoundation.zoom.us/j/88332629239?pwd=YmNpVVpaVy93RXhOTS9DYmNtWGtLdz09
Notes from prev calls: https://docs.google.com/document/d/15EatedrJanNxBZGPVASvwq9xgbTs5UxjsDfjpM6ppSY/edit#

Not livestreamed, but will be recorded and uploaded to YT later today.

**bridge-bot** 17:14
<asn_d6> @dankrad @kevaundray OK https://github.com/ethereum/consensus-specs/pull/3038 is now ready for an ACK from your side. I fixed a bunch of minor issues that were blocking the tests from passing on the way.

If you ACK the latest commits, I can merge whenever.

**bridge-bot** 18:09
<asn_d6> @kevaundray thx for the review. will give some time to dankrad too.

**bridge-bot** 18:15
<kevaundray> > <kevaundray>  Alright sounds good, i’ll modify the rust and go impl later on in the week and start making interoperability tests (re @asn_d6: @kevaundray thx for the review. will give some time to dankrad too.)


### 2022-11-02

**bridge-bot** 10:24
<asn_d6> @hwwang thx for the review on 3038! i just finished the fixes.


### 2022-11-03

**bridge-bot** 09:50
<asn_d6> @hwwang @kevaundray @dankrad hello. hoping to get 3038 merged today so that c-kzg development can proceed in a stable fashion. sign-off reviews would be appreciated. thanks!

**bridge-bot** 10:07
<kevaundray> > <kevaundray>  Should be okay to merge I think, since the changes you made on top of mine and Dankrad’s commits were minor/non-controversial (re @asn_d6: @hwwang @kevaundray @dankrad hello. hoping to get 3038 merged today so that c-kzg development can proceed in a stable fashion. sign-off reviews would be appreciated. thanks!)

**bridge-bot** 10:08
<asn_d6> thanks

**bridge-bot** 10:09
<asn_d6> was hoping for hsiao-wei to look at it as well, as I attempted to fix her review

**bridge-bot** 10:09
<asn_d6> will give her some more time since she is semi-afk

**bridge-bot** 10:09
<asn_d6> i'm hoping to avoid the situation where we merge this one, and tomorrow open a new one

**bridge-bot** 12:41
<asn_d6> @dankrad let me know if u have any thoughts on https://github.com/ethereum/consensus-specs/pull/3038#discussion_r1012845245

**bridge-bot** 12:42
<asn_d6> seems like you added a preset which might not need to be a preset.

**bridge-bot** 12:44
<asn_d6> i mean like in theory we could encode field elements in 64 bytes or whatever, but I don't see why we would ever do that.

**bridge-bot** 13:05
<dankrad> It should just be a constant

**bridge-bot** 13:05
<dankrad> I defined it as a constant but somehow the testing broke

**bridge-bot** 13:09
<asn_d6> ack thx

**bridge-bot** 13:12
<hwwang> > <hwwang>  thanks, I will make it constant after the CL call today (re @dankrad: It should just be a constant)

**bridge-bot** 14:17
<dankrad> I think it's pretty much ready. Just one Q here: https://github.com/ethereum/consensus-specs/pull/3038#discussion_r1012962139

**bridge-bot** 14:19
<dankrad> I know the `"TESTING"` return value of `retrieve_blobs_sidecar` is naughty, but I am even more worried about `None` as some clients might confuse this value with "the blob is not available" and thus mistakenly implement it such that it passes when a blob is not available

**bridge-bot** 14:20
<dankrad> I guess long term the proper solution is to have a blob sidecar storage/retrieval in the test environment but I did not know how to properly implement this!

**bridge-bot** 14:20
<dankrad> So I guess we could leave it as it is and defer until we implement that?

**bridge-bot** 14:27
<asn_d6> ack. @hwwang maybe you have opinions about this one too.

**bridge-bot** 14:30
<hwwang> I’m fine with it in this PR.

On the other hand I have a minor nitpicking on `is_data_available`: it would only return True or throw exception, but its name feel like it may return False. 😅 Since we want to avoid using `try:… except:…` in specs so I’m not sure how to address it cleanly. I suppose client teams will implement it in a better way.

**bridge-bot** 14:31
<dankrad> maybe we should fix it and make it return True or False once we fix this problem

**bridge-bot** 14:31
<dankrad> I think it's cleaner

**bridge-bot** 14:34
<asn_d6> seems sorta orthogonal to the cryptography part of the PR

**bridge-bot** 14:35
<asn_d6> if we can address this soon, that would work, but otherwise we could also merge this PR so that the cryptography can be stabilized, and we can fix the data availbility interface part in a new PR

**bridge-bot** 14:36
<dankrad> Yes agree with that

**bridge-bot** 14:36
<dankrad> let's address this later with proper testing impl

**bridge-bot** 14:38
<asn_d6> on that note, i will wait for @hwwang to fix the bytes_per_field_element issue and I will merge later today. thanks all.

**jessepollak** 14:40
awesome work y'all - excited to get this merged!

**bridge-bot** 15:02
<asn_d6> OK! #3038 is now merged. Thanks @kevaundray @dankrad and @hwwang !!!

**bridge-bot** 15:02
<asn_d6> @xrchz I think you can consider the cryptography API stable now for the purposes of continuing development on c-kzg! Godspeed!

**bridge-bot** 15:06
<kevaundray> > <kevaundray>  Have also closed the two related issues for this (re @asn_d6: OK! #3038 is now merged. Thanks @kevaundray @dankrad and @hwwang !!!)

**bridge-bot** 15:52
<xrchz> there may be a type error in the spec

**bridge-bot** 15:52
<xrchz> unless `Blob` and `Polynomial` are still the same? I thought they are no longer

**bridge-bot** 15:52
<asn_d6> they not

**bridge-bot** 15:53
<xrchz> anyway `compute_aggregated_poly_and_commitment` calls `hash_to_bls_field` with a `Sequence[Blob]` as its first arg, but the type signature for that function takes a `Sequence[Polynomial]`

**bridge-bot** 15:55
<hwwang> > <hwwang>  btw is it easy for c-kzg to switch the preset variables? i.e., we customized `FIELD_ELEMENTS_PER_BLOB: 4` in the CL minimal preset for faster testing (re @asn_d6: @xrchz I think you can consider the cryptography API stable now for the purposes of continuing development on c-kzg! Godspeed!)

**bridge-bot** 15:56
<xrchz> in theory it should work - I #define'd it

**bridge-bot** 15:56
<asn_d6> > <asn_d6>  good point (re @xrchz: anyway compute_aggregated_poly_and_commitment calls hash_to_bls_field with a Sequence[Blob] as its first arg, but the type signature for that function takes a Sequence[Polynomial])

**bridge-bot** 16:03
<asn_d6> @xrchz ok will fix. it requires a small mod on the iteration of the hash_to_bls_field()

**bridge-bot** 16:04
<asn_d6> @hwwang perhaps we can sneak it into #3016 😅

**bridge-bot** 16:06
<asn_d6> ah no there is an easier fix that doesnt require modding hash_to_bls-field

**bridge-bot** 16:06
<asn_d6> sec

**bridge-bot** 16:16
<asn_d6> @xrchz @hwwang https://github.com/ethereum/consensus-specs/pull/3077

**bridge-bot** 16:19
<xrchz> lgtm

**bridge-bot** 16:20
<asn_d6> thx. it wouldn't surprise me if a few more type errors have sneaked in. python type checking is very weak when it comes to these custom types...

**bridge-bot** 16:24
<xrchz> am I right in thinking `evaluation_challenge` is basically `r ** n` in the field, where `n` is `len(kzg_commitments)`?

**bridge-bot** 16:25
<asn_d6> seems like it yes

**bridge-bot** 16:25
<asn_d6> not a big fan of how that code is written

**bridge-bot** 16:25
<asn_d6> seems like a bit of a footgun

**bridge-bot** 16:26
<asn_d6> it seems correct, but also not trivial to understand or implement

**bridge-bot** 16:26
<asn_d6> even though the underlying logic is indeed simple — as you mentioned

**bridge-bot** 16:27
<asn_d6> another approach would have been to call `compute_powers()` first with an extra length, and then split the output to `r_powers` and `evaluation_challenge` afterwards

**bridge-bot** 16:28
<asn_d6> this way you let `compute_powers()` stay responsible for maintaining the powers, and the caller just splits the output

**bridge-bot** 16:31
<xrchz> thanks that makes sense

**bridge-bot** 16:35
<xrchz> `ENDIANNESS` == `"little"`? (can't see where it's defined)

**bridge-bot** 16:38
<asn_d6> yes

**bridge-bot** 16:38
<asn_d6> its defined in phase0 part of the spec

**bridge-bot** 16:38
<asn_d6> sec

**bridge-bot** 16:39
<asn_d6> https://github.com/ethereum/annotated-spec/blob/master/phase0/beacon-chain.md#constants

**bridge-bot** 16:47
<asn_d6> merged #3077 too. thx @hwwang and @xrchz .

**bridge-bot** 17:09
<kevaundray> > <kevaundray>  Yeah this is correct, both challenges can be computed in one round now (re @xrchz: am I right in thinking evaluation_challenge is basically r ** n in the field, where n is len(kzg_commitments)?)

**bridge-bot** 17:11
<kevaundray> > <kevaundray>  Open to changing this, I wrote it the way I saw most python code being written. In my mind, I thought about using compute_powers and then taking the last element, but thought this looked simpler (re @asn_d6: not a big fan of how that code is written)

**bridge-bot** 17:30
<asn_d6> > <asn_d6>  ack. i guess we can leave as is for now. (re @kevaundray: Open to changing this, I wrote it the way I saw most python code being written. In my mind, I thought about using compute_powers and then taking the last element, but thought this looked simpler)


### 2022-11-04

**tbenr** 17:12
Hey, I'm not kzg guru, can someone points me where in CL client the trusted setup presets  `KZG_SETUP_G1` and `KZG_SETUP_LAGRANGE` will be used? maybe in the kzg library initialization? I see `KZG_SETUP_G2` used in `verify_kzg_proof` but I don't see the others two

**ralexstokes** 17:28
<@504202741933932544> they will all need to be supplied as inputs to the kzg library we are working on

**ralexstokes** 17:28
this is the latest afaik: https://github.com/dankrad/c-kzg/tree/4844_3038/src

**ralexstokes** 17:28
you can look in the header file to get a sense for how they will be used

**ralexstokes** 17:28
and there is some bespoke format for recording them in `trusted_setup.txt`

**ralexstokes** 17:29
so as a CL dev, there will be some nice bindings around this library you can use and you'd just pipe in the trusted setup to it

**tbenr** 17:31
Oky good Thanks

**tbenr** 18:35
- `ROOTS_OF_UNITY`
- `FIAT_SHAMIR_PROTOCOL_DOMAIN`
will be part of the `trusted_setup.txt`  I guess..

**bridge-bot** 18:44
<xrchz> the trusted_setup.txt format does not include those

**bridge-bot** 18:45
<xrchz> FIAT_SHAMIR_PROTOCOL_DOMAIN is fixed in the spec

**bridge-bot** 18:46
<xrchz> https://github.com/dankrad/c-kzg/blob/4844_3038/src/c_kzg_4844.h#L34  implementing https://github.com/ethereum/consensus-specs/blob/dev/specs/eip4844/polynomial-commitments.md#blob

**bridge-bot** 18:47
<xrchz> we have the roots of unity here, but i dunno where they are specified https://github.com/dankrad/c-kzg/blob/4844_3038/src/c_kzg_4844.c#L433

**kevaundray** 19:15
You use SETUP_LAGRANGE when commuting to blobs since blobs are viewed as polynomials in Lagrange form, see: https://github.com/ethereum/consensus-specs/blob/master/specs/eip4844/polynomial-commitments.md#blob_to_kzg_commitment

**kevaundray** 19:17
KZG_SETUP_G1 is useful because:

- this is what the trusted setup will output, you will then transform it to the Lagrange setup 

- In verify, instead of bls.G1 you can/should use the degree 0 element in KZG_SETUP_G1

**kevaundray** 19:20
Libraries will usually define a primitive root, usually it’s the smallest one and this is used to generate the roots of unity for size 4096. The primitive root for the field being used should be 5, I believe the specs used 7 which may need to be changed

**xrchz** 19:45
I haven't touched that root - it's the same as whatever Ben put into original c-kzg.


### 2022-11-05

**kevaundray** 04:09
<@&595685821026271242> ^

**tbenr** 14:12
Thanks for the info. Seems like `FIAT_SHAMIR_PROTOCOL_DOMAIN`  is more a constant than a preset.
Just for additional clarification: everything under `polynomial-commitments.md` falls under the responsibility of the kzg library (ie validation that BLSFieldElements  must be in `0 <= x < BLS_MODULUS` ), is that correct?

**kevaundray** 14:21
Yeah that’s a protocol constant, that would not change.

Yeah, that’s the idea, for that particular check, there is an issue here for it: https://github.com/ethereum/consensus-specs/issues/3057

**bridge-bot** 20:46
<dankrad> > <dankrad>  7 is the right one. 5 is not primitive (re @sharded_data_bot: <Kev> [reply]: Libraries will usually define a primitive root, usually it’s the smallest one and this is used to generate the roots of unity for size 4096. The primitive root for the field being used should be 5, I believe the specs used 7 which may need to be changed)

**bridge-bot** 20:47
<kevaundray> > <kevaundray>  Yep, made a typo, thanks for the correction (re @dankrad: 7 is the right one. 5 is not primitive)


### 2022-11-07

**logarithmicrex** 14:41
I've gotten a little lost on terminology, specifically what we mean by "shard" in the context of Danksharding. Is a shard a single blob index over time (for example, shard 7 would always be the shard with index 7)? Or is it more like "the Arbitrum shard" where all blobs posted by Arbitrum taken together would be that shard?

**bridge-bot** 15:59
<dankrad> more like the first, I think

**dmitriishmatko** 17:49
It's not clear from the spec for me, whether we keep old `beacon_block` gossip topic and keep gossiping BeaconBlock without blobs too
> All topics remain stable except the beacon block topic which is updated with the modified type.
so we keep old one too?
> The new topics along with the type of the data field of a gossipsub message are given in this table:
> `beacon_block_and_blobs_sidecar`

**mbrain** 19:39
We don't know either. Need to clarify the spec.

**bridge-bot** 21:00
<inphi> > <inphi>  We discussed at the 4844 call to not keep the old topic. We no longer wanna propagate or accept virgin beacon blocks after the 4844 upgrade (re @sharded_data_bot: <Dmitrii Shmatko> It's not clear from the spec for me, whether we keep old `beacon_block` gossip topic and keep gossiping BeaconBlock without blobs too
> All topics remain stable except the beacon block topic which is updated with the modified type.
so we keep old one too?
> The new topics along with the type of the data field of a gossipsub message are given in this table:
> `beacon_block_and_blobs_sidecar`)

**bridge-bot** 21:01
<dankrad> What is the idea for when we get full sharding? Are we going to strip it off again and go back to virgin blocks?

**bridge-bot** 21:03
<inphi> We didn't think that far ahead, but I assume so. In that case, we can keep using the same topic while leaving the blobs_sidecar field unset.

**bridge-bot** 21:03
<dankrad> right

**bridge-bot** 21:03
<dankrad> we should probably check that the transition that way is easy as well


### 2022-11-08

**jessepollak** 14:40
**4844 Implementers' Call in ~1h (15:30 UTC)**

Agenda: https://github.com/ethereum/pm/issues/655
Zoom: https://ethereumfoundation.zoom.us/j/88332629239?pwd=YmNpVVpaVy93RXhOTS9DYmNtWGtLdz09
Notes from prev calls: https://docs.google.com/document/d/15EatedrJanNxBZGPVASvwq9xgbTs5UxjsDfjpM6ppSY/edit#

Not livestreamed, but will be recorded and uploaded to YT later today.


### 2022-11-09

**timbeiko** 12:29
Recording finally up: https://youtu.be/GoUTXA9cPpA 😄 !

**ralexstokes** 20:19
repost from the <#1031999860997619843> channel but FYI:

https://github.com/ethereum/EIPs/pull/5906


### 2022-11-11

**tbenr** 10:45
What the honest validator should do when struggles to get blobs? Can he start attesting as soon as he has validated blobs of the chain head? or should he have validated blobs for all post-finalized blocks?
It would be an realistic situation in case we had a fully decoupled block-sidecar networking and an optimistic sidecar handling

**kevaundray** 17:25
<@159152274659082240> <@898563924440543283> Re <https://github.com/mdehoog/go-ethereum/pull/47#discussion_r1019393426> The idea from the new crypto API is to just use bytes on the client side, so you will never use BLSFieldElement or bls.Fr on the client side, even for the precompiles

**bridge-bot** 17:33
<dannyryan> *Blob availability* in 4844 and in full-sharding with DAS is a validity condition of a chain. fully verifying would mean to know that within the pruning period that blobs are available (fully downloaded in 4844).

You could potentially argue for a node that just comes online to only require a shorter period — e.g. from when their checkpoint state began or from most recent finalized. These are arguably safe but imo chain attestation availbility run *must* be the same as a user's chain availability rule

**bridge-bot** 17:33
<dannyryan> within the fork-choice document we should make a rule clear

**bridge-bot** 17:33
<dannyryan> as it pertains not only to validators but to users as well. and the fork choice will ripple up to the validator doc

**bridge-bot** 17:34
<dannyryan> imo, we should have avail checked for the full pruning period unless a strong argument for what the network might fail at those depths is presented

**bridge-bot** 17:34
<dannyryan> at which point we should evaluate (1) the fork choice avail rule for those depths and (2) changing the pruning depth due to some sort of p2p issue

**roberto.bayardo** 19:02
It might make sense to expose both APIs since the conversion to bls.Fr will have to take place somewhere (& clients can then choose whats' most convenient)?

**roberto.bayardo** 19:03
(The latest Precompile impl just accepts one blob of bytes fwiw, so it doesn't have to know anything about bls package)

**roberto.bayardo** 19:07
I think that could work well : have a primary bytes API, which is just a types translation layer to the bls APIs. Question is if there's benefit to expose the bls apis publicly once we have that.

**roberto.bayardo** 19:12
FYI potential minor issue w/ the consensus spec? https://github.com/ethereum/consensus-specs/pull/3096

**kevaundray** 19:14
Hmm right, I don't think there will be

**roberto.bayardo** 19:15
was concerned there might be some excessive conversion going on, but haven't thought it all the way through.

**roberto.bayardo** 19:16
On it though! bytes API incoming.

**kevaundray** 19:42
Thanks!

**kevaundray** 19:42
I think it should be fine, since that method is doing a permutation and not modifying the original elements; so its the same set.

In code, it will be doing the check that you noted though

**roberto.bayardo** 19:43
seems to be bit shifting the elements as well?

**kevaundray** 19:47
There is some bit magic being done, but I think its still a permutation

**roberto.bayardo** 19:48
it is indeed magical then! I guess there's some symmetry in there?

**kevaundray** 19:58
Yep, you can double check in your go code by applying the permutation and checking that each element in one is in the other 😄 (set should be distinct)

**roberto.bayardo** 19:58
you think it's at least worth a comment? I think others may end up similarly surprised that it works!

**roberto.bayardo** 20:00
I guess the function name implies it is indeed just a permutation.

**roberto.bayardo** 20:00
I was thinking though within the implementation to leave a comment that the bit shifts indeed preserve permutation property

**kevaundray** 20:03
Yeah, I think it would make sense to comment it in implementations, maybe someone changes the name in golang for example 🤷‍♂️

**roberto.bayardo** 20:08
Oh I think it's mostly my lack of familiarity with python why this looks weird. Now that I look at the golang impl it's pretty clear it's just a simple perm.

**kevaundray** 20:48
<@898563924440543283> 

- It was my understanding that `hash` denotes sha256
- So here, where we are doing version hashing, I would expect it to use sha256 <https://github.com/ethereum/consensus-specs/blob/dev/specs/eip4844/beacon-chain.md#kzg_commitment_to_versioned_hash>
- In the geth code, it seems to be using Keccak256 <https://github.com/mdehoog/go-ethereum/blob/eip-4844/core/types/data_blob.go#L67>

Am I misunderstanding something here?

**ralexstokes** 22:18
seems like a bug in that geth fork -- you are correct that `hash` is sha256


### 2022-11-12

**roberto.bayardo** 00:53
Yup, could be leftover from an earlier spec .. that code is from 9 months back or so.  Will update in my open PR.

**roberto.bayardo** 00:58
(nice catch BTW!)

**kevaundray** 01:00
Ah makes sense now

**tbenr** 06:30
The point is that if we let attest quickly after a node does a checkpoint sync, then there is a quick escape for online nodes that have gaps in their blobs.
Btw a node that currently comes online with a checkpoint sync needs to wait EL sync.

I agree that spec should be more explicit on validator side

**terencechain** 16:55
https://github.com/ethereum/consensus-specs/issues/3099 opened an issue <@504202741933932544> <@291925846556540928>


### 2022-11-14

**kevaundray** 16:20
<@898563924440543283> or <@159152274659082240> Trying to understand this behaviour: <https://github.com/mdehoog/go-ethereum/blob/eip-4844/signer/core/apitypes/types.go#L154>

Correct me if I'm wrong; does this mean that if I submit a transaction with two blobs, blobA is valid, but blobB is invalid, then the transaction will be correct and we ignore blobB?

**roberto.bayardo** 16:58
looks that way doesn't it. that's pretty old code though (9 months back) so pershaps it was meant to be revisited. tagging <@203220829473996800>lambda who authored it.

**kevaundray** 17:01
Ahh okay, forwarding to proto:

If this is the case, I was wondering why the transaction is not rejected as a whole, given one of the blobs were incorrect

**bridge-bot** 17:01
<protolambda> > <protolambda>  See comment in code: the function didn’t have an error return argument, so I made it default to something that can at least be processed, instead of refactoring the tx api flow (re @sharded_data_bot: <Roberto Bayardo> [reply]: looks that way doesn't it. that's pretty old code though (9 months back) so pershaps it was meant to be revisited. tagging @protolambda who authored it.)

**roberto.bayardo** 17:02
thx, yes that comment made me suspect it was a temporary thing. Let me look into propagating the error.

**kevaundray** 17:09
To confirm, the correct behaviour when one of the blobs is incorrect in a tx is to reject the whole tx?

**roberto.bayardo** 17:32
I would think so... if I sent a tx and any of the blobs were silently dropped I'd be really confused!

**roberto.bayardo** 17:35
it's also a little odd that that code isn't just using the commitments and versioned hashes being returned by ComputeCommitmentsAndAggregateProof.  I will clean that up as well.

**roberto.bayardo** 18:18
<@427491045308235776> added the fix & cleanup for this to my open PR. Thanks for flagging!

**bridge-bot** 18:26
<dannyryan> Current beacon_block_and_sidecar gossip conditions are insufficient to prevent arbitrary actors getting a corrupted sidecar gossiped to the network

https://github.com/ethereum/consensus-specs/issues/3103

**bridge-bot** 18:27
<dannyryan> pretty confident, but maybe I'm missing something

**bridge-bot** 18:50
<inphi> > <inphi>  I thought the idea was to use the kzg commitments in the block to verify the blobs sidecar's aggregated proof? (re @dannyryan: Current beacon_block_and_sidecar gossip conditions are insufficient to prevent arbitrary actors getting a corrupted sidecar gossiped to the network

https://github.com/ethereum/consensus-specs/issues/3103)

**bridge-bot** 18:52
<inphi> This verification essentially confirms that the sidecar is tethered to the beacon block. If someone mutates the sidecar and breaks the tether, then the coupled message will get rejected at gossip

**bridge-bot** 18:54
<dannyryan> but those checks are not done as gossip validations

**bridge-bot** 18:54
<dannyryan> meaning the block and sidecar can be forwarded prior to doing those

**bridge-bot** 18:55
<dannyryan> another example — we forward a block on gossip before executing all TXs and cehcking the state root, but that's okay because at least the TXs and state root committed to by the proposer are (1) cehcked that the proposer committed them due to the signature and (2) can't be mutated by others.. due to the signature

**bridge-bot** 18:55
<dannyryan> so it's okay to defer some expensive checks to get the block out but they need a cryptoeconomic commitment if they are to be forwarded pre-checked

**bridge-bot** 18:56
<dannyryan> > Once the sidecar and beacon block are received together, validate_blobs_sidecar can unlock the data-availability fork-choice dependency.

`validate_blobs_sidecar` is what actually checks these but this function is not a gossip validation condition

**bridge-bot** 18:56
<dannyryan> so we either need `validate_blobs_sidecar` to be a gossip condition or to sign the blobs side car

**bridge-bot** 18:59
<dannyryan> `verify_aggregate_kzg_proof` for the sidecar would need to be sufficiently cheap to throw it into the gossip validations. It's a pairing_check so similar to the proposer signature so maybe you can argue that it's cheap enough

**bridge-bot** 18:59
<inphi> ah i see. Yeah we need to add blob validation to the gossip condition.

**bridge-bot** 18:59
<inphi> i thought it was already there for some reason.

**bridge-bot** 19:02
<dannyryan> right so given that it cost the same to do this check vs do anothe r sig check, we should do the sidecar kzg validation here

**bridge-bot** 19:02
<terencechain> what are the latest blob validation benchmark numbers? I wonder if it makes sense to prefer signature over

**bridge-bot** 19:02
<inphi> tho It's not cheap per se (about 12ms rn) to verify the sidecar proof at gossip.

**bridge-bot** 19:02
<dannyryan> should be the same cost roughly as doing a proposer signature check, no?

**bridge-bot** 19:03
<terencechain> proposer signature check is typically 1-5ms

**bridge-bot** 19:03
<inphi> > <inphi>  no. There's quite a bit of work involved before it does the pairing check. (re @dannyryan: should be the same cost roughly as doing a proposer signature check, no?)

**bridge-bot** 19:04
<dannyryan> I see

**bridge-bot** 19:06
<inphi> but that number is for 2mb blobs. With 256kb blobs, it's ~4ms

**bridge-bot** 19:07
<dannyryan> okay, added this added this to that issue — 
So we can either sign the payload and do another sig check or we can run the full validate_blobs_sidecar.
<@159152274659082240> estimates validate_blobs_sidecar as ~12ms @ 2MB (4ms at 256kb) whereas the signature check @terencechain estimates at 1 to 4ms. If we run validate_blobs_sidecar will it be dominant wrt time? If so, we need to be careful here. If not, lets just do that.

**kevaundray** 19:31
Adding onto this, to get an idea of the pure cryptographic numbers, without serialisation costs on my laptop:

```
goos: darwin
goarch: amd64
pkg: github.com/crate-crypto/go-proto-danksharding-crypto/agg_kzg
cpu: Intel(R) Core(TM) i9-9980HK CPU @ 2.40GHz
BenchmarkAggVerify1-16                          2499203 ns/op
BenchmarkAggVerify2-16                          3278393 ns/op
BenchmarkAggVerify3-16                          4033615 ns/op
BenchmarkAggVerify4-16                          4844001 ns/op
BenchmarkAggVerify5-16                          5763020 ns/op
BenchmarkAggVerify6-16                          6500817 ns/op
BenchmarkAggVerify7-16                          7366121 ns/op
BenchmarkAggVerify8-16                          8267168 ns/op
BenchmarkAggVerify9-16                          8857999 ns/op
BenchmarkAggVerify10-16                         9594048 ns/op
BenchmarkAggVerify11-16                        10273552 ns/op
BenchmarkAggVerify12-16                        14101749 ns/op
BenchmarkAggVerify13-16                        13103934 ns/op
BenchmarkAggVerify14-16                        13431766 ns/op
BenchmarkAggVerify15-16                        15368090 ns/op
BenchmarkAggVerify16-16                        14334650 ns/op
```


Legend:

BenchmarkAggVerifyX-K : X denotes the amount of blobs and K denotes the number of cores on my machine

**bridge-bot** 22:19
<asn_d6> Hello. Chances are I'm not gonna be able to attend the call tomorrow. @kevaundray can you please summarize the progress on the recent crypto PRs #3097 and #3093 during the call tomorrow?

**bridge-bot** 22:20
<kevaundray> > <kevaundray>  Yep sure (re @asn_d6: Hello. Chances are I'm not gonna be able to attend the call tomorrow. @kevaundray can you please summarize the progress on the recent crypto PRs #3097 and #3093 during the call tomorrow?)


### 2022-11-15

**timbeiko** 01:20
Friendly reminder that tomorrow's call is at 15:30 UTC, agenda is here: https://github.com/ethereum/pm/issues/663

**timbeiko** 14:37
4844 Implementers' call in ~55m (15:30 UTC)
Agenda: https://github.com/ethereum/pm/issues/663
Zoom: https://ethereumfoundation.zoom.us/j/88332629239?pwd=YmNpVVpaVy93RXhOTS9DYmNtWGtLdz09

**pawandhananjay** 17:39
regarding this https://github.com/ethereum/consensus-specs/issues/3103
If we add a proposer signature on the sidecar, what would we be signing? if we sign the sidecar's merkle root, the hashing costs would be similar to time it takes for `validate_blobs_sidecar`

**bridge-bot** 17:51
<inphi> could you provide some more details on the hashing cost? How does it compare with 256kb blobs?

**pawandhananjay** 17:57
https://discord.com/channels/595666850260713488/1031999860997619843/1035203790384668732

**bridge-bot** 18:02
<inphi> ah right, thanks. We'll be signing the merkle root of the sidecar. At the community call we discussed this and are favoring kzg proof verification. If it becomes an issue in the future/postupgrade, we can always switch to signature verification.
We'll discuss this again at the next community call so feedback is still welcome.

**timbeiko** 19:11
Recording from today's call: https://youtu.be/3vWBTEJSeSY

**timbeiko** 19:12
And notes with open action items: https://docs.google.com/document/d/15EatedrJanNxBZGPVASvwq9xgbTs5UxjsDfjpM6ppSY/edit#

**bridge-bot** 19:16
<dannyryan> > <dannyryan>  I want to be careful about adding verification per hop and at least make it moderately future proof to do it the same way we'd do if 256kb vs 1MB (that is if the time is untenable at 1MB then that's a bit of a red flag).

That said, you're right on the merklization of the large payload. If that is of the same computational complexity as doing the kzg verification, then signing def doesn't make sense

As for increasing the number from 256kb to something larger, we need to consider not only the bandwidth but the additional computation cost at each hop — which CALLDATA won't 100% mirror although block data is merklized so some extra comp cost happens in this case) (re @inphi: ah right, thanks. We'll be signing the merkle root of the sidecar. At the community call we discussed this and are favoring kzg proof verification. If it becomes an issue in the future/postupgrade, we can always switch to signature verification.
We'll discuss this again at the next community call so feedback is still welcome.)

**bridge-bot** 19:18
<dannyryan> thanks for the benchmarks @inphi  🙏


### 2022-11-17

**bridge-bot** 23:53
<dannyryan> re this issue: https://github.com/ethereum/consensus-specs/issues/3109

If we are going to tightly couple the range and byroot requests, then we can acutally just remove beacon_slot and beacon_root from the sidecar and thus remove the conditions related to (1) and (2)

Any strong feelings here? We are cutting a release tomorrow so we can either
1. do nothing (these conditions are fine for non-adversarial testnets as is)
2. do the fixes from the issue
3. remove root and slot from sidecar

Will default to (1) unless there is a particular reason to rush in (2) or (3) before the release


### 2022-11-18

**bridge-bot** 22:03
<asn_d6> Hello all.

Right now, when a block contains no blob transactions, we still send an empty sidecar because `blobs_sidecar` is a mandatory field of `SignedBeaconBlockAndBlobsSidecar`.

This behavior trickles all the way down to the KZG library since in this special case the KZG functions will be called with empty lists of blobs/commitments. This is tackled in https://github.com/ethereum/consensus-specs/pull/3093 which IMHO impacts some useful invariants in the crypto code (i.e. the invariant that when we are asked to validate a blob, we are also given a blob to validate).

Has it been considered that the `blobs_sidecar` could be optional? And if yes, why has it been discarded as a notion?

Thanks!

**bridge-bot** 23:53
<dannyryan> optional doesn't seem entirely bad. as one of hte validations is to make sure what you receive in the block matches to the sidecar. so you'd quickly see >0 kzg commitments in the beacon block and no sidecar and REJECT


### 2022-11-19

**bridge-bot** 09:05
<xrchz> A note for anyone using the C-KZG 4844 library, the canonical repo is now at https://github.com/ethereum/c-kzg-4844

**bridge-bot** 09:18
<xrchz> I think I found a small typo in the spec https://github.com/ethereum/consensus-specs/pull/3120


### 2022-11-21

**timbeiko** 20:02
**4844 Implementers' call tomorrow 15:30 UTC**
Agenda: https://github.com/ethereum/pm/issues/670
Zoom to be shared here before the call


### 2022-11-22

**bridge-bot** 09:30
<asn_d6> @protolambda thx for the review on eip pr #6002

**bridge-bot** 09:30
<asn_d6> there are merge conflicts because of the precompile modulus PR

**bridge-bot** 09:30
<asn_d6> should i rebase and force-push?

**bridge-bot** 09:30
<asn_d6> i will need another review ACK in that case

**bridge-bot** 09:52
<protolambda> @asn_d6 Yes, please rebase, let me know if I can help

**bridge-bot** 09:52
<asn_d6> ok doing it

**bridge-bot** 09:54
<asn_d6> ok pushed

**bridge-bot** 09:55
<asn_d6> i was slighty naughty and switched the order of `assert kzg_to_versioned_hash(commitment) == versioned_hash` and `assert verify_kzg_proof(commitment, z, y, kzg_proof)` as part of this rebase to match the old order (the order was reversed in the pre-force-push PR)

**bridge-bot** 11:29
<asn_d6> @protolambda can you also merge?

**bridge-bot** 11:29
<asn_d6> i dont have write access to eips

**bridge-bot** 11:30
<asn_d6> i disabled auto merge

**bridge-bot** 11:30
<asn_d6> so that u get ur review in

**bridge-bot** 11:30
<asn_d6> but now im regretting it

**bridge-bot** 11:30
<protolambda> @asn_d6 me neither, but it should auto-merge with bot after the approval. Can you re-enable auto merge?

**bridge-bot** 11:33
<asn_d6> cant find how to do it

**bridge-bot** 11:34
<asn_d6> we might need some assistance by <@543900561460822016>

**bridge-bot** 11:34
<protolambda> Already tagged Micah in github PR

**bridge-bot** 11:34
<asn_d6> (i found this weird thhing https://github.com/suzuki-shunsuke/reenable-automerge-action but not sure how to use it)

**bridge-bot** 12:34
<protolambda> @asn_d6 maybe try closing and re-opening the PR to get it unstuck?

**bridge-bot** 12:36
<asn_d6> let me try

**bridge-bot** 12:43
<protolambda> it worked, thanks @asn_d6

**timbeiko** 15:12
4844 call in ~15m! 
Agenda: https://github.com/ethereum/pm/issues/670
Zoom: https://ethereumfoundation.zoom.us/j/88332629239?pwd=YmNpVVpaVy93RXhOTS9DYmNtWGtLdz09

**terencechain** 17:12
https://github.com/ethereum/consensus-specs/pull/3125 feedback welcome 🙏


### 2022-11-23

**bridge-bot** 14:54
<asn_d6> the last open cryptography PR #3093 just got merged.

**bridge-bot** 14:55
<asn_d6> next steps on the cryptography side is probably to discuss whether we want to introduce functions to do batch verificaton on the spec, for use during sync

**bridge-bot** 14:56
<asn_d6> i can see the value in standarizing how the batched verification works, instead of having ad-hoc impementations in clients.

**bridge-bot** 14:56
<asn_d6> both in terms of guiding the client devs, and also eventually introducing test vectors etc.

**bridge-bot** 14:58
<sauliusgr> by batched verification you mean batching multiple blobs?

**bridge-bot** 14:59
<asn_d6> probably batching the verification of multiple blocks

**bridge-bot** 14:59
<asn_d6> wrt blobs of course

**bridge-bot** 15:03
<sauliusgr> at least from our experience with optimising syncing at Grandine (we have very fast sync) there are various subtle things when sqeezing for performance. Sometimes it's actually faster to very two things in parallel comparing to cryptographic batching algo that takes less cpu cycles but actually is slower in time on single/less threads. So this is very case-by-case, especially when some surrounding details raises like limitation of what can be batched together.

**bridge-bot** 15:03
<asn_d6> good point

**bridge-bot** 15:04
<asn_d6> i think before we commit to introducing yet another crypto functionality as part of the spec, we should get some more precise benchmarks/figures on how blob verification is bottlenecking sync

**bridge-bot** 15:05
<dannyryan> > <dannyryan>  this doesn't need to be part of the spec, right? (re @asn_d6: i think before we commit to introducing yet another crypto functionality as part of the spec, we should get some more precise benchmarks/figures on how blob verification is bottlenecking sync)

**bridge-bot** 15:05
<dannyryan> just part of the lib(s)?

**bridge-bot** 15:05
<asn_d6> that's true

**bridge-bot** 15:05
<asn_d6> but not sure if we should let lib(s) implement it however they want without any guidance

**bridge-bot** 15:05
<asn_d6> but maybe we should give them the freedom

**bridge-bot** 15:06
<asn_d6> i don't see Pawan in this TG channel, but if you read this, please let us know if you get some benchmarks on this :)

**bridge-bot** 15:07
<dannyryan> I'd be careful about hoisting too many optimizations into the core spec. Guidance can be provided in other venues

**bridge-bot** 15:08
<asn_d6> agreed

**bridge-bot** 15:08
<asn_d6> let's first decide whether this optimization needs to get in the lib(s). we can  then figure out how guidance should be provided.

**bridge-bot** 15:22
<kevaundray> > <kevaundray>  If you are going to batch verify X blob proofs, then you could also verify X blob proofs in parallel. The latter seems to be easier to do in client implementations and may be fast enough for sync purposes on the _average_ machine to justify not doing batch verification (re @asn_d6: let's first decide whether this optimization needs to get in the lib(s). we can  then figure out how guidance should be provided.)

**bridge-bot** 20:25
<sauliusgr> Some benchmarks - BLST and MCL seems close for proof computation, but surprisingly MCL is much slower for verification. https://github.com/sifraitech/kzg/actions/runs/3533395076/jobs/5928958636#step:8:115 https://github.com/sifraitech/kzg/actions/runs/3533395076/jobs/5928958636#step:17:251


### 2022-11-24

**pawandhananjay** 07:55
will post benchmarks with local testnets soon

**pawandhananjay** 14:33
is this the config that we eventually plan to use for devnet 3? https://github.com/Inphi/eip4844-interop/blob/master/shared/chain-config.yml
it's a bit weird to have a preset which is not minimal or mainnet. On lighthouse, this would involve adding another preset configuration that we won't use anywhere else so it'd be a pain to maintain only for the devnets.
Any particular reason why we can't use mainnet/minimal presets? afaik, we have used mainnet presets for all merge and altair devnets

**pawandhananjay** 14:48
cc <@466006586477772831>

**jimmygchen** 14:55
I think there were some issues getting minimal presets to run earlier (cc <@159152274659082240> ), probably just need some investigation there. Another reason for not using minimal was `FIELD_ELEMENTS_PER_BLOB` (4) conflicts with whats been used in execution (4096)
so we could probably stick with mainnet preset, unless we really need the lower `SLOTS_PER_EPOCH` ?


### 2022-11-25

**__flcl** 12:21
Hey guys! Could you share your opinion whether withdrawals and 4844 forks can be timestamp based as by spec or you prefer to have them block number based for now(devnet3)? Let's find consensus

**realbigsean** 14:11
I think we should use timestamp - is there any reason to use block number?

**timbeiko** 18:51
Simpler for EL devs, but has a ton of bad side effects so we agreed to do timestamps


### 2022-11-27

**sky.cactus** 07:11
I *think* it is more like "consistent for EL devs" since all previous forks were based on block number.  If we were having this conversation at chain launch, then I don't think block number would be any easier?

**sky.cactus** 07:11
I'm relying on <@360491619402776577> to correct me if I'm wrong here.

**potuz** 08:04
I think it is actually easier since the timestamp/block number is used in the calculation of the fork digest and we have already seen bugs about this in Shanghai's devnets

**sky.cactus** 12:46
Which is easier, block number?

**potuz** 12:52
From looking at geth's code it looks like it

**mariusvanderwijden** 13:29
Well since we will need to use timestamp in the end anyway it kinda makes sense to roll with it as soon as possible imo

**potuz** 13:31
Sure, I'm certainly not advocating otherwise, just answering Micah


### 2022-11-28

**timbeiko** 19:12
**4844 Implementers' Call tomorrow 15:30 UTC**
Agenda: https://github.com/ethereum/pm/issues/679


### 2022-11-29

**timbeiko** 15:22
Sorry for the late link, but 4844 call starting in ~8 mins!

Agenda: https://github.com/ethereum/pm/issues/679
Zoom: https://ethereumfoundation.zoom.us/j/88332629239?pwd=YmNpVVpaVy93RXhOTS9DYmNtWGtLdz09

**inphi** 22:32
The transaction receipt contains the `cumulative gas used` . Would it be useful to add a `cumulative data gas used` to the receipts tuple?
<@203220829473996800> <@415548822983278593> <@898563924440543283>

**protolambda** 23:24
The data can already be derived from the block header and transaction contents, so the "hydrate" receipts method in geth can be modified to add it as metadata upon reading the receipts. And then just make it an optional field in the JSON api response. We've done something very similar to add L2 fields to the receipt data.

**protolambda** 23:26
See api: https://github.com/ethereum/go-ethereum/blob/master/internal/ethapi/api.go#L1605
and `DeriveFields` https://github.com/ethereum/go-ethereum/blob/master/core/types/receipt.go#L399

**inphi** 23:33
sure. but is there any value in surfacing this data gas used as an intrinsic receipt property?

**protolambda** 23:36
It's a nice-to-have. It will make some things easier when working with trusted local nodes, or to make non-critical things like dashboards. More serious users, like rollup implementations, likely won't use the receipt meta-data, but instead compute the costs themselves, to not trust whatever the L1 RPC service may claim in the response, if it's critical data.

**protolambda** 23:39
We can change the EIP to include the cumulative data-gas as part of the consensus-data in the receipt, so it can be verified against the receipt-root instead of recomputing it, but since recomputing it is quite trivial (compared to EVM execution), it doesn't seem worth the additional consensus change.

**inphi** 23:43
Sounds good to me to not make it part of consensus then. Thanks.

**roberto.bayardo** 23:47
maybe put it in an issue in the interop repo as a nice-to-have?

**inphi** 23:49
sure, why not.


### 2022-11-30

**jimmygchen** 11:34
Hi, I've created a PR to update Beacon API to support the EIP-4844 types here, please take a look here. Feedback appreciated! 
https://github.com/ethereum/beacon-APIs/pull/271

**jimmygchen** 12:03
I have created a summary of the builder spec changes for 4844 based on earlier discussions in this channel (cc: <@363800010518822915> <@607055410104500244>):
https://hackmd.io/@jimmygchen/B1dLR74Io
<@665236020312145930> and I have started drafting a builder spec PR for these changes, so any feedback on this doc is appreciated 🙏


### 2022-12-01

**jimmygchen** 14:36
Hi all, <@665236020312145930> and I have drafted a PR on builder spec changes for EIP-4844 (& Capella) and we'd love to get some feedback on this as we're first time contributors and still trying to wrap our head around things  🙏
https://github.com/ethereum/builder-specs/pull/58


### 2022-12-05

**bridge-bot** 13:55
<asn_d6> FWIW just merged https://github.com/ethereum/EIPs/pull/6082 which syncs EIP cryptography with the consensus-specs, and also clarifies how inputs should be validated in the precompile.


### 2022-12-06

**timbeiko** 15:07
**4844 Implementers' Call in ~25 min (15:30 UTC)**
Agenda: https://github.com/ethereum/pm/issues/684
Zoom: https://ethereumfoundation.zoom.us/j/88332629239?pwd=YmNpVVpaVy93RXhOTS9DYmNtWGtLdz09

**timbeiko** 21:55
Recording from the call: https://youtu.be/2lSGS9weOv0


### 2022-12-11

**potuz** 13:42
<@203220829473996800> continuing the Twitter argument. I like the idea of using RPC methods  in the eth namespace. I just wanted to mention that regardless what we do, we do not want to add overhead to `notify_newPayload` cause any delay in this method is direct delay in block synchronization: we can't even put the block to forkchoice without the EL returning.  This is not the case with FCU, by the time we call FCU all of the block synchronization is essentially done. We do go back to extract objects from orphaned blocks and we could add extra logic for blobs but
1. I'm hesitant to let the CL do this as it couples consensus and execution in deeper ways than we envisioned at the merge.
2. Clients currently have different implementations about this even for consensus objects: at prysm if we had a canonical block that gets orphaned later, we come back and grab attestations for example. But we do not do this for blocks that were never canonical. This is something that we need to fix and it's not trivial to do so given our design. I think doing this for blobs will add significant complexity.
3. Perhaps we can think about sending all blobs/hashes to the EL as initially <@206016661470314496> suggested, but not on newPayload but rather async during the dead part of the slot and we let the EL decide how and when to cache those transactions? This way there's better encapsulation of duties.

**protolambda** 19:19
Agreed. And I think reorged txs don’t have to be re-included instantly anyway, I think it’s fine to use the dead part of the slot to insert them, and it can be async @, and it can just use existing rpc methods to do so & be an optional part of the spec.


### 2022-12-12

**terencechain** 01:09
I have a feeling this convo will happen more than once. For tracking, I've captured the options and preference under this issue: https://github.com/ethereum/execution-apis/issues/333
Feel free to edit or add anything I missed!

**m.kalinin** 10:43
Once blobs are obtained by CL what would be the purpose to send them back to EL? Is this to re-use `engine_getBlobsBundle` in the block build process? Can we redesign it in a way that some blobs and corresponding commitments may not be supplied by EL and in this case CL falls back to its local database and picks those from the storage indexed by versioned hashes?

**inphi** 15:14
thank you. in option 2, are we expecting some EL to serve hashes with the full blob tx even after a reorg? Depending on how deep reorgs get, ELs may not want to keep blobs around.

**terencechain** 22:48
> Once blobs are obtained by CL what would be the purpose to send them back to EL? I
As a proposer or as a syncing node? I dont see any reason in both cases. CL can verify the blobs independently through aggregated proof, commitments and version hashes. The only reason to send them back to EL is maybe to notify them what's getting reorg'ed out in the event EL clients don't see all the blobs

> option 2, are we expecting some EL to serve hashes with the full blob tx even after a reorg? Depending on how deep reorgs get, ELs may not want to keep blobs around.
Agreed. That won't work if that's case


### 2022-12-13

**m.kalinin** 10:56
Option 4 would be CL filling the gaps of `engine_getBlobsBundle` response assuming that gaps occurred due to reorgs, therefore, CL has required data in its storage

**stefanbratanov** 12:50
Hi, got a question  about https://github.com/ethereum/consensus-specs/blob/dev/specs/eip4844/p2p-interface.md#blobssidecarsbyrange-v1 It says `Peers that are unable to reply to blobs sidecars requests within the MIN_EPOCHS_FOR_BLOBS_SIDECARS_REQUESTS epoch range SHOULD respond with error code 3: ResourceUnavailable.` So, on every request it should be checked that all sidecars within the `MIN_EPOCHS_FOR_BLOBS_SIDECARS_REQUESTS` range are available, regardless of what range is actually requested?

**timbeiko** 15:00
**4844 call in 30m**: https://github.com/ethereum/pm/issues/686

**bridge-bot** 15:10
<adietrichs> > <adietrichs>  Can’t make the call today, but have started to look into specific (simple) mempool dos protection recommendations. If I remember correctly, there was a desire to have those in the EIP once ready. (re @sharded_data_bot: <timbeiko> **4844 call in 30m**: https://github.com/ethereum/pm/issues/686)

**bridge-bot** 15:13
<gakonst> Can't make it either but bench is ready to run, EF devops is prepared as well, so we'll run tomorrow. Got everything set up and the goerli eth for it

**timbeiko** 15:31
thanks for the update, guys!


### 2022-12-14

**timbeiko** 02:41
Recording from today's call: https://youtu.be/MQGJgdWOTpI


### 2022-12-19

**bridge-bot** 17:27
<dannyryan> PR up to resolve the `is_data_available` outside-prune-window discussion
https://github.com/ethereum/consensus-specs/pull/3169

**bridge-bot** 17:28
<dannyryan> also `is_data_available` being in the state transition function wrecks this function being just `(pre_state, block) -> post_state`. I'd make a strong argument to move this into the fork-choice `on_block`. This should have little to no impact on client implementations 

https://github.com/ethereum/consensus-specs/issues/3170


### 2022-12-20

**bridge-bot** 14:24
<dannyryan> 4844 implementers call in 1 hour
https://github.com/ethereum/pm/issues/689

**bridge-bot** 15:30
<dannyryan> call now!

**bridge-bot** 15:31
<sauliusgr> Hmm, it asks passcode

**bridge-bot** 15:33
<adietrichs> > <adietrichs>  same for me (re @sauliusgr: Hmm, it asks passcode)

**kevaundray** 15:33
This works for me: https://ethereumfoundation.zoom.us/j/84746360696?pwd%3DV1BrS0xGTTZubTgvbGlrcTdJQzdqZz09&sa=D&source=calendar&usd=2&usg=AOvVaw1VLXOF1Nbnk2ds2CAKAe2_


### 2022-12-23

**_knarb** 09:15
hey, considering calldata costs abt 16 kB per byte, what is the approximate cost of a blob?

**protolambda** 12:19
calldata is 16 gas per non-zero byte

**protolambda** 12:19
blobdata is approx 1 datagas per byte

**protolambda** 12:22
In the EIP you find: `DATA_GAS_PER_BLOB = 2**17`, `FIELD_ELEMENTS_PER_BLOB = 4096 = 2**12`, `BLSFieldElement = approx 32 bytes = approx 2**5 bytes`

**_knarb** 12:38
would u say this is an accurate, albeit simple, table comparison between calldata vs blob? if not, what would u change / what are the inaccuracies?
[attachment: image.png]

**protolambda** 12:40
the gas types (evm gas used by calldata and data gas used by blobs) are completely different so that table doesn’t make much sense

**_knarb** 12:44
right. to double check, they have different gas types because blobs have a separate multidimensional fee market yes?


### 2022-12-27

**bridge-bot** 15:09
<asn_d6> learned about this paper today that could allow us to optimize poly_lincomb() if we ever wanted: https://github.com/zkcrypto/bls12_381/pull/84

i estimated poly_lincomb() currently takes less than 0.3 millisecond to run because 4096 is not that large, but let's be aware of this option

**bridge-bot** 15:16
<kevaundray> > <kevaundray>  How would this speed up poly_lincomb? (re @asn_d6: learned about this paper today that could allow us to optimize poly_lincomb() if we ever wanted: https://github.com/zkcrypto/bls12_381/pull/84

i estimated poly_lincomb() currently takes less than 0.3 millisecond to run because 4096 is not that large, but let's be aware of this option)

**bridge-bot** 15:19
<asn_d6> the paper shows an algo to do efficient dot products on the field

**bridge-bot** 15:20
<asn_d6> see https://github.com/zkcrypto/bls12_381/pull/84/files#diff-5761a0b5b725fcd1a29ee1e656cc6b8f1376dc5ec8065263760084cb7e095ed9R426

**bridge-bot** 15:20
<asn_d6> poly_lincomb is a bunch of dot products iirc

**bridge-bot** 15:31
<kevaundray> > <kevaundray>  Ah when I read it I interpreted it as how to do an efficient dot product “internally” ie on the limbs of the field element and not on the field element themselves.

This in turn for extension fields would speed up G2 operations since it uses field extensions (re @asn_d6: the paper shows an algo to do efficient dot products on the field)

**bridge-bot** 15:43
<asn_d6> i think u can use it to do proper dot product. eg here is an arkworks unittest: https://github.com/arkworks-rs/algebra/blob/master/test-templates/src/fields.rs#L20

**bridge-bot** 15:43
<asn_d6> still havent read the paper fwiw

**potuz** 16:37
Just in case this is the paper <https://eprint.iacr.org/2022/367>


### 2022-12-29

**roberto.bayardo** 19:32
Question about the 4844 spec regarding Hash value for blob transactions. For signing purposes, the spec specifies computing the hash as  keccak256(BLOB_TX_TYPE + sz.hash_tree_root(tx.**message**)), which makes sense since it excludes the signature values.

Now, I had assumed then that when computing the *signed* blob tx's hash, we might use instead keccak256(BLOB_TX_TYPE + ssz.hash_tree_root(tx)) to include the signature material. But, I guess from EIP-2718 it should perhaps be keccak256(BLOB_TX_TYPE + ssz.**serialize**(tx))  which is not quite the same.

Assuming the latter (EIP-2718) implementation is the correct way to go, I have a PR to clarify the spec here: https://github.com/ethereum/EIPs/pull/6238

**roberto.bayardo** 20:46
Second question (which I almost hate to suggest, but....):  for consistency sake, would it make sense to change the 4844 spec to use keccak256(BLOB_TX_TYPE + sz.**serialize**(tx.message)) for the tx_hash for signing? Doesn't seem there's a need to use a hash-tree root for this purpose.  cc: <@203220829473996800>

[Edit:] There is some discussion on this in the PR here: https://github.com/ethereum/EIPs/pull/6241


### 2022-12-30

**sky.cactus** 04:46
I don't believe that 2718 defines what transaction hashes look like?

**sky.cactus** 04:47
Though, I believe that historically transaction hashes have always been the hash of the bytes in the transaction trie.

**sky.cactus** 04:48
I think your proposal is reasonable otherwise though, assuming `BLOB_TX_TYPE + ssz.serialize(tx)` is what ends up in the transaction trie in a block.  It just isn't a requirement of EIP-2718.

**roberto.bayardo** 05:35
Right, I guess it's more implied than specified within the section around computing the transaction root in the block header.


### 2023-01-01

**roberto.bayardo** 22:23
I opened an issue in the EIP repo where we can discuss this further. We can also discuss this at the upcoming client dev meeting.  https://github.com/ethereum/EIPs/issues/6245


### 2023-01-02

**timbeiko** 22:36
Thanks, Roberto! Added it to the agenda for tomorrow's 4844 call - we're back on the Tuesday 15:30 UTC train 🚂 

https://github.com/ethereum/pm/issues/701


### 2023-01-03

**bridge-bot** 12:48
<gakonst> Should we give the big block bundles another pass?

**inphi** 16:26
Forgot to mention during the call; I'm OOO today and will be back next Tuesday.


### 2023-01-09

**jimmygchen** 11:41
Hi! I've created a PR to add a new `getBlobsSidecar` Beacon API endpoint. So far we've been using the p2p Req-Res interface in testing. This endpoint will allow users to retrieve blob sidecars from their local CL nodes. Feedback appreciated! 🙏 
https://github.com/ethereum/beacon-APIs/pull/286

**protolambda** 12:31
The prysm 4844 fork already has an API endpoint for that, you may want to compare/unify it

**jimmygchen** 12:34
Thanks <@203220829473996800>! there's now one on the lighthouse eip4844 branch as well, I'll take a look at the prysm implementation.

**jimmygchen** 12:47
I'm not able to find this in the beacon api paths, can someone please point me to what the endpoint path is, or whether I'm looking at the right fork / branch? 
https://github.com/prysmaticlabs/prysm/blob/eip4844/beacon-chain/rpc/apimiddleware/endpoint_factory.go#L17-L79

**protolambda** 12:50
It should be `/eth/v1/blobs/sidecar/{block_id}` and was introduced here: https://github.com/Inphi/prysm/pull/21 and with fixes here: https://github.com/Inphi/prysm/pull/26

**protolambda** 12:51
Looks like it's missing from the Prysm fork indeed, I wonder what happened to it. cc <@363800010518822915> do you know what happened to the blobs sidecar endpoint in Prysm?

**jimmygchen** 13:39
EIP-4844 Blobs sidecar API endpoint (reb...

**terencechain** 14:33
Must have lost it since we switched the branch. I'll add it back today

**timbeiko** 18:12
4844 Call Tomorrow 15:30 😄 
Agenda here: https://github.com/ethereum/pm/issues/707


### 2023-01-10

**timbeiko** 14:45
**4844 call in 45 minutes**
Agenda: https://github.com/ethereum/pm/issues/707
Zoom: https://ethereumfoundation.zoom.us/j/88332629239?pwd=YmNpVVpaVy93RXhOTS9DYmNtWGtLdz09

**bridge-bot** 14:58
<gakonst> > <gakonst>  Ramping back up on our side, should have some time for the big blocks test this week. Thx for the patience^^ (re @sharded_data_bot: <timbeiko> **4844 call in 45 minutes**
Agenda: https://github.com/ethereum/pm/issues/707
Zoom: https://ethereumfoundation.zoom.us/j/88332629239?pwd=YmNpVVpaVy93RXhOTS9DYmNtWGtLdz09)

**wreynoir** 16:34
Random question: Is there a good explanation as to how ETH can still be deflationary after scalability upgrades like protodanksharding? Wouldn't those upgrades reduce gas fees, and thus reduce the amount of ETH being burnt?

**wreynoir** 16:35
Possibly institutional users sticking with Ethereum for their large transactions while smaller, retail users switch to L2s?

**wreynoir** 16:37
Maybe not the best place to ask, but searched online and couldn't find it

**jessepollak** 20:14
<@837839088589471814> our expectation is that L2 growth will be additive to L1 growth rather than subtractive. in addition, L2s with protodanksharding will still generate fee revenue for ETH, it will just be priced more appropriately for the service the network is providing.

**wreynoir** 22:39
Gotcha, makes sense. Any resources you recommend to learn more about it? I am writing a blog about it atm, and want to publish the best/correct info if I can

**jessepollak** 22:59
l2-l1-usage


### 2023-01-11

**ralexstokes** 17:45
anyone thought about using sha256 instead of keccak for the tx hash computation in 4844?

**ralexstokes** 17:46
(the context here is the development arc where we decide to "SSZ-ify" everything and as written 4844 assumes this future w/ the transaction structure; in this world view, we want to reduce usage of keccak256 in favor of sha256)

**timbeiko** 20:57
Recording of the 4844 call yesterday: https://youtu.be/FnKOHR92dXU

**bridge-bot** 20:57
<protolambda> I think sha256 for tx-hashes introduces more techdebt than good, due to the way the tx-type is not part of the hash *output (like versioned hashes), and so to verify a transaction preimage you would then have to try different hash functions to verify contents behind a hash.


### 2023-01-17

**timbeiko** 14:36
4844 call in ~1h: https://github.com/ethereum/pm/issues/709

Zoom: https://ethereumfoundation.zoom.us/j/88332629239?pwd=YmNpVVpaVy93RXhOTS9DYmNtWGtLdz09

**timbeiko** 22:51
Recording: https://youtu.be/zDjF3AGypbM

**bridge-bot** 23:07
<dankrad> > <dankrad>  All of this is speculation at this point. Ultimately, it depends on whether long-term demand is inelastic or elastic. I think it's elastic, as the use cases that are enabled will pay less per transaction, but much more in total fees (re @sharded_data_bot: <wreynoir> Random question: Is there a good explanation as to how ETH can still be deflationary after scalability upgrades like protodanksharding? Wouldn't those upgrades reduce gas fees, and thus reduce the amount of ETH being burnt?)


### 2023-01-18

**jessepollak** 01:29
<@837839088589471814>


### 2023-01-19

**cheeky_gorilla** 09:41
Does the new data pricing mechanism for 4844 include priority fees? I understand that "data gas" is burned, but do blobs have priority fees that go to validators? If yes, will those priority fees get transferred to the execution layer to be paid out?

In the EIP I see "max_priority_fee_per_gas" within "BlobTransaction", but couldnt find additional info: https://eips.ethereum.org/EIPS/eip-4844#new-transaction-type

Asking because there's a question about this on Reddit!

**protolambda** 11:52
EIP-4844 does not add priority fees, because the transactions already have them, although the priority fee is expressed in terms  of ETH / gas and not ETH / data-gas. The same priority fee can be used to tip when publishing transactions with blobs.

**cheeky_gorilla** 12:16
Thanks Proto, so very high level, rollup sequencers will submit a transaction to a mainnet execution client as normal (with priority fees), but that transaction will also contain all the blob data which will be stored by consensus clients. Did I get that right?

**protolambda** 12:23
Yes


### 2023-01-20

**trent_vanepps** 19:25
https://twitter.com/alexmillertech/status/1616516433680207906?s=20&t=UMkIDaJswZYT278BYu6FDw


### 2023-01-24

**Deleted User** 22:27
to clarify my understanding: a 150k normal gas transaction without a blob is obviously less resource-intensive on the block builder than a 150k normal gas transaction that also has blob data gas, so is the expectation that the blob transaction would have a higher priority fee on the 150k normal gas to compensate for the presence of data gas?


### 2023-01-25

**jessepollak** 07:08
Alongside the regular gas that the transaction pays, with 4844 there is a new "data gas" that is a separate market and paid per byte. So the submitter would pay both.

**Deleted User** 07:09
yeah but that's burned, i'm wondering about the mechanism for tipping the block builder when there's no `max_priority_fee_per_data_gas`. But rereading stuff Im pretty sure the answer to my question is yes

**bridge-bot** 13:37
<dankrad> tips are purely a negotiation between the sender and the builder. So the tx sender should choose whatever value they think will make the builder include their transaction. Rationally, this is the marginal amount by which the probability of the block being orphaned increased. So yes, we should expect the tip to be a bit higher because larger blocks have a higher probability of being orphaned

**Deleted User** 22:18
right, im just too much of a purist feeling icky at the idea of a tip "meant" for normal gas being used to also cover data gas related expenses. even if functionally it's ultimately exactly the same (wen full multidimensional eip1559)


### 2023-01-26

**roberto.bayardo** 12:19
I wonder if tip should have just been an absolute value of $ETH independent of gas/datagas/base fee ... but that might be too burdensome on clients to then have to figure out an appropriate value based on network congestion, tx gas/datagas usage, etc.


### 2023-01-27

**lightclient** 07:33
Hi I opened a couple PRs to 4844:

**lightclient** 07:33
https://github.com/ethereum/EIPs/pull/6385

**lightclient** 07:33
https://github.com/ethereum/EIPs/pull/6386


### 2023-01-28

**__flcl** 16:52
Not sure if we need to handle blob txs specially it terms of contract creation. It's just an unnecessary additional rule to check


### 2023-01-29

**lightclient** 01:52
i think
1) we should move away from the create transaction where possible (not AA friendly)
2) does not require special handling, it’s simply a serialization rule (e.g. the address must always be present, so the tx always has a target)
3) avoids the union type which isn’t widely supported yet and tends to complicate things from HTRs to zk circuits


### 2023-01-31

**timbeiko** 01:11
Friendly reminder that after a week off, our weekly 4844 call is back tomorrow 15:30 UTC 😄 

Agenda: https://github.com/ethereum/pm/issues/716

**bridge-bot** 01:28
<gakonst> QQ, given no proof of custody-like game, is there something in the 4844 EIP which demands that nodes actually store and don’t immediately prune blobs?

**bridge-bot** 01:59
<gakonst> Also recall Peter may have mentioned a new txpool w/ an on-disk impl for storing blob txs, was there a doc for that?

**timbeiko** 15:32
Yes: https://gist.github.com/karalabe/e1c4e4c2a226926498cc9816d383cecb

**realbigsean** 17:00
The only thing would be you may have peering issues if you do this. In lighthouse for example we will ban peers that aren't able to serve blobs over rpc in during data availability period

**winnsterx** 19:29
Was today's Implementers’ Call recorded?

**timbeiko** 19:42
Yep - recording here: https://youtu.be/O1LLyKIMHUM


### 2023-02-01

**bridge-bot** 14:53
<asn_d6> <@555483069038198827> here is an attempt at `compute_kzg_proof()` inside the domain: https://github.com/asn-d6/consensus-specs/commit/66559e3d37f71193e4a11f570f7aa270c31ac8fd

it's a faithful implementation of the blog post (https://dankradfeist.de/ethereum/2021/06/18/pcs-multiproofs.html) and it looks ... heavy.

not sure how to play this. there might be some python tricks we can pull to make it simpler, and maybe the formula can be simplified slightly but i dont have hopes for ultra simplicity.

(patch does not conform to consensus-specs linter atm)

**bridge-bot** 14:54
<dankrad> You don't need to compute A'. A'(x) = 4096 x**4095

**bridge-bot** 14:54
<dankrad> and in practice you evaluate it at roots of unity of degree 4096 where x**4095 == x**-1

**bridge-bot** 14:55
<dankrad> so that should simplify your code a lot

**bridge-bot** 15:03
<asn_d6> ah right just saw the section below in the blog post :)

**bridge-bot** 15:17
<asn_d6> aight here it is with the simplification: https://github.com/asn-d6/consensus-specs/commit/cdfe64ec93aa4aa2f65e346f23eff8b6e5cec8ec

**bridge-bot** 15:18
<asn_d6> could also remove the `if omega_i == z:` clause because `f_m == 0` but it doesn't change much.

**bridge-bot** 15:19
<dankrad> yup

**bridge-bot** 15:20
<asn_d6> so I guess i should proceed with fixing this up in a proper PR and merging it to the spec

**bridge-bot** 15:21
<dankrad> strange that it looks longer than the C code...

**bridge-bot** 15:21
<asn_d6> lol

**bridge-bot** 15:22
<asn_d6> not totally sure that C code is correct fwiw. i tried adding a unittest the other day and it failed. will try again tomorrow.

**bridge-bot** 15:22
<dankrad> right. Maybe it wasn't tested

**bridge-bot** 15:22
<asn_d6> but it might be that C code is more succinct either way

**bridge-bot** 18:41
<asn_d6> <@555483069038198827> @xrchz ok fixed: https://github.com/ethereum/c-kzg-4844/pull/111

**bridge-bot** 18:42
<asn_d6> that was fun to track down

**bridge-bot** 18:43
<asn_d6> also further simplified the specs patch: https://github.com/asn-d6/consensus-specs/commit/0a675bc1a5d70b32c57f09b8d300eb25f8ef6b5c

will document, beautify and turn it into a PR this week

**bridge-bot** 18:57
<asn_d6> <@555483069038198827> i'm wondering what's the right way to explain the `get_quotient_at_z()` function. it's not really a standard thing. would it be weird to link to your blog post from within the spec?

**bridge-bot** 18:58
<asn_d6> i mean i can document the computation that it does better; but documenting where the equation comes from needs a "hackmd"

**bridge-bot** 18:58
<dankrad> We link to hackmd's in the spec, so maybe yes

**bridge-bot** 18:58
<asn_d6> ok

**bridge-bot** 18:59
<asn_d6> in that case, it might be a good idea to update your blog post to include the final final equation

**bridge-bot** 18:59
<asn_d6> to map directly to the spec

**bridge-bot** 19:00
<asn_d6> that is, plugging the root of unity A' inside the equation, and simplifying it further a bit (canceling out the `d`s etc.)

**bridge-bot** 19:00
<dankrad> I mean you can do that in your head

**bridge-bot** 19:00
<asn_d6> or we can make a hackmd-ish thing just for this occasion

**bridge-bot** 19:00
<dankrad> I think it's close enough

**bridge-bot** 19:01
<asn_d6> my intention would be to help the auditor/reader as much as possible

**bridge-bot** 19:01
<asn_d6> anyway will think more about it


### 2023-02-02

**winnsterx** 00:00
Can a blob be shared by multiple rollups after EIP-4844?

**bridge-bot** 00:02
<asn_d6> nothing stops rollups from doing so

**bridge-bot** 00:03
<asn_d6> (altho it will likely increase complexity on their side)

**winnsterx** 00:21
Does a blob always have a fixed size of ~0.13MB even if the tx data doesnt actually fill up whole blob?

**bridge-bot** 00:30
<dankrad> yes

**m.kalinin** 15:24
Follow up question on the crypto libraries audit in the context of block/block decoupling. Do I understand correctly that `verify_aggregate_kzg_proof` verifying a single blob would be slower than `verify_single_kzg_proof`?

**bridge-bot** 15:24
<asn_d6> very slightly slower tbh

**bridge-bot** 15:25
<asn_d6> the pairing is the expensive part

**bridge-bot** 15:26
<dankrad> yes. There is also the possibility that we just commit to the change (single blob verification) independently from block/blob decoupling (the so called "block/blob decoupling decoupling") to get remove this decision from the critical path

**m.kalinin** 15:26
What if we would put both functions for the audit? They both might have an utility in the future

**m.kalinin** 15:29
I don't know the math and potential optimisation paths behind these two function in detail. But they may have common parts so the cost of the audit won't be significantly different

**bridge-bot** 15:30
<dankrad> as I said I would rather just switch to individual blob verification in all cases than maintaining two version of this function

**m.kalinin** 15:31
I agree especially if using an aggregate version results in a slight improvement

**roberto.bayardo** 16:12
Regarding today's ACDE discussion around the proposal for sending each blob individually instead of coupling all with the block:

    - Advantages include: supports processing the blobs in parallel, allows for bandwidth-reducing optimizations (similar to attestation propagation), and should be more future compatible with ideas like erasure-coding blobs for network dissemination.  We should have more data around the networking benefits in a week or so, though Jacek mentioned ~30% savings in bandwidth was seen from the attestation optimizations allowed by separation.

    - Disadvantages are the impact on the crypto APIs which need to be frozen soon for audit, though parallel discussion in the C-KZG telegram channel suggests we could just commit now to sending individual proofs for blobs as that would work with whatever proposal (with slight additional overhead should we stick with coupling).

Another disadvantage which wasn't explicitly acknowledged in today's call was the additional implementation complexity which could push out our readiness date. (Note that we settled on a coupled design previously because it was simpler).  I understand we do want to eventually end up propagating blobs independently & separately, but what are the consequences of deciding to do this post-Cancun, e.g. when we decide to increase the blob sizes? Migrations are always painful but would a migration from coupled to non-coupled be particularly so?  If so I can understand the desire to adopt uncoupled blobs now, but I'm having trouble gauging the migration challenges vs the complexity of implementing the change now.

My impression is coupling (small) blobs with the block for Cancun remains a good approach of incrementally getting us to the desired end state, but interested in hearing what more experienced client devs think.

**roberto.bayardo** 16:19
---------
Regarding the migration of all txs (not just blob txs) to SSZ in the block:

Though these proposals also add a good deal of additional complexity to plans for 4844, it does feel like we should be biting that bullet now. Otherwise, the new blob tx type 4844 introduces might just be creating additional legacy complications for the eventual migration. The current 4844 spec where we only encode blob txs as ssz doesn't seem buy us much in terms of incrementally getting us to the desired end state.

**roberto.bayardo** 16:34
The proposals for migrating fully to SSZ also neatly resolve the question around blob-txs with 0 blobs (Vitalik's proposal introduces a new tx type specifically for 0 blobs, Etan's proposal has blobs as an optional field in a unified tx type).

**timbeiko** 23:16
Assuming it's not too hard to decouple the blocks & blobs "later", I also think it's probably right to keep them coupled now and potentially get the SSZ transition done


### 2023-02-03

**jimmygchen** 05:09
Just to add to that, I think there might be a bit more changes on the builder/relayer side if the decision changes after it goes live, as it will likely impact the builder flow (e.g. if blobs are decoupled and required to be signed, I'm guessing `getBlindedBlock` response may have to include blobs so validator can sign?). Probably not a concern and I could be wrong but thought it's worth bringing up

**m.kalinin** 08:20
Validator could sign off on blobs after receiving a block with blobs from a relayer. If we want relayers to be capable of disseminating blobs then validator can sign off on them in advance by receiving blob root/roots via new `getBlindBlockAndBlobs` method

**m.kalinin** 08:22
It might be the case that engineering complexity of decoupling isn't too high to leave it as a technical debt. If decoupled dissemination proves to be efficient enough to take the complexity we might better to it from the beginning as any debt may result in implicit dependencies that are complex to overcome in later upgrades

**bridge-bot** 13:34
<asn_d6> <@555483069038198827> @kevaundray Here is a specs PR that makes `compute_kzg_proof()` work within the domain: https://github.com/ethereum/consensus-specs/pull/3243

Review would be appreciated :)

**bridge-bot** 14:09
<asn_d6> <@555483069038198827> wrt your crypto decoupling PR #3236: when would we use `verify_blob_kzg_proof_multi()`?

like we would use `verify_blob_kzg_proof()` when we receive a sidecar with a single blob which will happen all the time.

but when would we have multiple blobs at once so that we can use the multi() verification? during... sync? or opportunistically if we get two blobs at the same time? or what?

**jimmygchen** 14:58
Thanks <@425572898787426305>  - if I'm not mistaken we’re talking about similar things (I think*). The earlier proposal (https://hackmd.io/a8eyJ505Q62gXMbYr0v7_w?view#Block-Proposal---Builder-flow)  was to have the relayer return the blobs as part of the `submitBlindedBlock` response (revealed payload + blobs), so that beacon node can broadcast the signed block and blobs (also done by relayer). but now if blobs need to be signed then validator will need the blobs in advance via the new `getBlindBlockAndBlobs` method like you suggested. I guess we could consider having validator sign off the blobs in advance regardless of whether blocks and blobs are decoupled, so there's less additional changes on the relayer / builder side if the decision is to decouple the blobs later? do you see any downside to this? Is there any concerns with revealing the blobs in advance?

**bridge-bot** 16:03
<dankrad> > <dankrad>  The strategy would be to batch them — so you can just verify them once every 500 ms for example (re @asn_d6: <@555483069038198827> wrt your crypto decoupling PR #3236: when would we use verify_blob_kzg_proof_multi()?

like we would use verify_blob_kzg_proof() when we receive a sidecar with a single blob which will happen all the time.

but when would we have multiple blobs at once so that we can use the multi() verification? during... sync? or opportunistically if we get two blobs at the same time? or what?)


### 2023-02-04

**m.kalinin** 11:16
I am wondering about potential side effects of revealing information in blobs to proposer before it signs off on it. Blobs are parts of transaction data and revealing them in advance might not be desired in some cases


### 2023-02-06

**Deleted User** 12:24
Will higher data availability allow for storing files on-chain?


### 2023-02-07

**ralexstokes** 03:37
<@466006586477772831> <@425572898787426305> 

i think we add a notion of “blinded blob” — the proposer can sign the same root and the relay just provides this root, rather than the entire blob(a)

**ralexstokes** 03:38
the exact details will depend on what the final data structures look like

**ralexstokes** 03:40
you can store files on chain now, it is just expensive; more data availability allows for cheaper data on-chain (so bigger files for same cost) although the 4844 etc data has different availability guarantees (and the rest of the chain for that matter with EIP-4444)

**timbeiko** 14:56
**4844 Implementers' Call in ~35m (15:30 UTC)**
Agenda: https://github.com/ethereum/pm/issues/718
Zoom: https://ethereumfoundation.zoom.us/j/88332629239?pwd=YmNpVVpaVy93RXhOTS9DYmNtWGtLdz09


### 2023-02-08

**bridge-bot** 13:00
<asn_d6> @inphi fwiw, your comment about mempool and aggregated proof yesterday was accurate. however, it seems like there is momentum to switch the mempool to accept only a single blob per transaction in which case the aggregated proof technique is moot as well. seems like that momentum started by Peter's mempool session in Austria.

**bridge-bot** 14:14
<inphi> 1 blob per transaction will increase the global verification cost. The data gas used per block will most likely saturate the target once users start using blob transactions. So why aren't we trying to allow for amortized blob verification by allowing multiple blobs?

The only benefit in doing this is the murky decoupled blobs assumption that the smaller blob transactions propagate better. But since we're only announcing these blob transactions, this won't matter.

**bridge-bot** 14:16
<inphi> This problem only worsens if we later decide to increase the data gas limit.

**bridge-bot** 14:18
<asn_d6> people said in the call yesterday that multi-blob txes will get in through private mempools

**bridge-bot** 14:18
<asn_d6> i'm not sure if this is supposed to be a permanent solution

**bridge-bot** 14:18
<asn_d6> and i dont pretend to understand peter's anti-DoS mempool design

**bridge-bot** 14:19
<asn_d6> (i'm also not sure where to find a document about it)

**bridge-bot** 14:26
<inphi> doesn't seem sustainable to rely on private mempools. What's even the point of having an anti-DoS mempool if only private mempools will be used for blob transactions

**bridge-bot** 14:26
<inphi> > <inphi>  https://gist.github.com/karalabe/e1c4e4c2a226926498cc9816d383cecb (re @asn_d6: (i'm also not sure where to find a document about it))

**bridge-bot** 14:27
<asn_d6> seems like it's @dankrad's suggestion "Restricting at transaction pool level however seems like a very good idea and I would actually suggest allowing only blob transactions with exactly 1 blob in the mempool"

**bridge-bot** 14:30
<asn_d6> i dont have a strong opinion on this matter

**bridge-bot** 14:31
<asn_d6> but it seems like the current trajectory of "no aggregate proof. only individual proofs", locks us into the "1 blob per transaction" design. 

because if in the future we want to increase the blobs per tx in the mempool, we will also have to change the tx format to include aggregate proofs (assuming we want the fastest verification possible).

**bridge-bot** 15:15
<inphi> Yeah.
I suppose we can always add the proofs in the future as needed. The aggregate proofs aren't part of consensus so it'll be a clean upgrade.
But I'd rather not create unnecessary disincentives for even private mempools to accept blob txs

**winnsterx** 19:43
is there a recording yet?

**bridge-bot** 20:47
<dankrad> > <dankrad>  I just don't see that because the overhead of verifying individual proofs is very small. it's only 100s of us per blob. So why exactly would we need aggregate proofs? (re @asn_d6: but it seems like the current trajectory of "no aggregate proof. only individual proofs", locks us into the "1 blob per transaction" design. 

because if in the future we want to increase the blobs per tx in the mempool, we will also have to change the tx format to include aggregate proofs (assuming we want the fastest verification possible).)

**bridge-bot** 20:49
<dankrad> But I still believe that the mempool should only include 1 blob transactions. The reason is that I can't see any way of making the mempool DOS resistant otherwise, because you could cancel and n-blob transaction with a 1-blob transaction

**timbeiko** 21:01
I pinged <@206016661470314496> about this yesterday and he didn't seem to think we should actually ban >1 blob txns from the mempool. His view was that the blob transactions are still relatively small, and you can create larger non-blob transactions today which the mempool must deal with. That said, this might stop holding in a world of much larger blobs (although we can cross that bridge when we get there).

**timbeiko** 21:01
will get it uploaded now 👍

**timbeiko** 21:03
There you go 🙂 https://youtu.be/vQGk9FDs_CM

**bridge-bot** 21:16
<asn_d6> > <asn_d6>  i think it's closer to something between 1ms and 2ms per blob for a modern laptop according to these benches: https://gist.github.com/jtraglia/735a921d18fb64f3eb2c77eefd7c1ee0 (re @dankrad: I just don't see that because the overhead of verifying individual proofs is very small. it's only 100s of us per blob. So why exactly would we need aggregate proofs?)

**bridge-bot** 21:17
<asn_d6> and those benches work on `verify_kzg_proof` which doesn't do the barycentric or the FS as the new `verify_blob_kzg_proof()` does

**bridge-bot** 21:18
<asn_d6> justin's laptop (new mac Arm) does it in 1ms, and my laptop (i7 linux) does it in 1.7ms

**bridge-bot** 21:18
<asn_d6> this probably doesn't change your argument

**bridge-bot** 21:18
<asn_d6> but i'm just saying

**bridge-bot** 21:18
<dankrad> > <dankrad>  wait I thought the current mempool already has a 128 kB limit (re @sharded_data_bot: <timbeiko> I pinged <@206016661470314496> about this yesterday and he didn't seem to think we should actually ban >1 blob txns from the mempool. His view was that the blob transactions are still relatively small, and you can create larger non-blob transactions today which the mempool must deal with. That said, this might stop holding in a world of much larger blobs (although we can cross that bridge when we get there).)

**bridge-bot** 21:18
<dankrad> > <dankrad>  I don't understand how this would be true, so would be good to understand in detail where that time is spent (re @asn_d6: justin's laptop (new mac Arm) does it in 1ms, and my laptop (i7 linux) does it in 1.7ms)

**bridge-bot** 21:19
<asn_d6> 0.6-0.7ms is just the pairing

**bridge-bot** 21:19
<asn_d6> there might be some FFI cost because it's benching the golang bindings

**bridge-bot** 21:19
<asn_d6> and golang is notoriously bad at this

**bridge-bot** 21:19
<asn_d6> the rest i'm not sure where.

**bridge-bot** 21:25
<dankrad> but you don't need one pairing per blob

**bridge-bot** 21:25
<dankrad> you can aggregate them

**bridge-bot** 21:25
<dankrad> where in those benchmarks is the new version with one proof per blob?

**bridge-bot** 21:26
<asn_d6> > <asn_d6>  agreed. i'm now writing the C code to benchmark that. (re @dankrad: you can aggregate them)

**bridge-bot** 21:27
<asn_d6> > <asn_d6>  those benchmarks only benchmark the current code. not the new version.

but from the `VerifyKZGProof` line which benchmarks `verify_kzg_proof()` you can get info about the non-amortized performance of verifying a KZG proof (re @dankrad: where in those benchmarks is the new version with one proof per blob?)

**bridge-bot** 21:30
<timbeiko> > <timbeiko>  I believe this is to broadcast, but not accept a transaction? (re @dankrad: wait I thought the current mempool already has a 128 kB limit)

**bridge-bot** 23:52
<asn_d6> <@555483069038198827> I implemented your PR in C here: https://github.com/ethereum/c-kzg-4844/pull/123

The benchmark results are not that nice. I added some remarks here: https://github.com/ethereum/c-kzg-4844/pull/123#issuecomment-1423384889
I will also ask Justin to run the benchmarks since they are generally 2x times faster on his laptop...

**bridge-bot** 23:57
<asn_d6> at some point we will need to do some flame graph analysis. c-kzg is not that optimized in general, and we need to start weeding out the low hanging fruits.


### 2023-02-10

**roberto.bayardo** 14:56
Mempools could require >= datagas from the new tx for replacement/cancelation, preventing canceling an n-blob tx with a 1 or 0 blob tx.  I also like the idea of only 1 pending blob tx per account. I think those two conditions resolve the DoS concerns and they are easy to implement.

**roberto.bayardo** 14:57
Another improvement would be for Eth/68 to announce the # of blobs instead of (or in addition to) the tx type. (Some discussion on this latter point here: https://ethereum-magicians.org/t/eip-4844-shard-blob-transactions/8430/28)

**bridge-bot** 18:22
<timbeiko> > <timbeiko>  > Mempools could require >= datagas from the new tx for replacement/cancelation

That seems like the easiest rule to apply, no? along with a high price bump (re @sharded_data_bot: <Roberto Bayardo> Mempools could require >= datagas from the new tx for replacement/cancelation, preventing canceling an n-blob tx with a 1 or 0 blob tx.  I also like the idea of only 1 pending blob tx per account. I think those two conditions resolve the DoS concerns and they are easy to implement.)

**roberto.bayardo** 23:42
Put some of these points here: https://ethereum-magicians.org/t/eip-4844-shard-blob-transactions/8430/29


### 2023-02-13

**bridge-bot** 14:28
<asn_d6> @dankrad @kevaundray @jtraglia I wonder what's the best way to do the decoupled challenge computation. In #3236, we are currently (https://github.com/ethereum/consensus-specs/pull/3236/files) doing explicit challenge computation both in compute_challenge() and ad-hoc in verify_kzg_proof_multi().

that's actually a non-trivial amount of code that needs to be duped in c-kzg: https://github.com/ethereum/c-kzg-4844/blob/7cb53389509f8c4616d7875fec22734896b83646/src/c_kzg_4844.c#L699

i think at the very least we can avoid the double hashing at the end. we should be able to use hash_to_bls_field() without a previous hash() since they are two separate protocols with their own domain string.

I suspect that it will be hard to unify those two computations because they take different arguments and are used in different places. maybe we can simplify further?

**bridge-bot** 15:24
<asn_d6> alternatively, can't we access an rng from within the spec and just generate a random private-randomness `r`. since this doesn't need to be a fiat-shamir value.

**bridge-bot** 15:26
<kevaundray> > <kevaundray>  It's batching which is "public aggregation" so you can sample random numbers (not sure how to do this in the spec) (re @asn_d6: @dankrad @kevaundray @jtraglia I wonder what's the best way to do the decoupled challenge computation. In #3236, we are currently doing explicit challenge computation both in compute_challenge() and ad-hoc in verify_kzg_proof_multi().

that's actually a non-trivial amount of code that needs to be duped in c-kzg: https://github.com/ethereum/c-kzg-4844/blob/7cb53389509f8c4616d7875fec22734896b83646/src/c_kzg_4844.c#L699

i think at the very least we can avoid the double hashing at the end. we should be able to use hash_to_bls_field() without a previous hash() since they are two separate protocols with their own domain string.

I suspect that it will be hard to unify those two computations because they take different arguments and are used in different places. maybe we can simplify further?)

**bridge-bot** 15:26
<asn_d6> right

**bridge-bot** 15:27
<asn_d6> import rand 🤡

**bridge-bot** 15:27
<kevaundray> Yeah ``randrange(`modulus`)`` probably would be the way forward here

**bridge-bot** 15:28
<asn_d6> yeah i've never seen this done anywhere on the spec... new frontier.

**bridge-bot** 15:28
<asn_d6> @hwwang @dannyryan @dankrad maybe you guys know?

**bridge-bot** 16:11
<ralexstokes> i feel like a "nondeterministic spec" would break our spec test generation

**bridge-bot** 16:12
<ralexstokes> i guess for this use case all of the data would be provided and the only "random" part would be during the test gen itself?

**bridge-bot** 16:18
<asn_d6> > <asn_d6>  yes that wouldn't surprise me. that said, the simplification is non-trivial so we might want to think of how to achieve this. (re @ralexstokes: i feel like a "nondeterministic spec" would break our spec test generation)

**bridge-bot** 16:19
<asn_d6> > <asn_d6>  hmm not sure what you mean. the spec function `verify_blob_kzg_proof_multi()` would need to sample a random value and use that internally. the inputs to the function would indeed be provided. (re @ralexstokes: i guess for this use case all of the data would be provided and the only "random" part would be during the test gen itself?)

**bridge-bot** 16:27
<dankrad> I'm not sure what cryptographers say about this? When I coded it up I thought the best practice is to turn it into a deterministic protocol by computing the challenge in a Fiat-Shamir like way. Using real randomness assumes you have a good source of randomness... which should almost always be the case...

**bridge-bot** 16:33
<ralexstokes> > <ralexstokes>  i don't grok all the details but i think in practice the change would be: instead of the test generation being deterministic for a given spec version, the test generation would now change per run for a given spec version -- this isn't the end of the world but does make some of the operations around it a bit more cumbersome (e.g. we would want to also provide the seed to the python tooling and be able to load it to remove the non-determinstic aspect) (re @asn_d6: hmm not sure what you mean. the spec function verify_blob_kzg_proof_multi() would need to sample a random value and use that internally. the inputs to the function would indeed be provided.)

**bridge-bot** 16:37
<dannyryan> is this an optimization? If so, I wouldn't spec `rand` into the spec but leave it as an implementation note

**bridge-bot** 16:41
<dankrad> basically one of the protocols needs a random value to verify something. It's not something that the prover has to respond to, all the computation is local to the verifier. So there are two options:
1. Compute the challenge deterministically by hashing all the input values. This is safe but means hashing some data that we don't really need to
2. Get a random challenge

**bridge-bot** 16:55
<asn_d6> right. so we mainly want this not because of performance but because it allows us to remove a bunch of code

**bridge-bot** 16:56
<asn_d6> however, now that i think more about it, introducing a multi-platform RNG into c-kzg is gonna be a PITA on its own...

**bridge-bot** 16:57
<asn_d6> we could alternatively have the caller of `verify_blob_kzg_proof_multi()` provide the random value themselves but that's a potential foot gun for client devs...

**bridge-bot** 17:45
<kevaundray> > <kevaundray>  Yeah, I think the cloest thing in the spec that we could mimic is "seed". I saw it in a function called `shuffle` (re @ralexstokes: i guess for this use case all of the data would be provided and the only "random" part would be during the test gen itself?)

**bridge-bot** 17:47
<dannyryan> seed is determistic as a function of blocks

**bridge-bot** 17:47
<kevaundray> > <kevaundray>  The last implementation I saw in the wild just pulled in randomness from the OS, I think there was also a proof/folklore where the random integer can be 128 bits instead of 256 bits (re @dankrad: I'm not sure what cryptographers say about this? When I coded it up I thought the best practice is to turn it into a deterministic protocol by computing the challenge in a Fiat-Shamir like way. Using real randomness assumes you have a good source of randomness... which should almost always be the case...)

**bridge-bot** 17:47
<dannyryan> so a bit different

**bridge-bot** 17:48
<kevaundray> > <kevaundray>  Ahh, I thought the testing framework passed in a random seed (re @dannyryan: so a bit different)

**bridge-bot** 17:49
<kevaundray> > <kevaundray>  I thought it is an optimisation because you can verify all of the proofs individually, but instead you are batching them together (re @asn_d6: right. so we mainly want this not because of performance but because it allows us to remove a bunch of code)

**bridge-bot** 17:50
<dannyryan> > <dannyryan>  ah, to test that function in isolation in a unit test, it might do that. but that function is not directly tested for cross-client vectors. only as a dependency in more full, determeinistic block tests (re @kevaundray: Ahh, I thought the testing framework passed in a random seed)

**bridge-bot** 17:51
<kevaundray> > <kevaundray>  My understanding is that its something like:

Prover says:

- a + b = 0
- c + d = 0

The verifier can then choose to check both of these equations individually, but instead they say, iff those two equations are correct, then the following is also correct:

- (a+b) + random * (c+d) = 0

And I'll do one check (re @asn_d6: right. so we mainly want this not because of performance but because it allows us to remove a bunch of code)

**bridge-bot** 17:55
<dankrad> > <dankrad>  ah yes this is probably true (re @kevaundray: The last implementation I saw in the wild just pulled in randomness from the OS, I think there was also a proof/folklore where the random integer can be 128 bits instead of 256 bits)

**bridge-bot** 17:56
<dankrad> doesn't help much in this case though

**bridge-bot** 17:56
<dankrad> > <dankrad>  yup (re @kevaundray: My understanding is that its something like:

Prover says:

- a + b = 0
- c + d = 0

The verifier can then choose to check both of these equations individually, but instead they say, iff those two equations are correct, then the following is also correct:

- (a+b) + random * (c+d) = 0

And I'll do one check)

**bridge-bot** 17:59
<kevaundray> > <kevaundray>  could we then just iterate over all kzg proofs in the spec calling verify and then say "you can optimise this by batching+randomness" or is that leaving too much to the implementer? (re @dankrad: yup)

**bridge-bot** 18:15
<dankrad> right, so in the spec we will not actually call this function. But I did specify it in `polynomial_commitments.md` because then we can write tests for it and test it against all implementations

**bridge-bot** 19:05
<asn_d6> @dankrad here is a thread about how `verify_blog_kzg_proof()` will be used by the FC layer. might be worth monitoring it in case we need to introduce a master function that does:

```
if len(blobs) > 1:
   return verify_blob_kzg_proof_multi(...)
else:
  return verify_blob_kzg_proof(...)```

**bridge-bot** 19:11
<asn_d6> > <asn_d6>  i think that would be nice to do in our case as well; instead of that extra fiat-shamir which adds code complexity and a bunch of kbs of hashing.

however, to do that in c-kzg we would need to fold in libsodium or openssl or some other portable crypto library that knows how to fetch randomness in different OSes — doing this without a library is quite gnarly (https://github.com/torproject/tor/blob/main/src/lib/crypt_ops/crypto_rand.c#L130) and the failure case is disastrous.

and then there is the consensus-specs scaffolding as well.

so yeah not sure. i mean including a library in c-kzg is not the end of the world but it increases code/build  system complexity as well... fiat-shamir is starting to look more reasonable. (yes c sucks 😖) (re @kevaundray: The last implementation I saw in the wild just pulled in randomness from the OS, I think there was also a proof/folklore where the random integer can be 128 bits instead of 256 bits)

**bridge-bot** 19:17
<asn_d6> > <asn_d6>  yes that's indeed why we need batch verify. in my comment, i was referring to using an rng instead of fiat-shamir. (re @kevaundray: I thought it is an optimisation because you can verify all of the proofs individually, but instead you are batching them together)

**bridge-bot** 19:25
<kevaundray> > <kevaundray>  Yeah for C, the general advice is to use libsodium so you avoid a lot of footguns: https://paragonie.com/blog/2016/05/how-generate-secure-random-numbers-in-various-programming-languages#c-csprng

So fiat-shamir might be best in this case, as its familiar to the specs, does not rely on a source of randomness and is the easiest way to do it in C without another dependency 😢 (re @asn_d6: i think that would be nice to do in our case as well; instead of that extra fiat-shamir which adds code complexity and a bunch of kbs of hashing.

however, to do that in c-kzg we would need to fold in libsodium or openssl or some other portable crypto library that knows how to fetch randomness in different OSes — doing this without a library is quite gnarly and the failure case is disastrous.

and then there is the consensus-specs scaffolding as well.

so yeah not sure. i mean including a library in c-kzg is not the end of the world but it increases code/build  system complexity as well... fiat-shamir is starting to look more reasonable. (yes c sucks 😖))

**bridge-bot** 20:31
<dannyryan> > <dannyryan>  in terms of spec, I'd rather avoid `import random` from python and instead use some sort of stub `SAFE_RANDOMNESS_FUNCTION()` that has an english definition and in testing we instantiate with the python `random` library (re @asn_d6: i think that would be nice to do in our case as well; instead of that extra fiat-shamir which adds code complexity and a bunch of kbs of hashing.

however, to do that in c-kzg we would need to fold in libsodium or openssl or some other portable crypto library that knows how to fetch randomness in different OSes — doing this without a library is quite gnarly and the failure case is disastrous.

and then there is the consensus-specs scaffolding as well.

so yeah not sure. i mean including a library in c-kzg is not the end of the world but it increases code/build  system complexity as well... fiat-shamir is starting to look more reasonable. (yes c sucks 😖))


### 2023-02-14

**bridge-bot** 02:03
<hwwang> > <hwwang>  Agreed. `import random` is too Python-specific.

In spec tests we have to mock `SAFE_RANDOMNESS_FUNCTION` results. e.g., set a stub config `TESTING_SAFE_RANDOMNESS_FUNCTION_RESULT = 1`. It could also be configured in spec tests via `with_config_overrides` decorator. (re @dannyryan: in terms of spec, I'd rather avoid import random from python and instead use some sort of stub SAFE_RANDOMNESS_FUNCTION() that has an english definition and in testing we instantiate with the python random library)

**jimmygchen** 06:59
I've updated the builder flow diagrams to include the latest changes from the "free the blobs" PR (decoupled blobs and block) and blinded blob signing proposal - any feedback appreciated:
https://hackmd.io/@jimmygchen/B1dLR74Io

<@607055410104500244> 's blinded blob signing proposal PR: https://github.com/ethereum/beacon-APIs/pull/302

**timbeiko** 15:20
4844 call in 10 minutes! 
Agenda: https://github.com/ethereum/pm/issues/722
Zoom: https://ethereumfoundation.zoom.us/j/88332629239?pwd=YmNpVVpaVy93RXhOTS9DYmNtWGtLdz09


### 2023-02-15

**__flcl** 10:56
i think

**timbeiko** 15:52
Recording of yesterday's call: https://youtu.be/poTKRryqrzU


### 2023-02-21

**timbeiko** 14:51
4844 call in ~40m (15:30 UTC)
Agenda: https://github.com/ethereum/pm/issues/726
Zoom: https://ethereumfoundation.zoom.us/j/88332629239?pwd=YmNpVVpaVy93RXhOTS9DYmNtWGtLdz09

**bridge-bot** 16:11
<adietrichs> for tx replacement dos protection, are we mostly worried about bandwidth or compute? because for compute the “only allow replacement txs with identical blobs” solution would be a simple fix, but for that to help with bandwidth we would need to change how we announce / request blob txs

**bridge-bot** 16:14
<adietrichs> how easy would it be to throttle either the rate at which clients request blob txs from peers or the rate at which they announce new ones? if we could introduce an upper bound there on either side, that would be another robust solution


### 2023-02-22

**timbeiko** 00:59
Recording of today's call: https://youtu.be/hWcpSlwNTBU

**timbeiko** 01:00
After talking with a few people, with ETHDenver next week, it seems best to skip our call and have the next one two weeks form now, on March 7. ACDC/E calls will still happen, in case there's something urgent to discuss in the meantime!

**timbeiko** 01:01
Agenda for the next call: https://github.com/ethereum/pm/issues/732

**bridge-bot** 16:38
<asn_d6> Hello from the c-kzg side. All bindings have been updated and merged upstream. You can now work with them.

There is still polishing work to be done though. Particularly, we expect the C# bindings (https://github.com/ethereum/c-kzg-4844/issues/150) and nodejs bindings (https://github.com/ethereum/c-kzg-4844/issues/153) to be improved over the next weeks (if you are a dev for those languages, help would be appreciated).


### 2023-02-24

**jimmygchen** 12:39
I've updated the blob download Beacon API spec PR to the latest CL spec, would be great to get some feedback on this 🙏  FYI <@159152274659082240> <@363800010518822915> 
https://github.com/ethereum/beacon-APIs/pull/286

**potuz** 17:16
Hello, has there been any research in separating the execution payload from the blob transactions?  I understand that eventually home stakers won't be able to produce blocks because they won't be able to compute the KZG commitments to blobs. But how about validators being allowed to get separate bids for an execution payload and a list of blob transactions. And the validator may fall back to local execution for the first part while keeping the second one? This is not possible currently with 4844 I understand, but is there any fundamental reason as to why this is not possible?

**bridge-bot** 19:09
<dankrad> not really possible, as the blob transactions can interact with the state and so blob transactions can't be executed independently from the others

**potuz** 19:26
but is this really something that is fundamentally required? I can impose that all blob transactions go after the others and are just data, so the EVM only sees them in the next block

**potuz** 19:27
Builders will pack all non-blob transactions first (and they are allowed to interact with the blobs from the previous blocks) and then after those all blob transactions

**potuz** 19:28
retaining the ability to locally produce an execution block seems to me something that we should try to keep

**bridge-bot** 20:51
<ralexstokes> as long as blob transactions use eth for payment then they touch the state and so you can’t really differentiate like that

**bridge-bot** 20:52
<ralexstokes> that being said a home staker could always just produce a local payload without blobs

**bridge-bot** 20:52
<dannyryan> If they didn't execute, you could likely tack them on the end or beginning with some sort of comms or maybe proofs with the builder

**bridge-bot** 20:53
<dannyryan> I was thinking about this a while back. I certainly agree with the motivation but am unsure if there is a clean construction


### 2023-02-25

**potuz** 00:38
The fact that they touch the state is not so problematic. So does the payload and we can definitely include it by only knowing its hash. If it's only payments those can be included in the header and that's enough for the local builder to compute the stateroot without getting the blobs. Not very nice, but surely there must be ways of solving this, doesn't seem to me as much as a fundamental problem as the problem of not being able to produce a better local payload if it pays more than the builder for example

**potuz** 01:04
Actually if it's only payment one can just verify validity of the blobs without touching the state and the next block is forced to start by transferring payments from the right accounts. Either the chain stalls or the transactions are guaranteed unless the block is reorged

**bridge-bot** 09:18
<dankrad> They payload touches the state, but the point is that it is the only thing that touches the Eth1 state. If you constructed something else that also touches it then the two would be in competition and the whole construction doesn't work

**bridge-bot** 09:19
<dankrad> There are advantages that blob transactions are full Eth1 transactions, not just payments for the blob data. This allows them to immediately update the rollup state and you can even interact directly between rollup and base layer in that way.

**potuz** 11:06
If you include blobs at the end of the block then the EVM can interact with them immediately in the next block. Rollups would care more about censorship resistance than instant interaction on L1

**bridge-bot** 13:51
<dankrad> How do you know there is enough in the accounts to pay for the blobs?

**ralexstokes** 14:48
blobs could include a "proof of payment ability" where you defer settlement of the payment until the next block but the design would start to feel a bit contorted imo

**potuz** 15:23
The payments themselves can go in the header and the proposer can check the validity before signing, that's the comment above, it's not nice, but can be hidden at the cost of a little cryptographic complexity.


### 2023-02-26

**potuz** 10:46
In fact it doesn't even matter if the payments are valid or not. The blobs have to be included in slot n at the end of the block, but not processed until n+1 at the start of the block. The proposser of n+1 already knows the validity of the blob part of n so if they are invalid he treats n as a pure execution block without blobs. Otherwise he bases his execution block on top of the blobs of n after processing them, and packs it's own blobs at the end. I'll formally propose this on ethresear.ch or something

**potuz** 11:58
And here it is https://ethresear.ch/t/uncouple-blobs-from-the-execution-payload/14906

**bridge-bot** 13:56
<dannyryan> ah, nice
when I was thinking about this a while ago, I was hung up on the fact that if we pass transactions to buidler or they pass us blob-txs, that there are big latency concerns on "finishing" the block

the delayed execution model here is really interesting

it does turn the state transition function into `state_transition(pre_state, block, prev_block)` which isn't the worst given that it's bound to just the prev. but a departure from our attempted model nonetheless

**bridge-bot** 13:58
<dannyryan> ah, you oculd put the transactions (less blobs) in the state to keep the function with the current inputs

**bridge-bot** 14:14
<dankrad> So an imprecision in your post is that the difficulty in building full danksharding blobs is not computing KZG commitments. In fact this is trivial because transactions already come with all the KZG commitments so there is nothing to compute :)
The difficult part is computing (1) the KZG proofs for the individual samples and (2) distributing them including the data. The first needs a serious amount of computing power (probably a state of the art GPU can do it) and the second a multi-GBit internet connection.

I feel like there are better ways to achieve what you want, and there is a design space where you can build entire blocks (including execution and blob transactions) locally while getting someone else to do the hard work. EIther you can simply get designated centralized entities who will do this for a small fee, or we can even build mechanisms into the P2P networking design that allow to do this in a distributed way (probably with higher latencies)

**bridge-bot** 14:23
<dankrad> The relay architecture you suggest also does not quite work, as the transactions that a proposer suggests might eliminate the MEV a builder is expecting to get from blob transactions. So you cannot simply have the relay make the change — it would have to be all the way through, with the proposer sending a complete list of their transactions to the relay, the relay sending it to all the builders, the builders then responding with bids for the blob transactions, the proposer selecting one of their bids, and then making a block. So will add quite a bit of latency there, but not impossible. Doesn't really improve censorship though as builders can simply choose not to cooperate if your transactions include any that they don't like, and you will just end up with no/poor list of blob tx.

**potuz** 14:25
I discussed this internally and <@833706406699073536> had a similar suggestion as yours about gossiping full blobs and deferring computing the KZG proofs to the builder. I feel that would be a major engineering task and probably unfeasible with networking latencies. I kind of have given up on small stakers even having the bandwidth to produce full blobs, but they should easily be censor resistant and decentralized in execution if they want with a proposal like mine, without forfeiting blobs rewards from the builder.

**bridge-bot** 14:26
<dankrad> no, what you have to do instead is that you have some mechanism of ensuring availability of the transaction blobs, so the proposer would not have to download the full blob transaction — only the execution part and the commitment. The builder would take the role of downloading the actual data for it

**bridge-bot** 14:26
<dankrad> builders could communicate which blob transactions they have data for to make sure that there is no data availability problem

**potuz** 14:27
I believe that the MEV game is not going to be as you are proposing, perhaps I am getting this all wrong, but I would expect the major providers of blob transactions would be L2 batch posters. These are not in the game of extracting MEV from L1 in their transactions. MEV may go the other way around with L1 transactions taking MEV from the blob transactions, but this is still feasible in a trustless way with my approach, since the blob is already available and is executed prior to the transactions that the proposer is sending

**bridge-bot** 14:29
<dankrad> > If they were invalid, the block N+1 will act as if the block N had no blobs in it.

I don't understand what you are trying to achieve here. Why would the blob transactions be invalid? Is it because the builder is trying to grief the proposer? In that case, remember that there are other ways of doing this anyway, like not publishing the block or not publishing the data. So I think this does not achieve anything here [although I am generally a fan of post state roots, I would do them for whole blocks rather than blob transactions though, I think your particular separation doesn't do anything]

**bridge-bot** 14:30
<dankrad> > <dankrad>  The point is, I'm not making any assumptions about MEV at all. If we've learned anything trying to guess where MEV is or is not is a dangerous game as it can massively change in a matter of months, a timescale where the base protocol has no time to react (re @sharded_data_bot: <potuz> [reply]: I believe that the MEV game is not going to be as you are proposing, perhaps I am getting this all wrong, but I would expect the major providers of blob transactions would be L2 batch posters. These are not in the game of extracting MEV from L1 in their transactions. MEV may go the other way around with L1 transactions taking MEV from the blob transactions, but this is still feasible in a trustless way with my approach, since the blob is already available and is executed prior to the transactions that the proposer is sending)

**potuz** 14:33
This was in reply to your own question:
> How do you know there is enough in the accounts to pay for the blobs?
There may be situations in which the transactions themselves in the block invalidate the blob transactions later (eg the transaction sender trying to grief the builder by sending an execution transaction with the same nonce as the blob transaction he sent to the builder). Or even if the builder fucks up and sends an invalid blob "block", this mechanism is resilient against this

**bridge-bot** 14:33
<dankrad> ah, I think the only way to avoid this is by sending the builder the full execution block

**bridge-bot** 14:34
<dankrad> if what you are trying to do is to only send the header of the execution block, then I think your construction is broken

**potuz** 14:34
I will make the following statement about MEV: it cannot be extracted if there's no execution. So I believe it is impossible for a blob transaction to extract value of execution transactions

**potuz** 14:35
This is what I say in my proposal too, but I think we don't want to send this execution block beforehand though (so a difference is that I'm sending it after the builder committed to the blobs), there's definitely space to change the builder API

**bridge-bot** 14:35
<dankrad> > <dankrad>  First, this is wrong. The simple act of including a blob may constitute MEV already.

Second, blob transactions are full EVM transactions with universal execution. (re @sharded_data_bot: <potuz> [reply]: I will make the following statement about MEV: it cannot be extracted if there's no execution. So I believe it is impossible for a blob transaction to extract value of execution transactions)

**bridge-bot** 14:37
<dankrad> > <dankrad>  I mean in that case I can brick your construction by just sending blob and non-blob transactions from the same accounts, continuously, so you will never get any blobs included (re @sharded_data_bot: <potuz> [reply]: This is what I say in my proposal too, but I think we don't want to send this execution block beforehand though (so a difference is that I'm sending it after the builder committed to the blobs), there's definitely space to change the builder API)

**potuz** 14:40
why?

**bridge-bot** 14:41
<dankrad> the non-blob transactions will invalidate the blob transactions, so the blob part will become invalid

**potuz** 14:41
Yeah, but I don't understand this grieving? in the very worst case scenario here, what this sender achieves is that the proposer that includes this transaction is like the status quo right now

**potuz** 14:42
I can always submit blocks without blobs

**bridge-bot** 14:42
<dankrad> they lose all revenue from blob transactions

**potuz** 14:43
Anyway such a transaction invalidates the blob, it has to have the same nonce and a higher bid

**potuz** 14:43
so even the builder won't include that blob

**bridge-bot** 14:45
<dankrad> why would it have to have a higher bid?

**bridge-bot** 14:45
<dankrad> the proposer won't even know about the blob transaction, so he has no idea that it exists when he includes the non-blob tx

**potuz** 14:51
so the player is submitting the blob transaction on a private mempool then that the builder has access to? yeah, I believe if that transaction makes it to the public pool then the proposer may lose its blob, however the builder will know about the public transaction and if it's not in the game may prefer not to include this blob because of the contradicting nonce

**bridge-bot** 14:54
<dankrad> I just don't understand how your construction is better than sending a list of blob commitments to the builder and asking them to compute the proofs and distribute them with the data?

**potuz** 14:55
Oh I have nothing about this either, just believe it may be hard to implement given bandwidth constraints. If it turns out that the latency is not bad and that a homestaker on a normal internet connection can do that as well, I'm all for it.

**bridge-bot** 14:57
<dankrad> I'm not asking to send the data, only the commitments

**bridge-bot** 14:58
<dankrad> builders can advertise which commitments they have data for, proposer selects one and sends a subset that they want data availability to be provided for

**potuz** 14:59
I'll have to think about this, I don't quite understand how proposers will be able to pick anything without the data.

**bridge-bot** 19:21
<dankrad> They will have the tx with commitments. They need to know the data is available to the builder so they can safely include the tx.
Simple solution: Builders publish lists of tx or commitments they have data for
Harder solution: Build a transaction mempools that allows data availability sampling for transactions


### 2023-02-28

**roberto.bayardo** 19:59
_" I understand that eventually home stakers won't be able to produce blocks because they won't be able to compute the KZG commitments to blobs. "_

When would this happen? When they reach a certain size?

**potuz** 22:04
from https://notes.ethereum.org/@dankrad/new_sharding
> Compute KZG proofs for 32 MB of data in ~1s. This requires a 32-64 core CPU. I think a machine that is capable can be built for <5,000$, proof of concept to be implemented. According to conversations with Dag Arne Osvik, it’s likely possible to do this on a GPU much cheaper

**bridge-bot** 22:17
<dankrad> They will have the tx with commitments. They need to know the data is available to the builder so they can safely include the tx.
Simple solution: Builders publish lists of tx or commitments they have data for
Harder solution: Build a transaction mempools that allows data availability sampling for transactions


### 2023-03-06

**timbeiko** 15:21
After a break for ETHDenver, 4844 call is back in ~24h (Mar 7, 15:30 UTC): 
https://github.com/ethereum/pm/issues/732


### 2023-03-07

**timbeiko** 14:56
Call in 35m. Agenda above ⤴️ 

Zoom link: https://ethereumfoundation.zoom.us/j/88332629239?pwd=YmNpVVpaVy93RXhOTS9DYmNtWGtLdz09

**mariusvanderwijden** 16:20
<@881905303011086387> Do you have a script for creating these numbers: https://eips.ethereum.org/EIPS/eip-6404#test-cases ?

**roberto.bayardo** 16:24
<@360491619402776577> documented your suggestion re: more specialized blob tx here: https://ethereum-magicians.org/t/eip-4844-shard-blob-transactions/8430/34?u=roberto-bayardo

**timbeiko** 16:25
Will upload the recording later today, but FYI to those not on the call today, we're moving these calls to a fortnightly cadence -> next one is on Mar 21, not 14. Also note that DST will be over in many regions by then, so double check the local time 🕰️  https://github.com/ethereum/pm/issues/739

**timbeiko** 16:30
With DST ending, a few of us on the EF side actually have a conflict with the call starting March 21st. Would anyone mind if make the call 30m earlier? For North America, it will end up 30m later than now given the time change.

**mariusvanderwijden** 16:32
Oh yeah, love that!

**bridge-bot** 16:40
<dankrad> research team will have a collision with the spec call

**g11tech** 16:45
<@607055410104500244> <@504202741933932544> <@363800010518822915> 
for bundling the blinded blobs with block for signing/publishing:

it happens both ways right?: 
1. produceBlock/produceBlindedBlock will also return block + blinded blob sidercars 
2. publishBlock/publishBlindedBlock will now also have blinded signed blob sidecars for beacon to publish

**timbeiko** 16:49
How about Mondays 15 UTC?

**realbigsean** 16:52
That’s what I was thinking

**bridge-bot** 16:55
<dankrad> > <dankrad>  3:30pm would work (re @sharded_data_bot: <timbeiko> [reply]: How about Mondays 15 UTC?)

**bridge-bot** 16:56
<timbeiko> On Monday, correct?

**bridge-bot** 16:56
<dankrad> yep

**bridge-bot** 16:58
<timbeiko> Ok - any objection to Mondays 15:30 UTC, starting on March 20th and then every other week?

**g11tech** 17:02
then should we transition to produceBlockV3 with data now response now {data:{block,blindedBlobs},version...} as well as publishBlockV1 with post {signedBlock,signedBlindedBlobs}?

**etan_status** 21:09
Code is linked below the tables, but has to be manually copied over into the *.md

**etan_status** 21:14
if run from the repo, it's all in the assets/eip-6404 folder


### 2023-03-08

**realbigsean** 15:46
I made updates here if you want to check them out: https://github.com/ethereum/beacon-APIs/pull/302

**g11tech** 17:09
awesome! will review and discuss on PR 🙏

**timbeiko** 19:12
Ok, will move the call to March 20 15:30 UTC, and every two weeks after that

**timbeiko** 22:53
Recording of yesterday's call: https://youtu.be/8hDlg-x6MjE


### 2023-03-09

**termina1** 09:43
Hi, I apologize if this is incorrect place to ask those questions. But I'm trying to understand sharding now, and I don't understand the connection between data blob transactions and data shards.
Gathering info from EIP-4844 and other sources it looks like:
basically we allow N data blob transaction per block, each data blob tx is basically data shard. So the amount of shards == max allowed data blob tx per block?

**termina1** 09:45
And whats the most up to date info on DAS and full sharding? I see that specifications are marked as outdated.

**termina1** 10:58
Also, I see some mentions of 2d KZG scheme here and on the internet. But I don' understand the current situation:
the most fresh piece of writing I could find is https://hackmd.io/@vbuterin/sharding_proposal

It looks like here each validator only samples for (shard, slot) they were assigned to. 2D sampling looks like were designed to allow validators to sample all shards simultaneously.

**mariusvanderwijden** 12:21
If we removed AccessLists and ContractCreation from blob transactions, the Size of the Union would go down from 315/186 to 306/180 (uncompressed/compressed) which is quite an improvement over the normalized approach (340/234). It's (34/54) bytes respectively. Just to give a small reference point, saving 20 bytes per transaction of all historic transactions would save 37GB of history on full nodes. (half of all transactions have been send in the last 2 years)

**mariusvanderwijden** 12:22
cc <@881905303011086387>

**etan_status** 12:25
There are 0-4 blob transactions per payload, the rest doesn't benefit from removing access lists and contract creation.
Is 2 years the EIP-4444 threshold?

**mariusvanderwijden** 12:27
The 2 years are just an interesting fact

**etan_status** 12:27
Also, are archive nodes using either of these representations? Or something specialized with yet another representation?

**mariusvanderwijden** 12:27
No, but all other transactions also benefit from the union type (not as much)

**mariusvanderwijden** 12:28
All nodes try to do as little unmarshaling and marshaling as possible, so they will use whatever the wire protocol uses

**etan_status** 12:29
SSZ transactions benefit, non-SSZ transactions don't really. Have to store `tx_hash`, `tx_from`, create `contract_address` _somewhere_ (either in tx / receipts / somewhere else) to allow proving them. For SSZ transaction, the size benefit comes because `tx_hash` and `sig_hash` are computable. For non-SSZ (either RLP, or Poseidon / something else) that's not the case.

**etan_status** 12:32
As little unmarshalling / marshalling as possible to serve JSON-RPC requests, or to serve sync requests from other nodes?

**etan_status** 12:33
If you have a DB index by `tx_hash`, the `tx_hash` being computable also doesn't really help anymore

**mariusvanderwijden** 12:34
I don't really understand this, could you elaborate?

**mariusvanderwijden** 12:35
yes

**etan_status** 12:43
The goal is to have a verifiable JSON-RPC response, and to reduce need for light client to implement a multitude of signature schemes and hashing methods. 

Requesting a transaction via JSON-RPC exposes `transaction_hash`, `from`, and `contract_address` (for tx deploying new contract).
So, those three fields should be provable as well. There are two ways to make them provable:
– (1) Have `transaction_hash` and `sig_hash` as part of the SSZ tree
– (2) Have `transaction_hash`, `from`, and `contract_address` as part of the SSZ tree.

For EIP-6493 SSZ transaction, `transaction_hash` and `sig_hash` are computable from the original wire SSZ object via just `hash_tree_root`, so that's where the size benefit is coming from. However, for non-SSZ transactions (RLP, or Poseidon / future ones), that is not the case, and those two hashes must be included somewhere else to keep those fields provable (without requiring client to download entire tx). Furthermore, committing to just `sig_hash` also means that the client needs secp256k1 pubkey recovery, and keccak, and a tiny bit of RLP to recover `from` and `contract_address`, and also all potential future signature schemes / hashing methods if the computation of `from` and `contract_address` changes (e.g., create2 transaction requiring a different method for deriving `contract_address`; or, ed25519 / postquantum tx signatures). Also, as you want to be able to look up a transaction by hash, in your DB, you need to keep a copy of the `transaction_hash` as well _somewhere_. So, even for SSZ transactions, you don't actually save those 32 bytes, you still need to store them.

**etan_status** 12:47
Those are two different things.

For JSON-RPC request, the normalized tx gives you all the fields directly. Just need to convert them to JSON, add the merkle proof, and done.
For the union, need to compute (or store) `transaction_hash`, `from`, `contract_address` to answer JSON-RPC request.

For the sync requests via devp2p, the wire protocol can just be updated to match whatever is being used by `ExecutionPayload`. 
I agree that without a networking update, it's a bit annoying to convert back and forth, but that's a temporary thing.

As for `engine_newPayload` / `engine_getPayload`, those are APIs that use JSON and are accessed remotely through builder-APIs by the majority, the conversion from the original representation to SSZ Union / normalized TX (and back to original to validate transactions on newPayload) is an insignificant portion of this process.

(Also, even for the SSZ BlobTransaction, a conversion is needed to discard the network wrapper on `getPayload`)

**mariusvanderwijden** 12:53
Okay so iiuc you are trying to optimize for lightclients and json rpc while I'm trying to optimize for the smallest disk layout for full nodes and the wire. The `from` and `creation_address` can be computed on demand (and cached) the same way we do it right now imo. Full nodes will store, sync and exchange the ssz encoded blob, so I'm trying to make that as small as possible

**etan_status** 12:53
There is one more request, namely `eth_getBlockByNumber(includeTransactions = false)` that requests all the transaction hashes within a block. If the `transaction_hash` is not at the same location for all transactions, that means that even a basic tx inclusion proof becomes quite messy.

**mariusvanderwijden** 12:55
How easy would it be to extend the existing normalized transaction with one more field?

**mariusvanderwijden** 12:55
And would old transactions suddenly become invalid because of that?

**etan_status** 12:57
No, they don't become invalid. The raw transaction representation is totally unaffected. 
EIP-6404 is solely about how transactions are represented _after_ being included in an `ExecutionPayload`, i.e., after removing the network wrapper for blob transaction, and after converting tx to SSZ (whether union / normalized doesn't matter).

**etan_status** 12:58
Extending normalized tx is trivial, just add the new field. If it is something that the majority of transactions is expected to use, like the EIP-1559 priority fee, just add it and provide reasonable default value. If it is something very spsecific like max_fee_per_data_gas, add it as an optional

**etan_status** 13:01
That's actually a really accurate description! Yes, there are different interests that we should find a compromise on. Network data size vs compute is a tradeoff as well.

**etan_status** 13:03
btw, that also doesn't suddenly allow all sort of nasty field combinations. Those SSZ converted transactions (whether union or normalized) are not the representation actually being signed, they just exist in the payload (after making it through the mempool and getting bundled into a payload) — see `validate_transaction` function in EIP-6404


### 2023-03-20

**timbeiko** 13:51
4844 call in 40m
Agenda: https://github.com/ethereum/pm/issues/739
Zoom: https://ethereumfoundation.zoom.us/j/88332629239?pwd=YmNpVVpaVy93RXhOTS9DYmNtWGtLdz09

**timbeiko** 14:19
whoops, time on that was wrong: call is at 15:30 UTC, or ~1h10 from now

**inphi** 16:40
We discussed the etheresearch post on raising the minimum data gas price today - https://ethresear.ch/t/eip-4844-fee-market-analysis/15078. No one that attended the call had any strong opinions against raising the minimum. But let's get some more eyes on this before going forward with it.
cc: <@555483069038198827>, <@415548822983278593>

**bridge-bot** 16:53
<dankrad> I disagree with most of what is said in that post but I am a fan of a somewhat higher lower bound on data gas

**bridge-bot** 16:58
<timbeiko> Recording of today's call, which includes some discussion on the fee market: https://youtu.be/gdy5svsnFrM

**bridge-bot** 16:58
<timbeiko> (will find exact timestamps once the recording has been processed)

**bridge-bot** 19:10
<dannyryan> I'm not too worried about the cold start problem in relation to spam. Blobs represent a constant load on the network (not linearly growing) so I don't think we should really care what is in them, spam or not. That constant value should be tuned to be fine for the network, regardless 

As for L2s being incentivized to swap early on (unrealistic expectations), I see that as a good thing. This is where scalable data will be in Ethereum. And by 1 to 1.5 years hopefully we have some at least moderate upticks in data gas limit

Additionally, with an independent blob market, dominantly used by L2s, I suspect additional L2 activity (maybe you could call much of it "spam") to fill the supply quickly

**bridge-bot** 19:12
<dannyryan> I stand by the argument that it's artificial to set a min eth price that might cause problems in the future

**timbeiko** 19:52
starts at 6:45


### 2023-03-23

**adammbq** 14:17
hello guys, L2 uses L1 as data availability layer because data persists. Now with blobs, which expire after 2 weeks, how can we deal with reconstructing L2 states if we no longer have the data?

**bridge-bot** 14:20
<adietrichs> persistence is exactly the service L1 can no longer provide for L2s as they scale. luckily, it doesn’t need to - L2s just have to take over the responsibility for that. L2s really are their own chains, and need to have their own persistent history layer. L1 data availability is very limited in scope to protect against malicious withholding attacks by sequencers. The data is only made available long enough that honest participants are ensured to have been able to recover and re-seed it to the L2 persistence layer if it was withheld there in the first place.


### 2023-03-30

**yperbasis** 10:09
Should the point evaluation precompile fail if input length != 192? Different precompiles treat non-canonical input lengths differently (ECREC pads & truncates, BLAKE2F fails). A.t.m. EIP-4844 is mute on the matter. I suggest to fail and add something like `assert len(input) == 192` to the EIP.

**bridge-bot** 10:25
<dankrad> Yeah that sounds correct


### 2023-04-03

**timbeiko** 14:26
4844 call in ~1h (15:30 UTC)

Agenda: https://github.com/ethereum/pm/issues/745
Zoom: https://ethereumfoundation.zoom.us/j/88332629239?pwd=YmNpVVpaVy93RXhOTS9DYmNtWGtLdz09


### 2023-04-04

**mariusvanderwijden** 12:12
Anyone strictly opposed to making blob txs transaction type 0x03? (0x03 was initially reserved for 3074 afaik, so no loss there). Would be good to not have gaps

**roberto.bayardo** 15:48
I recall 0x03 was being used for something else in Erigon; Starkware I think?  But I believe erigon has been removing it's non-Eth chain support so maybe not an issue.

**roberto.bayardo** 15:50
Just took a look and appears that code has been removed.


### 2023-04-05

**mariusvanderwijden** 09:48
Nice, so I would propose to make blob tx 0x03 type then

**mariusvanderwijden** 09:54
PTAL: https://github.com/ethereum/EIPs/pull/6832

**potuz** 10:17
Just a reminder that you need to link a PR changing this in the CL specs

**mariusvanderwijden** 10:20
Will do after my lecture

**potuz** 20:02
The following is in Deneb's spec
```
    degree_poly = int.to_bytes(FIELD_ELEMENTS_PER_BLOB, 16, ENDIANNESS)
```
Isn't that unnamed constant `16` a bit weird here instead of being named before?

**bridge-bot** 20:03
<dannyryan> Agreed, magic numbers are bad and avoided throughout the spec

**popef** 20:17
We have both
```
degree_poly = int.to_bytes(FIELD_ELEMENTS_PER_BLOB, 8, ENDIANNESS)
```
and
```
degree_poly = int.to_bytes(FIELD_ELEMENTS_PER_BLOB, 16, ENDIANNESS)
```
Additionally, we also have
```
num_commitments = int.to_bytes(len(commitments), 8, ENDIANNESS)
```
All of them are used just to compute the fiat-shamir challenge. I think they will not be reused much and I think it's not trivial to get good names for them.

**winnsterx** 23:39
is there a recording?


### 2023-04-06

**radekkapka** 09:13
Hey there, I have a general question about 4844 blobs

**radekkapka** 09:13
My understanding of KZG is that we have a polynomial *P* and the prover says "I evaluated *P(x)* and it equals *y*. Here is the commitment *C*, which proves that I used the polynomial *P* for evaluation and the proof *π* which proves that the evaluation at *x* equals *y*. Combining these things together the verifier can make sure that *P(x) = y* without evaluating the polynomial themselves. Now how does it relate to blobs? Does each blob represent a separate polynomial or a single point on the polynomial generated from trusted setup? Or multiple points on the polynomial from trusted setup? And if I verify all the proofs correctly, then what does it tell me? That the blobs are somehow "valid"? This last thing is especially fuzzy for me.

**bridge-bot** 09:20
<asn_d6> https://github.com/ethereum/EIPs/pull/5088

some old notes towards that direction

**mariusvanderwijden** 09:21
https://github.com/ethereum/consensus-specs/pull/3317

**yperbasis** 11:56
The point evaluation precompile is inconsistent: input Z & Y are little-endian, while the outputs are big-endian.

**yperbasis** 15:06
https://github.com/ethereum/EIPs/pull/6842 <@555483069038198827> pls review

**timbeiko** 15:14
Yes, just uploaded it! Here it is <@758566271188205568> 🙂 https://youtu.be/k6TDcU2aBDw


### 2023-04-10

**etan_status** 12:05
https://github.com/status-im/nimbus-eth2/pull/4803

**etan_status** 12:05
[attachment: 230870545-43322743-be03-46a1-a5ce-18cec473a292.png]

**etan_status** 12:06
blobfish live in nimbus

**jessepollak** 17:16
<@881905303011086387> yessss


### 2023-04-11

**inphi** 23:15
I haven't been following recent Capella changes and I was wondering if Deneb needs to be rebased. I'd like to have a new CL specs release that we can use for devnet-5.


### 2023-04-12

**bridge-bot** 15:08
<dannyryan> I think Deneb is fine wrt Capella

We plan to do a non-rc release of capella right after the fork. This will also include the Deneb 0x03 TX-type number change.  I think this release will be a good target for devnet-5


### 2023-04-13

**inphi** 15:19
Here's the tentative devnet-5 spec - https://hackmd.io/@inphi/HJZo4vQGn. There are two changes I'd like to add to the spec:
- Add `dataGasUsed` to receipts for 4844 txs - https://github.com/ethereum/execution-apis/pull/398
- Free the blobs updates for the EL - https://github.com/ethereum/EIPs/pull/6610
I think we have consensus on the free the blob updates. But we need a code owner to approve. cc: <@555483069038198827>
The updates to the receipts is not a high priority as it's not consensus critical, but it'll be nice to have that included as well. cc: <@898563924440543283> <@403636673914863626>

**acolytec3** 15:59
Sounds good.  Note that we've added `dataGasPrice` as an additional optional field on the receipt object in the PR to make it dead simple to compute total data gas costs for a transaction (since as <@898563924440543283> rightly pointed out, `dataGasPrice` is non-trivial to compute)

**acolytec3** 16:01
We should have EthereumJS ready to test against the devnet-5 spec when it's ready (should already be up to date with free the blobs and I've got a PR ready for the datagas fields in the receipt

**bridge-bot** 16:02
<gakonst> > <gakonst>  quick q..what is the best doc which is “end to end” 4844 from zero? we’ll start implementing in reth soon. collection of these 3? (re @sharded_data_bot: <Inphi> Here's the tentative devnet-5 spec - https://hackmd.io/@inphi/HJZo4vQGn. There are two changes I'd like to add to the spec:
- Add `dataGasUsed` to receipts for 4844 txs - https://github.com/ethereum/execution-apis/pull/398
- Free the blobs updates for the EL - https://github.com/ethereum/EIPs/pull/6610
I think we have consensus on the free the blob updates. But we need a code owner to approve. cc: @dankrad
The updates to the receipts is not a high priority as it's not consensus critical, but it'll be nice to have that included as well. cc: <@898563924440543283> @acolytec3)

**bridge-bot** 16:13
<inphi> > <inphi>  Yup, those three cover everything an implementer needs. (re @gakonst: quick q..what is the best doc which is “end to end” 4844 from zero? we’ll start implementing in reth soon. collection of these 3?)


### 2023-04-17

**yperbasis** 14:57
`fake_exponential` can be simplified. There's no need to first multiply factor by denominator and

**yperbasis** 14:57
then divide output by denominator

**timbeiko** 15:01
4844 Call in ~30m
Agenda: https://github.com/ethereum/pm/issues/755 
Zoom: https://ethereumfoundation.zoom.us/j/88332629239?pwd=YmNpVVpaVy93RXhOTS9DYmNtWGtLdz09

**yperbasis** 15:07
Scratch that, the current formula probably has better numerical accuracy.


### 2023-04-18

**m.kalinin** 03:02
https://github.com/ethereum/execution-apis/pull/392 is merged now, I am going to open a PR proposing the merge of `getPayload` and `getBlobsBundle` later today/tomorrow

**roberto.bayardo** 03:22
I am setting up a telegram group to coordinate 4844 devnet 5 ...  <@792822129019584562> would love to include you, can you message your telegram ID?

**samcm** 03:35
<@131476523050860545> and I can help out with devnet-5 🙏

**samcm** 03:37
Is there a youtube link floating around for this by any chance?

**skylenet** 04:45
Yeah, please add me and Sam on that group <@898563924440543283> . My handle is “skylenet” and Sam is “sam_cm”

**timbeiko** 05:09
There is now 🙂 https://youtu.be/oCqfxb5CWAI

**samcm** 05:12
Thank you!

**g11tech** 05:22
yes will DM

**g11tech** 05:24
awesome!

**m.kalinin** 09:39
Please, take a look https://github.com/ethereum/execution-apis/pull/402

**terencechain** 09:52
Lgtm!

**m.kalinin** 09:54
Thanks Terence! My plan is to leave it open for a couple of days and then merge

**g11tech** 11:33
looks good!

**g11tech** 13:58
i have added a suggestion to rename `kzgs` to `commitments` as the same is also proposed in https://github.com/ethereum/EIPs/pull/6610

**yperbasis** 14:17
Is it correct that EIP-4844 gas accounting is similar to EIP-1559 with priority fee per data gas being always 0?

**roberto.bayardo** 14:20
Correct, EIP-4844 doesn't add a new priority gas field, as one can already use the existing priority fee to incentivize tx inclusion.

**roberto.bayardo** 14:22
done!


### 2023-04-19

**m.kalinin** 10:54
Suggestion to align the name of a function with CL spec, https://github.com/ethereum/execution-apis/pull/402/files#r1171161533
I have also noticed that this function is defined in the CL spec rather than the EIP, maybe worth adding a link to CL specs as well

**g11tech** 11:46
in the EIP? makes sense

**g11tech** 11:47
https://github.com/ethereum/consensus-specs/blob/4a8fa9de8a04181d358dbc17a1110f7d83a5288c/specs/deneb/beacon-chain.md#verify_kzg_commitments_against_transactions is the link i guess

**g11tech** 11:49
in the eip function `kzg_to_versioned_hash` is refered which can be renamed to kzg_commitment_to_versioned_hash as per CL specs, although let me check what the lib specs say

**m.kalinin** 11:49
One statement contains the EIP fn call while the other one -- to CL spec fn call. It took me some time to check out and I thouhgt it might be useful to add where these functions are sourced

**g11tech** 11:52
sounds good, another query, EIP has `kzg_to_versioned_hash` fn name while CL specs has `kzg_commitment_to_versioned_hash`, should EIP be updated to same name ?

**m.kalinin** 13:25
maybe EIP can refer to the definition of this fn in the CL spec

**m.kalinin** 13:56
Actually, there is a reference to eip4844 CL specs. I think it's more than enough for now (as long as this API is in `experimental/`)

**m.kalinin** 14:02
<@277500722655002624> regarding your recent comment (https://github.com/ethereum/execution-apis/pull/402#issuecomment-1514650896). Do you mean to use network wrapper just in `getPayloadV3` response or everywhere else too?

**__flcl** 16:02
Interesting question! For now it's a must have for engine_getPayload* , I don't see how it can be done for engine_getPayloadBodiesBy* , and it can be possibly a nice solution to solve reorgs if added to engine_newPayloadV2, but I'm not sure


### 2023-04-20

**bridge-bot** 03:02
<jtraglia> Where can I find the recording of yesterday's presentation on DAS?

**m.kalinin** 08:12
Interesting. What do you think on merging the existing PR as is and continue this discussion separately?

**__flcl** 08:19
Why not, it at least unlocks  blobsbundle request removal for the devs

**g11tech** 08:19
if we add kzgproofs in the beacon block, it would be sufficient to solve reorg issue without requiring any other complicated handling

**g11tech** 08:20
same size as commitments

**m.kalinin** 08:21
How would then blobs be received by CL?

**g11tech** 08:21
if CL is asking for reorg, its CL responsibility to ensure data availability

**g11tech** 08:22
also before the blob retention window blobs won't be available anyway

**g11tech** 08:23
for CL dataavailability checks in the window CL will download req/resp from peers

**m.kalinin** 08:23
Right, but within the window EL must return all blobs to ensure consistency between the transaction list and blobs. Otherwise, EL may include transactions with data blob unavailable to the majority of network participants and the entire proposal will fail

**g11tech** 08:25
so you mean reorg happens the blob of the blobtx of the reorged blocks are not retained by EL for the reorged proposal? shouldn't EL prune blobs once its out of the finalization window and not before

**g11tech** 08:26
(sorry i am trying to understand the issue here)

**m.kalinin** 08:28
I mean that here can be a block with unavailable data (maybe temporal unavailability) already sent to EL, then proposer re-orgs out this block by building on its uncle, EL assumes that blobs for all transactions are available on CL and includes these transactions into the new block

**g11tech** 08:30
aha, but the CL shouldn't be sending any block without checking availability, i.e. atleast CL has downloaded all blobs

**m.kalinin** 08:30
So, EL must double check DA on its side to avoid such situations to occur. And here we have two strategies, first is to send no blobs to EL on `newPayload`, this would mean that transactions bypassing mempool won't be included after reorgs; the other one is to always send blobs alongside transactions

**m.kalinin** 08:32
I see, so block processing won't start before DA is checked? No CL does optimisation by executing a block while waiting for blobs?

**g11tech** 08:34
hmmm I guess so we will have to make it a requirement that such optimization can't be done, since EL will also need to check DA even if the optimization is allowed and hence force requirement of blobs = no optimization

**g11tech** 08:36
although,  if the EL  doesn't get blobs can't broadcast the (reorged) blob txs via its txpool to peers on reorgs

**m.kalinin** 08:37
This optimisation can only work if we decide to leave a risk for transactions bypassing mempool to not be included on re-org

**g11tech** 08:38
so these would be most likely mev bundles?

**m.kalinin** 08:38
I am not sure if blob transactions will be broadcasted after being added to the mempool on reorg

**m.kalinin** 08:38
yeah, seems so

**g11tech** 08:39
i think mev bundles are very sensitive to the state at which bundle was made, so i don't see how they should be unhappy

**g11tech** 09:03
so i guess this is an acceptable risk (atleast for now)

**m.kalinin** 09:07
I guess there will be a discussion around this question on today's ACDC call

**m.kalinin** 09:08
As for me, not adding mev-boost txes on reorgs is perfectly fine


### 2023-04-24

**g11tech** 15:21
<@425572898787426305> i think this is a missing piece that should be added to bridge EL<>CL expectation on blobs number https://github.com/ethereum/execution-apis/pull/404


### 2023-04-27

**roberto.bayardo** 16:33
From today's ACDE call there seemed to be agreement to adopt EIP-6493 (ssz transaction signature scheme) for blob tx signing, along with EIP-6475 (a different optional ssz encoding for To: field of the blob tx), though the latter would be updated a bit first to be more compatible with union types. CC: <@881905303011086387> to confirm.

**etan_status** 16:44
Yes, EIP-6475 will be updated to take account of <@555483069038198827> 's feedback that the `Some` case should have a leading `0x01` byte. `None` will remain as empty, and union will be updated to also encode the `None` case as empty instead of `0x00`.

Besides that, EIP-6475 and EIP-6493 should be reviewed by relevant parties and will be discussed during EIP-4844 call on Monday 1 May 2023 (I probably won't make it myself). Reviews through ethmagicians and other channels are also welcome.

EIP-4844 would then be updated to use EIP-6475 (for the optional `to` field, and API return values) and EIP-6493 (with the 6493 txid going into the `transactions` MPT instead of the keccak going in there)

**etan_status** 20:24
https://ethereum-magicians.org/t/eip-6475-ssz-optional/12891/17?u=etan-status
prepared the EIP-6475 bumps here

**etan_status** 20:48
https://ethereum-magicians.org/t/eip-6493-ssz-transaction-signature-scheme/13050/4?u=etan-status
likewise, for the EIP-6493 bumps

**etan_status** 21:06
Also, this: https://github.com/ethereum/EIPs/pull/6503


### 2023-05-01

**timbeiko** 14:58
4844 Call in ~30m

Agenda: https://github.com/ethereum/pm/issues/760
Zoom:  https://ethereumfoundation.zoom.us/j/88332629239?pwd=YmNpVVpaVy93RXhOTS9DYmNtWGtLdz09

**roberto.bayardo** 19:07
Seems we still lack consensus on how to proceed with blob tx signing/hashing <@881905303011086387> .  The concern with 6493 is it pulls in a lot of CL signing complexity that may not be relevant for the CL (e.g. fork-id being part of the domain).   I will try to summarize the various concerns & options raised in the 4844 client sync in a doc later today.  cc: <@543900561460822016> who expressed some concerns (which he kindly added to the eth magician's discussion here: https://ethereum-magicians.org/t/eip-6493-ssz-transaction-signature-scheme/13050/7?u=roberto-bayardo).

**kassandra.eth** 19:24
My understanding of KZG is that we have

**roberto.bayardo** 21:09
<@881905303011086387> <@543900561460822016>  & others, here's the doc where I tried to capture today's discussion around this: https://hackmd.io/nz-IqXLPQ-yahFPFlPl62A
PTAL?


### 2023-05-02

**roberto.bayardo** 01:26
Also: on the call there was apparent consensus around getting rid of optionality entirely in the To: field of blob txs (no need to support contract creation through nil To: field).

**etan_status** 09:48
Thanks for the summary!

I think, one question is, whether there needs to be replay protection across multiple Ethereum-based chains, that implement custom transaction types that conflict with standardized type numbers. e.g., vendor who created their own SSZ type 3 transaction that doesn't have anything to do with blobs, but happens to have a separate field at the location of the blob commitments, with a different meaning. EIP-6493 currently protects against that, both for pre-existing conflicts, and also for conflicts that may arise as part of a fork, e.g., ETHW wanting their own type 3 transactions with different meanings.

One important thing to note is that discussion about those kind of forks are quite theoretical and future-looking. Question being, which kinds of forks should be protected against, and which ones are (explicitly) alright to ignore. What should be avoided is a situation where we decide on some scheme and later find out it has design flaws that were not explicitly accepted.

About the three options discussed on your notes:

Option 1 (EIP-6493): 
> it brings significant complexity into the EL that may have made sense in the CL but may not provide value for this purpose (e.g. forkid as part of the domain)
– The value provided by forkid is an EL concept, see EIP-2124. ELs already track this value as part of their devp2p advertisements: https://eips.ethereum.org/EIPS/eip-2124#specification
– `compute_signing_root` is a pure function. It is referred to, because it already passed any potential security audits for the beacon chain. 
– Maybe I miss something, not sure what the "significant complexity" is about.

Option 2:
– This may be limiting design space, if regular message signatures also should be moved over to SSZ at some time.
– This also ignores the fork problem, as in, other chains that may use type 3 for a different transaction format.

Option 3:
– Seems to delay the problem instead of addressing it.
– Why even have the SSZ network presentation

**etan_status** 09:50
Also, EIP-6493 not set in stone, there could be solutions between "option 1" and "option 2" that forgo some of the elements as well

**etan_status** 10:17
https://ethereum-magicians.org/t/eip-6493-ssz-transaction-signature-scheme/13050/8?u=etan-status
Replied to lightclient as well

**g11tech** 10:27
I think w.r.t. the chain replay, it was discussed that a simple prefix encoding the chain genesis might be useful instead of just a tx type prefix rather than going CL compute signing root, basically sans any fork info so that even non-upgraded  (hardware) wallet signatures can be easily upgraded on the fly

**etan_status** 10:37
so, instead of signing `hash_tree_root(tx, chaininfo)`, it would be signing `chaininfo || hash_tree_root(tx)`?
if it has a display, the chaininfo needs to be sent anyway for user verification (ledger show signed chain ID if non-1 for example).
if it doesn't have a display, the signing wallet could send the overall `hash_tree_root(tx, chaininfo)`

**yperbasis** 12:51
IMO EIP-6493 complicates things unnecessarily. Even with the current EIP-4844 spec it's not possible to have the same serialization of a type-3 transaction between SSZ and RLP. SSZ-serialized transaction starts with little-endian uint256(chain_id), i.e. 010000000... for mainnet. RLP-serialized transactions cannot start with 01.

**yperbasis** 12:54
So I'd rather leave EIP-4844 as is.

**roberto.bayardo** 14:31
Re "significant complexity" I guess that's subjective,  but IMO there's a lot of cognitive load in just interpreting the 6493 doc compared to the brief descriptions of the other approaches.  If that extra load isn't providing significant value (and I don't have a strong opinion on that yet) then it doesn't seem worth pursuing.

**roberto.bayardo** 14:33
And I didn't imply the options to be the only ones, those were just the ones that were discussed on the call.  Option 2 was only alluded to without a concrete proposal, I tried to make it more concrete in the doc.

**roberto.bayardo** 14:48
Re option 2: _"– This also ignores the fork problem, as in, other chains that may use type 3 for a different transaction format."_

I believe this risk would only be there if they introduce another type-3 SSZ transaction without the chain id appearing in the same position as the blob-tx format or is there another case I'm missing?

**roberto.bayardo** 14:52
It does sort of feel we should move chain-id out of the raw tx and make it part of the signing envelope though.   But maybe there is more to chain id being within the transaction than replay protection?

**yperbasis** 14:55
Chain ID is already effectively part of the signing envelope because its little-endian encoding is the first 32 bytes of SSZ-serialized transactions.

**roberto.bayardo** 15:01
Right but why not make it explicitly so?  If it's not useful for anything but tx-replay it should be part of the signing envelope not the tx itself, just like the tx-type byte.

**roberto.bayardo** 15:04
e.g. for option 2 we'd remove chain_id from the tx itself and have the following signing envelope:
```
class TxSigningData(Container):
    tx_type: Bytes1
    chain_id: Bytes32
    object_root: Root
```

For current Keccak/flat style sheme we'd remove chain_id from the tx itself and instead sign:

```
keccak([tx_type_byte] + uint_to_bytes(uint32(chain_id)) + ssz.serialize(tx.message))
```

**g11tech** 15:13
I think the real protection for fork domain based signings root is from the `forked chains` having same chainid like ETHW, to protect a user's tx on a chain like that to be played on here 

But i think we do not care about that and force a user to choose a canonical chain?

**roberto.bayardo** 15:15
Good point, comes back to Etan's question around what kinds of situations do we want to protect against. EL is already vulnerable to bad actors who fork without a new chain id. Do we want to fix that?

**g11tech** 15:15
else i agree, chainid already part of signing root and tx type prefix also in it already takes care of within chain replay (change prefix and try to run tx as a different type would not work as sig would not match)

**g11tech** 15:16
my feeling is we do not, since forkID based signing root calculation was previously rejected?

**bridge-bot** 15:16
<timbeiko> > <timbeiko>  FWIW, ETHW ended up changing the chain ID. I think we have pretty strong consensus in the community that not doing so is pretty reckless. (re @sharded_data_bot: <g11tech> I think the real protection for fork domain based signings root is from the `forked chains` having same chainid like ETHW, to protect a user's tx on a chain like that to be played on here 

But i think we do not care about that and force a user to choose a canonical chain?)

**etan_status** 16:25
That's not how SSZ works. The beginning is an offset table, as there are variable-length fields inside.

**etan_status** 16:26
Yes, but SSZ doesn't necessarily encode the chain ID to the same location for all transaction types. It depends on what layers are variable-length or not.

**etan_status** 16:26
That's good feedback. I can update 6493 to be briefer. For example, using distinct domains across CL and EL is not strictly required, as CL signatures currently use BLS, and EL signatures currently use ECDSA, so there is no conflict potential at this time.

**etan_status** 16:28
The chain ID isn't actually required, as long as it is being signed (as part of the mixed in data). However, having it there in the payload ensures that messages with incorrect chain ID can be dropped without having to do the more expensive ecrecover (and then discovering that the signer has no balance)

**etan_status** 16:32
Well, it's not a security feature for protecting against malicious intent. More a fix for unintentional coincidental changes. People should be able to propose new transaction types without having to worry about the offset where a chain ID gets serialized. I think, as for forks, it should be good enough to mix in chain ID and genesis hash. The fork version I guess we can drop without losing something significant

**etan_status** 16:33
Unless different type 3 transactions from different networks have the chain id in the payload at different locations, that would work. Mixing in the chain ID into the signing root ensures it's always at the same location

**etan_status** 16:34
Oh, do you have a source for that? Would be interesting to read on it

**g11tech** 16:42
thats something <@543900561460822016> mentioned in call if my understanding is correct

**g11tech** 16:45
I do agree adding chain-id prefix is a simple solution that doesn't tax brain cycles for security analysis

**g11tech** 16:50
but the problem is a "rogue chain" could design tx serialization any which way it wants that can conflict with ours

**g11tech** 16:51
what we should be concerned about is if it conflicts with  serializations in our span of chain ids

**roberto.bayardo** 17:27
Right, which is why i like the idea of moving chain-id into the top section of the signing envelope which presumably would only have fixed-sized fields.

**roberto.bayardo** 17:29
One more thing: I also still like your idea of having the signature in the blob tx be opaque 65 bytes rather than the v,r,s split <@881905303011086387> but we didn't have time to discuss it on the call.

**roberto.bayardo** 17:32
One catch of moving chain-id out: you could no longer validate a signature without the chain & block context (which is how you would then derive the chain-id to validate)

**inphi** 17:50
are there actual cases where this would be a problem?

**roberto.bayardo** 17:53
Not that I can tell, but just putting it out there.

**roberto.bayardo** 17:54
I now have sections in the doc on the chain-id location issue as well as whether to move to an opaque signature format.

**roberto.bayardo** 17:55
https://hackmd.io/nz-IqXLPQ-yahFPFlPl62A

**mariusvanderwijden** 20:13
So I might derail the conversation a bit, but I'm not sure if ssz-ing the blob transactions is beneficial.
Since we only use the encoding format and not the hash-tree-root, the format is basically useless for proving the data in the transaction.
Using SSZ for blob transaction is kinda seen as a stepping stone to get full SSZ transactions in, however we arrived at a point where we know that full SSZ transaction root will take a longer time to get right. This kinda poses the question if it would be more beneficial to pause 4844 until we get full SSZ roots. My personal answer to this question would be a hard no. 

So the way I see it using RLP to encode Blob transactions has the following drawbacks:
- Less momentum for getting SSZ into EL
- A bit of coordination for updating the implementations

But also the following advantages:
- Way less complex code
- Trusted and Well tested RLP libraries (see recent SSZ bug)
- Easier for wallets and downstream projects to support
- Migration to full SSZ txroot is cleaner (no need to special case SSZ(Hash(SSZEncode(tx)) only SSZ(RLP(TX)))

cc <@881905303011086387> <@898563924440543283> <@543900561460822016>

**roberto.bayardo** 21:14
Yes, this is another option, one I was hesitant to list in my doc but did bring up in the Monday client dev's meeting.  That said it feels like we're close to figuring out an idiomatic SSZ approach for transactions in the EL (options 1 & 2 from the doc).     Plus most of the benefits of a full SSZ txroot would be lost if we didn't have SSZ txs (ability to prove over tx subfields for example).

**etan_status** 22:10
Sure, and if that's a problem, e.g., one wants the ability to quickly reject invalid chain id in the mempool, could just put it in both places. But that doesn't help in case of a spamming attack (as they could just use correct chain ID), and without it being an attack, there's not lots of traffic with invalid chain IDs on devp2p I guess?


### 2023-05-03

**inphi** 00:25
nodes with invalid chain ids get booted out real quick during peering. Unless they're being malicious about it.

**yperbasis** 07:21
That's not my reading of the spec. chain_id is a fixed-length type (uint256), so it will be serialized directly instead of an offset.

**yperbasis** 07:24
Yes, I agree. At this stage it makes more sense to use RLP for blob transactions.

**yperbasis** 07:26
On second thought, we have a normalized transaction base class in the code, so I'm slightly against dropping optional `to`.

**hsiaowei** 07:50
FWIW, CL parses SSZ serialized blob tx to get `blob_versioned_hashes`: https://github.com/ethereum/consensus-specs/blob/dev/specs/deneb/beacon-chain.md#tx_peek_blob_versioned_hashes

Using RLP-serialized blob tx means introducing some RLP deserialization logic + big endian decode in CL.

**etan_status** 07:57
The `BlobTransaction` container is variable-length, so there is an additional `45000000` act the beginning of `SignedBlobTransaction`. Then comes the signature, as it's fixed length in case of the blob transaction, then comes the `BlobTransaction` with the chain id

**etan_status** 08:00
Example EIP-4844 transaction (without the blob):

```
034500000001a062837a62c4a11b53b935689626fb5963c728d263b968befa1e756a60acca74de1c446dff9f2e8a7bd160a048b3fff2b175a9249c19db03b1a8585bc9ee3b7539050000000000000000000000000000000000000000000000000000000000002a00000000000000153f141810000000000000000000000000000000000000000000000000000000153f1418100000000000000000000000000000000000000000000000000000000852000000000000c00000004de640bb00000000000000000000000000000000000000000000000000000000d5000000d50000000000000000000000000000000000000000000000000000000000000000000000d500000001d8da6bf26964af9d7eed9e03e53415d37aa960450190be472a05e72a4ae3ee7d166cc1e17defa2ae9c62d7b773833d632ebc9667
```

**etan_status** 08:01
we can just put the chain id into the mixed-in part (not part of the serialized transaction, but just part of `compute_sig_hash`). this way, it doesn't matter if it's in the payload or where it ends up being located

**yperbasis** 08:03
But when we sign, we sign BlobTransaction rather than SignedBlobTransaction. So there's no offsets in the beginning.

**etan_status** 08:05
yep, but when you parse the tx it's a SignedBlobTransaction 🙂 so if there is a type 3 of different SSZ schema on another network, there's the issue (as long as there is only the single type 3 schema from EF, all's fine anyway)

**yperbasis** 08:06
My point is that EIP-6493 tries to solve a problem that does not exist.

**etan_status** 08:08
yes, replay protection is only relevant when considering non-EF networsk

**__flcl** 08:09
Sounds logical, because after all blob txs themselves are important to have in next update. And the new encoding does not help to bring the update faster.

But we gained a lot of experience with SSZ and merkleization. And it does not seem good to decline that effort without a good attempt to define clear 2 step SSZfication

**etan_status** 08:14
(Also, keep in mind that SSZ serializes chain ID as little-endian full-width while RLP uses a big-endian varlength format)

**yperbasis** 08:16
So mainnet chain id is serialized in SSZ as 01000000.... It's not possible for a RLP transaction to start with 01. Thereoretically there could be clashes in type-3 transactions between non-mainnet networks. But to my mind we're trying to solve an increasingly theoretical and irrelevant problem.

**etan_status** 09:22
Implemented the feedback, https://github.com/ethereum/EIPs/pull/6979 — hope it's less convoluted now

**.vbuterin** 10:24
ok I'm in the process of reading https://hackmd.io/nz-IqXLPQ-yahFPFlPl62A

**.vbuterin** 10:24
> it brings significant complexity into the EL that may have made sense in the CL but may not provide value for this purpose (e.g. forkid as part of the domain)

**.vbuterin** 10:24
Is there a good summary of this concern?

**.vbuterin** 10:30
The thing that worries me about these "let's not do SSZ right now because it adds complexity" proposals is that they seem to kick the can down the road and potentially leave us in a state of having two serialization algos, not actually getting the benefits of having generalized indices for anything, etc etc, for a very long time. *That* is the problem that to me EIP-6493 is trying to solve.

**.vbuterin** 10:31
In general I think proposals should be judged by "complexity of the thing as a whole" at least as much as "complexity of the deltas from present-day codebases"; L2s and ZK-EVMs are good examples there

**.vbuterin** 10:32
And so there's value in front-loading more  format changes to before when L2s and ZK-EVMs get entrenched, so that L2s and Zk-EVMs never even have to implement the old stuff

**.vbuterin** 10:32
Is it accurate to say that option 2 is very similar to option 1, except we're basically introducing two different ways to compute a sighash, one that includes a `fork_version` (for CL objects) and one that does not (for EL objects)?

**.vbuterin** 10:33
intuitively that does seem not-that-bad if it alleviates people's concerns

**g11tech** 10:39
I think one concern with sig_hash to be ssz based was backward compatibility with hardware wallets (that might or might not be upgraded), else option 2 with sig_hash replaced by the keccak based should be good enough?

**g11tech** 10:40
(basically option 3 )

**bridge-bot** 10:41
<adietrichs> hm, don’t we basically only expect L2 sequencers to send blob txs? presumably they’ll do that exclusively from hot wallets, no hw wallets involved

**bridge-bot** 10:56
<vbuterin> Post-4844, the explicit goal is that all new tx types would be SSZ-based

**bridge-bot** 10:57
<vbuterin> So hardware wallets would have to keep making old-style txs

**bridge-bot** 10:58
<vbuterin> The way that we can eventually remove RLP from the spec is, whenever we do the account abstraction EIP that allows EOAs to become smart contract wallets, they can choose to use smart contract code that can compute a sighash by constructing and hashing an RLP encoding

**bridge-bot** 10:58
<vbuterin> And at some point EOAs can be phased out and that switch can be made mandatory somehow

**g11tech** 11:02
If we are making a breaking change here onwards, then the original CL style domain based sig hash sounds just fine, and hardware wallets will get a leadup time to upgrade their algos for eventual transition (or for fund displacement to new wallets)
cc: <@543900561460822016>

**g11tech** 11:03
(or option 2 if we don't care about expiring messages on forks)

**g11tech** 11:08
Argument about not expiring txs on forks was: someone signing and storing a tx to be transmitted at (much much) later point. not sure what are the relevant use cases for that

**etan_status** 11:18
Do we know what hardware wallet has the problem? Do they just receive 32 bytes to sign? Then it's not an issue. Do they receive the full tx to display details on the screen for verification? Then the wallet needs to know about all signable tx types anyway (and yes, it needs sha256 support in that case)

**etan_status** 11:18
The signature itself is still ECDSA(32 bytes)

**etan_status** 11:20
Also, no existing functionality is broken for hardware wallets. It's just that blob transactions may need a sw update to the device. If that's not possible, what worked before still works

**g11tech** 11:23
tbh, i am just recollecting the points put forward that day, and more or less i agree with you. I think real remaining issue is: include fork domain (original option) or not (option 2)

**etan_status** 11:25
Ah, okay, thanks for relaying that info from the call. Fork domain is only needed in case we want to deprecate transaction types and replace them with a new meaning (to invalidate an old version). Not necessary for transaction signatures, so I removed that aspect in https://github.com/ethereum/EIPs/pull/6979 — it's very close to option 2 now (with chain ID in the mix-in, instead of the payload — but if people don't like that I can move chain ID back into the payload)

**g11tech** 11:28
I think, we shouldn't be any stricker than need to be (anyway domain based expiry can be introduced at later forks since anyway previous fork signed txs would go invalid), so option 2 is good, will checkout 6979

**g11tech** 11:39
i think post PR: 6979, the signature scheme should work just fine, however would leave it to other EL devs to express their opinion

**bridge-bot** 12:13
<EdFelten> > <EdFelten>  L2 sequencers will sometimes send non-blob txs, either because the blob space is full at the moment, or because the L2 is having lower traffic and wants to post a smaller batch rather than waiting to accumulate a full blob of data.  (Also some sequencers will post transactions for purposes other than posting calldata.) (re @adietrichs: hm, don’t we basically only expect L2 sequencers to send blob txs? presumably they’ll do that exclusively from hot wallets, no hw wallets involved)

**timbeiko** 13:19
Right, I think the question is whether the incremental move to SSZ now with 4844 actually brings value, or if it’s better to just do a full transition all at once “someday”. 

Realistically, though, it’s unlikely that a “full transition to SSZ” ends up at the top of our priority list when competing with other major features, so maybe a piecemeal one is the only short term viable path

**lightclient** 14:51
pretty sure hw wallets construct the sig hash themselves (this is how you "know" what you're signing when the hw wallet shows you the to address, value, etc

**lightclient** 14:55
There isn't really a clear proposal for eradicating rlp completely - how do we eventually get ride of rlp sig hash of the 3 tx types we currently have? Right now it seems like the most likely thing that happens is we introduce ssz, get no real benefit from it, and are never able to fully transition to rlp. I would prefer we have a clear path to full SSZ migration and commit to making it a priority first before we start add pieces of ssz. It's very likely we add some ssz and have to change it anyways or it otherwise constrains our future possibilities

**lightclient** 15:51
also, example of us thinking we’re being forward compatible- in 2718 we treat the data after the tx byte as “opaque” so that we can support other formats in the future, but it turns out that we were relying on the assumption that tx hashes would always be flat. we didn’t very well consider that HTR is the idiomatic way of ssz hashing and it is not clear how to reconcile 2718 and ssz txs nicely

**roberto.bayardo** 16:45
looks great to me.

**roberto.bayardo** 20:12
_And so there's value in front-loading more  format changes to before when L2s and ZK-EVMs get entrenched, so that L2s and Zk-EVMs never even have to implement the old stuff_

This benefit may be under-appreciated.  If we do go with SSZ in 4844 as planned, would be great to get a 1559-style 0-blob SSZ tx type that would allow for this soon after.

**mariusvanderwijden** 20:27
The problem is that 4844 style transaction will not be compatible with the future ssz tx types, so everyone will need to support three encodings: rlp, hash of ssz, ssz-tree-root. I'm all for getting a full ssz tx type (and a full ssz blob tx type) in after 4844 together with the full ssz tx root. It feels to me like we're about to introduce this weird encoding for one tx type for ~6 months until we have to change it all again for full ssz

**lightclient** 20:38
agreed, i'm not against moving to ssz i just want to do it the right way and i don't think we can know that until we actually make the plan for a full transition

**roberto.bayardo** 20:41
It's hard to say with certainty whether we've missed something, but 6493 is now in a pretty good state with respect to the objections raised so far, IMO.    I don't quite understand this:  _"The problem is that 4844 style transaction will not be compatible with the future ssz tx types"_   Can you elaborate <@360491619402776577> ?

**timbeiko** 21:58
FYI, here's the recording of this week's call: https://youtu.be/M2pYYEtM3Gw

**timbeiko** 22:05
I _think_ Marius's point is that if we aren't certain about the long term direction we want for SSZ on the EL today, then it's likely whatever we do with 4844 gets changed in the future, as we come to consensus that we want to do something different for SSZ. 

In that case, then it's probably better to stick with RLP now, because we'll only ever have two encoding schemes (full RLP and full SSZ) and a single RLP -> SSZ transition. 

In other words, if we do SSZ for 4844, but then decide to go another direction as part of an "EL SSZ Overhaul" in the future, then we have three encoding types: RLP, 4844-SSZ, and Overhaul-SSZ, which might include changing 4844-SSZ.

**inphi** 22:07
By Overhaul-SSZ, do you mean something quite different from EIP-6493?

**inphi** 22:08
The proposed ssz transaction signing seems compatible with future ssz tx designs. Given that blob transactions are already special, I don't think we should be worried about keeping blob txs inline whatever design we decide to use for transactions in the future.

**timbeiko** 22:24
I will let Marius and/or Matt answer this one 😛

**lightclient** 22:42
EIP-6493 is simply a hedge against a future where everything is ssz. It alleviates the need to figure out how to migrate the blob tx type from rlp signing to ssz signing. IMO it is more of a side quest. EIP-6404 (that suite of eips i guess) where we convert all txs, receipts, and withdrawal accumulators to ssz is more of the overhaul i'm thinking

**lightclient** 23:17
this is kind of what it would look like if 4844 was RLP: https://github.com/ethereum/EIPs/pull/6985


### 2023-05-04

**g11tech** 05:33
But would 4844-ssz tx require refactoring (and what) in all ssz future?

**etan_status** 06:37
Hm. There's also the "transaction-in-a-bottle" thing, where someone may have a type 0 tx pre-signed.

Could a zk proof for these be done by splitting it up into two parts:
1. Create a proof that it was validated, and correctly converted to a normalized form according to whatever the latest hash format is (SSZ, Poseidon, whatever)
2. The zk-evm itself only takes those normalized txes as input
3. (Optional) New TXes can be constructed in the preferred format directly to avoid step 1 (and could be prized cheaper to push adoption and have a deprecation path for those old-style txes that need conversion?

I'm wondering, if those ZK-EVMs operate on the raw signed transaction (using their original implementation), or whether they should operate on a pre-processed version (similar to EIP-6404 currently) that already extracted the signer and the contract destination address (for CREATE tx).

We could add zk commitments to the EIP-6404 object as well, multidimensional fees and create2 can be extended with another field, only the encrypted transactions would need a separate tree (similar to deposits / withdrawals). And then, have ZK only operate on a single type instead of having to fold together proofs or do recursive proofs to cover all cases.

Note, my zk knowledge is relatively limited, still, but would be curious about your thoughts on the roadmap there.

The original representation only really matters if we try to align it with its post-block inclusion form (e.g., the union approach). But I still see the problem there that it doesn't work too well for old-style transactions, and also doesn't work well if the post-block inclusion form is changed, e.g., to a zk friendly hash algo, without creating even more tx types (that the signer doesn't even necessarily care about).

**etan_status** 06:40
also, step 1 is only necessary when building blocks. for historical sync where block headers are known, could have only a single form (EIP-6404 style) that solely depends on the corresponding fork.

**etan_status** 06:42
Essentially, what's the mempool format doesn't matter too much in that case, as all the nice properties that clients may want (proofs for individual fields, zk friendly hashes, commitments to tx signer, tx id, and contract destination, and so on) can be added retroactively in step 1

**lightclient** 13:38
>  it is almost a certainty that either i) we have to change something about it [4844 ssz] in the future (defeating the purpose a bit) or ii) we are unnecessarily constrained when we do decide make the full transition to SSZ.

**hsiaowei** 16:41
draft CL spec change for the de-sszify situation: https://github.com/ethereum/consensus-specs/pull/3345

**etan_status** 19:49
Wondering if we should try and set up a meeting around Edcon to discuss SSZ? 
<@543900561460822016> <@273808422753796097> and anyone else interested, would you be around there?

**lightclient** 19:51
i am thinking of coming yes


### 2023-05-05

**timbeiko** 17:05
First pass at updating the 4844 checklist: https://github.com/ethereum/pm/pull/775

<@892053833121923094> <@360491619402776577> the testing section feels pretty bare bones, let me know if there's anything you think should be added. 

Open to suggested additions from anyone else as well 😄

**marioevz** 17:19
I'll open a PR to your branch with the updates if that's ok.
When do you plan on merging it?

**timbeiko** 17:32
I can either merge it now and we live with an imperfect master for a few days, or wait until your PR is ready and merge it all at once - no rush!

**timbeiko** 17:34
we're already living with an even-less-perfect master 😛

**marioevz** 17:35
Got it, I can open a new PR to main just for the testing updates to the checklist, to not block your PR 😄

**timbeiko** 17:41
Sweet, will merge mine now then 👍

**marioevz** 22:02
<@552133098075193354> <@360491619402776577> Added a PR with testing tasks for 4844: https://github.com/ethereum/pm/pull/777
Feel free to comment !

**timbeiko** 22:03
amazing, thanks! will let others chime in and merge Monday if no comments 🙂


### 2023-05-09

**lightclient** 12:37
https://github.com/ethereum/EIPs/pull/7001


### 2023-05-10

**__flcl** 07:52
Hi everyone! In case we agree on SSZfication of all types of transactions, their hashes and tx root. Do you guys feel it's possible to implement it in Cancun and is enough as the first step of bringing SSZ to EL side?

**yperbasis** 16:07
`calc_data_fee` is called on parent, right? (Similar to how `get_data_gasprice` is called on parent). Here's a PR to amend a small inconsistency in the definition of `calc_data_fee`: https://github.com/ethereum/EIPs/pull/7008

**lightclient** 16:34
I think not having a go SSZ library that takes arbitrary interfaces (like our RLP library) has slowed us down a lot on trying to implement different SSZ ideas. We don’t like fastssz much, so that is a big issue for us. Also agreeing on the ssz format is proving to be quite difficult

**jgm** 16:52
Think that prysm used to have something like this, but it was slow, hence fastssz.  Certainly for the scale of the production environment and number of items that have to be hashed, having dedicated code for each struct is pretty much a must-have rather than anything that relies on reflection or the like.

Understand that it may slow down prototyping, though.

**lightclient** 17:39
yeah that is probably the case, but we'd like to cross that bridge when we get there! also just having a general purpose ssz library is useful for all kinds of other reasons

**roberto.bayardo** 20:33
<@552133098075193354> has queued up several 4844 topics for tomorrow's ACDE. https://github.com/ethereum/pm/issues/768
🙏


### 2023-05-11

**bridge-bot** 16:39
<adietrichs> I am a bit concerned about the implications of the blob hash verification change on EL sync trust assumptions. Basically, if we make the equivalence of tx blob hashes in the EL payload and blob hashes from the CL blobs an ephemeral check during normal EL/CL communication, there is no way to repeat that check during EL full sync (where it syncs directly from EL p2p). So a malicious validator majority could now trick a new user into ending up on an invalid chain, even if doing both CL and EL full sync from a valid weak subjectivity checkpoint. I think this is why we originally rejected that approach a year ago. If we really prefer this approach, the blob hash list should be committed to in the EL block header (where it can be parsed by both CL and EL, and is persisted and checked during EL-only sync)

**bridge-bot** 16:40
<adietrichs> as far as I know, currently we still have the invariant of “if I run both CL and EL sync with a valid weak subjectivity checkpoint, I cannot end up on an invalid chain”. Would be bad to break that imo


### 2023-05-12

**m.kalinin** 12:28
By design it is not an EL check, thus, switching validation from pure CL to an Engine API call shouldn't change any assumption.  Either way CL won't run this check for blocks before the checkpoint it has started from


### 2023-05-15

**asn_d6** 10:21
<@792822129019584562> hello! i merged EIP PR #6610 without addressing hww's concerns for the sake of progress. Any chance you could make another PR synchronizing further the EIP-side with consensus-specs (i.e. addressing Hsiao-Wei's comments)? Thanks!

**g11tech** 10:21
sure, will look into it

**asn_d6** 10:22
thanks!

**lightclient** 12:04
Would be nice to accept these during the call:
* https://github.com/ethereum/EIPs/pull/6985
* https://github.com/ethereum/EIPs/pull/7001

**m.kalinin** 12:09
An 6985 related change to the Engine API is here https://github.com/ethereum/execution-apis/pull/407

**timbeiko** 13:13
Added all those to the agenda!

**timbeiko** 13:14
And, on that note: 4844 call today at 15:30 UTC! 
Agenda: https://github.com/ethereum/pm/issues/772
Zoom: https://ethereumfoundation.zoom.us/j/88332629239?pwd=YmNpVVpaVy93RXhOTS9DYmNtWGtLdz09

**hsiaowei** 16:44
New CL spec draft that uses `engine_newPayloadV3` to pass `versioned_hashes` to EL for validation: https://github.com/ethereum/consensus-specs/pull/3359


### 2023-05-16

**timbeiko** 01:10
Recoding of today's 4844 call: https://youtu.be/IckYm8ZXZtE

**lightclient** 09:30
here's the updated PR for no creation: https://github.com/ethereum/EIPs/pull/6386

**g11tech** 18:28
continuting big endian discussion from yesterdays call:
it was mentioned that custody game requires the CL to interpret blob data as field element and not just a chunk of data.
The only thing i can see as per my current understanding of the custody game (courtesy https://github.com/ethereum/consensus-specs/issues/568)  is computing `C[i] = mix(rk[p], D[i])`, but `mix` function could be as simple as `sha` not requiring `D[i]` to be a field element.

so in essense for CL blob is just data, erasure coding can be supplied by underlying crypto lib. Let me know if my understanding is correct (disclaimer: I concede that  i have just started to look into it so can this could be a naive question or my understanding very primitive)


### 2023-05-17

**g11tech** 13:52
created a PR for cleaning up network payload references https://github.com/ethereum/EIPs/pull/7038


### 2023-05-18

**ralexstokes** 21:10
can someone help me understand how blob rate-limiting works at the EL right now?

i only see a per-transaction limit but i thought we wanted a hard cap per-block within the execution layer

nothing is stopping me right now from making a block with say 10 transactions with 4 blobs each

there separately happens to be a hard cap at the CL but i figured if anything the EL should be driving this and the CL should just verify

**ralexstokes** 21:16
hmm looks like this is specified here: https://github.com/ethereum/EIPs/pull/6583

happy to work w/ <@415548822983278593> to get this merged unless someone feels the current state of things is fine

**bridge-bot** 21:17
<adietrichs> > <adietrichs>  There are several small things like that that the PR clarifies, so probably a good idea to get it up to date & merged (re @sharded_data_bot: <ralexstokes> hmm looks like this is specified here: https://github.com/ethereum/EIPs/pull/6583

happy to work w/ @ansgar.eth to get this merged unless someone feels the current state of things is fine)

**bridge-bot** 21:18
<adietrichs> My understanding is that all client implementations are already correct though, so this is about bringing the EIP itself in line with that.

**inphi** 21:18
not sure what changed but the EIP used to specify a maximum number of blob commitments per block.

**ralexstokes** 21:34
i think that got dropped while we were trying to decide on allowing 0 blobs in this txn type or not

either way, the cleanest thing to me is that we just have some amount of per-block data gas (that determines a per-block cap) and everything else flow through that

if client mempools have per-txn limits that is up to them

**timbeiko** 21:40
Does this imply you could create a transaction with more blobs than the block data gas limit? If so, then it's on clients to deal with that in their mempool however they see fit? 

That _seems_ best, given we'll likely raise the blob count in the future, and so you can imagine previously invalid txns becoming valid once that happens?

**ralexstokes** 21:42
the EIP gives a hard cap per-txn, but not per-block

**ralexstokes** 21:43
if anything we should have a per-block limit and clients should be free to have a per-txn limit but that can be a local policy for their mempool


### 2023-05-22

**__flcl** 11:35
Blobs are RLP again, network form can be optimized a little:
For example
> blobs - list of blob where blob is a list of BLSFieldElement
Which means it is an array of arrays of arrays

Can we have blobs as just array of all blobs?
- fewer bytes,
- simpler to pass in engine_newPayloadV3; 
- the same is it will be in the future(in case we try SSZ again)

Can be applied to proofs and commitments too

**__flcl** 11:35
Wdyt guys?

**__flcl** 11:37
OK if BLSFieldElement can have dynamic length it allows to save some length

**g11tech** 11:37
each blob is flat vector i think

**g11tech** 11:38
so blobs => array of bytes array

**g11tech** 11:39
however wouldn't prefer to flatten further

**__flcl** 11:41
At least like that 👍

**g11tech** 11:41
but would want network transaction to change to: `[tx_payload, blobs, commitments, proofs]` (https://github.com/ethereum/EIPs/pull/7038) rather than current `[tx_payload, kzgs, blobs, kzg_proofs]`

**g11tech** 11:41
i.e. blobs first then commitment s and proofs rather than blobs in middle of commitments and proofs

**g11tech** 11:42
if this isn't clear may be we just PR a clarification to EIP?

**g11tech** 11:42
have been operating under assumption that blob is flat

**__flcl** 11:42
Yeah, can be a small addition to your pr or like that

**g11tech** 11:42
ok i can update a clarification into it

**__flcl** 11:43
Thanks!

**g11tech** 11:48
does this look good?```diff
--- a/EIPS/eip-4844.md
+++ b/EIPS/eip-4844.md
@@ -275,7 +275,7 @@ rlp([tx_payload, blobs, commitments, proofs])
 Each of these elements are defined as follows:
 
 - `tx_payload` - standard EIP-2718 blob transaction `TransactionPayload`
-- `blobs` - list of `blob` where `blob` is a list of `BLSFieldElement`
+- `blobs` - list of `blob` bytes where each `blob` is  `BLSFieldElement`s flattened in `big endian`
 - `commitments` - list of `KZGCommitment` of the corresponding `blobs`
 - `proofs` - list of `KZGProof` of the corresponding `blobs` and `commitments`
 
```

**g11tech** 11:49
or: ```
- `blobs` - list of `blob` bytes where each `blob` is  `BLSFieldElement` list flattened in `big endian`
```

**__flcl** 11:50
Sounds good

**g11tech** 11:52
updated

**g11tech** 11:54
could you review the PR: https://github.com/ethereum/EIPs/pull/7038 cc <@159152274659082240> <@898563924440543283> <@543900561460822016> <@552133098075193354> <@277500722655002624> ...

**__flcl** 11:58
I cannot review, but lgtm. Could you add more details (maybe reasoning) to the PR for the `reorders the network payload to...` point?

**g11tech** 12:30
https://twitter.com/Gajpower/status/1660622342098149382

**roberto.bayardo** 18:40
<@792822129019584562> <@543900561460822016> should we be using "destination" instead of "to" for the RLP destination address field name, as in 1559? https://eips.ethereum.org/EIPS/eip-1559

**g11tech** 18:47
hmm there are mentions of `to` else where as well like: https://eips.ethereum.org/EIPS/eip-2718, also `ELs` (atleast ethereumjs) use `to` field in the txs, however i am fine with updating to `destination ` with `to` 's translation to `destination` kept somewhere

**roberto.bayardo** 19:23
looks like the shift from "to" to "destination" appeared in 1559 ...  access list transaction EIP still used "To" (https://eips.ethereum.org/EIPS/eip-2930).

**g11tech** 19:23
ok, will add this update in the cleanup PR as well 👍

**roberto.bayardo** 20:34
maybe let <@543900561460822016> confirm as he may have more context.

**bridge-bot** 20:42
<gakonst> We call it `to` in ethers-rs which is strongly typed and haven’t seen any RPC server error when sending eth_sendTransaction w/ 1559+2718, so assuming this isn’t rolled out in clients as strictly `destination`?


### 2023-05-23

**roberto.bayardo** 16:55
the json RPCs use "To" even for 1559 txs... so this is just the language in the spec I guess.


### 2023-05-25

**lightclient** 09:21
not much additional context, `"to"` is how the field is referred to in all the apis and `"destination"` just comes from 1559... i used `"to"` because that is how we've always referred to it in the list-style-rlp-notation i used - we can change it if people want

**lightclient** 09:23
--
i'd like to know how other think about the fact that `excess_data_gas` is the value for the _next_ block rather than the current -- afaik this only serves to avoid adding another field to the header, but it find it bothersome that it is different than how `base_fee` is accessed.

i opened a pr exploring the difference: https://github.com/ethereum/EIPs/pull/7062

**roberto.bayardo** 14:05
thx, I'm mildly in favor of leaving it as "to" then (keeping it consistent with the code seems more useful than consistent with one outlier EIP)


### 2023-05-29

**timbeiko** 14:00
4844 Call in 90m (15:30 UTC)
Agenda: https://github.com/ethereum/pm/issues/782
Zoom: https://ethereumfoundation.zoom.us/j/88332629239?pwd=YmNpVVpaVy93RXhOTS9DYmNtWGtLdz09

**m.kalinin** 16:36
It looks smelly to me that we have to pass `null` value to `versionedHashes` param to reach backwards compatibility. If we add one more check of this kind then we will get one more `null` and so on. I have no strong argument against doing so, at least such additions makes the spec (and probably implementations, not sure) more complicated. Adhering to the single responsibility principle makes more sense to me. cc <@543900561460822016>

**g11tech** 16:38
better way to deal would be to add `version` field to V3 ~~onwards~~  (making it fixed) and push the payload and versioned inside data object (and so on future fields)

**m.kalinin** 16:43
i don't see the difference here, method parameter set can be interpreted as a data structure and particular instance of this set as an object

**g11tech** 16:44
well version has to be the fork version of the block, method param is backwards compatible

**m.kalinin** 16:58
Extending param set is backwards compatible, likewise, extending a data structure. It's more about making the spec and the validation code more complicated on EL side with a small gain for CLs. As long as at least one CL doesn't leverage on provided backwards compatibility we have to keep all versions of each method

**g11tech** 17:05
but the version field will have to be correctly passed (like `capella/shanghai` on v3) so EL can safely assume what fields should be there and not validate for rest... so json rpc call: {method:'engine_newpayloadv3', params:[{version,payload }|{version,payload,versionedhashes}}...

so EL verification code is something like switch(version){...} ... 

(removing old methods is a different issue, but this will give us a way to future extend without bumping the version)

**g11tech** 17:07
so CL will tell EL what data structure its sending without EL trying to infer it like it currently does by checking which fields have been send

**m.kalinin** 17:09
EL can infer it by parsing the `timestamp` field, this is what clients do today if they need to get this information

**g11tech** 17:13
correct, they still check if extra fields have been send and throw errors like in hive tests if withdrawals is send for v1, one is supposed to throw error ( i think), if the CL is sending a V1 version, no need to validate for extra fields (or to send them with null)

**g11tech** 17:14
so version instead of fork name, can be here v1,v2,v3 ...which can tell EL what fields to validate for and ignore rest

**m.kalinin** 17:25
why do we need this version to be explicitly send if EL can understand which fields are mandatory by parsing the timestamp?

**g11tech** 17:30
to minimize these kind of checks: https://github.com/ethereumjs/ethereumjs-monorepo/blob/master/packages/client/src/rpc/modules/engine.ts#L665:L710

**g11tech** 17:31
which i think are incorporated in hive tests as well afaik cc <@686695036733227017>

**m.kalinin** 17:33
but a client will have to check that the passed version corresponds to the hard fork (by parsing timestamp), won't it?

**g11tech** 17:34
yes correct, but it won't check if for e.g. withdrawals have been send or not if its v1 with the current expectation of such errors to be thrown

**m.kalinin** 17:38
cc <@892053833121923094> I guess

**g11tech** 17:38
its like a confirmation of what structure CL sends, but may be i am trying to solve for a different problem than you originally intended, 

but it also solves the null problem in the sense that EL won't check for null if its for e.g. v2 payload (and yes obviously the versioned hashes move inside the propery of 0th param i.e. {version,payload,versionedHashes}, so null passing is not required as it would be {version,payload}

**m.kalinin** 17:56
a structure version sent by CL looks quite similar to me to 1-1 relationship between method and structure versions

**timbeiko** 21:29
Recording of today's call: https://youtu.be/lZiotV3nNIU


### 2023-05-30

**lightclient** 09:03
rebased PR, PTAL: https://github.com/ethereum/EIPs/pull/7062

**m.kalinin** 10:52
to minimize these kind of checks https

**lightclient** 12:35
yes adding data_gas_used adds size to the header but we actually get it back by reducing the size of `excess_data_gas` 🤠  (h/t peter): https://github.com/ethereum/EIPs/pull/7095

**hsiaowei** 12:47
CL specs change for it: https://github.com/ethereum/consensus-specs/pull/3392

**marioevz** 23:12
We added test cases in hive for the versioned hash array in NewPayloadV3, which are listed here: https://github.com/ethereum/hive/blob/bc51c68d2866ae21786ee0afcc78c96c8ead2a02/simulators/ethereum/engine/suites/blobs/tests.go#L298

Feedback is welcome 🙌 

Please let us know which clients have this implemented to run these tests with them.


### 2023-05-31

**terencechain** 03:40
engine api spec update: https://github.com/ethereum/execution-apis/pull/417

**m.kalinin** 09:31
Coverage looks great to me! awesome! 🙌


### 2023-06-01

**marioevz** 13:14
Hey all, I might be missing something but I don't quite understand from the EIP what should be the RLP format that is expected in eth_sendRawTransaction for a transaction containing full blobs.
Is it `rlp([tx_payload, blobs, commitments, proofs])`?

**g11tech** 13:15
yes, thats the network format

**g11tech** 13:16
also each blob is flattened byte vector (32 byte left padded big endian field elements)

**marioevz** 13:17
Isn't it a problem for ELs to receive this format and not have the `BLOB_TX_TYPE` at the beginning to know that they are receiving a blob tx ?

**g11tech** 13:18
yes the full network tx serialized is: TXTYPE || RLP(...)

**g11tech** 13:20
this is Transaction Payload for network format, full TX as per EIP-2718 is: `TransactionType || TransactionPayload`

**marioevz** 13:23
Thanks, this makes it more clear now 👍

**marioevz** 16:48
Hey <@792822129019584562>, <@277500722655002624> and I were having a discussion about the `tx_payload` contained in the network version of the RLP, we had two different interpretations of the format from the EIP description:
```
BLOT_TX_TYPE || 
[
 string([ chain_id, ...]),
 [0xb10b,0xb10b,0xb10b] 
 [0xc000,0xc000,0xc000] 
 [0xc000,0xc000,0xc000] 
]
vs
BLOT_TX_TYPE || 
[
 [ chain_id, ...],
 [0xb10b,0xb10b,0xb10b] 
 [0xc000,0xc000,0xc000] 
 [0xc000,0xc000,0xc000] 
]
```

**marioevz** 16:51
And I guess the second one does make more sense, but what confused me to think it was the first version is that the network `tx_payload` is described as "standard EIP-2718 blob transaction TransactionPayload", and the `TransactionPayload` before is described as `rlp([chain_id, ...])`

**g11tech** 17:12
the second one is what i have implemented in ethereumjs

**g11tech** 17:13
let me look at EIP

**g11tech** 17:13
(I agree second one makes more sense)

**g11tech** 17:16
I think for clarity of semantics we should have `tx_payload_body` and a corresponding `TransactionPayloadBody`

**g11tech** 17:18
let me try doing the EIP update to clarify

**g11tech** 17:37
pls review https://github.com/ethereum/EIPs/pull/7123 cc <@892053833121923094> <@277500722655002624><@543900561460822016>

**g11tech** 17:39
good catch, we were doing `tx_payload.` references in the network section while defining it as `TransactionPayload` bytes


### 2023-06-06

**m.kalinin** 07:34
PTAL, https://github.com/ethereum/execution-apis/pull/418

**__flcl** 11:31
Can be MethodNotSupported = -32004 pre Cancun or like that, wdyt?

**m.kalinin** 17:15
Do you mean introducing a separate error code if there is a timestamp mismatch wrt a minimal hard fork supported by a method, sort of `-38005: Unsupported fork`? Method not supported doesn't sound right to me as actually method *is* supported but aren't allowed to be used for payloads of previous forks

**__flcl** 18:56
Yep, exactly. "Invalid params" do not sound for this case. MethodNotSupported seemed to be better but indeed not ideal


### 2023-06-07

**m.kalinin** 07:58
Done!


### 2023-06-08

**bridge-bot** 16:16
<adietrichs> merged the 3/6 blob throughput increase on the EL side:

**bridge-bot** 16:16
<adietrichs> https://github.com/ethereum/EIPs/pull/7154

**bridge-bot** 16:20
<hwwang> > <hwwang>  And CL side: https://github.com/ethereum/consensus-specs/pull/3410 (re @adietrichs: https://github.com/ethereum/EIPs/pull/7154)

**yperbasis** 17:10
This will be part of devnet6, right? The "Throughput" section of the EIP still says 2/4 blobs, by the way.

**bridge-bot** 17:11
<adietrichs> > <adietrichs>  Oh good catch, will fix (re @sharded_data_bot: <Andrew Ashikhmin (yperbasis)> [reply]: This will be part of devnet6, right? The "Throughput" section of the EIP still says 2/4 blobs, by the way.)

**bridge-bot** 17:12
<adietrichs> And yes, the decision was to include this for devnet6


### 2023-06-12

**timbeiko** 15:05
4844 Call in ~25 minutes 

Agenda: https://github.com/ethereum/pm/issues/795
Zoom: https://ethereumfoundation.zoom.us/j/88332629239?pwd=YmNpVVpaVy93RXhOTS9DYmNtWGtLdz09

**lightclient** 15:10
did lighthouse devs weigh in on blob count since acd last week?

**yperbasis** 15:14
It's a bit unclear from the EIP how wrapped transactions are actually encoded. It says "the blob transaction is wrapped to become `rlp([tx_payload, blobs, commitments, proofs])`" . Does it mean: A) RLP string inside the list, i.e. `rlp([tx_payload_rlp_string, blobs, commitments, proofs])` or B) list inside the list, i.e. `rlp([[chain_id, nonce, ..., r, s], blobs, commitments, proofs])` or C) flattened list, i.e. `rlp([chain_id, nonce, ..., r, s, blobs, commitments, proofs])`  ?

**lightclient** 15:15
it's B)

**lightclient** 15:16
i think there is a PR to clarify more, but i didn't quite like how it was worded and meant to update

**g11tech** 15:22
i guess this is the PR in question 😆 https://github.com/ethereum/EIPs/pull/7123

**lightclient** 16:44
Btw what is the plan for pruning blobs and how have clients implemented archiving them? Right now it isn't in the era format, so we would need to extend era?

**yperbasis** 17:32
Tx hash is derived from transaction body, not from wrapped transaction, correct?

**__flcl** 17:33
Yes. And blob versioned hashes can be used to verify the wrapper, I guess

**timbeiko** 20:56
Recording of today's call: https://youtu.be/jQ86ItkOfm0


### 2023-06-13

**ralexstokes** 01:25
suggestion: https://github.com/ethereum/EIPs/pull/7172


### 2023-06-14

**.asanso** 15:52
hi just want to raise a little concern I have w.r.t. `point_evaluation_precompile` tl.dr this is part of EIP-2537 in disguise because it expose a restricted version of pairing on BLS12-381 . My experience tells me that once an API is available people start to use in creative way so it might be useful to properly open this pairing operation to be more generic? Please see https://notes.ethereum.org/KC6d-viTRr-MV16Y9gfL-g?view in particular the Alternative solution section

**.asanso** 15:53
thoughts ?

**ralexstokes** 17:07
we'd need to change the API of the precompile but i think it is strongly worth considering given how important BLS signature verification is


### 2023-06-16

**__flcl** 09:09
We have eth_gasPrice, do we need eth_dataGasPrice (or an aggregate like eth_gasPrices)? Wdyt?


### 2023-06-19

**mariusvanderwijden** 09:52
We should change the spec to say that blocks can not contain the full blob transactions


### 2023-06-20

**ralexstokes** 23:24
i don't follow -- you mean to say explicitly that the execution block does not (cannot) have the actual blob?


### 2023-06-21

**mariusvanderwijden** 05:28
Yes

**mariusvanderwijden** 05:29
We saw some blocks on the devnet with transactions in the network format

**ralexstokes** 16:22
i do think the EIP is clear on this; and given its kind of the whole point, this was likely just an accident during development

**bridge-bot** 16:25
<timbeiko> There's already this: https://eips.ethereum.org/EIPS/eip-4844#blob-non-accessibility


### 2023-06-26

**timbeiko** 15:05
4844 call in ~25m

Agenda: https://github.com/ethereum/pm/issues/807
Zoom: https://ethereumfoundation.zoom.us/j/88332629239?pwd=YmNpVVpaVy93RXhOTS9DYmNtWGtLdz09

**timbeiko** 18:23
Recording of the call: https://youtu.be/WFwXitiwv-Q


### 2023-06-29

**yperbasis** 14:50
How are blobs serialized in RLP? Is a blob treated as a list of numbers?

**yperbasis** 14:53
(That's in EL transaction gossip responses.)

**__flcl** 14:53
Every blob is just 131072 bytes RLP string

**yperbasis** 14:54
OK, but then it should be clarified in the EIP. At the moment it says " each blob is its BLSFieldElement list flattened in big endian"

**__flcl** 14:55
Hm, there was an attempt to clarify it already, let me find the line.

**__flcl** 14:58
Oh, this is the line. `flattened` in it means exactly what you are looking for


### 2023-07-07

**lukaszrozmej** 14:02
<@360491619402776577> <@206016661470314496> would it make sense from tx pool perspective to have a way in eth68 to get a transaction without its blobs? Then if a tx is bad we could discard it and not requests the whole blobs, reducing networking?


### 2023-07-08

**perama** 07:35
Can I check my understanding of blobs wrt EVM state accesses?

1. The BLOBHASH opcode allows the EVM to read state that is already present within the block body. 
2. Each block may contain some number of blob-type transactions (max 6).
3. Each blob transaction may contain multiple blob hashes (min 1, max 6). 
4. The EVM may access blob hashes by using the index of the blob within that same transaction. 
5. Blobs from other transactions are not accessible by the EVM.
6. No blob hashes from prior blocks are accessible by the EVM.


### 2023-07-09

**bridge-bot** 20:45
<dankrad> 2 The max is on the number of blobs not blob transactions


### 2023-07-18

**lightclient** 13:57
https://github.com/ethereum/EIPs/pull/7354


### 2023-07-20

**timbeiko** 17:03
Better late than never - recording of the last 4844 call is up! https://youtu.be/vdFD5w0OIqA  cc: <@810352992674512977>


### 2023-07-23

**roberto.bayardo** 22:19
Speaking of the last call, it seemed we still lack consensus on transaction pool rules for blob transactions.  I wrote up this doc to try and outline the approaches and eventually capture what the various implementations have chosen to do.  Can the EL client teams take a look and comment / provide details on their implementations?  Thanks! https://hackmd.io/aVek93y-QmSv1mz2Agc9iQ

**bridge-bot** 22:57
<gakonst> Added <@806184091690598420> from reth who will be working on 4844 starting next week


### 2023-07-24

**karalabe** 07:40
Geth implements the rules outlined in Edelweiss, an up-to-date rundown can be found in out blobpool PR

https://github.com/ethereum/go-ethereum/pull/26940

**karalabe** 07:46
- Replacing a blob tx requires a 100% fee bump on all components
- The minimum priority fee is 1 gwei
- A replacement blob tx cannot evict already pending ones with overdrafts
- Normal and blob txs are mutually exclusive (across the entire nonce range). If on type is pooled, the other is rejected until the pool empties. I.e. you cannot replace a blob tx with a non-blob one.
- Included blob txs are kept in limbo until finality to support resurrecting back into the pool on reorgs

**karalabe** 07:46
^ to answer the questions raised in your doc about Geth

**karalabe** 07:47
Blob txs are not broadcast ever, resurrecting back into the pool may entail reannouncing them, but only to peers not yet announces, so relistically probably to noone or just a couple new peers

**karalabe** 07:48
Geth's blob pool by default is currently capped at 10GB, but should operate perfectly fine with 100GB too per our tests

**karalabe** 07:49
The storage cap is disk based, it has a more-or-less insignificant RAM hit

**karalabe** 07:52
> seemed we still lack consensus on transaction pool rules for blob transactions

Geth's implemented rules are not up for debate or consensus FWIW. I can gladly discuss any potential issues with them, but these are design choices to support the high capacity of the pool and to avoid hitting the same issues that have been plaguiging the main txpool. Happy to be made aware of flaws in my logic and course correct of course, but I don't want to lightly reconsider base assumptions.

**karalabe** 07:53
PS: Due to the consensus clients not sending us blobs with the payload, we can already not resurrect included-but-never-seen blobs. I consider that a very nasty thing tbh, but my hands are tied if CLs dont want to play ball.

**roberto.bayardo** 15:04
Thanks for the detailed response Peter, and yes I used the term "broadcast" loosely there, "reinject" is more appropriate (doc updated).

**roberto.bayardo** 15:08
(p.s.: goal of my doc isn't to re-litigate but to surface & socialize the thinking around these concerns given where things seemed to stand in the last client devs call)

**timbeiko** 15:15
Call in ~15 minutes 

Agenda: https://github.com/ethereum/pm/issues/835
Zoom: https://ethereumfoundation.zoom.us/j/88332629239?pwd=YmNpVVpaVy93RXhOTS9DYmNtWGtLdz09 

Will upload the zoom to YT shortly after the call 🙂

**lightclient** 15:19
[attachment: fetchimage.png]


### 2023-07-28

**potuz** 00:25
This should be easy for the CL, has there been a PR in the engine API repo? We could trivially send blobs on reorgs, we already have to reimport a bunch of operations

**potuz** 00:26
This sentence there seems to imply that this was discussed and rejected by CL devs, I'd like to be pointed to where this discussion happened

**jimmygchen** 00:34
Hi Tim, is the recording available?

**m.kalinin** 12:37
One of the arguments against that is `newPayload` call delayed until all blobs are received from the network

**terencechain** 13:25
This is different though. It's only on reorg. You call `newPayload` with reorg'ed blobs. Not current blobs

**m.kalinin** 14:06
I see, so it requires an optional `blobs` field in the method and a logic of traversing reorged blocks which can be implementation specific. Curious what EL client devs thinking on exposing a separate optional method for this purpose. Optional meaning that it can be a no op if a client doesn't support this feature

**potuz** 14:10
Newpayload is out of the question, but Peter's comment is about reintroducing, which is not a hot path for us, we can send blobs in the background on reorgs

**m.kalinin** 14:16
Yeah, I can see now. I am thinking that we can introduce a method to pass blobs and implement the logic after the HF and roll it out in uncoordinated fashion to avoid delaying Dencun by this additional chunk of work

**terencechain** 14:18
I'd persoanlly be favoring not worrying about delay but spend enough time and get this right before the fork

**djrtwo** 14:20
I still think this  would be an unnecessary abstraction breaking that brings dubious value

**djrtwo** 14:20
recovering blob TXs to the mempool from sophisticated users that bypassed the mempool

**m.kalinin** 14:23
I would say that if one as submitted a block transaction that for any reason is not in the justified/finalized chain then it should be re-submitted anyway. The reasons for that can be different and reorgs would be just one of them

**terencechain** 14:31
I checked how Arbitrum works today. Sequencer does resubmit reorg'ed call data tx and it won't forget about it until it has been finalized


### 2023-07-31

**timbeiko** 18:21
Sorry for the delay, here it is! https://youtu.be/Oh7oBFHBSGs 

I'm thinking that going forward it's probably simpler to straight up livestream the calls vs. record + upload them. Anyone opposed to that?

**timbeiko** 18:26
Here's the (renamed) agenda for the next one - Protocol calendar updated as well: https://github.com/ethereum/pm/issues/839

**jimmygchen** 21:02
thanks <@552133098075193354> !


### 2023-08-04

**ralexstokes** 16:30
is anyone working on blob archiving tooling?

ideally I can run a single binary and have it scrape a beacon node to store _all_ blobs

(this will be a critical piece of the availability story)

**bridge-bot** 16:31
<dannyryan> define "critical piece of the availability story"

**bridge-bot** 16:32
<dannyryan> but it's something we've talked about with some of the devops folks — make a simple tool just dumps and stores for testing, archival, etc purposes

(even though the security of DA applications does not rely on a perpetual storer)

**ralexstokes** 16:32
i have been working on some ideas in the mev-boost eco where having history of blobs is very handy (and likely required for that eco to be comfortable adopting)

**ralexstokes** 16:34
the use case would be moving the validator registrations onchain and the concern is around handling historical registrations in the event a blob expires

**jgm** 16:39
Possibly related to https://github.com/ethereum/consensus-specs/issues/3286 which is something I'd love to get back to.  I suspect that it won't become a priority for anyone though until we have bandwidth and storage measurements from testnets to decide if blobs are going to result in a significant additional barrier to home stakers or not.

**terencechain** 16:54
I can provide a prysm flag that `--stores-blob-forever`. Think you need anything else more than this?
L2 nodes that support historical syncing will likely require consensus node to have such flag too

**bridge-bot** 17:06
<dannyryan> Won't L2 nodes serve their own p2p (and store portions of a subset of L1 blobs -- their blocks) however they want?

**bridge-bot** 17:07
<dannyryan> L1 is to make such data available to avoid withholding attacks but then applications (roll-ups) should be built in ways custom tailored to their application

**bridge-bot** 17:11
<terencechain> > <terencechain>  If an L2 node wants to trustlessly sync an L2 chain outside the L1 retention window, it'll need an blob archival node to provide that data. 
This is different than today with CALLDATA (re @dannyryan: Won't L2 nodes serve their own p2p (and store portions of a subset of L1 blobs -- their blocks) however they want?)

**bridge-bot** 17:12
<ralexstokes> and also worth recognizing the CALLDATA semantics here change in a post-EIP-4444 world

**bridge-bot** 17:13
<dannyryan> The semantics don't change?

**bridge-bot** 17:13
<dannyryan> The semantics are exactly the same. You execute the block and the data is within the block

**bridge-bot** 17:13
<dannyryan> It's just a matter of if you can get that block from the p2p

**bridge-bot** 17:32
<dannyryan> > <dannyryan>  trustless wrt to what? safety or liveness?

You can trustlessly safely sync historic L2 data given a head/finalized L1 chain.

L1 does not provide a liveness guarantee on L2 historic sync. So at that point you are either going to the L2 ecosystem itself — e.g. sequencers or p2p nodes — and relying on them for liveness (not safety). Or you are going to some sort of other data provider — e.g. some service that stores all blobs and can parse your requests for what you want.  And, in both cases, there are questions to answer — do they provide blobs for all history? or do they provide states at some depth (e.g. 2 weeks) and just allow state sync [similar questions that nodes have to answer on L1]

 In any case, you are in a similar trust model (can verify safety against L1 but no liveness is on external actors). L1 is agnostic to users sync and who helps them do so.

For the non L2 specific provider — the generic blob data storer/provider, I agree that being able to set your prune period at some value > min_da_prune_period is valuable and I tihnk it natural for clients to be able to configure at any value > than the in-protocl minimum. In fact, I suspect that block explorers, academics, and others are going to want this independent of specific L2 needs. (re @terencechain: If an L2 node wants to trustlessly sync an L2 chain outside the L1 retention window, it'll need an blob archival node to provide that data. 
This is different than today with CALLDATA)

**parithosh** 17:33
Yeah we ran the idea through one or two brainstorming sessions. Landed on a simple script that calls an api and pushes to s3 using perhaps something like s3cmd to ensure easier config. Should be minimal cost to archive for a long time this way, s3 backends can also be selfhosted for those interested.

**bridge-bot** 17:33
<dannyryan> also for data providers in general, they might use L1 nodes with extended prune periods but they'll also almost certainly chuck it into more sophisticated storage structures

**bridge-bot** 17:43
<terencechain> > trustless wrt to what? safety or liveness?

liveness, safety doesn't have a retention window in this context, you can always run point evaluation precompile outside of retention window

> L1 does not provide a liveness guarantee on L2 historic sync

Yep yep agreed. Just pointing out that it's a paradigm shift vs. CALLDATA. L2 needs to adapt to this. I might be mixing L2 and L1 nodes a little bit. In many cases, L2 service historical data is really just an L2 node running a REST client and requesting an archival L1 node for historical data and serving it back to other peers

**bridge-bot** 17:45
<dannyryan> got it — you could imagine an architecture that doesn't do such a pass-through and just stores it in L2 specific node. (which seems a more sane approach given how much data might be pumped through L1 at some point...)

I certainly support clients having configurable windows beyond the default prune window

**ralexstokes** 18:05
i just mean that you can't rely on L1 stock nodes providing all history in a post-4444 world

**ralexstokes** 18:06
and i was interpreting what terence was saying as, today / pre-4444, we can rely on this fact and essentially use the full node as storage

**ralexstokes** 18:06
in addition to availability of CALLDATA


### 2023-08-06

**terencechain** 00:00
EIP4844 uses **versioned hash**: 0x01 (representing the version) followed by the last 31 bytes of the SHA256 hash of the KZG. This is for EVM and future compatibility (eg. for quantum-resistance reasons). Can we reserve 0xFF for chain-specific hash types. Example that would let L2s innovate without the danger of collision. Is there a place to spec this out?


### 2023-08-08

**bridge-bot** 20:31
<dankrad> I think that makes sense. It would make sense to reserve more than one version for this, for example 0xf0 - 0xff

**bridge-bot** 20:32
<dankrad> We can add it to 4844 or make it a separate EIP

**bridge-bot** 20:33
<dankrad> (Hmm thinking about this — what does chain specific mean though? Aren't all versions kind of chain specific? Or do we expect other chains to also use Ethereum KZG commitments, including the trusted setup?)

**potuz** 22:19
I think it's this last case, there can be L2 or L3s that can experiment with the same trusted setup without the risk of collision

**bridge-bot** 22:30
<dankrad> It's not so clear what a "collision" here means though. Really any version hash is only valuable if you know that DA was provided for it, and not on it's own. So the interesting property of the version hash is actually distinguishing different commitments *on the same* chain, and it isn't really necessary to provide different versions for other chains


### 2023-08-09

**potuz** 00:04
Yeah this sounds correct to me, I don't really know which sort of applications are in mind. It does seem like there can never be a collision

**bridge-bot** 12:01
<EdFelten> An L2 or L3 chain that used a different data availability strategy, such as an external availability service, might want to provide an additional blob type, and corresponding versioned hash type, to match the external service's API. Reserving part of the versioned hash space would allow that to happen without risking collision with versioned hash types adopted later by Ethereum.


### 2023-08-10

**bridge-bot** 13:42
<dankrad> If it's not using on chain DA, it's not an L2 :)

**bridge-bot** 13:47
<dankrad> But I can see where you're coming from. Not sure if it really achieves that much though, because the versioning byte is mainly there for the point evaluation precompile. If you are using a commitment that can't be used in the point evaluation precompile, then what is the use of it?

**bridge-bot** 14:33
<EdFelten> A different chain could extend the point evaluation precompile, to allow proofs of points against other versioned hash/commitment types. This could be backward compatible if the new types were in a reserved space.

**bridge-bot** 16:58
<EdFelten> I'd also argue that versioned hashes will probably have other uses in Ethereum in the future--and presumably also in L2/L3 systems--and it seems like a good idea to avoid conflicts in how these are defined.  This has value beyond the 4844 context.


### 2023-08-29

**erayack** 16:42
what is the status of this eip? https://eips.ethereum.org/EIPS/eip-4444

**lightclient** 17:43
it is marinating currently

**mariusvanderwijden** 18:00
We should really get it in


### 2023-09-04

**adammbq** 13:36
not an EIP4844 related sharding question. Ignore if irrelevant. I'm reading Polkadot's parachains design, it looks oddly similar to Ethereum's first sharding design. Are there connections to be made?

**lightclient** 13:58
gavin cofounded ethereum and then built polkadot - there are certainly many similar ideas at play between the two


### 2023-09-06

**icewiztt** 04:55
Can someone update the 4844 readiness checklist? https://github.com/ethereum/pm/blob/master/Breakout-Room/4844-readiness-checklist.md

**bridge-bot** 14:47
<timbeiko> I can try and give it a fresh pass! We'll be discussing 4844 testing on Thursday's call, so I'll update it after that conversation.


### 2023-09-08

**timbeiko** 16:16
Here's an update: https://github.com/ethereum/pm/pull/862 

Testing section could use some more love, but at least it's better than it was <@470292394353360896>!


### 2023-09-14

**_knarb** 14:39
hello

**_knarb** 14:39
what is the estimated resulting TPS for both L1 and L2 post-4844?

**_knarb** 14:40
i've seen conflicting answers but consensus seems to be neglible tps improvements to L1 and a ~100TPS improvement to L2 (from currently 600 to about 700/800)

**_knarb** 14:41
if thats true, how does the 100 TPS improvement come about i.e. how do you calculate it?

**bridge-bot** 18:27
<dankrad> There is no canonical way to compute TPS because Rollups can use different forms of compression. 4844 as currently suggested provides 32 kB of data per second. An uncompressed EVM rollup can turn that into about 160 tps. with compression it could be about 10x more or 1600 tps. So something like 160-1600 tps total for rollups from 4844.

**bridge-bot** 18:27
<dankrad> 4844 is mainly an economic improvement because rollups don't have to compete with L1 transactions anymore

**bridge-bot** 18:58
<icemelon> > <icemelon>  I wonder if rollups will compete with each other for 4844 blobs given that each block can only hold maximal 6 blobs? (re @dankrad: 4844 is mainly an economic improvement because rollups don't have to compete with L1 transactions anymore)

**bridge-bot** 19:01
<dankrad> actually 3 on average. Yes rollups will compete for 4844 blobs, just as they compete for calldata now

**potuz** 19:17
what' s that rollup that can get a 10x compression rate?

**bridge-bot** 19:19
<dankrad> https://twitter.com/VitalikButerin/status/1554983955182809088?lang=ms

**potuz** 19:21
I wonder if that's purely theoretical or rollups actually are getting that. I thought in practice the batch poster was getting closer to 2x

**potuz** 19:21
on non-specialized rollups

**bridge-bot** 19:29
<icemelon> > <icemelon>  true. but the 4844 storage space is more scarse than calldata size (less than half of the size), which may drive the price of data blob to higher and close to calldata price (re @dankrad: actually 3 on average. Yes rollups will compete for 4844 blobs, just as they compete for calldata now)

**bridge-bot** 19:33
<sauliusgr> 32Kb/s is much more than caldata gives now

**bridge-bot** 19:36
<icemelon> > <icemelon>  theoretically a block can hold up to 1.8MB of calldata, though avergage at about 90KB. But 4844 can only hold up to 0.75 MB per block and target at 0.375MB (re @sauliusgr: 32Kb/s is much more than caldata gives now)

**bridge-bot** 19:36
<sauliusgr> Yea, theoretically…

**bridge-bot** 19:37
<sauliusgr> The average block size is ~100kb?

**bridge-bot** 19:38
<icemelon> > <icemelon>  actually the block size should be above 100kb now. checked a few recent blocks and all above 100 kb, and some is almost 700 kb (re @sauliusgr: The average block size is ~100kb?)

**bridge-bot** 19:45
<sauliusgr> I don’t expect that blob space will be dirty cheap, but it should be less expensive than calldata. And the price of calldata should be less then it is now. So sounds like an improvement.


### 2023-09-15

**bridge-bot** 13:07
<EdFelten> One factor limiting rollup compression is that the ECDSA signatures in txs are not compressible.  That alone would limit the compression factor to around 6x in practice.


### 2023-09-26

**jimmygchen** 23:55
where are you seeing `blobs_sidecars`? I think it's `/eth/v1/beacon/blob_sidecars/{block_id}` (same as what you suggested)
https://github.com/ethereum/beacon-APIs/blob/37392ab865177ca8b9a8ace6c19e261a0a0a13ef/beacon-node-oapi.yaml#L104

**roberto.bayardo** 23:57
ah 🤦I'm looking at an old fork.

**roberto.bayardo** 23:57
I guess it used to be called blobs_sidecars at one point.

**jimmygchen** 23:57
yeah probably, we went back and forth on the path and changed it a few times 😁

**roberto.bayardo** 23:58
yep, glad it's all consistent.. I did spot this inconsistency though ,.... not sure if this one was intentional but doesn't look like it. https://github.com/ethereum/beacon-APIs/pull/362


### 2023-10-18

**elliottdehn** 21:47
Hi everyone, I'm sure this is asked a lot but do we have any idea when the first iteration of sharding will be merged? Online it says Q4 this year but I doubt that heavily.

**elliottdehn** 21:47
Is it expected to impact the tps of mainlined Ethereum transactions?

**elliottdehn** 21:49
I see that it's adding blob space for temporary storage of call-data and wondering if this is what accounts for all the gain.

I love Ethereum the technology but I fell off the bandwagon due to 13 tps being way too slow. Glad to see it's being addressed finally.

**elliottdehn** 21:49
(I know these things are hard)


### 2023-10-21

**potuz** 04:15
<@555483069038198827> didn't want to post on the GitHub issue cause it's off topic and you seem to be sure of it. I am not so sure someone might be creative and optimistically count with the majority of nodes holding some blobs. It's free to send a few more blobs than the ones with commitments in the block and rely on the majority of nodes holding them.

**potuz** 04:17
I don't claim there's free DA but also I am not so sure it's not exploitable if the proposer can force clients to keep useless data

**bridge-bot** 11:16
<dankrad> The majority of nodes holding a blob is still not data availability. But even if it were, how do you count them? How do you prove on-chain that they held it?

You could make them sign it, but at that point, you are adding a new protocol, and it would pretty much look like EigenDA.

**bridge-bot** 11:27
<adietrichs> right - the scarce thing here is not “making data available” - that you can do basically for free on the internet in many ways. what makes blobs special is that they are available in a way that is legible on-chain. so if proposers can “exploit” the network to make a few extra blobs available, but can’t prove that on-chain, all they get is a really really bad and low capacity dropbox 🙂

So the only concern I would have is whether this is in any way a griefing vector, by putting significant extra load on the network.

**bridge-bot** 11:28
<dankrad> I am not too worried about this because the vector comes at significant orphan risk cost to the proposer

**potuz** 20:09
I think it's zero risk to the proposer depending on client implementation. Currently at least the only client I'm aware of, doesn't check blob index against the block but rather against the Max so anyone proposing can add invalid blobs for free that will be propagated and not penalized by anyone. You guys seem pretty certain that this is fine but to me it looks like every 12 seconds that we don't have 6b blobs on a block, the proposer can gossip some extra data and be sure that 1) the p2p network will gossip it without any penalization and 2) clients may keep that useless data for some time. 

Now I give you that I don't know how to exploit this in any meaningful way, but it doesn't take away the fact that both of these are there and we know that anything that the network offers will be taken

**potuz** 20:11
Just to be clear: there's zero risk of orphaning if you publish your block early with 3 commitments and then submit 6 blobs


### 2023-10-22

**terencechain** 02:04
We also can impose restrictions on the beacon API's `/eth/v1/beacon/blob_sidecars` endpoint to explicitly state that extra blobs not referenced in the block should not be returned. This would eliminate most use cases for exploiting the system, such as when a proposer inserts additional blobs and then expects to retrieve them later from Infura


### 2023-10-23

**bridge-bot** 11:20
<dankrad> <@755590043632140352> The risk of orphaning comes from the additional bandwidth used by the blobs. I guess you are saying you could publish the non-committed blobs later. If this is the main worry, then a simple rule of not propagating (and discarding) any non-committed blobs *once a block has been received* would eliminate that.


This extra orphaning risk might be quite small, but I also think that any bandwidth/storage/DOS vector from this is quite small. For example, we already have a much larger vector than this through transaction gossip: You can send transactions and then cancel them (either through the mempool, or by sending them as part of a block without going through the cost. The latter is zero cost if you do it with a transaction you wanted to send anyway). Theoretically you could use these to share files etc., but I don't think it has any real advantage to just doing it through an existing file sharing network that is much more optimized for actually providing the data afterwards and also supports much larger files without the limit of having to be a proposer?


### 2023-10-26

**potuz** 15:09
<@427491045308235776> <@360491619402776577> can we get a go-kzg and geth release with the new trusted setup? people are talking about forking goerli and we can't even include the new trusted setup in develop

**mariusvanderwijden** 15:12
Will try to nudge the team for a release on monday :)

**jtraglia** 15:14
Why not used a pinned commit for geth? They merged this a few days ago:

**jtraglia** 15:14
https://github.com/ethereum/go-ethereum/pull/28383

**jtraglia** 15:18
Also, go-kzg made a new release for this too:

**jtraglia** 15:18
https://github.com/crate-crypto/go-kzg-4844/releases/tag/v0.7.0

**potuz** 15:20
Because we don't want to be releasing on arbitrary non stable commits

**mariusvanderwijden** 15:21
Every commit in geth is non stable 😂


### 2023-10-28

**ralexstokes** 16:19
small update to use the correct fn name in the EIP: https://github.com/ethereum/EIPs/pull/7932


### 2023-10-31

**__bt__** 14:31
I'm just getting into EIP-4844 and have a question about miner tips for these type 3 txs.  I see the `max_total_fee` is increased using the `tx.max_fee_per_blob_gas` but the tx's  total max priority fee still only uses `gas_used` and doesn't consider blob gas. So it seems adding a blob doesn't increase the effective miner tip. Is this intended?


### 2023-11-02

**roberto.bayardo** 14:00
yes it's intended.  You can always increase the miner tip yourself if you want your blob tx to have a higher/faster probability of inclusion.


### 2023-11-07

**__bt__** 16:01
Won't blobs increase the cost of running a validator?  Is it okay to not pay higher than non-blob fees to validators iot offset this cost?

**roberto.bayardo** 16:04
Builders are free to impose higher priority fee requirements on blob transactions.


### 2023-11-20

**tokey1475** 00:34
will solo builders have this option through ELs as well?

**potuz** 00:43
I'm not aware of rules like this on vanilla clients

**roberto.bayardo** 18:52
Geth allows you to refuse txs from the local txpool that don't meet a flag-specified minimum priority fee but I doubt anything like this would be added that apply specifically to blob txs.


### 2023-11-21

**bridge-bot** 21:43
<dankrad> It would actually make sense to impose a higher tip on blob transactions since they increase the orphaning risk


### 2024-01-17

**potuz** 15:51
<@427491045308235776> <@592004585506340885> is this implemented in go-kzg as well? https://github.com/ethereum/consensus-specs/pull/3584

**bridge-bot** 15:52
<asn_d6> that's for peerDAS

**bridge-bot** 15:52
<asn_d6> does go-kzg support peerDAS crypto?

**bridge-bot** 15:52
<asn_d6> it's not for 4844.

**jtraglia** 15:52
Yes, that's right. Not relevant.

**potuz** 16:36
Ah wrong channel? But still, this is in C-KZG, is there a reason not to have it in Go-KZG?

**bridge-bot** 16:38
<kevaundray> > <kevaundray>  It’s on the peerDas branch of C-KZG right now no? (re @sharded_data_bot: <potuz> Ah wrong channel? But still, this is in C-KZG, is there a reason not to have it in Go-KZG?)

**bridge-bot** 16:39
<kevaundray> It will be added, just not sure it needs to be added right now because that’s not needed for 4844

**bridge-bot** 16:41
<sauliusgr> probably the confusion is because of https://github.com/ethereum/consensus-specs/blob/dev/specs/deneb/polynomial-commitments.md#verify_kzg_proof_batch

**bridge-bot** 17:07
<jtraglia> > <jtraglia>  Yup, that function is only in the `das` branch. (re @kevaundray: It’s on the peerDas branch of C-KZG right now no?)


### 2024-03-01

**christopherbrumm** 14:25
Is there a way of querying all blob transactions related to a rollup? Like namespaces on Celestia

**potuz** 17:01
this is impossible if different rollups share the same blob. For larger rollups you can just look at transactions sent by their batch poster address which is public

**potuz** 17:02
Oh I see Tristan mentioned looking at the target address instead of the originating one, for Arbitrum that would be better than what I posted, not sure if this would work for other rollups though

**christopherbrumm** 17:08
Got it. But I assume both methods doesn’t ensure that all blobs are captured, does it?

**potuz** 17:14
in the case of Arbitrum you'll catch all


### 2024-03-03

**kanagwa** 01:49
We plan to add support for this feature on Blobscan API 👍

**christopherbrumm** 08:37
How are you planning to implement that in detail?

**kanagwa** 14:28
We already built a public API to query per blobs and transactions from our db. 

And now we are working on adding tags on transactions for main rollups to show on our website. As mentioned above we will tag depending on sequencer address sender.

Then our plan is to allow to filter the API request using the rollup tags.


### 2024-03-04

**christopherbrumm** 08:07
That sounds great!

How is it possible to get the sequencer adress sender of a blob? Unfortunately, it's not included in the response from `getBlobSidecars`

**jgm** 08:12
I would imagine that you obtain it from the transaction.

**christopherbrumm** 08:55
I'm currently trying to implement a crawler that loads all blobs of e.g. Arbitrum for each height into an arbitrary data destination. To achieve this, I would need to
1. query all transactions that has been sent to the sequencer inbox contract
2. query the blobs related to those transactions using `eth/v1/beacon/blob_sidecars`

How is it possible to map `tx` -> `blob_sidecar`? Is this information included in the `signed_block_header`?

cc <@665236020312145930>

**jgm** 09:34
Seems a bit of a pain at the moment, from what I can tell:

- find the type 3 tx
- obtain the blobs in the block that holds the tx
- for each blob take its kzg_commitment and turn it into a versioned hash
- match up the versioned hash in the tx with the one you have generated

**jgm** 09:34
Not sure if there's a quicker way of doing this...

**christopherbrumm** 10:24
Will try that - thanks a lot!

**christopherbrumm** 11:17
Implemented step 1 and 2. Now, I want to implement 3 and 4, but the versioned hash from the blob's `kzg_commitment` (used Keccak-256) doesn't match with any transaction hash in the block. 

Could you describe those steps in more detail? Would be extremely helpful 🙏

**jgm** 11:25
Sure.  Taking a recent holesky transaction:

- txid is 0xcb11cbb28b7557bbb4892cd0b498204501e9eb02397a14d934515a9c6531e199
  - first versioned hash in that tx is `0x0102fca4336c3a4a8155fbd7799057c9032e5b1b436753779a7c3fa7ae9f5ab0`
- consensus block is 1136720
- KZG commitment of first blob sidecar for that consensus block is `0x916bad6a153fd1bcd8b3a1de3daceb5a9b2b5fc3a1b7ca136b2a73bf2e3cd5c8dcd6e78710133b2ed3632c1513548fa0`
- versioned hash for that commitment is `echo '916bad6a153fd1bcd8b3a1de3daceb5a9b2b5fc3a1b7ca136b2a73bf2e3cd5c8dcd6e78710133b2ed3632c1513548fa0' | xxd -r -p | sha256sum | sed -e 's/ .*//' -e 's/^../01/'` which matches the first versioned hash listed above

**christopherbrumm** 11:29
Perfect, thanks! Was able to reproduce the process for a Sepolia tx

**christopherbrumm** 15:31
One last question: What's the best way to query a blob by the consensus block height? It seems that the `blob_sidecars` endpoint only accepts the slot - and not the consensus block height. What's the best way to either use the consensus block height to query blobs from the beacon node or to map consensus block to slots?

**jgm** 15:32
You can calculate the consensus slot directly from the timestamp of the execution block.  You need the genesis time of the chain, subtract that from the timestamp, then divide what's left by 12.

**christopherbrumm** 16:35
Works perfectly fine. Again, thank you very much! Really appreciate your help 🙏

**kanagwa** 23:38
I am not sure if it's still relevant. We have built an indexer that does the heavy lifting of that task. I guess you can modify it to filter the specific rollup. Here it is: https://github.com/Blobscan/blobscan-indexer.rs


### 2024-03-05

**christopherbrumm** 15:12
Looks very interesting, thanks for sharing!


### 2024-03-06

**christopherbrumm** 10:45
The implemented solutions is up and running successfully. However, I have a questions about your approach: 

Will all blob transactions be type 3 txs? And vice versa, will type 3 txs only be blob transactions?

cc <@665236020312145930>

**jgm** 10:47
Yes, that's the definition of a type 3 transaction

**christopherbrumm** 10:47
Do rollups like Arbitrum and Optimism rely on the archival storage of historical blobs? If not, which other benefits could provide archival storage of all blobs sent to a certain sequencer?

**christopherbrumm** 10:47
Okay great, thanks!


### 2024-03-07

**beringela1311** 09:51
hi all, I was looking at a type 3 transaction in a regular block explorer (https://sepolia.etherscan.io/tx/0xe8d7b12cbf423f2d5164715ee1f2754a9795067721e810d1f327b210101aa9d4) and I can see **from** and **to** addresses (as I'd expect given its a transaction). How should I interpret these fields? Who can send a blob transaction, is it only certain addresses or roles? And who can receive a blob transaction, is that some special address or role? I was thinking that the sender of a blob was "an L2 chain" and the recipient of the blob was "the L1 chain" but clearly there is more to it, that I don't yet understand. Thanks in advance!

**potuz** 11:51
Anyone can send a blob transaction and to anyone, from and to can be any address.

**beringela1311** 12:21
for type 3 transactions, I can see a data field containing the blob data (e.g. https://sepolia.blobscan.com/blob/0x01d64d539d8d3933a34bf60e074bb7ec3fccd2ffa93dd3cd384b0ba951344915), but where is the schema for that data? Is that schema only known to the transaction sender (perhaps it is held off-chain?) or is it held on-chain so that anyone can easily make sense of what the data is?

**potuz** 12:28
blob data is just arbitrary, different consumer of those blobs may encode them differently


### 2024-03-08

**kanagwa** 00:06
As potuz mentioned each rollup will have different encoding schemes. At Blobscan we will support decoding of blob data for the major rollups. Stay tunned.

**beringela1311** 12:56
Good thanks. Does blobscan offer a public API I can call without hosting my own nodes?

**kanagwa** 16:16
Hi <@457145137122902049> yes, we made it public recently. You can check it at: https://api.holesky.blobscan.com


### 2024-03-10

**beringela1311** 18:04
Thanks <@665236020312145930> that looks a great api. Do you know will there be a mainnet one next week for when the mainnet blobs start?

**kanagwa** 18:42
Yes, we will deploy a mainnet instance next week at: https://api.blobscan.com/


### 2024-03-11

**christopherbrumm** 18:46
Thanks again for your help <@1110358951226265740> <@144468805697929216> <@665236020312145930>!

I’ve worked on study case for the validated and permanent storage of EIP-4844 blobs using Arbitrum on Sepolia as an example: 

https://twitter.com/KYVENetwork/status/1767224043269189714

Would be happy to get some feedback, questions or further ideas!🙏🏼


### 2024-03-13

**roberto.bayardo** 02:03
can someone revive https://sepolia.blobscan.com/ ? seems unhappy 🙏

**beringela1311** 23:33
For the `/transactions` endpoint (and some others that return "all" of something), what are the `p` and `ps` parameters? I guess it is something to do with paging, maybe `p` is page number and `ps` is page size?

**kanagwa** 23:44
You're correct; `p` represents the page number and `ps` represents the page size. We will add more details to the Swagger UI to provide additional context, as this is the second time we have received this question.


### 2024-03-14

**beringela1311** 14:37
This maybe isn't the right channel to ask this, but regarding rollups, I've a question about what data lives inside the rollup blob. Does **the rollup blob** generally contain:

1) just the L2 transactions as sent, or
2) the L2 transactions as sent and their on-chain state after L2 mined it, or
3) the L2 transactions as sent and their on-chain state after L2 mined it and the logs emitted on L2, or
4) some other combination?

Maybe it isn't possible to generalise but I'd like to get the idea

**bridge-bot** 14:55
<ralexstokes> any blob consumer gets to decide the semantics of the actual data in the blob -- as far as L1 is concerned, it is just 'flat' bytes with no higher level structure

some rollups put the txns themselves in the blob, some rollups put state diffs in the blob -- either can be used to apply against the prestate and get to the post state

you would generally want to be efficient with data usage so you'd want to drive towards the minimal required data to allow anyone to compute from pre -> post


### 2024-04-03

**0xevan** 16:00
Spun up a notebook to help people get started looking at Xatu data using polars lazyframes

https://x.com/EvanDeKim/status/1775553678587437476?s=20

**ryanleeschneider** 20:32
Evan Kim (@EvanDeKim) on X


### 2024-04-11

**0xevan** 15:38
as per this message, https://discord.com/channels/595666850260713488/1222404182091497563/1227909541027516457

<@796686546476204042> been grinding away. A lot of the past couple weeks were spent educating myself on how the beacon chain works - blobs are pretty complex because they have unique parts between EL and CL

**0xevan** 15:39
Recently did a lot of improvements to surface some important metrics - one is slot inclusion time (e.g. how many slots from when a blob is first submitted to when a blob is finalized on beacon chain)
[attachment: image.png]

**0xevan** 15:41
If you are interested in seeing what I've done so far, I've split things into two repositories:
- backend https://github.com/Evan-Kim2028/ethpandaops_python
- "frontend"/analytics https://github.com/Evan-Kim2028/eip4844_blob_data


### 2024-04-27

**hahahzja** 03:34
has anyone been able to dive into the zksharding documentation from =nil? 

https://cms.nil.foundation/uploads/zk_Sharding_Manifesto_8286652990.pdf

going through the documentation and unfamiliar with what ideas are novel and which are being revisited from previous literature on sharding. curious if there are references anywhere that go through the history of the proposal here, its interesting but difficult to grok without a understanding of the prior art.

catching up on the sharding research compendium here https://notes.ethereum.org/@serenity/H1PGqDhpm?type=view

would appreciate pointers to what is promising and how to navigate the proposals here, particularly around cross-shard communication


### 2024-04-30

**ray_coconuttree** 06:24
wow thanks for sharing! enjoyed the mirror article as well 🙂

**0xevan** 11:53
Here was the end result btw

https://mirror.xyz/preconf.eth/6lZYL62DR9U14KC7wCC4RHReVdHcBeMy5PKeHVbPq5k

The dashboard link is in the article too


### 2024-05-01

**ccett** 18:19
saw from github eip-4844.md the throughput is 6 blob (0.75mb) max but eip4844.com state that it's 16 blob (2mb) max. anyone may know which one it correct?
[attachment: image.png]
[attachment: image.png]


### 2024-05-04

**timbeiko** 14:42
The current is an average of 3 blobs/block with a maximum of 6 blobs/block, and the website references the long-term maximum in future forks. Raising the max blobs/block requires a hardfork.


### 2024-07-17

**vinsmoke_42234** 02:17
Hello guys, does eip-4844  support range proof of blob data to KZG commitment?

**jtraglia** 02:34
<@1152594466931228812> could you be a little more specific?

**vinsmoke_42234** 02:41
i want to prove a subset of blob data belong to a specific address (that address posts blob data on chain), but i have so far found no inclusion  proof of blob data.

**jtraglia** 02:54
Gotcha thanks. I don't believe eip4844 directly supports this, though you may be able to do it yourself. For example, if you structure part of the blob data as a Merkle tree, you could generate your own inclusion proofs. But that doesn't feel like a great solution.

**vinsmoke_42234** 02:59
<@592004585506340885> thanks bro, I did see some blogs that said it could be done with KZG commitment, but I couldn't find any technical documentation.

**jtraglia** 03:01
It might be possible. Hopefully someone else can chime in. Good question though.

**jtraglia** 03:34
So I was wrong. I forgot that you can generate proofs for individual elements in a blob with `compute_kzg_proof(blob, z) -> (proof, y)`. I think this is what you want. This blog does a great job of explaining it: https://pat.net/ckzg/

**vinsmoke_42234** 06:06
<@592004585506340885> really appreciated that bro. I just confused about what z or y stands for in the formula of KZG, I should learn more about zero knowledge.

**kevaundray** 06:48
Here is a hackmd by lion on it: https://hackmd.io/@dapplion/blob_sharing#Appendix-KZG-commitment-proofs-for-data-subset

**vinsmoke_42234** 09:52
<@427491045308235776> Thanks, even if the KZG commitment can be used to verify a field element in blob, but it costs 50000 gas (by using precompiled contract: 0x0a). I am not sure  if 0x0a is  compatible with proving multiple elements. You mentioned hackmd (https://hackmd.io/@dapplion/blob_sharing#Appendix-KZG-commitment-proofs-for-data-subset) said that using pairing check to prove a subset belong to a commitment, the pairing check (bls12381.PairingCheck ?) is still in the next upgrade plan and has not been activated on the mainnet.
[attachment: image.png]

**kevaundray** 10:07
If you use 0x0a as is, then you would need to call it for every ~32 bytes of data that you want to prove is a subset of a particular blob. 

Yep; EIP2537 introduces the pairing check that is noted in that hackmd since the curve being used is bls12-381. I checked the EIP and it says the cost of a pairing is `43_000*k + 65_000` This is out of sync with 0x0a so I imagine that that will get updated


### 2024-09-17

**potuz** 14:35
<@555483069038198827> <@415548822983278593> how does the proof generation interact with ePBS? I mean,  it seems to me that the current version of 7732 would solve the latency problem since the builder (even if self building) will have 6 seconds to compute the proofs and broadcast them.

**potuz** 14:39
We're on the way to having devnets for it and if peer das is out of the first split of Pectra it's not crazy to think this can be ready and avoid the issue without changing the design

**bridge-bot** 16:21
<dankrad> would it still be relevant in order to help self builders with low bandwidth, though?

**potuz** 20:26
Yeah because you get about 9 seconds to validate DA instead of the current 2 seconds

**potuz** 20:28
I think all the problems latency problems that you're seeing with peer DAS are solved by the pipelining of 7732


### 2024-09-18

**jimmygchen** 00:37
That's good to know - I think this is very helpful for the initial blob count increase, although I think some form of distributed block building would still help de-risk in the shorter term and still necessary if we are increasing beyond 32 blobs block. This would definitely buy us some time to think about optimizing proof building for the longer term though.

Just some numbers for context - on a quad logical core staking machine today, proof generation for 16 blobs (4mb with erasure coding) could take 1+ seconds, and 5+ seconds to broadcast if we assume the same broadband requirement (10mbps up & down) today.

The good thing is distributed blob building itself doesn't necessary require a hard fork - so we could optimise as we go and when we increase the blob count further.

**potuz** 00:47
On ePBS a home staker self building will have 12 seconds to do both: construct the proofs and broadcast

**potuz** 00:49
The next proposer needs to have all validated to not reorg it, that's why the 12 seconds. The next attesters only need to validate all by 15 seconds

**bridge-bot** 17:30
<dankrad> is 7732 currently considered for inclusion in pectra?

**bridge-bot** 17:32
<terencechain> nope (re @dankrad: is 7732 currently considered for inclusion in pectra?)

**potuz** 19:57
No, but if Pectra is split as it seems it will, it can easily be considered for the F fork


### 2024-09-19

**parithosh** 09:01
ser, lets not open the fork rescoping again. The moment we open that box the split would have been pointless.

**bridge-bot** 09:02
<sauliusgr> Well, if the second batch is rescoped then the split at least gives a chance to ship the first batch fast. I personally doubt that the second batch will only contain EOF and PeerDAS (assuming it's the current thinking).

**bridge-bot** 09:07
<sauliusgr> I even would say that it's not so bad pattern - do an early scoping and try to push all the accepted things forward, then at half-way simply move the things (EOF, PeerDAS) that delays the fork to the next fork. Sorry, I'm not big believer in the splits when then second batch is scoped until the first batch is delivered.

**parithosh** 09:22
Would be nice if we actually talk about this at devcon and decide on which approach we're gonna stick to for the future. I'm mostly fine with either approach and personally think no feature will guaranteed make it on mainnet until the slot after the fork has occured. 

I personally don't think we have the dev capacity overall to focus on so many things at once, but that might ofc just be my view. e.g: last fork had the full attention of everyone in the team vs this fork we've had to strategically split resources to make sure each feature gets someone working on it. Downside of this approach, fewer eyes on each feature and more corners being cut - Upside, more short term progress on each individual feature.

**potuz** 09:58
I'm simply pointing out that peer DAS is scoped, it has several problems with resource management and all these problems seem to be solved by something that is already speced and being implemented


### 2024-09-20

**potuz** 21:17
I have a proposal that I don't know if it's only for CL devs or both layers. We should get a unified metric that will help actually gather data from running nodes on reorgs and range syncing. We should deploy this as soon as possible and then monitor after the new P2P changes hit in. I think this will help to gather some data and even under adversarial scenario on devnets

**potuz** 21:19
<@476250636548308992> <@531934490826768418>  do you have any suggestions? I'm specially interested in reorgs and starting nodes (disconnected temporarily)


### 2024-09-25

**fjm2u** 13:13
Hello, I recently posted “The Portable Web: Hackable, No Data Lock-in, and Crypto-native Web World”. You can check it out here: https://ethresear.ch/t/the-portable-web-hackable-no-data-lock-in-and-crypto-native-web-world/20488

I would really appreciate any feedback you might have!


### 2024-09-26

**robocopsgonemad** 21:39
what would happen if I, as a (vanilla) block producer, always under-include the target number of blobs. i.e. instead of aiming for 3, I ignore that and only include 1 blob in my block. My understanding is that it wouldn't affect consensus at all, but I'm not sure I understand if it'll hurt blob pricing somehow.

**robocopsgonemad** 21:43
I understand that I would be leaving money on the table, and not reducing excess blob gas as much as if I hadn't.  So I'd be slowing a return to the mean, which would then perhaps delay L2s waiting for ideal pricing.

**ajsutton** 22:36
I think it would be the opposite effect - because the number of blobs included is under the target the base price would fall making blobs cheaper even though the number of blobs trying to be included are in excessive of the capacity (or at least of the self-limited capacity).
That reduces the benefit of the EIP-1559 style pricing somewhat but assuming you'd still include the highest priority fees so it still works ok.

**robocopsgonemad** 22:39
oh crap, right i've got it backwards, i'd be increasing excess blob gas

**_shemnon** 22:40
How many transactions only include 1 blob?  I think we also need to look at the blob distribution in TXes, which could impact the ability to under-include blobs. And also, exactly how much money is being left on the table? Is it better to drop blob revenue to make sure you get included (for home stakers)?

**.paulharris** 22:43
home staker wise its sometimes a question of successfully produce vs a missed proposal

**robocopsgonemad** 22:44
idk how often mempool will have tx's friendly to this, but the selection wouldn't be too bad - i pick the most profitable tx with my configured max-blobs, and then only any other blob txs that refer to those same versioned hashes get included.

**robocopsgonemad** 22:45
besu has a layered transaction pool, which might be particularly amenable to that implementation, but am still exploring

**.paulharris** 22:48
proposers get no financial incentive for blob inclusion if i understand correctly, but they do miss a sizable reward if they fail to produce anything in a timely manner. So especially with increases in blob count on the cards, this will become more and more relevant to solos, shameless plug...


### 2024-09-27

**ajsutton** 00:40
I don't have exact numbers but the blob market is an interesting one.  Last I looked there were lots of 1 blob transactions and lots of 6 blob transactions.  As a result, op-mainnet changed to use 5 blob transactions so we could sneak in alongside the 1 blob transactions but still amortise the tx cost over as much data as possible. I doubt the system has reached equilibrium yet either - just like op-mainnet changed to 5 blobs, others may change their behaviour in response to what they observe and as they optimise their system more.

**ajsutton** 00:42
I wonder if instead of max-blob it would be better to apply a multiplier to blob tx profits to reflect the higher chance of reorg. Might not work given 1559 means you generally wind up including all transactions though I guess.  But if it factored in the number of blobs, it might result in favoiuring 1 blob transactions over 6 blob ones and still follows financial incentive well.
That said, if you can never publish a 6 blob block in time on your connection then a hard limit is what would be needed.

**robocopsgonemad** 00:50
right, and right now if i'm sysoping this problem, i would reduce my peer count a lot

**.paulharris** 01:17
Reducing peer count is not great because it does really impact your viability... next release teku will allow nodes to turn off flood publishing and that'll help, and also `idontwant` will help, not sure if thats in next release..

**potuz** 01:55
This was effectively happening for a while before builders/relays fixed their act: homestakers would be including 6 blobs and builders would either completely censor them or include 3 max. Blob gas fee was effectively 0 but rollups would have to tip to get their blob tx included. This creates a whole new game of distortions because the tip is only counted in the execution part of the block, this led to some transactions that would be paying a lot more on tips, to not be included because of the homestaker's local mempool rules would prioritize cheaper transactions in fact (a whole different subject to talk about). Hopefully that is fixed now that relays and builders are including blobs. We still trust them to not censor in the next spike, this has yet to be battle tested.


### 2025-03-06

**potuz** 15:12
<@520034910149410861> is there any reason not to cap the number of columns validators have to hold to a half instead of the full amount with the number of keys?

**potuz** 15:13
cc <@531934490826768418>

**fradamt** 15:52
Then there would be less of a chance that someone does reconstruction if only exactly half of the columns are available

**potuz** 21:23
What's the actual impact though? If half the columns are available any of the 64 required columns nodes will start requiring the remaining ones until they find them from one peer

**potuz** 21:23
And then reconstruct

**potuz** 21:24
Hmm but yeah it doesn't matter actually, it doesn't solve the problem I want to solve at all

**potuz** 21:25
I'd like to cap the download bandwidth of nodes

**potuz** 21:25
And anyway nodes will only download 64 and then reconstruct instead of downloading all


### 2025-08-19

**etan_status** 16:21
Giving this BPO q more visibility: https://ethereum-magicians.org/t/eip-7892-blob-parameter-only-hardforks/23018/5?u=etan-status

**jtraglia** 23:32
cc <@795439202732867594>

**raulvk** 23:53
I’ll work through the post tomorrow and assess the issue you describe <@881905303011086387>. 

Background: I did advocate vehemently for rotating ForkVersion, but core devs felt it was too much of a lift to also patch the BeaconState. I argued that any change that alters the consensus rules in a non-backwards-compatible manner (eg bump in BPO values) is a defacto hardfork (regardless if it was deployed via new code or in a parametric way, like BPOs). Therefore, it’s safer to treat it as such and represent it correctly wherever the protocol tracks the current fork version. Otherwise we could end up with inconsistencies that cause problems down the line. Unfortunately, the consensus was to seek the minimal viable solution. So I complied and kept the network level segregation via ForkDigest. Anyway, I’ll study this tomorrow and circle back. Thanks for raising!


### 2025-08-20

**etan_status** 03:37
thanks! and I agree, ForkVersion + a name (e.g., Fulu1/2/3, for beacon-api Eth-Consensus-Version header) would be safe, as that's essentially what every other fork also bumps. btw, ForkDigest is automatically derived from ForkVersion, if ForkVersion changes the additional xor special snowflake code is no longer needed.

**raulvk** 09:58
<@881905303011086387> here are my thoughts, posting here to cross-check and discuss first:

- Valid concern, without forkversion bump we have no segregation at the signature level which could cause beacon nodes to indeed go chasing blocks from the non-upgraded branch if they're exposed to them (because their signatures are valid)
- As for the attack, one part can be prevented by only boosting the score if their fork won the forkchoice (but this means deferring and unwinding after the whole branch was retrieved and validated). In this case it wouldn’t boost because the branch has lower weight. This is a tightening of the original heuristic (which based on your message rewards mere data availability), and might be undesirable if only necessary to address a shortcoming of BPOs as currently specified.
- Another problem is: if a long-lived pre-BPO fork exists, an attacker could keep cross-publishing every block from a non-empty slot in that fork, triggering this behaviour repeatedly, right?

**etan_status** 11:05
yeah, I don't see the scenario that the current solution of the ForkDigest-only bump protects against a single node re-broadcasting the data between the partitions... could just go simple and colocate all traffic on same digest. that way at least does not lead to split view scenario.

if forkversion bumped (plus a name is assigned), it's just a regular fork (meaning, the weird forkdigest computation logic etc is no longer needed), with the added convention that the blob config change is the only semantic change; which is similar to how the difficulty bomb forks were handled in the past.

**raulvk** 11:51
<@881905303011086387> Not rotating ForkDigest is unsafe because we’d have valid and invalid payloads circulating on the same topics (based on the subjective view). It leads to mesh degradation (due to peer scoring) and, worse, the inability to know if a peer is on the right fork or not (because there’s no external signaling). So partitions would be created and destroyed continuously anyway and the full network would flap

**etan_status** 12:11
how is it different from a single peer broadcasting all payloads across both topics?

**etan_status** 12:11
the peers cannot detect the origin of a payload, one can simply re-broadcast with different ForkDigest

**etan_status** 12:11
signature is still valid, if ForkVersion is not bumped

**raulvk** 12:22
<@881905303011086387> I think we agree that the current solution is suboptimal. I was just pointing out why dropping the ForkDigest partitioning as suggested here would still be problematic:

> could just go simple and colocate all traffic on same digest. that way at least does not lead to split view scenario.

**etan_status** 12:26
yeah, dropping ForkDigest would solely simplify things (but it would still have all the problems, just in a hidden-by-default way)
I think only the full `ForkVersion + Name` truly fixes the problems.

**raulvk** 13:16
Here’s the record of the consensus at ACD on abandoning the fork_version path (PR linked therein) in favor of fork_digest: https://github.com/ethereum/consensus-specs/issues/4331#issuecomment-2917327652

**raulvk** 13:19
I’m surprised that the scenario you outlined wasn’t brought up if something similar had been a real concern in the past (it wont be straightforward to course-correct this so late in the Fusaka timeline)

**raulvk** 13:28
That said, my suggestion is to focus on assessing the exact preconditions, probabilities, mechanics and impact to determine next steps. I’ll start something and would love your input <@881905303011086387> <@592004585506340885>

**etan_status** 13:32
well, with rushed timeline, it's tricky to do thorough reviews and security analysis of every small detail timely...
I poked eth-magicians ~2 weeks ago, and now raised it here as well as that thread seems to not be active.

**tersec** 13:41
If this comes down to, they need all the infrastructure a hardfork does, for Glamsterdam and beyond, I'd still advocate for, just drop BPOs and call them hardforks, complete, with, yeah, names

**tersec** 13:42
It doesn't matter how much or little the logic changes, it matters that the forking mechanism has to 100% be in place regardless

**tersec** 13:42
Then all the beacon API, req/resp etc parts naturally work too

**jtraglia** 18:40
> Another problem is: if a long-lived pre-BPO fork exists, an attacker could keep cross-publishing every block from a non-empty slot in that fork, triggering this behaviour repeatedly, right?
Not sure this would be possible. Excess blob gas calculations would differ in the execution payload pretty quickly.

**jtraglia** 18:40
I'm like 99% sure it's too late to change anything. Also, I like BPO forks and believe our current approach will work fine.

**jtraglia** 22:24
cc <@&1367819082019377202> & <@520034910149410861>

**.paulharris** 22:32
If we could go back in time then yes i'd agree, just make it a hard fork, but 2 weeks from release i see no reason to down tools and adjust. we've basically implemented an alt-fork mechanism with all the plumbing, just without a name and some boilerplate code.

**tersec** 22:42
I agree on this point, I'm not saying do this now

**potuz** 22:59
This attack seems only plausible if the chain is already non finalizing, is that the concern?

**raulvk** 23:22
I've been working through the details and I'm growing convinced that this isn't cause for major concern. For something to go wrong, a sizeable part of the validators would have to remain on the minority fork (already highly unlikely). To that, add the following:
- The minority chain will be sparse (predominantly empty slots), and an attacker can only cross-feed blocks that are *actually* proposed.
- Beacon nodes representing large validator sets are likely to follow the fork in a timely manner given their stake. That leaves only a small set of laggers that may not update in time. These laggers are only relevant if they represent validators who are elected to propose before the minority fork dies.
- As any laggers migrate over to the majority fork, the minority chain will become even sparser, offering fewer opportunities to cross-feed over time (reducing the impact of the repetitive element).
- Even in the case of continuous cross-feed, CL clients limit their parent search until the finality checkpoint (or 32 in the case of Lighthouse), or until they encounter a block previously marked as bad (which would've been the attacker's last cross-fed block.) So the superfluous work that could hypothetically be triggered is well-bounded anyway.

So even if someone tries this, the impact would be immaterial, and any residiual impact would decay quickly IMO.

**On the peer scoring front:**
The spec treats a block with an unknown parent as ValidationIgnore, which should not bump peer scores at the gossipsub level. Unless CLs are doing extra accounting that leads to a score boost in this case (would appreciate pointers), or are bumping scores on ValidationIgnore (would be a bug), it doesn't seem like the score would be affected.


### 2025-08-21

**potuz** 01:52
"32 in case of lighthouse", can we confirm this <@602753420033785856> this sounds inherently dangerous so I suspect there's a misunderstanding here

**sproul** 01:53
we switch to head sync/range sync after backtracking 32 is my understanding

**sproul** 01:53
so not inherently unsafe

**sproul** 01:54
I'll let someone who actually knows about sync weigh in if you want more detail (cc <@491624610215886849> )

**raulvk** 08:41
<@602753420033785856> <@491624610215886849> wouldn’t it be more efficient to use the current finality checkpoint is as a lower bound? If the chain is finalizing, what’s the reason we’d want to recurse deeper than that?

And under non-finality exceeding a depth 32, how does head/range sync behave? And is it safer than letting the search continue?

**potuz** 09:28
Oh so you do sync branches longer than 32 slots, just that you do it by requesting by range? What if these branches aren't canonical in any of your peers, but some do have them?

**etan_status** 09:52
There has been some more activity on EthMag regarding this topic as well:
- https://ethereum-magicians.org/t/eip-7892-blob-parameter-only-hardforks/23018/7?u=etan-status
- https://ethereum-magicians.org/t/eip-7892-blob-parameter-only-hardforks/23018/8?u=etan-status

**etan_status** 09:57
> The minority chain will be sparse
the minority chain is initially not necessarily the one that upgraded. with 1/3 non-upgraded, it is unlikely but possible that the majority chain is initially on the non-upgraded partition

> Beacon nodes representing large validator sets are likely to follow the fork in a timely manner given their stake
no, the canonical chain would be withheld from them, they are not necesarily subscribed to the correct gossip network

**etan_status** 10:10
also, I think when someone requests via req/resp, they can subsequently attest, but won't publish the block from the resp on gossip xD

**etan_status** 10:12
so to farm attestations from the other partition, one could publish an attestation from the other partition, wait for peers to req/resp the block, then collect their attestations (without the block ever hitting gossip on the primary partition), and include those attestation on the alternate partition

**arnetheduck** 10:12
one thing I don't understand about bpo: "scale to meet demand" - if that was the case, why wouldn't we just release the max-demand version at once? ie either we're confident about a change, _or_ it feels like waiting for the next hard fork _isn't that much of a deal because changing requires research_

**raulvk** 10:12
> the minority chain is initially not necessarily the one that upgraded. with 1/3 non-upgraded, it is unlikely but possible that the majority chain is initially on the non-upgraded partition
i.e. both partitions would share some portion of the chain immediately after the BPO epoch. i don't see why that is a practical problem? they will diverge:
- quickly if baseFeeUpdateFraction is changed during the BPO [as <@592004585506340885> pointed out above], and
- immediately as soon as a valid block with more blobs is proposed (if the blob limit goes up)

**etan_status** 10:14
not if the initial slots have proposers from the 1/3 minority...

**raulvk** 10:16
> no, the canonical chain would be withheld from them, they are not necesarily subscribed to the correct gossip network
what i'm saying is that it's reasonable for the purposes of this discussion to expect that stakeholders with large validator counts (e.g. pools) will be prepared to follow the BPO fork in a timely manner. do we have reason to believe otherwise?

**etan_status** 10:17
what is the targeted security level? 1/3 malicious is the one that ethereum usually operates on

**etan_status** 10:18
it doesn't matter if you correctly upgrade your pools, you won't see the other partition, and with a 1/3 minority it is possible that they get the initial couple slots and you won't see them

**etan_status** 10:19
so, let's say I control 1/3 minority, on the non-BPO partition. 
then I identify who is attester for the initial 11 slots and send them my chain via req/resp during their slot so they attest to it.
then I include their attestations on the non-BPO chain and together with my own 1/3 I get justification, no? without any of the non-bpo blocks ever hitting gossip on the bpo topic.
and then I stop revealing my blocks to the bpo chain, so have a withhold justification to reveal later

**kevaundray** 10:20
I think the idea is that there is only so much confidence that we can get without testing on mainnet — so shipping incrementally, starting at much lower numbers allows us to safely gather information about how mainnet reacts

**parithosh** 10:21
because its a very hard problem to know how the entire networking stack + nodes running on mainnet will behave. Predicting it months in advance is even harder. So even if we test devnets (irrespective of size) with 72 blobs, it doesn't give us a 100% certainity mainnet will run at that throughput - it just gives us an educated max value. Additionally mainnet runs things like DVT, middlewares, varied types of networking equipment/hosts/orchestration tools - all adding subtle variations to the throughput. 

The safe way to scale is to make changes, collect data and asses how the network reacted to the scale and to continue scaling. BPOs allow us to do this while maintaining the ability to cancel an upgrade.

**arnetheduck** 10:21
we won't know how mainnet reacts _under an attack_ until an attack happens

**arnetheduck** 10:22
you're collecting the metaphorical survivor data, introducing a bias into your conclusions

**tersec** 10:22
The ability to "cancel" an upgrade isn't unique or unusual to BPOs. It's exactly as easy/hard to "cancel" a BPO as an ordinary hardfork

**tersec** 10:22
This idea that BPOs can be "canceled" is part of the problem

**parithosh** 10:23
Why is it survivor data? missing data is also captured by the system. We can notice and calculate attestations arriving later or not arriving at all.

**arnetheduck** 10:23
because you're measuring the case where only benign acitivy is happening on mainnet - we maintain a safety margin for the purpose of withstanding _unusual or adverserial_ behaviors

**arnetheduck** 10:24
you're meauring the planes that  come back and strengthening the parts with holes in them

**parithosh** 10:25
Yeah of course, which is why we never run mainnet at the complete max of the system. We do the exact same thing with gas limits, there's engineering margins baked into this, known attacks give us more educated engineering margins.  You can run mainnet at 100M if you want, but you open yourself up to plenty of attacks - which is why we don't run mainnet at 100M.

**arnetheduck** 10:28
we also didn't change gas limits for .. 4-5 years? ie it's a lot of complexity for an adjustment that you'll do 2-3 times and then let it rest _most likely_ - ie even in the maximalist case that we aggressively adjust the limit, that's how many adjustments before it settles? the complexity however will stay forever

**arnetheduck** 10:32
BPO, whose premise relies on gathering data that is incomplete and biased at best, has a significant cost for everyone involved, including users that now have to pay attention much more often, further increasing the cost to be an operator and thus limiting who will _want_ to participate

**raulvk** 10:33
it's pretty common in engineering and the software to roll out changes progressively when introducing architectural redesigns to critical systems. yes, you can spend months and months trying to increase confidence and attempt to perfectly capture all variables, only to discover that you missed a small case that ends up playing out in production. because er.... we're all humans. and you need to balance this pursuit of perfection against actually shipping something meaningful *in time*.

now, mapping this to PeerDAS and BPOs. PeerDAS is a massive architectural change from the p2p standpoint. we are testing every happy and unhappy scenario we can imagine (and everyone is welcome to contribute scenarios), but we'll never get to perfection in testnets to reproduce the *exact* p2p mainnet networking conditions so that everyone feels comfortable shipping with 48 or 72 blobs out of the gate.

so from that standpoint, it's more practical to ship the redesign, keep the capacity equal, ensure all looks nominal, and increase the count incrementally. lather rinse repeat.

**arnetheduck** 10:37
sure, it's certainly nice to treat our validators as an on-call devops team that will be on standby for our live experiments 😉

**arnetheduck** 10:39
it's common when you have total control over the system indeed - it's .. less common in distributed systems to enforce coordinated upgrades on a frequent basis - instead, we tend to bear the cost on the development side since forcing everyone to participate is a major hassle

**arnetheduck** 10:40
but more than that, I suspect we won't be as happy with the measurements as you might think, for the bias reason, meaning that we can squeeze out a few percent here and there with quickly falling returns - that's what we're getting, in return for the cost

**parithosh** 10:42
To clarify, the plan was to ship multiple BPOs at once. i.e, Fusaka + BPO1 + BPO2 would be shipped in one release. The staged increase would give us a period of time between each activation to collect data. The first two increases are meant to be minor, so that we can validate: Fusaka as a fork and p2p changes, increase 1 and its effects, increase 2 and its effects. We then analyse everything and decide what the new headroom and margins are. We then decide how many BPOs to ship and what new ceiling we are comfortable with. 

To me this is strictly better and requires less on-call devops work than shipping fusaka with a 2-3x blob increase without any real data. the chance of breaking mainnet and causing a ton of work to fix is is strictly higher in this approach.

its the same number of upgrades required by the community, i.e: 1.

**raulvk** 10:43
no one is imply using validators as a standby for live experiments; what we're saying is that there are variables we don't control and that we can't measure reliably in test environments. therefore, we prefer to adopt the safer approach of shipping the new "foundations" (PeerDAS), and _then_ gradually increasing capacity (via BPO) **because** we are confident about the next level.

**arnetheduck** 10:46
> its the same number of upgrades required by the community, i.e: 1. 
in the happy case?

**parithosh** 10:47
Well if we have to abort a BPO due to mainnet being unable to have it, we atleast can. if we ship fusaka with a 3x increase and it breaks mainnet, we cant even abort anything to fix. so yes, it is less co-ordination.

**raulvk** 10:47
anyway, can we continue discussing the BPO philosophy in a separate thread? it's kinda distracting us from assessing the security implications of rotating only fork_digest.

**arnetheduck** 10:47
thanks for the arguments, will consider

**raulvk** 10:59
whether these clients attest to the 1/3 minority block depends on client behaviour. some clients wait until the 4s mark to release attestations (as of today), and they'll pick the heaviest chain. for them to pick your chain as heaviest, you would've had to repeatedly conduct the loop of harvesting 1/3 extra attestations from the majority partition (to sum to yours) to boost your chain's weight. all this while your majority chain is 2/3 empty, so you have less ability to actually sustain the heavier weight. and all of this is only possible until the base fee diverges or a block with a higher blob count (only allowed under the new BPO) appears. at that point the chains will split due to an EL rejection.

**etan_status** 12:01
every validator only attests once per epoch. so you only need to harvest 1/3 of 1/32 per slot.
the assumption here is that there is a 1/3 attacker, and that they get the required luck to have all the initial slots after a BPO activation. 
4s should be enough to send someone an attestation, have them req the block from you because they miss it, and send it to them so that they attest for it.
as outlined in my ethmag post, if a lower security assumption is made during BPO activation, that could also be a resolution, it should just be known (the EIP does not list any security impact at all)

**raulvk** 12:16
before we consider adding anything to the security considerations (i'm happy to, once we finish characterizing this), can we align on assumptions? i don't think the ones you list are complete. 

if the goal is to harvest attestations to justify a checkpoint on the minority chain, like i said above, you'd also need the chains to not diverge due to base fee and blob count during the epoch, which makes this even more implausible.

also, those 1/3 of 1/32 are not fungible, so you'd need to specifically target and mislead concrete attesters that are up for attester duty in every slot. it requires extensive planning and sophistication. we can dive into the exact p2p mechanics, but a priori it seems implausible (especially under the timing constraints).

all this while you need to sustain the weight of the alternative chain over the majority chain. if you happen to be the proposer for the next 32 slots, yeah, sure, you can do that, as long as you produce post-BPO compliant blocks. at which point... do we really have a problem?

**etan_status** 12:32
32 slots of continuous proposer is not realistic with 1/3 but also not required. the first ~17 consecutive slots is theoretically possible, with enormous luck

**etan_status** 12:33
the problem happens when a justification happens that is only known to the non-BPO partition

**etan_status** 12:36
> align on assumptions
I'd propose 1/3 malicious, as that's the threshold used for fork choice security. but also, I'm not an expert on fork choice, maybe there are other factors in play.
for the libp2p stuff, I don't know how reliable IP addresses of nodes can be identified. it is known in advance who will attest during what slot though.

**etan_status** 12:38
if fusaka + bpo1 + bpo2 are shipped in one release, why is there any need for ForkDigest changes? 
there is no fork at bpo1 / 2, anyone who installs fusaka is automatically on bpo1 and bpo2 as well.

**raulvk** 12:58
Quick AI-assisted back of envelope math to characterize the assumption: the probability that a 1/3 attacker controls 17 proposers selected in a row out of 1MM is 7.74 × 10⁻⁹ (or about 1 in 129 million). And we speculated above with the level of sophistication and external preconditions needed to actually pull off any impact (if the black swan did ultimately happen) which further reduces/eliminates my residual concerns.

**raulvk** 13:15
<@881905303011086387> does this line up with your views?

**etan_status** 13:19
yes, the ~17 slots in a row is based on that probability, as that's about the lowest one that is sometimes hit in practice in lotteries. I didn't use AI for that, though. there could be additional contributing factors, but I exclude randao manipulation as that would also mean controlling consecutive slots at the tail of the prior epoch. but I think if an attack is modeled it should be possible to pull it off throughout 17 slots to be feasible, anything more than that allows a second chain to emerge on the BPO partition (but many attesters will have already used up their vote by that time!)

**etan_status** 13:22
the process essentially being to define the worst case scenario, then try to prove if the system is safe in that scenario

**raulvk** 13:25
Right. As a next course of action, I suggest that we draft an EIP update to mention the fork_version vs fork_digest tradeoff in the Rationale section, and then briefly touch on downstream Security Implications. Primarily to make sure the output from this analysis is well documented. That said, at this stage I don’t see this being a showstopper nor requiring design changes. WDYT, <@881905303011086387>?

**ethdreamer** 13:27
At this point it feels like we're just playing around with an intellectual exercise than a realistic attack.

**etan_status** 13:28
I don't believe that such an attack is likely, in current mainnet conditions (and also never claimed that it is). However, any impact on security should be researched (by the folks who know how to do these simulations / proofs properly!), and, as outlined in my ethmag post, I think if the end result is "yes, it lowers the security during the fork transition, but data has shown that it is currently not a practical issue", that's fine. It should just be documented as such.

and the other question obviously still applies, whether the eip motivation actually makes sense:
- if the BPO are scheduled together with fulu, there is noone who will be on the wrong partition, so we don't need to separate traffic there and can stay on a single network partition.
- if raising blob target involves additional work in the CL rather than just typing in a new number, it is not a trivial fork to do and the arguments against full fork become weak.

**etan_status** 13:29
which is the entire point of looking into security, to mitigate in advance

**ethdreamer** 13:43
I'm saying that if the odds are approaching 1 in 129 million.. and the attack can only occur from a sophisticated attacker during a limited window.. then we're being impractical to worry about this to the point of deep simulation investigation. The odds that we have critical consensus bugs in the clients *right now* are greater than 1 in 129 million and those could be exploited at any time.

**etan_status** 13:53
the odds that I mention are a suggestion for the bounds of an adverserial model. if the protocol can be proven to be safe under these assumptions, I think it's fine to accept it. I did not find any research on the security level that is still safe, maybe 10 slots are enough to break it? maybe 8 are? maybe a full epoch is needed?

**ethdreamer** 13:55
wouldn't this also only be an attack if the BPO parameter moves *down*? The minority chain would use the old BPO limit. So if that limit is increasing, the attacker's chain is still an entirely valid chain after the fork.. in which case justifying the attacker's chain is fine..

**etan_status** 13:56
the problem is not the justification per se, it is that the peers on the other partition will not see that a justification took place

**etan_status** 13:58
if the BPO parameter moves down, and the old network still produces blocks with higher blob counts, the problem doesn't exist, as blocks from the old chain are not valid on the new network

**potuz** 15:52
I have a question about this issue. Is it fair to say that on a normal fork, peers on the updated chain will see some missing blocks from the not updated nodes but the chain will proceed as normal. 

In a BPO scenario like described, is it fair to say that we can see an actual branch instead of missing blocks? Even if this branch is short lived, and assuming the above is true, do we want this on mainnet? We may see tooling failing or UX degradation by getting confirmations on the wrong branch, etc. Am I missing something obvious?

**etan_status** 16:02
on a _normal_ fork, a new signing domain is used, so any traffic from non-upgraded clients is invalid

**potuz** 16:06
Yes, that's why my phrasing above

**pawandhananjay** 16:37
we don't recurse beyond the finalized checkpoint.  if we get a block that conflicts with finality, then we drop the chain. So its essentially min(finalized, current-32). The mechanism is mainly to protect from someone feeding us a bogus chain and waste resources on it. 
If it goes beyond 32, we switch to range sync and feed everything to fork choice and let it figure out the canonical chain


### 2025-08-26

**potuz** 09:59
What I don't understand is how do you sync a long fork (>32 slots) that isn't canonical to any of your direct peers


### 2026-04-17

**manunlp** 07:32
In [this part of the spec](https://github.com/ethereum/consensus-specs/blob/master/specs/fulu/das-core.md#reconstruction-and-cross-seeding)

> If the node obtains 50%+ of all the columns, it SHOULD reconstruct the full data matrix via the `recover_matrix` helper. Nodes MAY delay this reconstruction allowing time for other columns to arrive over the network. If delaying reconstruction, nodes may use a random delay in order to desynchronize reconstruction among nodes, thus reducing overall CPU load.
> 
> Once the node obtains a column through reconstruction, the node MUST expose the new column as if it had received it over the network. If the node is subscribed to the subnet corresponding to the column, it MUST send the reconstructed `DataColumnSidecar` to its topic mesh neighbors. If instead the node is not subscribed to the corresponding subnet, it SHOULD still expose the availability of the `DataColumnSidecar` as part of the gossip emission process. After exposing the reconstructed `DataColumnSidecar` to the network, the node MAY delete the `DataColumnSidecar` if it is not part of the node's custody requirement.

What "expose" exactly means in this context?
cc <@1386598056320831509>

**bridge-bot** 09:38
<jimmygchen> Relevant discussion here:

https://github.com/ethereum/consensus-specs/pull/4657#issuecomment-3431981139


### 2026-08-01

**tristan_wilson** 09:32
I have always wanted an IPFS based blob archive with the structures needed for looking up the blobs also in IPFS so no centralized API was required, and so I just launched the initial version today with full mainnet blobs and views for different L2s. The site is up at https://blobarchive.net


### 2026-08-03

**tristan_wilson** 15:37
https://blobflow.com/ is using it already to be able to download blobs from any particular block


### 2026-09-27

**univiuz** 11:38
Happy Sunday

