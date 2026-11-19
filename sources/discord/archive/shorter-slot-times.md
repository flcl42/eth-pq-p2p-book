# #shorter-slot-times

Eth R&D Discord, category: Cross-layer. Source: github.com/ethereum/eth-rnd-archive.


### 2025-06-27

**terencechain** 20:32
cc <@486501030046203915>

**barnabemonnot** 22:05
Amazing, thanks <@363800010518822915> !


### 2025-06-29

**greystroke** 22:02
Is there any consensus on whether some sort of slot shaping eip (eg. Eip 7886 delayed execution or Eip 7732 ePBS) an absolute prerequisite to significantly shortening the slot time? Imho, an initial near-term 50% reduction to 6s would be significant and ideal if can be done safely, perhaps with a long term goal of 4s slots times.


### 2025-06-30

**terencechain** 16:21
Here is a quick capture on attestation arrival timing for mainnet over the weekend: https://hackmd.io/@tchain/att-arrival-timing


### 2025-07-04

**mart1n9950** 16:02
i think maybe increasing the number of attestations each block can include can solve the problem of late attestations


### 2025-07-15

**barnabemonnot** 08:03
Giving an update after a chat with some slot time enjoyoors yesterday:
- More analyses of block/attestation propagation incoming
- Thinking through transaction inclusion latency in various configurations (see also <#874767108809031740> )
- A new insight for me: The current data we've seen asks the question "do we see a large enough share of attestations by the aggregation deadline?" imo it's the wrong question, if we look at the mechanics of the consensus. What we really need to ensure is that we have high confidence that for each attestation committee, an aggregate is available that includes most of the honest attestations, where honest attestations are attestations released either on reception of the payload or at the attestation deadline, whichever is earliest.

    Now how can we have high confidence? imo an argument of the shape "as long as 4 out of 16 aggregators receive the attestations they care about to make their aggregates timely" is convincing, we may not need to ensure that the *median* aggregator is able to do their job well, because aggregators are redundant. Of course, the lower percentile of aggregators we target means we lose in resilience, so we shouldn't go as far as saying "as long as 1 out of 16 can do a good enough job, we're happy".

    This matters because the data that currently exists regarding attestation propagation assumes that it's nodes connected to all subnets and thus receiving all attestations that are relevant. But it may be the case that we care much more about the smaller nodes that perform aggregation, are not connected to many subnets and thus are more efficiently receiving attestations for the few they care about to make an aggregate.

    In other words, we don't need to ensure that every node receives every attestation by the aggregation deadline. We need to ensure the relevant nodes receive the relevant attestations by the aggregation deadline.

**barnabemonnot** 08:28
To increase network resilience further, it may even be worth it for aggregating nodes to keep issuing updated aggregates as they receive more attestations

**ajsutton** 08:39
There’s a slight DoS risk with that as an aggregator could add attestations to the aggregate one at a time and so wind up making the aggregate topic have the same traffic as the single attestation topic. It would be capped at the number of single attestations available and cost the aggregator bandwidth but it would potentially cause heartburn for nodes that can’t keep up with all attestations.

**potuz** 09:02
Has there been any effort in specifying the issuance on the CL?

**barnabemonnot** 09:25
Couldn’t that be limited somehow? The aggregates are signed by the aggregator iirc

**barnabemonnot** 09:26
Haven’t seen code, easiest is likely to change BASE_REWARD_FACTOR and have the issuance be conditional on pre-fork and post-fork behaviour

**potuz** 09:27
Are you sure it's just a balance rescaling and that duties don't need to be balanced?

**barnabemonnot** 09:28
I’m not 100% sure, but will look into it. Iirc all duties are scaled by this parameter

**terencechain** 14:18
instead of one at a time (not sure that's what you meant) couldn't do you do it after certain threhsold, like send one after 50% is aggregated, another one after 80% is aggregated
then we roughly know how aggregate subnet bandwidth will be increased up x2 x3... etc
then we can look into different parameters to test with like target aggregator per commit count

**barnabemonnot** 15:15
I was imagining some rules similar to "replace-by-fee", e.g., you need 10% more attestations in your aggregate vs a previously released one. But since the aggregates are signed you can even let the aggregators decide, given a max number of messages they are allocated, how to allocate these messages

**terencechain** 15:31
right so I think two immediate questions top of my head is 
1. how many kb/s we are consuming on aggregate subnets today
2. what happens if we lower aggregator per committee count to offset the differences

**potuz** 16:20
Posting here <@1009418255913472000> run with 4seconds execution blocks: 
https://x.com/ChodoKamil/status/1945154735058657357


### 2025-07-17

**quintuskilbourn** 20:54
Hey guys. I'm interested in geographic data about the ethereum network for some geodecentralisation research. I'm interested in answering questions as follows:
* What is the relationship between validator location and average rewards? 
* What is the relationship between validator location and timely attestation, other attestation, MEV and other rewards? 
* Can we break it down further by relay?

Posting in this channel since this EIP  is most obviously touching on geographic decentralisation

**potuz** 22:28
Me and <@680234424037670912> can give you data on the first one: rewards suck in the southern hemisphere 🙂

**potuz** 22:31
But to add also a relevant question to the channel, for MEV experts out there. If I double the number of slots per 12 seconds. Will the spam MeV transactions increase as well or not? Is it really resonable to expect the same number of spam txs per second if we keep the overall number of txs/second? My natural guess would be that spam txs are tied to block availability and not just gas limit. Therefore I would have naturally guessed that the available block space for non spammy users may actually decrease with shorter slot times

**.paulharris** 22:40
contributoor has a lot of this data <@84562395988508672> ?

**samcm** 23:19
We don't have a mapping of `validator_index` to `geographical location` for privacy reasons which will make the above questions hard to answer. We have a lot of other data, like from Contributoor, which is home stakers sending us data: https://ethpandaops.io/data/xatu/

It's all publicly available, feel free to PM me if you need a hand getting setup or you have any questions <@893667743830802434> 🙏


### 2025-07-18

**sky.cactus** 04:45
My intuition is that they will increase with shorter slot times because there are some things that are valuable to do "each block".  There is relatively little in MEV that is valuable "each 12 seconds".  There is some (probably most) that is valuable over time (neutral to block time).

**potuz** 08:05
I've asked this in the searchers channel and their intuition is the same


### 2025-07-25

**julianma_** 13:44
Could someone help me understand why exactly we can't merge https://github.com/ethereum/consensus-specs/pull/3510 as of now?

**potuz** 14:00
We're bringing back this discussion in light of ePBS dependence on this <@592004585506340885> I'd like to have this merged now if possible

**potuz** 14:01
The problem may be disruptions at the worst time for clients configurations tests pre fulu

**jtraglia** 14:24
<@981249983196041218> <@755590043632140352> yeah I wanted to merge it at the berlinterop, but client teams and ethpandaops (cc <@199561711278227457> because barnabas is OOO) stated that it would complicate things for them. I believe it should be safe to merge sooner than later because we're not deleting any configs/presets, only adding new ones.

**parithosh** 15:26
uhh i need to catchup on what it is, im not sure what the objection was :/ Barnabas is back on tuesday, maybe we wait till then?

**parithosh** 15:27
at a high level it seems like we have to change many parameters instead of one to get the seconds per slot changed? And clients dont allow us to override presets without building them fresh, so it means we break changing the seconds per slot via the config alone?

**jtraglia** 15:32
We could make the deadlines fractions of SECONDS_PER_SLOT (SLOT_TIME_MS later). <@755590043632140352> and I sorted of discussed this a while back. I would support doing this if others agree. See: https://discord.com/channels/595666850260713488/1390657392991015035/1390691282757619803

**dankrad.eth** 15:32
Would it be an option to make it so that the configuration is specific to slot times? So if slot time is 12s the millisecond subdivisions are applied, but for all other values it will still default to 1/3 of the slot for each subslot?

**dankrad.eth** 15:33
Right, but the times don't really scale proportionally. Maybe it's good enough for testnets though

**potuz** 18:13
Yes it's not implied that they should be constants, but it's so that we can test more efficiently. We rely on shorter slot times when testing in CI and on Kurtosis constantly and having a single configuration instead of a myriad of them would make it much better devex


### 2025-07-29

**parithosh** 09:40
cc <@412614104222531604> since he's back

**barnabasbusa** 09:42
it wouldn't make things more difficult to test for us, but it would make us update our ethereum genesis generator and would introduce these new fields in there

**barnabasbusa** 09:42
Its fine for us to get it merged in now, but some clients wanted to wait till fulu spec is ready

**barnabasbusa** 09:44
I thought the main reason we didn't wanna get it merged in as some clients use the latest dev branch to verify that they are spec compliant,. Merging in this PR would possibly break some test cases. (maybe)

**barnabasbusa** 09:46
I was actually arguing that we should have this merged in soone rather than later

**barnabasbusa** 09:47
pretty sure it was actually <@755590043632140352> that fought with me on having this merged in before we ship fulu

**parithosh** 09:47
see this: https://discord.com/channels/595666850260713488/1388254528457015317/1398325889615270041 

some values are presets, so it does make testing a lot harder if we dont have stuff as fractions that are in the config

**barnabasbusa** 09:48
I dont really know how its working currently? 

Like if I set 3s slot time, does the client interally just update the preset assumptions ?

**parithosh** 09:48
e.g when attestation and aggregation is due is in the preset, which means we'd need to recompile the client to change it. 

https://github.com/ethereum/consensus-specs/pull/3510/files#diff-e7ffff650f5182d12c49709d6f5d6833aeafa6caf8a78a133bc2a5664d2717c2R93

**barnabasbusa** 09:49
these values are currently set inside the client no?

**parithosh** 09:49
I'm not sure how they are set today, im only looking at what the PR changes 😅

**barnabasbusa** 09:49
I have a feeling that none of the internals are changing right now...

**barnabasbusa** 09:50
so its kinda working accidently

**barnabasbusa** 09:50
btw, any reason that these values are fields in the preset, instead of fields in the config?

**barnabasbusa** 09:51
I'd much rather have all the validator duties fields set in the config as a configurable parameter, rather than a compile time preset value.

**potuz** 10:31
Yes the PR wouldn't change the intervals at all, just configuration to pass the spectests

**jtraglia** 13:16
Ah okay. Thanks for the clarification. Yes, let's push to get this merged sooner then.

**jtraglia** 13:17
<@755590043632140352> are we okay with the current implementation or should we change it to use a static denominator (your idea)?

**barnabasbusa** 13:18
how can clients handle preset changes during runtime?

**jtraglia** 13:19
During runtime?

**barnabasbusa** 13:19
yes

**jtraglia** 13:19
I would expect clients to just ignore these new variables & run like normal.

**jtraglia** 13:20
But they wouldn't be loaded "during runtime". Just once at startup, no?

**barnabasbusa** 13:20
I'm saying that if we wanna change the slot time during runtime to something like 4.5 s

**jtraglia** 13:20
Oh, we wouldn't do that.

**barnabasbusa** 13:20
I'm arguing that the newly introduced flags should be config parameters not presets.

**jtraglia** 13:22
Oh I forgot which channel we were in lol. For eip7782 (shorter slots), we would switch to different preset values (eg `ATTESTATION_DUE_MS_EIP7782`) and that change would take effect at runtime.

**jtraglia** 13:23
Similar to how `MAX_BLOBS_PER_BLOCK` limits changed before.

**jtraglia** 13:24
But hmm, that is a config variable. Not sure it really makes a difference.

**barnabasbusa** 13:25
right now, I can run prysm at 3s slot time

**barnabasbusa** 13:25
on kurtosis with a single parameter change

**potuz** 13:25
preset is by definition a compilation time constant

**barnabasbusa** 13:25
Exactly

**jtraglia** 13:25
So these deadlines *must* be config variables?

**barnabasbusa** 13:25
so I really want `ATTESTATION_DUE_MS` and `AGGREGATE_DUE_MS` and all these values set in config.yaml not in presets/mainnet/phase0.yaml

**barnabasbusa** 13:25
otherwise testing is gonna be very difficult

**barnabasbusa** 13:26
if things are treated as constants we gonna be struggle to test variable slot times

**jtraglia** 13:27
You're wanting to tweak the values while testing?


### 2025-08-03

**dankrad.eth** 20:31
but if we encode them into constants like ATTESTATION_DUE_MS_GLAMSTERDAM then they could technically be presets as well? It woud just be "hardcoded per hard fork"?
Not saying this is the best idea though


### 2025-08-05

**potuz** 16:21
I think they will be like this, already <@592004585506340885> added some like those for 7732


### 2025-08-08

**potuz** 13:25
<@968526635735326741> <@795439202732867594> figured this is a good channel to ask. Are we looking at about 6 seconds to broadcast and aggregate and broadcast the aggregates 35K attestations today? is this number ballpark accurate? (35K attestations is the current beacon committee). I have a series of questions about broadcasting of attestations that I would like to ask and modifications that I would like to ask for your optinion, I think this is the right channel to ask, but if you want me to move elsewhere I can do that

**raulvk** 15:27
here is fine for me. sharing [my most recent notes](https://www.notion.so/efdn/Attestation-propagation-networking-perspective-247d9895554180d2991fd8602d5bb472) on attestation propagation at the networking layer, in case you find them useful

**potuz** 17:28
aggregating at source


### 2025-09-04

**misilva73** 07:30
Hi all! 
I posted yesterday my analysis on block propagation and attestation arrivals: https://ethresear.ch/t/an-analysis-of-attestation-timings-in-a-6-s-slot/23016


### 2026-03-02

**nflaig** 13:21
Hey all, was curious if anyone implemented a PoC already that can run on kurtosis, I only remember that Prysm did but not sure what's the status there.

been working on implementing this in Lodestar  based on what's in https://github.com/ethereum/consensus-specs/pull/4484 and wanna check if there is another client to interop with

currently custom fork `eip7782` which is on top of fulu but this should be easy to rebase on gloas
```yaml
participants:
  - el_type: geth
    cl_type: lodestar
    cl_image: ethpandaops/lodestar:eip7782
    count: 2

network_params:
  eip7782_fork_epoch: 1

additional_services:
  - dora

dora_params:
  image: "nflaig/dora:eip7782-support"
```
needs custom dora image and `github.com/nflaig/ethereum-package@eip7782` to support all params and make dora behave properly
[attachment: image.png]

**manunlp** 13:31
cc <@399309815517544451> who implemented the PoC in Prysm

**barnabasbusa** 13:46
wow

**milos88** 14:11
I worked on PoC setup for Kurtosis couple months ago. Here is detailed writing: https://notes.ethereum.org/@miloss/Prototyping_EIP-7782

I worked on Geth, Dora, and Kurtosis changes, while <@845691100072509460> worked on Prysm (I believe there was some overlap with <@399309815517544451>'s work). This was done on top of Fulu, so maybe some rebasing would be required.

**nflaig** 14:21
ah great, wasn't aware that this existed, dora, eth pakage changes etc. are likely same tweaks I did, you also used `eip7782_fork_epoch` separate fork so in theory should be able to interop

**nflaig** 19:24
I did give this a try but it looks like Prysm doesn't actually upgrade the state at the fork transition so the state fork version doesn't match with Lodestar and they disconnect each other. I am also not sure if Prysm implemented all other changes from https://github.com/ethereum/consensus-specs/pull/4484 like adjusting the rewards which would cause issues too. I guess for now it's probably best to wait for the spec to settle on this, and likely by then we wanna test it on top of gloas already.

**milos88** 22:15
<@845691100072509460> can provide more details on prysm changes
but yes, it would probably be the best to rebase on top of gloas when specs are finalized


### 2026-03-03

**jih2nn** 11:00
Hey! Yes my Prysm implementation mostly focused on refactors that lifting off hard-coded slot time. It did't implement state transition and changes in the spec PR because I didn't want to bother state-related boilerplates and the PR was still half-baked. After discussing Preston, we found that we had a similar idea of incrementally merging those refactors into Prysm, although I'm not sure if it ever executed.

I'm also not sure if we're okay with merging that spec PR, especially when the plan is to make it adjustable first and then decide target reduced slot time. Carl would be the right person who could provide clearer vision than myself, but if I were to share my two cents, client teams could work on refactoring any design decisions based on the assumption that slot time is 12s and/or invariable in the meantime IMHO.

**nflaig** 11:25
> client teams could work on refactoring any design decisions based on the assumption that slot time is 12s and/or invariable in the meantime IMHO
yeah, this was mostly what I had to fix in Lodestar


### 2026-06-30

**minage_17933** 23:53
[attachment: image.jpeg]
[attachment: image.jpeg]


### 2026-08-03


### 2026-08-06

**greystroke** 23:20
Have thevlean ethereum researchers expressed any opinions about what slot times they feel comfortable they'll be able to prove on consumer gpus in the next 2-3 years? It would be helpful to have rough sense of how aggressive we can be with shortening slot times without delaying the transition to zkproofs.

**tersec** 23:38
zk proofs are currently taking $50k (optimistically) or $100k USD hardware. none of this is realistically "consumer'

**tersec** 23:39
it's a centralization thing, one is ok with it or not, but nothing to do with "consumer"

**greystroke** 23:42
I think the logic is more that it is consumer available hardware and not confined to hard to procure ASICs requiring data center power infrastructure.  Besides, there are plenty of enthusiast whales who will drop $100k on gpus, especially if it profitable. Plenty of old school Ethereum miners did that from their garage/basement/shack.

**tersec** 23:45
ok, sure, different definition of "consumer", I guess. anyone can put together enough 5090s

**greystroke** 23:53
I feel like the ship has sailed on zkproving on consumer gpus that could,  at least in theory, be run on-prem with 8-16 GPUs, being the way forward. But do we have any idea how much this should constrain shorter slot times? I've heard <@486501030046203915> mention 10s as slot time that some lean teams may be supportive of as a start.


### 2026-08-07

**sky.cactus** 02:16
I wouldn't consider more than 1 GPU of any kind to be consumer.

**sky.cactus** 02:17
1x 5090 is the top end of "consumer" today in my book.


### 2026-08-08

**barnabemonnot** 12:08
Latency is a variable, but throughput is another. Trading off throughput against latency is a choice that we can make. In my view, we should get slot times to the lowest possible given physical constraints of round-the-world latencies, and bank on improving proving efficiency to increase throughput over time.

We can also make the choice to allow throughput far beyond what a consumer GPU can prove, as long as we’re reasonably confident it doesn’t lead to centralisation leading to rent or liveness issues (see https://ethresear.ch/t/decoupling-throughput-from-local-building/22004).


### 2026-08-09

**greystroke** 00:27
I think the question that we really need to answer here is to what degree should we let progress in proving times guide the slot times reductions? Should slot time reductions be constrained by progress in ZK proving? Or should we reduce slot times to what we feel the Ethereum ecosystem requires and put it on the provers to improve their algorithm efficiencies enough to keep up with the slot times the ecosystem requires sets for them?

**barnabemonnot** 06:56
Today proving remains a future need for the network, while shorter slots would deliver benefits immediately. 

But in my view, while we should have in mind as target the shortest possible slot times that a geodecentralised network allows for, latency and throughput are in dynamic conversation. Eg, we should never reduce throughput (by reducing the gas limit per second for instance), but maybe we should wait for hardware and software improvements before increasing it more, consistent with the slot times we have achieved in the meantime. So at the limit, 10s slot times may reduce throughput given the current SOTA proving, but by the time we have proving online, we’ll have created room for ample throughput increases consistent with a 10s slot time. And likely consistent with lower slot times too, but we have greater uncertainty over this today, so we should proceed iteratively


### 2026-08-10

**greystroke** 17:37
Would it be fair to say that Lean Ethereum researchers would prefer to keep slot times where they are, transition over to ZK proving, and then have progress on ZK proving speeds determine how fast we can lower slot times?


### 2026-08-11

**barnabemonnot** 21:24
I'm not sure I'd generalise this way, there is probably a greater emphasis on throughput from the people working on ZK, and they'd not be eagerly advocating for slot time reductions, but afaict they are not rejecting outright any change to the slot time.

Again I think 10s threads a good needle, where it's very very unlikely that we'd regret in the future having moved to 10s in Hegotá. And then as we progress on zk and consensus I expect more reductions will seem at hand, that we'll feel comfortable shipping if we feel we'd not regret them either.

**greystroke** 22:23
I feel like this proposal would be helped if we had someone from the lean ethereum team, such as <@269786774660710400>, state they are comfortable with a 10-second slot time. I can't think of any other reason people would not support shorter slot times otherwise.


### 2026-08-12

**sky.cactus** 07:32
I can definitely see regret in moving to 10s.  One can imagine a future where 10s vs 12s is negligible in terms of user experience and performance so the benefits are, overall, negligible.  We never reduce the slot time more than that for whatever reason(s).  However we end up having to deal with a bunch of problems caused by tooling built on top of Ethereum that assumed 12 seconds having weird bugs and bizarre behaviors.  Apps that were built and passed the walk away test (and developers walked away) don't work quite right anymore, and while none of them totally break they suffer from weird edge case things that are confusing to the user or result in a worse user experience.  So we end up getting negligible benefit and ecosystem wide frustration and overall reduced UX.

**barnabemonnot** 07:44
We started surveying apps (see here https://x.com/SourcifyEth/status/2086740760008012030) and poll some infras informally for now. Do you know example of apps that could break?

**sky.cactus** 07:49
The Interceptor (a browser extension that passes the walk away test) hard-codes block time because the RPC server doesn't provide a way to query for block time, and we didn't want to add a bunch of complexity to estimate block time by watching historical blocks for a feature that may never be needed.  Estimating blocks would have a bunch of edge cases, like along fork boundaries and when a slot is missed, that would need to be handled to do it correctly.


### 2026-08-13

**potuz** 11:50
Justin said we will have 1 second slots on Beam, so 10 seconds should be fine

**potuz** 11:53
I don't think this is a valid argument. Slot times were variable and unpredictable for the majority of Ethereum's existence. Even at the beacon chain launch we hardcoded ETH1 block times at 11 seconds. I can see regrets for other reasons related to the trade-off between tx/s vs latency for inclusion

**potuz** 11:56
I would also even dispute the time to confirmation: if we moved to 30 seconds slots with two or three aggregations we could just have single slot finality and be done with it.

**sky.cactus** 12:02
This would be much more compelling if the RPC provided a way to actually query the block time for a chain.  Since that isn't possible last I checked, even if people *knew* that block times after the merge could change in a hard fork, they can't actually code for that.

**potuz** 12:15
I'm not following, there's a timestamp that is available even on chain. And similarly the node exposes seconds per slot in the config endpoint if you're referring to that

**sky.cactus** 12:26
There is no `eth_getBlockTime` method.  This is for apps that are speaking to the execution client's RPC endpoint, not the internal config endpoint.

**sky.cactus** 12:27
Block timestamp is accessible, but it is non-trivial to *derive* the block time from that.  You have to deal with missed slots, changes around hard forks, etc. which are edge cases that will either cause support problems or require development time and complexity to implement.

**sky.cactus** 12:27
The easier solution is to just hard code the block time for Ethereum to 12 seconds and deal with hard forks manually when they happen (fail walk away test) or accept degraded user experience and bugs if it changes.

**potuz** 12:29
what do you mean? the block timestamp is literally the wallclock time at which the slot started that delivered that block. At any rate, adding that RPC endpoint and making it backwards compatible is absolutely trivial

**sky.cactus** 12:31
1. Add RPC.
2. Wait 2-5 years for adoption.
3. Change timestamp and accept that some walked-away apps from before (1) will degrade a bit.

**sky.cactus** 12:32
Block timestamp != time between blocks.

**sky.cactus** 12:33
Slot 1, t=0: block 1, t=0
Slot 2, t=12; <empty>
Slot 3, t=24; block 2, t=24
If you look at block timestamp here, you'll assume time between blocks is 24 seconds.

**sky.cactus** 12:34
Sorry, I think my terminology was bad.  I meant "slot time delta", not "block time".  Slot time delta (time between slots) is the thing that apps care about, and isn't available from the JSON-RPC server.

**l03443** 12:40
What's the share of missed slots atm? Seems you could just take the last N slots and take the average block time?

**sky.cactus** 12:45
Yes, that would be a reasonable strategy.  My claim isn't that it is impossible, just that it is not as trivial as it seems at first glance.  The fork issue is another one that immediately comes to mind, since there is no way I know of from the JSON-RPC to know when a fork is coming or has occurred, so you can't know when you should re-check.  You can constantly recheck and take the median, and when it moves you just have a brief bit of degredation.  Again, not impossible just more complicated than "get slot time delta" (the thing really desired).

**sky.cactus** 12:46
I suspect there are other issues I'm not thinking of (but maybe not).

**l03443** 12:51
I'm sure there are many valid concerns around reducing slot times but unless I'm missing something this seems like a very trivial thing to add? Doesn't even need to be part of the RPC spec, you just take a moving average of the last 1000 block times and no need for special handling around forks since it adjusts quickly

**sky.cactus** 12:52
"just take moving average over last 1000 block times" requires fetching the last 1000 blocks, which is not a reasonable thing to do for a web app.

**sky.cactus** 12:53
This *is* something that the execution clients could do trivially, they can just read the config and know what the slot time delta is.  The problem is that the execution clients do not (last I checked) expose this information to applications, which has resulted in applications hard-coding the block time.

**l03443** 12:59
How about this, once a day you fetch the last 100 blocks and take the average block time for the rest of the day, block time hardly changes anyways so just means whenever there's a fork you take a bit longer to confirm for a day or so. Sure having it on the rpc makes it easier to fetch, that also seems like something super quick to be added in clients

**sky.cactus** 13:00
"Once a day" doesn't really make sense for a web app that the user transiently browses.  They may only stay on your site for a few minutes, just long enough to do a transaction.

**sky.cactus** 13:00
I have several apps that I use for maybe 2 minutes total.  Just long enough to open -> transact -> wait for receipt -> close.

**sky.cactus** 13:02
The "wait for receipt" generally involves polling.  You need to know time between slots to know how frequently to poll.  Polling every second for data that is impossible to change in under 12 seconds is just a waste of bandwidth for the user, and whoever is providing the RPC.

**sky.cactus** 13:03
These are solvable problems, but the *right* place to solve the initial problem is the RPC server (execution clients) by adding a standardized way for wallets and apps to request the configured slot time.  Once that exists, then we hope that over time people start using it, and then maybe one day we can change it without breaking anything.

**sky.cactus** 13:03
All of this was just to make the illustrative argument that reducing slot time from 12 second to 10 seconds isn't a categorical win with no trade offs.

**sky.cactus** 13:03
Any time you change the tires of a moving bus full of children, there are risks.  No change is free.

**l03443** 13:11
> Once that exists, then we hope that over time people start using it, and then maybe one day we can change it without breaking anything.
Are you saying that we should postpone shortening slot times until this new standard is introduced and adopted? To me that seems overly cautious , especially when something has such trivial engineering fixes and might delay such clear benefits for the chain (UX, defi, censorship resistance ..)

**sky.cactus** 13:14
A. I think if we want to be futzing with slot times long term, we should make it so apps can get the slot time trivially.
B. I think that changing slot times (or anything else) comes with some unknown set of risks and any single change should be worth that risk.
C. I am not convinced that changing slot time from 12 to 10 will have a meaningful impact on Ethereum in the grand scheme of things.

**sky.cactus** 13:14
I don't hold a strong "definitely don't change slot time" position.  My position is more that we should not treat it as something that can be changed with no risk/consequence and we should not just do whatever our hearts desire with it.

**potuz** 13:20
why missed slots are an issue? I don't understand, both timestamp and block height are already available

**sky.cactus** 13:23
I don't believe slot height is present in the block header.  Only block height and block time.  Given 2 blocks, you cannot strongly infer what the time between slots is, you can only weakly infer it (educated guess).

**potuz** 13:44
block height is present === EL side,  timestamp is present == slot side.

**potuz** 13:44
so a missed slot can be computed from these two numbers.

**sky.cactus** 13:47
Only if you know time between slots.

**potuz** 13:50
yes, and you know it now, and if it ever changes then that will go in an RPC, and moreover there's plenty of time for adoption cause already in Gloas also the slot number will be available, not only the timestamp, so those two can be actually made independent right now

**sky.cactus** 13:50
> if it ever changes then that will go in an RPC
It needs to go into an RPC *before* it changes, not after.

**sky.cactus** 13:55
Today, if you are building a web app and you want to know how frequently to poll the RPC server (execution client) for updates (e.g., 12 seconds) there are two options:
1. Hard code it to 12 seconds.
2. Track time between blocks and assume the median (over some sample) is the slot time and poll that often.
If you choose (1), then when Ethereum changes the block time in a hard fork you will be polling at incorrect intervals.  If you choose (2), then you have added complexity in your code for something that *may* never be needed, and your app may poll at incorrect intervals sometimes.

**potuz** 14:03
the point is that it is going right now before it changes, the slot is going right now

**sky.cactus** 14:05
What do you mean "the slot is going right now"?

**potuz** 14:07
on Gloas the slot number will be available directly, together with block number and timestamp

**sky.cactus** 14:07
In block headers returned to JSON-RPC clients?

**sky.cactus** 14:08
As in, `eth_getBlockByNumber('latest')` will include a slot number in its response?


### 2026-09-16

**barnabemonnot** 08:49
Wrote a bit recently, here are two tweets:
- Attestation propagation continues to improve https://x.com/barnabemonnot/status/2099473589200171353
- Swap failure rates increase with longer slots, execution quality improves with shorter slots https://x.com/barnabemonnot/status/2100140221371187350

Still active on specs, hopefully merged some time this week, and now doing outreach to possible 4788 consumers that would be affected by a slot time change.


### 2026-09-18

**barnabemonnot** 17:25
We released a big piece yesterday with perspectives from many corners of the ecosystem, on why shorter slots matter: https://ethlabs.org/writings/quick-slots-ecosystem.html


### 2026-09-19

**potuz** 14:03
I wrote this half baked idea that may interest someone here https://www.potuz.net/posts/quick-blocks/

**cskiraly** 14:25
Quick blocks without quick slots


### 2026-09-25

**barnabemonnot** 10:02
Specs were merged! 🥳  https://github.com/ethereum/consensus-specs/pull/5592
Next step: Update the EIP and get that merged as well (need sign off)


### 2026-09-28

**barnabasbusa** 11:25
hey, I'm just getting back from holiday, so might have missed some discussion about why we need `MIN_BLOB_DATA_RETENTION_MS` at all. Shouldn't blob retention be a function of some epochs? Why would we ever wanna keep it 18d if we can get away with less time, due to shorter slots?

**barnabasbusa** 11:54
I assume rollups might be hardcoding time not epochs?

**barnabemonnot** 11:56
The reason it was set to 18d afaik was to accommodate for optimistic rollups using 7 day challenge windows. In the worst case, an adversary and a challenger can each use up to 7 days for their answers in a dispute, i.e., a max dispute time of 14d. I believe 18d was chosen because smallest power of 2 (4096 epochs) that is greater than 14d.

So it's not that "we can get away with less time", if that time is a wall-clock constraint more than an epoch-based one.

**barnabasbusa** 11:56
ok. I was under the assumptions that rollups used epochs not seconds for their challenge windows.

**barnabasbusa** 11:57
But I guess the challange window is more human focused not machine focused, so we wanna keep it actually 7d even if we have shorter slots.

**barnabasbusa** 11:57
Thanks

**barnabemonnot** 11:59
Actually recently L2Beat communicated that 5 days window was good enough for optimistic rollups, and there were active discussions to socially coordinate around an even lower number

**barnabemonnot** 12:00
I would be personally fine with reducing the blob retention window, but this should be a more intentional decision imo, not happen as a side effect of shortening slot (where the principle is to try and keep every invariant as much as we can)

**barnabasbusa** 12:00
do we still need slot_duration_ms?

**barnabasbusa** 12:00
couldn't we drop that in favor of the new array?

**barnabasbusa** 12:00
wow I just realized that we went from seconds_per_slot to slot_duration_ms and now slot_duration_schedule 😂

**barnabasbusa** 12:01
should have skipped the middle man, and go straight for the array

**m.kalinin** 12:01
Another input to `MIN_BLOB_DATA_RETENTION_MS` was the period of time required for inactivity leak to fix finality

**barnabemonnot** 12:01
I believe the specs drop slot_duration_ms

**barnabasbusa** 12:01
I don't think its gonna be easy to drop yet

**barnabasbusa** 12:02
as all clients have migrated to that value already

**barnabasbusa** 12:02
Guess once we have shipped 8198 then we can look into cleaning up the redundant config value


### 2026-09-29

**barnabasbusa** 15:02
```yaml
participants:
  - el_type: ethrex
    el_image: ethpandaops/ethrex:focil-devnet-0
    cl_type: consensoor
    cl_image: ethpandaops/consensoor:main
    count: 2
network_params:
  preset: mainnet
  slot_duration_ms: 12000
  gloas_fork_epoch: 1
  heze_fork_epoch: 2
  eip8198_fork_epoch: 3
  slot_duration_schedule:
    - epoch: 3
      slot_duration_ms: 10000
ethereum_genesis_generator_params:
  image: ethpandaops/ethereum-genesis-generator:fix-slot-schedule-passthrough
dora_params:
  image: ethpandaops/dora:bbusa-eip8198-slot-schedule
additional_services:
  - dora
  - spamoor
```

you can run this with: `kurtosis run github.com/ethpandaops/ethereum-package@feat/eip8198-shorter-slots --args-file above.yaml`

**terencechain** 15:30
thanks for this, will  test with https://github.com/OffchainLabs/prysm/pull/17260

**barnabasbusa** 15:54
it’s on top of focil

**terencechain** 15:58
shit we need focil then


## Thread: Quick blocks without quick slots


### 2026-09-19

**cskiraly** 14:26
I like the idea of more smaller blocks in a slot. Just a note that I had a somewhat similar proposal called Rapidblocks, although I was focusing on the multi-builder aspect of it. 

Anyway, one of the issues we have I think is the 1-1 coupling between the build granularity and the consensus "slot". The two doesn't have to be the same, and that unlocks various pipelining opportunities, whether same builder or between builders.

**terencechain** 14:56
You lose the slight (20%) faster finality in that world, with the tradeoffs even better UX but more spec complexity. It also feels less forward compatible with decoupled consensus but i haven't studied closely there

**terencechain** 15:10
Ahh but this is not a slot auction, You are committing block hash. I dont understand how we can claim 4s inclusion time. A tx needs to be first the commitment then the reveal. So a tx released at `t=4.1s` cant be included at `t=8s`, it can only be included in `t=12s` right
Perhaps you meant 6s.
- Waiting for the next commitment: 0–4s, avg 2.
- Wait ingfor reveal after commitment: always 4s.

