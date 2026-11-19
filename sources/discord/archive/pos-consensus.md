# #pos-consensus

Eth R&D Discord, category: Consensus R&D. Source: github.com/ethereum/eth-rnd-archive.


### 2019-08-01

**bitfalls** 23:28
Hi all, I'm planning a new post on justification / finalization and had a lot of comments already from a few people, but the consensus seems to be that this is currently a little confusing for anyone not truly in it to understand. Here is a draft: https://our.status.im/p/54e0ce3c-6fcc-4b98-8354-c0736a2c2d83/

Mainly, two things I discussed with Justin (is he not in these channels? I cannot tag him) are still confusing and seem like they're missing a big part on my end in order to "click" well enough for me to explain this to others.

If we assume the following general finality criterion:

> let `r_n, r_{n+1}, ..., r_m` be roots on the same forks at epochs `n, n+1, ..., m`. If `r_n, ..., r_{m-1}` are justified and there is a 2/3 vote from `r_n` (the source) to `r_m` (the target) then `r_n` can be safely considered finalized

According to above, my logic says that all `r_{n<x<m}` are ALSO finalized because they are justified and older than the target being voted on by 2/3. Why, then, do we bother with the rules in the justification docs (234, 23, 12) rather than just say that any pair of epochs that is justified with the largest time between them immediately finalizes the older epoch as long as the no-surround rule isn't broken?

**bitfalls** 23:29
Another thing Justin mentioned -  "If 2/3 of validators agree on a pair of epochs such that the source epoch is justified, then the target epoch is also justified.". From this, in my mind, it follows that each justification also immediately results in a finalization, because the requirement is fulfilled - i.e. two justified epochs with one that is older.

I also asked about why there's no 1-4 rule if we're already being explicit about cases, and his answer was "1-4 only works for finality if 1, 2 and 3 are justified and the beacon state doesn’t store enough information" which, again, to me is confusing because a) how can a beacon state not store enough information without taking this edge case into consideration and preventing it during development, and b) how much information is enough information?

I'm looking for major plotholes in my understanding of this whole thing to really drive it home, so I'd appreciate it if anyone could let me know if I seem to be misinterpreting something as Justin and I have realized that this short-form text medium (twitter messages, essentially) isn't the best for in depth discussion of this type.

Would anyone be interested in a sort of "webinar" of this where someone would literally be drawing slots and blocks on screen and making assumptions about blocks, votes, numbers and forks in order to end up with a new diagram and an explainer covering different cases? I can draw if need be, guided by people's explanations.


### 2019-08-02

**djrtwo** 04:17
So we cant just finalize an epoch if two pairs are sequential. We can only do so if the second has the first as the source. You could imagine both having the same source K in the past and no finality was earned. 

This more general case where n is the source for m and all are justified in between is a natural extension to just the normal ffg sequential justification/finalization criteria. This is very similar to the sequential case because the holes are "filled" so you can keep the no surround and no double vote and cant interweave between n and m to break the safety proof

**djrtwo** 04:29
The reason we have these additional cases is because we do a few things (1) we allow attestations to be included on chain during the current and next epoch (2) we eagerly try to justify/finalize with attestations from the current epoch but also try again in the next and (3) attesters attempt to vote on justification based on the state of the chain at the time they attest. These combine in such a way where you might get non-trivial combinations of justification with varied sources. 

For example, say last justified during epoch 10 is epoch 8. The attesters of epoch 10 attempt to justify 10 with source 8 (8->10). At the end of epoch 10, not quite enough attestations made it on chain to justify 10 so at the start of epoch 11, 8 is still the last justified. Now attesters at epoch 11 attempt to justify 11 with source 8 (8->11). By the end of epoch 11, enough (8->10) made it on chain to justify 10, but not enough (8->11) made it yet. So at the start of epoch 12, attesters attempt (10->12). At the end of epoch 12, the all of the attestations from prev epoch (8->11) make it and enough from current (10->12)

Yay! We have finalized epoch 10 by satisfying that (10->12) is justified and all epochs in between (11) are justified as well regardless of their source

**djrtwo** 04:30
You can construct similar such scenarios for each of the 4 finality cases in the spec due to the way things can delay and be included

**djrtwo** 04:31
We have an almost complete paper taking the original ffg proofs and putting them in a more concrete pos instantiation with lmd ghost and proving the new more general finality cases. Will share this publicly very soon

**djrtwo** 04:33
I havent yet had a chance to review your draft but very happy to answer more questions here and review it as well. Ill be off most of next week but can do a video session the follwing week if there is demand

**bitfalls** 07:52
Fantastic, thank you, parsing this!

**djrtwo** 13:19
Oh and finalizing 1->4  with 2 and 3 justified in the middle isnt unlikely, its impossible given how we only allow attestations on during their epoch and the next. If we gave attestations 3 epochs to be included, then we could get this k=3 kind of justification

**djrtwo** 13:21
We could generalize the rule for k=N if we allowed attestations to be included for arbitrary lengths but the beacon chain doesnt remember enough information about past states to do this forever. The longer we allow attestations to be included from the past, the more shufflings a client would have to keep around for validation

**djrtwo** 13:22
And for decreasingly likely finality situations

**lightclient** 16:02
in ssz, what is the `hash_tree_root` of an element in a list that has not been initialized?

**protolambda** 16:02
zeroes? And then don't forget the length mix in

**raulj** 16:03
Hey <@543900561460822016> you mean if you have something like `[1024]*Crosslink`?

**raulj** 16:03
it will just be zero values

**protolambda** 16:04
for vectors you would use the hash of the zero-filled object of a crosslink (above). Not zeroes

**lightclient** 16:04
i'm just thinking of a simple example right now -- a List of containers with a max size of 8

**lightclient** 16:05
the root of that should be h(zero_hash(3), zero_hash(0)), right?

**lightclient** 16:05
in the case the length == 0

**protolambda** 16:05
element that has not been initialized? you mean the root of an empty list? Because non-existent elements do not have hashes defined...

**lightclient** 16:05
yeah, the root of an empty list

**protolambda** 16:06
empty list wouldn't have any elements.. So that should be h(0, 0)

**lightclient** 16:06
hmm interesting

**protolambda** 16:08
oh wait, and pad to limit, forgot that

**protolambda** 16:08
thought you meant to say a container element of size 8 fields.

**lightclient** 16:08
so in this case:

```
class Message(Serializable):
    fields = [
        ('timestamp', uint64),
        ('message', Vector(uint8, 32)),
    ]

class BazaarState(Serializable):
    fields = [
        ('new_messages', List(Message, 8))
    ]

bazaar_state_pre = BazaarState(
    new_messages=[]
)
```

**lightclient** 16:08
maybe this is clearer ^^

**protolambda** 16:09
A list, with limit of 8, length of 0, always has a `h(zero_hashes(3), zero_hashes(0))` as hash.

**protolambda** 16:10
Sorry, was confused by the un-initialized wording still. Empty lists are just empty lists; leafs fully padded from 0 to limit, merkleized, and with length mix in. Reduced to just 1 hash of two different zero hashes

**lightclient** 16:13
Sorry for the confusion!  I think i got it now 😃

**protolambda** 16:13
so that would be `h(h((h(0,0), h(0,0)), (h(0,0), h(0,0))),   0)`


### 2019-08-08

**bitfalls** 13:10
Hey all, been talking to  <@545555441518772225> about this and we've been racking our brains on how there can ever even be a fork on the beacon chain, if there's only ever a single proposer per slot, who everyone knows about at least an epoch in advance.

The only scenario I could think of was latency - if V1 in S1 proposes but S1.block doesn't reach V2 in S2 before S2 block has already been submitted and proposed, so S2.block is based on S0.block, then we can fork.

What other scenarios are there?

**bitfalls** 18:30
🦗🦗🦗

**protolambda** 18:35
Danny is offline this week, and Justin/V only read gitter/telegram. I can give you the short answer though; there may always be actors that either do not care enough, or simply try to attack, and build on older blocks. Pretty simple, need more context to see what you really mean with "forking". You are concerned about the forking in an everyone-is-honest case?

**protolambda** 18:36
<@387303511626350593>

**bitfalls** 18:39
No, in general, when can a fork even happen. If the proposer is known, there's no way for someone else to propose a block and stay unslashed, it's immediately visible, no? I was thinking some more about the fork case in Justin's slides from my post (https://our.status.im/two-point-oh-justification-and-finalization/) and couldn't figure out when / how it would occur.

**protolambda** 18:41
So, someone may not see a block, or wants to prevent a certain transfer/slashing from being included, and then builds on an older block. Short term that could work, but yes, longterm there is justification and finalization to pull through the will of the majority

**bitfalls** 18:43
Right, so censorship by temporary god-validator, or latency, that's the scenarios we came up with too. So can we discuss the censorship scenario a bit, how that would work? Why it would even need J/F if it's pulled off, attested to, and successfully included in the chain? If it's auto-legit now, what would make it less legit in one to four epochs of time to discard it?

**protolambda** 18:48
If someone censors (or carelessly doesn't include) others can still do so on top of the minimal work of the censor. No problem there. The problem is when someone decides to undo more work by others, and forks to achieve that.

**bitfalls** 19:04
> The problem is when someone decides to undo more work by others, and forks to achieve that.

Let's dive into this. The way I see it, we have 3 attack types in Eth2:

- DoS of beacon nodes or validators, because they're known at least 1 epoch in advance.
- Smoke bomb attacks by masking votes with timed attestation messages and causing a split.
- what you said above.

Can we go into the mechanics of doing that undo? In my mind that's still not feasible - a proposer picks a block he'd like to start the fork from. Let's assume that's _after_ the last finalized block, so within, what, 3 epochs or so? Anyway, let's assume the attacker wants to change 2 epochs old work, so some 128 slots. He picks a slot to start from, and then what? He can't hurry time, he's already behind and will be ignored. He can't propose if it's not his turn to propose, so he'd have to pick a slot where he was proposer and hope it's before his target reversal slot, but after the last finalized epoch. Tough sell. How can he do it?

Sorry if this is stupid, I'm just trying to catch up and get my head in sync with this. No matter how much stuff I read, it doesn't seem feasible to attack the network like this, unless a proposer's word is automatically confirmed (and thus attested to by the rest of the committee) in which case it's unclear to me how that proposer would ever be defeated.

Is there a paper or overview of this type of attack I could read? Scenarios in which it works and how to prevent it.

**protolambda** 19:06
You're right that a lot of things make it quite hard to execute, but that's the intention, to justify/finalize fast.

**protolambda** 19:16
I think there's another paper coming up on "gasper", you can ask Danny when he is back to dive deeper into their work with you.

**bitfalls** 19:22
I read that, it's quite good and digestible, though it diverges from eth2 a bit... in terms of attacks it only covers smoke bombs, this not so much.

**agemanning** 22:15
Have you considered network fragmentation. Two subsets of nodes receive blocks faster amongst themselves. They often each see the other subset as not proposing a block and create competing chains.


### 2019-08-09

**agemanning** 00:19
<@449019668296892420> - Thinking about syncing with the new RPC. If we are on a fork and HELLO a peer that is ahead of us. We  request blocks up to our head slot, however we could find that the block returned from a peer at our head slot is not the same as our head block. We would then have to get all blocks on the peers fork from the last finalized block (or binary serarch until we agree on a block and slot. i.e a common ancestor). It seems it would be more efficient if we could just ask for all the hashes and filter out which we dont need rather than requesting entire blocks to find the common ancestor?
And the use RecentBeaconBlocks. If we get a block with an unknown parent, it seems we can only ask for a single block at a time. I,.e get me parent 1.. then another request, get me parent 2 etc. We wouldn't have a list of block hahses to request and would have to do multiple requests? Would it not be more efficient to be able to ask for a number of blocks in the recent past rather than multiple requests each block with an unknown parent?
Is there something I'm missing in how you imagine the syncing logic to go?

**arnetheduck** 08:50
yes, that's pretty much it - you're right that in the particular case of ending up on mismatching forks, there's overhead to transmitting full blocks instead of hashes and we briefly discussed whether it should be possible to make a similar query but getting roots instead (or some arbitrary nesting depth of the merkle tree for example) - that said, such cases should be rare - if you're syncing up from a restart long past (first start), whatever happens around head is negligible (you should already be listening to blocks/attestations before starting the sync so you're already collecting "recent" stuff) and in the case it's recent - well - it's not too many blocks. the key idea behind simplifying the protocol was that in the common case of a missed block or a long sync, getting whole blocks without additional round trips was a nice and easy way to get started and get some numbers on what other requests would be sensible to add, and we can experiment with that once interop is running. an easy strategy to start with is to ask by block hash on orphan attestations and ask by range on orphan blocks, perhaps an epoch at a time (considering known finalization/justification points). consider also that for a long sync, you don't really want to ask for headers first then ask for those headers one by one - not only does that create large requests with long lists of hashes - it also requires an inefficient database lookup by hash for whoever is responding where blocks must be fetched one-by-one from store because they could literally be anything...

**arnetheduck** 08:51
long story short - we should for sure consider adding a few more "helper" requests once the basics are working well.

**arnetheduck** 08:51
<@498009160982724610> ^

**agemanning** 08:56
Yep  ok sounds good. The next thing I came accross is keeping the NULL ssz state in the RecentBeaconBlock response. I know we discussed this, but the 1:1 mapping was good when we didn't have full blocks, now that we have full blocks, we can tell which block our peer has easily (using the slot for example). With the SSZ encoding, to have a NULL in a list of objects, I think we add extra bytes on all objects that are not NULL. So it seems to me that having the 1:1 mapping, bloats the response and we gain very little. What do you think?


### 2019-08-12

**djrtwo** 16:02
> What other scenarios are there?

<@387303511626350593> So one thing you are not taking into account is that the randomness used has a lookahead of 1 epoch. The thing is that if there is not general consensus on the prior epoch (no justification and two viable forks maybe due to latency, maybe due to some network partition), then the proposer (and entire committee shuffling for that matter) for slot `N` on each fork will almost certainly be different in most cases.

**djrtwo** 16:03
You are right in noting that these scenarios are tough to come up with and that the fork choice is generally very stable. The most forking we expect in non-attack scenarios is due to latency and proposer at `N + 1` not seeing the block built at `N` and thus building on some block `< N`

**bitfalls** 16:04
Thank you, makes sense!


### 2019-08-20

**gregthegreek** 20:15
Did we finalize a validator<>beacon chain api

**terencechain** 20:16
this is what we have been using, and it's similar to the lighthouse one as well : )

**terencechain** 20:16
https://api.prylabs.net

**terencechain** 20:16
which is derived from https://github.com/prysmaticlabs/ethereumapis

**gregthegreek** 20:26
K so I'm going to assume that NO we have NOT finalized an rpc

**mpetrunic** 20:29
https://github.com/ethereum/eth2.0-specs/tree/dev/specs/validator

**mpetrunic** 20:29
there is a swagger d9ocs for validator api

**terencechain** 20:34
yea i dont think we have a finalized rpc version yet

**gregthegreek** 20:38
I would like to prioritize this .. lets not repeat ETH1.x

**prestonvanloon** 20:47
we have a pretty well documented definition that <@363800010518822915> shared up there. We'd love any feedback

**prestonvanloon** 20:48
https://github.com/prysmaticlabs/ethereumapis

**gregthegreek** 22:37
will create an issue for this tomorrow...

**djrtwo** 22:38
I believe what is in the eth2.0 specs repo is the standard and that multiple clients are working toward it. Beyond that, multiple clients have been extending user APIs and I hope to bring these into https://github.com/ethereum/eth2.0-apis

**djrtwo** 22:39
^ just migrated the validator api spec to eth2.0-apis the other day to move standardization, convo, and testing there

**gregthegreek** 22:39
oh ok awesome

**djrtwo** 22:39
Part of the survey is to see if clients are using this validator API or not and if any issues

**gregthegreek** 22:39
yeah we're responding tomorrow .. we all just got to berlin

**djrtwo** 22:39
nice! happy jetlag 🙂

**gregthegreek** 22:40
🙃

**gregthegreek** 22:40
I think it's fair to start spec'ing out a beacon chain API as well

**djrtwo** 22:41
absolutely. I am aware of prysm and lighthouse working independently on this effort. From my understanding there is a large overlap in their initial APIs

**djrtwo** 22:41
was going to prod people to bring it to the eth2.0-apis repo soon

**gregthegreek** 22:41
ok greeaat

**gregthegreek** 22:42
with those two in mind I'll probably kickstart a barebones wrapper that an ethers/web3.js could piggy back off of

**djrtwo** 22:43
👍


### 2019-08-21

**paulhauner** 01:15
We've had a Swagger API kicking for a while with the intention of proposing it -- I'll get onto it now

**sproul** 02:30
I've just noticed that it seems like validators can propose blocks at slot 0, meaning you end up with two distinct blocks at slot 0 in the same chain -- the genesis block and the proposed one. This seems strange from a consistency PoV, and there doesn't seem to be a test for it currently, so just wanted to confirm this is the intended behaviour?

**sproul** 02:38
Oh, actually it looks like fork choice forbids this with the check `assert block.slot > compute_start_slot_of_epoch(store.finalized_checkpoint.epoch)`, here: https://github.com/ethereum/eth2.0-specs/blob/v0.8.2/specs/core/0_fork-choice.md#on_block

**djrtwo** 02:56
You are correct in that there is nothing really stopping a proposer from proposing for slot 0, but the state transition would prevent ever processing a block other than genesis as valid for slot 0.

To process a block, you must have a valid pre-state _and_ the block must be at a slot greater than the slot of the pre-state. The genesis state is the only valid pre-state that you can start with and is defined as slot=0, so no proposed block at slot=0 will be valid

**djrtwo** 02:56
assuming you could produce a valid block at slot 0 other than the genesis block, then yes, the fork choice does protect in this case as well

**paulhauner** 03:41
Just posted an issue in the API repo about if we should use markdown instead of Swagger

https://github.com/ethereum/eth2.0-APIs/issues/1

**terencechain** 03:59
also opened an issue to gather feedback for the api we've been working on last 2 months

**terencechain** 03:59
https://github.com/ethereum/eth2.0-APIs/issues/2

**paulhauner** 04:00
<@363800010518822915>, I see "blocks by slot" returns _all_ blocks at that slot, not just the canonical ones?

**paulhauner** 04:00
How do you determine which is canonical?

**paulhauner** 04:01
I would have thought "blocks by slot" should return _only_ the canonical block? (I'm not sure how eth1 works, trying to figure it out)

**paulhauner** 04:02
Also, regarding "blocks by epoch", I think there's an opportunity for confusion between "I want all blocks in an epoch" vs "I want the start block, because I'm trying to get the finalized/justified block from an epoch"

**prestonvanloon** 04:05
<@361447803194441738> that is a good point that if you don't specify that you only want canonical blocks back in the response, then you wouldn't be able to identify which blocks are canonical in the beacon node's point of view with the ListBlocksResponse. The only use case we had imagined for this returning non-canonical blocks is during a time of contention in the network and it would make for some visual representation of what is going on.

**prestonvanloon** 04:07
Great feedback that the intention isn't clear with "blocks by epoch". The original intent is that "by epoch" would be the grouping modifier as we have "by slot" or "by root" grouping.

**arnetheduck** 12:02
so technically, there's nothing preventing the network being launched without a public/common api really - as long as the consensus is working and the eth2 network itself is healthy, public api's and the like are cherries on top - true, it would be somewhat dissatisfying not to have something, but I don't think of the api as a critical launch feature (unlike base networking layer etc), specially not a "common" one, because we have nothing that can inform us of real user needs and there's a clear risk of overdesigning it at this stage

**arnetheduck** 12:04
similar to the networking API, it seems prudent to err on the side of caution before throwing all kinds of requests in there that "could" be useful - every request you have to implement carries a cost in terms of bandwidth, attack surface, performance (think database indices etc), etc

**djrtwo** 17:30
> so technically, there's nothing preventing the network being launched without a public/common api really

Very much agreed. That's one reason these APIs have been pulled out of the eth2.0 specs. I standards to be formed over time through discussions and single-client experimentation, and I really wanted the release cycle of these standards to be decoupled from the mission critical core specs.

> similar to the networking API, it seems prudent to err on the side of caution before throwing all kinds of requests in there that "could" be useful 

Also agreed. We can move slowly in the API repo and make it clear that these things are not core specs and are in heavy R&D

**djrtwo** 17:32
> every request you have to implement carries a cost in terms of bandwidth, attack surface, performance (think database indices etc), etc

It is important to note that these RPC calls are _not_ to be generally open on the p2p network as opposed to what is in the network spec. The manager of a client should have the ability to turn these features on/off and dictate who is actually allowed to tap into and call them. There is  certainly an attack surface, but in the normal case in which the user running the node is the user accessing the node via RPC, a lot of the attack surface is reduced


### 2019-08-22

**paulhauner** 05:49
First shot at a minimal (non-validator-specific) API definition: https://github.com/ethereum/eth2.0-APIs/pull/3

**raulj** 13:38
Hey <@361447803194441738> we’ve been actively working on that for the past 2 months, is there a way we can consolidate our efforts?

**raulj** 13:38
https://github.com/prysmaticlabs/ethereumapis

**raulj** 13:39
We’ve been specifically iterating on it for interop

**raulj** 13:39
But makes more sense if we can all work on a shared effort rather than each client team building the same thing from scratch

**prestonvanloon** 14:49
Regarding swagger vs markdown; we surveyed a few future downstream projects and the majority preferred strongly typed schema over loose definitions. Additional feedback we received was that eth1 API implementations often had fragmentation where some clients implimented some features where others didn't or it was under a different path. 

We put a lot of effort, time, and careful thinking into these API schema. We'd be happy to move under github.com/ethereum or have the new repo mirror the schema in markdown if that is preferred for a plain text overview.

**paulhauner** 20:37
I agree that practically all consumers will prefer a strongly typed definition, I certainly would. The reason I was starting from the loosely-typed one is so it’s easy to maintain during spec updates over the following phases and so it can be relevant to gRPC and HTTP. My thinking is that we can create strongly-typed Swagger implementations tied to the markdown API + spec version, at significant checkpoints, whenever we want.

I’m down to incorporate your works and I certainly didn’t mean to discard them (I used them for reference). It just appeared to me that they’re primarily in protobuf, while I was primarily trying to define an HTTP api (as per previous discussions). I figured you could add your input via the PR. 

How do you want to move forward with including your works? Do you agree with trying to define a minimal set of endpoints first, or do you just want to make a big PR with everything in it? My preference is to start minimal because we get more eyes on the PR, less contention and it’s becomes more likely to have full coverage from clients.

**paulhauner** 23:23
Hey <@311971895828283393> and <@399309815517544451>, I made a [comment](https://github.com/ethereum/eth2.0-APIs/pull/3#issuecomment-524114252) on my API PR that compares our approaches. Maybe this can help us find the best approach? 🙂


### 2019-08-23

**prestonvanloon** 00:12
I think we agree on the same points here. We chose to document the API in the protobuf defintions as a way to realize that the decisions made in this API have impact on downstream implementors. Reordering, renaming, and other invasive operations on message types has a real impact on teams building on ETH2 in phase 0 and future phases. We support JSON over HTTP as well as gRPC, which is why you'll see http paths on every service method. 

It sounds like the main issues are around the format, perhaps for readability sake? 
We can generate markdown with ease using the protobuf definitions. See this example: https://github.com/pseudomuto/protoc-gen-doc/blob/master/examples/doc/example.md. We still gain the generative properties and ridge format of protocol buffer definitions without hindering reader experience. 

The second issue seems to be around the amount of endpoints; this can be a non-issue by only implementing a subset and indicating this with ListImplementedServices.

We would love more eyes on this in general, we have documentation rational backing API decisions and we'd be happy to add any reasoning that was not captured in the documentation.

I'll address your PR comments in the PR, if thats OK

**paulhauner** 00:29
Cool, sounds good. Thanks!

Basically, I'm expressing a preference for a loosely-typed spec that is more-often-correct vs a less-often-correct, strongly-typed spec. I assume a loosely-typed markdown document will be more actively maintained by a wider base of contributors than something like protobuf or swagger.

My preference is for a loosely-typed, often updated base specification and additional strongly-typed superset specifications (e.g., protobuf for gRPC, openapi for HTTP, openrpc for JSON RPC, etc).

**prestonvanloon** 00:31
I think that might be our disagreement. Once we launch with an API, it is difficult to undo or make radical changes as downstream projects have already built on it. Likewise, markdown is hard to test for breaking changes. How is a protobuf definition less correct?

**paulhauner** 00:41
Presently our core data model (the spec) is unstable so I don't think anyone is going to be getting a stable API for a few months at least.

The protobuf definition is incorrect whenever the spec data model structures change. A loosely defined spec can stay correct through a much larger set of spec changes.

**paulhauner** 00:49
In fact, "loosely-typed" is not really the right word here. I'm talking about type-aliased. Markdown just aliases to the whatever spec version you're using, something like protobuf or openapi needs to be either incomplete or redefine the datastruture AFAIK

**prestonvanloon** 00:49
The spec is frozen for phase 0, why wouldn't we have a stable API for months?

**paulhauner** 00:50
I don't think it's frozen forever? There's a bunch of `post-freeze` changes.

Regardless, we're going to have to start the following phases soon and they're not stable.

**prestonvanloon** 00:56
In any case, the `alpha` indicator in versioning signals that it is not the final final one. Personally, I wouldn't start building/designing an API until the spec is final. I understood that only bug fixes were allowed for phase 0, which wouldn't likely have model changes

**protolambda** 01:03
I think although it's frozen, things like the temporary removal of transfers need to be considered. And then there may be new change proposals based on interop lock-in. Just defining a minimal base will also help test the complicated queries, and provide a fallback when these more complicated API break for whatever reason.

**raulj** 01:20
Why not just proceed with the `alpha` versioning approach for now? We have had very, very few model changes

**paulhauner** 01:25
I don't really mind what the versioning scheme is. I'm just not convinced that we should define the API in protobuf when it seems the status quo is to provide HTTP as a minimum. If we're going to support HTTP, gRPC, JSON RPC, etc. then I don't see why we would pick protobuf instead of some other format.

**paulhauner** 01:25
I'm totally down with the gRPC service being defined in protobuf, and openapi being used to concretely define the HTTP service.

**paulhauner** 01:26
It just seems to make sense to base both of those specifications from some base, more abstract specification

**prestonvanloon** 01:26
We do provide HTTP and none of this is a requirement. Clients may choose only to implement the JSON over HTTP, or clients may choose to implement the gRPC model (and get JSON over HTTP for free)

**paulhauner** 01:27
I know you provide HTTP, what I'm talking about is how we all agree upon common API endpoints. I don't think that protobuf is the right language for that task.

**paulhauner** 01:29
It's ideal if your HTTP service is a wrapper over your gRPC service, like in your case

**paulhauner** 01:29
But I don't see how this is going to be the case for other teams

**paulhauner** 01:31
It doesn't seem natural to define a HTTP API as a translation of a protobuf file if you're not already using gRPC

**prestonvanloon** 01:31
Clients don’t have to literately use the protobuf gRPC stubs, they can use the generated openapi if that is their preference. The markdown alternative doesn’t provide any code generation, but all three formats can be derived from protobuf files

**prestonvanloon** 01:35
We probably will never get 100% agreement on either approach. I had suggested that this new repo can be a markdown mirror where the API are aligned at least. It may cause some confusion when there is conflicting in either repository so maintenance costs are increased. We thought this was a great idea to solve many problems, but we understand not everyone will agree

**raulj** 01:38
Would be great to get some input from other teams as well regarding these approaches so we can have a holistic picture of pros/cons, what do you all think?

**paulhauner** 01:40
Good call <@311971895828283393>! I might go do something else for a while and come back to it with a fresh mind 🙂 Perhaps we can raise it in the next eth2 call.

**prestonvanloon** 01:53
Sounds good to me

**prestonvanloon** 01:53
thanks!


### 2019-08-26

**raulj** 20:05
Hey all, should these items have the same ssz marshalings?
```go
blk := &block{
   Slot: 5,
   Body: nil,
}

blk2 := &block{
   Slot: 5,
   Body: &blockBody{},
}
```

**djrtwo** 20:08
SSZ doesn't have a notion of `nil` object other than an instantiation of an object filled entirely with default values for each field.
Empty `blockBody` would represent an actual `blockBody` with default values for all fields

So if your parser fills `nil` with an empty blockBody, then it would be the same, otherwise I'd say the top is undefined

**raulj** 20:08
ah great <@291925846556540928> so every time we see a nil we should treat it as instantiates object of a type with 0 values

**raulj** 20:09
the opposite, treating an object full of 0 values as nil seems wrong and incorrect, right?

**djrtwo** 20:09
See `nil` in what context?
We don't have any `nil` in the spec or tests

You could llocally decide that is what it means internally,  but not entirely sure what the value would be there

**raulj** 20:10
So in Go if we just do something like
```
blk := &block{
   Slot: 5,
}
```

**djrtwo** 20:10
> the opposite, treating an object full of 0 values as nil seems wrong and incorrect, right?

Yes, an object full of zero values is actually an object and not `nil` so I wouldn't treat it as such

**raulj** 20:10
the rest of the fields will be treated as `nil` in Go

**raulj** 20:10
but we should just treat them as instantiated, zero-valued items then

**djrtwo** 20:11
I see. If the `block` is known as an SSZ type, then you would want to instantiate it with the default values of the unspecified fields

**raulj** 20:11
great

**raulj** 20:11
that clarifies things, thanks so much Danny

**djrtwo** 20:11
if you are following the way we use defaults in the spec. Otherwise, you'd want to be verbose and explicitly instantiate those nil fields

**djrtwo** 20:11
yeah, no problem


### 2019-08-27

**arnetheduck** 07:31
coming back to the RPC, it does indeed seem natural to specify the messages using the same schema (like the message specs) as we use for the rest of the spec. interested parties can then come up with "canonical" and optimal mappings to different formats like protobuf, json etc - just like protobuf defines a canonical mapping / encoding to json.


### 2019-09-19

**hatter_hats_finance** 10:03
while implementing the slasher I noticed something that can be problematic in the https://github.com/ethereum/eth2.0-specs/blob/dev/specs/core/0_beacon-chain.md#proposer-slashings code.
a validator can sign two blocks on the same epoch on two forks without satisfying the slashing condition. wdyt?

**mpetrunic** 12:42
I think thats how it's suppose to be, othewise if fork on which he didn't sign block would get finalized he would miss his slot and lost reward, maybe even got slashed.

**hatter_hats_finance** 13:04
So he can go on signing on both forks ?

**m.kalinin** 13:58
According to honest validator doc it has to propose a block atop of canonical chain's head. Canonical chain is defined with validator's view of the network (blocks, attestations) applied to fork choice rule.

**ralexstokes** 13:59
<@499114472594604044> how is the slashing avoided?

**hatter_hats_finance** 14:24
When validating that the signatures match we use the same state to extract epoch and domain. If the domain is not the same then it doesn't verify the signature. Which doesn't satisfy slashing condition

**ralexstokes** 15:22
if the domain is different here, the idea is that we are on a different chain

**ralexstokes** 15:23
so i could make two valid blocks for the same epoch across two _different_ chains

**ralexstokes** 15:23
and wrt my activity on one chain, i don't care about what is happening on another chain

**ralexstokes** 15:24
what i definitely want to slash is double signing on the _same_ chain

**ralexstokes** 15:25
signing two blocks at the same epoch on "one chain" is signing two forks of the same chain and is definitely slashable a la Casper slashing conditions

**ralexstokes** 15:25
whereas afaiui you are describing the situation across two different chains

**ralexstokes** 15:25
there is some imprecision in the terms "chain" and "fork" as commonly used here which may lead to some confusion

**ralexstokes** 15:27
and it is worth noting that the way we calculate the domain when validating proposer slashings, we still get the behavior we want across a fork boundary

**hatter_hats_finance** 15:40
Got it, thanks


### 2019-11-11

**paulhauner** 02:07
Is the general expectation that for the production deposit contract `MIN_GENESIS_ACTIVE_VALIDATOR_COUNT` will be met before `MIN_GENESIS_TIME`?

**ralexstokes** 02:11
This implies that enough validators have deposited in b/t the deposit contract deployment and the beginning of the year right?

**ralexstokes** 02:12
The timing sounds tight to me but I’m not sure anyone really knows

**paulhauner** 02:13
Yeah, I was wondering if perhaps there was a plan/expectation that might influence how those constants are set

**paulhauner** 02:15
I was just wondering because it might influence how we handle waiting for genesis

**paulhauner** 02:15
(from a client optimization perspective)

**nishant0** 02:16
how would it  be different with/without a fixed genesis time ?

**paulhauner** 02:18
basically it's cheaper to check if `time < MIN_GENESIS_TIME` than to check `is_valid_genesis_state()`

**nishant0** 02:18
ah yeah, that is true

**nishant0** 02:20
but even then , you would need some way to cache the relevant parts of the state for 
`is_valid_genesis_state` otherwise you would re-process all the received deposits 
each time you get a new deposit and `time > MIN_GENESIS_TIME`

**paulhauner** 02:22
The ideal scenario (for minimal computation) is that the deposit contract fills up prior to `time == MIN_GENESIS_TIME`. In that case you only need to process the deposits once.


### 2019-11-12

**ec2** 17:04
Hey yall, has some thoughts yesterday. Right now, it looks like we order fields in our data structures by logical grouping. Assuming we start to cache intermediate hashes in SSZ, would it not make sense to order fields based on how often they are updated?

**ec2** 17:04
This will make it so that when we do update fields, we would be doing less hashes.

**ec2** 17:06
So instead of logical grouping, we can order fields by: never changes, changes every epoch, changes every slot, for ex

**protolambda** 18:18
<@!155823130668040192> We already do that by separating balances from validator registry. The other state fields are not as interesting, as they are either really small, or all trees of simple values that change one at a time. Much less to gain there by moving things around in the state definition.


### 2019-11-13

**prestonvanloon** 19:29
Can anyone elaborate on the condition this solves? https://github.com/ethereum/eth2.0-specs/pull/1468
<@203220829473996800> <@291925846556540928> <@361447803194441738> 

As a validator deciding my eth1data vote to include in a block, why do I need to read the state's eth1 data votes?

**protolambda** 19:32
> The previous version was incorrectly assuming that there was an eth1_data_vote per slot, but this is not the case when 100% of proposers don't get blocks into the chain. Instead the period tail should be based upon the actual slot.

Where do you need more details?

**prestonvanloon** 19:33
why do i need to read the state at all for determining my view of eth1?

**protolambda** 19:33
To have fewer different votes. But only after some margin to allow for unique new votes.

**prestonvanloon** 19:33
maybe this is question bigger than this PR

**paulhauner** 19:34
The reason we check existing votes is to increase the likelihood that validators vote on the same eth1 block. I think this has been called the “pile on effect”.

Basically, if validators are looking at different (but overlapping) windows of eth1 blocks, if they consider other votes they’ll still vote on the same thing.

**prestonvanloon** 19:34
what is this voting mechanism? Agree with everyone else some of the time,  cast your actual vote some of the time?

**paulhauner** 19:35
It’s more like “vote with the majority, as long as the majority vote is valid (from your view)”

**prestonvanloon** 19:35
valid == the correct view of eth1?

**paulhauner** 19:36
Yeah, valid from your view of the eth1 chain

**paulhauner** 19:37
Very simplified it’s “select a range of blocks and vote on the latest one, unless one of the other blocks in that range already has more votes than the latest one”

**prestonvanloon** 19:37
hmm, and that is not defined? I suppose valid would mean "any canonical eth1 block in the eth1 voting period"

**paulhauner** 19:38
I’m not sure I follow, everyone’s view of the eth1 chain is subjective

**prestonvanloon** 19:38
when we are in the tail period, why would we consider votes from the previous eth1 voting period?

**prestonvanloon** 19:39
wouldn't that almost always be a majority in the tail period?

**prestonvanloon** 19:39
and also wouldn't be the same range of blocks

**paulhauner** 19:40
all_eth1_votes should (in non-broken circumstances) be a superset of new_eth_votes

**paulhauner** 19:41
Mm.. actually perhaps that’s not true if we select a new block in the middle of the voting period

**prestonvanloon** 19:41
lets say everyone in previous period voted on 0x0A 1024 votes, when we are in the tail period of 992 to 1024, the votes in the new_eth1_votes are not the majority

**prestonvanloon** 19:42
we'd favor an old vote?

**paulhauner** 19:42
The votes from the previous period are discarded

**paulhauner** 19:42
They’re simply not in the state anymore

**prestonvanloon** 19:42
ah

**prestonvanloon** 19:43
ok

**prestonvanloon** 19:43
still triyng to wrap my head around this method

**prestonvanloon** 19:43
we look at all of the votes in the state, then filter out some?

**prestonvanloon** 19:44
i think my confusion is coming from these
```python
    new_eth1_data = [get_eth1_data(distance) for distance in range(ETH1_FOLLOW_DISTANCE, 2 * ETH1_FOLLOW_DISTANCE)]
    all_eth1_data = [get_eth1_data(distance) for distance in range(ETH1_FOLLOW_DISTANCE, previous_eth1_distance)]

```

**prestonvanloon** 19:44
imagining `get_eth1_data` since it's not defined

**prestonvanloon** 19:45
distance is the eth1 block number?

**paulhauner** 19:45
Oh let me find an issue, I tried to define this

**prestonvanloon** 19:45
ty

**prestonvanloon** 19:45
we've had an eth1data mechanism working since april and doesn't do this majority selection algorithm

**prestonvanloon** 19:45
i suppose it only works because single client

**paulhauner** 19:46
https://github.com/ethereum/eth2.0-specs/issues/1439

**paulhauner** 19:46
See the “clarification” section

**prestonvanloon** 19:48
ty

**prestonvanloon** 19:49
hmm

**prestonvanloon** 19:49
```python

  last_block_number = [block.number for block in entire_eth1_chain() if block.timestamp >= time][0]
```

**prestonvanloon** 19:49
so we just take the head of the eth1 chain?

**prestonvanloon** 19:50
let me explain what we have today:
1) determine the timestamp of the start of the eth1 voting period
2) read the eth1 chain to find the block closest (but not before) this timestamp
3) use that block as our vote

**prestonvanloon** 19:51
so i'm trying to factor in a step, 2.5, which is this "pile on effect"

**prestonvanloon** 19:53
my understanding so far is
- determine our vote (with the algorithm above)
- look at the state's eth1 data votes
- if there is a majority eth1data vote that doesn't equal our vote
- determine is the majority vote "is valid" (to be defined)
- if valid, agree with majority vote as our eth1data vote, otherwise use our vote from step 0

**prestonvanloon** 19:54
am i on the right track here?

**protolambda** 19:56
You're missing the delay part: we wait in the beginning of the eth1 vote period to encourage new better votes, and then only after having that as a start we get to consider to copy the majority vote.

**prestonvanloon** 19:56
what delay?

**protolambda** 19:57
`period_tail = state.slot % SLOTS_PER_ETH1_VOTING_PERIOD >= integer_squareroot(SLOTS_PER_ETH1_VOTING_PERIOD)`

**prestonvanloon** 19:57
ok so only check the state for majority if we are in the tail period?

**prestonvanloon** 19:58
that's a pretty small window, only 32 slots

**prestonvanloon** 19:58
oh wait i had it inverted, i thought tail period was the last 32 slots (tail)

**prestonvanloon** 19:58
the tail is actually very long lol

**protolambda** 19:59
Maybe a worded it badly, what I'm trying to say is that during that start period we want to collect fresh votes. Not necessarily the majority if the majority is for older data

**prestonvanloon** 19:59
gotcha

**prestonvanloon** 19:59
OK

**prestonvanloon** 19:59
so what can i use to determine validity?

**prestonvanloon** 20:00
since it is subjective, i can lazily say "if the block number is not N then its not a valid eth1 vote for this period"

**prestonvanloon** 20:00
which kind of defeats the whole process

**protolambda** 20:01
It's about emergent behavior. If every honest validator does a good effort to produce some fresh data, and pile on net-positive progress with a majority vote, there will be progress in eth1 processing.

**protolambda** 20:02
<@539495253418180618> and you had this exact discussion 2 months ago, you may want to revisit it with him

**prestonvanloon** 20:03
thanks, I think we need some clarification here because this process, being subjective, is unlikely to converge unless there is clear communication around the process

**prestonvanloon** 20:04
is there disparity in eth1 clients wrt block timestamps?

**paulhauner** 20:04
timestamps are set by the miners an included in the block hash

**protolambda** 20:05
Right, the spec is trying to dictate the approach for honest validators to get the network to agree on something as a whole. It's not strictly enforced as part of consensus (apart from the process eth1 data conditions in the beacon spec)

**prestonvanloon** 20:05
yeah, but we all see the same eth1 chain?

**paulhauner** 20:05
hopefully we all see the same eth1 chain, that's what we're trying to vote on. if we don't our eth1 linking is broken.

**prestonvanloon** 20:06
im not sure how this pile on effect is going to save us if the linking is broken

**prestonvanloon** 20:06
trying to rationalize this complexity but struggling to do so

**paulhauner** 20:07
if the linking is broken (e.g., every validator sees a different eth1 chain) then we're "up shit creek without a paddle" as my dad would say

**ralexstokes** 20:07
there is an underlying honest majority assumption

**paulhauner** 20:07
the pile-on effect helps us if the chain views are slightly different

**ralexstokes** 20:07
so that eventually the beacon chain tracks the eth1 chain, possibly w/ some delay

**prestonvanloon** 20:07
maybe someone can describe a scenario where this logic solves a problem

**ralexstokes** 20:08
the pile-on bit you mean?

**prestonvanloon** 20:08
yeah

**ralexstokes** 20:08
the idea is to avoid lazy validators from slowing (halting?) progress on eth1 data

**prestonvanloon** 20:08
rather than always casting my vote as i describe it

**ralexstokes** 20:08
we can dig up the backing issues

**prestonvanloon** 20:08
how does this mitigate lazy validators?

**prestonvanloon** 20:08
sounds like it encourages lazy validators

**ralexstokes** 20:09
https://github.com/ethereum/eth2.0-specs/issues/722

**ralexstokes** 20:10
basically this scenario: https://github.com/ethereum/eth2.0-specs/issues/722#issue-417813521

**ralexstokes** 20:11
if we have an honest majority then you'll make as much progress as possible during the initial part of the voting period as we don't just "pile on" -- which is what the original honest validator suggestion gave rise to

**ralexstokes** 20:11
i'm not sure that is your actual question tho

**prestonvanloon** 20:11
my question is "if we have an honest majority, why do we need pile on?"

**prestonvanloon** 20:11
what problem does this solve

**prestonvanloon** 20:12
if we have honest majority, we will converge without pile on effect

**ralexstokes** 20:12
for the situation prior to what is currently in the doc -- the "honest" behavior was essentially to copy the first vote

**ralexstokes** 20:12
so if the first vote is stale, then you degrade liveness of the eth1 mechanism

**prestonvanloon** 20:12
how does this mitigate it though?

**prestonvanloon** 20:12
i can still do that

**ralexstokes** 20:12
you can still have an honest majority w/ one bad actor

**ralexstokes** 20:13
still do what?

**prestonvanloon** 20:13
if an honest majority follows my algorithm above (not reading state at all to determine eth1data vote) then we dont need pile on effect

**ralexstokes** 20:13
> how does this mitigate it though?

**ralexstokes** 20:13
by changing the default behavior from "copy the first vote" to "submit your latest view of the chain" basically

**prestonvanloon** 20:14
but that's not what it is right now, it's "copy the majority vote after 32 slots"

**ralexstokes** 20:14
so you want to get rid of the "copying" part entirely?

**prestonvanloon** 20:14
my proposal above is always "submit your view of the chain"

**prestonvanloon** 20:15
no copying at all, no reading state

**ralexstokes** 20:15
but then you need validators to converge on  a particular block to get consensus, right?

**ralexstokes** 20:15
if i just always submit my head, there will be `VOTING_PERIOD` different block hashes

**prestonvanloon** 20:15
yes, which would happen if there was an honest majority

**prestonvanloon** 20:15
you dont submit the head always

**prestonvanloon** 20:15
you submit the block at the start of the eth1 voting period

**prestonvanloon** 20:16
it's not a moving target

**ralexstokes** 20:16
gotcha

**ralexstokes** 20:17
what happens under this new algo if there is a heavy chain split so that we can't come to consensus on the block at the start of the eth1 voting period?

**ralexstokes** 20:18
i'd have to think about it a bit more, but it seems you gain some resistance to forks if you can mix in some info from other validators

**prestonvanloon** 20:18
yeah so lets say eth1 hardforks and only 50% of eth2 validators upgraded, we are in big trouble and pile on effect wouldn't help

**prestonvanloon** 20:18
the majority vote from pile on wouldnt be valid in the view of 50% of validators

**ralexstokes** 20:20
i gotta run but if you think we should change it, we can move this to a PR -- i will say, some what separately, i do think this part of the spec is p confusing

**protolambda** 20:20
> you submit the block at the start of the eth1 voting period

Those first few validators are doing that more or less. Just with more validators, a smaller window of possible votes, and convergence.

> my proposal above is always "submit your view of the chain"

When you are voting after that initial period, you take whatever your view of the chain is, starting after the last eth1 checkpoint. And then see what others are voting for to determine the best candidate. You don't copy things outside of your own view.

**paulhauner** 20:21
pile on would help in the scenario where all the validators have latest eth1 blocks that are somewhere within the period where we're supposed to vote

**prestonvanloon** 20:21
do i have the wrong understanding that we are voting on "what was the eth1 block at the start of the voting period?"

**paulhauner** 20:21
i.e., if eth1 became "unavailable" for several hours

**protolambda** 20:26
I would say we are voting for any recent (`ETH1_FOLLOW_DISTANCE, 2 * ETH1_FOLLOW_DISTANCE`) part of your view in that initial period (`integer_squareroot(SLOTS_PER_ETH1_VOTING_PERIOD)` slots) and then for all data (`ETH1_FOLLOW_DISTANCE, previous_eth1_distance`) after that, to at least make some progress when there is no clear recent eth1 data winner. And you prefer votes in your own subjective window that others are voting for as well, to increase your chances of something in your view to get the majority, and at minimum put a vote to any progress.

**paulhauner** 20:29
Scenario where pile-on helps:

Imagine if you had two validators. Both of these validators have a view of the eth1 chain where the head block is less than the start of the current eth1 voting period. Both validators are on the same eth1 chain, but validator A has block #41 and validator B has block #42.

_Without_ pile-on, one would vote #41 and the other #42. But, _with_ pile-on, if the validator A votes first, then validator B will also vote #41 (not #42)

**prestonvanloon** 20:29
so we aren't voting on the block at the start of the voting period?

**prestonvanloon** 20:30
we are asking validators to converge on any block in a 3.5 hour range of blocks?

**prestonvanloon** 20:32
if that is the case, i think its very unlikely that the first 32 votes will agree

**protolambda** 20:32
They don't have to agree

**prestonvanloon** 20:32
?

**prestonvanloon** 20:33
thats the whole point though, right?

**protolambda** 20:33
Those first votes are like seeds; others in the period will have their own view, and pick whatever seed matches theirs and has the most support.

**prestonvanloon** 20:34
we could simplify the eth1 voting process to be
- determine the timestamp at the start of the voting period
- select the highest slot block, before the timestamp, and choose the next descendant (to mitigate miner influenced timestamp issues, maybe)
- use this block as your vote

no need to read state

edit: you can read state to ensure the following
- the newly cast vote is eth1 block number is greater than the previous eth1data in state

**protolambda** 20:35
And if seeding with votes for recent data fails, it will fall back on majority of any progressive vote (within the view of the validator) that has as many votes as possible

**prestonvanloon** 20:35
> Those first votes are like seeds; others in the period will have their own view, and pick whatever seed matches theirs and has the most support. 
this is going to lead to almost everyone choosing the vote on the 32rd slot

**prestonvanloon** 20:35
i imagine that none of the first 32 votes are the same because its a moving target

**prestonvanloon** 20:35
so they are going to choose the oldest one

**prestonvanloon** 20:36
this just changes the problem that alex described from lazy peeople choosing slot 1 to lazy people choosing slot 32

**protolambda** 20:36
They can be, there still is a preference for majority, just in a smaller window of most recent data.

**prestonvanloon** 20:36
i think the problem is that we aren't voting on a single thing

**prestonvanloon** 20:36
we are voting on this moving target now

**prestonvanloon** 20:37
or voting on such a wide range of options

**protolambda** 20:38
But this reduces the problem of "lazy vote for any newer eth1 data" to "prefer recent data and vote lazy for it, only if there is no such data try to come up with something recent if you are in the initial period, otherwise settle on copying any majority in-view vote"

**prestonvanloon** 20:38
i disagree

**prestonvanloon** 20:38
lazy actors can still be lazy, they aren't penalized here

**prestonvanloon** 20:38
everyone else is penalized with higher complexity

**prestonvanloon** 20:39
if we have an honest majority, we don't need such a complex eth1 data voting process

**prestonvanloon** 20:39
if we don't have honest majority, this solution doesn't help either

**protolambda** 20:42
It's also about speed. The sooner we can get to a majority the better. If you get lazy validators to copy recent honest votes, then that's great. That's what we are looking for here Afaik. And is improved with pile-on.

**prestonvanloon** 20:44
i don't see how pile on helps the honest majority

**paulhauner** 20:44
What about my scenario above?

**paulhauner** 20:44
It’s pretty extreme, but it exists

**prestonvanloon** 20:44
<@361447803194441738> is this a scenario where eth1 is stalled?

**protolambda** 20:44
You increase your chances of honest validators forming a quick recent majority for lazy validators to copy

**prestonvanloon** 20:45
<@203220829473996800> this doesn't influence lazy validators at all

**protolambda** 20:45
If a lazy validator just copies the majority, then it should

**prestonvanloon** 20:45
that's not very lazy

**paulhauner** 20:45
Correct

**prestonvanloon** 20:45
lazy would be just take the first one

**prestonvanloon** 20:45
or put random data or 0x0

**protolambda** 20:46
Dishonest > lazy > honest...

**prestonvanloon** 20:46
if im truly lazy, i wouldn't even bother with eth1data

**prestonvanloon** 20:46
i'm not trying to harm anyone or be dishonest, i'm just lazy and not incentivized for eth1data

**prestonvanloon** 20:47
if you wanted to be lazy where you just take the majority vote from the state that would be pile on but why does the honest majority have to think about it?

**prestonvanloon** 20:48
honest majority would agree anyway, they are the majority

**prestonvanloon** 20:52
however, if we aren't voting on a single block such as "what was the eth1 block at the start of the eth1 voting period" then we need to define what that is

**protolambda** 20:53
Going to give it some thought, others can chime in, it's an interesting topic. Also have lots of other stuff to do, can't hang in chat all day 😅

**prestonvanloon** 20:54
maybe we can schedule a meeting some time, eth1 is the biggest blocker for cross client so it seems important that we agree on implementation requirements

**paulhauner** 20:54
As I see it, the spec fully defines how Eth1 voting works. Perhaps it could be stated more clearly, but it’s there.

**prestonvanloon** 20:54
or at least can clarify it so we are all on the same understanding

**paulhauner** 20:55
Actually, except for the timestamp thing that I tried to define

**paulhauner** 20:55
But I don’t think it makes much of a difference

**prestonvanloon** 20:55
can you clarify it in one sentence? what are we voting on exactly?

**paulhauner** 20:56
“select a range of blocks and vote on the latest one, unless one of the other blocks in that range already has more votes than the latest one”

**prestonvanloon** 20:57
so it's the eth1 block at the end of the eth1 voting period

**prestonvanloon** 20:57
not the beginning

**paulhauner** 20:57
correct

**prestonvanloon** 20:58
ok we'll switch to that

**paulhauner** 20:58
(but theres a `follow_distance` gap)

**paulhauner** 20:58
I think the algorithm for getting `all_eth1_data` and `new_eth1_data` is easier explained using iterators

**prestonvanloon** 20:58
we'll consider this pile on effect, but i dont see it solving a real problem at the moment so we may not implement it

**paulhauner** 20:58
sure, you do you

**paulhauner** 21:02
I find this way easier to understand than whats in the spec, but that might just be because I like and am familiar with iterators. Sorry if the Rust is confusing.

```
let new_eth1_data = eth1_blocks
        .iter()
        .rev()
        .skip_while(|eth1_block| eth1_block.timestamp > voting_period_start_seconds)
        .skip(eth1_follow_distance)
        .take(eth1_follow_distance);
```

```
let all_eth1_data = eth1_blocks
        .iter()
        .rev()
        .skip_while(|eth1_block| eth1_block.timestamp > voting_period_start_seconds)
        .skip(eth1_follow_distance)
        .take_while(|eth1_block| eth1_block.hash != prev_eth1_hash);
```

**prestonvanloon** 21:07
thanks, that is easier to understand


### 2019-11-14

**prestonvanloon** 02:07
I've written down the simple algorithm how we determine ETH1 data votes in Prysm. Please take a look and correct me if I am wrong with this understanding
https://hackmd.io/@prestonvanloon/H1rfsG5iH

**Deleted User** 12:29
<@399309815517544451> are you persisting that hackmd? Is a good reference.

**prestonvanloon** 19:48
<@456226577798135808> yeah, would be happy to persist it somewhere more discoverable. Looking for feedback that we are taking the right approach

**djrtwo** 22:19
The voting period is divided into two parts, the `start` and the `tail`. During the start, you only pile on your vote to the majority of votes that has blocks that  are suffiiciently new compared to the previous eth1data.block. Once you are in the `tail` of a period, you pile on your vote to _any_ valid eth1data that has the majority.

The distinction here is to prevent the 1st block proposer of a period having an overwhelming say in what the block is. They could easily just got one block later from the last eth1data and essentially delay (most) new deposits for that voting period. Instead, with this approach, early movers don't get any weight in the early vote if they didn't pick a block that was sufficiently "new" enough. Once you enter the tail of the period to just encourage consensus on aynthnig, the requirements become less strict

**prestonvanloon** 22:22
In the implementation we have, we don’t even look at what he first block proposers vote was. Why is this needed?

**prestonvanloon** 22:24
Earlier discussion mentioned that the solution in the spec is to mitigate “lazy validators” but I don’t see how that is possible

**prestonvanloon** 22:26
<@291925846556540928> is this the proper channel for this discussion or should I write up a formal github issue

**djrtwo** 22:33
> we don’t even look at what he first block proposers vote was. Why is this needed?

Do you look at the second or the third?

**djrtwo** 22:33
If you don't look at what the other votes are, you greatly diminish the chances of coming to consensus on a block

**prestonvanloon** 22:34
I never look at others votes when I’m determining what to vote on

**prestonvanloon** 22:34
How greatly? We are reading the same ETH1 chain

**prestonvanloon** 22:34
Do we expect a lot of disparity?

**djrtwo** 22:39
with the current follow distance, likely not much. If we reduce that follow distance in an effort for faster deposits and/or utilizing the finality gadget (in a potentially lower pow security environment) , the chances of forking on eth1 (naturally or more worrisome during an attack) go up and thus the success of a time-based algorithm goes down

**djrtwo** 22:39
In the case that we use it as a finality gadget, we want a more active consensus from validators in choosing a block

**djrtwo** 22:40
So yes, agreed that the mechanism you proposed will be equivalent in almost all scenarios with the current follow distance, but looking forward, I think we need a more sophisticated mechanism if we are to use this to finalize eth1

**djrtwo** 22:40
(which I am a fan of because it opens up 2-way bridge and/or phase1 as a data availability layer to eth1)

**prestonvanloon** 22:42
Ok thanks for confirming. Reducing the follow distance is likely a risky trade off so I look forward to hearing more about that. Is that an active proposal somewhere?

**prestonvanloon** 22:44
Have there been any simulations or analysis?

**prestonvanloon** 22:45
A more sophisticated algorithm comes with its own trade offs too. I think we should prefer simplicity when possible unless there is a clear need for a more complicated solution

**djrtwo** 22:58
Id argue straight counting is just as simple and leads to higher likelihood of forming consensus. Counting with this one conditional on slot optimizes that slightly. 

The other worry with your method is if say there are 3 client types on the network all with 1/3 of validators with subtle timing issues between them, you could easily not form consensus with the pure timestamp approach. whereas the counting method would be robust

**prestonvanloon** 23:03
Not to pick apart your example, but you only need 50% to reach consensus. Subtle would have to be high disparity since we’re talking about a 14 second window on average

**prestonvanloon** 23:06
I’m not fully against implementing how the spec recommends it. My only complaint would be to write why it should be this way. Answers I’ve heard so far are lazy validators, stalled ETH1 chain, client disparity, we may shorten the follow distance

**prestonvanloon** 23:06
No one seems to agree

**djrtwo** 23:06
Average! But sometimes blocks come in rapid succession on pow chain. A matter of a few seconds

**djrtwo** 23:07
Agreed on that. Its clearly a point of confusion in implementation  and lack of clarity

**prestonvanloon** 23:07
Im willing to help out here if I can, what’s the best route to improve the doc?

**prestonvanloon** 23:08
I’ll start with updating my hackmd with an extension that supports the algorithm in the spec with some rationale, then we can pick pieces from that maybe?

**prestonvanloon** 23:08
Let me know what you think


### 2019-11-15

**prestonvanloon** 02:02
updated hackmd with a majority favoring voting mechanism: https://hackmd.io/@prestonvanloon/H1rfsG5iH

**m.kalinin** 14:49
We have two parts in eth1 data voting machinery: selection and actual voting.

This is a classic problem with a classic solution for it. Let's just allow each proposer to vote for a block hash which is identified by some deterministic function.
We can identify block with two ways:
  - Match a timestamp of the beginning of voting period on eth1 chain and pick a block standing next to it
  - Use block number at the beginning of the period and apply a transition to it to get more determinism across validators, like `(head.number - ETH1_FOLLOW_DISTANCE) % sqrt(ETH1_FOLLOW_DISTANCE)`

First approach is vulnerable to time drifts. Second one is modular biased and doesn't work for numbers near to modular boundary.

Instead of this straightforward solution we put a selection on chain which brings more complexity to the voting process. Because there is no decent solution to off chain block selection problem and on chain selection aids consensus around eth1 data between honest validators. On chain selection doesn't save from deep reorgs of eth1 chain. The only thing that seems to be a solution for reorgs problem is consecutive voting periods with different eth1 data.

**m.kalinin** 14:49
From my experience reorg of eth1 chain deeper than `16` blocks (even less) can hardly ever happen on the Main net. It used to have a thousand block reogrs only on Ropsten during hard forks. However, this assumption might not be held in the future when issuance will be reduced.

The other approach to voting is to make eth1 block hash a part of attestation. With this way we might go with a straightforward solution without a harm to consensus around eth1 data; this approach also has an ability for fast eth1 -> eth2 bridge. But in the context of lazy validators who simply puts random garbage as eth1 vote could turn into an aggregation disaster.

A question that is going beyond lazy validators and those who does not want to follow this voting process. What are the incentives of _uncoordinated rational majority_ of validators to onboard new ones?

**m.kalinin** 14:50
Sorry for a lot of words. I tried to put all of my thoughts around eth1 data.


### 2019-11-16

**djrtwo** 04:22
>  Reducing the follow distance is likely a risky trade off so I look forward to hearing more about that. Is that an active proposal somewhere?

This is severely risky if eth1 doesn't respect eth2 finality, but if it does, the beacon chain becomes the master of the system. Would like to see some more simulations/investigation soon. There is a "finality gadget working group" but not sure where it stands currently


### 2019-11-21

**nishant0** 09:05
Are there any downsides to allowing exited validators to rejoin the network as active validators again ?

**ralexstokes** 15:11
the main thing is that it complicates the protocol to have to recycle validator indices

**ralexstokes** 15:11
we use the validator index as a stand-in for the validator identity in several places

**ralexstokes** 15:12
and it ends up being cleaner/simpler to have a "one-way" lifecycle graph

**ralexstokes** 15:12
<@415109946682769408> has a talk on this

**ralexstokes** 15:12
you would end up adding loops to the lifecycle graph which just makes things more complex

**ralexstokes** 15:12
simple enough to just re-join as a new validator if that is what you wished to do

**nishant0** 15:13
but their indexes would stay the same no ? the only thing that changes would be 
the current validator status.

But then their old balance will be stuck in the beacon chain doing nothing in that case

**ralexstokes** 15:13
afaiui there is some intention to allow more flexibility here in later phases

**ralexstokes** 15:14
right so the fields in the state tracking who is where in the lifecycle would need to be managed by more complex code

**ralexstokes** 15:14
we can start (esp in early phases) with the simple "naive" thing

**carlbeek** 15:15
>simple enough to just re-join as a new validator if that is what you wished to do

With the caveat that doing so requires depositing at least 1 more ETH. But this could be fixed with a kind of modified transfer along the lines of `transfer_into_new_validator`

**nishant0** 15:33
I guess that could be something we can do for now in the time being. We did get some questions  on if there was any way to 'pause' your stake and resume it later if you choose to

**ralexstokes** 15:33
<@550420431744794624> you are pointing out that there is a "sub 1-ETH" territory where this isn't as simple as we would want?

**ralexstokes** 15:34
<@476250636548308992> yeah the "pause" thing is something i hear about a lot as well... there are a bunch of trade-offs here to consider around validator experience, protocol complexity and according to some regulatory uncertainty

**ralexstokes** 15:35
if it becomes clear we need to do something different to make an attractive validator experience then im confident we can sort it out

**carlbeek** 15:35
I have found that lot of the "pause" questions are from people thinking they will be slashed for going offline.

**nishant0** 15:36
yeah there is a fair bit of misconceptions on it, but also it does help them feel safer and 
have a larger degree of control over their staking activity

**carlbeek** 15:37
> <@550420431744794624> you are pointing out that there is a "sub 1-ETH" territory where this isn't as simple as we would want?

Not sure I follow. All I am trying to point out is that if you exit and want to start up again. The way to do it is to transfer to a new validator (index). To do so requires a validator to exist at this index which can only be the case if there was a previous deposit. This requires a minimum of 1 eth sent to the deposit contract.

**nishant0** 15:37
They might not want to continously online for a long period of time, because managing your validator 
does require some amount of effort consistently

**ralexstokes** 15:38
gotcha

**ralexstokes** 15:38
i was even thinking phase 0 pre-transfer

**jgm** 15:38
There are no transfers in phase 0, though.  And would it not be simpler to just allow a validator to move from exited to active (assuming it has enough in terms of funds, of course)

**carlbeek** 15:38
It does mess with the issuance of indicies tho. The root in the deposit contract would also get out of sync

**nishant0** 15:39
Also does anyone have a link to <@415109946682769408> talk on validator lifecycles ? Seems like something quite relevant to this

**ralexstokes** 15:39
yeah i suppose that is the strongest argument to keep the (phase 0) status quo -- the deposit contract would have to change and there has been a lot of formal verification effort put into it so far

**ralexstokes** 15:40
<@476250636548308992> she has given a few versions of the talk at various confernces -- edcon 2019 and devcon (this year i think)

**ralexstokes** 15:40
this was easier to find than i expected 🙂 https://www.youtube.com/watch?v=P4loHGCplX4

**carlbeek** 15:40
Or eth2 would have to maintain the root differently. (Possibly with 2 roots)

**nishant0** 15:41
Thanks ! <@539495253418180618>

**ralexstokes** 15:41
multi-level validator indices!

**ralexstokes** 15:41
welcome

**carlbeek** 15:41
>multi-level validator indices!

The fun begins! Woot!

**protolambda** 15:42
deposit index doesn't necessarily have to match validator index. I don't think the contract needs to change at all. Maybe client implementer tooling that makes the assumption.

**ralexstokes** 15:42
another thing to keep in mind when thinking about "validator index resuse" is how things differ across forks and how message interpretation across fork boundaries could be complicated by this

**ralexstokes** 15:43
that's fair, we are indexing by pubkey there

**jgm** 15:45
If the validator lifecycle changed the EXITED state to INACTIVE and allowed movement back to ACTIVE it's not really reusing an index, though

**protolambda** 15:46
Also note that we already support topups with deposits. Deposit index is bound to get out of sync with validator index on the first top up.

**hsiaowei** 15:47
<@476250636548308992> <@539495253418180618> thanks! there is also a spec v0.8.3 version (from p.45) at devcon: https://docs.google.com/presentation/d/1MZ-E6TVwomt4rqz-P2Bd_X3DFUW9fWDQkxUP_QJhkyw/edit?pli=1#slide=id.g621e1673fb_21_195

**nishant0** 15:48
great, thanks for this ! Will dig into it

**ralexstokes** 15:50
<@144468805697929216> a specific scenario is escaping me but i believe there are some assumptions around slashing to the effect that validators move *once* through this lifecycle and that it is unidirectional

**jgm** 16:00
Perhaps transfers need to come back in phase 0 then?  At current the idea of an "attractive validator experience" is a long way from the reality of validating.

**ralexstokes** 16:48
i think its still up for debate


### 2019-11-23

**terencechain** 16:16
theoretically speaking, can finalized epoch from a beacon node's perspective ever decrease?

**terencechain** 16:16
say the following example

**terencechain** 16:16
* At slot X, received a block with pre state of slot Y. The pre state has finalized epoch Z
* Few skip slots
* At slot X+8, received block with pre state of slot Y-2. The pre state has finalized epoch Z-1

After running fork choice, head state's finalized epoch decreased to Z - 1

**djrtwo** 21:09
The fork choice first narrows down the block tree by finality, then narrows it down by latest justified. In the above scenario, the block at slot `x+8` should not even be considered in the fork choice

**terencechain** 21:20
Thanks. That makes sense. Happy we caught this bug in the wild 🙂

**terencechain** 21:29
Ah I see. That block at X+8 shouldn't have been accepted because it's not a descendant of the finalized block.


### 2019-11-25

**adnpark** 14:55
Is this paper(https://www.overleaf.com/5374235669mhggmhksxpyj) the latest formal description of Gasper? If it is, will it be updated soon related to bouncing and decoy-flip-flop attack?


### 2019-11-27

**paulhauner** 02:44
I'm seeing that a fast-synced geth node is not sufficient to handle the requirements of eth1 voting because we end up with missing trie nodes. I've had to run with `--gcmode=archive --syncmode=full`.

**paulhauner** 02:44
Prysm how did you deal with this? Do you just require an archive node?

**nishant0** 02:47
What rpc calls do you perform that requires an archive node ?

**paulhauner** 02:48
Trying to get deposit root at prior blocks, I understand that is past contract state which gets pruned out/dropped

**prestonvanloon** 02:50
I think we replay the logs

**paulhauner** 02:50
and recompute the deposit merkle tree?

**prestonvanloon** 02:50
right, so we would do that on start up, then we maintain it

**nishant0** 02:51
Yes me maintain our own deposit trie

**paulhauner** 02:52
ok cool

**paulhauner** 02:53
i'm not super familiar with eth1 state management, can we assume that we have all logs with a fast-synced, non-archive node?

**agemanning** 02:55
Are you saying you keep a central server that has the deposit tree that nodes pull from?

**nishant0** 02:56
I think that is a reasonable assumption , event logs arent pruned for fast synced nodes to my knowledge.Although I am not 100% sure.

**nishant0** 02:57
<@498009160982724610> no the deposit tree is stored in each beacon node

**agemanning** 02:58
yep cool. thanks

**djrtwo** 02:58
Because you are only appending to the tree, you can use the iterative merkle tree algorithm to prune the already processed portion

**djrtwo** 02:58
(if concerned about keeping all that extra stuff around forever)

**nishant0** 03:02
Great, thanks for that, it would be useful to prune that after finalization

**nishant0** 03:05
Event logs are stored in blocks so I dont think we have to worry about them being pruned for a fast synced node. It should be existing forever

**kiwi.eth** 03:37
Event logs are not pruned at all 👍

**paulhauner** 03:38
yep, just checked with a freshly synced node and it worked. thanks!

**m.kalinin** 06:35
5 cents, historical transaction receipts are downloaded along with state and blocks by fast sync. It requires some time to get this done and a portion of logs (esp. for the newer blocks) could be unavailable while downloading is in progress. As I remember geth downloads historical data starting from the beginning of the chain; it would be better to start doing that from the end for use cases like deposit tracking.


### 2019-11-28

**m.kalinin** 10:31
v0.9.2 Honest validator guide states:
> `get_committee_assignment` should be called at the start of each epoch to get the assignment for the next epoch `(current_epoch + 1)`. A validator should plan for future assignments by noting at which future slot they will have to attest and joining the committee index attestation subnet related to their committee assignment.

There can be the case when reorg involving `previous_epoch` occurs right after assignment gets computed. If this reorg affects `randao_mix` then calculated committee will be incorrect. It potentially breaks aggregation as effectively validators of the same committee will be spread across different subnets. On the chain layer it results in validator attesting as a part of incorrect committee.

**m.kalinin** 10:57
We could use `finalized_randao_mix` which is `randao_mix` of the most recent finalized checkpoint in `get_seed` instead of a `mix`. What concerns do we have regarding this approach?


### 2019-12-01

**huntingisland** 00:55
any estimates on when the deposit contract will be ready to deploy to ETH1 mainnet?


### 2019-12-02

**show1225x** 06:12
Hi. Is there any beacon chain testnet running ?

**prestonvanloon** 06:56
Hey <@649445004250447885>, Prysmatic Labs runs one and you can join at https://prylabs.net

**arnetheduck** 08:32
when running the beacon chain protocol, there are certain cases when you're behind on blocks (for example during an internet outage and no peers connected) and have to figure out what to do: produce blocks, validate etc.. seemingly, the "best" thing you can do is keep running the protocol, meaning you produce for your own validators and use empty slot transitions to figure that out.. once you reconnect, you'll resync with others, start tallying and in theory, since you weren't finalizing locally, you should be able to reach a stable point by syncing with the others. here's the issue though: for how long do you replay empty blocks? eventually, the empty block processing will cause enough validators to be ejected, and things break down (because committees become empty etc). we could put an arbitrary limit on it but it would be... arbitrary. thoughts?

**paulhauner** 08:33
Presently we will process skip slots for a maximum of one slot (i.e., however many slots we can skip in 12s, depends on hardware) before we return an error

**arnetheduck** 08:34
if two (successive) block producers are offline, you die?

**arnetheduck** 08:35
oh. depends on hardware.

**paulhauner** 08:35
FYI I'm not claiming this is ideal, this is just what we're doing to avoid the akward lockups

**arnetheduck** 08:35
so you run the skip slot thing in a tight loop until 12s have passed?

**paulhauner** 08:35
yep

**arnetheduck** 08:36
huh. interesting. adds a bit of randomness to the process across a heterogenous network 🙂

**paulhauner** 08:37
it's my version of the VDF 😛

**arnetheduck** 08:37
50mil, yours

**arnetheduck** 08:37
or whatever the number was 🙂

**paulhauner** 08:37
i'll take 50

**arnetheduck** 08:46
so on a really really really really fast machine, I can tell you it will panic: the committee will become empty and the spec is not.. written for that.

**paulhauner** 08:47
we've run into this before, we throw errors in this case

**paulhauner** 08:51
in those cases we had a very small validator count (my pc is not that fast 😦 )

**nishant0** 08:52
unless I am missing something, why would you endlessly process skip slots ? wouldn't it be bound by what the current slot is

**arnetheduck** 08:56
because you're not receiving blocks from others because you're offline, and have to advance the state to the current slot. it's not endlessly, but potentially enough to go on for a good while (like when you restart client after a few days) or your internet is down and then comes back online, and you're not actively monitoring your node because you're busy in real life dealing with a flood, etc

**arnetheduck** 08:58
there's an upper bound where all validators are kicked, but it's a bit.. extreme. 1 slot of cpu time is more sane, but kind of arbitrary. I'm trying to think of any other bounds that could meaningfully be applied.

**nishant0** 09:03
gotcha, it makes sense then. This could potentially be handled by your sync protocol. If you do eventually go offline, you could notify your node through status req/resp with other peers. Ex: You were connected to 15 peers previously, and now not a single peer responds to the status request , you could probably restrict running skip slots in that case

**arnetheduck** 09:07
there are ways to break that: ie the first node to run the protocol will not advance because it's not connected. a  single node running all validators in the network will not advance etc. why 1 connection and not 2? or 3?

**arnetheduck** 09:12
don't get me wrong, we'll likely end up with heuristics like that, but they're less.. satisfying 😉

**nishant0** 09:16
no worries 🙂 
I guess 1 is an arbitrary number , it could be any number that is a safe determined size. I can see that this would lead to issues especially in regards to test networks, where you have 1 node hosting all the validators.

**arnetheduck** 09:20
yup, or private networks etc, or headless machines that run with minimal operator involvement (embedded devices etc)


### 2019-12-03

**show1225x** 02:38
Thank you <@399309815517544451> , so we still have no multi-client testnet, and also only Prysmatic lab is offering a testnet, right? Seems still long way to go before mainnet launch..

**prestonvanloon** 02:41
<@649445004250447885> that’s correct, as far as I know. Maybe other teams can chime in on their testnet progress. Sigma Prime is close to launching a public network from what ive read from their updates

**nishant0** 02:45
If I am not wrong Nimbus also has its public testnet currently running

**paulhauner** 05:04
Yep, Nimbus is running one and has been for a while. Ours should land this week. It’s running, we’re just ticking off some issues before we go public.

**prestonvanloon** 06:29
Ah yes, didn’t realize they still ran it. Sorry!

**playful_moose_14207** 08:08
hello I'm tu and a product manager of Japanese crypto exchange.
Just a quick question, ETH2.0 phase0 release date has not been consolidated yet?

**alex.g.t** 11:36
no <@651323256707743780> not date announced yet

**playful_moose_14207** 11:57
<@!386151184869752834> Thank you.
I want to know the latest progress of phase0, what should I see ?
I found this issue of GitHub : https://github.com/ethereum/eth2.0-specs/issues/1129
Is this correct and latest ?
This says "deposit contract deployment target: end of Q3 2019 (30 September). "...

**alex.g.t** 12:06
i m just a lurker around here <@651323256707743780> i just watch the summaries of the dev calls and the various updates from the devs to keep up to date.

**playful_moose_14207** 12:11
Okay, I appreciate your helping thanks.

**playful_moose_14207** 12:29
I found this : https://notes.ethereum.org/@ChihChengLiang/Sk8Zs--CQ/https%3A%2F%2Fhackmd.io%2F%40benjaminion%2FH12CnGHhr?type=book
great


### 2019-12-04

**huntingisland** 13:20
Who wrote the deposit contract for ETH 1.x?

**Deleted User** 13:46
Github gives me JustinDrake as the main culprit
[attachment: Screenshot_from_2019-12-04_13-45-14.png]

**protolambda** 13:50
The deposit contract was developed in a separate repo, then moved into the specs

**protolambda** 13:53
See https://github.com/ethereum/deposit_contract
and https://github.com/ethereum/eth2.0-specs/issues/980
An even older version was in the specs, but that history is not connected to the current code

**Deleted User** 14:06
<@203220829473996800> Changing subjects. Do you know what happens if one deposit has a Validator key V1, a withdrawal credential W1: and then a second deposit has a Validator key V1, and a withdrawal credential W2?

**mpetrunic** 14:08
<@456226577798135808> First deposit will define withdrawal credentials, all subsequent deposits will just top up balance
https://github.com/ethereum/eth2.0-specs/blob/v0.9.2/specs/core/0_beacon-chain.md#deposits

**Deleted User** 14:13
Most appreciated, Marin.

**Deleted User** 14:54
Where can I get up to speed with how the EF Eth2 tests work? I want to look for (or eventually PR) two tests:
a) If I insert a second deposit for a validator key V, with a different withdrawal credential W2, should the former key W1 remain or change?
b) If I use the same withdrawal credential W for a deposit V2, will this pass or be an error.

**Deleted User** 14:56
Ah https://github.com/ethereum/eth2.0-specs/tree/dev/test_generators

**Deleted User** 14:56
(answering myself duh)

**protolambda** 14:56
a) what do you mean by "validator key"? For a private key there is a corresponding pubkey in the deposit. If that pubkey already exists the deposit will count as a top-up.
b) Same withdrawal credentials for different validators are allowed currently, as the deposit contract does not check them, and validators will need to be created on  the first deposit.

**Deleted User** 14:56
a) Yes validator public key 😓

**Deleted User** 14:57
b) Yes, that what it is inferred from the specs, but I want to be a pedantic person and see whether there exists a test for that.

**protolambda** 14:57
There are a series of pytest test files, and the test generator simply takes those tests, runs them, and collects the yielded data from the actual unit test, and writes that to the generator output.

**protolambda** 14:59
Test format description: https://github.com/ethereum/eth2.0-specs/tree/dev/specs/test_formats
Origin pytests of deposit beacon tests for client implementers: https://github.com/ethereum/eth2.0-specs/blob/dev/test_libs/pyspec/eth2spec/test/phase_0/block_processing/test_process_deposit.py
And then the contract has its own tests and formal verification.

**Deleted User** 15:00
This is perfect. Will go back to the workbench. Thank you Proto!

**protolambda** 15:02
The easiest would be to just add more test cases to deposit tests file. The make file helps you run them, but they are just pytests, so loading up a venv and debugging in an IDE works too 🙂

**protolambda** 15:03
Appreciate testing help, I've been busy with too many different other research/dev things 😅

**huntingisland** 15:53
Thanks <@456226577798135808> !


### 2019-12-05

**jgm** 09:22
Can anyone explain the purpose of `epoch` in `VoluntaryExit`?  I understand it technically, just not sure where it would be useful.  Plus, having it around leads to a number of questions as to what to do with exit requests for a future epoch.

**mpetrunic** 09:24
From spec: Exits must specify an epoch when they become valid; they are not valid before then

**jgm** 09:26
Yes but *why* is it there?  What situation?

**mpetrunic** 09:26
So you can broadcast on network that you will be exiting in currentEpoch+3 epoch, and validators cannot include exit in a block before that epoch

**jgm** 09:27
Still *why*.  What's the point of it, as opposed to waiting for currentEpoch+3 and then exiting?

**jgm** 09:29
(It is also potentially dangerous in that any request to exit in the future could be delayed by other validators asking to exit inbetweentimes and pushing the request to a further epoch thanks to the churn limit)

**mpetrunic** 09:32
Not sure, but here is some hint: https://notes.ethereum.org/@djrtwo/Bkn3zpwxB?type=view#VoluntaryExit

**jgm** 09:34
That's... cryptic.  <@291925846556540928> any chance of elucidating?

**m.kalinin** 09:46
At least epoch is needed to correctly verify signature especially if chain is close to the fork boundary. If you're firing an exit near to the fork you can't be sure whether it'll be included before or after the forking block. By picking an epoch after the fork as an exit epoch you're achieving determinism in the processing of your exit. I am not sure about nefarious use cases though.

**jgm** 09:51
Okay so it's to anchor the domain.  Which then makes me wonder why not just always use `0` as the exit epoch?

**mpetrunic** 10:31
Api changes regarding 0.9.2 spec and aggregation strategy. I would love your input before creating PR

**mpetrunic** 10:31
https://github.com/ethereum/eth2.0-APIs/issues/12

**m.kalinin** 10:49
> Which then makes me wonder why not just always use `0` as the exit epoch?

Because state doesn't maintain a history of fork versions, it holds the most recent one. And when a couple of forks after genesis epoch passed you're no more able to verify signature of messages signed with genesis fork version.

**jgm** 11:16
That seems to be a technical limitation without any end-user rationale.  Back to *why* would someone sending a volutary exit ever set `epoch` to be a future value?

Regarding your last suggestion: if you want your exit to only be included after the fork then broadcasting after the fork seems to have all of the same results as broadcasting before the fork with `epoch` after the fork.  What am I missing?

**jgm** 11:17
(Thanks for the discussion on this, by the way; I'm totally happy to believe there is a reason I'm just not understanding, and thank you for helping me to understand)

**protolambda** 11:36
Remember there's also an exit queue. Declaring your exit in advance avoids unpleasant surprises

**mpetrunic** 11:37
<@203220829473996800> But you don't enter exit queue until your exit isn't processed?!

**jgm** 11:38
Yeah so announcing in advance you want to exit leaves you open to others springing unpleasant surprises on you

**protolambda** 11:39
Let me check, the exit queue sure is a fun part of the spec code ..

**protolambda** 11:40
Yep, it checks against current epoch, so no scheduling. Hmm

**m.kalinin** 11:46
IIRC, an epoch was added to all signed messages to deal with forks. As if operation semantics is gonna be changed by the fork you don't want to get surprised if someone digs out one of the old messages signed by you and include it into a block. This is basically similar to the previous explanation. As a semantics change you may assume removing a check on double spent as a stupid but demonstrative example.

**jgm** 11:48
That doesn't hold though, as you can sign for fork x and execute on fork x+1

**m.kalinin** 11:49
a signature of message signed after fork x won't be valid after fork x+1

**jgm** 11:50
But it *will* be valid on fork x+1, so for example if I signed a message now and an arbitrary time later fork x+1 comes along with different semantics the message is still valid and can be processed with those different semantics

**protolambda** 11:51
The fork gets a different signature domain fork version

**jgm** 11:52
Yes but taking voluntary exits as an example `compute_domain()` uses the transaction's epoch not the current epoch to verify the signature.  So signature verifies for fork x and tx is processed on fork x+1 semantics

**protolambda** 11:53
But only signing over fork version, and not epoch, may be good. The epoch check against current epoch is definitely something to revisit

**m.kalinin** 11:54
I guess, this fork version check in processing is not yet added and assumed to be added as a part of fork changes if it would be needed.

**protolambda** 11:56
I can also see people publish exits for a future post fork epoch, but the old fork version. Signal that you don't support staying on the old fork, haha

**jgm** 11:57
(If anyone is looking at `VoluntaryExit` in general, could there be some consideration for it not having an `epoch` and it being processed using `get_domain()` i.e. with a fork version of `0`?  Given it's kind-of user facing, the ability to have a long-lived transaction that can exit the validator held offline has use in situations where the validator and staker are different entities)

**jgm** 11:59
<@203220829473996800> forks aren't exactly namespaced though, are they?  So node devs could push updates that increase the fork version a few times one block after the other and bang goes that idea.

And shame on you for suggesting using network resources for protest voting 😄

**protolambda** 11:59
It's offchain voting, since there's no scheduling

**protolambda** 12:00
It would only be valid on chain when the thing voted against actually happens. That's the whole idea

**protolambda** 12:01
But anyway, it's more like a fun effect of the current design. Agree that there are other designs to consider, will bring it up with others

**protolambda** 12:03
I'm now also considering not signing over the validator index, since the sig already is bound to the pubkey. That way you can aggregate exits for future forks, and have some very interesting offchain fork voting with weight

**protolambda** 12:05
<@144468805697929216> you're voting against the old fork at a future epoch, not in favor of the new one.

**jgm** 12:05
Yeah but you're voting against a version number not a feature set

**jgm** 12:06
Just saying "I don't want to be on fork x come time y" doesn't seem a particularly strong indication of positive desires

**jgm** 12:07
Sorry, though, going off-topic here.  Would love to hear the resolution on voluntary exits, happy to chip in with other thoughts as/when it is discussed further, will go away and implement them as-is for now

**protolambda** 12:08
Can't make it any stronger than that. But we completely sidetracked here. The real question was the current epoch check. Something that indeed seems off, I'll bring it up and see what others have been thinking off. Signature checks with epoch can be improved probably

**protolambda** 12:09
Yes, thanks for going through the process in so much detail

**djrtwo** 16:39
> Still why.  What's the point of it, as opposed to waiting for currentEpoch+3 and then exiting? 

This prevents your exit being replayed on a malicious fork before the epoch you actaully wanted to be exited in

**djrtwo** 16:40
Say a bunch of vlaidators want to exit at epoch N. An attacker might make a malcious fork off of some past epoch and use their exit message to exit everyone at epoch `N - M`. This could lead to a number of unintended side effects and corner case scenarios


### 2019-12-09

**tkstanczak** 13:38
Hi everyone, we have been setting up GitHub actions which were including git-lfs checkouts and I think the eth2-spec-tests repo hit a quota. Do you know how to avoid it / whether it will be refreshed.

**tkstanczak** 13:38
Error downloading object: tests/general/phase0/bls/aggregate_pubkeys/small/agg_pub_keys/data.yaml (4326107): Smudge error: Error downloading tests/general/phase0/bls/aggregate_pubkeys/small/agg_pub_keys/data.yaml (43261076953467bb2f289efc4c43412f8923ed3696d686ad4f65905a429e16cc): batch response: This repository is over its data quota. Account responsible for LFS bandwidth should purchase more data packs to restore access.

**mpetrunic** 13:40
use tar archive in release section instead of cloning amd lfs pulling

**tkstanczak** 13:40
perfect, thanks

**tkstanczak** 13:40
was not aware of the tar - it makes sense


### 2019-12-18

**pscott1337** 10:36
Hi everyone!
Are there any plans on setting up a standard on how to easily allow users to switch from a client to another? Running a validator client requires knowing the attestation / block proposal history of a validator, and I haven't read anything about importing / exporting these. Given transfers won't be here for Phase 0, this could come in quite handy! Thoughts?

**protolambda** 10:40
Not yet. But the easy way available now is that if you wait for things to finalize in between the move, and your highest target vote was for something that was finalized, you should be safe.

**pscott1337** 10:47
Gotcha! Do you think a "standard" would be out of scope for this?

**protolambda** 10:48
It's welcome, but I wouldn't prioritize it over more immediate testnet efforts

**arnetheduck** 12:09
fwiw, during interop, we "almost" standardized raw ssz files of states and blocks for this purpose - that's what we were passing between each other


### 2019-12-19

**mpetrunic** 19:57
What's the reason for using slot signature instead of epoch signature to determine attestation aggregator? (epoch signature would be a lot more handy in terms of designing APi between BN and VC)


### 2020-01-02

**nikoranettie** 07:36
HI all, would like to ask a few questions about the deposit smart contract for phase 0

**nikoranettie** 07:36
Is there an exit function for users to withdraw ETH if the deposit contract does not have the minimum amount of ETH to activate Phase 0 ?

**bitfalls** 07:42
No, the contract is supposed to slowly build up to the amount. Otherwise some parties could troll the launch. The new starting amount is much lower than before, reachable by even a single party, so I don't think you need to worry about it

**nikoranettie** 08:51
Thanks <@387303511626350593>


### 2020-01-12

**terencechain** 17:36
We are working on optimizing latest `get_filter_block_tree` for fork choice. Wondering if anyone has already started optimizing it. We are seeing it to be unsustainable under mainnet config especially calling  `get_head` for every  attestation.  A call would be great to discuss how to optimize here. <@!203220829473996800> <@!361447803194441738>     https://github.com/prysmaticlabs/prysm/issues/4509

**protolambda** 17:42
Yes, happy to plan a call and get clients set for fast fork choice. <@!361447803194441738> has been experimenting with fork-choice, and picked up my array based variant from the old optimized fork-choice repo (https://github.com/protolambda/lmd-ghost/, "proto array"). The spec fork-choice is focused on correctness, but is rather naive/slow because of that.
The optimized versions need some updates; you would want to adjust weights based on justified-state changes, and then there are several adjustments (like the explicit tree filter).

**protolambda** 17:44
Problem with a call is that we're quite far from each other (US/EU/AU). I can adjust though if I'm the only EU. Who else would like to join a call?

**terencechain** 17:45
I'm in pacific time zone and can adjust as well. Whenever is the most convenient for everyone

**protolambda** 17:49
<@!363800010518822915> what exact fork choice optimizations/algorithms is prysm running currently?

**terencechain** 17:54
Not much tbh.  1.) cache ancestor data   2.) fast-pathing

**terencechain** 17:55
We started working towards stateful dag but haven’t finished. Keen to hear with the latest v0.9.3 changes, what is everyone using and what the recommendation is

**paulhauner** 18:51
We're presently using reduced-tree (devised at IC3 last year, not really documented anywhere), but I'm not a fan of it at the moment. It's nice on paper (it has a smaller memory footprint, is `O(validator_count)` not `O(blocks_in_tree)`) however it is rather complex to maintain the tree and it involves a lot of ancestor root lookups. Those ancestor roots are either costly state reads or can be optimized by storing a full tree of all non-finalized block roots in memory, which goes against the original principle of the tree being reduced.

**paulhauner** 18:56
I'm in the process of adapting <@203220829473996800>'s `proto_array` to suit eth2/lighthouse. I've had to make changes for the following:

- start from the justified state instead of the finalized state (trivial)
- allow for changing of validator weights as the justified state changes
- allow for filtering of the block tree based on justified/finalized epochs

I _think_ I have a decent solution with all of these included as of yesterday, however I'm yet to test it and learn what terrible assumptions I may have made.

**paulhauner** 18:57
At the moment I have conceptually the same memory layout as `proto_array`, but i've significantly devated from the procedural logic to account for the changes mentioned above.

**djrtwo** 18:58
as for `get_filtered_block_tree`, this should be maintained rather than continually re-calculated on the fly. It is a sub-tree of the block-tree relative to current justified and the post-state of the leaf blocks. You can easily store the current justified and update blocks into this subtree based on that when they come in. Then when new justified, can re-calculate the filtered subtree

Even this is pretty naive, but that will hugely reduce your costs

**terencechain** 19:00
Yeah I agree. I think I'll start with caching the result of `get_filtered_block_tree`, that will greatly improve testnet health and buy us  more time to optimize fork choice as a whole

**terencechain** 21:10
Do you guys see any issues doing the following? <@!291925846556540928> <@!203220829473996800>

**terencechain** 21:10
Cache `Dict[JustifiedCheckpoint.Root, Dict[Root, BeaconBlock]`, Update cache when post state of new block is added to the store during `on_block`.  And `get_head` uses the cache instead of `get_filtered_block_tree`

**protolambda** 21:50
Personally just not a fan of using dictionaries for everything. One root -> array index dict, and then flattening things out for easy pruning, is my preference. But I guess that would work well enough, especially with not that many blocks in the dict (normal case)

**terencechain** 21:52
I do like `one root -> array index dict` better, it's easier for pruning. Thanks!

**protolambda** 22:18
It's particularly fitting for the array fork-choice version, where a simple prune is just removing a slice from each of the state arrays (all blocks processed before the finalized block). Lot's of dicts is readable and easy, and perfromance different may not be that significant, but you'll have to maintain them during pruning item by item.


### 2020-01-13

**arnetheduck** 08:42
I haven't looked at the implementations yet, but has anyone done a fork choice that works from the known heads and traverses towards tail / parents instead of starting with justfitied and traversing towards heads / children?

**arnetheduck** 08:43
the reason being that it's inefficient to keep a children list - most of the time it will contain only the one child of the canonical chain, so it makes sense to keep a list of "known heads" and travers backwards from there

**arnetheduck** 08:46
of course, having a list of known heads makes it possible to build the childrens list should there be need - potentially pruning simple paths like <@!361447803194441738> & co did - but I wonder if that's even necessary?

**paulhauner** 08:53
The proto_array fork choice I’ve been working on starts at the the heads and goes backwards

**paulhauner** 08:55
I really like proto_array, I think it’s a very useful data structure

**arnetheduck** 08:57
perfect, writing code is so much easier when you don't have to think for yourself 🙂

**paulhauner** 09:08
Agreed!

**paulhauner** 09:09
Unfortunately proto_array needs some thought to adapt to match the spec exactly

**paulhauner** 09:09
Buuut, I’m presently doing that thought so you can steal it when I’m done!

**terencechain** 15:06
Looking forward to that <@!361447803194441738>! And this is where fork choice spec test will come in handy, to verify correctness of various optimizations

**protolambda** 21:16
When would you be available to cowork-call about fork-choice <@363800010518822915> <@361447803194441738> ? Looking forward to dive back into this. It has been 8 months (yes, wow) since I proposed that proto-array approach, and I'm interested in how it is being adapted for the current spec version, and where I can help.

**terencechain** 21:26
I'm flexible. You guys can choose and I'll be there

**paulhauner** 21:27
I'm also flexible, this week would work for me. I'm moving house next week so it becomes a little more difficult.

**protolambda** 23:13
I'm also flexible, <@!361447803194441738> can pick a time, credits to him for reviving the fork-choice optimization

**paulhauner** 23:14
Thanks proto! What's your timezone and morning/evening preference <@!363800010518822915>?

**paulhauner** 23:14
same to <@!203220829473996800> 🙂

**terencechain** 23:22
I'm PST.  Preferably before Friday the 17th. I'll be out of office that day. 🙂


### 2020-01-14

**paulhauner** 07:22
<@!363800010518822915> <@!203220829473996800>; how's
- 15/1 -- midday PST
- 16/1 -- 7am Sydney
- 15/1 -- 9pm Amsterdam

**terencechain** 07:25
works for me

**protolambda** 08:25
Works for me, but no problem to move to 10 or 11pm if 7 is too early for you

**terencechain** 17:31
Is array based stateful dag the one everyone's keen on? I'll spend some time review the code today https://github.com/protolambda/lmd-ghost#array-based-stateful-dag-proto_array

**protolambda** 17:35
<@!363800010518822915> I recommend the Rust code from Paul (see open PR in their client repo), that Go code of mine was the original take, and it works, but it's less readable, and not adapted to the new forkchoice features. Tree filter, bounce protection, and justified-state based balance updates. Paul has done a great job updating it. Although there still is a bug in the block-tree-filter usage that is being looked into.

**terencechain** 17:42
Np. I'll read both implementations. I'm a rust noob so Go may still be better for me 😂

**protolambda** 18:01
Main difference is that the rust packs the different arrays into a single array of structs. I was just messing with minimalism at the time of design (a working dag as just an array...) and split it in different arrays. Aside from localizing reads/writes, there's little benefit, and the Rust is more readable and has nice safety checks and errors.

**protolambda** 18:09
Edit: localizing reads/writes is also interesting, the struct may actually work better for the single-loop mixed usage the algorithm is. But not micro-benching it. Just go with readability 👍

**terencechain** 23:07
What's the difference between best child versus best target/descendant?

**protolambda** 23:08
best target is poor naming, it's more like "best head"; skipping right to the end of the tree

**protolambda** 23:08
I wasn't concerned as much with ffg as just pure ghost and the dag structure when naming the variables in go code

**terencechain** 23:10
Wouldn't they be the same? I guess I'm not understanding why there needs to be two ways to express "best child/descendent/head"

**protolambda** 23:28
best child is the direct node under a parent, used in some checks (this is GhoST, with GST for greedy subtree, thus immediate child weight counts, not the eventual head)

**protolambda** 23:28
and then the other is to just have that nice O(1) head lookup, to not walk best-childs (although cost wouldn't be high)

**terencechain** 23:46
Got it. Thanks


### 2020-01-15

**paulhauner** 04:09
Turns out the best descendant is very useful when it comes to filtering the block tree

**paulhauner** 04:12
I re-read the spec and the bounce attack last night and realised I missed a detail in my impl. I think I just managed to fix it; allowing to traverse through lower justified epochs in order to reach the target ones

**terencechain** 15:08
Thanks Paul. Your code comments are great. Makes it really easy to understand

**terencechain** 15:08
I'm transcribing some of your work and proto's work into a Prysm design doc for my team to understand better. Feel free to take a look or edit if necessary: https://hackmd.io/@tchain/S1MoETog8/edit

**protolambda** 15:09
I recommend not using Go pointers within proto-node

**protolambda** 15:10
It's already all in an array, and pruning is much easier if you can adjust indices after shifting/modifying/slicing the array

**protolambda** 15:10
Also, raw indices make persisting the array really easy, so you can store/load it  from disk for quick starts

**protolambda** 15:12
<@!363800010518822915> nice summary, will read it more and see if anything else can be improved

**protolambda** 15:23
Updated with a small fix, typos and note on pointers vs indices

**terencechain** 15:25
Thank you! I'll put a few more hours on it. Still going through Paul's PR. Really excited to integrate this to run time

**protolambda** 15:26
And note on array order, the core reason why it all works in one iteration over the array

**protolambda** 15:27
And Rust is kind of cheating with the Option integer type that fits just in uint64 (not sure if Paul changed it, but it could be done like that). Zero cost abstraction, almost as nice as a pointer, but serializing well. In Go we just have to assign some special value and deal with it 😦

**terencechain** 16:16
I guess that's why you have `nonExistentNode` for `^uint64(0)`... not gonna lie, I'm slowly becoming a fan of rust

**pscott1337** 16:45
It’s never too late to join the Rust family! 😉

**protolambda** 19:45
Call in 15 min?

**terencechain** 23:39
Great call today <@!203220829473996800> <@!361447803194441738> . Here's my wip branch for proto array fork choice: https://github.com/prysmaticlabs/prysm/pull/4559  Still far from completion but good start. Feel free to take a look and point out anything you dont like : )

**protolambda** 23:47
<@!363800010518822915> nice. And although it's cool to see my old "proto array" algorithm doing so well, credits to Paul for refactoring it to production-quality, and supporting the tree-filter-branch stuff. Now just don't forget to port over the tail end of changes in his PR, there are some important bugfixes in there.


### 2020-01-16

**paulhauner** 02:53
<@!363800010518822915> <@!203220829473996800>, here's the fork choice tests as YAML, as I mentioned this morning:

https://gist.github.com/paulhauner/c7b71e50d25e679d36726167d11bebcb

**paulhauner** 02:53
they're not polished, but i've found them very useful in testng

**paulhauner** 02:56
they're generated here. little ascii tree diagrams included :)

https://github.com/sigp/lighthouse/blob/proto-array/eth2/proto_array_fork_choice/src/fork_choice_test_definition.rs

**protolambda** 03:24
<@!361447803194441738> nice work 👏

**Deleted User** 16:23
What is the rationale for using the Validator Key to issue the Voluntary Exit?

**Deleted User** 16:26
As opposed to the withdrawal key. In the case of the latter, a staking service could generate, keep safe and propose/attestate blocks with its VK on behalf of a customer, while the customer generates  and keeps the WK in a very safe place, until they decide to perform such voluntary exit.

**ralexstokes** 19:44
is anyone working on the validator APIs?

**ralexstokes** 19:45
in particular it looks like we will want to extend the validator APIs to also pass in the domain for a given operation

**ralexstokes** 19:48
actually it looks like the minimal data the beacon node should provide is the current data under `state.fork` for the current beacon state

**ralexstokes** 19:48
the validator client can then recompute the rest of it

**ralexstokes** 19:48
wondering if anyone else has run into this yet

**djrtwo** 20:17
PR being discussed here ! https://github.com/ethereum/eth2.0-APIs/pull/15

**djrtwo** 20:18
haven;t discussed fork stuff though

**ralexstokes** 20:19
yeah it seems like we will want to get the fork bytes from the beacon node

**ralexstokes** 20:19
thats the "trust minimized" approach

**paulhauner** 20:19
Yeah our validator polls for the for each epoch

**ralexstokes** 20:19
otherwise we can just take the domain from the beacon node

**paulhauner** 20:20
*for the Fork

**ralexstokes** 20:20
gotcha

**ralexstokes** 20:20
thanks!


### 2020-01-17

**sproul** 05:25
The ssz_generic tests were deleted in v0.10.0? Intentionally?

**djrtwo** 05:26
See testnets channel. Messed up. PR fix under review!

**sproul** 05:27
Ah, thanks. Sorry for the spam

**djrtwo** 05:40
Nah, we were all looking for them. Generators have a wall of output and I missed the error


### 2020-01-18

**jgm** 10:23
What's the rationalte behind the whistleblower reward being so low?  Given the criticality of being able to detect slashings for safe operation of the network, the effort required to keep track of the data to calculate a slashing, the fact that whistleblowing rewards are a race, and the expectation that slashings will be rare, a max reward of ~0.05 Ether seems cheap.

I know it could be argued any way, it just seems to me that the whistleblower reward is out of whack with the benefit it provides the network and the punishment meted out to the slasher.

**kiwi.eth** 18:36
Agreed, the people running a slashing client will probably be running them entirely out of goodwill. They're not very common under normal conditions no?

**djrtwo** 23:58
So any amount of whistleblower reward technically reduces the theoretical accountable safety because the attacker could in theory just slash themselves (knowing they are going to get caught, just got ahead and turn themselves in).

Imagine for example that the whistleblower reward was 100% of the offending validator's balance, in this case the attacker performs the attack, then turns themselves in (with another validator ID) for what ends up being a cost-free attack.

This is the extreme case, but even at moderate amounts, you reduce the total cost of attack. The current value in the spec is an attempt to find the balance between incentivizing policing and this implicit attack cost reduction. 

The nice thing about slashing protection is that there only needs to be at least one honest (not necessarily rational) and well-connected actor on the system policing. This honest actor very well might just broadcast the found slashings on the gossip channels for any proposer to pick up rather than waiting until they get a chance to propose. In such a case the 0.05 ETH for a proposer listening to and picking this up off the gossip channel now looks like a great TX fee for including it in the block.

Beyond this min(1) actor assumption, it makes a lot of sense to split up the policing domain randomly across validators so that they contribute to policing but are not over burdened. I think this should be a strong default in clients out the gate.


### 2020-01-19

**jgm** 00:39
I'm not sure that argument holds, mainly because of this bit:

> This honest actor very well might just broadcast the found slashings on the gossip channels for any proposer to pick up rather than waiting until they get a chance to propose.

Unless I'm missing something in the spec (or my understanding of python, which is a significant possibility), there is no reward for finding a slashing, only for proposing it.  `slash_validator` takes three arguments `(state, slashed_index, whistleblower_index)` but `whistleblower_index` is never specified in any of the calls made to it hence all rewards go to the block proposer.  And even if it were the case that a `whistleblower` could be supplied, there's nothing to stop a proposer  stripping the relevant information from a slashing and making its own to incorporate in to its block to gain the reward.

So anyone that finds a slashing condition will hold on to it until they can propose a block, at which point they will include the slashing.  But they won't broadcast it as that would be giving money away.

Or did I miss something?

**protolambda** 00:43
The whisteblower argument there was put in place for later uses in phase 1+. Indeed, for phase0 the proposer has the ability to take the reward, even though someone else may found it and benevolently put it on the gossip.

**protolambda** 00:47
Selfish validators may choose to not share the slashing, but that does not mean others cannot discover the slashable event themselves, and so we just need any other validator to share it on gossip for proposers. And proposers would all have to be oppressed/bought each slot (until the slashing is uneffective some time far in the future) to keep the slashing from going on chain.

**protolambda** 00:51
If you assume everyone is just lazy, and even though otherwise honest, not going to catch slashings, then it indeed reduces to only proposers being incentivized to search for slashings, and others only very minimally (deflation). Agree that would be nice to improve, but how much of a problem it is in practice is debatable

**jgm** 01:01
Two points here:

  1) I don't see how this jives with Danny's argument that a malicious actor could slash themself to reduce their cost, given they have to be quite lucky to propose the next block (luck being inversely proportional to the % of validators they control) or at least the next block before someone notices the slashing themself.  Surely, in a world where there are active slashing police, this would be a minimal reduction.

  2) The fact that detecting slashing goes unrewarded seems to be a significant weakness.  The network is relying on altruism from slashing police for it to provide a proper deterrent, and that doesn't appear to be a great assumption.  (If everyone is running a slasher then this changes somewhat, but that goes back to the original question of resources spent Vs. reward)

**protolambda** 01:10
> given they have to be quite lucky to propose the next block 
They don't have to be lucky, they can just time publishing of their bad act whenever they see the chance to propose. Looping back resources to the possible attacker is dangerous, as that's the very thing that can make new types of attacks sustainable.

> detecting slashing goes unrewarded
Including them is however. And agree that incentives could be better, but we do have the most minimal trigger: just any single non-lazy actor in the system (not even a validator possibly) is sufficient to get the slashing on the radar.

**jgm** 01:17
So on the first point I'd agree, if it were possible to do anything interesting with a single bad act.  But you'd realistically need thousands of bad attestations, would you not?  With max 8 attestation slashings per block that wouldn't be a significant reduction.

As for the second point, I don't get "non-lazy" as the trigger.  What you need is "altruistic", given that at the moment they broadcast the slashing condition they lose the ability to claim the reward for finding it (unless they are about to propose, but then they'd hang on to it anyway).

**djrtwo** 15:19
I do think it is a reasonable assumption that archive actors (block explorers, etc) will run slashing policing altruistically, and that validators would police a small fraction of the space semi-altruistically (but they are more primed to save the attestation for self-inclusion that broadcasting)

Slashing policing has a much larger problem in that we expect slashings to be exceedingly rare -- especially large ones that might be profitable to find. The expected payout for slashing policing regardless of reward then approaches 0 and we at this point _must_ rely upon some level of altruism rather than rational behavior. 

I've explored the idea of inducing faults via the protocol rules to continuously incentivize policing (validator locally knows they should create a fault, others find their fault, validator proves they were supposed to create the fault -- finder and participant validator win a reward). Unfortunately these schemes can be gamed by just passing your fault messages along to other validators that are in your control, and they introduce added consensus complexity. Open to surveying more potential schemes here, but we haven't found something that is reasonably simple and avoids such pitfalls


### 2020-01-20

**jgm** 15:45
It is an interesting problem.  Agree that if slashers are working properly rewards will tend to 0 (user error and software bugs notwithstanding).

Given this, it seems unlikely that most small-scale validators will bother to run slashers.  Perhaps the answer is for a number of organisations to run slashers, and be known to be doing so, such that it's clear the network is protected.  If/when slashing is detected by these organisations the information will be broadcast to allow proposers to benefit, and to validate that slashing detection is active.  The organisations will take the hit of the cost of running the slasher against the benefit to them of the network being protected.

Larger organisations involved with Ethereum 2 will want to do this because it enhances the security of the network, in which they are heavily invested.  The Ethereum Foundation is an obvious organisation to run such a service.  I'd be up for running another (as Attestant) and I'm sure we could find a few others around the globe who'd be interested in doing likewise.

Of course, none of this stops anyone else from running their own slasher but it means they should not feel obligated to do so, either because they think the network will be insecure or because they think they may miss out on potential income.


### 2020-01-22

**djrtwo** 17:45
Yeah, I think that makes sense and let it be known that EF will have some nodes with slashing detection running. I do think that there is still an additional reasonable gain to be had by  having a strong default in clients to police some random subset of the space. Likely, this can be done at near zero marginal cost per node and spread additional slashing security through the network


### 2020-01-23

**Deleted User** 15:06
How much time has the proposing validator to propose a block? `SECONDS_PER_SLOT` / 2 ? (inferred from https://ethresear.ch/t/beacon-chain-casper-mini-spec/2760)

**Deleted User** 15:10
From here https://github.com/ethereum/eth2.0-specs/blob/4e8cf252b73f870d830a5bb8ad93cad060b77410/specs/phase0/validator.md#attesting one can say "whatever happens first", so either the attester receives the block, OR, `SECONDS_PER_SLOT/3` have transpired, does this mean that the validator has less than 4 seconds (in mainnet) to propose a block?


### 2020-01-24

**gregthegreek** 02:28
Does anyone have a link to a recap of interop?

**gregthegreek** 02:28
more over, the difficulties that occured

**protolambda** 02:54
here's an article from Ben: https://media.consensys.net/how-30-eth-2-0-devs-locked-themselves-in-to-achieve-interoperability-175e4a807d92

**kiwi.eth** 02:58
Is the max amount a validator can be penalized for slashing 1 ETH?

**kiwi.eth** 02:59
Seems rather low no? What's the rationale for making it a max of 1 ETH?

**protolambda** 03:00
it can get much higher

**protolambda** 03:00
it depends on context; if lots of validators fail at the same time, or coordinate to be bad, they all get slashed extra

**kiwi.eth** 03:01
Where is it in the spec? I just see 
```
   decrease_balance(state, slashed_index, validator.effective_balance // MIN_SLASHING_PENALTY_QUOTIENT)
```

**protolambda** 03:07
validators have a withdrawal and exit slowdown. Slashed validators are queued to a lot longer exit. And then half way through that exit, based on the slashings context (the other validators getting slashed), their slashing is completed. See `process_slashings`

**kiwi.eth** 03:08
Ahh so all slashed validators get punished every epoch until they're exited?

**kiwi.eth** 03:09
Oh halfway

**kiwi.eth** 03:09
My bad

**protolambda** 03:09
only once, exactly half way on their way to the exit. This is to put it into context of other slashings nicely. 50% look back, 50% look forward

**kiwi.eth** 03:09
I see I see

**kiwi.eth** 03:09
Thank you

**jgm** 09:17
<@!118185622543269890> I wrote about slashing penalty at https://www.attestant.io/posts/understanding-the-validator-lifecycle/#the-slashing-state

**jgm** 09:17
The graph makes it easier to get an idea of what's going on

**kiwi.eth** 12:06
Oh great, thank you


### 2020-01-28

**raulj** 23:01
Hey all, is the block at slot 1 the first one to have attestations? or shall it be the block at slot 2?

**ralexstokes** 23:03
iirc the block at slot 1 has attestations with source equal to the genesis

**djrtwo** 23:21
There are beacon committees assigned to slot 0 and they are expected to attest to the genesis. Slot 1 is the first validator produced block and could include the attestations from genesis (slot 0)


### 2020-01-29

**gregthegreek** 01:42
Is `deposit_data_root` the `hash_tree_root` of the `deposit_data` object?

**protolambda** 01:52
Yes, and signature is part of that data, as it's part of what goes into the contract

**protolambda** 01:53
And then the deposit_datas_root (plural), is the hash-tree-root of the list of deposit datas in the contract so far

**protolambda** 01:56
Point to the spec text you're looking at, or the type/field, and I can confirm the meaning for you. Variable names by themselves are not as easy to navigate

**gregthegreek** 02:55
fourth param in the deposit contract

**gregthegreek** 02:55
https://github.com/ethereum/eth2.0-specs/blob/dev/specs/phase0/deposit-contract.md

**gregthegreek** 04:41
we fixed it

**gregthegreek** 04:41
thanks <@!203220829473996800>


### 2020-01-30

**gregthegreek** 01:30
Why can't we have a BLS verify on chain?

**gregthegreek** 01:31
What's the technical difficulty, or push back from All core devs?

**gregthegreek** 01:32
An pre compile would suffice

**ralexstokes** 01:41
I don’t think there is. Main blocker is that no one has written an EIP yet

**ralexstokes** 01:42
I’ll defo put eyes on it if you draft something 🙂

**ralexstokes** 01:42
Makes sense w/ the BLS standardization on the eth2 side now complete

**gregthegreek** 04:16
oh

**gregthegreek** 04:16
ya

**gregthegreek** 04:16
ok

**gregthegreek** 04:16
i will

**gregthegreek** 04:16
becasue i think its dumb that if the queue is really long

**gregthegreek** 04:17
and your client side validation fails

**gregthegreek** 04:17
you have no idea if your deposit went through

**gregthegreek** 04:17
I'll work on smoething tomorrow and submit it

**prestonvanloon** 04:21
The deposit will be included based on the eth1data voting period. There is no queue for deposit inclusion except for the maximum of 16 deposits per block. Activation is the longer queue. In short you’ll know in a few hours that clients refuse to include the deposit, if you didn’t already know, regardless of activation queue

**prestonvanloon** 04:23
I think Prysm will complain as soon as it observes a bad deposit in eth1. <@476250636548308992> could confirm that

**nishant0** 04:55
Yes that is correct, we will still include it in our trie but will complain that it is a bad deposit

**djrtwo** 15:40
This was brought up for discussion in the last eth1 hardfork but was not accepted -- https://github.com/ethereum/EIPs/blob/master/EIPS/eip-1829.md

**djrtwo** 15:41
I'm not sure why it was not accepted. There is a todo to expand upon it to "Consider a double-word version" which would aid in supporting bls12-381 and similar curves

**djrtwo** 15:43
.
I think it'd be a net benefit to get this or similar EIP through even if it is after the launch of the deposit contract. 

A standard flow could become to submit your deposit through a wrapper contract that checks the BLS sig and then passes it to the deposit contract

plus just useful to be able to verify things from eth2 inside of eth1

**arnetheduck** 16:22
why would you want to verify your own deposits on-chain?

**djrtwo** 16:22
so that you don't burn 32 eth

**djrtwo** 16:23
you might verify them locally but if there is a single source of truth blocking you from making a mistake that is better than not, imo

**djrtwo** 16:23
but not currently possible

**djrtwo** 16:23
You could locally use some domain for your signature

**djrtwo** 16:23
and then verify it

**djrtwo** 16:23
but that domain could be wrong

**djrtwo** 16:24
whereas the deposit contract could know it statically for the testnet it serves

**gregthegreek** 17:08
yeah

**gregthegreek** 17:08
honestly its a failsafe

**gregthegreek** 18:55
Eip,1962 will add BLS verification

**gregthegreek** 18:56
<@291925846556540928> how difficult would it be to add this to the deposit contract

**djrtwo** 18:57
probably 1 to 2 weeks of FV work after it was integrated into the contract, but would depend on the availability of those that worked on it originally

**djrtwo** 18:59
I might be overestimating on that. Could be closer to a couple of days, but not 100% sure

**gregthegreek** 19:00
Could we reaudit the contract in time?

**gregthegreek** 19:01
I'm sure that would be lower cost to add a few lines for verification

**djrtwo** 19:01
due to the nature of the vyper compiler, I would only feel comfortable with a bytecode level audit/verification

**djrtwo** 19:03
this would also might depend on an update to the vyper compiler. but maybe not. I think they have a direct function to call precompiles

**djrtwo** 19:03
let me see

**djrtwo** 19:07
I think `raw_call` allows calls to precompiles, but not 100% sure

https://vyper.readthedocs.io/en/v0.1.0-beta.6/built-in-functions.html#raw-call

If so, would not require a quick update to the vyper compiler

**gregthegreek** 19:41
I think it should be prioritized

**djrtwo** 20:45
Do I hear an EIP champion stepping up?

**gregthegreek** 20:48
apparently there is one that exists

**gregthegreek** 20:48
I will champion it

**gregthegreek** 20:48
if its not already being led

**gregthegreek** 20:51
according to Alexey https://eips.ethereum.org/EIPS/eip-1962 this eip should give us BLS_Verify

**djrtwo** 20:51
I am unaware of the status. I know that there was a contingent that wanted it in instanbul but it was dropped. Might have been lack of testing, implementations, or just some sort of apathy. 

Let's reach out to Alex Vlasov to see what he has to say on what happened and go from there.

**djrtwo** 20:51
Seems like it needs 1109 to get rid of the cost to staticcall otherwise you can't use these building blocks in an efficient way

**gregthegreek** 20:52
wait wouldn't this wokr:
 https://github.com/kfichter/solidity-bls/blob/master/contracts/BLS.sol

**djrtwo** 20:53
without a HF?

**gregthegreek** 20:53
i tlooks like its implemented using solidty 0.4.0

**djrtwo** 20:54
My understanding is that the cost to do a BLSVerify without specific support will be too huge

**gregthegreek** 20:55
looking into it

**prestonvanloon** 21:23
Thanks for looking  into this <@322222239850168331>. It would be valuable to new users in ETH2.

**djrtwo** 21:24
Another valuable thing would be able to easily validate a deposit against a _synced_ (or syncing) node. This node would presumably be on the expected chain and have the good information wrt `GENESIS_FORK_VERSION`

**djrtwo** 21:25
.
<@!322222239850168331> was the failure on your deposits an incorrect `GENESIS_FORK_VERSION` and thus incorrect signature domain?

**gregthegreek** 21:38
Yes

**gregthegreek** 21:38
That's what caused my issues


### 2020-01-31

**gregthegreek** 01:33
<@399309815517544451> np. Lol. I'm going to keep trying to find UX pain points

**gregthegreek** 01:38
Update: I'll be chatting with a few 1.x teams to help understand what our best option is for bls verification

**trent_vanepps** 03:37
alex vlasov was pursuing 1962 before istanbul, was not able to get benchmarks for it in time for inclusion. 

he has recently restarted the process, and is actively working on it

**trent_vanepps** 03:37
<@!322222239850168331>

**trent_vanepps** 03:38
i think he's hoping to get it into berlin

**trent_vanepps** 03:38
(the next fork)

**gregthegreek** 06:08
I've commented on it

**arnetheduck** 13:53
I guess there is some value to making sure that the key checks out, but it seems like the kind of thing that you _should_ not need a concensus algorithm / blockchain for - an additional "issue" here would be that the final gatekeeper is not eth1 - it's eth2 - so if there are implemenation differences etc...

**arnetheduck** 13:54
now, I can see how it can be useful for the world at large to trust that a particular signature checks out without having to do that calculation themselves (for example if the deposit contract did check, eth2 in theory wouldn't have to?), but that's different..

**djrtwo** 14:36
usually when you send a tx in crypto and you mess up a signature, it gets rejected and you keep the funds. The problem here is that it gets rejected and you lose the funds

This is certainly less user friendly than the norm

**djrtwo** 14:38
Its not a deal breaker and good checks can be built offchain, but it would be nice in general if eth1 could verify bls sigs and it would be useful to protect users to shove that into the deposit contract

**protolambda** 14:41
If we had a bridge back we could refund deposits with invalid signatures, and not worry about changes to eth1

**mpetrunic** 14:42
I would say its even deal breaker, obviously bug in deposit contract.

**protolambda** 15:01
Maybe we can spec something that logs invalid deposits into a tree, of which the root is maintained in the beacon state? Then refund deposits with invalid signatures once we have a (slow) bridge? It doesn't have to affect the already formally verified deposit contract

**gregthegreek** 15:31
I likr that idea!

**gregthegreek** 15:31
I sat on this a bit without a change to the contract this is definitely a bug

**arnetheduck** 15:53
my point was mainly that the source of truth is still not the deposit contract, so as long as the eth2 side is authorative, even a check inside the deposit contract would not be enough - you'd indeed need a bridge back to be _really_ safe

**gregthegreek** 15:57
Well yeah

**gregthegreek** 15:57
But that got shot down a while ago

**gregthegreek** 15:57
The best we can do rn is take action on the eth1 chain

**gregthegreek** 15:58
Imo it's not about an end all solution. It's about implementing as many fail safes as possible

**arnetheduck** 16:18
different topic: let's assume I'm the block proposer - what happens if I don't build my block not on the *latest* head I know about, but for example one slot back? I can include the attestations from the block I skipped.. when it's time for the next proposer to do their work, they now have to choose between my block and the block I skipped.

**djrtwo** 20:35
The fork choice is designed to make this very difficult. Given you a parent `P` at slot `N` and a child `C1` at `N+1`, the child `C1` in most circumstances gains attestation support during slot `N+1`. If a second child `C2` of `P` at `N+2` tries to ignore the `C1`, attesters at `N+2` are going to still see `C1` as having more support than `C2` and vote on `C1` again as the head in `N+2`. `C2` will quickly become orphaned.

`C2` including attestations of `C1` onchain does not affect the fork choice view of nodes (actually, it could even further degrade `C2` by revealing to more nodes that `C1` has those attestaitons as support). An important note to remember is that the fork choice is wrt attestations in a node's view regardless of them being included on chain or not


### 2020-02-01

**m.kalinin** 04:15
Yeah, this is one of the most tricky part of the fork choice. The other one is coupled with proposer's logic:
```To propose, the validator selects the BeaconBlock, parent, that in their view of the fork choice is the head of the chain during slot - 1.```
In other words it means that parent is selected *before* attestations to the previous slot get applied in the fork choice. We need fork choice tests to check that all clients are on the same page. Those two detail are not so obvious when you're working on the implementation. But apparently they are important parts of the fork choice's expected behaviour.

**m.kalinin** 04:29
> my point was mainly that the source of truth is still not the deposit contract, so as long as the eth2 side is authorative, even a check inside the deposit contract would not be enough - you'd indeed need a bridge back to be really safe
Right, but what else checks do we have in `process_deposit` and what checks do we anticipate to be included later on? For now it's a BLS signature verification only. And if major part of the clients follow the protocol there will be only one check on Eth2 side until another check is added on the protocol level which I guess is unlikely to happen. BLS verification in the deposit contract is more about UX than a formal proof of guarantee of deposit being included on beacon chain.

**m.kalinin** 04:35
> Maybe we can spec something that logs invalid deposits into a tree, of which the root is maintained in the beacon state? Then refund deposits with invalid signatures once we have a (slow) bridge? It doesn't have to affect the already formally verified deposit contract
It requires a bridge which is probably more complicated thing than adding a check into a contract and updating its formal model. Bridge, also, adds an uncertainty on how much time users will have to wait to get a refund. Regarding BLS precompile, some of bridge designs has this precompile as a requirement too.


### 2020-02-03

**djrtwo** 02:22
Agreed on fork choice tests, but the example given above I don't think there is a subtle "got ya" here. At slot N+2, if a proposer tried to build on the parent of what the head of the chain was at N instead of the block built at N+1, the N+2 proposer is very likely not going to be able to garner support for this fork because attestations for C1 already exist so everyone during N+2 is going to see C1 as the rightful head and keep voting on it

**m.kalinin** 08:35
You're right. It's supplied by XMD GHOST itself rather than by these two conditions that I was referring to. I guess those two are to prevent bouncing and racing caused by attestations coming bit by bit from the network.

**m.kalinin** 08:44
What is the rationale behind `1024` as `ETH1_FOLLOW_DISTANCE`? Do we have an explanation about that anywhere?

**djrtwo** 14:18
A depth that is without question beyond any normal reorgs on the eth1 chain such that at serious PoW attack would be required to break the tie between eth1/eth2.

Beyond that, I'm pretty sure some (all?) eth1 clients can't even handle a reorg that deep.


### 2020-02-04

**m.kalinin** 07:55
It, also, depends on the pruning settings. If tree pruning window is less than `1024` than it won't be possible to do a re-org. Otherwise, at least geth able to manage that, not sure about the others. In EthereumJ there was a restriction in the sync subsystem that didn't allow to do a re-org longer than `192` blocks.

**ralexstokes** 21:54
p sure last time i looked the geth de facto finality window was something around 512 blocks


### 2020-02-06

**ralexstokes** 01:03
i feel like the honest validator guide could be a bit more precise when talking about the construction of eth1 data re: the deposit root

**ralexstokes** 01:03
wait nevermind...

**ralexstokes** 01:04
i missed the part where we mix in the length *inside* that function (`get_deposit_root`)

**prestonvanloon** 05:24
Has there been any more thought into revisiting the parameters of the effective balance hysteresis? It is a terrible UX that if you missed your first epoch then you are penalized with a rewards reduction for 6 months or longer while you crawl to 32.5 ETH with the effective balance of 31.

**prestonvanloon** 05:24
Assuming you sent the deposit amount of 32 ETH exactly to start ^

**protolambda** 05:32
There's an open issue on GH, it was brought up during the AMA on Reddit and more research folks started to recognize is at as a problem

**prestonvanloon** 05:33
just saw it

**prestonvanloon** 05:33
https://github.com/ethereum/eth2.0-specs/issues/1609

**prestonvanloon** 05:33
I will follow there

**prestonvanloon** 05:33
ty

**prestonvanloon** 05:39
added my feedback tere

**m.kalinin** 07:23
Would it cause safety loss if we'd use a general rounding rule for effective balance calculation? As this rule is organic, would provide hysteresis and get rid of that issue. What is the rationale behind hysteresis introduction?

**jgm** 09:20
I think the issue was that if balances drifted around an integer (e.g. they go back and forth between 29.999 and 30.001) they cause common updates to effective balance and that would cause significant work with recalculation of some internal data structures (not sure which, never found out).  So the hysteresis cuts down on the computational load on the node.

**m.kalinin** 09:29
It makes sense. It causes a recalculation of merkle root of the validator registry. Massive balance drift would result into significant increase of hashing time during epoch processing.

**jgm** 09:37
Rounding would still have this as a potential issue.  Perhaps the hysteresis could be brought in closer, so that effective balance increases after `x.05` rather than `x.5`.  That should stop flip-flopping but reduce the time that a validator has lots of Ether lying around dormant.

**m.kalinin** 10:24
Right, rounding just shifts a flip-flop boundary and is not a solution for it. It seems there need to be an interval like `[x-0.05; x+0.05]` during which effective balance stays the same. Effective balance stays the same if balance was increased unless it reaches `x+0.05`  and the opposite for `x-0.05` boundary. Is that what Vitalik suggested in a solution 1?

**jgm** 10:30
Not sure of the impact of having an effective balance higher than actual balance, might cause some unexpected knock-on effects.  `[x,x+0.05]` would be safer I think (and should be significantly less code pertubation).
(I believe Vitalik's comments were regarding deposits rather than balance, but could be wrong or thinking about a different comment).

**m.kalinin** 10:38
Yep, fair point. Probably `[x, x+0.05]` would be sufficiently enough to prevent massive flip-flops.

**arnetheduck** 13:48
when attesting, validators should not check that the eth1 hash submitted by the proposer seems sensible, beyond applying the block? ie the voting in the voting period is considered sufficient?

**m.kalinin** 14:30
The voting itself with current constants seem to be sufficient enough. Assuming 1/3 of validator registry experiencing failures (or just being malicious) the probability of violating safety/liveness of the voting is very low (about `3*10^-28` according to binomial distribution).

**terencechain** 19:04
Do you guys verify the unaggregated attestation's a valid signature by the validator in the right committee before aggregating?

**terencechain** 19:05
If not, how do you prevent a single bad attestation pollute the aggregated attestation

**djrtwo** 19:05
if you are aggregating, you must verify the individual attestations when receiving them on the gossip channel

**djrtwo** 19:06
so you would definitely need to verify

**djrtwo** 19:06
pretty much the first thing you do with any signed message is check signature. if bad, reject

**djrtwo** 19:06
so the attestaitons you have available for aggregation should only be valid

**terencechain** 19:07
how strict is this verification? the spec says  "this is a valid signature" but it doesn't say that the signature must belong to the correct person

**djrtwo** 19:07
The only way you can check an attestation signature is via the bitfield mapping to the committee

**djrtwo** 19:08
so in that case, it must be the right person

**prestonvanloon** 19:09
Can we clarify that language in the spec? A valid BLS signature is not the same requirement as valid and belonging to the correct public key

**djrtwo** 19:12
There is a condition that requires that it be for a singular participant (only 1 bit fipped) and another that the signature is valid. I thought this was sufficient because I'm not sure what other pubkey could be used to validate it.

but if it is confusing as is, I welcome a PR with clarifying text

**prestonvanloon** 19:13
What I understood was "Is this a bls signature?" I.e. something that could be serialized to the bls curve vs some random bytes

**prestonvanloon** 19:14
The reason I understood this is that it's faster in propagation

**djrtwo** 20:14
> What I understood was "Is this a bls signature?"
I see the confusion! Got it. We can use specific language like `bls.Verify`


### 2020-02-07

**ralexstokes** 00:22
question on the validator guide: according to `process_proposer_slashing` (https://github.com/ethereum/eth2.0-specs/blob/master/specs/phase0/beacon-chain.md#proposer-slashings), blocks on conflicting slots are slashable; the validator guide says that this condition is at the epoch level

**ralexstokes** 00:22
how are others interpreting this? i vaguely remember we went back and forth on per-epoch vs per-slot proposer slashings

**ralexstokes** 00:25
after a quick scan, there is the tiny chance you could be called to produce a block twice in one epoch -- so then you want per-slot protection, *not* per-epoch protection

**ralexstokes** 00:26
if the v-guide just needs to be updated then i'm happy to make a PR

**ralexstokes** 00:30
another question on aggregation: what is my incentive to actually aggregate, rather than just broadcast an `AggregateAndProof` with just my single attestation? bc my committee (which i am a part of) gets rewarded more w/ greater aggregation? (with the other tradeoff being how long the inclusion delay is...)

**ralexstokes** 00:34
i think i have answered this last question cf. this line: `rewards[index] += get_base_reward(state, index) * attesting_balance // total_balance` from `get_attestation_deltas`

**ralexstokes** 00:37
and this actually isn't linked to just my beacon committee since we got rid of crosslink rewards -- i can penalize the entire v-set if i don't mind forgoing some rewards myself


### 2020-02-08

**djrtwo** 23:52
Yeah, proposer selection of each slot is independent (slot is hashed into the epoch's seed) and can have selection twice in an epoch. V-guide is out-dated. I'll do the PR


### 2020-02-10

**Deleted User** 00:52
Some help here: I am playing with the spec using `u64` values

When we compute the FFG rewards with `get_base_reward(state, index) * attesting_balance // total_balance`

We get that if we assume the `attesting_balance` above to be the `total_balance` of `get_base_reward`, then at the first product we would be getting a `u64` overflow.

I made the following spreadsheet to test for some values (screenshot below): https://docs.google.com/spreadsheets/d/1h8p9_RzV7lnfaFYn_SwSR3KEvRv_tZ-XBsx_SnhIyUU/edit?usp=sharing

What I am overlooking here? Should I just switch to `i128`?

**Deleted User** 00:52
[attachment: Screenshot_from_2020-02-10_00-52-22.png]

**djrtwo** 01:43
yeah, you're right

wow, can't believe we missed that 😣 , and thank you for finding it 🙂 🙌 🤜 🤛 <:eth2:595693639913570305> 🙏 💪

**djrtwo** 01:45
We discontinued our bounty program when we unfroze the phase 0 spec, but this certainly qualifies. You're the first bounty recipient. congrats :)

I'll reinstate the bounty program in about 2 weeks following the release of the post-audit spec release

**djrtwo** 01:46
So get_base_reward returns values of about 14 bits 

1M is about 20 bits
10^9 is about 30 bits

**djrtwo** 01:46
and those get multiplied

**djrtwo** 01:46
so there's 64 bits.

**djrtwo** 01:48
`process_slashings` has a mechanism for avoiding such an overflow
we'll parallel that code in the rewards

**djrtwo** 01:49
.
We don't have huge v-sets in the test vectors because they make vector files huge, but we'll need to add something to catch this and maybe uncover similar issues.

We're also now doing a comprehensive review of calculations

**arnetheduck** 07:16
ooh, great catch!


### 2020-02-13

**butta** 10:49
https://github.com/ethereum/eth2.0-specs/issues/1609

**butta** 10:50
this needs a bit more attention 😦

**butta** 10:50
imo it's critical since it would incentivize to deposit more than 32ETH ... even tho 32 has been advertised for ages now

**djrtwo** 13:22
On my list. Im working through the last things before a release nexg week! (and this is one of them)


### 2020-02-15

**ralexstokes** 21:15
does anyone know if herumi's bls library (https://github.com/herumi/bls) is faster than milagro (that i think most clients are using at the moment)??

**sproul** 21:17
Yeah, it's at least 2x faster for sig verification AFAIK. We have plans to integrate it into Lighthouse


### 2020-02-17

**mratsim** 11:47
<@!539495253418180618> Note that there is probably a large diff in speed between the GMP and LLVM backend.

**mratsim** 11:47
Also for our usecase at Nimbus, the secret sauce (Xbyak JIT) does not work on ARM.

**mratsim** 11:49
I didn't benchmark Milagro yet but this is mcl on Raspberry Pi 4 (relevant ops are pairing for verification and scalar multiplication for key generation and signing: https://github.com/mratsim/mcl/blob/bench-arm32-pi4/bench-arm32-pi4.log) not that it was compiled in 32-bit mode

**mratsim** 11:50
the hashToG2 was the old version. The new version based on the IETF draft is probably slower as there are some HKDF rounds and some isogeny-based cryptography mixed in

**arnetheduck** 13:53
I wonder how a handwritten native llvm ir version would fare

**arnetheduck** 13:53
ie one that uses the llvm big int support

**mratsim** 17:58
There was a huge PR with **293** commits that was merged into the hash-to-curve repo this weekend. https://github.com/cfrg/draft-irtf-cfrg-hash-to-curve/pull/208/files
Any idea if this is a fundamental change?

From a quick glance it looks cosmetic (hash2curve -> hash_to_curve, or map2base -> map_to_base)
and it seems like it was the version that was already uploaded on the IETF website but who knows


### 2020-02-18

**ralexstokes** 03:22
<@550420431744794624> has been following the standardization process here

**carlbeek** 09:31
Yup, purely cosmetic for SWU we are using with `BLS12381G1-SHA256-SSWU-RO-`. The change dramatically improves the spec readability.

The one potential change is that in order to call something an implementation of the hash-to-curve spec, it needs to implement constant time operations for the utility functions.

**carlbeek** 09:41
I'm also not impressed by the size of the merge. The commits go back as far as July and change notes would be nice, but it doesn't harm us.


### 2020-02-19

**jgm** 19:49
If you have a validator that has attested with source epoch `e` and target epoch `e+x`, is there a situation where an honest validator would create a future attestation with source epoch less than `e+x`?

**djrtwo** 20:46
Yes but not less than `e` so there is no chance an honest validator will surround the previous vote

**djrtwo** 20:46
(Casper surround slashing condition)

**jgm** 20:50
Not less than `e` or always higher than `e`?

**jgm** 20:55
Also, what would stop an honest validator attesting `(e,e+3)` and then later validating `(e+1,e+2)` which would be a surround slashing condition?  Trying to understand the logic I would need to  avoid creating a slashing condition (in terms of source and target epochs of current and previous attestation) for a single validator and boil it down to its simplest form without stopping it from carrying out its legitimate attestations

**djrtwo** 20:56
A validator always only makes targets in a strictly increasing manner

**djrtwo** 20:56
So an honest val wouldnt see an earlier justification source during a later epoch

**djrtwo** 20:57
Target is defined by the current epoch wrt wall clock time

**djrtwo** 20:57
And the source is only strictly increasing

**djrtwo** 20:58
So at `e+2` they see latest justified as `e+1`. At `e+3` an honest node would never see an earlier latest justified (`e`) than at a prior epoch

**jgm** 20:58
Cool, that makes sense and will be easy enough to implement.  Thanks!

**djrtwo** 21:01
Even if a validator lost all their previosuly signed data, if they turned on their node and let a few epochs pass, they would be safe

Unless their node previously advanced forward past wall clock time more than the number of epochs they wait when turning on node

**jgm** 21:05
Thinking in context of HSM logic to provide advanced stake protection, where the HSM will refuse to sign potentially slashing attestations.  My main concern is to be able to do so without requiring too much memory (state) inside the HSM, and without access to the beacon chain.

**jgm** 21:08
Seems like I can get away with the following rules:

  - an attestation must have target epoch > source epoch
  - an attestation must have a higher source epoch than previous attestation's source epoch
  - an attestation must have a higher target epoch than previous attestation's target epoch

This isn't perfect, in that the target epoch isn't guaranteed to be accurate as far as wall clock time is concerned, but it shouldn't be able to create a slashing situation and that's the bit that the HSM logic cares about.


### 2020-02-20

**arnetheduck** 11:07
higher or equal source epoch, no?

**jgm** 11:12
That's the bit I'm unsure about.  It feels like it should be higher, because otherwise you could vote `(e,e+1)` and then later vote `(e,e+2)` potentially excising `e+1` from the chain, but that could just be my misunderstanding something

**arnetheduck** 11:29
source epoch is the justified checkpoint.  justification doesn't necessarily happen every epoch - the first two epochs are a good example.

**arnetheduck** 11:30
also, if there's a fork, I wonder  if it's possible that the new fork has an earlier justified epoch (which would render the whole check invalid)

**arnetheduck** 11:32
haven't looked at it in detail, but if there's a half/half split I imagine one of the chains might justify something the other didn't - then when they reconcile, it'll take a few votes to justify the new point, meaning validators on the less viable fork could be voting for earlier source epochs.. but maybe there's some condition that prevents this..

**jgm** 11:35
Internally I'm tracking each attesatation with a fork version as well, so different fork versions would be treated individually.

So what is the protection against the situation I outlined above, where a validator could vote twice for different target epochs but same source?

**arnetheduck** 11:36
why do you need protection in that case?

**arnetheduck** 11:38
<@!291925846556540928> source would in this case be increasing, but not strictly so?

**arnetheduck** 11:38
ie monotonically increasing, but not strictly monotonically

**arnetheduck** 12:18
<@144468805697929216> and I'm not referring to fork versions, I'm referring to the ordinary forks that happen, and the subsequent chain reorgs

**jgm** 12:19
Ah okay, in that case let me think on around that and see what I come up with

**arnetheduck** 15:38
to clarify, my intuition is that source should be monotonically increasing on a single fork, but may decrease between forks even if target increases.. but perhaps there's something in the fork choice that prevents the latter


### 2020-02-21

**gregthegreek** 05:04
is there an audited version of the deposit contract in solidity?

**gregthegreek** 05:04
or in raw bytecode?

**ajsutton** 05:05
Pretty sure it's only in Vyper but the evm bytecode is checked into the specs repo alongside the vyper code I believe.

**gregthegreek** 05:06
interesting...

**gregthegreek** 05:06
Also has anyone implemented proper roll-back for syncing against the "strongest" head?

**gregthegreek** 05:06
assuming you fork

**nishant0** 05:07
what do you mean by 
> Also has anyone implemented proper roll-back for syncing against the "strongest" head?

Are you referring to the eth1 chain here ?

**gregthegreek** 05:14
nooo

**gregthegreek** 05:14
so like

**gregthegreek** 05:14
lets say i fork

**gregthegreek** 05:15
are you forever out of sync - or do you attempt to rollback and try to re-sync

**nishant0** 05:16
when you say you fork, do you mean a change in fork-version in the state or a short -term fork 
due to different heads ?

**gregthegreek** 05:16
ha sorry - i should use better terminology

**gregthegreek** 05:16
fork in the heads

**nishant0** 05:16
ah k

**nishant0** 05:17
yeah that should be handled by forkchoice

**nishant0** 05:17
even if you are on a different head

**nishant0** 05:17
eventually you should settle on the head that the majority of the chain is on

**ajsutton** 05:17
It does imply that you keep the BeaconState around for other forks and aren't just trying to track state for just the head you see as "best".

**ajsutton** 05:18
So rollback really just looks like getting an old BeaconState from the Store (or some equivalent of it).

**ajsutton** 05:18
"old" or possibly just "alternate" state.

**nishant0** 05:18
yeap what I had  in mind ^

**nishant0** 05:18
we basically keep states from our finalized checkpoint onwards

**gregthegreek** 05:19
right thats more what im curious about

**nishant0** 05:19
how we store all the 'old' states ?

**nishant0** 05:20
you would have to have the appropriate state saved to rollback to and then continue building the chain from there

**arnetheduck** 08:22
presently we also keep all unfinalized epoch boundary states (not every slot) - <@!322222239850168331> you will also need this to validate incoming blocks and attestations (ie if someone creates a fork because they missed a block, you need its parent state to validate that the block is valid - until you've done this, you shouldn't gossip the block further for example

**arnetheduck** 08:23
the subtlety is that any events that you've scheduled, creating attestations and blocks, must be rescheduled in case of a reorg since the validator sets might be different on the two forks

**arnetheduck** 08:24
as far as terminology goes, we can use `branch` to denote these candidates for `head` selection (like git - this a similar graph after all) - this way we don't run into ambiguity with hard forks

**gregthegreek** 13:11
That's what you do in eth1

**gregthegreek** 13:12
<@449019668296892420> you save caches of all forks for a period of time to make sure you stay on the heaviest chain

**arnetheduck** 13:33
yeah, we keep all branches from the finalization point.. it's a simple dag: you keep all heads in an array and they all end up at the latest finalized block. when finalization happens, we prune the array, removing anything that's older or equal to that point.

**arnetheduck** 13:34
this is what is fed into the fork choice, ie the tree of blocks - though for reasons I don't remember right now, fork choice starts at the latest justified block


### 2020-02-24

**sproul** 06:06
Is it for DoS protection that we use a "private" randomised aggregator selection mechanism (i.e. `slot_signature % (len(committee) / N) == 0`)? I was discussing an alternate strategy with <@!203220829473996800> where the first N validators of the committee act as aggregators. This would avoid the problem with the current scheme where sometimes nobody will be selected as an aggregator (the probability is quite small, but when I crunched it with <@!498009160982724610> a while back, I think we realised it occurs something like once every 100 days for high validator counts).

The advantage of the current scheme seems to be that nobody knows the aggregators in advance (until the aggregator broadcasts their aggregate), and can't try to DoS them? Whereas in the shuffling-based approach, they would be known 2 epochs in advance, and vulnerable for that period

Anything else we're missing that gives the private random approach an edge over the failsafe shuffling-based approach?


### 2020-02-29

**arnetheduck** 09:50
is there a test cases that tests invalid proposer signatures in block header?

**protolambda** 12:35
I think we have one in the sanity tests

**nishant0** 12:37
yeah we do 
https://github.com/ethereum/eth2.0-spec-tests/tree/master/tests/mainnet/phase0/sanity/blocks/pyspec_tests/invalid_block_sig

**protolambda** 12:38
If you're having trouble with BLS then double check how you're combining the domain and message root into a signing root. It changed in v0.10 because of the BLS standardization direction

**protolambda** 12:40
And get the root of the contents, without the zeroed signature in there. Should be clear from the spec, but let me know if there's something to debug for interop

**nishant0** 12:40
Also is there any reason the genesis fork version is `0x00000001` instead of `0x00000000` for minimal config ?

**protolambda** 12:42
We don't want reused testnet keys, but if someone makes a mistake, the domain difference protects from putting it on the other network

**protolambda** 12:43
Similarly to minimal config, for larger client testnets you shouldn't use mainnet domain either

**nishant0** 13:58
Gotcha, thanks for explaining

**arnetheduck** 14:23
thanks <@!203220829473996800> <@!476250636548308992> was looking for them in the block header tests (https://github.com/ethereum/eth2.0-spec-tests/tree/master/tests/minimal/phase0/operations/block_header/pyspec_tests)

**arnetheduck** 15:26
ok, I found out why it was weird - our signature check is broken, so the test should fail, but it was passing -  turns out we're failing applying the block because of a randao mismatch rather than invalid signature, so it looks like the test is successful, the block fails to apply

**arnetheduck** 15:26
haven't investigated yet if the randao value in the test is actually correct or not - it has to be correct for the test to do what it's intended to do


### 2020-03-02

**agemanning** 05:53
Hey guys, I'm still curious about the Fork Version, when used in `Status` and potentially for segregating `Gossipsub` topics. The `state.fork_version` is going to change through time for a syncing peer as its head changes. If a new client starts up, and has only genesis, in a status, should it send the genesis state fork version? 
If a client were to listen to gossip throughout sync, does it change topics as it's head and state fork version changes? Or do clients also hard-code the current canonical fork version, to join with already sync'd peers?

**nishant0** 06:02
I was under the impression we always used genesis fork version, no ? Actually it seems like we always use the head fork version 
https://github.com/ethereum/eth2.0-specs/blob/dev/specs/phase0/p2p-interface.md#status

**nishant0** 06:03
This will be problematic if we try syncing from genesis and a fork has already happened

**nishant0** 06:03
all the current peers in the network will reject us

**nishant0** 06:05
```
If head_fork_version does not match the expected fork version at the epoch of the head_slot, since the client’s chain is on another fork. head_fork_version can also be used to segregate testnets.
```
this is in the spec ^

So we would have to keep track of all the fork versions from genesis till the current slot, and their corresponding epochs

**nishant0** 06:06
this isnt something we can get from the state

**agemanning** 06:19
Yes, hence my question. I imagine we need a hard-coded fork-version.. or options to set in CLI that we should use.

**nishant0** 06:20
Yeah not sure what is a good solution here

**paulhauner** 06:20
I would expect that the latest fork version is hard-coded

**paulhauner** 06:20
Otherwise how do we know which fork to pick?

**agemanning** 06:21
This is my thinking also. It allows us to choose a fork

**agemanning** 06:21
However <@!449019668296892420> PR and the RPC spec's are specific about using `state.fork_version`

**nishant0** 06:22
it would either be in the cli, or config file for choosing a fork version

**nishant0** 06:22
I think this is the case currently in eth1

**paulhauner** 06:23
Yeah I think it's actually mandantory that all clients know the linear history of all "forks"

**agemanning** 06:23
Another small edge case, is signing slots. Typically we want to sign slots in the future, to know if we are aggregators or not.. however the signature will only be valid based on the future slot's state, which could be different after changing forks. We are going to handle this by watching for fork changes and potentially re-adjusting validator duties

**paulhauner** 06:24
Because it's not possible to change the fork with a block, clients will have to have some extra-protocol knowledge that says "at slot `x`, change the `state.fork` to be something else"

**nishant0** 06:26
In the context of syncing how would it work ? 
Clients have a history of all the 
fork version -> epoch Number
and then use that to deterimine whether a peer is valid/not

**agemanning** 06:27
Sync'd peers should be on the latest fork.. so simply the latest fork version should be sufficient, no?

**nishant0** 06:27
yeap that is correct, but ex: 
-> New Peer joins in with old fork-version

**nishant0** 06:28
how would the synced peer, determine whether the new peer is a valid peer or not

**nishant0** 06:28
they could choose the other side of the fork

**agemanning** 06:28
Yeah.. new peer doesn't get any connections.. is invalid... new peer needs to update their client

**nishant0** 06:29
In the context above -> 
New peer is syncing from genesis

**nishant0** 06:29
so their current fork-version will be the old fork version

**agemanning** 06:30
this is what we are saying. An up-to-date client should have a hard-coded or config parameter set, that has the latest fork version. So they will be broadcasting this, if they are up to date, regardless of their chain

**agemanning** 06:30
call it `target_fork_version`. So the client knows which fork version to switch to when downloading blocks

**paulhauner** 06:31
Yeah, it'd be like trying to sync a pre-Instanbul eth1 node with the current chain -- no bueno

**paulhauner** 06:31
except perhaps with a bit nicer UX, you'll fail pretty quickly rather than syncing up to the fork block

**nishant0** 06:32
ok so basically we always use a hardcoded fork-version to sync, correct ?

**nishant0** 06:32
if  i am understanding this correctly

**agemanning** 06:32
well, this is my thinking... but wanted to clarify with everyone here. Because the PR's coming out seem to reference `state.fork_version`

**agemanning** 06:32
Potentially <@!449019668296892420> wants to weigh in

**nishant0** 06:40
gotcha that makes sense, although it might complicate syncing with peers before a fork. 
if we hardcode the fork versions, we would disconnect with valid peers before the fork. if one peer has fork 0x01 and the other has 0x02, both peers would regard each other as invalid even though at the current moment they are still valid peers to each other as the fork hasnt happened.

**agemanning** 06:41
Indeed. It might have to be block/time based. Or potentially a list of compatible fork versions/ chain of fork versions. Curious about everyone's thoughts on this

**paulhauner** 06:42
The fork struct also has a previous version and an epoch upon which the fork should happen

**arnetheduck** 11:19
I wrote the PR this way simply to be internally consistent - that said, how fork choice works is underspecified and buggy as you point out, for the reasons mentioned above - ie clients must manually manage them - they'll also have to manage "chains" of known forks I suspect - relationships between them

**arnetheduck** 11:21
I haven't thought about the problem in depth, but they have in ETH1 - I'd make a study of how chainid etc has evolved over time to make sure we don't make the same mistakes, before making any concrete proposals. for now, perhaps we should PR a `TODO` that hard forking is incomplete

**arnetheduck** 11:22
alternatively, write up a more solid proposal - I even don't remember the rationale for why the fork fields look the way they do, anyone remembers?

**ajsutton** 20:14
It's worth noting that in Eth1 doesn't use chain ID to help filter peers at all.  It uses network ID - for every ETH network I know of they're the same, but they're different for ETC MainNet.  So both ETC and ETH MainNet uses network ID 1 but different chain IDs.  As a result when syncing prior to the dao block you can pull from either ETC or ETH clients successfully.  It becomes a real problem for finding the right head for fast sync though so most clients specifically request the dao block to filter out ETC nodes.

**ajsutton** 20:15
EIP2124 has been proposed (and I think deployed) which includes specific information about which fork the client is configured to follow: https://github.com/ethereum/EIPs/blob/master/EIPS/eip-2124.md

**ajsutton** 20:16
ETH1 clients would always have a complete list of the forks they're enacting - as someone mentioned previously, you have to have that because the fork can't be triggered from within a block, the client just starts following new rules based on it's config.

**sly_gryphon** 23:14
As per <@361447803194441738>, fork (aka chain id) has both current and previous version, and the switch-over epoch. Validations check either current or previous fork version.

Fork version (chain ID) is hard coded, and currently only supports one value (the gensis value of the network - main or test, or custom - that you are on). 

When a hard fork occurs, and, say, main splits into chain IDs 0x0 and 0x10 to be implemented at epoch 5,000, then clients would need to be updated (like any other hard fork) to accept 0x0 and 0x10 as valid values.

You are then on the (0x0+0x10,5000) chain id, and incompatible with clients on the (0x0+0x0,0) chain id, because at epoch 5,000+ you have different blocks.

If all clients update, this is fine; chain ID (fork) is the same, old blocks that sync validate (against fork version 0x0) and new blocks against (0x10).

A client that hasn't updated is not compatible in the long run, but I guess you *could* be lenient and because you share the same fork version up to epoch 5,000, then be happy to trade/sync old blocks up to this block limit.

The only other issue is if there is a second hard fork to 0x5 at block 8,000, and clients update to chain id (0x10,0x5,8000). Old blocks 5000-8000 sync fine (fork version 0x10) and new blocks 8000+ sync fine (fork version 0x5)... however it is true you can't sync from the original genesis any more without special support.  Usually after 2 hard forks though you *should* have had a chance to update with a new anchor state.

e.g. if your hard coded anchor state is at epoch 6000, then you are all good to go and should never need to sync blocks < 5000.

The chain ID needs to support two fork versions, and the cutover time, so that you can have an anchor block at 7,995 that knows the upcoming block 8,000 will change fork version, without knowing what that block will be.  But it doesn't need more than two; once you get to 8,005 just hard code in a new anchor block to your client.

**sly_gryphon** 23:22
> if one peer has fork 0x01 and the other has 0x02
<@!476250636548308992> fork and fork version are different.  I'm not sure if the example you were trying to give was an upcoming fork from version 0x01 to 0x02 at, say, epoch 2000 (and assuming version 0x01 started at 1000).

In the case the first client would have fork (0x00, 0x01, 1000),and the second woudl have fork (0x01,0x02,2000).

The fork version for blocks in the range 1000-2000 would be the same for both (version 0x01). Blocks 2000+ are incompatible, and the second client doesn't know the correct value for blocks < 1000, but would have an anchor 1000+ that makes that irrelevant.

**sly_gryphon** 23:26
BTW. Yes, client 2 can *not* sync from genesis, as it has no (incorrect) knowledge of the correct fork version for blocks < 1,000... but it would never do this... it would have an anchor block > 1,000 and just sync from that.

**agemanning** 23:27
@sly - I agree with everything you are saying. My original questions were related to https://github.com/ethereum/eth2.0-specs/pull/1624

Here the proposal is to segregate peers based on a topic, with a fork version which must be in string form. We may be able to hash fork structs (which represent version and block number) but this potentially requires more thought. 

Also when peers initially connect via the RPC they send status messages with fork version to determine if a peer is compatible for downloading blocks

**nishant0** 23:28
Hey @sly the context I was stating from was having a hardcoded head fork version. We basically use `state.fork.currentforkversion` to filter out peers when performing a status handshake

**nishant0** 23:29
So whether the fork epoch is in the future/past we would use this hardcoded fork version

**nishant0** 23:32
Like <@498009160982724610> said, it would need to be a epoch/time based solution for this

**nishant0** 23:32
Especially in the context of status handshakes

**djrtwo** 23:32
For sync, even if you are syncing from the past, you know the fork versions for the future epochs (unless you have an outdated client, but arguably you are just a stubborn user that things fork version 0 is canonical for all time)

**sly_gryphon** 23:32
<@476250636548308992> yes, you send head_fork_version and head_slot ;  the other side then validates if that fork version is valid at that slot.

**sly_gryphon** 23:34
If both clients are on fork (0x0, 0x10, 5000), then heads <5000 will be 0x0, and heads > 5000 will be 0x10.

If both clients are updated well in advance of the cutover, this will work fine.

**sly_gryphon** 23:38
The only problem is a client that is not updated, and still on (0x0, 0x0, 0). If have not reached 5000 then all is fine. (because head 4999 with version 0x0 is valid for both)

However as soon as one of the two clients has head > 5000 they become incompatible.

**sly_gryphon** 23:43
You could, if you want, make your client a bit lenient, if you really wanted to, so A connects with head = 4900 version 0x0, and B responds with 5100 version 0x10.  

If A is on fork (0x0, 0x0, 0) then the spec says the SHOULD disconnect (because eventually they will hit an incompatible block), but it doesn't say MUST, so you could keep the connection open and sync blocks.

Once you get to block @ 5000 (epoch), they will start to fail.

EDIT: (because you won't get to 5000). Further connections, with head=4999 version = 0x0 will continue to be accepted by B as valid, so if you choose to leniently accept the reply head = 5100 version = 0x10, then you probably want to also add a mechanism to record that block 5000 was where B is no longer useful.

**sly_gryphon** 23:49
The reverse also, if B was behind and connects with head = 4800 version = 0x0, then A will accept and respond with head = 5200 version = 0x0.

The spec says B should reject, but they could be lenient and request blocks from A, knowing that < 5000 is okay. It is much safer to be backwards-lenient (because you know when to stop request) than forward-lenient (you need to deduce from blocks).

**sly_gryphon** 23:52
(By backwards lenient, I mean a client that sends you a head after your fork epoch but with the previous fork version... you know you are safe up to the fork epoch)


### 2020-03-03

**nishant0** 00:14
> The spec says B should reject, but they could be lenient and request blocks from A, knowing that < 5000 is okay. It is much safer to be backwards-lenient (because you know when to stop request) than forward-lenient (you need to deduce from blocks).
> (By backwards lenient, I mean a client that sends you a head after your fork epoch but with the previous fork version... you know you are safe up to the fork epoch)

That makes sense to me being backward lenient, we can keep peers around till certain fork epochs/blocks and then disconnect with them when the time is right

**trent_vanepps** 22:55
what's the reason whistleblower rewards for slashable offences aren't included in Phase 0?

**jgm** 23:02
Whistleblowers are part of phase 1 (it would be trivial for a proposer to rewrite slashing data with their own ID as whistleblower anyway)

**kiwi.eth** 23:10
Why is the whistle blower reward in phase 0? No guarantee the actual whistle blower gets the reward like jim mentioned


### 2020-03-04

**Deleted User** 00:45
> Why is the whistle blower reward in phase 0? No guarantee the actual whistle blower gets the reward like jim mentioned
<@!118185622543269890> 
https://github.com/ethereum/eth2.0-specs/issues/1631#issuecomment-591537983

**djrtwo** 12:57
when whilsteblower is not specified (which it isn't for proposer and attester slashings), then the full amount goes to the proposer.
If the whistleblower is specified (expected to be with some custody game operations), then the amount is split for the whisteblower and some to the proposer for inclusion

tbh, having the conditional whistleblower in there is a bit premature for phase 0, but I think we'll just keep it stable as is


### 2020-03-07

**sly_gryphon** 12:34
So, I am working on moving to spec 0.10.1, and noticed a few things; also noticed there are some further inconsistencies in the dev branch.

What is the best way to raise potential issues - just put up a pull request with changes, or raise an Issue in github, or just mention it here for a discussion?

**sly_gryphon** 12:38
Some issues/suggestions: (1) storage of SignedBeaconBlock, (2) recursive use of BeaconBlockHeader.StateRoot inside state isn't useful or necessary, (3) inconsistency in BeaconBlockHeader.StateRoot for skipped slots vs block slots, and (4) in the latest dev branch inconsistency between filter_block_tree and the changed definition of store.blocks.


### 2020-03-08

**arnetheduck** 19:25
hey <@!203220829473996800> , is zcli gonna get the 0.10 treatment?

**arnetheduck** 19:27
we'd like to use it to figure out if the invalid sig test has a a broken randao as well - we had a false positive on that test that's concerning (ie we had a bug in the signature check and the test should not have passed, but it passed anyway because it aborted on randao, and we only check abort-or-not on those tests

**protolambda** 20:14
<@449019668296892420> zcli needs v0.10 BLS, sorry :(. I'll look into it, but have been distracted with network testing and phase2. Randao is interesting, I wonder if any caching in spec, or slot transition skips, could have caused it. Maybe compare with other clients? I'll look into updating zcli Tuesday, I'm traveling home tomorrow.


### 2020-03-09

**mratsim** 09:44
<@!203220829473996800> MIRACL/Core supports hash-to-curve draft 5, so you can just copy paste it: https://github.com/miracl/core/blob/master/go/BLS.go

**mratsim** 09:44
<@!467641904247341067> issue in eth2-specs

**mratsim** 09:45
PR are good as well

**mratsim** 09:50
<@203220829473996800> ah sorry you can't just copy-paste, it's HashToG1 (minimal signature size)

**djrtwo** 23:55
<@!467641904247341067> raising issues on the spec repo is the best way to move forward

**djrtwo** 23:56
Just saw you opened a bunch. reviewing!


### 2020-03-10

**Deleted User** 20:54
This spec file of BLS https://github.com/ethereum/eth2.0-specs/blob/432257659e46754dc93ca41f8cf29c44a7eb4cc8/specs/bls_signature.md doesn't exist anymore, and I've failed to find the current place for the BLS specs. Any pointer?

**benjaminion** 20:55
It's only referenced from the beacon chain spec now, which points to the standard.

**Deleted User** 20:57
Understood. For context, herumi's library references it to state that it supports the Eth2 serialization of points https://github.com/herumi/mcl/blob/master/readme.md#compatilibity


### 2020-03-11

**mratsim** 14:25
See: https://github.com/cfrg/draft-irtf-cfrg-bls-signature / https://tools.ietf.org/html/draft-irtf-cfrg-bls-signature-00


### 2020-03-12

**ajsutton** 22:21
So given that a validator may sometimes be selected to produce more than 1 block in a single epoch, and that the randao_reveal is that validator's signature over the epoch number - does that mean the second block they produce would have the exact same randao_reveal and thus be predictable? I can't imagine it would have any material effect on the amount of randomness but seemed interesting...

**ralexstokes** 23:06
sounds correcct

**ralexstokes** 23:06
so the `randao_reveal` should either sign over the slot

**ralexstokes** 23:06
or we say that the chances of this happening are so low, it isn't worth updating the spec

**.paulharris** 23:09
someone calculated this somewhere with 1348 validators it was something like once in 6 months statistically.. not sure if thats 100% right, but that doesn't sound that low...

**ajsutton** 23:10
<@!144468805697929216> Did the math over on the Prysm discord: "This gives us an expectation that we will have a validator with more than one proposal slots in an epoch roughly every 6.5 years.  Not high, but not 0 either."  I suspect missing blocks will have much more impact on randomness than proposing twice in an epoch.

**.paulharris** 23:11
that's it! ok 6 months was way off :/ thanks adrian

**ajsutton** 23:11
Probably only need to change if we ever introduce penalties for revealing your randao too early.


### 2020-03-14

**magicking** 19:45
I have dumb questions related to the deposit contract withdrawal commitment, the spec mention that the first byte of the hash of the withdrawal public key MUST BE replaced by the value of a prefix corresponding to a version number (https://github.com/ethereum/eth2.0-specs/blob/dev/specs/phase0/deposit-contract.md#withdrawal-credentials)

**magicking** 19:46
Why is it ok to lose precision over the generated hash of the public key?

**magicking** 19:47
What software part the version refer to (BLS, deposit-contract, ...) ?

**jgm** 19:48
It's not so much precision as address space.  31 bytes is still a decent sized space

**magicking** 19:48
I understand it's wide but if we accept one, why can't we accept more 🙂 ?

**jgm** 19:50
My *guess* is that this was an initial attempt at an address format.  For which this is as reasonable as anything else (48 bytes is too unwieldy when translated in to any sort of useful representation)

**jgm** 19:51
31 bytes really is enough in terms of avoiding collisions

**benjaminion** 22:01
As it says, it's just a versioning thing. The 0x00 byte is the version number. If in future the withdrawal commitment calculation gets changed for any reason, then the version number will be used to indicate that. Eth1 manages just fine with 20 byte addresses; 31 bytes is waaay overkill for the withdrawal commitment.


### 2020-03-17

**sly_gryphon** 13:10
Addresses like the withrdrawal value, and the validator pubkey should probably also have checksum built in from day 1 -- there is an open issue in the spec github about it.

I know pubkeys in particular should be automated (as the secret is needed to sign), but it just sets a good precendence to have even a simple checksum / CRC included in the value (if not a full-blown error detection like BCH).


### 2020-03-24

**.vbuterin** 20:24
> Eth1 manages just fine with 20 byte addresses; 31 bytes is waaay overkill for the withdrawal commitment.

**.vbuterin** 20:24
I think this is dangerous!

**.vbuterin** 20:25
20 byte addresses are vulnerable to collisions in `2**80` time, and bitcoin does `2**80` hashes every week

**.vbuterin** 20:25
I think realistically, no serious cryptographic application will be built with an 80 bit security margin this decade

**.vbuterin** 20:26
And collision attacks on withdrawal commitments do matter! Particularly, if you send money into a stake pool, they could (later) convince you that they can't steal your funds by showing you the opening to the withdrawal commitment that shows that it goes into a contract with known code. But if they have the ability to make two reveals with the same hash, then this guarantee breaks.

**.vbuterin** 20:27
IMO as part of eth2 we should honestly increase even regular addresses to 29 bytes (the remaining 3 bytes would be 1 for version number + 2 for shard ID, so the package together can still fit into one chunk)

**.vbuterin** 20:28
> Why is it ok to lose precision over the generated hash of the public key?

A 32-byte hash with one byte truncated is just a 31-byte hash, which still has 124 bits of collision security (and 29-byte hashes would have 116 bits of collision security)

**jgm** 21:14
If we do this it leaves addresses without checksums (at the byte level; user representation could still have checksums e.g. bech32), are we okay with this?

**.vbuterin** 21:14
Why would going up to 32 bytes disallow checksums?

**.vbuterin** 21:14
Oh I think checksums at the consensus layer are a bad idea

**.vbuterin** 21:15
they're definitely a user-level thing

**jgm** 21:15
Gotcha, that makes sense.


### 2020-03-25

**sky.cactus** 04:13
<@273808422753796097> Why do you think consensus layer checksums are bad?

**sky.cactus** 04:14
I can see a mild argument for them not adding enough value to be worth it, but not an argument for "bad".

**sky.cactus** 04:14
Unless perhaps you mean "not worth the reduction in number of bits of security"?

**.vbuterin** 15:10
add no value relative to non-consensus-layer checksums, and increase consensus-layer complexity

**.vbuterin** 15:11
and yes, they do reduce bits of security too

**afdudley** 15:14
The value consensus-layer-checksums add is they force consistency across implementations, it's a developer experience and user experience issue masquerading as a safety issue.

**.vbuterin** 15:21
So I don't even expect people to be passing around validator withdrawal keys the way we pass around addresses

**.vbuterin** 15:21
and validators already have IDs that they can be referred to by, from which a node can extract the withdrawal commitment

**afdudley** 15:24
I misread (or didn't read enough scrollback) and thought the discussion was the pubkeys... oops.

**.vbuterin** 15:24
hmm..... what is a usecase for passing even pubkeys around?

**afdudley** 15:24
just pubkeys in general...

**.vbuterin** 15:25
In general, I feel like we should just standardize on a "display format" that includes checksums and then we can later decide what gets displayed through the display format

**afdudley** 15:25
The problem is people can still screw that up.

**.vbuterin** 15:25
This could even just be mixed case hex, though the problem with mixed case hex that we've seen is that mixed case hex is too easy to be "too lenient" for accidentally, because you support it without trying

**.vbuterin** 15:25
So if we adopt any of the base 32's

**.vbuterin** 15:26
Then if most clients support it network effect would force all of them to

**jgm** 15:30
Some variant of bech32 seems like a decent enough option if made against a 32-byte value (which would be hash of pubkey with version and shard ID replacing some bytes). bech32 itself got a bit mixed up with the segwit stuff being part of the spec, if I remember correctly

**jgm** 15:36
From https://github.com/ethereum/eth2.0-specs/issues/1183 a bech32 encoding of a 32-byte value would look something like `eth1m0ad9f4lkrnlru8523sfgnaa3ha87d76q6jdzwees0xfpw6xjcas7ucq5e`, which is large but not egregiously so


### 2020-03-29

**paulhauner** 07:45
<@!291925846556540928>, I noticed that `ATTESTATION_PROPAGATION_SLOT_RANGE == 32`. I assume this is set to one mainnet epoch. If we were running a minimal-spec testnet, should this be `8`?

I'm not so much interested in the answer to this question as much as this larger one: does the spec actually support "minmal" testnets across-the-board or are they just a testing concept?

We currently allow for starting a "minimal" testnet, but if the specification is going to evolve without respect to it then perhaps we will remove this feature. I don't think ditching support for a minimal spec would necessarily be a _bad_ thing for us; we're now at a stage where a small mainnet spec testnet is trivial to run on low-spec hardware and it would reduce complexity.

**paulhauner** 07:48
If it will be useful for some purposes I haven't thought about (e.g., other clients would like it) then it's not an issue to keep supporting it for now. We'd probably have to add a little "no guarantees" cavet though.

**protolambda** 17:20
One thing it is useful for is to minimize size of tests. Distributing full mainnet states is bad, and already at its limit (there are more minimal size tests). One thing that could help is a new testformat that deduplicates state between tests, but that requires clients to support a new state loader. If you have ideas, or feedback on what your client is willing to implement for more tests, but higher input complexity, let me know.

**protolambda** 20:54
Another possible approach; if there was some program provided with the test-suite, to read/extract the state from a bigger (optimized) compound of states, can it be integrated into clients? Something in-between loading raw files (status quo) and completely orchestrating tests (eth1 hive)?

**paulhauner** 22:11
I wasn't thinking of removing it for the tests, I was thinking about actual application-level functionality.

**paulhauner** 22:11
e.g., `lighthouse --spec minimal beacon_node`

**sly_gryphon** 22:28
> In general, I feel like we should just standardize on a "display format" that includes checksums 
<@!273808422753796097> 

If this is done before release, then that would make sense. The example at the moment would be for communicating the Withdrawal Hash, i.e. person A has the secrete key for withdrawal, generates the hash and sends it to person B, who has the hot secret key for the validator.

The validator pub key would be derived directly from the secret key that needs to be available to sign, so no issue there. But the withdrawal hash might be sent on mobile via Signal and be typed into the deposit generator application... so that is where a checksum would be useful.

**djrtwo** 22:37
> If we were running a minimal-spec testnet, should this be 8?
Yes you are correct. it would be better for that to be defined wrt `SLOTS_PER_EPOCH` and for those new networking values to make their way info config


### 2020-03-30

**tersec** 03:07
Minimal testnets are still useful for quicker turnaround in testing.

**tersec** 03:08
Especially as regards slots per epoch -- most 'interior' slots are fundamentally kind of uninteresting/the qualitatively the same, just iterated.


### 2020-03-31

**collin.myersobolnetwork** 15:09
Hey Everyone - Was able to finally implement some much needed updates to the eth2 Calculator. Please let me know if anyone has any questions. Feel free to share across the community so we can get as many eyes on it as possible in preparation for Phase 0. Hope everyone is safe and healthy!

https://docs.google.com/spreadsheets/d/15tmPOvOgi3wKxJw7KQJKoUe-uonbYR6HF7u83LR5Mj4/edit#gid=1548910165


### 2020-04-02

**ajsutton** 01:22
When beacon chain and validator clients are running separately, what APIs are being used to perform the committee aggregation role when it's due? And if the beacon chain client is the one connecting to libp2p, does it perform the aggregation on behalf of the validator or is the validator pulling all the relevant attestations from the beacon chain client to do the aggregation?

**paulhauner** 01:34
This is how it works for us (our APIs are still being refined, naming is a little wonky atm):

1. VC requests duties `/beacon/validator/duties` (BN responds)
2. VC locally determines if it should be an aggregator (via slot signature)
3. VC posts to `/beacon/validator/subscribe` with `(slot: Slot, committee_index: CommitteeIndex is_aggregator: bool)`
4. Now the BN knows that (a) it needs to subscribe to the `committee` subnet during `slot`  and also (b) it needs to collect attestations on that subnet since it will likely be asked to produce an aggregate.
5. The attestation `slot` arrives and we are 1/3rd through it.
6. VC requests an attestation from `/beacon/validator/attestation`
7. VC signs the attestation, remembers `attestation.data` and then publishs it to `/beacon/validator/attestations`
8. Wait until 2/3rd through the `slot`
9. VC requests an aggregate attestation via `/beacon/validator/aggregate_attestation`, supplying the previous `attestation.data`.
10. VC uses the aggregate to produce a `SignedAggregateAndProof` and publishes it to `/beacon/validator/aggregate_and_proofs`.

**paulhauner** 01:36
> does it perform the aggregation on behalf of the validator or is the validator pulling all the relevant attestations from the beacon chain client to do the aggregation?
Our beacon node does all the aggregation

**djrtwo** 01:48
And this is very near the api in the PR in the apis repo. Merging that in next 24 hours

**ajsutton** 01:52
ok, that makes sense.  For the validator to decide if it is the aggregator, it needs to know the committee size - is it requesting that from the `/beacon/committees` API or has that info been added to the duties response?

**paulhauner** 01:54
Oh good pickup! We also send back the `modulo` from `is_aggregator` with the `/beacon/validator/duties` response!

**ajsutton** 01:55
That makes sense - doesn't appear in your output from the `testnet5` branch (or I haven't managed to recompile properly...).  What's the name of that field so we can be consistent?

**ajsutton** 01:55
I guess I should go find that PR too....

**paulhauner** 01:55
This is all in `v0.2.0`, our branch with v0.11.1 and the aggregation scheme. It won't place nice with our testnet though.

**ajsutton** 01:56
👍  Thanks.

**paulhauner** 01:56
Anytime!

**paulhauner** 01:59
We _used_ to send the slot signature back in step 3, however we moved away from it because verifying the slot signature requires obtaining the committees and that's expensive. There's some argument that sending the slot signature provides some protection from the BN by VCs doing malicious subscribing, however the slot signature is published on the public network so it's not a _great_ secret. Additionally, our BN is geared to facilitate the VC as opposed to restrict it so and additional committee load + signature verification doesn't seem quite worth it.

**terencechain** 02:03
<@!361447803194441738> I wanna confirm, if you are an attester, you wouldn't ask the beacon node to subscribe to the subnet correct?

**djrtwo** 02:07
attester should find persistent peers on the subnet in question to be able to publish
if also an aggregator, should join the subnet

**terencechain** 02:10
yeah i see, instead of "listens" everything, the node only "submits" the unaggregated attestations

**magicking** 13:29
> A 32-byte hash with one byte truncated is just a 31-byte hash, which still has 124 bits of collision security (and 29-byte hashes would have 116 bits of collision security)
Hey sorry to bother again with that, I think I summarized my question in fewer words and image (https://twitter.com/magicking_/status/1245600764304568321) which was, was the version refer to? Deposit contract, early address scheme, etc?

**magicking** 13:29
I could not find anything relevant on the forum

**djrtwo** 13:41
The withdrawal credential version 0x00 maps to an underlying BLS key (31bytes of the hash of the pubkey). In the future, this version will likely be bumped and potentially point to a code snippet on a particular shard.

For example, version 0x01 might have 0th byte as version, byte 1 and 2 as shard, and the remaining 29 bytes as an address on a shard representing some validation code

**djrtwo** 13:41
the 0th byte will always signify the version and the structure of the rest of the bytes


### 2020-04-03

**axic3354** 15:18
On today's eth1 ACD call there was a lengthy discussion about EIP-2537 (https://github.com/ethereum/EIPs/pull/2537) and an immediate use case was mentioned (as explained in https://medium.com/@ralexstokes/what-eth2-needs-from-eth1-over-the-next-six-months-86b01863746 by <@!539495253418180618>). I am wondering if anyone is volunteering to write that deposit contract proxy (with sig verification)?

**jgm** 15:36
Would be good to include withdrawal credentials verification (given the public key) as well

**ralexstokes** 16:55
<@!425279588009246720> i'll make a pass at it

**axic3354** 17:02
Thanks!


### 2020-04-04

**.vbuterin** 18:20
does EIP 2537 include the hash-to-curve function (or the specific primitive in it that's hard to compute)?

**.vbuterin** 18:20
if not, that's also needed for eth2 inclusion

**ralexstokes** 18:31
it is in there

**.vbuterin** 18:31
👍

**.vbuterin** 18:31
excellent

**ralexstokes** 18:31
the only uncertainty i see at the moment is just if the IETF process changes on us at the last minute

**jgm** 18:46
I know that EIP-2537 is coming, but does anyone know the gas cost of doing the signature verification natively in solidity?

**kiwi.eth** 18:57
I know the ECRECOVER opcode is 3000 gas

**kiwi.eth** 18:57
https://ethgastable.info/ found it here
Ah did you mean BLS sig verification? My bad

**ralexstokes** 19:09
<@144468805697929216> like inside the EVM? Not sure if anyone has tried but the thinking is that the math is so resource intensive that we definitely need the precompile

**ralexstokes** 19:09
I’m working on a smart contract right now to use the precompiles for BLS signature verification


### 2020-04-07

**ajsutton** 03:49
If a validator client is running multiple validators that are both assigned as aggregator for the same committee in the same slot - is there any reason for it to produce two `AggregateAndProof` instances (which would both be the same but with different proof signatures) or should it just produce the one?  I don't believe there's any reward for aggregating so I'm inclined to only publish one of them.

**paulhauner** 04:43
That's a good point; the gossip network would try to supress the second `AggregateAndProof` since its `aggregate` has already been seen.

**ajsutton** 04:58
Goodo, that's some code I can delete then...


### 2020-04-08

**protolambda** 01:09
It looks like one of the attestation tests, "empty_aggregation_bits", in v0.11.1, compared to v0.11.0, was broken. The post-state file is missing, making empty attestations look invalid, while they were previously considered valid (maybe they should not be though?). Has anyone else stumbled on this?

**protolambda** 01:15
At the same time, it also looks like the attestation signal in that test has gotten zeroed out, instead of being a valid but empty signature. So test can still pass fine as an "invalid case", but not for the reason I intended. Let me know if anyone has experienced any issues. I will look into fixing this for next release

**protolambda** 01:30
Update: test can pass for now, so you can ignore as implementer. We found the culprit in test generation, and we are looking into related edge cases.


### 2020-04-15

**ajsutton** 06:56
How are clients handling the uncertainty about whether the node is in sync at startup?  For example, if I start a fresh node syncing to an existing testnet I might be half a million slots behind.  When a validator client asks for the duties for that epoch, I'd like to reject the request as not in sync but since I also don't have any peers I can't know how many of those slots were empty.  However processing half a million slots is really quite expensive.

**ajsutton** 06:56
If I wait for peers, then I consider myself not in sync correctly when I'm the only node (e.g local development) so potentially the chain never gets started.

**ajsutton** 06:57
And if I just refuse to process more than `x` slots then if the chain ever does miss that many blocks it will be permanently stalled.

**ajsutton** 06:59
My inclination is that there's some upper bound on the number of slots to process (ie you can't securely sync from more than the weak subjectivity period behind).  But that's probably still a lot of slots so potentially a heuristic around waiting for some number of peers with an upper limit on how long to wait?


### 2020-04-19

**djrtwo** 01:45
We will have the API call on Monday

Just posted a comment with a minimal BN api proposal -- https://github.com/ethereum/eth2.0-APIs/issues/25#issuecomment-616003897
This is largely drawn from existing, used APIs on clients today. It is a good start, but happy to discuss and debate. Check out the notes in the comment before digging into the spreadsheet

**mpetrunic** 12:54
<@!340345049063882753> You could add flag "minPeers" so you can tell your node to reject duties until it reaches requested amount of peers. But even without that, if you don't have peers, you can return duty, if validator proposes, you will process them but you won't propagate then (as you don't have peers anyways), once you obtains peer and discoveres that you are million blocks behind, just discard your chain and start syncing from genesis I guess (if your newly discovered peers have finalized epochs)


### 2020-04-20

**mratsim** 13:09
<@!291925846556540928> is there a conf link already?

**djrtwo** 13:10
api call in 50 mintes
 https://ethereumfoundation.zoom.us/j/8110028326
password is same as last eth2 call. message me if you need it

**mratsim** 13:12
never 😉

**mratsim** 15:00
quick notes: https://gist.github.com/mratsim/f0ab07dcb6e7c040bec5995b69391210

**djrtwo** 15:05
thanks everyone! good call

**protolambda** 15:12
My notes: https://gist.github.com/protolambda/51152013648367e4d9bd1874d0860bc9


### 2020-04-23

**0xalizk** 19:21
what does "domain" mean in the specs?

**djrtwo** 20:10
domain is used to isolate signatures between different components of the spec and from different chains/forks of eth2

**benjaminion** 20:57
See https://benjaminion.xyz/eth2-annotated-spec/phase0/beacon-chain/configuration/#domain-types

**0xalizk** 21:45
your annotations are very helpful <@!573787335796326400> great effort 👍

**ajsutton** 22:19
So a little while back I suggested it would be more efficient for a validator client running multiple validators that are all assigned to the one committee to produce a single aggregated attestation for all those validators instead of publishing each individual attestation.  Turns out, it's explicitly forbidden to gossip aggregated attestations on the attestation subnets.  I can see the advantages of both ideas so 🤷 .  We're currently publishing single attestations anyway so will just leave it that way.


### 2020-04-24

**0xalizk** 16:18
Do all nodes perform BLS aggregation and propagate aggregated attestations? Or do they just forward their own attestation (and other attestations they might receive) to a designated aggregator (=the proposer?) ?

**benjaminion** 17:03
The current design assigns a small number (16) of aggregators per committee who are supposed to aggregate the attestations they see on behalf of the whole committee. Attestations are  gossipped rather than forwarded to a specific validator aiui. https://github.com/ethereum/eth2.0-specs/blob/dev/specs/phase0/validator.md#attestation-aggregation

**djrtwo** 17:28
There are two points worth noting here
1. Attestations see on the wire a valuable to those other than the expected next proposer (they add weight to your local fork choice)
2. A proposer might miss their block or not optimally include attestations, so it's valuable that proposers of subsequent slots also have the aggregates on hand


### 2020-04-29

**0xalizk** 01:22
What's the appropriate channel to ask Trinity-Eth2-module-related questions?

**ralexstokes** 01:24
we have a gitter: https://gitter.im/ethereum/trinity


### 2020-05-01

**m.kalinin** 06:43
We have `PERSISTENT_COMMITTEE_PERIOD = 2048` and `EPOCHS_PER_RANDOM_SUBNET_SUBSCRIPTION = 256` in the Phase 0 spec. I was thinking that these two numbers should be equal in order to get a proper subnet emulation. What am I missing?

**djrtwo** 12:39
`SHARD_COMMITTEE_PERIOD` is 256

**djrtwo** 12:40
ah, that seems like a bug.

**djrtwo** 12:41
the phase 1 spec uses `SHARD_COMMITTEE_PERIOD` to designate that as ~1 day

**djrtwo** 12:41
the phase 0 spec has `PERSISTENT_COMMITTEE_PERIOD` and only used for voluntary exits and is set to 2048

**m.kalinin** 13:20
I suppose `PERSISTENT_COMMITTEE_PERIOD` should be removed from Phase 0 beacon chain spec.

**djrtwo** 13:23
I think the constants should be unified and the phase 0 spec should use SHARD_COMMITTEE_PERIOD of 256 epochs

**djrtwo** 13:24
that or remove...

**djrtwo** 13:24
I see the vlaue there

**djrtwo** 13:24
and remove the statement in voluntary_exits. It is to keep shard shufflings predictable but might be considered too early to introduce. thinking about it

**jgm** 13:31
It may be better to keep the delay between a validator becoming active and allowing it to exit in phase 0 rather than remove it and re-introduce it in phase 1.  If the validator goes from "can exit immediately" in phase 0 to "have to wait a while" in phase 1 it could be seen as a downgrade and/or could cause pushback.

**m.kalinin** 13:35
And it would probably add a bit of complexity to Phase 1 transition process.

**djrtwo** 13:35
I see that <@!144468805697929216> and it would add a little bit of complexity in the transition process

**djrtwo** 13:36
I'd err on the side of fixing the constant in v0.12 and calling it a day

**m.kalinin** 13:37
I can file an issue

**djrtwo** 13:37
thank you

**jonny.derp** 14:03
> ah, that seems like a bug.
<@291925846556540928> 

Pay the man


### 2020-05-03

**gregthegreek** 15:45
Has anyone tested exiting?

**jgm** 15:45
Tested basic voluntary exits on prysm.  My TODO list has testing bulk exits to check out queues

**gregthegreek** 15:46
wicked!

**gregthegreek** 15:46
more or less curious at ensuring the withdrawal credentials match the exit

**gregthegreek** 15:47
thanks <@!144468805697929216>

**jgm** 15:47
Withdrawal credentials aren't used for voluntary exits, it requires a signed message from the validator key

**gregthegreek** 15:53
when do the withdrawal credentials get used?

**jgm** 15:54
Transfers (which, of course, don't exist yet)

**djrtwo** 20:42
And for actually withdrawing out of being a validator (which doesnt exist)

**jgm** 20:50
I'm still very worried about the fact that withdrawal credentials are never tested or checked anywhere.  So many things that could go wrong.

I know we won't have transactions any time soon but would love some way of confirming withdrawal credentials.  Perhaps even an API endpoint that would take a pseudo-transaction with a message signed by the withdrawal key, the withdrawal public key, and the withdrawal credentials to confirm they match up.


### 2020-05-04

**donschoe** 11:02
will the bls upgrade be the only breaking change for 0.12.x?


### 2020-05-05

**thenateway** 17:45
> Withdrawal credentials aren't used for voluntary exits, it requires a signed message from the validator key

**thenateway** 17:46
this makes staking services a bit trickier. Customers can't exit if a staking service doesn't uphold their end of the deal

**thenateway** 17:46
since only the validator key (controlled by the staking service) can be used to exit voluntarily. so the customer has to wait until they get ejected if a staking-service is deliquent

**jgm** 18:34
<@!690731283944570931> there has been a discussion about this on the eth2.0-specs github.  An immediate solution is to provide the staker with a pre-signed voluntary exit transaction.

**collin.myersobolnetwork** 18:35
Interesting

**collin.myersobolnetwork** 18:36
Would users pre sign this transaction during the deposit flow?

**jgm** 18:41
Staking services would provide the transaction.  Of course, getting it to the staker safely may be a challenge


### 2020-05-11

**pipermerriam** 18:07
Not sure this is the right channel but... Taking a look at the REST APIs here: https://ethereum.github.io/eth2.0-APIs/#/Validator/get_validator_duties__epoch__attester

I am curious how frozen those are?  Specifically I'm looking at the `validator_pubkeys` which is submitted via a URL parameter.  Curerntly it is expected to be a single parameter, with multiple public keys encoded as an array with `,` as separators.  Given that url parameters can be provided multiple times, it seems cleaner to have them just be submitted individually

- current: `/validator/duties/<epoch>/attester?validator_pubkeys=key1,key2,key3`
- what I'm proposing: `validator/duties/<epoch>/attester?validator_pukkey=key1&validator_pubkey=key2&validator_pubkey=key3`

The benefit of this approach is that web frameworks, both server and client will handle this natively.  The current approach requires both client and server to do a little bit of extra parsing/validation.

**ralexstokes** 18:24
I ran into this myself and would support this change

**ralexstokes** 18:25
Next step is prolly just a PR, these aren’t as frozen as say the consensus spec

**pipermerriam** 18:27
I'll work on getting a PR open and discussion can continue there if it doesn't get kaboshed here for some reason

**mpetrunic** 18:27
Where does it say, delimited? If you try endpoint you will see its formed like you said

**ralexstokes** 18:28
Maybe a different api version?

**ralexstokes** 18:28
I know the older version wanted keys packed into a comma sep array

**pipermerriam** 18:32
Oh, interesting, I think the spec is correct and does use things the way I was proposing, I was just reading the swagger docs wrong

**pipermerriam** 18:32
https://github.com/ethereum/eth2.0-APIs/blob/master/apis/validator/duties.yaml#L14

**pipermerriam** 18:33
The naming of the parameter is what confused me the most (since the parameter name is plural).  I can see arguments for both naming conventions so nothing wrong there, everyone carry on.

**pipermerriam** 18:33
thanks <@!545555441518772225>

**mpetrunic** 18:34
yeah, makes sense to make it singular 👍

**mpetrunic** 18:35
but naming of endpoints is being changed with complete proposal so thisng might also get changed


### 2020-05-17

**kiwi.eth** 09:22
Any updates on this issue? https://github.com/ethereum/eth2.0-specs/issues/1370 been a while but it's important for honest validators to not be overly penalized during finality delays


### 2020-05-22

**tersec** 13:46
Are there plans to test for not rejecting blocks with invalid attestation slashings, et cetera in https://github.com/ethereum/eth2.0-specs/blob/v0.11.3/specs/phase0/beacon-chain.md#operations in the spec tests, or does 0.12 already have them?

**tersec** 13:47
That's come up a couple times from the Nimbus side -- going through and just fixing the rest at the moment, but for a while the spec did say something else, so maybe worth testing for

**djrtwo** 22:32
You should definitely reject blocks with invalid attestation slashings

I think there are some sanity tests with that. Can pull them up in a bit

**djrtwo** 22:32
> for a while the spec did say something else

Whats did the spec used to say and what does it say now? I might be missing the point <@654267572107083777>


### 2020-05-26

**Deleted User** 12:37
Hi :)
I wonder is there is anything specific for the genesis slot in terms of block proposals - it should be treated just like any other slot, correct? And there will be a validator who will have to propose on that slot?
Perhaps this has been discussed before somewhere in some channel...?

**djrtwo** 14:25
there are no proposals at genesis slot but attestations happen

**djrtwo** 14:25
the genesis slot has a pre-defined genesis block


### 2020-05-28

**snow7880** 15:00
hi, is there a minimum cpu passmark score needed to create a validator node?

**mysticryuujin** 15:11
for phase 0? Doubt it. It runs off a potato

**snow7880** 15:12
so a rasp pi is more than enough?

**mysticryuujin** 15:12
Yeah, there's a few people running beacon node and validators off Pi today

**mysticryuujin** 15:13
Depends on if you're using your own ETH1 node, if you are then I'd say min spec is based on that requirement

**mysticryuujin** 15:14
But you don't need to run an ETH1 node or a beacon node to run a validator, just need to connect to one.


### 2020-05-29

**kiwi.eth** 17:49
Hey <@!291925846556540928> , looking at how we can improve double block detection
Checking the network spec, I'm seeing that if a block for a slot and proposer index has already been seen, clients aren't supposed to broadcast it
Spec here: https://github.com/ethereum/eth2.0-specs/blob/dev/specs/phase0/p2p-interface.md#global-topics

Is this a validation condition that should be ignored for sending blocks to the slasher?

**djrtwo** 18:02
if you're running a slasher, I think that you should drop the block on the network, but forward to your local slasher

**djrtwo** 18:03
problem is that if you see more than 2 and keep forwarding, you've created a dos vector for yourself

**djrtwo** 18:03
so you might still cap the number to send to the slasher

**kiwi.eth** 18:04
I see, thats a good point, thanks

**djrtwo** 18:04
so it's beyond the scope of the basic network spec. It might be worth a note that it's dropped on the network but might be worth checking for slashing... hmm not sure if the network spec should concern itself with this case or not

**kiwi.eth** 18:05
No worries if its out of scope for the spec, wanted to ask to make sure if it was the right way to approach this

**kiwi.eth** 18:06
Also, we've been seeing some issues of having the slasher rely on the beacon node, notably the requirement for indexed attestations. Curious on whats your thoughts are regarding having the slasher client be a beefed up beacon node, vs. a separate client that relies on a beacon node for indexed attestations and blocks

**djrtwo** 18:15
what does the unification buy you in terms of the indexed attestations? presumably, they would need to be created regardless of whether it was integrated or separated
I think i'm missing something

**kiwi.eth** 18:29
Since the slasher is a separate entity right now, a few benefits could probably be made if it acted more like a beacon node:
- Attestations could be saved in the DB as indexed attestations, this saves a lot of expensive computing for historical slashing detection, since currently the beacon node needs to first generate the historical state needed to convert the attestations.
- Because of ^, requesting historical indexed attestations is intensive and the beacon node chokes, preventing it from giving roles to validators. This means if you want to perform historical detection, its best performed on a beacon node that has no validators connected to it.
- There are quite a few places of logic that require modifying the beacon node to adapt to the slasher being a separate client like above in the network spec^^^, whereas if the slasher were a beacon node, it could be adapted to handling everything without cluttering the beacon node with additional logic.

Also, we've been adding functionality to the slasher that lets it serve as a "slashing protector", letting the validator query the slashers history to make sure the validator isn't committing a slashable vote, but this Beacon Node -> Validator -> Slasher -> Validator -> Beacon Node process is rather cumbersome. This is probably the main benefit we'd get from a change like this


### 2020-06-01

**paulhauner** 05:27
Is anyone able to point me towards the fork choice tests mentioned in the call, please?

**paulhauner** 05:27
> Alex Vlasov’s fork choice tests will go into v0.12.1. Look good, just need to work out best way to integrate.

**alex.vlasov** 09:17
There are two flavors of tests currently (format differ slightly, allowing optional checks in one flavor):
https://github.com/harmony-dev/eth2.0-spec-tests/tree/fork_choice_integration_tests_v012x/tests/minimal/phase0/fork_choice/integration_tests
https://github.com/harmony-dev/eth2.0-spec-tests/tree/fork_choice_integration_tests_v012x_optional_checks/tests/minimal/phase0/fork_choice/integration_tests

In general, updates goe here https://github.com/ethereum/eth2.0-spec-tests/issues/17


### 2020-06-02

**paulhauner** 01:39
Thanks <@!600991921275535360>! Is it known which set of tests are likely to be included in v0.12.1? 🙂

**djrtwo** 02:21
Welcome some input on that :)

**donschoe** 08:41
just in case that we decide in favor of a tunable genesis time, I would advise to do it soon, even though it's a breaking change

**donschoe** 08:41
https://github.com/ethereum/eth2.0-specs/pull/1861

**alex.vlasov** 09:50
> Thanks <@!600991921275535360>! Is it known which set of tests are likely to be included in v0.12.1? 🙂
<@!361447803194441738> don't know
the idea is in theory some clients can implement processing in slightly different way (e.g. drop early messages instead of delaying them). Which is not great from a compatibility point of view. But I believe it's allowed by the specs.
Optional checks is the way to mitigate the problem.

**djrtwo** 12:48
<@557201004060213248> is it breaking if we release bfore anyone has a genesis event in production? 😶


### 2020-06-03

**donschoe** 09:53
yes I was thinking the same

**donschoe** 09:53
we don't have to be pedantic about versioning if everyone knows that v0.12.0 goes straigth to the bin

**donschoe** 09:53
thanks for considering it 👍


### 2020-06-05

**djrtwo** 15:56
Warning! If you are working on v0.12.1 update, please make sure that you are computing the attestation subnet lookahead correctly
<@!491624610215886849> pointed out that we modified in the validator guide to _publish_ messages using the new calculation but not to _find peers_ using the new calculation. 

fix/clarification here:
https://github.com/ethereum/eth2.0-specs/pull/1876


### 2020-06-07

**Deleted User** 09:21
https://ledgerwatch.github.io/bls_and_eth2.html


### 2020-06-09

**jgm** 12:20
Not really apropos of anything, but here is a distribution of gas usage for the deposit contract on Topaz (successful direct transactions only).

Main takeaway is that a "safe" gas limit is north of 400,000; 450,000 seems reasonable (or 500,000 if you want to be sure).
[attachment: gasused.png]

**djrtwo** 15:39
Yeah, the iterative merkle tree in the contract provides huge gas savings (across the board) but at the cost of being highly variable

**jgm** 16:03
I did find it cool that you can so clearly see the steps (those frequencies are literally 50%, 25%, 12.5%, ~6.28%, after which the fixed costs start to ruin it)

**djrtwo** 16:04
yeah, cool!


### 2020-06-11

**djrtwo** 15:23
we're merging this https://github.com/ethereum/eth2.0-specs/pull/1880 into fork choice
It is non-substantive but (1) clearer in intended logic and (2) avoids unnecessary lookups in the normal case(s)


### 2020-06-17

**arnetheduck** 12:25
https://github.com/ethereum/eth2.0-metrics/blob/master/metrics.md - how recent is this? has anyone gone through the metrics recently and made sure they still make sense?

**ajsutton** 21:06
I think it's pretty outdated.  Teku supports most of them but particularly the root metrics seem weird.

**ajsutton** 21:07
But `beacon_slot`, `beacon_head_slot` and the finalized and justified epochs are extremely useful.  previous live vs active validators is also very useful.  I don't think I've paid any real attention to anything else (though reorgs might have been interesting during non-finalization had I thought to look)


### 2020-06-19

**philcares** 07:20
Have you ever thought about a decreasing reward for stakers with larger stakes? e.g. to avoid huge staking pools? What have been your thoughts about it?

**protolambda** 07:30
The unit of work is already set in units of a maximum effective balance of 32eth. If you go above that, you have to run more validators for it to be effective. The challenge we are really facing is to encourage running validators on different machines as much as possible. By making that accessible, and modeling slashing cost to be higher when more get slashed at the same time, that is at least a start.

**philcares** 07:52
Hmm maybe decrease rewards with increasing numbers of validator per node? I am trying to think about other incentives for people to run their own validator. Any other ideas than modeling slashing?

**jgm** 07:54
You'd need to start with a foolproof way of knowing which validators are on which nodes.

**protolambda** 08:20
Knowing which validators run on which node would also be terrible for privacy. What we should be doing is lowering the cost of decentralization as much as possible, so that there's little to no reason left for anyone to run too many on a single machine

**sacha6557** 13:29
> trustless staking pools are a key part of this puzzle  (it's actually a design goal of the spec to support them, but we've done a terrible job at communicating it so far)


### 2020-06-23

**snow7880** 15:44
hi all, would a Chuwi Larkbox be enough for Eth staking? It has a Celeron J4115, 6GB of RAM and M2 storage

**protolambda** 15:50
<@!161412259724263424> That should be enough for phase 0 validator work, give it a try on Onyx testnet. https://prylabs.net/

**snow7880** 15:54
I have ordered one and it is estimated to arrive in august

**snow7880** 15:54
i will try it with testnet

**settler0010025** 15:55
Hi guys, is it smart for a noob to start validating on Altona when it’s rolled out soon or better to get on an existing testnet first?

**protolambda** 15:56
<@!161412259724263424> I recommend the prylabs discord, they have more users running on all kinds of machines, they can answer your question better. Here's a link: https://discord.gg/RhNx7wZ

**snow7880** 15:57
thank you very much!

**protolambda** 15:57
<@!518551371176345610> the Onyx testnet is already up if you want to try Prysm. Altona will be launched later, estimates are end this week, but not clear yet.

**djrtwo** 15:57
I would wait to run altona next week at this point

**settler0010025** 15:59
<@291925846556540928> <@203220829473996800> thanks guys

**jgm** 21:20
Might want to tidy up the messages in the repo linked to in the latest blog post:

> To avoid any shred of doubt in the safety of this _critical_ contract, we recommend using the new Solidity contract for eth2 mainnet

_checks linked repo:_

> **THIS IS NOT THE OFFICIAL DEPOSIT CONTRACT. NOT SUITABLE FOR ANY USE**

**djrtwo** 21:20
yes, you're right

**djrtwo** 21:21
the plan is to port to spec repo soon, but will fix that immediately

**jgm** 21:27
Seems like it uses about 25% of the gas of the vyper contract, which is nice.

**djrtwo** 21:52
updated, thanks <@!144468805697929216>

**djrtwo** 21:53
> Seems like it uses about 25% of the gas of the vyper contract, which is nice.
yes! I'd be happy even if it were at parity, but the reduction here is really nice

**djrtwo** 21:53
The formal verification report has a table of min and max gas costs


### 2020-06-24

**jgm** 14:02
Quick and dirty comparison of the Vyper and Solidity gas usages.  the Solidity contract was run for 1 million transactions, which is approaching the limit we'd expect to see on mainnet.
[attachment: gasused-vyper.png]

**jgm** 14:02
[attachment: gasused-solidity.png]


### 2020-06-26

**Deleted User** 12:40
Looking at the spec, I cannot figure out when any `ProposerSlashing` and/or `SignedBeaconBlockHeader` objects are created - am I missing something?
This came up while I was wondering how to implement the `/v1/beacon/headers` API endpoint

**.vbuterin** 12:43
Users create proposer slashings and sign block headers locally

**.vbuterin** 12:43
I guess if it's anywhere it should be in the honest validator guide

**djrtwo** 12:59
When creating a signed beacon block,  because of the way SSZ hashing works, you can replace the body with its root. The resulting object is a signed beacon block header and the signature remains valid

**Deleted User** 13:06
thanks, makes sense now!


### 2020-06-29

**hsiaowei** 16:35
Hey! Hooray to Altona first 🎉 

We realize that there are some missing type issues in PySpec. To avoid inconsistency between pyspec and static language implementations, #1746 (https://github.com/ethereum/eth2.0-specs/pull/1746) is about making the Python typing more explicit and bounded with `remerkleable` SSZ internal checks around `uint`. (Thanks to <@!203220829473996800> and <@!600991921275535360> )

To avoid other ambiguity, I also created #1935 (https://github.com/ethereum/eth2.0-specs/pull/1935), which includes phase 0 `int_to_bytes` refactoring change. I fully understand it’s a bad time to increase overhead for client teams and I suppose this scope of this change depends on how do clients handle `int_to_bytes` implementation currently. If you have time, please take a look, especially, let me know if you hate it! 😄


### 2020-07-01

**arnetheduck** 09:01
hm, is there a reason the genesis fork version is not included in the state? since it's needed to verify deposits, it'll not be possible to bootstrap with just state, down the road, when we've gone through 2 forks

**benjaminion** 10:01
GFV is a configuration parameter, just like many of the other parameters that are outside the state, but are needed to run/verify the chain. For example DOMAIN_DEPOSIT is also needed, but that's not in the state either.

**djrtwo** 14:00
True, <@!449019668296892420>. There really is an implicit input to the state transition (the configuration). Note that the upgrade path for configuration is to never overwrite but only to add -- e.g. `PHASE_1_MAX_DEPOSITS` if we wanted to change max deposits per block in phase 1 -- so you'll always have access to that un-tainted genesis fork param


### 2020-07-03

**djrtwo** 19:56
https://ethresear.ch/t/public-single-leader-election-psle-secret-probabilistic-backup-election-spbe/7633


### 2020-07-15

**prestonvanloon** 01:03
Does anyone know why we're using little endian? I don't remember and now I'm wondering why

**djrtwo** 01:03
maps to most modern architectures and conforms with wasm were the main two

**prestonvanloon** 01:05
ah gotcha, that's good enough for me, thanks!

**ajsutton** 01:22
Aren't we overdue to change endianness again?

**prestonvanloon** 01:22
lol

**prestonvanloon** 01:23
yeah let's change it


### 2020-07-23

**donschoe** 18:11
what does APR stand for?

**djrtwo** 18:12
annual percentage rate (discussion removed)

**donschoe** 18:12
ok


### 2020-07-28

**simba4171** 14:00
Hey

**simba4171** 14:02
Eth 2.0 Phase 0 launching August 4th?

**benjaminion** 14:03
Nope. But the final testnet is launching on that date.

**simba4171** 14:03
So there have been various testnets now, and after the final testnet, it will launch right?

**Deleted User** 14:06
This (`medalla`) is _the_ public testnet, as opposed to being a dev testnet.

**Deleted User** 14:08
https://medalla.launchpad.ethereum.org/

**simba4171** 14:12
Oh

**simba4171** 14:12
And we  cannot get Eth 2.0 without enough people becoming validators ?

**simba4171** 14:14
I dont wanna send my ethereum and "lose" it lol, to get stake. I personally would rather keep it...

**donschoe** 14:34
yes, you can decide whether you want to stake or keep it for now

**simba4171** 14:35
If I stake it, it will be gone but I will get a percentual% return every year.. ?

**donschoe** 14:44
If you stake it, it will be "locked," you won't be able to access it but you still provable own it with your keys, and you will get a certain annual return, exactly. If you do not stake it, you will be able to transfer it anytime.


### 2020-07-29

**hatter_hats_finance** 15:28
> If you stake it, it will be "locked," you won't be able to access it but you still provable own it with your keys, and you will get a certain annual return, exactly. If you do not stake it, you will be able to transfer it anytime.
<@!557201004060213248> you will need to preform your duties as well to get the rewards , staking alone will not do it(or even will end up in getting penalised for not performing your duties)

**cute_puppy_39039** 23:35
Does anyone know how many validators or eth (v*32) the deposit contract needs to activate?

**jed1559** 23:38
16,384 validators: https://github.com/ethereum/eth2.0-specs/blob/dev/specs/phase0/beacon-chain.md#configuration

**cute_puppy_39039** 23:39
Thanks!


### 2020-07-30

**donschoe** 08:01
medalla.beaconcha.in has a tracker

**blueavm.eth** 10:37
Question specific to testnet launch - If user does not have required infra to run validator now then is it possible to opt for any test net service like rocketpool for this test net?

**_0xuser** 10:56
> Question specific to testnet launch - If user does not have required infra to run validator now then is it possible to opt for any test net service like rocketpool for this test net?
<@654738470106955786> Rocket Pool will launch on Medalla a few days/weeks? after the launch of Medalla.
It's likely that other staking services providers will launch on Medalla as well

**dapplion** 14:12
Is there a reason why in the deposit contract `DepositEvent` event, either `pubkey` or `index` are not an indexed parameters? It would make it so much cheaper to check if a given validator has already deposited.

**jgm** 14:16
<@!688748669268132001> 
```
curl --data '{"query": "{deposits(where {validatorPubKey:\"0xa2fbaa9e4b454c672ff1e89cd70c5f5e84d7dfab9a3b011c12d56d6f3e56aef0a760ba3e7df78ed8f2783971ea54962a\"}){index amount withdrawalCredentials signature}}"}' https://api.thegraph.com/subgraphs/name/attestantio/eth2deposits-medalla
```

**dapplion** 14:18
<@!144468805697929216> That would work! But assuming one does not want to use TheGraph and only their own node, the previous question still applies?

**jgm** 14:20
Okay well the specific answer is likely to be "no particular reason but too late to change it now"

**jgm** 14:20
(which is why I built that subgraph)


### 2020-08-01

**simba4171** 11:03
Is phase 0 aimed to be live August 4th?

**ryg9705** 12:08
<@!406468568201297932> No only the official multi-client testnet.

**ryg9705** 12:09
<@!406468568201297932> It's planned to run for 3 months. If all goes smoothly and there aren't any critical issues that pop up phase 0 might launch after this before year end.

**simba4171** 12:19
Ohhh...

**simba4171** 12:19
Okay !

**simba4171** 12:19
Question ..

**simba4171** 12:19
Why do you think Ether has gone up so much in price?

**djrtwo** 12:21
This server is not a good place for price discussion. Maybe try r/ethfinance subreddit

**evanvanness** 22:50
<@!134118181710200833> citation please on 3 months.


### 2020-08-02

**d8acom** 00:20
Is miners not moving over to phase 1 gonna be a problem?
Resulting in a fork?
Or is that kinda covered already?


### 2020-08-03

**simba4171** 22:48
Xd

**simba4171** 22:48
Hope the testnet works out good tomorrow


### 2020-08-04

**simba4171** 09:50
https://www.reddit.com/r/ethstaker/comments/i18ju5/announcing_the_ethereum_2_phase_0_multiclient/?utm_medium=android_app&utm_source=share


### 2020-08-10

**jgm** 07:16
Is it legal for a validator to aggregate its own attestations prior to broadcasting them, regardless of if it is an "official" aggregator for that (slot,committee)?

**ajsutton** 08:37
<@!144468805697929216> It is not legal to publish any aggregated attestation on the subnet topics, they must have a single validator only. And I think the global one requires SignedAggregateAndProof messages.  So no.

**jgm** 08:53
<@!340345049063882753> any idea why that restriction is in place?  If my validator is generating a number of attestations for the same (slot,committee) it seems a waste of bandwidth and computation to send each individually.

**ajsutton** 09:05
Yes I was planning to just send aggregates as well. I guess the one advantage is that it limits the amount of gossip going around. Otherwise a node could aggregate and broadcast a huge number of different attestations to swamp the network. Whereas with these rules there’s a much more limited number of unique messages that can be sent and they have to come from the actual validator not just someone who collected and aggregated them in different ways.

**jgm** 09:09
True, although you could probably manage that with some sort of peer scoring.  The all or nothing approach to subnets does feel very inefficient at scale.


### 2020-08-11

**victoreth1670** 16:39
When will  gas fee come down ?

**djrtwo** 21:18
<@740996787548061849> please keep on topic


### 2020-08-17

**0xalizk** 16:46
Does this make sense:

**0xalizk** 16:46
ETH2.0 clients are light enough to run on the same machine. We can have a meta-client that assigns one master (e.g. @prylabs), the others are silent workers (they keep up w/ consensus but don't attest)

If master deviates, one of the workers becomes the new master instead

**djrtwo** 16:47
you can definitely do a local meta-client

Wei Tang did a talk about this type of design at EDCON 2019 (in relation to eth1)


### 2020-08-21

**mratsim** 08:16
Community question on slashing: https://www.reddit.com/r/ethstaker/comments/idn51w/what_happens_after_you_get_slashed_all_the_info_i/


### 2020-08-22

**pscott1337** 23:49
Hey y’all!
I had a question that fits perfectly with the last message haha.
I was thinking about what happens if a user accidentally removed his slashing db (where the record of published blocks and attestations are kept).
I know we always assume that BN can be malicious, but in the event where someone removed his slashing db, could he recover it by querying from the bn ?

I **think** this could be safe if you stop querying at the last finalized epochs (since you won’t be publishing attestations on finalized epochs?). Your VC would need to be sure it doesn’t then publish any block / attestation between the last finalized block and the time it started recovering the db.

Am I missing something here, and would it be useful for clients to implement this recovery function?

Thanks! 🙂

**ralexstokes** 23:57
yeah its an important question as some slashings from the medalla event were effectively due to this

**ralexstokes** 23:58
the first step is just making the key pair + history portable across clients -- client teams are working on this aiui after the medalla event

**ralexstokes** 23:58
the next step is then making sure the keys + history are available

**ralexstokes** 23:59
a particular client would be able to generate the history for any validator according to its view of the network,

**ralexstokes** 23:59
so anything on chain is likely safe (wrt being sure of inclusion)

**ralexstokes** 23:59
if you publish an attestation and it only ends up in a node's operation pool (that then goes down..!) you may be in trouble


### 2020-08-23

**ralexstokes** 00:00
there is a middle ground where a client generates everything it can and then the validator user can say "don't broadcast anything in this time frame, bc i'm not sure"

**ralexstokes** 00:00
which will likely be better than getting slashed

**ralexstokes** 00:01
i've been tossing around the idea of a third-party service of "validator operation" backups as a kind of insurance for this

**ralexstokes** 00:02
there is a tricky design question when you get to this stuff which is the trade-off b/t protecting a validator's stake and the effective moral hazard generated via insurance


### 2020-08-24

**nishant0** 11:33
The majority of the slashings were due to users misplacing their validator db. Observing how users ran their validators, there were a few interesting situations:
- Users running in docker, a few of them forgot to set the appropriate volume in docker. So on each restart they would get a fresh validator db losing all record of their previous history.
- Some of them pointed to a wrong directory on restart for some reason, so their 'real' validator db was unused. And instead they used a new one and ended up getting slashed again. 

The other causes of getting slashed were similar, it was mostly user error with misplacing their db. And a common theme was that for some trivial reason they ended up pointing to the wrong directory and ended up getting slashed. The whole medalla slashing event probably showed that it is too easy for an average user to get slashed. 

The attestation/proposal history of different keys and the access to those keys are too decoupled in my opinion. I am assuming that most clients have a common slashing protection db which aggregates histories of all different keys. However there is nothing preventing any user from accessing those keys and proposing/attesting to them without that db. What would make a difference here would be to tightly couple access to those keys and the attestation/proposal history of that particular key by storing it in the same directory. 

Being able to attest/propose would be dependant on the att/proposal record stored next to the key. This makes it much harder to accidentally 'lose' your attestation/proposal history. 

The cons of doing something like this would be increased duplication of histories for different keys, slower start up times for users running a lot of keys. However the benefits of something like this make it worthwile imo. I was curious on what the other clients think on safety mechanisms to prevent users from slashing themselves.

**radekkapka** 14:40
hi <@!291925846556540928>

**radekkapka** 14:40
I am a new dev on the Prysm team and I wanted to ask you something about my issue: https://github.com/ethereum/eth2.0-specs/issues/2012

**radekkapka** 14:41
you submitted a PR for it

**radekkapka** 14:41
I added a comment after the PR has been submitted and you probably didn't have the chance to see it before the issue got automatically closed

**radekkapka** 14:41
https://github.com/ethereum/eth2.0-specs/issues/2012#issuecomment-677909187

**djrtwo** 14:41
taking a look

**radekkapka** 14:41
thanks!

**djrtwo** 14:45
https://github.com/ethereum/eth2.0-specs/issues/2012#issuecomment-679170802

**djrtwo** 14:46
let me know if that makes sense to you

**radekkapka** 14:47
this is clear to me

**radekkapka** 14:48
I am talking about a different part of the Honest Validator spec

**radekkapka** 14:48
> If over half of the block proposers in the current Eth1 voting period vote for the same eth1_data then state.eth1_data updates immediately allowing new deposits to be processed

**radekkapka** 14:48
If we are at the last slot of an epoch

**djrtwo** 14:48
I see

**radekkapka** 14:48
And the vote count for block X is e.g. 49.99%

**radekkapka** 14:49
then the current proposer would move it to over 50%

**djrtwo** 14:49
what is the "last proposer" here?

**radekkapka** 14:49
the proposer in the last slot

**radekkapka** 14:49
should have named it "current"

**djrtwo** 14:49
their block is processed before the epoch transition

**djrtwo** 14:51
in slot `N - 2` to `N - 1`, the slot transition is applied and the `N - 1` block is processed (thus adding the "last" proposer's votes)
in slot `N - 1` to `N`, the slot and epoch transition is applied and then the `N` block is processed (thus starting the new period)

**djrtwo** 14:52
but the `N` block peaked at the result of the epoch transition when producing their block and thus knows they should be voting in a new period

**radekkapka** 14:56
Thank you for the explanation, I actually got a little confused when it comes to 50% of votes calculation. I was looking at block proposals in the codebase and mixed it with transitions.
Everything is clear now, thanks once again!


### 2020-08-25

**pscott1337** 08:55
<@!476250636548308992> I think this echoes to what I wrote before about recovering a slashing DB from your keys.

As you mentioned, duplication of histories might get cumbersome in terms of space on device (imagine after a couple of years...).

The issues you mentioned all seem to have an easy 90% fix:
On client start, check if slashing db is empty.
If it is empty, issue a warning like "It seems like you forgot to add the path to your db!".
Of course, the client should have a flag like `--first-start` or `--empty-db` to bypass that check.

This does not, however, fix the case where the db is present but invalid. 

Echoing back to what I wrote earlier, if clients had a slashing db recovery mechanism, then we could "sanity check" the db up to a certain degree of confidence (something like last finalized epoch?).
And, in the event really has lost his slashing db, this could become really helpful. (the recovery mechanism could even accept multiple bn to check against).

I'm interested in hearing everyone's thoughts 🙂

**jgm** 09:30
Binding keys to slashing protection information more tightly is always going to be difficult, because there is ultimately nothing that can be done to stop someone from taking the key and signing whatever they like with it.

Not sure about the idea of failing if a slashing DB doesn't meet requirements is practical: there are a lot of situations where it would be hard to keep this sane (addition of a new validator, restart after being offline for a couple of days, _etc._)  Transient flags aren't necessarily a good solution, as they don't fit in well with automated services.

It so happens that I finally managed to write up an article on our keymanager, which we use to solve this problem by having distributed keys and requiring validator clients to go through an API for signing rather than having any access to the keys directly.  Of course, it won't fix the "admin can take the keys and do what they want" piece, but it does provide additional layers of security (and availability) and significantly reduces the attack surface.

https://www.attestant.io/posts/introducing-dirk/

**nishant0** 10:03
ah nice, will be reading that article now 
on this 
> Binding keys to slashing protection information more tightly is always going to be difficult, because there is ultimately nothing that can be done to stop someone from taking the key and signing whatever they like with it.

That is true, although I wanted to reduce the potential spots for where the average user can accidentally slash themselves. If a user takes the key and signs whatever then not much we can do to stop them.

> The issues you mentioned all seem to have an easy 90% fix:
> On client start, check if slashing db is empty.
> If it is empty, issue a warning like "It seems like you forgot to add the path to your db!".
> Of course, the client should have a flag like --first-start or --empty-db to bypass that check.
<@!212146572736200704>  I guess that would be one way but it  might potentially confuse users
who are starting up the first time, as their slashing db's will be empty. You could end up in a situation where users just end up bypassing it with a flag and continue doing this in the future (which might miss cases where their db actually is missing).

**jgm** 11:51
> That is true, although I wanted to reduce the potential spots for where the average user can accidentally slash themselves. If a user takes the key and signs whatever then not much we can do to stop them.

Yep agreed.


### 2020-08-30

**alon.ssv.network** 11:10
We (at BloxStaking) did just that, we have a remote signer that holds internally it's attestation data for slashing protection.
It's crucial IMO... the signer should be the ultimate authority of deciding what to sign.


### 2020-09-06

**wschwab** 10:44
Hey all, William from the Cat Herders here. This tweet got me thinking: https://twitter.com/mysticryuujin/status/1302051842332000257

Do you (any/all of you) think that there is a good way to implement war games for the Beacon Chain? I don't really have an idea about how structured games could provide useful context for the chaos of the system actually going live, but your opinions are certainly more educated than mine. Even if we don't have a good implementation for war games, should there be clearer protocols about under what conditions a fork would happen?
I'd be happy to present any ideas to the Cat Herders, and to help wherever I can.

**sky.cactus** 10:44
Wouldn't it just be a matter of "he who has the most nodes wins"?

**wschwab** 11:48
Or maybe he who can coordinate the most nodes. Though I'm not sure what that would look like, either. That's one of the reasons I'm asking, seeing if anyone has a vision for how such a thing might work. I could see value in a full fork rehearsal, but I would think that's different than trying to add in some kind of adversarial aspects.

**_0xuser** 12:37
There are attacknets running, and I've seen discussions about doing a hard fork on Medalla to test the process

**wschwab** 14:23
Does this need a proposal on the call? How might this move forward?

**ajsutton** 20:53
Also worth nothing that we've seen what happens when there are chain splits on various test networks. If you have a reasonable split of clients finality stops, client devs fix the bugs and eventually everything converges on the same chain and carries on again (this effectively happened in the Medalla chaos in a few different ways). If one client has more than 2/3rds of the validators, then the chain finalizes with whatever bug that client happens to have.  That's really messy and would require a lot of out of band coordination to sort out.  We saw this with one of Prsym's testnets (maybe Sapphire?) but since it's goal was to be a single client testnet anyway we just left it run as-is and only Prysm could ever sync it.


### 2020-09-08

**mysticryuujin** 13:22
Also: https://twitter.com/VitalikButerin/status/1301298086027821056?s=19

**mysticryuujin** 13:23
If we're going into this knowing attacks are possible, wouldn't it be in the best interest of the network to demonstrate that capability?

**mysticryuujin** 13:24
An attack net is great and all, but unless the response to that attack is also being simulated, as opposed to just fixed and move on, it's not the same thing

**mysticryuujin** 13:26
Red Team / Blue Team, not just Red Team 🙂


### 2020-09-14

**wschwab** 16:19
Is there a way to integrate this (forking simulation) into Spadina? An ephemeral testnet seems like the right place.


### 2020-09-15

**gregthegreek** 19:25
hey everyone 🙂

**gregthegreek** 19:26
Sooooo wondering if theres been any push for clients to conform to a standard API (i.e the specification)

**gregthegreek** 19:26
We have support in a beta branch for eth2 in web3.js and its becoming a bit unreasonable to maintain 4+ different API schemas

**gregthegreek** 19:36
cc: <@!416370369675395072>

**djrtwo** 20:19
https://github.com/ethereum/eth2.0-APIs

**djrtwo** 20:19
See <#710831784991916072> channel

**djrtwo** 20:19
Pretty strong momentum for it to be widely adopted

**djrtwo** 20:20
Theres a conformance tool maintained by infura

**djrtwo** 20:20
And lighthouse has a generally complete implementation here
https://github.com/sigp/lighthouse/pulls


### 2020-09-16

**gregthegreek** 03:25
oh awesome 🙂

**chaserxy** 15:38
this table is ConsenSys Codefi's explainer of rewards and penalties at the beginning of each new epoch.
* is this correct?
* if it is, how should I interpret the last two rewards?
* what is "block attesters" in the proposer reward calc?
* does each of the involved proposers/attesters get those amounts, or are those the total sums for all participants?
[attachment: consensys-codefi-rewards.jpg]


### 2020-09-17

**_0xuser** 08:05
> this table is ConsenSys Codefi's explainer of rewards and penalties at the beginning of each new epoch.
> * is this correct?
> * if it is, how should I interpret the last two rewards?
> * what is "block attesters" in the proposer reward calc?
> * does each of the involved proposers/attesters get those amounts, or are those the total sums for all participants?
<@!451873750502342686> Those are: "Proposer incentive per proposer" and "Attester reward per validator".
Block attesters there are Number of validators online in a slot
That's per proposer/validator

**chaserxy** 10:12
<@!413635991233101825> thanks, I think I see it now. so for the proposer reward, `base_reward // 8` is multiplied by the number of attestations the proposed block gets, right?


### 2020-09-23

**djrtwo** 13:03
> wouldn't it be in the best interest of the network to demonstrate that capability?
all of the work done on weak subjectivity sync (force inclusion of a checkpoint in a block sync) is exactly the functionality needed for such a soft fork recovery. All clients are targeting having and testing such functionality in the next few weeks


### 2020-09-25

**qwoyn** 05:41
thanks for the recommendation <@!405158743920345128>, i made it!  🙂

**arnetheduck** 09:10
> A validator should create and broadcast the `attestation` to the associated attestation subnet when either (a) the validator has received a valid block from the expected block proposer for the assigned `slot` or (b) one-third of the `slot` has transpired (`SECONDS_PER_SLOT / 3` seconds after the start of `slot`) -- whichever comes _first_.
does anyone implement option (A) as of yet? based on medalla, it seems like all attestations start dropping in at the 4s mark


### 2020-10-05

**jemenger** 22:27
Is there documentation of the "ceremony" for the deployment of the Eth2 deposit contract, i.e.  describing system isolation, ensuring that the bytecode generated/deployed is what you expect it to be, that the address is properly communicated, etc?

Is this something that is going to be communicated to the community?

**jemenger** 22:30
Not that it should be automated or anything, but it may be a good idea to have at least its basic structure known, to get feedback into the process and promote good practices. A certain level of security by obscurity may also be appropriate.


### 2020-10-06

**ryg9705** 18:39
<@250259755484839957> Since you can validate the bytecode against the source code yourself (e.g in etherscan) I don’t see why we would need a formal process.


### 2020-10-07

**jemenger** 06:54
This validation would require knowing the version of solidity, correct? The assumption would be that the same version as the audit would be used for the deposit contract, but in this case I am calling for more formal process so it can be understood how it is built and deployed. That we would not have to dig around, rely on authority and etherscan, etc. to do that validation.

**jemenger** 07:22
Also, FYI, exact version of solidity and command to compile is in the spec.  https://github.com/ethereum/eth2.0-specs/tree/dev/solidity_deposit_contract

**sky.cactus** 07:26
No way to use a smart wallet as "owner" of the deposited funds?

**sky.cactus** 07:26
Feels like a bit of a step backwards.  😢

**sky.cactus** 07:28
Or at least in the opposite direction as we are striving to move things elsewhere (AA, everything is a contract, etc.).

**ralexstokes** 22:27
the "owner" of the funds are the validators on the beacon chain, though

**ralexstokes** 22:27
the ether is just moving across a tunnel/bridge and will later be able to move to other places in the ethereum protocol


### 2020-10-08

**sky.cactus** 00:55
Validators can't be smart wallets?

**ralexstokes** 02:16
I suppose it depends on what we mean by “validator” and “smart wallet” — today, a validator is a BLS keypair; there is work to allow signatures to be computed under MPC to allow, e.g. decentralized staking pools

**ralexstokes** 02:18
We could think about moving more of the validator logic on-chain once there is an execution scheme reachable from the beacon chain but in the near term we won’t have that

**djrtwo** 18:18
by owned, maybe you mean the withdrawal of funds going to a smart contract. Right now no, the withdrawal creds (version 0x00) are a bls pubkey that will sign where funds go at withdrawal. 
There is active discussion of making a version 0x01 that is an eth1addr and can thus be a smart contract

**sky.cactus** 18:23
Ideally, validators could be smart wallets directly.  As an example, maybe I have a 2 of 3 multisig wallet for validation so I can run 3 different clients and then only sign if all agree.

**sky.cactus** 18:25
So when I submit my validation, it would go through a contract, and the contract is what would be making the assertion.  What specifically the wallet requires will vary by wallet, but it could be anything from recoverable wallet, social recovery wallet, multisig, combination of the above, etc.

**sky.cactus** 18:25
Limiting only to BLS key means that I am limited in the ways I can secure my account, and securing a high value account that is automatically executing code is hard.

**sky.cactus** 18:26
I am guessing  the issue is that the contract executes as part of a block, and the validation process doesn't have an EVM associated with it to process contracts?

**protolambda** 18:28
With BLS various schemes to do multi-sig like validation are possible. See the ongoing secret-shared-validator work. And similarly for withdrawals, the key can be split

**sky.cactus** 18:49
Multisig was just an example, what I really want is a recoverable wallet.

**sky.cactus** 18:50
That way I don't need to worry so much about destruction of my signing key.  I could store it ephemerally in a secure execution context for example, and if the box goes down I can recover access via the contract.

**ralexstokes** 23:13
do you have an example of a set of contracts implementing a "recoverable wallet"?

**ralexstokes** 23:13
what comes to mind if some kind of shamir secret sharing w/ your base secret, e.g. the one used to seed a HD key tree

**ralexstokes** 23:14
from there we have BLS EIPs to generate certain keys for withdrawal/signing in an eth2 validator context


### 2020-10-09

**sky.cactus** 02:08
<@539495253418180618> https://github.com/Zoltu/recoverable-wallet/

**sky.cactus** 02:09
Can't be implemented off chain because it needs a time delay, which it gets from Ethereum.

**tersec** 12:04
for the v1.0.0-rc1 phase 0 spec test vectors, is it expected that the `BeaconState` (and only `BeaconState`-related objects, so far that I've foun ) would mismatch <@!203220829473996800>'s `zcli hash-tree-root state` command? For example,
```
$ zcli hash-tree-root state tests-v1.0.0-rc.0/mainnet/phase0/ssz_static/BeaconState/ssz_random/case_2/serialized.ssz
0xc7556f825134204c8f2524856868cd4a3128baed2831aa25bb471c94af06faca
$ cat tests-v1.0.0-rc.0/mainnet/phase0/ssz_static/BeaconState/ssz_random/case_2/roots.yaml 
{root: '0x3e4ec1601f33c253e7c32497d5c62f3b50880a3293476201c1454cf4585cda7b'}
```
For the 0.12.3 phase 0 spec test vectors, zcli and roots.yaml match, as do other `tests-v1.0.0-rc.0/mainnet/phase0/ssz_static/` directories that I've tried (e.g., attestations). Sure, the current zcli/zrnt is 0.12.3-targeted, but diff between that 1.0.0-rc.0 doesn't show any obvious-to-me data structure/type differences.

**protolambda** 12:07
I recently updated zcli to use a new SSZ backend. Still, it was passing tests in ZRNT in v0.12.3. Will check latest test vectors and cli.

**tersec** 12:08
yeah, it's still consistent with the v0.12.3 test vectors

**tersec** 12:08
(that I've been able to determine; haven't tried all of them)

**protolambda** 12:09
Thanks. Afk now, but can check in an hour from now

**tersec** 12:09
sounds good; it's not urgent, but definitely curious.

**protolambda** 12:10
If you're feeling adventurous you can also open the eth2spec package in a python shell, and load a BeacknState, then htr it

**tersec** 12:10
it's also possible I'm just missing something in `git diff v0.12.3 v1.0.0-rc.0` that should explain this

**protolambda** 12:11
Maybe you're looking at phase1 types accidentally?

**tersec** 12:12
no, for Nimbus I started to exclude phase1 test vectors from being extracted at all for the moment (for sort of devops reasons)

**tersec** 12:12
and see the command lines above -- they're explicitly referencing `phase0`, for `zcli`/`cat foo/roots.yaml`

**protolambda** 12:14
Hmm, I looked at the GitHub diff quickly from my phone, and it looks like just the roots changed, but not the input data. Probably a bug then. Will investigate

**protolambda** 14:22
Ok, it appears it's mostly still the same merkle tree, but with a larger eth1-votes list. The `EPOCHS_PER_ETH1_VOTING_PERIOD` config value changed from 32 to 64, and affects the merkle tree depth in the state. This makes the release candidate incompatible with v0.12. The test repo has the right configurations for reference. Was not aware of this change myself yet, but the release notes do state configuration changes.

**protolambda** 14:31
FYI, the new ZCLI has a flag to use custom configuration files. So you can check and debug tests with ZCLI

**protolambda** 14:33
For example (take config and test state from tests repo):
```
zcli hash-tree-root state --spec=rc0_config.yaml test_state_3.ssz 
0xa7c045ff3a2087d0c9b426c95ddda61f52c5b4c05d33e7db90faff9e8f7a6a31
```
Matches https://github.com/ethereum/eth2.0-spec-tests/tree/v1.0.0-rc.0/tests/mainnet/phase0/ssz_static/BeaconState/ssz_random/case_3

**protolambda** 14:34
<@!654267572107083777> Let me know if you have more testing questions, happy to help 🙂


### 2020-10-26

**nishant0** 14:24
So i was looking through the test vectors here and one of the new test cases uses a 
https://media.githubusercontent.com/media/ethereum/eth2.0-spec-tests/v1.0-rc-0/tests/general/phase0/bls/fast_aggregate_verify/small/fast_aggregate_verify_infinity_pubkey/data.yaml
`messages` field, when every other test case uses a `message` field. 

This has already been raised and fixed here:
https://github.com/ethereum/eth2.0-specs/pull/2099

But the generated test cases haven't been updated, I can work around it for now, but would be easier to have them fixed soon too.

**djrtwo** 14:25
I have a few more test vectors under review. I can cut an rc-1 with fixed vectors by tomorrow

**nishant0** 14:26
perfect, that sounds great 👍

**prestonvanloon** 20:43
are spec tests compliant with BLSv4? I tried to update blst to blsv4 and spec tests failing. Not sure if the issue is in blst or spec tests.

**terencechain** 21:37
Did you use v1.0.0-rc.0 spec tests? (See: https://github.com/prysmaticlabs/prysm/pull/7469/files#diff-5493ff8e9397811510e780de47c57abb70137f1afe85d1519130dc3679d60ce5R222)

**terencechain** 21:38
I don't see it's updated in this PR (https://github.com/prysmaticlabs/prysm/pull/7644)

**nishant0** 23:34
<@399309815517544451> there are some changes we need to do


### 2020-10-27

**prestonvanloon** 00:53
Nah I did it all wrong lol. Nishant was already doing it so I just closed my PR

**arnetheduck** 16:55
has anyone studied whether the attestations that get put into blocks actually are useful / make sense? ie every block right now has 128 attestations basically which slows down block processing and thus the network in general, but is it the case that all of those attestations cause some profit?

**djrtwo** 16:56
there are certainly entirely redundant attestations in there

**djrtwo** 16:56
I've checked just through manual inspection and regularly find strict subsets of other attestations in the same block

**djrtwo** 16:56
but haven't do an analysis

**arnetheduck** 16:57
well, they could still be profitable

**djrtwo** 16:57
> slows down block processing and thus the network in general
That said, if 128 can't be handled efficiently (I'm pretty sure it can be), then that would be grounds for tuning constants

**arnetheduck** 16:57
well, it's 128 validations + 128*N public key aggregations

**djrtwo** 16:57
_strict subsets_

meaning one attestation has validators [1, 2, 3, 4, 5] for vote A and another has validators [2, 3] also for vote A

**djrtwo** 16:58
that second attestation would not be profitable in the same block

**arnetheduck** 16:58
right, missed s trict

**djrtwo** 16:58
if you included the second attestaion in block N and the 1st in block N+1 then it would be profitable

**djrtwo** 16:59
> well, it's 128 validations + 128*N public key aggregations
yes, understood, so it will take longer, but if these large blocks "slow down the network" then we have a deeper problem with configuration choices

**arnetheduck** 16:59
sure - it's more that it eats into the security margin that we have, but there's no _direct_ economic incentive to not includde them

**djrtwo** 17:00
self preservation 🙂

**djrtwo** 17:00
but agreed, if it were computationally hard to figure out a good packing, then it might be rational to just pack whatever and full

**arnetheduck** 17:01
not sure if it can be turned into an attack as well - I mean, it's actually interesting to see what the maximum number of operations is per block and then benchmark the libraries against that


### 2020-10-30

**barnabemonnot** 07:31
<@!449019668296892420> did a bit of research on the aggregates, including counting how many subsets are there, some results here: https://ethereum.github.io/rig/medalla-data-challenge/notebooks/explore.html#aggregate-attestations

**barnabemonnot** 07:33
counting redundant aggregates (which include attesting bits which were all previously included) is a bit tricky, but i am also counting "myopic redundant" aggregates, which are aggregates that were previously included (same attributes, same bits)

**arnetheduck** 10:35
nice! let me dig into it - and indeed - this is basically the bug / missing feature in clients, that it's somewhat tricky to maintain a data structure over which attestations are redundant because they've already been included in earlier block - a second bug of course is including redundant attestations within a single block when producing it - this should never happen and doesn't really require any difficult code

**barnabemonnot** 12:10
Rooting out subset aggregates only needs info local to the block being produced, I think this is doable. Rooting out myopic redundant aggregations could be done by keeping the hash of each aggregate seen in the last 32 blocks, and looking up whether the aggregates that are going to be included in the new block match any of those hash. The harder one is redundant non-myopic aggregates, which are the sum of multiple past aggregates. No easy way to sieve these out apart from a big lookup table i guess

**jgm** 12:15
Not sure it would be huge.  A map of `attestation_data_root => bitlist` should be sufficient, where as each attestation is processed it sets the bits that aren't already set.  Then you'd just need to discard it after 32 blocks, so a rolling array of these maps.

**ajsutton** 20:08
Meredith implemented that for Teku recently. So in theory teku should only include attestations that add at least one new validator but I’m still not sure we haven’t missed a corner case in all the tracking required (eg when a block is reorged off the chain, the attestations in it should become eligible again but you don’t have enough data to know which validators were only in that attestation and which were kn others as well)

**potuz** 23:10
I didn't understand the sentence
```
 We have 23.82 times more individual attestations than aggregates, meaning that if we were not aggregating, we would have 23.82 as much data on-chain.
```


### 2020-10-31

**barnabemonnot** 01:41
sorry if it was unclear. by individual attestations i mean unique votes by individual validators (sometimes a vote is included several times, across several aggregates, in this case it is only counted once). i compare that number to the number of aggregates included in blocks. it tells me how much we save by using the aggregation mechanism versus including each vote individually, since aggregating 100 votes into one aggregate is 1/100th of the space needed to save the same 100 votes individually

**arnetheduck** 09:13
<@!340345049063882753> do you have a link to the PR? I'd love to take a look

**potuz** 09:43
What I didn't understand are the numbers. If you have 23.82 individual attestations and one aggregate with 100 attestations, then you'll need approx 5 times the size to store the same data without the aggregate.

**ajsutton** 10:14
<@449019668296892420> I think it’s https://github.com/ConsenSys/teku/pull/2969 but <@680421298249531451> would know the details far better than me.

**barnabemonnot** 10:22
> What I didn't understand are the numbers. If you have 23.82 individual attestations and one aggregate with 100 attestations, then you'll need approx 5 times the size to store the same data without the aggregate.
<@755590043632140352>  sure, if you have let’s say 23.82 (let’s say 24 to round it) aggregates of size 1 included on chain and one aggregate of size 100, assuming all 124 votes contained in these 25 aggregates are unique, then the savings ratio would be 124 / 25 ~ 5. In the data I present there are ~350M unique votes contained in ~14M aggregates on chain, hence the 23x ratio.

**barnabemonnot** 10:23
By the way, not saying that’s the only metric worth looking at (in fact i present a few more), but it’s perhaps a good indicator of how valuable the aggregation process is. It’s quite fundamental to allow for the large number of validators that eth2 expects


### 2020-11-01

**arnetheduck** 08:13
<@!340345049063882753> <@!680421298249531451>  ah thanks - I'm particularily interested in the strategy for managing reorgs - basically, the set of already-included attestations will change for each branch

**arnetheduck** 08:16
it looks like the description of the PR acknowledges the problem  as well 🙂


### 2020-11-02

**sproul** 00:29
> nice! let me dig into it - and indeed - this is basically the bug / missing feature in clients, that it's somewhat tricky to maintain a data structure over which attestations are redundant because they've already been included in earlier block - a second bug of course is including redundant attestations within a single block when producing it - this should never happen and doesn't really require any difficult code
<@!449019668296892420><@!340345049063882753>  I'm a bit late to weigh in here.. but Lighthouse's approach is to use the state's `current_epoch_attestations` and `previous_epoch_attestations` vectors to work out which validators have already attested, and eliminate them from consideration when packing attestations into blocks. The `state` is already available, and neatly takes care of re-orgs. Over the set of attestations with >0 new validators, we then run an approximation algorithm for the maximum coverage problem (I think all clients do this). As far as I can tell this seems to be good at not including junk on chain, and I regularly see my validators proposing blocks that aren't full, see e.g. https://beaconcha.in/blocks?q=I%20stay%20noided I'd love someone to confirm my hunch though

The relevant bit of code in Lighthouse is here: https://github.com/sigp/lighthouse/blob/304793a6ab1c8790b7df0633dd4028dd05cbe6b9/beacon_node/operation_pool/src/attestation.rs#L85-L115 In theory it could be a bit slow because we repeatedly iterate over all ~4K attestations for an epoch, but so far I don't think it's proved to be a bottleneck, so we haven't bothered caching that lookup.

**ajsutton** 00:37
That's a good idea.  There's still some challenges about knowing when you can drop attestations from the pool (because the block the attestation was included in might be re-orged back off the canonical chain).  But that could potentially be solved by a similar mechanism (with a bit of careful management to ensure the effort of pruning is actually worth it).

**sproul** 00:42
Yeah, we had issues with our initial pruning approach (prune on finality 💀 ), but have now switched to pruning anything older than 2 epochs (according to the wall-clock slot)

**sproul** 00:42
It means there are a few more attestations hanging around in the pool, but they get filtered by the validity + non-zero checks before hitting the expensive optimisation algorithm

**arnetheduck** 07:37
yep same here, we prune on wall clock since anything older can't be included anyway

**arnetheduck** 07:38
thanks for the link <@!602753420033785856>!

**ajsutton** 07:41
We do prune on wall clock, but also on when we see the attestation in a block. Sounds like we should just give up and prune only on wall clock and simplify things.

**arnetheduck** 10:59
one thing to consider here is that the number of committees per slot has grown, meaning that some of the attestations-per-block growth is legit even if it were a perfect network - this might also be part of why the network has be become harder to process

**arnetheduck** 12:49
watching the ejections fly by on my nimbus node.. oh my, so many 😉

**benjaminion** 13:51
Flying by at the rate of 4 every 6.4 minutes? If live validators remains at 32k, we will need to eject another 25k validators to get finality back (modulo vote weight reductions for remaining non-live validators). At 900 ejections per day that's another four weeks of non-finality to go...

**benjaminion** 14:13
I suspect the vote weight reductions will get us there first. Inactive validators look to be losing around 1 Eth per day at the moment, and this amount is only going to increase, so most of them will be driven to zero balance long before they can get through the exit queues.

**jgm** 14:19
Yeah, the "exiting but still bleeding" validators will definitely be the big factor.


### 2020-11-03

**jgm** 17:00
Question on indexed attestations: some spec tests have an empty list for `attesting_indices` (_e.g._ `tests/mainnet/phase0/ssz_static/IndexedAttestation/ssz_random/case_2`) but the spec states that such attestations are invalid.  Is one or the other incorrect, or am I missing something?

**protolambda** 17:01
Encoding still exists

**jgm** 17:02
Okay, but what's the point of having an encoding for an invalid item in the spec tests?

**protolambda** 17:03
Well, the encoding is generic. There can be other lists and bitfields that are empty

**jgm** 17:06
My problem is that I'm running against the spec tests doing decoding of the YAML and then comparing SSZ encoding and hash tree root, but my code also checks the data against spec, so it's throwing an error early saying that the indexed attestation isn't valid.  This is a bit of a pain.

Would it be possible to add some metadata somewhere in the spec test directory that states that the object is invalid under spec, so that I can pick this up and pass over the relevant tests?

**protolambda** 17:10
The indexed attestation empty-contents check should exist at consensus layer.

**protolambda** 17:12
The object may be encoded like that in other contexts outside of the spec. E.g. as initial step when aggregating in some custom eth2 validator. It's really only the transition which actively rejects empty lists there

**jgm** 18:43
> The object may be encoded like that in other contexts outside of the spec. E.g. as initial step when aggregating in some custom eth2 validator.
<@!203220829473996800> wouldn't that just use `Attestation`?

Anyway, would it be possible to add a flag for non-spec items?  If not I'll add it to my side, but that would be a lot more ragile.

**protolambda** 18:56
I really don't think it belongs in the encoding layer. Every encoding should work the same, based on typing. The transition function (and related gossipsub verification functions) then take care of the other non-standard conditions


### 2020-11-05

**nishant0** 12:30
So I came across an interesting edge case while running a node for mainnet, we requested a lot more data from our eth1 node. Main reason is because we use the spec's block time for our calculations, while the actual block time in mainnet is actually 1 second less. 
https://etherscan.io/chart/blocktime
The last time it was 14 seconds was nearly 2 years ago, does anyone have any opposition to changing this down to 13 seconds in the spec ?

EDIT:
Nvm , it completely flew past my head that the release candidate has already been merged. We can just handle this internally.


### 2020-11-09

**arnetheduck** 11:25
has anyone looked into stats on proposer frequency? anecdotally, the validators I run vary quite a bit in how many times they've been asked to propose blocks (deposited roughly together)


### 2020-11-10

**nishant0** 07:16
is their effective balance also roughly the same ?

**arnetheduck** 15:35
roughly, yeah - take these two dev nodes I have: https://medalla.beaconcha.in/validator/9033#blocks vs https://medalla.beaconcha.in/validator/9038#overview - 9038 has been asked to propose 2x as many times

**sproul** 20:19
<@!449019668296892420> here's a histogram for my validators
[attachment: proposals1.png]

**sproul** 20:19
[attachment: proposals2.png]

**sproul** 20:21
a 2x difference in number of proposals occurs for me too, but the two points are at the extremes of the distribution

**sproul** 20:21
(this is 32 validators, from genesis)

**ralexstokes** 20:21
would be interesting to see for all validators so far

**sproul** 20:22
yeah, I wouldn't do it by hand in excel though 😛

**toadime** 23:24
> <@!449019668296892420> here's a histogram for my validators
<@602753420033785856> that looks roughly ok just eyeballing it, if validators being selected is a Poisson distribution (i.e. each selection is random and independent)


### 2020-11-12

**fruitmix** 04:01
Why is `GENESIS_DELAY` 7 days? Is it for security or to prepare for something?

**protolambda** 04:06
So far we had minutes-hours for small test nets, then 1 day genesis delay for public nets, then tried 4, and it really just turned out more time is better. The genesis state will be set for those days, and everyone can make sure their node is up and running, and double check if everything is ok before actual genesis.

**fruitmix** 04:10
makes sense. Thank you!


### 2020-11-16

**charlesb_** 09:12
Maybe it has already been asked, but if we don't achieve the 524,288 ETH goal by December, will nodes just wait indefinitely until the launch threshold is met?

**ryg9705** 09:13
<@221194836894547978> Yes

**charlesb_** 09:14
K, thanks <@!134118181710200833>

**djrtwo** 14:21
The configuration to genesis is client side, so these parameters could be changed (e.g. lower threshold) in the event that the deposits are not hit and the depositing slows rather than accelerates.
But for the time being, we are just watching


### 2020-11-24

**donschoe** 07:44
Good morning. Could someone clarify: Do we need 524288 Ether or 16384 validators for genesis? Or both? Asking because I see enough Ether but only 15k deposits.

**ajsutton** 07:46
16384 validators.  We've currently activated at least 115% of that (18844 validators) if you follow MainNet chain head but only 88% of it if you respect the 2048 block follow distance.

**donschoe** 07:47
Aha ok! 👌


### 2020-11-25

**adiasg** 08:26
Are any of the clients using the `minimal` style of slashing DB for slashing protection? `minimal` meaning only storing the latest attestation & block that was signed, as defined here: https://eips.ethereum.org/EIPS/eip-3076#rationale
> Whilst the format outlined in this specification is most similar to the old complete, clients who wish to follow a simpler slashing protection strategy (i.e. the old minimal), can do so by simply inserting a “fake” signed_attestation (with the correct source_epoch and target_epoch numbers), and a “fake” signed_block (with the correct slot number).

**ajsutton** 08:28
Yes. Teku doesn’t record each individual attestation and block signed to keep the slashing protection as simple as possible. So it can only produce the minimal format.

**adiasg** 08:29
Have some questions, DMing you on TG

**jgm** 08:38
Vouch also uses the minimal style


### 2020-11-30

**chaserxy** 04:42
sorry if this is basics, but what determines the list of block proposers for the genesis epoch's slots?

**arnetheduck** 13:18
they are determined by the randomness in the genesis state - we always know the proposers one  epoch ahead, the genesis epoch is no different

**arnetheduck** 13:19
https://beaconcha.in/blocks lists them, actually

**paulhauner** 13:20
The initial entropy for the first two epochs of block proposers and attesters is provided by an eth1 block hash.

**chaserxy** 16:26
<@!449019668296892420>, I see, thanks.

**chaserxy** 16:28
<@!361447803194441738> isn't it only one epoch that we already know?

**ajsutton** 19:59
Yeah one epoch for block proposers, two epochs for attestation duties.


### 2020-12-01

**chaserxy** 23:15
is beaconcha.in's liveness chart correct? (https://beaconcha.in/charts/network_liveness) as far as I understand Gasper, whenever a boundary slot is missed, that epoch will have a liveness of 3 epochs, and the following epoch also. in the epoch after it can go back to 2 if it's only that one initial boundary slot missed.

(this doesn't apply to epochs close to the genesis because slot 0 is by definition proposed and finalized instantly, so even though epoch 1's and epoch 2's boundary slots were missed, it only introduces +1 epoch liveness at epoch 3. epoch 3's boundary justifies epoch 2, and epoch 4's finalizes epoch 2, so by epoch 4 we're back to a lag of 2 epochs (4 - 2 = 2).)

but there's also a missed boundary slot in epoch 5:
https://beaconcha.in/epoch/5
 which should increase that epoch's liveness to 3 epochs (last finalized epoch is epoch 2, 5 - 2 = 3). epoch 6 has a boundary block, which finalizes epoch 3, again leading to a liveness of 6 - 3 = 3 epochs.
[attachment: unknown.png]

**ajsutton** 23:17
Finalization happens at epoch transition with or without a block (assuming enough attestations were received in earlier blocks).

**ajsutton** 23:17
Though I may be misunderstanding exactly what this metric is trying to report on.

**chaserxy** 23:25
so far I thought their "liveness" means the distance between the current epoch and the last epoch with a finalized checkpoint. but now I'm less sure.

**ajsutton** 23:27
Missed blocks wouldn't affect that metric then and I'd say that's exactly what it's reporting and getting it right.


### 2020-12-02

**chaserxy** 00:01
then I must be wrong assuming that only blocks in the first slot of an epoch can be checkpoints. this was my impression from the Gasper paper, but I'll re-read it.

**potuz** 00:24
checkpoints are an epoch and root, the root is the root of the state at the transition, this is independent of having or not a block

**ajsutton** 00:27
The root is the root of the last block, not the state.  the only place the eth2 spec uses a state root is putting it in the block. Otherwise everything is just slot + blockRoot which is enough to identify a state precisely.

**potuz** 00:27
it's processed by `get_block_root`

**potuz** 00:27
which returns the root of the last block at

**potuz** 00:28
I guess ultimately it is `return state.block_roots[slot % SLOTS_PER_HISTORICAL_ROOT]` that line

**chaserxy** 00:29
I see, thank you! then how to describe the 3-epoch lag at epoch 3 on the chart? what caused that?

**ajsutton** 00:31
You can't finalize anything until the end of epoch 3.  Epochs 0 and 1 are a bit weird, so you can first justify things at the end of epoch 2 and you have to justify before you finalize, so in perfect network conditions you finalize epoch 2 as you transition from epoch 3 to 4.

**chaserxy** 00:39
eureka. then it all checks out. thanks Adrian! and may I ask what's the reason epoch 0 and 1 can't be justified?

**ajsutton** 00:43
Lots of the state transition calculations refer back two epochs so rather than special casing them all, we just don't run the full epoch transition for the first couple of epochs.  Basically, the system is just booting up for those two epochs. 🙂


### 2020-12-03

**alon.ssv.network** 12:02
I've pushed a PR to Prysm's validator, it's available via its RPC

**jgm** 12:47
Surely fetching via RPC flies in the face of the first recomendation at https://eips.ethereum.org/EIPS/eip-3076#general-recommendations


### 2020-12-07

**alon.ssv.network** 14:43
https://alonmuroch-65570.medium.com/minimal-slashing-protection-45e679af235a


### 2020-12-12

**howd2333** 17:15
EIP-1559 implementation pull request created.

https://github.com/ethereum/go-ethereum/pull/21971

**trent_vanepps** 17:26
<@748641831331561532> I don’t think this PR needs to be shared in every channel 😅

**howd2333** 17:27
Just whistled...on weekend


### 2021-01-14

**jgm** 11:45
An article on tracking net issuance on Ethereum 2: https://www.attestant.io/posts/exploring-net-issuance/

On my list to build out an API endpoint that provides this information, which would be handy for anyone that wants to talk about total supply of Ether.

**ralexstokes** 15:20
nice article! an API to quickly get this information would be great

**ralexstokes** 15:21
i was a bit confused when i saw "issuance rate" being so high as in my experience the common usage for that term refers to the overall supply increase in the currency (usually per annum terms)

**ralexstokes** 15:22
possibly consider something like "realized issuance" if this terminology ends up user-facing so we don't have the confusion we are double the eth supply every year 😆


### 2021-01-21

**jgm** 10:52
Another article related to the beacon chain, this time charting inactive Ether: https://www.attestant.io/posts/charting-inactive-ether/

**potuz** 11:18
<@144468805697929216>, in the article you cite 
```
Given that the participation for the beacon chain is, as of time of writing, above 99% this source is not considered significant enough to include in this analysis at the present time...
```
However numbers say otherwise, the numbers you computed for Dec 15 indicate 6500 ETH inactive, at that time, the contract address had `1,482,401 ETH` locked, so even if you consider that half of it was active it still means that the validators that aren't correctly voting account for a much larger chunk of inactive ether than the excess and the exited unwithdrawn ether. By orders of magnitude.

**jgm** 11:24
Two things about that.  Firstly, the numbers are quite variable in terms of which validators are inactive; it isn't always the same number (there are a few that are, but a lot are on-again-off-again).  Second, the point of the article was to bring across the Ether that could be repurposed to be active, so Ether that isn't-currently-active-but-may-be-next-epoch isn't a useful part of the calculation.

I will take another look at the amount of Ether that is sitting in this category, however, and see what it looks like as a percentage.

**potuz** 11:25
yes I took that article as a point towards transfers, and that's why I'm replying indeed

**potuz** 11:31
With time however there is a nice interplay in the amount of inacive ether because of earnings as a fraction of the total active earnings. As the number of validators entering is capped, the fraction entering daily goes like 1/n while the excess grows like 1/\sqrt{n} so eventually is does become relevant

**jgm** 11:33
Inactive Ether is one of those things that can be a huge issue or no problem at all, depending on how you look at it.  Either way it will go away at some point "soon", so perhaps extrapolating it out to 2 years to give some sort of upper bound on it may make sense, as that would show the impact of being able to activate it sooner.  A job for another time, though (I'm approaching the stage where I *really* need to build out some sort of Ethereum 2-aware reporting pipeline for all this data, but just don't have the time now)


### 2021-03-29

**timbeiko** 20:49
I have two "dumb" beacon chain questions. Hopefully this is the right place to ask them 😅 
1. In every slot, what exactly do validators vote on? 
2. On beaconcha.in, there is the concept of "blocks" which seems absent from the spec. Are they just using "block" as a synonym for a slot within an epoch (cc: <@!97774605351010304>)?

**butta** 20:50
https://kb.beaconcha.in/glossary

**butta** 20:50
all you need :p

**timbeiko** 20:52
So, the glossary says "Each slot may or may not have a block in it.", but then the spec shows this:
> class BeaconBlock(Container):
>     slot: Slot
>     proposer_index: ValidatorIndex
>     parent_root: Root
>     state_root: Root
>     body: BeaconBlockBody

Does this mean that each slot maps to a specific BeaconBlock (which includes extra data aside from the body), and that the body may be empty (as per the glossary)?

**jgm** 20:53
Each block has a slot, but not every slot has a block.

**timbeiko** 20:55
So slots are periods of 12 seconds, which may or may not contain a block, and if a block is included in that slot, then it must have a `body`, correct?

**jgm** 20:55
Yes

**timbeiko** 20:55
Perfect, this is helpful

**timbeiko** 20:55
and the case where a slot has no block is because the block proposer was offline/didn't propose one, right?

**jgm** 20:55
Yep

**timbeiko** 20:55
Got it. Thank you!

**jgm** 20:56
(or it was proposed late, and it wasn't included in the chain)

**timbeiko** 20:56
And, AIUI, there's no ommer mechanism in the beacon chain to partially reward those "late blocks", correct?

**protolambda** 20:57
no ommer/uncle mechanism indeed

**jgm** 20:57
No, because there is 0 probability of there being more than 1 block in a given slot.

**timbeiko** 20:58
Thanks 😄 Finally making my way through Vitalik and Ben's annotated specs, so I'll likely have more questions over the next few days. Is this the right channel to post them? Don't want to spam it, but it seemed fairly inactive.

**protolambda** 20:58
yes, in case of a short forking distance (same epoch), the same validator will be assigned the proposer role for that slot, and it would be slashable to produce multiple blocks for that same slot.

**jgm** 20:59
Think this is as good as anywhere.  <#598292067260825641> is more active but that's probably due to it being in the general category.  Either would work, I'm sure.

**butta** 21:01
Yes, we use blocks instead of slots, because a missing block is a missing-block, so still a "block"

**protolambda** 21:07
>  In every slot, what exactly do validators vote on? 
To answer the rest of your question: They vote on the head of the chain, as well as some special checkpoints (source and target) for FFG purposes. Every active validator participates in an epoch (32 slots), and shuffled into one of the committees. At full capacity, there would be 64 of them each slot, to be used for shards later. Attestations cannot be included in a block until the slot after they happen, but may take up to 2 epochs to be included on-chain.

**timbeiko** 21:16
Thanks <@!203220829473996800>. One clarification: is the "head of the chain" the most recent slot, block, or epoch a validator has seen?

**pietjepuk** 21:22
block

**pietjepuk** 21:23
I _think_ there's going to be some changes to the fork-choice rule that allows "voting" for empty slots, but not quite sure how that works yet

**ajsutton** 21:27
That change has been deferred, possibly abandoned.  It had a bunch of unfortunate effects - both in terms of being difficult for implementations to do without using a lot of memory when there is a long period of non-finality and some more fundamental issues with synchronicity requirements (I think - I can't recall the exact details).

**ajsutton** 21:28
I think there's still a general desire to fix the issue with a late block causing attesters to be penalised for getting the head wrong but it doesn't look like it can be that as the fix.


### 2021-03-30

**potuz** 00:30
In the last implementer's call it was mentioned that a better approach to the balancing attack was already being explored and that it wouldn't need a hard fork. Also in the closed PR this was hinted. I know that not necessarily a fix for this attach needs to include a fix for the late-block problem. But since this was mentioned in the first public release of this issue, I still have my hopes up that Aditya's research is along these lines.

**ajsutton** 00:31
Yes research is on going, though this is the second fix we've wound up abandoning I think...
And it won't require a hard fork because fork choice is not actually part of consensus so the upgrade doesn't have to happen in sync as long as in most cases nodes will select the same chain and that they'll eventually coalesce if they do pick different heads at some point.

**dkdkdkdkdkdk** 08:15
from https://github.com/ethereum/eth2.0-specs/blob/dev/specs/phase0/validator.md#attestation-data
> A validator should create and broadcast the attestation to the associated attestation subnet when either (a) the validator has received a valid block from the expected block proposer for the assigned slot or (b) one-third of the slot has transpired (SECONDS_PER_SLOT / 3 seconds after the start of slot) -- whichever comes first.
(b) sounds like it's voting for an empty slot?

**nishant0** 08:28
It would be voting for the previous head here

**nishant0** 08:28
not an empty slot

**sky.cactus** 12:37
If you are late for your slot, will your block eventually fill in as something akin to an uncle (with reduced rewards)?  Or if you miss then your slot is permanently empty?

**m.kalinin** 12:38
it's permanently empty on the fork you were supposed to propose a block


### 2021-03-31

**timbeiko** 21:24
Other Eth2 question: can you be ejected by simply being inactive? Is the only way for that to happen for your validator to be inactive until its balance is <16ETH? If so, roughly how long would that take (I understand this can vary, but I wonder if it's hours/days/weeks)?

**protolambda** 21:27
Yes it can be ejected due to inactivity. Inactivity results in leaking balance (small penalties, about as much as you would have earned if you were online). It depends on the performance of the rest of the network as well. If the network stops finalizing, penalties increase to leak out the bad validators more quickly. When the network performs well like it does now, I'm not sure about the exact numbers, but leaking to 16 ETH should take a long time (at least a month, probably much longer).

**timbeiko** 21:28
Ok got it 👍

**timbeiko** 21:30
Other question about slashed validators: AIUI, when you get slashed, you are still expected to perform your duties until you exit. Does that include block generation? Also, if you do something bad while waiting to exit (which until the merge is still many months), I assume you get slashed again, right? And in the very worst case you could get a validator down to 0 ETH, correct?

**protolambda** 21:34
Slashed just means completely out of the game. Your task/assignment is not immediately replaced by someone else, since the shuffling needs to be stable. But next epoch there won't be a task. And even if still assigned within the same epoch for a block proposal, blocks of slashed proposers are ignored (iirc).

**protolambda** 21:37
Slashing penalties happen in two steps: an initial penalty when you get marked as "slashed", and at a later stage in the future, you get the rest of your slashing. The idea here is that there's a buffer of time that tracks contextual slashings. Whenever you are half-way through that buffer, the remainder of your slashing is calculated based on how many other slashings are in the buffer (i.e. 50% of the buffer period happened before yours, and 50% after yours). The more others get slashed, the higher your slashing will be. Be different and you reduce risk!

**protolambda** 21:38
You can get slashed to 0, but it would require a huge amount of contextual slashing events to get that far.

**dkdkdkdkdkdk** 21:38
you can exit now - you just can't withdraw

**djrtwo** 21:39
Leaking during finality is very slow

**protolambda** 21:39
Yes, note there's a difference between exits and withdrawals

**djrtwo** 21:40
Roughly the same % you could have made in a year

**djrtwo** 21:40
So call it 10% or ~3 eth per year

**djrtwo** 21:40
So it would take years to leak to 16 eth while chain is finalizing

**timbeiko** 21:47
Ah, that helps!

**dkdkdkdkdkdk** 22:09
if I understand correctly, inactive validators get their balances decreased by get_base_reward 3 times per epoch?

**protolambda** 22:12
There are 4 base rewards per epoch. 3 for FFG related things, 1 for attestation inclusion delay (and partially for proposer work). Being inactive would mean losing them all (= not getting the reward, but also getting penalized as much)

**dkdkdkdkdkdk** 22:14
get_inclusion_delay_deltas doesn't penalise inactive validators though

**ajsutton** 22:14
You only get penalised for 3 of them - inclusion distance goes to 0 but doesn't ever apply a penalty.

**ajsutton** 22:15
So you can earn 3 full base rewards and 7/8ths of a base reward for inclusion distance (1/8th goes to the block producer that included the attestation) and you can be penalised up to 3 base rewards.

**protolambda** 22:16
There's the leak edge case for losing another base reward. But yea, 3 for regular inactivity

**dkdkdkdkdkdk** 22:22
then it would take at least 10 years to go from 32 to 16 ETH if my calculations are correct

**dkdkdkdkdkdk** 22:29
by the way, where can I read about the theory behind the 4 base rewards?

**protolambda** 23:23
There is a design rationale linked in the eth2 specs readme, it's older, but goes into detail about base rewards: https://notes.ethereum.org/@vbuterin/rkhCgQteN?type=view#Base-rewards


### 2021-05-07

**trent_vanepps** 20:14
https://ethresear.ch/t/active-validator-cap-to-improve-downtime-management/9422?u=xofee


### 2021-05-11

**nishant0** 00:58
Had a question on the modified `Process_Attestations` in Altair. 
https://github.com/ethereum/eth2.0-specs/blob/dev/specs/altair/beacon-chain.md#modified-process_attestation
```py
    if is_matching_source and state.slot <= data.slot + integer_squareroot(SLOTS_PER_EPOCH):
        participation_flag_indices.append(TIMELY_SOURCE_FLAG_INDEX)
```
With `SLOTS_PER_EPOCH` being 32 , `integer_squareroot(SLOTS_PER_EPOCH)` being 5, this gives a much shorter timeframe to get attestations with a matching source included. I understand that 5 was chosen so as to incentivize quicker packing in of attestations. But I wonder if it introduces a disincentive here too with the shorter bound here. In the event there is any chain instability all attestations with a different target will be thrown away if they cant make into the provided timeframe of 5 slots.

**potuz** 01:02
Why will they be thrown away? you can have `TIMELY_TARGET_FLAG_INDEX` and not `TIMELY_SOURCE_FLAG_INDEX` as they are now independent

**nishant0** 01:03
yeah but they have a different target

**nishant0** 01:03
so its not counted

**potuz** 01:04
oh so you mean an attestation that is matching source, not target and is past the 5 blocks

**nishant0** 01:04
correct

**potuz** 01:05
yeah, that's thrown away. I have asked before several times in the eth2 channel why this was chosen this way instead of the opposite (put stronger conditions on the target instead of source) and never got an answer

**potuz** 01:05
The only explanation I could think was "to not give source for free"

**nishant0** 01:05
Ah k, do you have a link to the convo ? Might be helpful for me to understand

**potuz** 01:07
what do you mean by combo? just my asking for this? if it's that, then I think this was the last time I asked
https://discord.com/channels/595666850260713488/598292067260825641/825329189708234814

**nishant0** 01:08
yeap, correct that is enough

**nishant0** 01:11
I guess that makes sense, although it introduces a disincentive here. You could potentially have a fork, and have all these validators basically penalised

**potuz** 01:15
another thing that makes your point a bit more worrisome is that this is coming in Altair, and forks (if any) will be expected presumably when we test largely for the merge. Which will come later. So presumably if this really becomes an issue, it would have to be rolled back.

**nishant0** 01:22
Yeah it could end up exacerbating a bad situation. Also puts validators attesting at epoch transitions at a bigger risk. Now instead of losing the target reward, you lose everything and end up being penalised.

**nishant0** 05:18
Opened an issue in the specs repo, 
https://github.com/ethereum/eth2.0-specs/issues/2403
it is probably better to track this there


### 2021-05-17

**obi0837** 11:25
Are validators and stakers are different things in Eth 2.0 ?
[attachment: unknown.png]

**protolambda** 11:28
validator = protocol unit, for a signing key backed by 32 ETH of stake
staker = entity running 1 or more validators. Similar to a miner that runs one or more GPUs

**obi0837** 11:30
Oh I see

**obi0837** 11:30
So Unless you have 32 eth staked you cannot be a validator but you can be a staker

**obi0837** 11:30
right ?

**protolambda** 11:33
There's a lot of nuance to that with SSV (multiple entitites running a share of a validator key, to come on consensus on the actions of a shared validator, before publishing them)

**protolambda** 11:34
Fyi, this is more of a question for the /r/ethstaker crowd on reddit, you can find them on discord too. This channel is focused purely on consensus.


### 2021-05-28

**Deleted User** 20:22
what happens to someone who havent updated in time for the beacon chain hardfork? will they be losing money?

**Deleted User** 20:37
whats the name of the hardfork again.

**protolambda** 20:38
Validators who don't update their node will stay attesting and producing blocks, but spin off in their own fork. Assuming they are a minority and stay in consensus with other non-updated validators, you get two chains:
- The legacy chain, which will not perform well with just a minority of validators online, and an inactivity-leak kicks in, causing the online validators to not earn the common rewards, and all updated validators will appear as inactive and get penalized at an accelerated rate. It will leak out all offline validators (a lot!), and eventually stabilize. When it manages to leak out that many validators, it can technically finalize again, and continue to exist. But if we're talking about a 5% fork, it will likely be very chaotic on this chain.
- The upgraded chain, where all updated validators will operate like normal. The inactive minority will appear as inactive, but if there are not many, the chain will keep finalizing, and the accelerated inactivity leak will likely not kick in. The non-updated validators will get penalized just as if they were offline. The non-updated validators can safely update, and then their node will reorganize to join the canonical chain.

**protolambda** 20:39
Altair

**Deleted User** 20:39
tyvm.

**Deleted User** 20:40
Will the stakers signal readyness before it locks in or will it just be a specific date no matter what?

**Deleted User** 20:49
Makes it easier to research the HF when u got the name. Might i suggest pinning it or something 🙂 Have a nice day.

**protolambda** 20:56
<@456226577798135808> you can find the specs here, with all planned upgrades in the main landing doc: https://github.com/ethereum/eth2.0-specs

**Deleted User** 20:58
Thank you that site is super informative

**protolambda** 20:58
Not sure about fork-readiness signaling yet. Maybe we'll ask validators to signal readiness via the graffiti in blocks, but I expect we'll do bigger public testnets, hardfork existing testnets, and communicate a lot with community, before we actually do the mainnet fork.


### 2021-06-02

**curiousapple** 02:52
Hi Guys,
Abhishek this side
Have one doubt

What is the reason of limiting stake of validator to 32 ETH ?

No more No less

**potuz** 09:17
No more: a very large staking capital in one validator could take control of a committee.
No less: a very small staking capital would make it cheaper to attack the network.

**albusdompeldorius** 09:22
> No less: a very small staking capital would make it cheaper to attack the network.

How so? Wouldn't you still need 51%, 67% or whatever of the total staked amount to attack the network?

**albusdompeldorius** 09:25
IIUIC, the reason not to lower it has to do with limiting the work needed for signature aggregation.

**potuz** 10:10
Yeah by attack I meant the cost of verification. Probably bad choice of words. The original rationale for those numbers I think comes from
https://medium.com/@VitalikButerin/parametrizing-casper-the-decentralization-finality-time-overhead-tradeoff-3f2011672735

**m.kalinin** 10:14
There is also an elaboration in the Serenity design rationale doc, https://notes.ethereum.org/@vbuterin/rkhCgQteN?type=view#Why-32-ETH-validator-sizes, which refers to the post mentioned above

**curiousapple** 12:42
Thanks Guys 
Will go through docs :thumbsup:

**curiousapple** 12:59
How does it solve multiple identities ?

Like if I stake 320
Or I stake 32 with 10 diff accounts

**protolambda** 13:01
Above 32 eth, stake is not effective. The balance is there, but it doesn't count towards voting. So you have to split it between validators to increase effect on the network, and earn rewards with it.

**potuz** 13:02
If you have many validators and they happen to be included in the same committee you may take control

**potuz** 13:02
But if you only have one, then every time you are in control of the committee

**protolambda** 13:04
right, the protocol requires stake to be divided into multiple validators, to make the random shuffling of validators between committees more effective

**curiousapple** 13:07
okay got it thanks


### 2021-06-03

**ghosts_in_the_code** 10:47
Thoughts on reducing staking rewards? 5M ETH staked is enough ... anything more is going to come through pools not individuals which is bad for security / regulatory capture

**pietjepuk** 14:06
As far as I know, the goal is still to aim for 8.3 million ETH to have enough validators for 64 shards. See https://github.com/ethereum/annotated-spec/blob/master/phase0/beacon-chain.md

**ghosts_in_the_code** 15:08
Awesome. After that reduce staking rewards?

**pietjepuk** 15:14
If the number of validators increases to far beyond that (say like 16 M ETH staked), I would say reducing staking rewards makes sense. Provided of course those numbers (64 shards, minimum target of 8.3 M ETH) are still relevant.
There is definitely room for more research into what rewards makes sense, and also how the base rewards should be split up over the various validator duties.

**ghosts_in_the_code** 17:17
Thanks


### 2021-06-13

**torfbolt** 15:21
Are there plans to keep the ice age concept under PoS? In the current form it will not really work after the merge, as PoW difficulty will disappear. But I would argue that the concept itself is one of the most important safeguards to keep the Ethereum protocol layer from becoming stagnant. Some people argue that the ice age was only implemented to facilitate the switch to PoS, and is obsolete after the merge. However, PoS is only one of many important planned changes to the base layer and I don't see why L1 governance decisions should become easier after the merge. The ice age is a wonderful tool to enforce active, conscious decisions about protocol changes and improvements. It basically codifies the preference of hardforks over softforks in the Ethereum community, as it removes the possibility of voting no to changes by "sitting on your ass".

The big question to me is, how could an ice age be implemented under PoS? It should slowly (not instantly!) make the chain less usable & attractive. I see a few possibilities where to start:
* IA kicking in could decrease the gas limit, so that throughput decreases and the chain becomes more and more expensive to use
* IA kicking in could probabilistically invalidate more and more block proposal slots, similar results as above
* IA kicking in could increase slot times. Simple as a concept, but probably hairy in the details due to the implicit assumption of currently perfectly regular 12s slots.


### 2021-06-14

**mightypenguin** 14:56
Doing nothing is the easiest thing to do.
The easiest thing to do is usually what people end up doing eventually.


### 2021-06-15

**ghosts_in_the_code** 13:43
lol
for starters maybe discuss why ossification after PoS is not acceptable?

**.vbuterin** 13:46
The main things that I think people really want post-PoS are:

* Data sharding
* Statelessness + state expiry
* ZK-SNARKing the EVM and other state transitions
* Miscellaneous security upgrades like VDF oracle, proof of custody, etc

Account abstraction (can be done mostly-off-chain with flashbots-like techniques, so it doesn't strictly require consensus changes (!!). And the cost of those changes above being delayed is definitely significantly lower than the cost of the merge being delayed.

**sky.cactus** 13:49
There is value in *eventually* calcifying the protocol as that gives people long-term confidence in the system (changes bring risk with them).  However, I think this industry is still in its infancy and has a long way to go before it is to the point where calcification makes sense.

**torfbolt** 13:52
From past experience I would argue that the notion of "this software is finished, we won't ever need to change it again" is often a bad decision. So in my opinion the cost of scheduling something like yearly update slots via an ice age is definitely lower than the risk of premature stagnation. Note that those hardforks can also be of the type "Everything running smoothly here, we'll just push back the ice age".

**ghosts_in_the_code** 13:54
idk... Ice age is basically consensus today deciding and acting to bind consensus in the future. idk if we have, as @ Micah says, a clear enough plan for the future, to want to bind ourselves to it.

**ghosts_in_the_code** 13:55
So if social consensus changes tomorrow and says they dont want zksnarks built into layer one or whatever, why cant future us have the freedom to choose that?

**ghosts_in_the_code** 13:56
instead of deciding today itself that future us must implement zksnarks on L1 .. and it should be more effort to decide not to do it

**sky.cactus** 13:57
We can.  The point of having the protocol "require" regular maintenance is just to help force routine coordination points.  It prevents calcification via filibustering (at the extreme).

**ghosts_in_the_code** 13:57
implying routine coordination points are a good thing?

**ghosts_in_the_code** 13:57
(at current stage of ethereum)

**sky.cactus** 13:58
Yes, because they can prevent some pathological human coordination problems.

**sky.cactus** 13:58
Defaults are powerful, and if the default is "do nothing" then it requires a lot more "effort" to do *something*/*anything*.

**sky.cactus** 13:59
By making the default "do something", then getting a change (any change) pushed through no longer requires overcoming the power of the default.

**torfbolt** 13:59
Yes, I see it like putting scheduled election intervals into the constitution. Nobody forces you to de-elect a good government, but if something needs to change you are glad for the scheduled election.

**sky.cactus** 13:59
If one *desires* no-change, then a default of no-change is a good idea.
If one *desires* change, then a default of change is a good idea.

**.vbuterin** 13:59
And it's definitely possible to have social contracts in favor of ossification of *some* parts of the protocol but not others

**ghosts_in_the_code** 13:59
here, by effort you mean ability to get social consensus, right?

**ghosts_in_the_code** 13:59
rather than writing code etc

**sky.cactus** 14:00
Yeah, it is definitely the humans that are the problem.  🙂

**ghosts_in_the_code** 14:00
so we should have ice ages on some part of the protocol? 🙂

**ghosts_in_the_code** 14:03
(more specifically is there any part of ethereum that is mature enough to calcify .. atleast calcify enough for a default inclination towards doing nothing to be better and changing it to require work)

**sky.cactus** 14:10
It is quite difficult do a partial upgrade cadence with the current architecture, and there aren't any "pieces" big enough to extract out that are "ready to calcify" to be worth it I don't think.

**ghosts_in_the_code** 14:27
cool

**ghosts_in_the_code** 14:28
thanks

**torfbolt** 14:33
So are there any further ideas on how to actually build a PoS ice age? Delaying slots looks easy at first sight, but I'm not sure about what stuff implicitly depends on regular slots. And the regular slots are a bit too beautiful to touch them tbh 🙂

**torfbolt** 14:36
Invalidating slots might work, but I'm not sure if there is non-gameable randomness around to do so, so that it isn't gameable by the other validators / block proposers.

**torfbolt** 14:37
But then it doesn't even have to be random. Something like "slot x mod n is invalid", where n is very large initially and then slowly decreasing could work.

**sky.cactus** 15:13
Simplest solution is to just increase block time.  A more hard-line approach is to just stop block production.

**torfbolt** 15:17
I think gradually stopping block production is preferable to a hard stop. Maybe just the first block of every epoch, then the first two, and so on

**potuz** 22:22
I may not be good about following rules but in general I am good at knowing them. And governance issues are explicitly not allowed in this server, so I'll stick to the technical part on how to implement an ICE age. I think PoS allows for a few more variants that weren't there in PoW. Randomly declaring more and more blocks invalid could be very complicated to implement cause you'll have to reinclude transactions and the execution and consensus layers are weakly coupled after the merge. I think changing block time is really hard to implement for clients since clock sync is one of the foundations of the networking stack of PsS. One thing that can be done is to require more and more consecutive justified epochs to declare one to be finalized. This way you can delay finalization without really changing execution at all. Then parties will have to either go back and resort to number of blocks to confirm transactions (knowing that is cheaper in PoS for some players to actually have long chains without them being finalized) or pressure devs to get back to work

**potuz** 22:26
Another thing that can be done is reduce the number of attestations that are included per block

**potuz** 22:27
Screwing randomly some stakers.

**potuz** 22:27
And also preventing finalization slowly


### 2021-06-16

**sky.cactus** 02:37
We could decrease the block gas limit over time as well.

**sky.cactus** 02:38
That one is pretty simple and I think would have the desired effect of making the chain less and less useful.

**torfbolt** 07:32
Couldn't a decreasing block gas limit be counteracted by the gas limit voting algorithm?

**torfbolt** 07:38
<@755590043632140352> I don't think any transactions would have to be the reincluded in the approach of disabling slots. It would just be a slot that no validator is assigned to.

**torfbolt** 07:40
So the execution client doesn't even produce any block for that slot.

**potuz** 08:44
My idea above to artificially delay finalization doesn't work. Casper is robust, it doesn't matter if one doesn't call it finalized, nothing will revert from a justified epoch whose child is justified.

**potuz** 08:46
I thought at first that this would be very hard to implement, but I think now that it may not be that bad. We may even have an artificial list of invalid indices that are added to the current shuffling algo and grow that list over time

**jgm** 08:54
Not going to argue this point, but I'm against continuing the ice age after the merge.  If there is a failure to reach reasonable social consensus on a specific upgrade, or upgrades in general, there may be a good reason for it.  Creating a forcing function removes the ability to ask the question "do we need to upgrade?", which to me appears to be a reduction in freedom.

**torfbolt** 09:26
Meta-question: what would be the proper platform to discuss the general pros and cons of an ice age? This goes very much into the governance discussion direction, which seems to be discouraged here on the discord server.

**ghosts_in_the_code** 11:23
Maybe we need a governance server or section 🙂 ethresearch discourages governance too

**ghosts_in_the_code** 11:24
Status quo is governance discussions only happen on calls?

**tenacious_seahorse_09647** 14:59
double standard?

**pietjepuk** 15:47
I think ethereum-magicians is a good place for this?


### 2021-06-17

**Deleted User** 10:59
would it possible to make  ETH  validators opt-in to become sequencers for rollups? seems that would solve their problem of being centralized and having to create their own tokens to solve that


### 2021-06-19

**Deleted User** 14:11
merged validating


### 2021-06-20

**mightypenguin** 17:48
Just a note that regular/scheduled forced ice ages force software updates to software clients.
I would consider this a plus in security of the protocol as I'm sure people take the opportunity to patch other software when doing these updates.


### 2021-06-22

**Deleted User** 08:28
Is it true that PoS is unable to guarantee the integrity of the ledger in the long run?
> the further one moves away from the present time in PoS, the faster stake loses its meaning, until stake becomes meaningless.
*From*: https://hugonguyen.medium.com/work-is-timeless-stake-is-not-554c4450ce18

**ajsutton** 08:59
No. That article reads like some crazy person ranting on the internet.


### 2021-06-26

**yorickdowne** 13:21
https://ethereum-magicians.org/t/an-ice-age-in-pos-merits-and-potential-implementation/6557


### 2021-06-29

**brockzillla5849** 23:51
jgm find u a beacon node client hook up listen add 0.0.0.0:9000 There no more crap chain info for ur validator.


### 2021-07-01

**spicyspices.** 04:43
Apologies as I am just joining the ethereum community, but does eth 2.0 provide an incentive for stakers to stick to smaller pools rather than larger ones?

**sky.cactus** 04:44
Not as many as some of us would like, but as many as we could manage.


### 2021-07-08

**jgm** 09:40
For the altair minimal spec we have `SYNC_COMMITTEE_SIZE: 32`.  Is it possible to put this back to mainnet size (512) before devnets go live?

Reason for keeping it the same as mainnet is two-fold.  Primarily, it makes it more likely that small testnets will encounter the situation where the same validator has multiple sync committee duties for a single period.  Secondarily, it makes life easier for those of us who have to deal with fixed-size arrays in Go with struct annotations (not sure if this applies to other languages as well).

**djrtwo** 17:27
our devnets are generally `mainnet` config these days

**djrtwo** 17:27
`minimal` is primarily used for faster testing for basic spec CI at this point


### 2021-07-13

**arnetheduck** 21:11
lol, it's the opposite for clients actually - we have to run CI both, so it's .. slower

**ajsutton** 21:28
We use minimal all the time because it's faster to finalize. We even have another couple of custom specs for using in automated acceptance tests that go faster again.

**djrtwo** 21:42
oh nice!

**djrtwo** 21:43
yeah fair... my spec CI will take like 55 minutes if we only had `mainnet` in there... so

**potuz** 21:45
I'm glad that clients aren't python 😂

**ajsutton** 21:46
We just parallelise CI so its not an issue. 🙂


### 2021-07-22

**jgm** 07:18
Note that changing `SYNC_COMMITTEE_SIZE` would have no direct impact on this.

**jordan16452** 23:24
I’m working on a new consensus algo, is ethereum interested?


### 2021-07-23

**timbeiko** 00:57
<@!627983177054420993> probably not, no. The roadmap is pretty set in that regard. If you do have a novel algorithm which you think is useful/interesting to ethereum, it's probably best to open an ethresear.ch or ethereum-magicians.org thread about it

**jordan16452** 01:22
Ok, I’ll consider it, but most likely I will only work with expanse on it. Thanks though


### 2021-07-24

**pintail_xyz** 11:39
Hi. I'm trying to understand the design rationale for Altair. Was just wondering if anyone could explain where these values for the [incentivization weights](https://github.com/ethereum/annotated-spec/blob/master/altair/beacon-chain.md#incentivization-weights) come from?
```
Incentivization weights
Name     Value
TIMELY_HEAD_WEIGHT    uint64(12)
TIMELY_SOURCE_WEIGHT  uint64(12)
TIMELY_TARGET_WEIGHT  uint64(24)
SYNC_REWARD_WEIGHT    uint64(8)
PROPOSER_WEIGHT       uint64(8)
WEIGHT_DENOMINATOR    uint64(64)
```

**pintail_xyz** 11:39
e.g. why is the target worth twice as much as the source or head, and why are the sync and proposer rewards worth 2/3 of the source/head?

**protolambda** 12:05
<@!466048602326695938> Hi, thanks for looking deeper into the specs. There is this PR which changed some of those things: https://github.com/ethereum/eth2.0-specs/pull/2276
And more research happened outside of the specs repo, <@!486501030046203915> can maybe point you to the right resources

**pintail_xyz** 13:05
Thanks <@!203220829473996800>. The other issue I was a little unclear about was the rationale for removing the delay reward and instead moving to a system where the head, target and source rewards have different deadlines. I can see that in one sense it's simpler as there are fewer rewards to calculate. But I've got a vague recollection that there was something about the old system which incentivised validators to submit attestations later and could reduce stability of the chain / increase the chance of reorgs. Is that right? I can't seem to find any discussion on github or elsewhere that makes it clear.

**.vbuterin** 16:33
There are still "very timely" and "timely" rewards, which replicate the function of a delay reward (they have max-delay reqs of 1 and 5 slots, respectively)

**.vbuterin** 16:33
So you lose some granularity, but not much

**pintail_xyz** 16:41
and since the head reward is the "very timely" one, you only actually get that reward if you provide that information early enough to the network to be useful - if it's more than a slot late then it's of no use to other nodes trying to work out what the current head is

**pintail_xyz** 16:41
right?

**.vbuterin** 16:42
right

**.vbuterin** 16:42
The point of coupling the two is that there's no point in providing very accurate information about the tip if the network only gets it like 5 slots late

**pintail_xyz** 16:42
makes sense

**pintail_xyz** 16:44
the target reward is worth much more than the others. Is the rationale there that as long as the target is available, the chain can still finalise so it's more important than the others? Or something more nuanced?

**.vbuterin** 16:47
right

**pintail_xyz** 16:50
one side effect of Altair is that validator rewards will become much more variable - previously 97% of the rewards were allocated for attestations (i.e. per-epoch and dependable for each validator), now only 75% of rewards are allocated that way, with the rest coming from rare and randomly-allocated duties, so there'll be much more variation in validator rewards due to luck. I realise you'll all be well aware of that but I suspect most validators aren't

**.vbuterin** 16:52
Oooh this is my mistkae

**.vbuterin** 16:52
https://github.com/ethereum/eth2.0-specs/blob/dev/specs/altair/beacon-chain.md#incentivization-weights

**.vbuterin** 16:53
The sync reward weight is 2 and not 8

**.vbuterin** 16:53
So only 10/64 (~15.6%) is randomly allocated

**pintail_xyz** 16:53
ah right

**.vbuterin** 16:53
Yeah I failed to update the annotated spec, my fault

**.vbuterin** 16:53
The proposer reward *had to* go up imo; setting it to only 1/32 was a mistake

**pintail_xyz** 16:54
yeah, I remember Danny said that previously

**potuz** 21:15
From those weights the only one that I could never find a rationale was for the source timely vote that requires 5 slots to be counted. I asked a few times, the only explanation that I can think of is "to not give source for free" but in my mind timeliness makes more sense (or at least the same) for the target vote than the source one

**pintail_xyz** 22:37
I agree that timeliness for target vote seems more important than source. Does the network actually get anything useful from the source vote on its own? I thought that, since an incorrect source vote means the attestation cannot be included at all, the source reward was more like a reward for inclusion rather than rewarding a vote that in itself contributes to consensus. From that perspective it would make more sense to allow 32 slot delay rather than 5 slots for source and use the 5 slot delay for target, since an earlier target vote allows for earlier finalisation, right?


### 2021-07-25

**potuz** 02:07
Yes, this is how I think and this is why I became increasingly convinced that the real reason for the shorter inclusion for source is just to not give it for free.


### 2021-07-27

**pintail_xyz** 17:49
I suppose also the target reward is the big one, and since validators are contributing to finalizing the chain even if it takes a full 32 slots to be included, it seems fair that they should get that reward. The head vote is only valuable if included immediately so that only gets a reward if included immediately. The source vote on its own isn't valuable but if we're aiming for a stepped rewards scheme which incentivises prompt attestation, we might as well set the deadline in the "middle" of the head and target deadlines


### 2021-08-01

**.vbuterin** 10:36
The rationale for the number 5 is just that 5 is geometrically halfway in between 1 and 32

**.vbuterin** 10:36
And so we get the closest that makes sense to a smooth curve in terms of rewarding earlier inclusion

**potuz** 10:42
hmmm, this last comment didn't really make much sense to me: 16 would have made just about the same argument (or any number in fact)

**potuz** 10:42
unless it is a subtle pun for quadratic voting 🙂

**.vbuterin** 10:43
ah I mean on an exponential curve, not quadratic

**.vbuterin** 10:43
To me exponential feels more logical

**.vbuterin** 10:44
What's a bigger improvement in quality, 4 slot delay vs 6 slot delay, or 20 slot delay vs 23 slot delay?

**potuz** 10:49
I don't think there's much difference in any number. My take on this is that it doesn't matter what we choose, it has to be some number, and it's fine if it's arbitrary. The only thing that actually matters is the total issuance that needs to be optimized over time to be the minimum needed to maintain security. The only worry with the source timely flag to me is that it is one of the points where existing validators may start loosing rewards (compared to what they were earning before). As we are sure to see less performance after the merge, and currently they get the source reward for free.

**jgm** 11:46
My main worry is that after the merge the execution layer rewards will outweigh the individual consensus layer rewards by a significant margin, which will cause a shift in terms of focus for validators.    As such, it may be required to increase the consensus rewards (or perhaps alter the reward rules) to ensure that the consensus protocol doesn't become a toy that can be played with to increase execution layer rewards.

**potuz** 11:50
I think this is an impossible problem to solve: in principle after the merge we can have zero non-MEV rewards for the execution part, I agree that the MEV rewards may outweigh the consensus layer rewards and this is problematic, but increasing the consensus layer rewards to counteract this will not solve anything

**jgm** 11:51
On an unrelated note: the latest devnet seems to have the same sync committees for periods 0 (epochs 0 through 255) and 1 (epochs 256 through 511).  Period 0 included the HF epoch (10).  Not sure if this is to be expected, or if I have mucked something up.

**jgm** 11:51
(Also, period 2 had a different committee).

**jgm** 11:52
It's more of a question of balance.  And as mentioned it may be that a harsher/stricter set of rules need to come in to play for the consensus layer to keep clients in line.

**jgm** 12:00
Regarding the sync committees:  there is the following note in the spec:
```
# Note: A duplicate committee is assigned for the current and next committee at genesis
```
And although not genesis, as the HF occurred in the first sync committee period I assume that this is why it happened.

Given that this will not be the situation on mainnet I wonder if it's worth a quick devnet that doesn't enact the hard fork until after the first sync committee period has expired (so fork at e.g. epoch 266)?

**jordan16452** 18:32
I'm trying to make a cryptocurrency using a dual-chain system, with an ethereum2-like transacting chain and a filecoin-like storage chain, I would like to know which go-ethereum branch has the most stable POS algo in it's consensus folder

**jordan16452** 18:33
btw please do not dm me scams, it feals like every time I post here I get like 10

**protolambda** 18:33
<@!627983177054420993> none, go-ethereum doesn't implement POS like eth2. It does implement Clique, used on goerli

**jordan16452** 18:34
ok, anything that does implement POS?

**protolambda** 18:34
Yes, five eth2 clients 😉

**jordan16452** 18:35
could I have their names, whenever I look up anything with eth2, I get stuffed urls for staking pools

**protolambda** 18:36
really? If you're going to implement anything, you'll need some basic google-fu

**stevencook** 18:37
prysm is your example for go <@!627983177054420993> lighthouse if you want rust, teku if you want java, and there are more

**jordan16452** 18:38
thanks

**jordan16452** 18:40
Ima start working on the new cryptocurrency

**jordan16452** 18:40
now that I have some reading for both components

**ajsutton** 21:08
I’d say that note is “wrong” in that the first two sync committees are always the same. It doesn’t matter if they are at genesis or block a million.

**jgm** 21:13
Interesting.  I only had a quick glance through the spec but didn't see where this is defined.  Could you point me to the relevant bit of the spec?  Ta.

**ajsutton** 21:17
ooo, specific part of spec is hard. The key thing is that the committees are randomly selected using the randao - normally they're selected one sync committee period ahead of time, but the first two are created at the same time, so they use the same randao for randomness so they select the same committee.

**ajsutton** 21:17
ah the comment in https://github.com/ethereum/eth2.0-specs/blob/dev/specs/altair/fork.md#upgrading-the-state is right:
```
    # Note: A duplicate committee is assigned for the current and next committee at the fork boundary
```

**jgm** 21:26
Didn't even know that there was a separate file for the fork!  Thanks, that all makes sense now.


### 2021-08-05

**dapplion** 09:09
Very late for altair design but we are experiencing a bit of performance issues compared to phase0 regarding hashing of state.balances.

According to numerical tests for a network with 200_000 validators and a committee size of 512, we have to compute ~4000 hashes every slot. Re-hashing the entire tree costs about 100000 hashes. So, through the epoch then we'll have to compute 4000*32 = 128000, so a bit more than rehashing the entire tree. In phase0 with regular network conditions, state.balances may only change when validators join are or slashed, both rare events.

**dapplion** 09:14
Probably not a great solution, but if we wanted to add a key to the state `state.syncCommitteeBalanceDeltas` with Gwei and max size 512, to be latter added into balances at the epoch transition, that would be 256 hashes per slot. 1 - 256 / 4000 = 93.6% reduction in hashing
CC <@!203220829473996800>

**protolambda** 09:18
~~You mean 92% left of hashing, 8% reduction per slot~~

**potuz** 10:16
no, he really meant 92% reduction.

**potuz** 10:17
it's about 92,58%

**protolambda** 10:18
Oh nice, that's unexpected, may be worth the change then

**potuz** 10:19
not to brag, but you should be looking at the issue of hardcoding the padding block which will give you 40% reduction until this is implemented

**potuz** 10:20
<@!688748669268132001>

**protolambda** 10:20
He's aware, definitely a good optimization, although not a reason to leave the spec slower than it could be

**potuz** 10:21
Oh yes this looks like something that can actually get in time for Altair

**potuz** 10:21
redoing all tests will be painful though

**dapplion** 10:43
We have already implemented this, def a good improvement 👍

**potuz** 10:45
oh that's great to hear, could I bug you to point me to the implementation and how to benchmark it? I'm collecting benchmarks. Originally I came to this to figure out if my implementation of the Merkle part was pretty bad. It turned out that the hashing algo was so much of a difference that I couldn't really infer anything about my implementation. If  you already have the same hashing algo, then I could benchmark my implementation against yours to see if I am too far behind.

**dapplion** 10:47
Sure! This is the PR that implemented it https://github.com/ChainSafe/as-sha256/pull/51 it did not yield 40% perf improvement, different env registered 5-20%

**potuz** 10:53
Thanks, it's weird that those constants are not the same I have though, I wonder if you are only including the W words there and thus not really saving the addition W + K.

**potuz** 10:53
that assembly there is just too weird for me to read 🙂

**potuz** 11:30
Ah yeah <@688748669268132001> my reading of that code is that you are applying the same algorithm you had for the full block, just that you are using precomputed scheduled words. You can confirm this with the PR writer, but this is not the best you can do as at the very least there's an addition that you should not be making (namely the addition of the K constants in the SHA algo). The constants that you should be using are these: https://github.com/potuz/mammon/blob/main/ssz/sha256_shani.asm#L1000

**dapplion** 11:37
Thanks for taking a look! Will review def we want to use the best approach possible

**dapplion** 11:38
<@!792822129019584562> Please take a look, we can do even better on your as-sha256 optimization

**potuz** 11:39
In any case I would be very very surprised doing any implementation that the benefits are less than 30%, I mean you are avoiding all computations except the few rounds in half of the message. I did not find less than 40% in all the CPUs I tried, and in all implementations I tried (SSE, AVX, AVX2 and SHA)

**g11tech** 11:48
Tuyen's uint8 optimization has already squeezed 30% out of it and my guess is that the variance in the performances that we see might be because of the memory management performance on the individual machines

**g11tech** 11:53
Our current optimization saves W for second block, but all in all I think that is 20% of the computation. So on some machines we did saw 20% performance

**g11tech** 11:54
Because that W is again mixed with the previous blocks hash result to get the final hash

**potuz** 11:54
yes, but you don't really need W, W only enters as W+K

**potuz** 11:54
so you need to save W+K to save an addition and a memory lookup

**g11tech** 11:55
Ummm let me have a look and come back on this.

**nishant0** 12:00
Where are you getting the number 3450 from ?

**dapplion** 12:06
Numerically with random indexes https://gist.github.com/dapplion/1d354becbd65f9db1b213a8ebe7653d7

**dapplion** 12:11
I have a one-off typo, not including the leaf nodes. Then the number is ~4000

**g11tech** 12:14
yea, W64 +K can be saved as new W64. not sure, how much perf gain it would do but worth trying! <@!688748669268132001>

**nishant0** 13:18
Thanks for linking this, it also matches up with my mental math.
2 ^ 9 + 2 ^ 8 + 2 ^ 7 .... = 1023 
512 * 6 = 3072
Together it would also be roughly 4100 hashes per block. 

Some counter points 
- In the larger scheme of things 4000 hashes per slot isnt that much. 
- The beacon node does hashing of a lot of larger objects from gossip too in general.
- This change permanently makes the state bigger, increasing the general storage costs of historical data.
- Pyrmont's Altair fork will have to be pushed back further for this, and we would probably need a new devnet. 
- Also having a last minute change like this for a non security related issue might be setting the wrong precedent

**dapplion** 14:02
Agree that the tradeoff is significant, and this would include data in the state that's technically redundant


### 2021-08-17

**albusdompeldorius** 09:23
I just read the proposal here: https://ethresear.ch/t/simplified-active-validator-cap-and-rotation-proposal/9022

Wouldn't a better and simpler approach be to adjust the staking rewards in a way similar to EIP1559, where we decrease the rewards when the total number of validators are above a hard coded target, and increase them when the number of validators are below? This seems 1) simpler and 2) more economically efficient since we would pay stakers just enough to cover the operating costs of running a validator, which is a variable cost that is hard to quantify a priori.

**potuz** 10:17
Once you have a few validators the cost of adding more is essentially zero.

**albusdompeldorius** 10:23
Except for the expected penalties,  which increases linearly with the staking amount ( or actually more than linearly due to the quadratic effects )

**albusdompeldorius** 10:25
The point still stands, that higher rewards incentivices more participation, lower rewards incentivices less participation.

**potuz** 10:26
That is already included in the current spec, that each individual validator gets less rewards with increased validator count. You're suggesting making that function discontinuous

**potuz** 10:28
I believe that this whole issue is a non-issue cause the  system as is should already dissentivize too large validator count, either by the lower returns or by the possibly larger rotation times.

**albusdompeldorius** 10:37
It's true that in the current system each validator gets less rewards when there are more validators. However, there is no guarantee  that the current reward scheme causes the validator count to stabilise at a desired level, since the equilibrium depends on a lot of factors that could change over time and be hard to predict.

**albusdompeldorius** 10:44
So, in other words, instead of fixing the reward as a function of the number of validators and hope that the validator count stabilises at a desired level, we instead target a validator count and adjusts the rewards to reach that target.

**potuz** 10:50
I somehow suspect this (and Buterin's proposal) just move the problem to deciding what is the right number of validators to target. This is something variable and at the current entry churn it will take several years to start approaching an untenable level (if it ever gets there).  Forcing clients to implement extra logic that may cause bugs (even if it's highly unlikely as this case) seems unnecessary to me at least

**.vbuterin** 10:52
> decrease the rewards when the total number of validators are above a hard coded target, and increase them when the number of validators are below?

**.vbuterin** 10:52
This is actually really dangerous for a subtle game theoretic reason

**.vbuterin** 10:52
https://raw.githubusercontent.com/ethereum/research/master/papers/discouragement/discouragement.pdf

**.vbuterin** 10:52
It's equivalent to "p=∞" in this paper

**.vbuterin** 10:52
And my recommendation there was to prefer p < 1/2

**.vbuterin** 10:52
So.... it's extremely vulnerable to griefing/discouragement attacks

**.vbuterin** 10:53
BTW if you want a fixed-validation-cost design I recommend looking into this design that I've been thinking about recently

**.vbuterin** 10:53
https://ethresear.ch/t/a-model-for-cumulative-committee-based-finality/10259

**efault__** 10:55
maybe I'm confused but "However, there is no guarantee  that the current reward scheme causes the validator count to stabilise at a desired level"  ... does the rate of return not massively flatline around 5/6 % ?

**efault__** 10:55
tips not considered

**potuz** 10:56
Isn't the assumption in that paper that validators only earn when they propose and not continuously? How does that attack work when attestations are the majority of the reward?

**.vbuterin** 10:56
Why so? How does the existing mechanism favor 5-6% specifically?

**.vbuterin** 10:56
No, the paper doesn't really assume anything about reward structure

**.vbuterin** 10:56
Beyond that you get no rewards if you're offline or if you get censored

**potuz** 10:57
But the very intro of the attack is that the scheme is that you get R/N when is your turn to sign

**potuz** 10:57
However here we're signing every epoch

**.vbuterin** 10:57
But you only get 1/N of the rewards

**efault__** 10:57
ive been staking since genesis, and the APR graph on the launch pad was a solid linear line regarding # of stakers then it went flat at a certain number (that graph no longer exists) but it was when returns were around 5%

**.vbuterin** 10:57
So whether it's probabilistic or deterministic the effect is the same

**.vbuterin** 10:58
> and the APR graph on the launch pad was a solid linear line regarding # of stakers then it went flat at a certain number (that graph no longer exists) but it was when returns were around 5%

**.vbuterin** 10:58
hmm, if the graph goes flat then the graph is wrong

**.vbuterin** 10:58
can't comment more without seeing the specific graph 😄

**efault__** 10:58
it WAS on the launchpad, give me a sec

**efault__** 11:00
still there actually, so 22% for 500k, 15% for 1million ... 10 mill is the last expressed value at 4.9% but one would expect based on the curve 20 mill would be 4% or just under... it does flatline

**potuz** 11:00
But the attack itself requires a bad actor that has the power to not include these "signed messages" if by these messages it means both attestations and proposals I don't see how that works

**.vbuterin** 11:01
yes it does

**potuz** 11:01
Without the attacker already controlling the network

**.vbuterin** 11:01
But 50% always have the ability to not include signed messages

**.vbuterin** 11:01
The goal is precisely to not introduce a low-intensity but profitable form of 51% attack

**efault__** 11:03
so it does stabilize at at a desired level, it seems 4-5% is the desired....

**efault__** 11:04
of course when the network is lacking the desired members the rewards are massively increased.... seems good as it is IMHO

**.vbuterin** 11:05
Right, but that 4-5% equilibrium depends on contingent economic factors that are true today

**.vbuterin** 11:05
But may change next year

**efault__** 11:07
perhaps im not understanding the prediction, but does that refer to increased validation actor centralization ? if so I agree completely, staking services are a massive issue. The actual network (not relying on third party) needs to support (API perhaps) a mechanism to allow non technical folk to stake on their own accord. This sending of ETH to massive third party staking services needs to go (for < 32). I assume your comment about today vs tomorrow references the increasing trend of managed  staking due to the price of ETH increasing

**efault__** 11:17
i may have misinterpreted and derailed the conversation prior to my comments, i apologize,  but as a staker who doesn't contribute to development this is my biggest worry. The 32 ETH limit is CAUSING centralization, it's clear. Let's hope all of the amalgamating entities are trustworthy... I don't like to hope, I like defined rules... let's bypass those services ever having private keys in some fashion, via API

**efault__** 11:20
PKs and literally being sent the ETH of course

**efault__** 11:23
what was the motivation for the 32 ETH limit? I guess it encouraged deposit amounts (good thing)... but if it was lessened what would be the harm to the network? It looks like the number of participants would increase without issue ( the penalty system would function as is and keep them in check)

**.vbuterin** 14:05
> what was the motivation for the 32 ETH limit

https://github.com/ethereum/annotated-spec/blob/master/phase0/beacon-chain.md#gwei-values

**.vbuterin** 14:05
btw one nice property of https://ethresear.ch/t/a-model-for-cumulative-committee-based-finality/10259 is that it could let us cut the deposit size down quite a bit safely

**bitmexresearch** 22:07
Hi all

I hope this is the right place to ask. I am trying to learn about staking rewards. As part of this I am trying to stake. I have my 32 ETH, I’m running  Prysm and am trying now.

The first thing I want to understand is the producer reward I should get. I notice that a producer gets a reward of around 0.005 ETH. I was trying to check this number by reading the spec and calculating it. The number I get from doing the calculation, using the 6.7m staked figure is around 0.034 ETH, a totally different number. Can anyone show me a calculation as to how to get the 0.005 ETH by calculating it? 

My basic maths:

(6.7m * 64 * 6576) / ( 8 * 4 * sqrt 6.7m) = 0.034 ETH

**bitmexresearch** 22:13
sorry if im being really dumb


### 2021-08-18

**.vbuterin** 05:53
What's the 6576, 8 and 4 there?

**bitmexresearch** 09:06
6576 is the number of attestors. which I have as number of validators divided by 32. Is that wrong?

8 is PROPOSER_REWARD_QUOTIENT
4 is BASE_REWARDS_PER_EPOCH

**bitmexresearch** 10:30
has anyone done this calculation? Would be good to report what the number should be right?

**potuz** 11:07
Ok, I'll walk you through the calculation

**potuz** 11:08
you can estimate it like this, we need some constants first

**potuz** 11:08
```
BASE_REWARD_FACTOR = 64
PROPOSER_REWARD_QUOTIENT = 8
BASE_REWARDS_PER_EPOCH = 4
```

**potuz** 11:09
We take the current number of active validators, which is 210 935

**potuz** 11:11
with this you estimate the `base_reward` to be 778 GWei with the formula
```
effective_balance * BASE_REWARD_FACTOR // integer_squareroot(total_balance) // BASE_REWARDS_PER_EPOCH
```
Here you take `effective_balance = 32*10^9` and the total balance to be this number times the number of effective validators (it's not exactly this, but it's close).

**potuz** 11:12
now that's what a proposer gets for every included attestation, so we now estimate this (wrong again but not that much) to be the total number of validators divided by `SLOTS_PER_EPOCH=32`, we thus obtain 
```
778*210935//32 = 5128357 Gwei
```

**protolambda** 11:12
```
active_validator_count = 210_931
effective_balance = commonly 32 * 1000_000_000 gwei
total_balance = get_total_active_balance(state) = about effective_balance * active_validator_count = 32 * 1000_000_000 * 210_931 = 6_749_792_000_000_000 gwei

BASE_REWARD_FACTOR = 64
BASE_REWARDS_PER_EPOCH = 4
integer_squareroot(total_balance) = 82157117
 
def get_base_reward(state: BeaconState, index: ValidatorIndex) -> Gwei:
    total_balance = get_total_active_balance(state)
    effective_balance = state.validators[index].effective_balance
    return Gwei(effective_balance * BASE_REWARD_FACTOR // integer_squareroot(total_balance) // BASE_REWARDS_PER_EPOCH)

base_reward = 32 * 1000_000_000 * 64 / 82157117 / 4 = 6231 gwei

PROPOSER_REWARD_QUOTIENT = 8

# per attester that was included by proposer
def get_proposer_reward(state: BeaconState, attesting_index: ValidatorIndex) -> Gwei:
    return Gwei(get_base_reward(state, attesting_index) // PROPOSER_REWARD_QUOTIENT)

proposer_reward_per_attester = 6231 / 8 = 778 gwei

attesters_per_slot = active_validator_count / SLOTS_PER_EPOCH = 210_931 / 32 = 6591

optimal_proposer_reward = proposer_reward_per_attester * attesters_per_slot = 778 * 6591 = 5_127_798 gwei = 0.005127798 ETH
Note: this is with some variance, rounding errors, different committee sizes per slot, changing validator count, no slashing-includer rewards, no future tx fees, etc.
```

**potuz** 11:12
as the expected return for a proposal,

**protolambda** 11:12
Was just typing the exact thing, but thanks potuz 😛

**potuz** 11:13
and this is essentially the same that was obtained by one of the las proposals like this validator https://beaconcha.in/validator/127020  in this block: https://beaconcha.in/block/1871671

**potuz** 11:13
ohh yeah 🙂

**potuz** 11:39
<@707358112318750833> after reading your comment perhaps the issue in your calculation is that your are using ETH as units, indeed it's a somewhat of a problem that the constants in the specs are specified mostly unitless when they actually carry inherent units. In this case, amounts like rewards and balances are specified in Gwei and not ETH

**bitmexresearch** 11:39
thanks Potuz, yes I was using ETH

**bitmexresearch** 11:39
I get it now


### 2021-08-21

**thegostep** 06:40
> <@301186049323958275> So when a block builder is constructing a block for slot `n`, they would figure out which validator is scheduled to sign the block in slot `n` and they would construct a block where the block builder is the coinbase and they would submit a conditional payment to the validator of slot `n`.

How do you make the payment conditional?

**sky.cactus** 06:44
To receive the payment you would have to submit an on-chain proof of inclusion of the block.

**sky.cactus** 06:44
If no such proof is provided within some amount of time, the payment is refunded to the block builder.

**sky.cactus** 06:49
In fact, I think this actually provides some built in DoS protection since every block that a builder submits would need a separate bond, so spamming blocks at validators requires you to lock up a non-trivial amount of capital.

**sky.cactus** 06:50
You could do all of that on an L2 solution.  Might be a great use case for a zkRollup since the contract would be quite simple (in terms of cyclomatic complexity).

**thegostep** 07:13
Wouldn’t you consider an L2 a side channel payment?

**thegostep** 07:15
I’m the designs I’ve explored, the problem is for it to be trustless, you can’t reuse bonds across multiple validators

**sky.cactus** 07:23
Correct, you would need a separate bond per block submission.

**sky.cactus** 07:24
I don't see a problem with having payments to slot validators happen off-protocol.

**.vbuterin** 07:24
It would mean that a particular L2 becomes quasi-enshrined

**sky.cactus** 07:26
Ah, if we built this out as part of the core protocol that is true.

**sky.cactus** 07:26
I'm not against having a very narrowly focused zkRollup as part of the core protocol though.  🤷

**sky.cactus** 07:27
A zkRollup that can *only* handle this specific use case would not bother me, as long as it is censorship resistant (meaning no centralized sequencer).

**sky.cactus** 08:51
> Just replying while I'm reading so perhaps someone pointed this already but I didn't understand this comment at all. While it's reasonable to hope that we have one execution client for each beacon node. It's not reasonable to expect the same about validators. You can run a lot of validators at home, help decentralize the network being a solo staker and honestly do not want to publicly expose the same coinbase showing that you hold hundreds of validators making you a target
<@755590043632140352> I don't believe you are helping decentralize the network if you are running a consensus client and not an execution client.

**potuz** 08:52
I didn't say this! I said you run one execution client, one beacon, and 200 validators on a single validator client

**sky.cactus** 08:52
The argument of hiding your wealth is an interesting one.  🤔

**potuz** 08:52
then you want to propose blocks on different coinbases

**potuz** 08:52
and not having the functionality proposed will force these honest privately oriented validators to script their own eth1 engine

**potuz** 08:53
and those are the most valuable validators we want to keep!

**sky.cactus** 08:53
I need to think on it more, but the "ability to hide your wealth" is compelling to me at first glance.

**thegostep** 09:09
Whats the advantage of moving the payment to L2 as opposed to putting them in the beacon chain?

**sky.cactus** 09:17
Beacon chain doesn't do any execution, so payments are either L2 or L1 Ethereum.  L1 is just expensive is all, and it would be *nice* to move this off to L2 if possible.

**sky.cactus** 09:17
Would lower cost for all parties involved, and reduce unnecessary blockspace usage.

**sky.cactus** 09:30
> This is going somewhat off-topic from the original point.  But to be clear: I said attempting to force 1:1 will result in the ratio decreasing.  Because there is an option 3), which is "run a consensus client and let someone else run the execution client", and that is the one that will be increasingly chosen as the burden of running your own execution client  increases.
<@144468805697929216> How is that different from option (2) in https://discord.com/channels/595666850260713488/692062809701482577/878552296315826176 ?

**thegostep** 09:31
Beacon chain has accounts though correct? Could it have accounts for block builders making payments to block producers?

**thegostep** 09:32
Agreed having these commitments in execution blocks should be avoided

**sky.cactus** 09:37
No.  There is only one Ethereum with a single state trie and account set, it just is broken up into more components after The Merge.

**potuz** 11:53
This is not entirely the case. If we were doing a much more complicated merge, we could solve the issue of multiple coinbases and at the same time satisfy your concern and not allow validators to request coinbase, by simply increasing the proposer balance in the beacon-chain and burning the same amount in the execution layer. Something along these lines I guess is the line of thought of <@385978868131168259>, just that we are far from implementing any sync like this between beacon-chain and execution

**ghosts_in_the_code** 20:16
Would you be in favour of bundling the clients more tightly and increasing the technical barrier for anyone who wants to run one without the other?

**ghosts_in_the_code** 20:16
To make run both the default option


### 2021-08-22

**sky.cactus** 02:00
No, because I think there is value in miking and matching clients.

**sky.cactus** 02:01
I do support someone building a universal installer that installs one execution client and one consenus client though, and we encourage everyone to use that rather than individual minstallers.

**potuz** 08:33
There are efforts around this but from a purely implementation perspective and a UX one, I think the whole ambient will benefit when clients move towards a purely server point of view under a common RPC API. In an ideal world the coding of a QT/GTK frontend (and Windows API and  Cocoa or whatever is called on Mac OS) should be generic and the execution/consensus engine should just be a drop in.  Currently users need to know about chaindata folders, wallet folders, be looking at logs, synchronize relaunching of different pieces of software and updating those individually. There is no way that staking or running a node will ever be mainstream is there's no click-and-install Windows binary that runs in the background and leaves an icon in the tray (or whatever is called in Windows).  Part of this, at least on Linux, is the lack of the familiar upstream/downstream separation, where client teams should focus on their software and not their integration with the OS. Linux packagers (presumably someone from the client team itself initially) should take care of providing the means to write something like `pacman -S prysm` . This is actually not that hard to maintain for a single person on multiple Linux distros, just that nobody really has the time.

**sky.cactus** 08:41
I would love to see the UI be a third and separate piece from the clients.

**sky.cactus** 08:42
In a perfect world, you download a bundle installer that prompts you to pick your execution client, your consensus client, and your UI.  It would randomly select one of each for you if you don't care or don't know what to choose.

**potuz** 08:47
yep, I remember someone was doing a very rough version of this on r/ethstaker, the problem was that it was just an installer, not a frontend, and also that coding this currently is not generic, it requires different logic for different clients.


### 2021-08-23

**kavka3** 12:14
HI, can anyone point me to any good sources of chain reorganization?

**sauliusgrigaitis** 12:16
The problem is not building GUI. Grandine has a GUI in Electron that runs beacon node and validator client. It's far from perfect, but this shows that it's doable.

The real problem is that the promise of staking was that everyone can do home staking. This is a great idea for sure that brings many benefits. However, home staking on commodity hardware is unlikely when the execution layer is added to the mix. We would embed some execution layer client in Grandine GUI just like we did with beacon node and validator

**sauliusgrigaitis** 12:16
, but there isn't much sense realy.

**potuz** 12:20
people are currently sucessfully running on a raspberry-pi including geth, nothing indicates that this will not be possible after the merge, I'd say that a NUC i5 also counts as consumer hardware (which is what I'm running). There are other clients with GUIs, prysm has one as well. But naturally they won't include a GUI for the eth1 node. I claim that the actual solution to these UX problems will come when clients stop worrying about UX and actually just produce a server with a standardized API, and front-end developers take care of the rest.

**sauliusgrigaitis** 12:35
well, given how much stakers gave up local eth1 clients and either use Infura or even don't use anything - I don't think that it's as lightweight and easy as "people are currently sucessfully running on a raspberry-pi including geth". There would not be initiatives such as Erigon if the situation was so great. If the world state is not a problem anymore we are actually should be looking at increasing block sizes by 10x 🙂

I also don't think that standardized API is the solution. I'm myself don't know about any software with GUI that is made using this approach, I'm sure there is some, but I doubt that it's a common approach. Usually, it's the opposite - GUI is bundled with whatever else is needed to run the full thing and optimized for the particular pieces bundled together.


### 2021-08-27

**yuga.eth** 16:30
Hi! Sorry to spam if this is not quite the right channel -- could anyone point me to articles / documentation on how ETH 2.0 **block proposal** will work? IE, what constitutes a valid block and how transactions can be ordered and included in a block? I've combed through the specs and have read a fair amount about Casper FFG / LMD Ghost fit into consensus, but haven't quite figured out how the proposal process will change, if at all, from how it's done in 1.0.


### 2021-08-28

**pietjepuk** 17:40
Just to reiterate that there is no ETH 2.0. There will be many upgrades, big and small, over the next few years. 
Not sure if there is a complete write-up of _all_ changes, but https://github.com/ethereum/consensus-specs contains a "Merge" section listing the changes over on the consensus side.
The initial merge will be very basic, and just swapping out the consensus protocol. Block building is still done by the execution layer client (geth/nethermind/besu/etc, that talk to each other broadcasting transactions). But to figure out what the current head is, the execution client defers to the consensus client.
When a validator has to propose, it can ask the execution client to build it a block to include. See the link above.

**pietjepuk** 17:40
A more appropriate channel for all this is probably <#692062809701482577>


### 2021-08-29

**pintail_xyz** 12:09
Hello. Can I check I've got the right value for `EPOCHS_PER_SYNC_COMMITTEE_PERIOD`? In <@!273808422753796097>'s annotated spec (https://github.com/ethereum/annotated-spec/blob/master/altair/beacon-chain.md#misc-1) we have a value of `Epoch(2**9) (= 512)` but in (I think) the current spec the value is `uint64(2**8) (= 256)` (see https://github.com/ethereum/consensus-specs/blob/dev/specs/altair/beacon-chain.md#sync-committee).

I'm guessing this is just a change that was made since the last update of the annotated spec, is that right?

**jgm** 12:30
Current value is 256.

**pintail_xyz** 12:36
thanks

**pintail_xyz** 13:09
I've put the updated value in a pull request: https://github.com/ethereum/annotated-spec/pull/24

**potuz** 16:19
The PR that changed the period also changed the weights and added a penalty, I haven't read the annotated spec but I can imagine that if Vitalik didn't update the period then probably didn't update the others

**pintail_xyz** 16:22
ah yes, you're right


### 2021-08-31

**bitmexresearch** 15:41
Sorry, another dumb question from me. Is the base reward a network wide value or is it a specific number relevant to each validator?

**potuz** 15:42
It's network wide

**potuz** 15:42
But it's state dependent

**bitmexresearch** 15:43
Does it change each slot or Epoch?

**protolambda** 16:46
each epoch

**bitmexresearch** 17:15
Thanks


### 2021-09-01

**pintail_xyz** 22:51
Hello! I've written an article on the expected impactof Altair, based on analysis of existing mainnet data. Very grateful for thoughts/feedback before I publish: https://github.com/pintail-xyz/altair-rewards/blob/main/altair.ipynb


### 2021-09-02

**defidevin** 20:14
Is ETH already using a POS consensus framework?

**defidevin** 20:14
I know it's migrating tot his but im curious how far along the protocol is

**pietjepuk** 20:41
See e.g. https://blog.ethereum.org/2021/08/25/finalized-no-28/ (posts in that series), https://hackmd.io/@benjaminion/eth2_news , or activities over on the github repo https://github.com/ethereum/consensus-specs

If you want to get started with staking (with 32 ETH, or 32 GoETH on the testnets), feel free to join the ethstaker discord server ( discord.io/ethstaker )

**defidevin** 21:27
cool thank you


### 2021-09-07

**bitmexresearch** 22:12
Whenever my validator gets punished it seems to be as follows:

Source vote correct
Target vote for one block early
Head vote for one block early 

What causes this failure?

**potuz** 22:33
Your node didn't get the block in time to validate it so it attested for the previous block

**bitmexresearch** 23:59
But isn’t the node waiting for a particular slot to vote in?


### 2021-09-08

**potuz** 00:05
Your validator is assigned to vote in slot `N` to attest what's its view of the head of the chain. When that slot arrives, normally he receives a block, processes it and then attests for the hash of that block as its new head

**potuz** 00:06
If the block does not arrive in time though, then your validator will assume there is no block, and attest for the previous head at slot `N-1`

**bitmexresearch** 00:08
Oh I get it, it votes assuming that slot is missed

**bitmexresearch** 00:08
?

**potuz** 00:09
That's his view of the world at the time he is supposed to attest

**bitmexresearch** 00:14
Thanks

**bitmexresearch** 00:15
Another question, producer block rewards are multiplied by the number of attestations inside the block to incentivise inclusion of the votes. Is that correct?

**potuz** 16:45
They are not multiplied, each attestation that is included ads some rewards to the block producer (this reward may vary from attestation to attestation).. But yes, you need to incentivize inclusion of attestations otherwise block producers would produce empty blocks and broadcsst earlier

**potuz** 16:46
I myself think that it may be better to reward blocks by the number of votes they get, or by a combination of the two. But it's not clear if doing so opens a door to censorship

**bitmexresearch** 17:19
Hmm thanks… how do I do the calculation then? I.e. exactly how much reward is added for each attestation?

**pietjepuk** 17:31
> As a general rule of thumb, the proposer of a block gets 1/8 of the rewards given to other validators in the block that they include. This ensures sufficient incentive to include attestations and other objects as well as incentive to produce blocks.

You can check the specs https://github.com/ethereum/consensus-specs/blob/dev/specs/phase0/beacon-chain.md#process_rewards_and_penalties or an annotated version ( https://github.com/ethereum/annotated-spec/blob/master/phase0/beacon-chain.md ).
Do note that Altair will change things a bit, you can check the details in those respective repositories

**pietjepuk** 17:33
Also relevant: https://github.com/ethereum/consensus-specs/issues/2152

**jgm** 17:35
Note that the 1/8 number is incorrect for the current mainnet, it's in fact approximately 1/32.  It is meant to be 1/8, though, and Altair addresses this.


### 2021-09-09

**bitmexresearch** 09:52
That 1/8 is the main block proposer reward or in addition to the main block proposer reward?

**potuz** 09:53
There is only one proposer reward

**bitmexresearch** 09:58
But I have used 1/8 in my calculations and it seems to work correctly

**jgm** 09:59
Hard to tell what the issue may be, without seeing the calculations

**bitmexresearch** 10:02
Oh I get it, so 8 is the constant in the formula, but attestors reward is 3x plus the benefit for voting fast, so around 32x

**jgm** 10:02
Yep


### 2021-09-10

**bitmexresearch** 12:46
I missed 4 attestations in a row (on purpose) I was only fined 3*the base reward each time I missed. Where is the special fine I was supposed to get?

**jgm** 12:47
What do you mean by "special fine"?

**bitmexresearch** 12:50
Reading the spec I thought there was an extra special fine for being inactive for 4 epochs

**bitmexresearch** 12:50
Hence the constant Min Epochs To Inactivity Penalty of 4

**jgm** 12:52
That is for the entire chain.  If it fails to reach finality after 4 epochs it starts to penalise every validator

**bitmexresearch** 12:52
Oh

**bitmexresearch** 12:52
Thanks


### 2021-09-17

**bitmexresearch** 08:12
Another question about attestors.

Let’s say 95% of attestors voted for a block in slot 3 and 5% voted for the previous block because they missed it. But for some reason the block producer in slot 4 goes with the 5%.

Assuming perfect information from this point, what is the default action for attestors in slot 4. Do they vote for the new slot 4 block or the slot 3 block?

**pietjepuk** 08:35
https://github.com/ethereum/annotated-spec/blob/master/phase0/fork-choice.md

> The core idea of LMD GHOST is that at each fork, instead of choosing the side that contains a longer chain, we choose the side that has more total support from validators, counting only the most recent message of each validator as support.

**bitmexresearch** 10:36
So they vote for slot 3?

**potuz** 10:47
With the information you are giving now yes, but it depends on what happened before or on other forks: weight is counted since the last finalized checkpoint

**bitmexresearch** 11:13
I assume 100% perfect agreement before that point


### 2021-10-24

**potuz** 02:33
<@602753420033785856> I didn't want to hijack the discussion in the LMD fix. But regarding your comment in <https://github.com/ethereum/consensus-specs/pull/2353#issuecomment-950238004>, I think it's going to be hard to get clients to adopt an orphaning approach cause regardless of the statistical degree of certainty that you may have that the block was counted as late and therefore without the boost (for example if you're packing almost zero attestations for block `N` and you are proposing `N+1`)  it is still an unnecessary risk with the only benefit of getting a few more attestations. The boost creates an incentive post merge if it's the case that the MEV that you can get by orphaning the block upsets  the risk of your own block being orphaned. But I think the MEV argument makes it very hard to analyze all the nuances that this PR is going to bring from a game theoretic perspective. For the proposer of slot 1 (right after slot 0) it may become particularly easier to hijack and steal the MEV from slot 0, since those blocks are naturally slower, both to broadcast as well as to validate. My personal gut feeling about this PR is that there's something smelly when we put in the spec, and in particular in our fork choice,  different scores for events we cannot prove that happened (for example that the block arrived late).

**sproul** 08:48
I think there’s probably a threshold at which it’s quite safe to orphan. My idea is an extension of the existing subjectivity around block proposal: if the previous block arrives after the 12s mark I have no choice but to orphan it, and if I get it really late (e.g. 11.5s) I have plausible deniability about having never received it.

The fact that the orphaning would rely on the attestation weight rather than the block’s arrival time also makes it less subjective. If you look up a block long after it was published and find that it has a minuscule number of votes and lots of attestations to its non-existence – that’s pretty good evidence that it was published late. Or in other words: it would be difficult to trick a proposer into accidentally orphaning a block because you would have to delay not only the previous block’s propagation but also all the attestations to it

In the case of a single skip the attestation block reward paid is almost double that paid for a regular block, so the expected value starts to look very appealing for probabilities of success significantly above 50%. And as you say, MEV probably makes it even more appealing, although I’m not familiar enough with MEV to know what the natural limit is (on the beaconchain you eventually run out of block space/messages go stale)

**potuz** 09:52
I hear you and I'm with you on orphaning blocks in general, and I agree there must be a threshold. I find it hard to determine and specify it though. Currently orphaning a late block in phase0 is a win-win situation for every party involved except the late proposer: besides the extra attestation reward for the new proposer and getting the right head for the late attesters, there's the issue that for voters of the late block, when they are only a few, it is more convenient to get the head wrong and be included in the next slot than actually voting for the right head. Altair makes it a little worse for everyone in this situation since everyone, late or not, would not get timely head. The problem I see with a policy that encourages for subjective orphaning post-merge is that MEV is potencially infinite (and practically is wrt to attestation rewards) and then we run into issues with censorship. I suspect <@!301186049323958275> will want to weigh-in in these matters and probably that PR.

**potuz** 09:54
I myself  think that we should find a way to orphan every block that is produced after aggregation. I don't know if this is possible though, but something that I think may be worth considering that may help alleviate the issue of late blocks, is shortening the time between attestation and aggregation. I haven't seen experiments around these and these parameters were chosen without a highly peered network to actually test. I have been firing attestations at 6 seconds on pyrmont without any penalty.

**sky.cactus** 09:56
I haven't been following the conversation closely, why would I have an opinion on this matter?  😬

**potuz** 10:00
take a look at the linked PR up there, it's a proposed fix for a possible balancing attack on the consensus layer. It adds a subjective score that may encourage orphaning of late blocks. The problem I find with these proposals is that it may also help (albeit it may be minimal) to censor certain blocks, since you are a paladin of anti-censorship, I figured you'd want to take a look at this.

**potuz** 10:01
The relevant comment is the one by Michael

**sky.cactus** 10:01
I think "Zealot" may be a more apt term to describe what I am.

**sky.cactus** 10:07
It is unclear to me why individual clients in the network scoring a slot based on the time they saw the block is a censorship problem?

**sky.cactus** 10:08
MEV can definitely incentivize people to build on top of an old (not latest head) block, but this seems unrelated to the fork choice rule using time of receipt for its decision making.

**potuz** 10:13
If I build a block on top of `N-2` instead of `N-1` as I am supposed to, current fork choice will make my block be orphaned since the block in `N-1` will have higher LMD score. If however a block `N-1` is late under the propsal in this PR, and I build on top of `N-2`, my block will have a boost in the LMD score while `N-1` is highly likely not to have it, so attesters at `N` will follow my fork. Currently, if I am proposing at `N` and see a late block `N-1`, I still build on top of `N-1` cause the risk of getting my block `N` orphaned is high

**sky.cactus** 10:14
If `n-1` is late for everyone, then it *should* be orphaned.

**sky.cactus** 10:14
What you are describing seems incentive aligned with the goal of proposers proposing blocks as early as possible, rather than as late as possible.

**sky.cactus** 10:15
Extractable value drives block proposers to propose as late as they can, and it does seem like we want some mechanism to counterbalance that.

**sky.cactus** 10:16
More generally: individual proposers can mitigate the risk of orphaning that is introduced in this PR by engaging in a behavior that the protocol finds desirable.

**sky.cactus** 10:17
If everyone mitigates their own risk of orphaning (by proposing early), then this proposal will have no effect on censorship because no one would be down-ranked for being late.

**sky.cactus** 10:18
It only affects censorship if proposers are proposing late, and this specifically is introducing incentives to prevent people from proposing late.

**sky.cactus** 10:24
<@755590043632140352> I *would* agree with your assessment on two potential conditions:
1. If there was no grace period for being penalized.  For example, if someone who got a block out after 0.5s was scored higher than someone who got a block out after 1s (with no 4 second grace period), then I would agree with your assessment.
2. If it is not *reasonable* for everyone to be able to get a block out and propagated across the network within the grace period.  I think you are alluding to this point a little bit for the first slot in an epoch, but I am not informed enough to know if the grace period is long enough despite the additional work required.

**sky.cactus** 10:25
I also didn't look at the proposal closely, but I'm operating under the assumption that your score decreases as a function of how late you were.  So if you are 0.0001 seconds late from the point of view of a particular client, then that client will score you insignificantly lower than a block that was received within the grace period.  If the penalty is flat, then I disagree with that strategy and think the penalty should be a function of tardiness.

**sky.cactus** 10:27
I can see an argument being made for (2).  4 seconds does seem aggressive for propagation across a global peer to peer network, especially given that non-zero amount of work needs to be done at each hop in the journey, and a non-trivial amount of work needs to be done to create the block in the first place.

**sky.cactus** 10:28
However, I have been told by people who have researched this more than me that "4 seconds is fine" and I blindly Trust the Science. 🧑‍🔬

**potuz** 10:42
There's no "scale" as far as I can see, the boost depends on the `commitee_weight` only. I think we are all in line with orphaning late blocks in the happy situation. The only thing that worries me of these subjective scores is that if I get a block say at 7 seconds, and I see it has 1% of the usual votes for it. This is a "valid" block that I can probably safely orphan with this PR, and not currently. How about if I see it with 20% of the usual votes, and how about 40%? I claim that there is a number where my "orphaning a late block" becomes my "censoring a valid block" and my incentives to do so change after this PR, giving me a different reward/risk quotient, and when MEV is present, this is exaggerated.

**sky.cactus** 10:43
Because of MEV, you are almost always incentivized to orphan a block if you can get away with it.  I don't think this proposal moves the needle on that front significantly.

**sky.cactus** 10:43
Again though, I have imagined the technicalities of this proposal and maybe my mental model is wrong.

**sky.cactus** 10:44
That is to say, you should pretty much *always* try to orphan a block if you can get away with it within the protocol rules.

**sky.cactus** 10:45
This change introduces a scenario that will cause you to be able to get away with orphaning a block, but IIUC that scenario happens only when the previous block producer failed to do their job.

**sky.cactus** 10:46
<@755590043632140352> Do you agree or disagree with the following two statements (feel free to add nuance):
A. If everyone submits blocks in a timely fashion, this proposal doesn't have any effect.
B. If someone submits a block late, that block producer should be punished in some way.

**potuz** 10:52
I agree with both statements, the only problem I find is that proving that B happened is hard. And doing it subjectively is smelly to me. I think it boils down to your statement:
>  I don't think this proposal moves the needle on that front significantly.
I am not sure about this statement, and I think a good evaluation of this may prove difficult.

**sky.cactus** 11:07
I don't believe we need B to be done objectively.

**sky.cactus** 11:07
Each validator follows their own fork-choice rule/logic, and we cannot change that.

**sky.cactus** 11:08
This proposal is suggesting that the *default* fork-choice logic built into clients should prefer block producers who are quick rather than those who are slow.

**sky.cactus** 11:08
The hope is that if most people run stock clients, then the network as a whole will incentivize the behavior we find desirable (produce blocks as fast as possible, rather than waiting until the last moment).

**potuz** 11:10
Yeah I find that statement above convincing 👍

**potuz** 11:11
Will have to mull over this to figure out why I find this whole thing smelly

**sky.cactus** 11:22
My guess is that what you really find smelly is the fact that fork choice rules are entirely subjective, and this situation just draws that to your attention.  😄


### 2021-10-28

**pdelasalle** 06:29
Any talks on adding a term premium to the staking reward?
Total reward unchanged (no impact on supply) but split would be different, function of the term of the stake (e.g.: spot, 1W, 1M, 3M, 6M, 12M - similar to money market tenors) with penalties if you unstake before term.
This would 1) increase predictability of total staking and 2) is more fair for validators (today the marginal/daily reward for a long term staker vs. an opportunistic staker is the same). Another application would be to derive a layer0 Ethereum Yield Curve.

**pietjepuk** 07:37
Although evenly spread out rewards are important from a decentralization point of view, overall the question that drives PoS (dis)incentives/rewards "does this increase the security provided to Ethereum". This is contrary to the popular belief that staking is there to make validators rich 😉
There already is an entry/exit queue to limit turnover, so I'm not sure how rewarding long-term stakers more would provide greater security. Both types of stakers put up 32 ETH no?


### 2021-11-17

**etan_status** 14:19
Fork choice question:

From https://github.com/ethereum/annotated-spec/blob/master/phase0/fork-choice.md I understand that only the initial block of each epoch (or the latest block at that time if there were skipped blocks) may become a checkpoint block. However, on Prater, when I load the block `1183646` , and look into its post-state, it refers to epoch `36986`  with block at slot `1183549`  in its `finalized_checkpoint` . There were 2 more blocks that came after the finalized block in that epoch, though: https://prater.beaconcha.in/epoch/36985

I'd like to better understand the conditions when this can happen, so would appreciate any pointers.

**ralexstokes** 19:11
right the "epoch boundary block" is the first block (or the nearest block at the time) in the epoch under question

**ralexstokes** 19:12
block 1183552 for epoch 36986 is missing so you would find the most recent block in the `state`'s block roots

**ralexstokes** 19:13
which should be the block at slot 1183551 -- do you have a link to the state you are referring to?

**ralexstokes** 19:13
my prater nodes are returning state not found which im guessing is either some pruning or i need to adjust my api call...

**etan_status** 22:04
Is there a way to link the state?

On Nimbus:
``` 
    dag.withState(dag.headState, headRef.atSlot(1183646.Slot)):
      withStateAndBlck(stateData.data, dag.get(blck).data):
        debug "Finalized  ",
          root = state.data.finalized_checkpoint.root,
          epoch = state.data.finalized_checkpoint.epoch,
          slot = dag.get(state.data.finalized_checkpoint.root).get.refs.slot
``` 
``` 
Finalized             topics="beacnde" root=f45d84ba epoch=36986 slot=1183549
```

**etan_status** 22:07
Or here for Lodestar (but this link will not live that long anymore as this block is falling out of weak subjectivity period):
https://prater.lodestar.casa/eth/v1/lightclient/best_updates?from=144&to=144
`header`  => 1183549
`finality_header`  => 1183646

**etan_status** 22:11
(just in case it goes offline)
[attachment: lodestar_144.json]


### 2021-11-18

**ralexstokes** 15:31
yeah something does seem off, i'll have to pull down some prater data to see what is going on

**potuz** 16:29
My prysm node reports that 50 and 51 are not canonical

**potuz** 16:29
so that would explain it

**potuz** 16:30
And the point is that 53 is based on 49

**potuz** 16:30
So it's the right behavior to finalize 49 as state

**potuz** 16:30
cc <@!881905303011086387>

**potuz** 16:32
also cc <@!97774605351010304> <@!471975503859810316> This block and its parent should appear as "orphaned" in the explorer <https://prater.beaconcha.in/block/1183551>

**potuz** 16:35
Which also raises the question why Lodestar decided to skip 2 valid blocks, it doesn't seem to be timing cause they where up to 36 seconds earlier, Nimbus then built on Loderstar's block, and I think they shouldn't have either: surely weight was higher to build on top of 51 than 53 isn't it?

**ralexstokes** 18:27
yeah that would explain it and it does suggest some kind of explorer bug

**ralexstokes** 18:28
could be a slow fork choice / processing?

**potuz** 19:25
Yeah I don't know about the explorer, what slightly worries me is Lodestar + Nimbus behavior here, leaving a fork with three slots and two blocks in them not accounted for is weird. And Nimbus had no reason to vote for Lodestar's block unless it also didn't see the fork at all. Look at Lodestar's block: understandably it had only 300 votes <https://prater.beaconcha.in/block/1183553> which is what I would expect on a bad block. Nimbus' next block had no reason to build on it, am I wrong?

**potuz** 19:26
when nimbus proposes that block, there's already 4 blocks in the fork, plenty of time to see those votes.

**potuz** 19:26
Nimbus' block is also not highly voted

**potuz** 19:27
Which slot was Altair's fork for Prater? this may have been a change of Sync committee: there's zero participation in those two first blocks. Nope, it's not


### 2021-11-19

**butta** 08:32
cc <@!514429265001971732>

**ppf.** 08:44
thanks! yeah we had some bugs when switching to the standard api - i thought i have fixed everything but still leftovers in the db

**ppf.** 08:44
will go through every block

**etan_status** 11:10
Appreciate the quick analysis from everyone 🙂 Seems like my understanding of fork choice is actually better than I thought after running into this case 😅

**ppf.** 13:42
<@!755590043632140352> <@!144468805697929216> do you know of a way to get orphan blocks by slot via the current standard-eth2-api? with the prysm-grpc-api you can query all blocks on a slot known by the node

**ppf.** 13:43
there is `/eth/v1/debug/beacon/heads`

**ppf.** 13:43
but only for head

**potuz** 13:44
You mean after finalization? Before another branch is finalized how can you know if a block is orphaned or not?

**ppf.** 13:44
after finalization yes

**ppf.** 13:44
i mean its nothing i really need, just was wondering

**potuz** 13:45
Then isn't it easier to traverse the finalization chain backwards until your previous finalized point?

**ppf.** 13:45
it would be cool to query orphan blocks and make them available on the explorer

**ppf.** 13:45
historically

**potuz** 13:46
Oh I see, I don't thing this is in the standard API but Jim or Radek would know better

**ppf.** 13:46
it is a different thing for the user when she sees "missed block" instead of "orphaned block"

**potuz** 13:54
Yeah, but you're storing your blocks anyways as you see them, so why not update their status after finalization?

**ppf.** 14:38
right

**ajsutton** 21:55
Teku has an option to keep these blocks and a custom api to return them. It’s not currently part of the standard api but I wouldn’t be against adding it. By default I imagine clients would still delete orphaned blocks once the chain finalises past them.

**potuz** 22:21
That's a little tricky cause this API call would be not so useful before finalization, and certainly cannot be forced on clients to keep them after finalization. I feel like we should strive to keep the standard API to be the really strict minimum we need to require for clients to function in a cohesive way, and this would require some engineering for the benefit of just few

**ajsutton** 22:34
It’s still useful before finalisation and it’s up to clients and how they’re configured whether they then keep them. 
If we keep the standard api to the absolute minimum we’ll wind up with real world use cases like this that have to be implemented using client specific apis. 
We likely need to move to a place where we can specify standard apis like this but consider them optional, either individually or in a package (eg a set of apis to support light clients).

**potuz** 22:37
Yeah I wouldn't oppose having a standard that clearly states some points are optional. There's no harn done in suggesting work, there is in demanding it


### 2021-11-20

**jgm** 08:54
In the standard API you should be able to query for the block header for a given slot, and the beacon node will tell you (a) if it has the block and (b) if it is canonical or not.

**jgm** 08:55
(And yeah, most beacon nodes remove orphaned blocks when they recognize them as orphans, so attempting to fetch historically orphaned blocks can be an issue.  I'm sure that we have already lost any number of orphaned blocks to the winds, 'block archaeologist' could be a thing in the future.)

**ajsutton** 08:57
Querying by slot should only give you canonical blocks - otherwise it would have to support returning multiple blocks in the response.

**jgm** 08:59
This is for block _headers_, not blocks.  The block headers returns an array, for the purpose of being able to have a link to non-canonical blocks without overburdening the blocks endpoint with returning an array (which we decided was something that very few people would ever want).

**jgm** 08:59
(Sorry realized that that was not at all clear in my initial response.  Way too early for me to attempt to be cogent.)

**ajsutton** 09:50
Hmm I’m not familiar with that endpoint and if I had to guess I’d say that’s not what teku does but I could easily be wrong.

**ajsutton** 09:52
Or possibly it was wrong and <@680234424037670912> fixed it as part of our work to store orphans…

**jgm** 11:48
Yeah, just did a quick check and teku does not return orphaned block headers (or blocks, even in archive mode).  Lighthouse does the same, and prysm returns block headers but doesn't return the block (quick test on mainnet block 2547130).


### 2021-11-21

**sproul** 01:14
We have a design drawn up for keeping historical blocks and serving them in the way <@144468805697929216> describes, but it is as yet unimplemented https://github.com/sigp/lighthouse/issues/2421


### 2021-11-24

**djrtwo** 15:47
Dropping a note on weak subjectivity and how we might approach it in practice to ensure it's not just "trust infura"

https://notes.ethereum.org/@djrtwo/ws-sync-in-practice

The primary actionable item from this doc is to create a standard URI scheme for standardizing
1. which states/roots are served (e.g. `epoch % 256` is a reasonable value)
2. actually making the queries for `checkpoint_state(epoch)`, `checkpoint_root(epoch)`

beyond that, I just wanted to dump these ideas for a more active discussion


### 2021-11-25

**.vbuterin** 18:49
I like this

**.vbuterin** 18:49
I definitely think "asking a friend for their WS checkpoint" should be as easy as possible

**.vbuterin** 18:49
Maybe the WS checkpoint should even be somewhere in the corner of the client UI or regularly outputted in command line logs

**potuz** 21:49
I wonder if we can get some numbers on the percentage of nodes that are syncing vs those that are serving. This is an easy number to get from our current nudes. If this number is not high as I suspect. We could simply chunk the ws state and require beacon nodes to serve chunks. Even relying on the fact that from your peers, you will have a few running on stock clients not modified to not serve it. It should be easy to accomplish a quick sync without the need to enforce good behavior and without a steep take on bandwidth

**ajsutton** 22:05
The key problem is finding which state to trust - you can't trust the network because of weak subjectivity.  If you have a source you trust to identify the right state, its pretty trivial to just transfer it over HTTP from there.

**potuz** 22:22
Those are two separate issues, you do your `N` calls to `checkpoint_root(epoch)` and then you request the different chunks of the state to your peers. If only one is malicious you will fail your check and then you move on to more centralized actors as in the document. The disadvantage is a slightly longer liveliness problem in the case of a malicious peer, with the same overall security and a much better UX in the happy case

**ajsutton** 22:36
Why would we go to all the effort of being able to connect to the network without knowing your finalized state, finding peers, defining topics and chunking etc when we need to use HTTP to request the checkpoint root in the first place?  Why not just use HTTP - faster, simpler and no loss of trust (you can verify the state matches the checkpoint root)

**potuz** 22:41
Because instead of relying on a few trusted or semitrusted organisms that send the states we can rely on our own network of 260K+ validators that have the state. And if you prefer to take it from elsewhere via http that's still an option, I'm not saying to forbid clients from getting the state from anywhere I'm saying for the protocol to require clients to serve it (even if capped) without any actual penalization if they don't

**ajsutton** 22:50
But you *can't* trust the network, that's the whole point of needing the WSS state in the first place.  And any service that can calculate the wss checkpoint to return the root, could just as easily return the state itself. There's just no reason to go to the complexity of getting the state via p2p - it's massively more complex and slower but has no actual benefit.

**ajsutton** 22:51
All the trust in the system comes from the servers you're getting the checkpoint root from. If they're not available you can't progress, if they return the wrong root you're done. You aren't reducing the level of trust in those servers by getting the state from elsewhere - you're just increasing the complexity and adding more points that you now need to depend on.

**potuz** 22:53
I agree I'm not reducing the level of trust, I'm questioning your assumption that getting the state from a few centralized servers that have to serve every one syncing is faster than getting it from the 100 peers I have right now at over 60Mbps

**ajsutton** 22:55
I'd be fine with people setting up bittorrent or other alternatives outside the protocol - I don't think it's at all worth it for a relatively small file like the state, but don't add this extra complication and the associated DoS vectors to the p2p spec.

**ajsutton** 22:55
It also places an additional storage burden on validators (in addition to the bandwidth) because they currently have no requirement to store any state beyond the latest finalized one (and Teku doesn't by default).

**pietjepuk** 22:55
Can you import a file as well, or does it need to be a URL?

**ajsutton** 22:55
Yep you can import a file.

**pietjepuk** 22:55
Awesome 🙂

**pietjepuk** 22:56
So I can just give people a state file (~60 MB or sth right) as a p2p type of trust system. Seems good enough to me, and I'd say it's even preferable to have it out-of-band

**potuz** 22:57
The problem of having it out of band is the problem of having it current

**ajsutton** 22:58
Yes if you have a friend running a node the easiest thing is to just get them to send you the state from their node and run with that.

**ajsutton** 22:59
This is actually not that difficult since it doesn't need to be perfectly up to date.  Before Infura added the ability to download states directly I used to just push a state to a github repo when people wanted it.  Having to trust me wasn't good but the distribution system worked fine.

**pietjepuk** 22:59
As long as it's within the WS period it's fine right?

**potuz** 22:59
Which is precisely what I'm saying: force every validator to be your friend

**ajsutton** 22:59
You can't do that. You can't trust the network for this.

**ajsutton** 23:00
If you have a source you can trust to get the root, just get the state from them - it's trivially easy.

**potuz** 23:00
I'm not trusting the network, it fails just the same (actually worse because it requires only one bad peer) than any other method. Trust is only on the root you get

**ajsutton** 23:01
But if you can get the root, it's just as easy to get the whole state.

**ajsutton** 23:01
I've got a ton of experience doing this in the real world and distributing the state is trivial.

**potuz** 23:01
And we're going in circles: I can't believe this actually. I'm getting a state in a matter of seconds from my peers currently

**ajsutton** 23:02
Your peers don't provide a state currently.

**ajsutton** 23:02
We'd have to build all that infrastructure which is pointless because getting the state is already a solved problem.

**potuz** 23:04
My peers know how to send me ssz objects, I claim that the infra to do this is trivial at least from prysm codebase. Is true that it would require validators to keep the last ws checkpoint state, but that was the whole point of my proposal: we already have a p2p network in place, use it

**ajsutton** 23:06
You have to rework clients to support connecting to the p2p network before the genesis state is available. We actually went the other way to require the network to NOT be started prior to genesis being known.

But again, why add *any* complexity to clients? We're not gaining anything at all.

**ajsutton** 23:07
You've just made a HTTP request to a server which is alive and returning the right state root where you could have just got the whole state, but instead you now need to go find peers and hope they're prepared to altruistically send you the state and that it is actually the same state or go find another peer when its not and so on. Why?

**potuz** 23:10
Because anyway you will go to the trouble of finding those peers anyway to stay connected to the network. Initial sync would go like this 1) i feed a root I got from a friend in cli just like in the document 2) my client starts discovery and asks peers to give them ws roots, if there's a threshold of discrepancy I stop. 3) my clients asks all it's peers to give them different chunks of the state. In a few seconds I'm up synced and already connected

**potuz** 23:10
If there's any failure I go the centralized route

**ajsutton** 23:11
How is that better than just getting the state from your friend?

**ajsutton** 23:12
You've already gone the centralised root btw - the centralisation point is your friend.

**potuz** 23:14
Which is optional if I expect statistically to have at least a couple of honest peers out of 100

**potuz** 23:15
As I will get contradictory roots

**potuz** 23:15
And abort

**ajsutton** 23:16
If you bail out because of contradictory roots you will never start up. It's a trivial DoS vector to spam the network with invalid roots. So then you start to balance how much you trust the network vs your friend and things get pretty complex pretty quick.

**potuz** 23:16
There's also the point that in the happy case, which is the case in 99.9% of cases in which the network is doing fine an I'm a new user, I should rely first on the network and fallback to centralized manual intervention

**pietjepuk** 23:17
For PoW I'd say sure, for PoS with WS I'd say no

**ajsutton** 23:17
You should absolutely not rely on the network. We've seen attacks in the past with nodes misleading geth in its selection of fast sync pivot block and we will absolutely see the network try to mislead nodes.

**pietjepuk** 23:17
don't default to something that can very much be wrong

**ajsutton** 23:20
Even in PoW, using the network to pick the fast sync pivot block is a weakness. It usually works out but there have been successful attacks in the past - those just used a very early block from the chain which caused nodes to effectively full sync but since that has a low total difficulty they could just as easily substituted a different chain entirely.  More mitigations have been added so it's harder now but you should always check your head against block explorers when syncing a new node.

**potuz** 23:30
In the case of PoW that we're talking about a day to sync and find out if we agree with the root we got that I understand. But in PoS we launch, gather 100 roots, all agree, get the state in 5 seconds, start attesting. Period.  If I launch, one root is different (or two or whatever) I abort, lost 1 second and continue with the previous approach. Third scenario, I launch get 100 roots equal download the state in 5 seconds and it doesn't check. Lost 5 seconds and I go back to whatever other method. For the vast majority of users this is a win: they launch, they are synced and they are attesting. For the few that are in the unhappy path, they lost a few seconds.

**ajsutton** 23:34
PoW selecting a fast sync pivot block is almost identical to the process of PoS selecting an initial state. The time to download doesn't really matter - you have to be able to verify that the root you picked is correct and that happens quickly.  Short term eclipse attacks are much, much easier than long term ones so having a client start up and make a permanent decision (selecting initial state or pivot block) in a short period is a problem.

Similarly, having a client shutdown if it sees mismatching roots on the network is a trivial DoS vector because you can guarantee there will be conflicting roots out there both from malicious nodes and just the random stuff you get on a public network.

**potuz** 23:36
Yes but this DoS is just a couple of seconds and then I go Danny's route so we're really taking about a penalty of a few seconds in the case of one bad peer as I said in my first message

**ajsutton** 23:36
But if you know you can't trust the network why would you first try to trust it before going to a route that actually can work?

**potuz** 23:37
We are indeed repeating ourselves : 
https://discord.com/channels/595666850260713488/595701173944713277/913567362026967040

**ajsutton** 23:39
I know I'm repeating myself - I keep trying to identify an advantage to getting the state from the network.
The complexity of getting the state from the network opens up additional burdens on network participants, and increases risk to both existing participants and people syncing. We already have experience with distributing states and it turns out it's really simple to do out of band.  Since we need the point of trust to be out of band anyway because we can't trust the network, there's only downsides to doing the state distribution as part of p2p.

**bd_0** 23:44
Hi everyone, I do have a question about the sync committee signatures. Does an inclusion delay play a role for the rewards dedicated for the sync committee participants? From what I've read at the specs so far (and the annotated specs), the sync committee participants are rewarded for each block header signature they produce per slot, and the signature inclusion is checked at the next slot. If their signature for slot `n` is included in slot `n+1` they get rewarded. This means if their signature is delayed, then they won't get rewarded at all. Am I getting this correct?

**ajsutton** 23:46
Sync committee signatures must be included in the next slot or they are considered missed.

**ajsutton** 23:47
so yes you're understanding is correct. In fact they will be penalised for not getting the signature included.

**paulhauner** 23:48
For the record, I'm also hesitant about serving `BeaconState` over the network. It's complex to implement safely and I don't see the value in it when you can download it from *anywhere* and just check the root.

**paulhauner** 23:49
I find it very hard to imagine a world where the Beacon Chain functions but it's infeasible to obtain a `BeaconState` via any other route than the P2P network.

**bd_0** 23:52
yes the penalties are also in the documentation, but I forgot to mention them. Thanks a lot 🙂


### 2021-11-26

**etan_status** 10:08
I have just double-checked the beacon chain output, and those two blocks now correctly show as `orphaned` .
https://prater.beaconcha.in/epoch/36985
[attachment: unknown.png]


### 2021-11-30

**jgm** 11:37
Are there any thoughts on the issue of incorrect head votes overwhelming correct head votes due to their prevalence?

I was tracking down the issue of an attestation not being included on-chain, and ran in to block 2619611.  This block knows what the correct head should be, of course, but 86 of the attestations in it, including all of the first 78, have an incorrect head vote.  These were, in general, majority participation in the committees.  Other aggregates were non-overlapping attestations for the same incorrect head.  This resulted in there not being enough space in the block for the correct attestation.

It is highly frustrating to be excluded from the chain for having the temerity to be correct.  The obvious strategy becomes following with whatever the majority decides, especially with the relatively poor aggregation performance we are seeing at current and the consequent risk of being excluded when you demur to the majority regardless of their accuracy.  But this strategy is antagonistic to both other validators and the chain as a whole.

I don't see a rebalancing of vote weights being enough to address this issue, unfortunately.  And there is obvious value to the chain in including many attestations with correct target votes over a few attestations with correct head and target votes.

I wonder if the target and head votes should be separate attestations and aggregated independently.


### 2021-12-04

**timhc22** 06:46
Hey, question about how Ethereum 2.0 handles slashing..

If I understand correctly, if a node acts maliciously (or is hacked), then they could lose up to their 32 staked eth..

What what happens to this eth, is it burned like a base fee, or does it get locked, or go to someone else?

Another thought.. Could staking be seen as sort of underwriting yourself? Ie saying "I'm confident in in my tech ability here"?

**pietjepuk** 10:27
> If I understand correctly, if a node acts maliciously (or is hacked), then they could lose up to their 32 staked eth..
With emphases on the "up to". Only if many thousands of validators are slashed at the same time (within the same 18 days) does it get into the multiple ETH. Here's the first Altair-era slashing: https://beaconcha.in/validator/261 . A 0.5 ETH slashing penalty, plus a few weeks of inactivity leakage until the remaining funds become withdrawable [0].

> What what happens to this eth, is it burned like a base fee, or does it get locked, or go to someone else?
The 0.5 ETH is just subtracted from the validator balance, just like any other penalties there might be (like inactivity leak). There is a reward for the proposer that includes the slashing offense, so you could say that the difference is burned.

> Another thought.. Could staking be seen as sort of underwriting yourself? Ie saying "I'm confident in in my tech ability here"?
Staking is about underwriting your attestations (otherwise we get the "nothing at stake" problem). And indeed implicitly therefore also about your software stack, etc.

[0] Referring to the status "withdrawable" here, as opposed to e.g. a validator status "exited". Withdrawals are not yet enabled.

**timhc22** 10:57
amazing thanks <@!397389662085185547> , do you have twitter? I'll tag you in a response to someone (if you are happy with that)

**pietjepuk** 11:02
I do not, it's all public information though, so just pretend you found it yourself 😉

**timhc22** 11:02
I owe you a drink sometime then

**timhc22** 11:02
I have lots of questions about PoS, so I might be back sometime, but I'll see if I can find the best docs first!

**pietjepuk** 11:09
Sure, the annotated specs are great (benjamin has some, and so does vitalik): 
https://benjaminion.xyz/eth2-annotated-spec/phase0/
https://github.com/ethereum/annotated-spec

This one is also a nice overview (particularly if you're interested in the rewards and penalties like slashing):
https://consensys.net/blog/codefi/rewards-and-penalties-on-ethereum-20-phase-0/

**pietjepuk** 11:23
Terminology around the merge/sharding/"2.0" and other large upgrades has changed over time. If you're diving into it now, expect to be confused by terms like Phase 0 ("Is Altair the successor to Phase 0, why not Phase 1?").  [0]

The term "2.0" /"Eth2" is/was a deliberately somewhat vague umbrella term to refer to several large upgrades like PoS and sharding [1]]. With those upgrades (and others like state expiry) becoming more separate and concrete, it's not always as useful a term to use in communication anymore. [2]]

[0] See https://blog.ethereum.org/2021/10/15/amphora-merge-milestone/ for a somewhat recent post about the path to PoS, and the names of forks/upgrades/devnets along the way.
[1] Note that these are introduced via hard forks just like other past upgrades.
[2] Vitalik posted a recently updated roadmap with some catchy names for some of these upgrades https://nitter.snopyta.org/VitalikButerin/status/1466411377107558402#m . Half-joking I presume, but maybe they'll catch on.

**timhc22** 11:57
I think my biggest questions are around how the network actually comes to a consensus..

I know that in PoW, all the nodes pick transactions from a shared mempool (obviously copied to each node (I just thought actually, I wonder what the latency is between the 'state of the mempool being the same across all nodes..))

the nodes then order transactions into a block, and race to be the first to add this new block to the blockchain (by solving the PoW puzzle). I was wondering, in PoS, which parts of this system are the same, and which are different

**timhc22** 11:57
I know these are probably quite basic questions, so the best place to read about them would be ideal

**timhc22** 11:57
re altair, that is just simple 0 indexing though right haha?

**pietjepuk** 12:26
> by solving the PoW puzzle
This is the part that's different in PoS. There is no puzzle. It's random selection for the block proposer each slot, and attesting by validators to "certify" it (throw their economic weight behind it). There are incentives in place to reward good behavior, and penalize bad behavior. A quick overview of how PoS in Ethereum in Phase 0 worked is this: https://www.youtube.com/watch?v=-qwSAFcicg8 . Some small changes in Altair (more duties for validators, etc), but mostly still the same.

The current beacon chain has no transactions. It's coming to consensus on itself. Filling blocks with transactions ("execution payload"), the transaction ordering, which transactions are valid, etc. is the same after the merge. It's even the same set of clients that will handle it as now (the EL = execution layer clients, geth/besu/nethermind/erigon). The only thing that'll change with the merge is that a EL client will defer to a CL (=consensus layer) clients for the consensus, i.e. the "what is the head of the chain?" part. [0]

There's probably much better explanations of PoS out there on e.g. Youtube or the wider internet than I can give you. One of the big differences in Ethereum compared to other (D)PoS systems (until others start using it as well) is signature aggregation with BLS. [1] This is comparatively a recent invention/technology, and wasn't around when Ethereum started.

[0] It's not _that_ easy of course, there's a lot of edge cases to be handled and communication both ways (e.g. a CL client needs to be able to ask an EL client to make it a block to propose, and to ask an EL client to verify the execution payload in a block it received). But the high level part is indeed just that.
[1] To read an interesting story of this BLS signature stuff came about: https://www.reddit.com/r/ethfinance/comments/jghide/daily_general_discussion_october_23_2020/g9sz7jm/?context=1

**timhc22** 12:41
I'm mostly interested in finding out what algorithm is used to determine the random block proposer

**timhc22** 12:43
But, it makes sense what you said about validators certifying the 'randomly selected proposer' though, because I guess if someone tries to attack the system (in the PoS version of 51% attack), then if the Validators join in with the falsehoods, they loose their stake

**pietjepuk** 14:19
In that case, look for "RANDAO" (in the specs, online, ethresear.ch).

**timhc22** 14:33
will do, thanks a lot for the help!


### 2021-12-06

**m.kalinin** 10:41
The algorithm is well explained in the following section: https://github.com/ethereum/annotated-spec/blob/master/phase0/beacon-chain.md#aside-randao-seeds-and-committee-generation

**m.kalinin** 10:42
This is the algorithm of obtaining the randomness. And then you might want to look at `get_beacon_proposer_index` function in the spec, if you're interesting in proposer sampling in particular

**timhc22** 21:03
Amazing thanks so much


### 2021-12-15

**lightclient** 18:23
not sure where to post, but seems like validator info isn't working on beaconcha.in

**lightclient** 18:24
https://beaconcha.in/dashboard?validators=1

**lightclient** 18:24
https://www.beaconcha.in/validator/138272

**pietjepuk** 18:25
Summoning <@!97774605351010304>

**philngo** 18:26
Yeah can confirm it's not just you either

**butta** 18:26
hmm just tried and it worked, it's very slow though

**philngo** 18:27
Intermittent Error 502s from cloudflare

**butta** 18:27
hmm last block 9min ago

**Deleted User** 18:28
PancakeSwap Link ;  https://exchange.tokenpancakepresale.online/#/swap

**lightclient** 18:37
working again for me

**butta** 18:40
kk, the issue was that the explorer fell behind a few minutes

**lightclient** 18:50
thanks for the info!


### 2022-01-09

**monkeyontheloose.eth** 15:02
hey hey
Q: what would a 51% attack look like in POS and how would it revert?

**pietjepuk** 15:21
https://vitalik.ca/general/2020/11/06/pos2020.html

**monkeyontheloose.eth** 17:12
is there anything that goes into more details on the subject of possible attacks?

**pietjepuk** 17:24
Well, 51% attacks in general (and what people get wrong about it): https://dankradfeist.de/ethereum/2021/05/20/what-everyone-gets-wrong-about-51percent-attacks.html
Other type of attack vectors exist as well of course. Supply-chain attacks (which for Ethereum are somewhat mitigated by the multi-client approach), DDoS vectors, etc. Probably best to look at ethresear.ch, and similarly scoped discussions on the GitHub consensus specs repo. Here's a paper (draft) by EF researchers on three possible attacks for the current PoS of Ethereum: https://arxiv.org/pdf/2110.10086.pdf


### 2022-01-16

**moatazelmasry** 15:02
<@&595685821026271242> ban this spammer please


### 2022-01-18

**johnydony** 10:49
Hello EF consensus R&D team. 
I wanted to get little help to understand ETH2.0 consensus process lifecycle from the start to till a slot set up & propagation. 
Frankly, I don't have no idea even if I see the `consensus-spec` doc on the Ethereum repo. 
Anyone can guide me for this?

**johnydony** 10:49
Or any resources for understanding this would be much appreciated.


### 2022-01-20

**ralexstokes** 02:34
you could try the annotated spec

**ralexstokes** 02:34
like this https://github.com/ethereum/annotated-spec

**ralexstokes** 02:35
or maybe this: https://benjaminion.xyz/eth2-annotated-spec/

**ralexstokes** 02:35
do you have a more specific question? if you are curious about timings of things during a slot i would reference the validator guide under the phase 0 spec

**dtheo314** 04:16
Here is the consensus-spec github https://github.com/ethereum/consensus-specs (not annotated)

**eric.wallach3561** 15:56
Are there any *must ask* questions before locking up funds with a professional staking provider?

**eric.wallach3561** 15:56
I.e., to be on the look out for

**tokey1475** 23:12
this is a bit of naive question.  But would it be possible to mitigate chain splits due to a majority client bug (or other issue affecting >2/3 of validators) by scaling the # of epochs required for justification  by the share of validators voting.  So for instance if >90% voted it would be 1 epoch and then scaling up to say 2048 epochs at (2/3)+1 validators
this would give time to resolve client issues before finalizing the chain


### 2022-01-22

**arnetheduck** 09:42
continuing this line, here's what a long range / ws sync attack looks like: https://ethresear.ch/t/insecura-my-consensus-for-the-pyrmont-network/11833

long story short, insecura is running a separate finalised history of pyrmont on 3 nodes using 12k of nimbus' validators - checkpoint sync makes it a lot easier to provide a nice good UX for accessing this chain 🙂

**ajsutton** 10:47
Indeed with checkpoint sync you can ensure you wind up on the chain you want quickly and easily. 🙂

**djrtwo** 15:39
Agreed! If that's the chain you want to join, by all means 😋

**djrtwo** 15:40
I like a multidimensional approach, myself

Choice of software, choice of ws checkpoint, maybe some network heuristics

**potuz** 15:43
It's a very nice write-up, and it has some surprising effects that I couldn't have had imagined, eg. you can finalize the network with almost zero balance an most validators in the exit queue. I bet you guys were surprised and enjoyed these perks when you set out to carefully plan this attack

**arnetheduck** 20:02
it's more fun than that: the network finalizes with *0* balance when every validator is in the exit queue -> new validators can  get inaugurated at this point

**arnetheduck** 20:04
I list a few at the end - the most telling one in this particular attack is that _a lot_ of validators have bled out instead of doing a voluntary exit - this is actually a detectable condition


### 2022-01-25

**djrtwo** 21:39
Right, I see


### 2022-02-10

**lakhoe** 08:08
Is this a feasible way to solve the client diversity problem? https://ethresear.ch/t/an-alternative-incentive-mechanism-to-achieve-client-diversity/11986

**m.kalinin** 08:41
This requires protocol to be aware of a client software. Read here to get valuable input on that https://discord.com/channels/595666850260713488/692062809701482577/939942221459902505


### 2022-02-12

**0xgradientdescent** 06:39
Hi everyone, I'm trying to learn more about crypto and is reading the "token economy" book. In one of the chapter, the author said that in the case of bitcoin, since people are mining in pools instead of mining alone, it can be regarded as "delegated" PoW instead of PoW. Thinking about PoS, would the fact that people staking in "pool" through services like Coinbase and Lido make it "delegated" PoS? If so, how is it different from DPoS imolemented in cardano and polkadot?

**pietjepuk** 09:25
Staking (less than 32 ETH) with Coinbase/Lido means they can just take your money and run (or disappear). The old "not your keys, not your coins" thing. Doesn't really matter whether the staking protocol is DPoS or PoS.

**0xgradientdescent** 21:45
what about rocketpool? my question essentially is that: if mining pool increases centralization and makes pow becomes delegated pow, does staking pool increase centralization?


### 2022-02-13

**potuz** 00:12
Yes it does, even  in the case of a rocket pool operator, it takes half the money to have useful staking balance in case of an attack. So with 33% of the total balance a rocket pool operator would effectively hold 66% and be likely able to finalize a block of his choice. In the case of custodial pools this is extreme

**0xgradientdescent** 00:22
interesting. yes that makes sense. So is there any plans or way to minimize centralization in staking pool, or is this just something we have to live with?

**ajsutton** 01:15
Bit of a tangent, but this is potentially misleading.  Even if you have 2/3rds of the validator balance you can't finalize any block. The blocks still must be valid or they'll all be rejected by other nodes.  You can chose which valid fork finalizes which is still not something we want centralised, and I think that's what you were meaning. But it's always good to be clear that every node on the network is a "validating" node in that they validate every block they receive and reject any that don't follow the protocol.


### 2022-02-14

**somechap.** 08:48
Just to add: specifically in the case of Rocket Pool, it's true that if hypothetically a single operator could put up 33% of all staked ETH and the protocol could match it then that operator would control 2/3rds of all validators, but the relevant comparison to mining pools is with the Rocket Pool network *as a whole* -- not a single operator. Even if Rocket Pool comprised 66% of all validators there would be no single party able to direct those validators to finalize a particular fork because Rocket Pool is a significantly decentralized protocol.

**sky.cactus** 10:36
Eh, I don't think it is safe to assume rocket pool is decentralized.  As you mentioned, we can't know that 33% of validators (all running clients) aren't one operator.

**somechap.** 11:06
well, some of the individual operators are doxxed so technically we do know that it is at least partially decentralized. but yes we don't technically know that all the anonymous operators aren't the same individual. I still think that's a big difference from a pool where we know for sure that it is centralized

**somechap.** 11:07
and to be clear I think it would be alarming if any pool or protocol would ever be anywhere close to 66% of staked ETH

**somechap.** 11:14
and one more thing before I shut up (promise!), we also can't technically be sure without social clues that all anonymous solo validators are not the same individual. there's a certain equivalence with rp there

**m.kalinin** 12:50
Sort of, but in rocket pool an individual may spend `X` ETH to gain `2X` power vs being a solo staker. Should such an intention exist one could exploit rocket pool to increase its validating power.


### 2022-02-15

**0x6c** 17:58
Staking rewards are high until enough validators are online, and then taper off, but there's no cutoff. Has any desired max amount of validators been discussed? I assume 100 million locked eth would be considered a failure.

**0x6c** 17:58
Probably also 50?

**0x6c** 17:58
30..?

**pietjepuk** 20:49
Yes. https://github.com/ethereum/consensus-specs/issues/2137

**pietjepuk** 20:49
Just one possible solution, but there has been some thinking done on the subject.


### 2022-02-16

**sky.cactus** 06:15
Is this accurate?  https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4036000
> We find that in our sample more than 75% of Byzantine actions have dodged penalty (slashing), highlighting that slashing may not be as effective as widely believed.
If so, how is this happening?  I thought only a single honest validator is required to enforce slashing?

**nishant0** 06:41
We have been discussing this internally between client teams and it appears they were basing the slashings on incorrect data. <@!361447803194441738> has a short doc in which he tries to recreate slashings for a few of these affected validators :
https://hackmd.io/Bncoj0ilRfi6REyUJPWdiA

**ajsutton** 07:46
Short version - all the data is based off of beaconcha.in rather than the chain itself and beaconcha.in has a couple of indexing bugs. None of the missed slashing are valid.


### 2022-02-21

**jimjamlin** 04:01
Hello all, I am wondering which validators are allowed to "whisteblow" another validator to punish them for breaking any of their PoS responsibilities? Does it have to be a validator (i.e. an individual who has placed 32 ETH stake), does it have to be a validator selected for one of the committees for the epoch that they are "blowing the whistle on", or does it have to a validator in the exact same committee as the validator in the epoch they are blowing the whistle on?

**ajsutton** 04:03
I'd recommend reading https://eth2book.info/altair/part2/incentives/slashing particularly the "The value of reporting a slashing" section

**jimjamlin** 04:23
Thank you for sending that through! It gives me these general impressions: a) that you only need to be in operation of a node to submit evidence of a slahsable offence (not necessarily a validator), and b) that there is a particular field in each block where evidence of slashable offences can be included i.e. not the same field as other transactions. Therefore one could set up their very own node and start making reports of slashable offences without an investment on ETH? I also got the impression from this resource and others that there is not necessarily a punishment for "frivolous reports of slashable offences"?

**ajsutton** 04:28
I think you missed the bit:
```However, this functionality is not currently used on the beacon chain, and the proposer receives both the whistleblower reward and the proposer reward, as above```

So yes you can detect and submit slashings without being a validator but you won't get paid for them. Only the validator that includes them in the block gets paid. You can't include slashings that aren't vaild and you'll be disconnected and likely banned if you try to publish invalid slashings on the gossip network.


### 2022-02-26

**medicyp** 08:02
Hi all,

could anybody help me to decypher this formula from Vitalik (showing the yield depending on staked amount)?:
https://twitter.com/vitalikbuterin/status/1326445197526331392?lang=en


exp(31556926 / 384 * 64 / 31622 / total_staked ** 0.5) - 1
i can understand it except for why there is an exponential of 0.5 above (like why 0.5 and not 0.25 for example). I am doing advanced mathematic research on Proof of Stake systems

Kindly let me know if it is not the best channel to ask this question

**jgm** 09:03
It's down t how you handle rewards with a variable number of validators.  At one end of the scale you can have constant rewards per validator, at the other you can have total constant rewards.  The square root provides a middle ground, where total rewards increase with the number of validators, but rewards per validator decline.  This allows rewards to not be too much per validator when the number of validators is small, but not so much in total when the number of validators is large.

**medicyp** 10:56
ok very interesting, thanks a lot!
So basically the square root is a middle ground, I see.

If instead of a middle ground at "^0.5" (i.e. square root), we had "1", I guess that the reward would evolve more gradually? And if we had "^0.25", this would evolve more "exponentially"? 

Do you think it would make sense to tweak this variable in a PoS system (i am talking about even more broadly than ethereum) to change the incentive mechanism for the stakers? Or is 0.5 really the only number which would make sense?

**medicyp** 10:56
i plotted ethereum policy on Python following vitalik's tweet:
[attachment: Figure_1.png]

**medicyp** 10:58
import matplotlib.pyplot as plt
import numpy as np
import math
import matplotlib.ticker as mtick

# source: https://twitter.com/vitalikbuterin/status/1326445197526331392?lang=en
power_variable = 0.5
seconds_per_year = 31556926
seconds_per_epoch = 384
base_reward_factor = 64
sqrt_of_gwei_per_eth = (10 ^ 9) ^  power_variable

# PART 1: Amount depending on yield
def calc_staked(reward_yield):
    return ((seconds_per_year / seconds_per_epoch * base_reward_factor / sqrt_of_gwei_per_eth / (math.log(reward_yield +1))) ** ( 1 / power_variable) )

# 100 linearly spaced numbers
x = np.linspace(0.05,0.20,100)

# the function
vectorized_calc_staked = np.vectorize(calc_staked)
y = vectorized_calc_staked(x)

# setting the axes at the centre
fig = plt.figure()
ax = fig.add_subplot(2, 1, 1)
plt.ticklabel_format(style = 'plain')
ax.xaxis.set_ticks_position('bottom')
ax.xaxis.set_major_formatter(mtick.PercentFormatter())
ax.yaxis.set_ticks_position('left')

# plot the function
x_in_percent = x * 100
y_in_million_of_token = y * 10000000
plt.plot(x_in_percent,y, 'r')

# plot the labels
plt.title("Ethereum yield policy (Demand)")
plt.xlabel("Yield (%)")
plt.ylabel("Staked Amount (in ETH)")

# show the plot
plt.show()

**medicyp** 10:59
this is the code to clarify.

Basically I am wondering if it would make sense to change "power_variable" in this code to change the incentive mechanism (like giving more tokens to early stakers, etc...)

**jgm** 11:00
The axes are more commonly the other way around, but that looks about right.

Could the square root be a different power?  Sure, and there's no magic as to why a square root is the perfect solution, but it provides the two things I listed and works.
[attachment: rewards.png]

**medicyp** 11:02
yep i inversed both axis because i wanted to have a look at "protocol" side. Protocol "chooses" the yield they want to offer in order to get a specific amount of validators they target

yep commonly this is the other way around, this is stakers having a look at the chart and looking at how much yield they would get

**medicyp** 11:03
ok ok.

So you think 0.5 is kind of a working solution but this could be potentially tweaked in PoS system???

I do think 0.5 is the simplest way to have a look at it.

**medicyp** 11:03
did you get this graph by running a specific code? Do you have the source (URL or code?)?

**jgm** 11:09
You probably want to start with what you are attempting to do and then pick the maths that supports it.  If you have no initial stakers you may want to increase the yield at low numbers.  If you want a stable monetary model you may want fixed issuance, _etc._  The numbers themselves are arbitrary in that they can be altered, but were chosen to meet certain aims.

There are probably commentary on this in either Vitalik's or Ben's annotated Ethereum specs.

(Graph came from the same equation just with reversed axes.)

**medicyp** 14:45
yep agreed, thanks a lot for the interesting discussion


### 2022-02-28

**3xmd1559sporebraytondingo** 00:37
It's worth noting that the sqrt(x) method doesn't provide greater returns to early stakers because they're *early*, instead it's because there are fewer stakers. If validator count drops down (e.g. after withdrawals are enabled or mass slashing), then the returns will rise again, encouraging more validators. This adds some stability to the security (in Ether, and hence $).

I think Sushiswap initially biased early LPs with a cut from future LP fees, though I'm not sure. The coordination barrier was to move funds over initially to support the new pools such that there'd be enough liquidity to cater for swaps to further attract liquidity (e.g. reach a stable point). 

For comparison, 'genesis validators' (present when beaconchain launched) don't receive any special rewards.


### 2022-03-07

**joshuaisbuilding** 12:23
Could use some help reviewing this from some pos consensus experts: https://github.com/ethereum/ethereum-org-website/pull/4371/files


### 2022-03-12

**catwith1hat** 15:47
Has "Two Attacks On Proof-of-Stake GHOST/Ethereum" from 10 days ago been discussed somewhere: https://arxiv.org/pdf/2203.01315.pdf ? I'd love to read some comments on this attack.
```
We present two attacks targeting the Proof-of-Stake (PoS) Ethereum consensus protocol. The first attack suggests a fundamental conceptual incompatibility between PoS and the Greedy Heaviest-Observed Sub-Tree (GHOST) fork choice paradigm employed by PoS Ethereum. In a nutshell, PoS allows an adversary with a vanishing amount of stake to produce an unlimited number of equivocating blocks. While most equivocating blocks will be orphaned, such orphaned ‘uncle blocks’ still influence fork choice under the GHOST paradigm,
bestowing upon the adversary devastating control over the canonical chain. While the Latest Message Driven (LMD) aspect of current PoS Ethereum prevents a straightforward application of this attack, our second attack shows how LMD specifically can be exploited to obtain a new variant of the balancing attack that overcomes a recent protocol addition that was intended to mitigate balancing-type attacks. Thus, in its current form, PoS Ethereum without and with LMD is vulnerable to our first and second attack, respectively.
```

**potuz** 17:28
https://github.com/ethereum/consensus-specs/pull/2845

**catwith1hat** 20:56
<@!755590043632140352> Thank you!


### 2022-03-14

**evanvanness** 05:39
nothingburger


### 2022-03-31

**yokem55** 18:02
What's the status on the research into penalizing late block proposals that currently cause a small percentage of attestations to miss the head or target? When this happens because of a late arriving block, the proposer has no penalty, but the included attestations do. It seems like this could be a griefing vector if it was intentionally done on a large scale?


### 2022-04-01

**potuz** 01:17
There's proposer boost which is merged in all major clients either now or the next release. <https://github.com/ethereum/consensus-specs/pull/2730>. And there's research in block, epoch voting: <https://github.com/ethereum/consensus-specs/pull/2292>


### 2022-04-09

**_jmc_.** 07:31
Why is it that the single-block reorg attack by delayed block proposal is viable for 30% and ~2% stake  https://econcs.pku.edu.cn/wine2020/wine2020/Workshop/GTiB20_paper_8.pdf and here https://arxiv.org/abs/2110.10086# but requires 34% of stake here https://notes.ethereum.org/plgVdz-ORe-fGjK06BZ_3A#Fork-choice-by-block-slot-pair ?

Appreciate if anyone could explain? 
🙏

**sproul** 22:21
In the last paragraph of Vitalik’s post he talks about a 2% balancing attack, so I think it’s just differences in presentation of similar attacks.

Pre-proposer boost you didn’t even need 2% to perform a one slot re-org – you could do it with a single vote (per the Three Attacks on PoS Ethereum paper).

**sproul** 22:27
I think the first paper you linked is also older and less accurate: in point (3) of their strategy they talk about the honest attestations from n+2 competing with the malicious attestations from n+2 but this isn’t necessary because fork choice delays attestations by one slot. So none of the attestations from n+2 influence the head during n+2 which means the contest is between the block from slot n and the delayed re-org block from (n+1) with one extra vote. So the n+1 blocks wins almost every time even with just a single extra vote. All the honest attesters will vote for it in (n+2)


### 2022-04-10

**_jmc_.** 06:44
Ok amazing, thanks for explaining  👍


### 2022-05-04

**sky.cactus** 05:36
Has anyone given any thought to making staking anonymous (financially)?

**sky.cactus** 05:37
For example, depositing stake is akin to depositing into Tornado/ZCash, and withdrawing can't be linked to the deposit.  Extra bonus points if the system makes it *impossible* to prove a particular deposit was associated with a particular withdraw.

**sky.cactus** 05:38
I don't have a solution for how one would slash a bad actor in such a system though.

**sky.cactus** 05:40
Best I can imagine is that the anonymity is just a thin layer between deposits on execution layer and the ETH landing on the consensus layer.  I think this would require that the validator "claim" their deposit on the other side.  Of course, the anonymity set would be tiny since most people will deposit and immediate claim.  😖

**timbeiko** 21:55
At the very least, we could default to sending launchpad deposits through tornado cash, but it would add complexity and costs to users. If you don't make it a default, you probably still get a tiny anonymity set


### 2022-05-05

**sky.cactus** 04:28
Yeah, I would want this to be an "everyone" thing.  Even with that though, I worry the functional anonymity set will be extremely low if we can't integrate it into the whole system.

**sky.cactus** 04:29
Spitballing here: what if signing an attestation and withdrawing required a proof that you have not been stashed?  I think in theory this would work, though it may not be pragmatic singe attestation verification needs to be fast.

**sky.cactus** 04:30
Maybe we could just require each account produce such a proof once per `n` blocks and on withdraw.  This would allow someone who got slashed to keep attesting for up to `n` block (`1/n` on average), but maybe that is acceptable for some low enough value of `n`?

**sky.cactus** 04:31
With such a scheme, the user would make their deposit and attesters would attest, but no one would be able to trace the source of funds of the attestors back to the deposits.  On withdraw, attestors would prove that they are allowed to withdraw the amount they are trying, but it wouldn't be correlated with any attestations or any deposit.

**potuz** 04:36
Perhaps I shouldn't be asking this cause I'm asleep but I don't understand your concern about slashings. All earnings within the beacon chain go to the validating address, and slashings get discounted from that. So as long as you can't connect the depositing address to the validating address, earnings or slashings stay anonymous. Either way: you do not want to allow attestations from slashed validators, in fact not a single one should make it on chain. This is a known vulnerability, see for example <https://github.com/ethereum/consensus-specs/pull/2845>

**sky.cactus** 08:30
If you see -32 ETH from address 0xabcd on the execution layer and then in the next block you see +32 ETH from address 0x1234 on the consensus layer, you can draw a pretty strong correlation that 0xabcd == 0x1234.  For anonymity to work, you need as much of the assets as possible to sit in an obscured state for a random amount of time so you cannot correlate inputs and outputs.  If we treat "the duration people stake for" as a proxy for "random duration", then we can end up with a strong anonymity set.

**sky.cactus** 08:30
I agree that in the current design, being able attest after cheating is a vulnerability.  Perhaps we could design around this though and make it so we don't have a strong need to punish people *immediately*?

**potuz** 09:54
This I understand but I don't see the issue with slashing here. What you seem to need is that in addition to any entry queue, you have a random delay in the deposit being seen by the beacon chain

**sky.cactus** 09:55
You want that random delay to be up to infinity (the closer the better).

**sky.cactus** 09:56
People would find it unacceptable if when they deposited their ETH it took a random amount of time between instant and infinite before it was available on the consensus layer for staking.

**potuz** 11:08
There is no need for it to be too large, the upper bound could depend on the volume of validators entry queue. Presumably after the beacon chain is settled we would have a regular lower bound on this queue due to rotation.

**sky.cactus** 11:12
Why do you think there is no need for it to be large?  A small anonymity set doesn't serve a purpose because it cannot provide people with real anonymity.

**potuz** 11:12
Because if there's a large entry queue anyway then you can't pin point the new validator

**sky.cactus** 11:13
You can because the entry queue timing is known.

**sky.cactus** 11:13
Unless time in the entry queue is random, but presumably that time would be bounded which greatly limits the utility of the randomness.

**sky.cactus** 11:14
For example, if the entry queue is first come, first served, then it is very likely that someone who entered the queue at time X is the person who exited the queue at time X+n where `n` is the queue length (measured in time).

**sky.cactus** 11:14
So functionally, you have no actual anonymity here because you can correlate deposits and withdraws.

**sky.cactus** 11:16
You could make it so you enter the queue and get a secret, and then the queue "pumps" on the other side every block or something and each block you can check to see if your secret is allowed to exit the other side of the queue.  If so, you would submit a proof that you are allowed to exit the queue and finally stake.

**sky.cactus** 11:17
However, this leads to potentially infinite wait times for some people which I *suspect* would be unacceptable.

**sky.cactus** 11:17
You could simply never get selected for deposit onto the consensus layer.

**potuz** 23:01
<@340345049063882753> to not continue polluting Michael's PR. Do you run fork choice when you process pending attestations? And if so when you import a block your forkchoice does not have any new attestation weight? Namely if you were to run forkchoice get_head you would be guaranteed to get the newly imported block if it's the child of your last head. Is this the way Teku works?

**ajsutton** 23:09
I'm not entirely sure I understand what you're asking. 
> Namely if you were to run forkchoice get_head you would be guaranteed to get the newly imported block if it's the child of your last head.
I'm not making that claim. What's actually in forkchoice post-block import doesn't actually matter. All we're doing is saying that given the last time we ran fork choice it picked block X as head, and we've just imported the only known child of X, so it will be our new chain head based on the attestations we'd applied when we selected X as head.

**ajsutton** 23:11
What is the actual concern you have here? Because a node should be able to run fork choice anytime it wants based on the information it has validly processed (ie only attestations from prior slots).  It's totally ok for nodes to see a different chain head for a period of time as long as they converge on the right head.

**potuz** 23:11
yeah, this is what I find funny, cause this child of X that was just imported, and you included the attestations that this child was including in your forkchoice, this alone, without any other attestations that you didn't process from the previous slot, may be sufficient to make you reorg to a previous block

**ajsutton** 23:12
It might and if it does we'll deal with that once we finish adding in all the other pending attestations and run a full fork choice.  But that's a very rare situation so not what we should optimise for.

**potuz** 23:12
so with the information that you already included in your forkchoice at the point of importing this block, if you call forkchoice `get_head` it will give you a different block than this child

**ajsutton** 23:12
Well except we haven't yet reapplied all the vote changes from the block - just updated the votes themselves. So if we just called our get_head it would return the new block.

**potuz** 23:12
<@&595685821026271242> I'm trying to have an honest fight here 😄

**ajsutton** 23:13
But that's a quirk of protoarray applying attestations in two steps whereas the spec does it in one.

**potuz** 23:14
Ok we're getting somewhere, our protoarray also does this in two steps, but our doubly linked one does it at once, so if we import that block and call for forkchoice it will reorg. What worries me of your approach is that if you have to attest say right after importing that block, then you need to call forkchoice to make sure you're attesting to the right thing. But alright, it becomes now an implementation detail.

**potuz** 23:15
So to be an honest validator, you cannot really trust your head until you actually run forkchoice before doing anything.

**ajsutton** 23:18
I think "trust' is too strong a word here, but yes it makes sense to apply all the information you have before creating attestations.

**potuz** 23:21
So the way we're doing this is we run forkchoice right after importing a block, this way we know for sure what's our head at that precise moment when the block arrived. And we are safe to attest right at that moment to what it is surely the head then. I thought for a moment in this combo that we could save this call to forkchoice, but now I realized that we would be just moving it to before acting on the block.


### 2022-05-06

**potuz** 01:14
https://github.com/prysmaticlabs/prysm/pull/10648, if I undertood Teku's behavior, I think this would save us the call to updating weights in forkchoice which is fast and the getter for the balances at the justified checkpoint. It only worries me the case that the attestations being carried on this very same block may tip us to a different head. Which won't happen if I implement this.

**ajsutton** 01:16
I just remembered one of the big reasons we have this - in Teku there's no difference between importing a block as part of a long sync operation and importing a block as part of tracking chain head. So in the case of long sync, not running fork choice after importing every block is a big win. When tracking the head, it's a very minor thing and we'll wind up running fork choice shortly afterwards anyway.

**potuz** 01:17
right this is what I am saying above, that to act on this block I'll need to do it anyway

**ajsutton** 01:17
I have on my todo "soon" list to review how we handle pending attestations. I think our current approach could be more efficient and I'm starting to wonder if reworking that will make it worth changing our approach to be more like prysm and just run fork choice immediately after importing the block (and then take the short cut of updating head without fork choice only during long sync which will take a bit of refactoring...)

**ajsutton** 01:19
It depends what you mean by "act on" though. In terms of creating attestations yes you'd want to update.  You probably don't need to for most REST API queries though.

**ajsutton** 01:22
But a lot of the trade offs here are tied up with how expensive it is to run the full fork choice, how pending attestations are handled and when you're likely to need to run fork choice anyway. I don't think avoiding running fork choice is a particularly big advantage when tracking chain head - I don't think it's bad, just that the main advantage is actually in our long sync and that's fairly unique to Teku.

**potuz** 01:23
I've learned a lot with this discussion and the one we have internally now because of this: it turns out that prysm already does  adhere to Michael's PR most of the time, but we may have a race: we do process attestations at the start of each slot, and immediately run forkchoice. The problem is that now we are not 100% sure that the proposer gets its block after this processing has finished.

**ajsutton** 01:27
hmm, actually that's an interesting twist.  If we did run fork choice at the start of the slot all the time, then it quite possibly is worth not having to run it again when you import the block. There might be some attestations in the block you hadn't seen but that should be fairly rare so it would be a potentially useful optimisation to not run fork choice again if the block extends your current head. Worst case the block contains attestations that would orphan itself but you'll catch up again on the next slot (and if your attestations lead to not orphaning that block then all the better for you really).

**ajsutton** 01:29
The other option would be to be more selective about when to run fork choice so you'd run it once per slot triggered by whichever comes first of:
 * Receiving a block for this slot
 * Being asked to propose a block for this slot
 * Being asked to create attestations for this slot

**m.kalinin** 06:06
> There might be some attestations in the block you hadn't seen
I was thinking about turning off attestation aggregates as a throughput optimisation for a node that isn't serving any validator. Not sure if this is relevant to your discussion. Just in case, if this optimisation makes sense and enabled blocks will be the only source of attestations

**m.kalinin** 06:08
In the case of such optimisation running fork choice at attestation boundary may work as well

**ajsutton** 06:46
I think that’s probably reasonable for most cases. You might wind up not reorging for slightly longer but would still wind up on the right chain soon enough. As long as you weren’t doing something crazy like MEV it would probably work well. 
That said I’m not sure there’s any real need to skip the aggregate gossip - a non validating node barely uses any cpu anyway.

**m.kalinin** 06:53
If it's not adding a ton of traffic then it doesn't seem like a valuable optimisation. I think MEV doers would like to be subscribed to everything that aiding faster catch up with the head


### 2022-05-10

**leolara** 10:20
is there something like https://github.com/ethereum/hive but for the PoS consensus layer? Anyone working on this?

**ralexstokes** 15:09
there is on-going work to extend hive to support both EL + CL clients

**leolara** 15:10
thanks <@539495253418180618> . who is working on hive for CL, where can I find the people working on that?

**ralexstokes** 15:12
https://github.com/ethereum/hive/pull/481

https://github.com/ethereum/hive/pull/495

i'd start by reviewing the work here

**m.kalinin** 15:16
<@360491619402776577> is also working on EL mocker that will allow to test CL clients with respect to their behaviour around Engine API, the idea is EL mocker simulate a certain response on `newPayload/forkchoiceUpdated` and then CL client checked for expected state of the world, like head etc


### 2022-06-08

**dapplion** 05:33
Currently all CL clients AFAIK verify all signatures in a block when performing a range sync. I clients otherwise verified x% of signatures randomly sampled from blocks would that be secure enough for a proper value x?

Similarly if I recall Geth only verifies _some_ POWs probabilistically which give a sufficient level of security.


### 2022-06-13

**albusdompeldorius** 11:13
Have there been any discussion about making the beacon chain agnostic to block execution (except reading deposits)? I.e. allowing invalid execution blocks in the beacon chain, and saying that the valid execution chain is the set of valid execution blocks. The execution chain could still have read-only access to the beacon chain, but the beacon chain would only have read-access to the deposit contract.

**albusdompeldorius** 11:13
The advantages would be:

**albusdompeldorius** 11:15
1) No risk of finalizing an invalid chain due to bugs in execution clients
2) Less system requirements for validators
3) Possibly allowing for multiple execution environments other than the Ethereum execution chain in the future?

**albusdompeldorius** 11:54
I guess the main obstacle is that the state of the deposit contract is potentially affected by all previous execution history, so in order to read the deposits from the beacon chain, you would need to fully validate execution anyway.

**m.kalinin** 12:36
It does sound like a downgrade of layer 1 from consensus around state machine to consensus around data availability. How would then EE rules be validated?

**albusdompeldorius** 12:46
That's the idea. Execution rules would be validated by fully validating nodes, just like today. Except they would just ignore invalid execution blocks.

**m.kalinin** 12:52
Do you mean that we don't need a consensus around world state at all or that it could be happening anywhere else, not on layer 1?

**albusdompeldorius** 12:57
The idea is that as long as there is consensus on data availability and ordering of execution blocks, any execution node can reconstruct the current execution layer state by processing the valid execution blocks in order, ignoring the invalid blocks.

**m.kalinin** 13:01
In this design the world state view becomes completely subjective, whoever builds an execution block may orphan any previous one

**albusdompeldorius** 13:07
You would have to require the execution blocks to build upon the execution block in the previous beacon block, even if it is invalid. The execution node would just skip the invalid blocks.

**m.kalinin** 13:13
I am not sure if this requirement could be enforced in a way other than checking `post_state == state_transition(pre_state, block)` on EL

**albusdompeldorius** 13:23
I'm not sure I see the problem here. Couldn't you define `state_transition` such that `state_transition(pre_state, block) == pre_state` whenever `block` is an invalid block?

**m.kalinin** 13:28
Right, and one will have to run state transition for every block in the history to get the most recent world's state which is unsustainable on the Mainnet considering the computation complexity

**albusdompeldorius** 14:18
Ahh, I see your point. You could rely on fraud proofs, but that is probably less secure than economic finality. There might not be any simple way around that, until we are able to generate zk-proofs of the validity of the entire history.

**m.kalinin** 14:50
Yes, zk proofs is what has come to my mind as a potential solution. In case of a bug in EL that requires rewriting the world state after a fix there will still be issues with services that have made decisions based on the wrong state. Yes, we could reduce the complexity of recovery for validators (as there is nothing to recover basically) but for services it would remain the same

**sky.cactus** 14:50
I don't see the problem.  While I don't see a huge win from the design being proposed, I think it makes sense and it simplifies things from the CL perspective.

**sky.cactus** 14:50
Plus it makes the execution layer more modular (swappable) as the CL needs to understand even less about it.

**sky.cactus** 14:51
CL essentially puts proposed blocks into slots (valid or not) and people vote just to assert, "yep, there is data there and I agree it hashes to X".

**sky.cactus** 14:52
I think at the *least* you would want `block.parentHash` to be validated by the CL, but maybe even that could be forgone.

**sky.cactus** 14:52
Hmm, guess the problem *is* the deposit contract...

**sky.cactus** 14:53
OK, I don't see a way around the deposit contract, I'm all caught up with "this probably can't work out of the box".  😬

**m.kalinin** 14:59
I think that if we get to a point when each EL state transition has a zk proof computational complexity won't be an issue anymore. While re-writing the history because of a bug in EL is what will always remain as a big issue. Deposits and withdrawals flow is definitely an obstacle, imagine withdrawals are processed in EL block that is invalid, if validators don't care about it's invalidity then withdrawn ETH will be lost

**albusdompeldorius** 15:12
I don't believe withdrawals in case of an invalid block is an issue, as you could require the first valid execution block to process all withdrawals since the last valid execution block. But I agree that deposits is a challenge.

**m.kalinin** 15:20
I would prefer us to move towards `(post_state, block)` as the only inputs to the state transition function rather than the opposite which makes transition to stateless execution smoother

**pietjepuk** 16:46
Deposits/withdrawals is definitely an issue. The ETH token is native to both the EL and the CL. Allowing them to not share state updates in lockstep could create some interesting attack vectors


### 2022-06-14

**sky.cactus** 05:32
The consensus layer needs to know how many tokens to mint, and if an invalid block has deposits in it but the consensus layer doesn't know which blocks to account for.

**albusdompeldorius** 05:57
That's for deposits (EL -> CL), right? I agree that is the issue. For withdrawals (CL -> EL) this is not a problem though. I think there is no way around requiring the CL to know the valid state of the deposit contract.

**sky.cactus** 05:58
Yeah, I think your described workaround for withdraws is probably fine.

**ryanleeschneider** 22:29
> While re-writing the history because of a bug in EL is what will always remain as a big issue.

Maybe each "rewrite" is a EVM precompile that is only allowed to execute once and only once as part of a special tx type that the miner must include in the particular fork block?  So for example the DAO fork would've been implemented like "the first transaction in FORK_BLOCK must come from the miners coinbase and call precompile REWRITE_DAO_BALANCES", where that precompile is what actually rewrites state.  Then it's up to the block producing side to handle rewrite correctly via code changes.  I haven't fully thought through this idea but personally I prefer that rewrites are very explicitly seen in the state history vs things that happen "magically" between certain blocks.


### 2022-06-15

**sky.cactus** 05:40
For large irregular state changes (like The DAO), it may be too much to be done in a single block due to the operational cost of mutating that many state entries.

**m.kalinin** 06:45
Changing the state may cause huge capital losses depending on the depth of rewrite and the portion of state affected by the bug the network should be recovered from. I am not sure there is a solution that could help to overcome this problem

**albusdompeldorius** 12:02
One method that might help reducing the amount of state affected would be to isolate the rewrite to the transaction level. So, for instance, if there is a bug in the majority of clients that causes one transaction in a block to be processed wrongly, one could revert only the processing of this transaction and still include all other transactions. The post-state of the affected block (and all subsequent blocks) would also need to be changed.

**albusdompeldorius** 12:03
Also, exchanges should verify each block with all execution clients and pause if the clients disagrees on the execution.

**sky.cactus** 12:07
We really should build tools for this.  It is very important for anyone doing anything off-chain verify that multiple clients agree before proceeding.

**m.kalinin** 12:21
I agree with the method. We should reduce the size of the damage as much as it's possible. But checking clients agreement and stopping to read the blockchain when clients are disagree seems to be the only safe guard that could protect services from losses in case of a split


### 2022-06-21

**hndrewaall** 19:56
does relying on all clients agreeing make critical infra (exchanges) more fragile as a bug in any one of them could DoS?

**eccentricexit** 20:02
The opposite as you do not rely on all clients agreeing.

All clients do not need to agree for the chain to make progress, only 51% of the stake/hashpower is required (under Gasper and Nakamoto consensus (bitcoin). 
2/3 of the stake to finalize under Gasper, which comes naturally due to inactivity leak self healing.
Example: If Ethereum had only geth during the Shanghai attacks things would've been much worse. Luckily, Parity/OpenEthereum was there.

**hndrewaall** 20:03
thats the network, not an exchange configured to stop processing transactions in the event of inconsistency

**eccentricexit** 20:05
Oh I see what you mean.
Yes it would be more fragile than using consensus from multiple client implementations as one buggy implementation would cause everything to stop. In other words, the setup would be as if the network had a single client implementation.

**hndrewaall** 20:06
i mean it might be an acceptable risk if the alternative is having to roll back

**hndrewaall** 20:07
CAP theorem kinda 😛

**eccentricexit** 20:08
You may be interested in this as well: https://github.com/karalabe/minority

**eccentricexit** 20:10
In fact, channel, please confirm my understanding:

In most current PoS based consensus protocols, 2/3rds need to behave properly so that the chain moves forward. Examples include: Avalanche's, Tendermint, Algorand, Ouroboros

Gasper is different: it requires 2/3rds of the stake to finalize but 51% is enough for the chain to make progress. 
Is this correct?


### 2022-06-22

**ralexstokes** 00:26
you just need 1 honest proposer to advance the chain

**ralexstokes** 00:27
in tendermint you don't advance the chain state until you finalize, in gasper we can proceed with the "available ledger" that runs ahead of the finalized ledger

**potuz** 00:45
I'm a bit puzzled by this sentence. What is *advance the chain*? with less than 49% a dishonest attacker can flip flop the network on two branches, is the chain "advancing"? which one is the right one?

**ralexstokes** 02:08
i just mean append one more block

**ralexstokes** 02:09
even in that situation, at any given time the fork choice still dictates a unique head

**ralexstokes** 02:09
it’s obviously not good if you reorg back and forth

**ralexstokes** 02:10
but with the tender mint style consensus you can’t append any new blocks until you reach finality 

so you can imagine rather than a balancing attack i just dos the (very public) validators and the chain halts

**nishant0** 05:07
Alex's point still holds. Afaik tendermint halts when finality isnt reached,  while gasper will continue progresssing in the event we drop below the 66% threshold. On whether you have a stable view of the chain is a different point

**potuz** 06:13
I fail to see any difference between not being able to append a single block after a good block `A` and not being able to say what the right head is after the same given block `A`.

**pietjepuk** 06:43
The right head is what the fork choice rule says it is?

**potuz** 06:44
Yes and if it's bouncing between two branches is as useful as if it stays in the good block `A` permanently

**jgm** 06:48
One difference would be that with a tendermint-style system once finality is available again you can produce the next block.  With Ethereum you can finalize all of the blocks.

**potuz** 06:50
Sure but that still requires the 66% to actually advance which was the original premise <@617438393936379926> was asking about

**potuz** 06:53
Others could argue that having the information that head will be one of N blocks that are descendants of `A` is more information than saying that head will be `A`.  I suppose that's true too

**jgm** 06:56
I would say it can advance (liveness) but not finalize (finality).  Liveness still has its uses, even before finalization.

(Of course, if you define advance as finality then that's a different viewpoint).

**pietjepuk** 08:28
Eh, I guess. But the bouncing between two branches is rather an edge case I would say. I'd think the scenario of a single branch progressing without finalization is much more likely

**potuz** 09:49
not if a 49% (or much less in fact) attacker is doing it. I think the question is not if the chain *could progress* if 51% of validators are honest but rather if it *will progress*. But yeah, it has become a matter of the definition of *advancing* by which we may not agree on the same one. For *livenes* that Jim mentions, the original Buterin-Griffith '17 add the word *plausible* which is key here. The main point of that is that if there's a network split or an outage, indeed the network can continue and when the split is resolved or the offline validators come online they can take from this continued chain and finalize it. So this protects the network from having less than 66% honest validators (say 51% as in the original comment) and zero dishonest. But it does not protect us from having 51% honest and 49% dishonest

**eccentricexit** 14:28
I guess we can make progress by reframing the question:

In Gasper, if only 51% of validators are online the chain will eventually finalize as the inactivity leak automatically brings those to > 2/3.
Are there any other popular PoS algorithms with this property? I don't think so.

Extension: what does it take for Tendermint to start finalizing again, if suddenly 49% of validators are offline?

**eccentricexit** 14:33
For context: I am asking this because I believed the Nakamoto Coefficient section of the latest Trail of Bits report for DARPA incorrectly placed Gasper along with all the other PoS algorithm as one that requires 2/3 of online validators.

But reading it with again with a fresh mind, I don't think they claimed that.

https://assets-global.website-files.com/5fd11235b3950c2c1a3b6df4/62af6c641a672b3329b9a480_Unintended_Centralities_in_Distributed_Ledgers.pdf


### 2022-06-27

**dapplion** 13:23
Is there any channel for single-slot-finality Qs?

**.vbuterin** 13:25
There's some small telegrams, not really a public one yet

**.vbuterin** 13:25
I guess the intention was that this channel covers SSF?

**.vbuterin** 13:25
for now

**djrtwo** 13:25
yah, I'd use this

**dapplion** 13:26
Current proposal of single-slot finality requires slot times of 16 sec. Current beacon node impl rely heavily on constant slot times. Is there any idea to reduce the messiness of transitioning 12 -> 16 or we'll have to deal with it?

**djrtwo** 13:27
moving to SSF or PBS both are deep architectural changes that would certainly mess with slot times.

I don't currently have a clean proposal on that shift, but I suspect that it's only one of many things that is painful... :/

**djrtwo** 13:27
if/when

**djrtwo** 13:28
a "regenesis" type strategy that throws out the old logic in a live mainnet client might help clean up some of that kind of stuff but without getting deeper into specs, it's hard to say

**dapplion** 13:29
switch to verkle, 16s/s, drop selfdestruct is one re-genesis sounds liberating

**.vbuterin** 15:29
Dropping selfdestruct can be done ahead of time; should be asap imo

**.vbuterin** 15:30
But yeah, I can see the gains from bundling changes


### 2022-06-29

**zimplyfy** 15:49
In serenity 'slashing' burns the staked ETH or distributes it somehow?

**djrtwo** 15:49
burns


### 2022-07-03

**zimplyfy** 13:56
is there a document to follow on voluntarily 'EXIT' from validating?

**.vbuterin** 14:12
You send a VoluntaryExit message

**.vbuterin** 14:12
That's basically all that you need to do

**zimplyfy** 14:56
If in epoc 'e' validator signs an exit, then in epoc 'e+1' (subsequent epoc) it will not be considered to be a part of the committee?

**jgm** 15:21
No, the validator enters a new state of exiting once the voluntary exit operation is included on the chain, but the time between exiting and exited depends on various factors (most notably the exit queue).

The operation and subsequent behaviour are documented in the consensus specs.


### 2022-07-20

**eccentricexit** 16:37
Gasper related question:
Suppose an adversary with 2/3 + 1 of stake builds 2 forks A and B, publishes only A and after both are finalized, publishes B.

At this point the adversary’s stake will be slashed on both chains.

Which chain will clients pick? I'd assume A since it has the votes from the minority (so a higher "weight") but I wanted to confirm.

**ralexstokes** 18:01
likely you end up with implicit or explicit preference over first seen chain

**ralexstokes** 18:01
but at this point it is a client implementation detail

**ralexstokes** 18:02
if an attack like this happened then the social consensus currently has us executing a manual intervention, so we don't really need to enshrine any particular policy in code

**ralexstokes** 18:03
lmd-ghost only discriminates unfinalized chains, so in this event the additional stake weight from attestations wouldn't really be relevant

**ajsutton** 21:26
The clients would pick the chain they saw finalize first - any chain that doesn't descend from the same finalized block is invalid and would be rejected.

**ajsutton** 21:27
To cause a chain split you'd have to be able to finalize two chains while splitting the network so they didn't see your conflicting votes (and if they saw them you'd be slashed and your votes wouldn't count and so the chains wouldn't finalize).

**potuz** 23:26
Prysm doesn't even import a block if it's not a descendant of the finalized checkpoint

**ajsutton** 23:35
Indeed - it would fail gossip rules and never make it to the block importer in most cases.  And even if it did get that far all clients should reject it as invalid and not actually import it.


### 2022-07-25

**eccentricexit** 13:26
Thanks, that does answer my question.


### 2022-07-29

**3xmd1559sporebraytondingo** 00:21
If a validator provides an attestation that only contains the source and target, then providing a second attestation later in the epoch that contains source, target and head will make the validator eligible for a slashing, since double voting violates the first Casper Commandment. [if not this is my present understanding]

Why is this the case?

**3xmd1559sporebraytondingo** 00:25
I'm wondering whether it's feasible to allow for "superset/backwards-compatible attestation updates" such that a validator could submit:

[1] source
[2] source + target
[3] source + target + head

For the same source and target (s.t. there are no conflicting submissions).
Of course the signatures will be different, but the content is such that [1] ⊆ [2] ⊆ [3].

**3xmd1559sporebraytondingo** 00:33
The head needs to be received within 1 slot in order for a validator to receive the corresponding reward.
It seems the source must be received within 5 slots, while the target can be received anytime during the epoch.

The principle benefit I see would be to allow message [1] to be sent early *without guaranteed forgoing of the head reward*, since the source is known at the start of the epoch. This would lead to greater network burden however.

**3xmd1559sporebraytondingo** 00:35
My mental model might be far off: I'm imagining that if a validator knows it's attesting in slot 12 of an epoch, then it is able to construct a source-only attestation during earlier slots (and wait until slot 12 to propagate). Hence the question is whether making early propagation free in opportunity cost is possible.


### 2022-08-08

**.vbuterin** 07:18
My main concern would be that it would make accounting more complicated and it would increase chain load

**.vbuterin** 07:18
Because it would require the chain to process 3 attestations per validator per epoch, instead of just 1

**potuz** 10:02
Also the first few blocks will not carry any on-chain votes for themselves as they will be filled with source-only votes that every validator will be submitting

**potuz** 10:07
If the upshot is to only propagate earlier and have the proposer at 12 to pick the latest message to include, then it wouldn't be do much of a trouble, we would not verify signature of the three attestations, we would gossip them and only verify the latest when it's included. Accounting wouldn't change much (again assuming what these messages can't be included in different blocks updating the full attestation, and the only intent is to propagate earlier)  so the main impact would be on the p2p stack I think


### 2022-08-09

**wschwab** 10:54
what are the current percentages for whistleblower reward on a slashing event?

**wschwab** 13:25
I'm seeing the value 512 coming up in specs, but not understanding exactly what it means - is it 1/512 of the slashed validator's effective balance?

**pietjepuk** 13:32
It's zero currently, block proposer gets everything

**wschwab** 13:40
I hadn't understood that (whoops) - how much does the block proposer get? (and which lines in the spec is that, I feel like I'm really missing how to read this: https://github.com/ethereum/consensus-specs/blob/dev/specs/bellatrix/beacon-chain.md#beacon-state-mutators)

**pietjepuk** 13:42
Eh, i think it's half an ETH since Altair? On mobile now, and can't really check

**wschwab** 13:42
k, thx for answering


### 2022-08-19

**3xmd1559sporebraytondingo** 05:58
Could I please be directed toward discussion/work on "Few-Slot Finality" (if it exists)?

I would also appreciate "obvious insights" and subjective/qualitative perspectives, such as "SSF is much nicer than 2SF because of..." or "in terms of UX most of the benefits of finality are felt when... and so there are probably around 3 or 4 "sweet spots" that are practical".


### 2022-08-20

**.vbuterin** 22:52
I think the case for SSF over few-SF is just simplicity

**.vbuterin** 22:52
If you do few-SF there's still a whole bunch of protocol machinery that you have to lug around to deal with the slot/epoch distinction

**.vbuterin** 22:52
As well as fork choice complexities etc

**.vbuterin** 22:52
With SSF this disappears

**.vbuterin** 22:53
Also, from a UX point of view, it's less confusing for users to go straight to "finalized"

**.vbuterin** 22:53
Oh also also, SSF gives stronger anti-MEV-reorging guarantees, because the next auction doesn't even end until the previous slot is finalized


### 2022-08-26

**sky.cactus** 14:56
Ignoring technical complexity for a moment (focusing on mechanism design), is there a reason we couldn't have validators selected via a multi-unit uniform price auction?  If we want 10,000,000 ETH staked at any given time we could allow an unlimited number of participants deposit and submit a "bid" for the minimum yield they will accept.  The system would then select the 10,000,000 staked ETH with the lowest bid, and give theme all a yield equal to the bid of the highest bidder from that set.  Everyone else would just have their ETH sitting there until such time as they withdraw, update their bid, or the going rate surpasses their bid.

**sky.cactus** 14:57
The idea here is that this should approximately result in the lowest amount of issuance possible while still ensuring that a target amount of ETH is staked.

**sky.cactus** 14:59
We would need to handle the case where there is less than 10M deposited ETH, and probably have some kind of cap on the annual yield to ensure a very large cartel can't drive the returns ridiculously high.

**sky.cactus** 15:01
🤔 I guess if this is an open bidding then a large staker cartel could bid a very low yield until most people are driven away, and then once less than 10M are in the pot they can jack it way up  (price gouging).

**sky.cactus** 15:02
Another problem (worse) is that it makes it possible for a very wealthy individual to *completely* take over staking.  Someone with 10M ETH could simply bid 0% or negative % (if allowed) and drive everyone else out.  While I'm pretty comfortable with staker centralization because of the ability to UASF/UAHF, it feels like a 100% cartel is extremely problematic.

**sky.cactus** 15:02
OK, I'm convinced this isn't a good idea.  Thanks!


### 2022-08-29

**llllvvuu** 20:50
in theory staking 10M eth will already push out 10M other eth on the margin.

maybe your idea would be less manipulable with an EIP-1559-style proportional controller. the challenge of setting a supply curve though, is that there's no way to know a priori whether X amount of ETH staked is too low or too high (you could have "target amount staked" be a "votable" parameter like block gas limit, but block gas limit voting has issues already so not sure it's a great idea to emulate). perhaps it's less risky to do it on the downside, e.g. if the amount staked falls too low then we "overclock" the block reward up to some limit (which i think we already do, but static in temporal dimension), and then once the stake becomes healthy again we let it go back down, but never lower than what it currently is today

**llllvvuu** 21:07
having "target amount staked" be "votable" does have some appealing theoretical properties such as: since staking rate should generally equilibriate, anyone who isn't first in line to exploit has no incentive from a yield perspective to vote one way or another; they just have price incentive to do whatever is most bullish for ETH price from a security/inflation trade-off perspective


### 2022-09-05

**.vbuterin** 11:53
This is equivalent to the p=infinity plan in this paper https://github.com/ethereum/research/blob/master/papers/discouragement/discouragement.pdf

**.vbuterin** 11:53
It's vulnerable to discouragement attacks


### 2022-09-10

**ctrl_alt_lulz** 07:40
Would it make sense to create a second class validator of higher effective balance? Eg if you stake 3200 Eth you can do so on one validator slot voting power (the rewards mechanism can be an equivalent aggregate or some other suitable replacement) but you gain the efficiency of less computing resources. Eg a way to allow larger centralized pools to gain efficiency and lower their block proposal power in favor of smaller decentralized operators.

**pietjepuk** 07:48
Do you have information/data for what the computing resources are of 1 vs  100 validators in a single node?

**ctrl_alt_lulz** 07:49
With sync committees which increased CPU loads (post Altair) 300 validators are now being run on 12 core machines.

**pietjepuk** 07:50
That doesn't really answer my question though, then the requirements would be still the same for 1 vs 300 no?

**ctrl_alt_lulz** 07:51
You have the overhead from additional signature aggregation and verification, so reduces the CPU load by a lot with a reduced validator count for greater staked

**pietjepuk** 07:56
Hmm, still sounds a bit off to me. Maybe <@144468805697929216> can chime in (or any other large node operator).

Aside from that, I doubt you'd convince enough to change consensus rules (risky and costly) in favor of pools and larger validators. There has been work in the _opposite_ direction

**jgm** 07:59
(Sorry, maths wrong will recompute)

**jgm** 08:08
If you have 300 validators your chance of having a single validator in any given sync committee is around 30%.  If you spec for, say, 6 validators in sync committees you're looking at a less than 1-in-a-thousand chance of having more than this number.

Being an aggregator in a sync committee would involve more work, but that is even rarer (roughly 1 in 8 committee members are aggregators).

P2P bandwidth and processing is higher with the number of validators, but that caps out long-term at ~100 validators.

And I agree with <@397389662085185547> that we don't need to be helping large validators with extra efficiencies of scale.  They already have lots.

**ctrl_alt_lulz** 08:12
Oh I wasn’t meaning to say it was win-lose. Meaning it was a win-win trade off. By creating this second class validator they are giving up their additional block proposal rate to the 32 Eth first class validators which are more likely to come from solo and decentralized operators.

**pietjepuk** 08:14
Do you by chance also have numbers on how much work sync committees and aggregates are, and if that work overlaps (i.e. 2 validators = double the sync committee work, or does it scale sub-linearly)

**jgm** 08:15
It will be sub-linear in a decent client implementation as you could have multiple aggregators in the same committee.  But given the number of signatures that are being created inside a validator client anyway I'm not sure that another couple per slot is going to have any noticable impact.

**jgm** 08:16
The potential benefits for proposing a block would be way higher than the marginal costs of running another validator, so I don't see anyone taking this option if it were available.

**pietjepuk** 08:16
You will forego at least 1/8th of the total/yearly rewards (based on post altair distributions), and that's not counting MEV

**ctrl_alt_lulz** 08:20
Yeah I agree that MEV changes the value by a good amount. Just a proposed thought on how a trade off could be made with a second class reward system validator that reduces their block proposal power in a way that makes control of the network less centralized. The mechanism of how and what exactly that reward system could be that works for everyone though is up in the air

**Deleted User** 19:51
this is actually a really interesting idea.  It's a lot of work obviously but it's a path towards mitigating the LSD threat.  Lets say 320 Eth buys you a "Pooled Validator" that only gets 1 vote but alter the payout so that total payout (mev/attestation/blockreward) was setup so that Pool - Pool Fee < solo validator < Pool, you could keep the incentive for those with 32 eth to solo validate and incentivize Pools to move into pooled validators.  You would need MEV-Smoothing or somthing like it at the protocol level to properly distribute the Mev rewards

**ctrl_alt_lulz** 19:52
thank you 🙂 hmm maybe a trailing window of tx fees averaged? i think also a rewards system that pays higher for attestations vs block proposals could be an idea too

**pietjepuk** 20:05
Enshrining fees and averaging thereof is really hard because it opens up side-channel payments, especially for larger actors. Attestations are most of the yearly rewards a validator gets, assuming their votes are timely and correct (14/64 for head, 26/64 for target, and 14/64 for source, as fractions of the base reward)

**ctrl_alt_lulz** 20:09
^ yeah good point, avg fees is way more tricky. i do think though if the abstraction of larger validator -> same block proposal power as smaller one but equal rewards (or very close), could be beneficial. changing the reward base could also come with other restrictions like a longer time frame before they can withdraw (or pay a penalty)


### 2022-09-15

**leeleettg** 05:09
who's excited?


### 2022-09-24

**odyxes** 19:42
I have a question regarding justification:
Let's say that during an epoch there is a fork splitting validators on two chains. But all validators still send their attestation with a valid FFG vote. Does the checkpoint of the current epoch gets justified? 

My understanding is that it will not. Because of the following condition: to justify a checkpoint there needs to be a chain containing ffg votes with the same target and source amounting to more than 2/3 of the total stake. But I don't know if I make this condition up or not...

**potuz** 20:52
If the fork happens during the epoch, and all validators attest for the same target and all attestations are seen by both branches, then the justified checkpoint will advance since both chains will contain all attestations

**odyxes** 21:10
The attestations are seen from both side but I don't know if they're tallied up together. The fact that the function `get_matching_source_attestations` is using the state to check the attestations:
```python
def get_matching_source_attestations(state: BeaconState, epoch: Epoch) -> Sequence[PendingAttestation]:
    assert epoch in (get_previous_epoch(state), get_current_epoch(state))
    return state.current_epoch_attestations if epoch == get_current_epoch(state) else state.previous_epoch_attestations
```
Makes me wonder if votes on different branches actually get added together

**potuz** 21:44
The same attestations can be included in both branches, in odd slots the proposers of branch A will include the attestations for the current branch from the attesters in that branch and the attestations for the previous even block in branch B. At the same time the proposers of B will include A's votes as well. Each one will get the wrong head, but they will get the right target

**odyxes** 22:15
Ok I understand, so the last question:
Let's say that at the end of an epoch, there is only one chain but the checkpoint is 10 attestations short to be justified. If the proposer of slot 2, which has not proposed until then, proposes its block (thus creating a fork) with 10 unseen attestations then the checkpoint will not become justified, is that right? 
Unless of course these attestations are included in the next epoch in the right chain

**potuz** 22:45
Correct


### 2022-10-17

**potuz** 08:57
Good morning, I wanted to call to attention to this little quirk that happens when you process justification during `on_tick`. This is something that we discussed with the lighthouse team ( <@361447803194441738> and <@607055410104500244> ) during devcon. In <@602753420033785856>'s push to reorg the last late block, one piece of it consists on processing attestations before the end of the slot, so that if the block has seen enough votes over a threshold, we do not reorg it. The issue at hand is "what justified balances should be used here?". The way the spec works around attestation accounting in forkchoice is that we simply insert the attestation as we see them and we track only the last message. And then we update the nodes' balances only during the call to `get_head` that calls `get_latest_attesting_balances`. This latter call gets the balances from `store.justified_checkpoint`. When you want to decide if you reorg a late block that arrived say at 8 seconds into the slot `N`, and you want to find out what is the total balance that this block received say at 11.5 seconds into `N`. We need to call something analogous to `get_latest_attesting_balances`. There is also the subtlety that we **want** to consider attestations for the current slot (which we typically will discard). My understanding is that lighthouse hacks around this by telling its forkchoice that the slot is `N+1`, and in doing so, the forkchoice already performed `on_tick` which updates justification and thus the balances used are the ones corresponding to the new justified_checkpoint. For Prysm doing this would be a nightmare as we have an actual wall clock on forkchoice. So when we process the node's balance at 11.5 seconds (we're thinking on doing this close to 10 seconds) then we will use the current justified balances. These may change from this call until the next one at second `0` of `N+1`.  I don't see any issues as we don't reorg on epoch boundaries, but specifying this is difficult

**sproul** 09:55
The specification as currently written doesn’t actually mandate that any attestations are processed early, although it is advantageous to do so in order to minimise the chance of a misprediction.

I think we could keep the specification simple (and abstract) by continuing to only make reference to the store’s slot clock. Then each client can implement additional measures outside of the core spec to minimise mispredictions. In Lighthouse’s case this can be advancing the slot clock forward, in Prysm’s case it can be weighing the attestations using the previous justified balances at second 10, and then again with the proper justified balances at the start of the next slot. In other words `get_proposer_head` is a mandatory part of the spec, while `should_override_forkchoice_update` is implementation specific. This saves specifying whatever nasty hacks you have to pull <@755590043632140352> 😉 

Until this morning I was happy to ship the feature in Lighthouse with _no_  attestation lookahead, as I think this is substantially better than nothing, and the penalty for a misprediction is low. The penalty can even be zero if you’re using an external builder, because they can give you a block without you having to send payload attributes N seconds in advance! Another parameter that could be tuned with a simple no-lookahead implementation is the block delay to consider late. I think there likely exists a cutoff around 4.5s at which one can be quite sure that the block won’t receive enough attestations, assuming an attacker isn’t hoarding 20% of attestation weight.

**potuz** 10:12
I agree with this. One of the things I liked about your PR is that it doesn't specify about counting votes early. In fact this may be a feature, that clients do this in independent ways so that it's harder to game the system.

**arnili** 12:46
i'm not sure if this has been discussed or even possible to implement without getting gamed:
if there was a clear cutoff time before a block has to be at least known to the CL in order to vote on it this would free up a determinable amount of time for block import instead of making it a race to attestation
especially besu is currently struggling on some blocks sometimes leading to an attestation for the previous block in edge cases where other ELs were a few hundred ms faster and already reached consensus on the next block
if it were consensus to not vote on blocks that were not known at least 4 seconds before the attestation has to be made this would be much less of an import performance race against the early majority


### 2022-10-18

**sproul** 02:41
This is an interesting idea and one that I think we might be able make incentive-compatible. At the moment there's no Nash equilibrium for the honest behaviour because validators have incentives to A) publish blocks late for MEV extraction and B) attest late in order to avoid missing late published blocks (particularly if execution block processing is slow). This also disincentivizes slower minority clients, as you say.

With the "block arrival cutoff" that you propose I think we can establish a Nash equilibrium where:

- If a block doesn't arrive before say 2s in the slot, honest validators commit to voting for the previous block instead. They are expected to publish attestations at say 6s, allowing 4s for block processing (exact numbers may vary).
- Fork choice is modified such that votes for the parent block compete with the child (AKA `(block, slot)` fork choice).
- Attestation accounting is modified such that a vote for the parent followed by a skipped slot is rewarded the same as a vote for the correct head block with no skips.

This creates a Nash equilibrium for the honest behaviour because:

1. If any single validator tries to wait longer to attest they risk disagreeing with the majority and missing their reward. Voting honestly based on the time the block was received dominates either always voting for the head, or always voting for the parent.
2. If the block proposer publishes their block late they risk being re-orged if it is received late by >50% of attesters. However there's still a problem where they only need to clear a 50% threshold of attesters, and will publish as late as possible while still being reasonably sure of achieving that.

**sproul** 02:42
Other complications:

A. There's _another_ Nash equilibrium where block proposers all wait as long as possible and attesters do too. The system could get knocked into this equilibrium by the movement of a few large actors (i.e. collusion).
B. Changing fork choice to block-slot is hard (we don't know how to handle asynchrony)
C. Changing attestation reward accounting requires a hard fork, and there might be problems with block capacity (we need to fit all the attestations for the previous K skipped slots into the next block).

**sproul** 02:43
My proposal for proposer-boost re-orgs achieves some of this by disincentivizing late blocks, although if any late block gets more than 20% of the committee vote it won't get re-orged (so the proposer can still grief 80% of attesters).

**sproul** 02:50
To minimize griefing further I've thought a little about having attesters set their cutoff randomly in some interval, e.g. 2-3 seconds. Then the proposer would find it harder to guess the time at which they need to publish to get at least 50%+ of the committee vote, although they could still probably publish late around the expected value of the distribution, or aim for ~60% instead. It's hard :\

**arnili** 13:31
> - Attestation accounting is modified such that a vote for the parent followed by a skipped slot is rewarded the same as a vote for the correct head block with no skips.
Something around this may be the key takeaway here because this is what made me look into it in the first place
It's only safe for me to vote for the parent if I can be sure there won't be an early majority finishing the race in time for the next block
If they do I get penalized for not voting for the best available block even if the cutoff for this may be a few milliseconds tight
Unfortunately this is where incentives start to go backwards:
If I have seen the block but it's still in validation but I have to make the attestation I'm probably incentivized to either wait for for validation to complete and try to race vote aggregation or worse become a lazy validator and just vote for the block that hasn't yet passed EL validation.
There is a difference of 17Gwei (~3Gwei penalty for voting HEAD-1 vs ~14Gwei reward for a fully valid attestation) between the two outcomes which are solely determined by the outcome of the race to early majority while I'm just attesting to the honest state of the chain at attestation deadline.

The interval in which validators have to make up their mind on what to vote may be the most critical for consensus, but currently we put it in the same interval as block propagation where others have an incentive to game it and send out the block as late as they can possibly get away with.

Further reading up on the spec and how these things are defined there it may make sense to increase INTERVALS_PER_SLOT by one and put block propagation and import/validation/housekeeping/voting into their own slots. If the block is not there at the end of the propagation interval just don't bother and consider it missed (unless someone brings it back in by building on top of it)

**arnili** 13:36
All that being said, I'm very happy that you are already looking into orphaning late blocks with current consensus.
There already is an incentive to orphan blocks if you're sure you can get away with it (you can build yourself a larger block and effectively steal block rewards if i'm not mistaken)
It's getting gamed right now. If we don't start punishing for it it's only going to get worse (there are larger proposers consistently pushing out blocks 4 seconds late without getting orphaned)

**arnili** 14:57
Further thinking about is I think the quintessence of the problem is that we can't have misaligned incentives inside the same interval where one party is incentivized to do their part as late as possible but others best interest is to do things as early as possible.

**potuz** 19:49
I did an early analysis about voting on late blocks on Pyrmont and the game theory is a bit different. Everyone losses with late blocks. Those that vote for the parent (assuming the late block is not reorged) lose because they get the wrong head. But those that vote for the right head lose even worse because the committee size is minimal. This was before Altair changing rules though.


### 2022-10-31

**odyxes** 11:35
Is there anything in the spec that prevents validators from voting twice in the same epoch if they're supposed to vote at different slots?
If a situation occurs as in the shema, where a fork lasts for several epochs to the point where the seed to determine the roles in each branch differs (seed being drawn for `epoch-2`). If a validator is supposed to cast an attestation in the first slot on one branch and the last slot on the other branch, and it just happens that the fork choice rule changes the canonical chain during the epoch to allow him to vote on the other branch; would he do it?
[attachment: unknown.png]

**odyxes** 11:36
I admit that this situation needs a lot of 'if' to occur, but I don't see in the specs something preventing an honest validator from doing a slashable action (double voting)

**nishant0** 11:42
This would be part of the honest validator specs, it is required for validator clients to have the appropriate slashing protection mechanisms configured to prevent them from double voting in an epoch:
https://github.com/ethereum/consensus-specs/blob/dev/specs/phase0/validator.md#attester-slashing

**pietjepuk** 12:44
https://github.com/ethereum/consensus-specs/blob/dev/specs/phase0/beacon-chain.md#is_slashable_attestation_data

isn't it just `(data_1 != data_2 and data_1.target.epoch == data_2.target.epoch)` that is violated?

**potuz** 16:35
Yes that's the point, that the action is slashable, that's why a validator needs to rely on its slashing protection dbase

**pietjepuk** 16:37
Well, yes.. but they're asking about where in the specs it says it's slashable no?

**potuz** 16:38
Ah I think both Nishant and I read something on that question and you something else 😛

**sky.cactus** 17:47
IIUC They are saying that in a sufficiently long fork a validator may end up being required to attest in different slots on each branch.

**sky.cactus** 17:48
Would it be a slashable offense to validate on both branches in that case, or is it only slashable to vote twice on a single slot?

**sky.cactus** 17:49
For example on branch A you need to attest in slot 5 but in branch B you need to attest in slot 7.  Can you attest to A in 5 and B in 7 without being slashed?

**jgm** 17:50
It would still be slashable.  A validator should have a view of what it thinks the chain looks like at the time it comes to validate, and vote according to that view.  Voting on an multiple alternative views of the chain at the same time is pretty much the definition of slashable.

**sky.cactus** 17:50
Not at the same time, at two different times (but within the same epoch).

**sky.cactus** 17:51
Looking at the spec linked above, it appears only the epoch is checked, so I think <@144468805697929216>'s answer is correct.  <https://github.com/ethereum/consensus-specs/blob/dev/specs/phase0/beacon-chain.md#is_slashable_attestation_data>

**sky.cactus** 17:52
Doesn't matter what slot you attest in within an epoch, only that you attested twice (to any two different things) within an epoch.

**jgm** 17:53
Sorry, "same time" == "same epoch" (as far as attestations are concerned)


### 2022-11-02

**odyxes** 14:29
I found the line in the Prysm implementation that prevent validators to produce slashable attestations : https://github.com/prysmaticlabs/prysm/blob/0fd52539153e32cfbd0a27ee51f253f8f6bb71c4/validator/client/attest.go#L140

**odyxes** 14:29
In case someone is interested


### 2022-11-10

**matttttttt1695** 06:26
How does Ethereum check if two identical validators are voting for a block?

**arnili** 12:23
network participants can run a slasher https://docs.prylabs.network/docs/prysm-usage/slasher which collects all attestations and checks if they are slashable

**matttttttt1695** 13:10
thx

**matttttttt1695** 13:13
so it's means no official mechanism to check double voting?

**arnili** 13:28
what's slashable is well defined and there are incentives to slash misbehaving validators, i think that's as official as it gets, ethereum has no reference implementation

**arnili** 13:32
if you mean checking from a validator point of view thats pretty simple: don't vote more than once per validator per epoch - EVER

**arnili** 13:33
i know from teku that it will simply write the highest epoch it ever attested to into a file and will only vote again for a later epoch

**arnili** 13:52
(you can also get slashed for trying to alter history but afaik this would need to be fabricated and an honest validator could never do this by accident)

**sproul** 21:23
the other slasher implementation is Lighthouse: <https://lighthouse-book.sigmaprime.io/slasher.html>


### 2022-11-26

**ctrl_alt_lulz** 21:23
Are there any OS libraries that can generate slashable events? Eg if you wanted to test web3signer or any other slashing protection safeguards on a testnet, being able to inject events for the validator to sign to validate protections are working.

**potuz** 22:20
Cc <@199561711278227457> you guys have a tool for this


### 2022-11-27

**parithosh** 06:55
Ah yeah, lemme clean it up and post it tomorrow😄

**parithosh** 06:55
It isn't a library though, it's just a script


### 2022-11-29

**parithosh** 15:36
sorry for the delay, here's the script and accompanying write up: https://notes.ethereum.org/cmyGUbKVTTqhUGDg_GYThg#Slashing-tests


### 2022-12-05

**m.kalinin** 09:57
What are the steps on the path of merging this PR https://github.com/ethereum/consensus-specs/pull/3034 <@602753420033785856>
Is more analysis expected?

**sproul** 11:39
I think it's ready to go, but I was waiting to hear back from <@520034910149410861>. More eyes on it would be useful

**sproul** 11:40
Oh, it also needs some changes to the fork choice spec

**sproul** 11:40
the unrealized justification stuff

**m.kalinin** 11:50
I think a proposer should always include attestations carried by the reorged block because otherwise it is risking to create a block that will immediately be orphaned, tho the risk is low because this is an edge case. This behaviour should also be enough in order to create FFG competitive block, of course, enforcing a block that bumps justification to be a part of the chain has better guarantees.

Btw, we're at attestation block capacity in the best case when doing a reorg. If a reorged block carried old attestations they may not be included in some circumstances.

**m.kalinin** 13:18
I think the `finalization_ok` check with 2 epochs finality constraint is a pretty good circuit breaker. If proposed machinery affects FFG in a way that there is no justification of the previous epoch's checkpoint (this is enforced by 2 epochs part) then the machinery idles at least for the next 2 epochs


### 2022-12-06

**sproul** 06:08
Francesco noticed this oscillation behaviour as well and suggested that instead we could track the number of blocks observed late locally in the last N epochs. And then only re-org if >70% are timely.

The finalization check seems _simpler_ to me (and you can intuit it from looking at a block explorer). What do you reckon?

**sproul** 06:10
Lighthouse will do this already (we steal all attestations from blocks), but I can add a paragraph to the spec to require it.

I don't think _not stealing_ can cause instant failures though. The attestations in the block should already have been applied to fork choice, so if they tip the head block over the threshold where it is no longer re-orgable, the proposer will know this before attempting the re-org

**sproul** 06:11
The reason being if the head is at slot `n`, we run fork choice at the start of slot `n + 1`, dequeue the attestations queued from slot `n` and _then_ determine whether or not to attempt a re-org

**m.kalinin** 10:02
If <70% isn't timely then more than a half of them can be orphaned (depends on non-timely block's distribution) leading to finality not being advanced. It that sense `REORG_TIMELINESS_THRESHOLD = 70` and `REORG_MAX_EPOCHS_SINCE_FINALIZATION = 2` are kind of equal. I would not care about `N` epochs into the past as long as finality is tight.

I think `REORG_MAX_EPOCHS_SINCE_FINALIZATION = 2` is a good base ground. We can employ `REORG_TIMELINESS_THRESHOLD = 85` or whatever else on top of that if we want an improved safeguard. If finality is ok and in the last epoch more than 85% (put your number here) blocks were timely than we can reorg; otherwise, something bad has happened with the network and `get_proposer_head` can lead to compound effect.

I don't think we need to take several epochs into consideration. If an effect impacting timeliness is instant, then a portion of non-timely blocks may be 99% in N-2 and 75% in N-1, and be 87% in total. I think only the previous epoch should be considered.

**potuz** 10:47
I think the finality check is perfect, you can even perfect participation if you want in the sense that "unrealized_justified" is at least previous epoch checkpoint if current slot < 11 and and current epoch checkpoint otherwise.

**potuz** 10:48
For us stealing the attestations is still a bit difficult though 😦

**sproul** 11:01
I think we previously reasoned it was OK, by the logic I repeated above? I.e. we won’t attempt a re-org if we know of that attestations that make it inviable

**potuz** 11:30
Oh I don't think it's an issue, just that we may hurt the attesters included in that block.

**m.kalinin** 11:36
Attestations included into orphaned block may carry votes for its parent making the branch where these blocks does belong to a canonical chain. And if they haven't been received from attestations gossip by a proposer doing a reorg the only way to get them would be by stealing them from an orphaned block. This is edgy though

**m.kalinin** 11:43
I don't think realized justification does buy us somewhat substantial. You still may have realized justification advance with worsen rate of timely blocks. I feel like finality check that we already have is pretty much enough, and if we want to improve on that then we need to factor in timely blocks with a higher threshold

**sproul** 11:55
The spec for `on_attestation` requires that attestations from blocks are processed as the block is processed, so if we’ve seen the orphaned block then we’ve also imported its attestations

**potuz** 11:56
Right. The problem for prysm is that we won't have those attestations in the pool anymore

**m.kalinin** 12:02
So the chain may not have enough votes to be considered as canonical. Nothing bad should happen in most of the cases, those attestations will likely be included on chain later on. In some weird synchrony conditions when orphaned block hasn't been observed by a portion of nodes these nodes may not have those attestations applied to their fork choice -- this edge case and may even not worth consideration; but ideally we have attestations from orphaned block included on chain as soon as possible

**sproul** 12:03
Ah right, I see what you’re getting at now


### 2022-12-08

**m.kalinin** 07:00
<@602753420033785856> a question about you recent change to `get_proposer_head`. What are potential cases when this function is called by honest proposer not at the beginning of a slot?

**sproul** 07:45
if there’s latency between the VC and the BN, the call to propose a block may come a little bit after the exact start of the slot

**sproul** 07:46
this is a check that I already had in Lighthouse, so I think it should probably be in the spec too

**m.kalinin** 09:34
Do you think the latency can be that high to exceed 2 seconds? Assume BN starts building a block 2 seconds into a slot, it will take time for EL to build a payload (~500ms at least), I am a bit worried that in this case the built block can be non-timely but I don't have numbers on the average block dissemination time. Probably reduce this boundary to 1 second?

**potuz** 10:03
Locks can be quite long

**m.kalinin** 10:07
what locks?

**sproul** 10:12
Yeah I think 1 second is probably fine for mainnet. It will be ~400ms on Gnosis chain, which might also be fine

**sproul** 10:15
Currently the spec rounds the time offset down to a whole second so it will technically be 0 seconds for gnosis chain. But I’m not sure it’s worth messing with the spec for that, clients supporting GC can always adapt their implementation

**jgm** 10:33
Sorry jumping in to this a little cold, but is `time_into_slot` the time at which a validator client requests a beacon block proposal from the beacon node?

Reason that I ask: for validators using MEV-boost Vouch starts the proposal process by fetching bids from relays and selecting one of them.  Only after this process is complete will it talk to the beacon nodes to obtain a blinded block.  So it's entirely possible for Vouch to be 1s+ in to the slot before it requests a blinded block from a beacon node, dependent on relay performance.

**m.kalinin** 10:45
If this boundary is exceeded nothing too bad happens. Instead of orphaning non-timely block a BN will produce a regular block. If Vouch isn't always exceeds this limit but just from time to time then I think it should be fine

**potuz** 10:46
processing blocks is sequential and can take a lot, it is possible the validator requests something in time, but the beacon is locked importing some old blocks for example and will not release those locks for a while. 2 seconds is a lot, but no matter what time you put, it will be tested in production eventually

**m.kalinin** 10:48
On another topic. I am curious how Vouch does pass selected bid to a BN?

**jgm** 10:48
I'd certainly be more comfortable with 2 seconds than 1, I'd perhaps argue that it should be 4 seconds - (average time seen in the wild to generate blocks) to map back to the general "block should be produced within 4 seconds").

**jgm** 10:49
It runs a mini-server that mimics the relay API, and the beacon nodes point to that as their relay.  Means that all of the beacon nodes obtain the same execution payload without having to do lots of work individually.

**m.kalinin** 10:50
This boundary is a maximal start of a proposal procedure. Setting it to 4 almost equals to have no limitation at all. We do want to decide what the head we use to propose the next block, and debating on the last moment when this decision must be made

**m.kalinin** 10:52
I see, it kind of surrounds BN

**jgm** 10:53
Yeah but if the average time to generate blocks is 2 seconds it would be set to 2, if average time to generate blocks is 1 second it would be set to 3.  The idea is that it would be set so that `proposing_on_time` would be true for most situations where you would expect the block to be broadcast within 4 seconds.

But I know that words like "average" here are quite fluff.y

**m.kalinin** 10:53
> This boundary is a maximal start of a proposal procedure. 
When orphaning non-timely block can be applied -- this is important part that I forgot

**m.kalinin** 10:55
I agree. I am not opposed to this parameter set to 2, just worry that a block is risking to become non-timely if its producing begins 2 seconds into a slot

**jgm** 10:58
I agree that that's too late to be starting production of a block, I guess that my point is that "starting production" and "requesting a blinded block" aren't necessarily the same point in time.

**m.kalinin** 11:06
The `get_proposer_head` change may also affect the way Vouch decides which payload to use as the parent payload for bid selection.

<@602753420033785856> I am also curious how this change affects mev-boost in general, ideally, builders will need to be capable of providing two payloads, one atop of the head, the other one atop of proposer head

**sproul** 21:34
Yeah from discussions with <@388610194608750595> it seems some of the relays and builders are already doing this. However when I was testing on Ropsten none of the relays were giving me blocks. I need to try again on Goerli

**sproul** 21:35
I’m not sure how the Vouch thing will work, it seems like Vouch could select a payload and then the BN would ignore it and request one with a different parent. What does the relay intercept do in this case <@144468805697929216> ?

**jgm** 22:37
Vouch would fail to provide the execution payload, so the blinded proposal would fail and Vouch would fall back to requesting a local block. At current that's not too bad given the infrequency, however if it is more common that could be an issue.

I suspect if we have a couple of seconds in which to fetch the execution payload and request the blinded block we should be okay in all but extreme scenarios, one second may see higher numbers of these failures.

An alternative would be some sort of API request that states that block building is starting, and locks in the parent. But that seems quite niche for now (not sure how DVT are handling blinded blocks but if they do something similar to Vouch the issue may become more widespread.)


### 2022-12-09

**m.kalinin** 07:14
I suspect that a built block will often be non-timely if we haven't started the build process during two seconds into a slot interval. If a payload is supplied by a block builder thus provided instantly then the risk is lower

**potuz** 07:40
in our expected implementation of proposer head, there's always the possibility that we start the build process right before proposing: if we sync a late block we do not call FCU: we would call FCU at 6s with the previous parent as we always do when a block is not seen. If by 10/11s the incoming block hasn't gathered enough votes, we don't do anything. But if we're unlucky and when we check at 12s and the incoming block did manage to get the threshold, then we will propose in top of it with no time to produce a block

**m.kalinin** 08:57
Where start of the block building falls into in the most of such cases? Before one or two seconds into a slot? Not considering 0th slot of each epoch because `get_proposer_head` isn't used for these slots

**potuz** 09:09
So in these cases the start of the block building would be about 30ms into the slot, certainly before 1s

**metachris_** 10:12
Can you point me to a reference or give me a tl;dr re `get_proposer_head` changes and the question regarding relays and builders?

**metachris_** 10:13
block building usually starts as soon as possible, our builders start as soon as a newPayload event is received internally in the beacon node

**m.kalinin** 10:28
With `get_proposer_head` implemented proposer may deviate from proposing a new block on top of a block referenced by `get_head`, and favour proposing atop of the parent of the head block. There are a number of conditions when it will happen, the main one is when the head isn't a timely block.

The most important part for builders is that proposer makes its own local decision whether to propose atop of the head or its parent. Thus, builders should be ready to offer payloads built atop not only each viable head but also atop of a parent block of each viable head.

**sproul** 11:47
What Mikhail wrote above is a good summary

I think previously you said that builders will build payloads on “all viable heads”, which maybe I was too eager to interpret as “including the parent block when the block is late”

**metachris_** 11:48
Thanks for the context! Pinging <@861612909854588938> to chime in about the block building specifics here.

**sproul** 11:54
For ease of reference this is the spec: <https://github.com/ethereum/consensus-specs/pull/3034>

Builders could use some of the same heuristics as BNs when deciding whether to build on the parent, i.e. block is late, the re-org is a single-slot, proposed block is not the first block of the epoch, etc. While the feature is being rolled out it’ll then be a gamble as to whether the proposer is using the re-org strategy and asks for the payload, but maybe that’s OK

**ruteri** 11:55
We do build on all heads including on the parent, but only when the previous block was delayed by over 6 seconds. Ultimately it’s the proposer that chooses, and we are just making sure there is a block for all viable proposer choices

**ruteri** 11:56
We follow Prysm’s implementation for this

**ruteri** 11:57
Also other builders are free to provide blocks however they see fit, they could build on the parent even without the reasonable delay

**m.kalinin** 11:58
It can be gamed but in the worst case proposer won't find viable payload bid and do a fallback to local EL which ins't a bad outcome.

**m.kalinin** 11:59
Note that the proposal uses 4 seconds boundary to treat block as non-timely

**ruteri** 12:00
So it’s even more relaxed than what we have. Nothing against

**m.kalinin** 12:02
~~It~~ The boundary in the proposal sounds more strict to me. What does "block was delayed by over 6 seconds" mean in the context of your statement? Is this "not received after 6 seconds into a slot" or "not received after 6 seconds passed since attestation threshold"?

**sproul** 12:10
This sounds great! Thanks for the input <@861612909854588938> 

Seems like we’d be safe to roll it out in clients and even if a few local fallback blocks are built, the builders have a good financial incentive (2 slots of ME) to anticipate the proposer’s decision

**ruteri** 13:57
6s after slot start

**m.kalinin** 14:35
I see. Note that `get_proposer_head` uses 4s which is a more strict threshold


### 2022-12-11

**potuz** 05:09
We haven't finished implementing this as we are waiting for the spec to consolidate, will `get_proposer_head` on prysm be useful to you? In particular, we are thinking on being a bit more aggressive than currently in the calls to FCU, so currently we declare the block as missed at 6 seconds and we call to start building a block. We will need statistical analysis and it will take some time adjusting constants but I strongly suspect that an optional strategy is to do this a little after 4 seconds instead. On the other hand, is a block comes now at say 5 seconds, we will call FCU with that head. When we implement this we will never call fcu on late blocks until at least 10 seconds. No matter when the block arrives. Please do get in touch with me or <@363800010518822915>  if any design decision of prysm in this space affects builders as this may disturb the network

**potuz** 05:14
The 6 seconds is a number we arbitrarily used to declare a block was late and call fcu if no block has arrived. This is of no consequence currently since we will update this FCU as soon as the incoming block is synced, so having a number less than 6 would result in many calls to the engine to produce blocks that will then be updated immediately afterwards. With the proposed changes we will delay calling FCU to a later time (I believe LH does it still at 11.5 and we will be aiming for 10s) so that allows us to lower that 6s to something much smaller like 4

**ruteri** 12:00
Can you point me to the spec or PR?
Currently we had to implement a custom call (payloadAttributes, https://github.com/flashbots/prysm) - would be great if we could use get_proposer_head instead. The builder does need to know when to call it though. We could trigger it after every newPayload/FCU/4s into a slot if it’s not a “push”.

**potuz** 15:25
Not yet, here's a first PR but we stopped developing it until the spec merges <https://github.com/prysmaticlabs/prysm/pull/11511>


### 2022-12-12

**ruteri** 14:46
Looking at the PR it's not immediately obvious how we could use it in block building, since it doesn't involve any customization points. I've subscribed to the PR and will chime in as it progresses.

**potuz** 14:47
yeah, that will come much later I'll ping you when we start implementing this

**sproul** 23:53
<@861612909854588938> It would be great if the Flashbots builder could build on the parent when the block is later than 4s 🙏 I've been trying to get some re-orgs on Goerli but so far the only builder giving me re-org blocks is BloxRoute: <https://gist.github.com/michaelsproul/720459c93f20ee61911ab1732337f7ca>

There have been several cases where Lighthouse has pulled off a re-org on a block that was 4-6s late, using a local execution payload, e.g. <https://goerli.beaconcha.in/slot/4529267>


### 2022-12-13

**nishant0** 06:10
<@602753420033785856> Has lighthouse been deliberately causing re-orgs in goerli ? If you guys have, from which day did you start with it.

**sproul** 06:15
Yes sorry, I meant to announce this. We've been running the re-org strategy since 9 December 07:00 UTC

We are not purposely proposing late blocks though

**nishant0** 06:18
ah ok, that is a relief
cc <@755590043632140352> 

We saw a spike in re-orgs for our latest release candidate and thought we had broken something. But we can rest easier now that we know it isn't our fault 😆

**arnili** 16:35
since we're in the context of maximum extractable value here shouldn't the choice always be to orphan if you can orphan? this allows you to build a larger block and pick up all the value of the orphaned block yourself
so looking at the incentives it should not be about how late a block can be to allow us to still build on top of it, but the other way around: how certain are we that we can orphan it

**arnili** 16:36
as a proposer I always want to orphan the previous block and take the value for myself or not?

**arnili** 16:39
so proposers are incentivized to tweak this as hard as the network will let them get away with and orphan as many blocks as they can

**potuz** 16:41
This has nothing to do with MeV, this is about incentivizing timely blocks

**ralexstokes** 16:46
depends on if the previous block is more valuable than one you could build yourself

e.g. a block full of simple eth sends w/ nominal prio fees vs a 100 ETH liquidation that just hit your mempool

**ralexstokes** 16:47
i do think mev is relevant -- an incentive to delay publishing your block is precisely bc you have more time to gather more valuable mev-carrying txns and/or see if some kind of ex ante reorg is worth it

**arnili** 16:49
orphaning  a block allows you to build a larger one yourself - that will almost certainly yield a bigger reward for yourself than trying to build on top of a late block

**arnili** 16:50
unless you're part of a bad p2p neighbourhood you can be quite sure you can and should orphan already at the 4 second mark

**arnili** 16:53
there is only a need to squeeze the block back in if for some reason a majority saw the block before you - it might even be possible to ignore that edge case

**arnili** 16:54
what i'm saying is: trying to orphan should be the default for late blocks, not the exception

**potuz** 17:07
MEV is relevant only in that proposers have an incentive to produce blocks as late as possible. If this didn't cause any trouble to the network we wouldn't be changing the specs. Remembering that currently, until Michael's PR merges it's just blatantly against the spec to orphan late blocks. Hence our choice to call at 6 seconds was an optimization and a gamble rather than a conservative choice

**arnili** 17:16
that clearly shows how early we still are in this staking game, if this were anything as competitive as mining is/was larger stakers would hire own developers to make their nodes take the decision that yields the highest returns no matter what some spec says

**potuz** 18:50
That may be happening, but won't happen on stock clients as it didn't on PoW

**arnili** 19:21
which may turn out to be a bad thing, if larger stakers can yield higher returns because they run a private client that is better aligned with the incentives this favours centralisation

this is also where this misunderstanding came from: in my eyes incentives are the spec, doing whatever yields the highest returns is fair game to me - if we don't like the results we should change the incentives

**arnili** 19:38
probably won't matter though - it will only take a few orphaned blocks to get these chronic late proposers in line and we'll not hear from it again

**sproul** 20:26
this is what the new spec aims to do as much as possible, while minimising complexity

**sproul** 20:34
I mostly agree with this, the re-org strategy has been viable ever since proposer boost was added and yet I don’t know of any large stakers that have run it on mainnet. More than a year later we’ve merged the implementation in Lighthouse and will publish it in our next release.

I also agree the protocol incentives need tweaking, even the re-org strategy isn’t really good enough to fully incentivise timely block publishing. A proposer can still grief the network if they publish their block on time to ~40%+ of validators, I want to see if we can do better than that and get as close to ~50% as possible. This will likely require tweaks to fork choice (“block-slot fork choice”) which are still a matter of active research

**jgm** 20:37
Worth noting that outside of malicious intent, the current system also punishes attesters who are timely in the face of proposers who are not.  Harsher punishments for late proposers (_i.e._ non-inclusion of the block) is very much something that the wider staking community would welcome.

**jgm** 20:38
(Although I do worry about it going in on something other than a hard fork boundary, given the instability that was seen when proposer boost went in piecemeal to the network.)

**arnili** 20:43
distributing a "secret" to 40% of any population of which most participants are honest and share it further seems rather impossible unless i'm missing something here

**arnili** 20:47
and yes, it surprised me too that really nobody is orphaning late blocks with proposer boost - even a naive approach such as "i believe my view on the network is correct and i orphan everything i haven't seen until see 4 second mark" would probably yield a net positive outcome in rewards

**sproul** 20:48
The proposer can broadcast the block with a delay such that it will reach 40% of the network before the 4s attestation deadline. It’s non-trivial, but one of the attack papers tested this and determined it was feasible

**sproul** 20:49
<https://arxiv.org/pdf/2110.10086.pdf>

**sproul** 20:51
True, that was chaotic, however I think this is *much* safer to roll out piecemeal. The re-orgs are at most 1 block deep, the parameters are set conservatively by default (re-org under 20% rather than 40%)


### 2022-12-14

**potuz** 09:38
Oh the threshold was set at 20%? We were thinking on defaulting to 10%, that's good to know. Have you ran measurements on Goerli with different parameters for when to declare the block late and when to count attestations? We were thinking 4 and 10 seconds for those, but will need to also test with all pairs 4,5/10,11


### 2022-12-15

**sproul** 21:01
I haven’t done any measurements like that, I kind of wanted to just keep the early fork choice update at 11.5 seconds to minimise the length of time during which Lighthouse’s fork choice view diverges from what it should be.

Tweaking the lateness deadline could show some promise, but I’d need to add some more tracking for mispredictions vs block arrival time


### 2022-12-16

**potuz** 10:50
My thinking about having the observation window at 10s instead of 12 is that aggregations come typically fast and if we catch enough votes to beat the threshold then we still have 2 seconds to build the block. This of course is based on my admittedly naive idea that we should be engineering thinking on local building

**arnili** 19:30
with just a small sample size i'm able to check all my builders, decide it's not worth it, build my own block, import it and attest on it in 1200ms

**arnili** 19:36
there really should be enough time if everyone started their duties in time

**sproul** 19:55
you probably have the advantage of having sent a forkchoiceUpdated message to your execution node some seconds prior though

in the case Potuz and I are discussing that gets suppressed until the 10s/11.5s mark

**sproul** 19:56
(because of a re-org misprediction: we think we will propose on the parent until we process the attestations from the current slot and realise that we must propose on the current block)


### 2022-12-17

**arnili** 03:30
just following the spec, shouldn't the most logical solution be to update the fork choice in second 8 to 12 (possibly multiple times) and to request a block to be built at second 0 or is that simply not fast enough and we have to rely on previously built cached blocks?

**arnili** 03:31
if i remember correctly actual block building is part of the first interval, so there should be enough time


### 2022-12-20

**jovanka_** 14:39
Hi guys, I am trying to understand rewards. I was convinced that block proposer receives also some reward for proposing the block, but when I went through Ben Edgington's eth2book.info (https://eth2book.info/bellatrix/part2/incentives/rewards/) it seems that block proposer only gets rewards from including attestations. Am I right?

**jameshe5018** 15:20
no you get rewards for attestations, but also if you're lucky enough to propose a block you get fees as reward ( not some set amount like with pow)

**jovanka_** 15:39
Hmm but the equations on the link above prove that you can quite precisely determine the reward

**jovanka_** 15:42
Or when you say "fees" are you referring to so called "tip" for transaction inclusion?

**pietjepuk** 15:56
I mean, a different question to ask is, why would we want to pay a block proposer for doing nothing useful (i.e. not including attestations, slashings, etc)?

**jovanka_** 16:02
Most of the sources online are nonchalantly calling it "reward for proposing a block" or similar. Thus, I thought proposing also brings some reward by itself. I though it is just one of the rewards that also helps to keep nodes encouraged to validate and hopefully propose every now and then

**arnili** 16:04
including attestations and sync committee signatures is a very reliable and predictable amount and it's in everyone's interest to include them, you can think of it as the "base reward" if you like

**arnili** 16:08
while the network is in clear consensus you will have one well aggregated (95%+) attestation per subnet for you to include at each slot plus a little extra if you have space for them

**jovanka_** 16:14
Thanks for response! Yes, I agree, but the point of my question was to check if there is any reward for just pure act of proposing a block (without including attestations) and it seems that there is actually not

**arnili** 16:16
care to elaborate why one would chose not to include attestations (and still expect a reward in return)? purely hypothetical?

**arnili** 16:21
this would be like a delivery service that gets paid per item, comes to your door but brings no items, wonders why it doesn't get paid 🤷‍♂️

**jovanka_** 16:25
I meant in addition to rewards received for including attestation, I thought that there might be also reward for act of proposing as well. Like sum_reward = reward_for_proposing + attestations_inclusion_reward

**arnili** 16:32
current total rewards for just doing what the network expects of the proposer is quite reliably ~0.031ETH though, that's clearly enough of an incentive

**jovanka_** 16:40
Hmm can you please point me how you reached (or from where) this number of 0.031 ETH?

**arnili** 16:41
just take any validator that recently proposed, beaconchain explains the balance change if you hover the value: https://beaconcha.in/validator/452934

**jovanka_** 16:42
Ahhh you mean the consensus income :D?

**jovanka_** 16:43
Yeah, that is probably just sum of attestation inclusion rewards

**arnili** 16:44
"consensus income" is mainly rewards from making and including attestations

**jovanka_** 16:44
Yep

**arnili** 16:47
so you meant some sort of EL base reward? there is none, if i'm not mistaken EL does not create any more coins since the merge

**arnili** 16:49
etherscan also shows this as plain zero
[attachment: image.png]

**jovanka_** 17:01
Yes, I guess you can look at it like that. You are right, there are no more block rewards. If I am not mistaken now you can only get "tip"


### 2022-12-22

**odyxes** 08:48
Is there an explanation somewhere about why we do not finalize checkpoints older than 4 epochs?

**potuz** 13:26
Attestations are valid for only one epoch

**potuz** 13:26
<@357182713440239623>

**potuz** 13:26
You could finalize an older checkpoint by importing old blocks though

**odyxes** 13:56
Yes, I was thinking about something related to this rule, but in this case, why 3 epochs isn't enough?

**potuz** 17:51
yes, and we only finalize max 3 epochs ago. 
```python
    # The 2nd/3rd/4th most recent epochs are justified, the 2nd using the 4th as source
    if all(bits[1:4]) and old_previous_justified_checkpoint.epoch + 3 == current_epoch:
        state.finalized_checkpoint = old_previous_justified_checkpoint
    # The 2nd/3rd most recent epochs are justified, the 2nd using the 3rd as source
    if all(bits[1:3]) and old_previous_justified_checkpoint.epoch + 2 == current_epoch:
        state.finalized_checkpoint = old_previous_justified_checkpoint
    # The 1st/2nd/3rd most recent epochs are justified, the 1st using the 3rd as source
    if all(bits[0:3]) and old_current_justified_checkpoint.epoch + 2 == current_epoch:
        state.finalized_checkpoint = old_current_justified_checkpoint
    # The 1st/2nd most recent epochs are justified, the 1st using the 2nd as source
    if all(bits[0:2]) and old_current_justified_checkpoint.epoch + 1 == current_epoch:
        state.finalized_checkpoint = old_current_justified_checkpoint
```


### 2023-01-15

**arnili** 22:53
very nice to see lighthouse start orphaning/reorging late blocks 👍


### 2023-01-19

**arnili** 16:11
and as expected it only took 16 orphaned blocks to put this whale back in line: https://beaconcha.in/slots?q=Legend
this was the single biggest source of (intentionally) late blocks

**sproul** 22:57
gottem 😎


### 2023-01-20

**dapplion** 00:57
GG


### 2023-02-22

**owl4219** 18:14
Can anyone explain security implications of this issue to Eth2 PoS? https://github.com/cfrg/draft-irtf-cfrg-bls-signature/issues/38 
Though this PR is merged into irtf draft, it doesn't yet seem to be implemented in blst 0.3.3 (it follows irtf draft v4), which is used by lighthouse client 3.4.0 by default: https://github.com/sigp/lighthouse/blob/38514c07f222ff7783834c48cf5c0a6ee7f346d0/crypto/bls/Cargo.toml#L23
Am i misunderstanding anything?

**sproul** 23:00
Lighthouse actually uses blst 0.3.10 in v3.4.0: <https://github.com/sigp/lighthouse/blob/38514c07f222ff7783834c48cf5c0a6ee7f346d0/Cargo.lock#L769-L770>

the 0.3.10 is semver compatible with the 0.3.3 dependency spec, so it got upgraded to automatically

**sproul** 23:01
as for the vuln, I think we already deal with this in our usage of `FastAggregateVerify` at the spec level, although it's been a while since I looked in detail

**owl4219** 23:03
Oh right forgot the fact that it's semver, but still I don't think 0.3.10 have that suggested fix implemented?


### 2023-02-23

**benjaminion** 06:02
I'm reasonably certain that we are not using `AggregateVerify` anywhere in the current spec, and that we would check for message uniqueness if we were to. So this issue does not affect the consensus layer currently.  Definitely worth being aware of, though.


### 2023-03-02

**garvit_electron** 11:07
Hi everyone,

This is Garvit from Electron Labs. I need some help from the community. We are doing some research on creating Eth2 light clients *that can cause validator slashing*. (The current Altair LC is not accountable - https://prestwich.substack.com/p/altair).

We wanted someone with good knowledge of Eth2 consensus to have a look on our work and provide feedback. Anyone here who could help us?

**sproul** 11:36
I’m happy to give it a look (I’m a Lighthouse dev), you can DM me.

<@881905303011086387> has also written a draft spec to make sync committee messages slashable and would be the most qualified in this area

**garvit_electron** 11:42
Thanks a ton. DM'ed you 🙂

**etan_status** 14:02
"draft spec" is not really a "spec" yet, but have drafted an approach that could work for sync committee slashing of most attack scenarios:
https://github.com/etan-status/consensus-specs/commit/lc-slashing


### 2023-03-10

**odyxes** 08:21
Is there a reward for block proposers for including new deposits? I didn't manage to find where it was in the specs

**sproul** 08:46
there’s no reward, but they are forced to do it when new eth1 data is voted in (honest majority assumption)


### 2023-05-11

**zemse** 15:32
Hey guys, I'm working on a proof of exploit impl, just have a consensus related question. 

Scenario: There is a hacker who has proved to team (using zk magic) that they know an exploit that would steal $100M from a smart contract and starts to negotiate bounty with team e.g. $1M (which may or may not be deemed fair). However, the team thinks they can just spend around $100K on security experts to guess the exploit given enough time. So the team wants to call `pause()` on their smart contract asap. Hacker has already warned the team to not do this kind of thing. But the team actually goes ahead and patiently waits until their friend validator gets chance as block proposer who sneaks in a pause tx avoiding mempool. The friend validator does not agree to accept any bribe from the hacker.

Does the hacker has any way to deal with this situation? How can the hacker to use portion of $100M to bribe some validator to put their exploit tx before the pause tx? (Otherwise it will be common for teams to just pause the contract and it won't make sense for some hackers to responsibly disclose the exploit).

**lightclient** 15:39
Hmm i don't think there is a way to quickly enough bribe validators to not attest to the block and reorg the pause out

**zemse** 15:42
Is it feasible in theory to reorg?
edit: i've come across a related article
<https://www.paradigm.xyz/2021/07/ethereum-reorgs-after-the-merge>

**lightclient** 15:45
maybe if validators join a "bribe network" and give 100ms for bribes to come in before they submit their attestation, but otherwise i don't know if the bribe can be organized fast enough from the block being revealed to a large number of validators simply submitting their attestations

**0x_osprey** 20:49
well thankfully gasper did it's thing...


### 2023-05-15

**high_byte** 12:01
I don't think zk poex should be used for extortion. it should be used to mediate exploit disclosure to teams in a way that gives them enough time to close the exploit but not giving a working exploit to any party listening to the conversation, all while protecting privacy

**high_byte** 12:01
that being said, I highly doubt a hacker will try to extort via proof of exploit, they will simply exploit. at least won't be for a while until we see anything like that


### 2023-06-16

**dapplion** 07:27
Related to "Increase the MAX_EFFECTIVE_BALANCE", I'm looking at what effect have balance top-ups today. 

`MAX_SEED_LOOKAHEAD` is meant to ensure that validators strategically activating and exiting can only affect the seed 4 epochs into the future. Deposit top-ups alter the probabilities of proposers, so is that invariant broken w.r.t. to deposit top-ups once EIP6110 is active?


### 2023-06-20

**m.kalinin** 12:52
No, it is not broken because a top-up increases `balance`, and `effective_balance` update is still happening at the epoch processing


### 2023-07-01

**dhaker.benkraiem** 15:01
Hello everyone, I need someone to help me How the base fee per gas are dynamic precisely how to decrease

**sky.cactus** 16:36
Please don't spam the same message to multiple channels.


### 2023-07-04

**safa0182** 01:03
hello I want to check an information, is the validator penalty rate when it is absent or inactive in the network is (basic reward *3) per era

**dapplion** 15:51
Why is the balance of a slashed validator decreased immediately on `slash_validator()`? What invariant security property would be lost if the balance was only reduced on `process_slashings()`

**dapplion** 15:52
Why is a slashed validator not allowed to withdraw until `EPOCHS_PER_SLASHINGS_VECTOR` if correlated penalties (`process_slashings`) are applied on `EPOCHS_PER_SLASHINGS_VECTOR // 2`?

**potuz** 17:01
For the latter: there may be more technical reasons, but definitely it's good to have extra slack to have time on social slashing


### 2023-07-05

**dapplion** 15:04
related point, why not apply correlated penalties at `EPOCHS_PER_SLASHINGS_VECTOR` instead of `EPOCHS_PER_SLASHINGS_VECTOR // 2`?

**ralexstokes** 16:47
> Why is the balance of a slashed validator decreased immediately on slash_validator()? What invariant security property would be lost if the balance was only reduced on process_slashings()
why not? its easier to just do it in place, rather than defer

**ralexstokes** 16:47
after spot checking a few things, it doesn't seem like it would impact anything to batch this one balance change at epoch boundaries

**ralexstokes** 16:48
so if that's equal from an effects perspective, i'd elect to smooth as much work out as possible over the epoch, rather than batch everything every SLOTS_PER_EPOCH

**ralexstokes** 16:52
> Why is a slashed validator not allowed to withdraw until EPOCHS_PER_SLASHINGS_VECTOR if correlated penalties (process_slashings) are applied on EPOCHS_PER_SLASHINGS_VECTOR // 2?
they probably could other than the fact that the current design has additional disincentives against slashing we may as well keep -- 1) opp cost of locked stake, 2) additional inactivity penalties

**ralexstokes** 16:53
> why not apply correlated penalties at EPOCHS_PER_SLASHINGS_VECTOR instead of EPOCHS_PER_SLASHINGS_VECTOR // 2?
the `// 2` factor means you sample from the middle of the rolling window of all slashings, and use this value to tally the cumulative slashings

if you waited until the full length of the window, there could be stuff ahead of you that you should be penalized for that you otherwise would not

**dapplion** 23:24
In the spirit of correlating penalties of other network participants future actions should weight equally to past actions. If some event causes a mass slashing equally spaced over `EPOCHS_PER_SLASHINGS_VECTOR // 2`, the first affected will be penalized much less than that last


### 2023-07-07

**potuz** 10:05
That's unavoidable on any window that you use


### 2023-07-11

**0xdhruv_** 13:56
Hey guys!
I have a doubt regarding reorgs, don't know where to ask so asking here. Is there a possibility of long reorg happening in ethereum PoS of greater than 2 epochs? Or since the blocks deeper than 2 epochs are considered finalised, it is impossible?

Tagging <@539495253418180618> for visibility 🙏

**sky.cactus** 14:36
In theory, anything that isn't finalized can reorg.

**sky.cactus** 14:36
And there is no hard guarantee on time to finality (the chain can, in theory, fail to finalize indefinitely).

**sky.cactus** 14:37
Pragmatically, finality will probably happen on schedule except during an attack and reorgs probably won't be more than a handful of blocks deep.


### 2023-07-20

**lincolnm** 13:21
Hey everyone, I'm part of the Ethereum Protocol Fellowship and planning to research Single Slot Finality for both that and my Master's thesis. Is there anyone who's been working on it who has suggestions on what I should explore or questions I should attempt to answer? Or has suggestions for who I should reach out to?

**dapplion** 13:43
Last literature I've seen are this notes from Vitalik, https://notes.ethereum.org/@vbuterin/single_slot_finality
<@862973562243252234>  proposed Horn on Nov'22 which is related to SSF https://ethresear.ch/t/horn-collecting-signatures-for-faster-finality/14219 and still a relevant research path
<@520034910149410861>  expressed the dependency of SSF for ePBS which might have bumped the current time investment on the topic, he  might know more

**lincolnm** 13:58
Thank you! Will look into those resources


### 2023-07-22

**safa0182** 18:48
hello to all ,  can anyone help me with any information on the subject of bloxkchain mobile for validators, can validators run their node by phone, or are there still problems preventing this?


### 2023-07-29

**harpaljadeja.eth** 17:13
Hi folks a few questions

How can honest validators ignore the fork choice chain (selected by LMD-GHOST)?

Won't they get slashed? Is it that only participation is mandatory, and agreeing with the correct chain doesn't matter?

How can honest validators decide to forcibly remove the attacker with majority attestation power?

How can they destroy the attacker's stake?
[attachment: F2OAzH4XAAAQ_7A.png]


### 2023-07-30

**potuz** 10:58
There are only three slashable offenses: 1) proposing two different blocks for the same floor
2) attesting for two different blocks in the same turn
3) another technical condition on attestations called a "surrounding attestation".

Voting for a non canonical chain or a minority chain is not slashable. Nor should it be: honest validators may be eclipsed or be on a networking isolated environment. What would happen in this scenario is that from the point of view of the (evil) majority chain, the minority validators will be off line, and they will be losing balance accordingly


### 2023-08-22

**safa0182** 11:47
Hello, I want to collect a dataset for the activities of validators. For each activity, I would like to know the value of gas consumed as well as the resources consumed to succeed, and also the degree of activity of the network. My goal is to estimate the value needed for each task. I would like to know if this idea makes sense or not.

**sproul** 12:02
validators don't pay gas for any of their activities (attesting, producing blocks, producing sync committee messages, etc)

**sproul** 12:03
withdrawals are also gas-less, and so are exits/slashings/address change messages. It's all "free"

**safa0182** 12:52
I mean the Gas Used

**pietjepuk** 21:05
0


### 2023-09-04

**mxs_** 13:28
Hello, not sure if this is the right place, regarding efforts to increase scalability and the security<>decentralization<>scalability trilemma, are there places / works / designs towards reducing the number of attestations?

i.e: something among the lines of defining a scaling factor N, have (active_validators_count/N) validators to attest during an epoch, have rewards & penalties be multiplied by N (which would move the cursor a bit away from security towards scalability). ~set of participating active validators could be a % N based on their index the active set to avoid introducing new structures. Just interested in reading material in that direction or similar to understand the trade-offs.

**potuz** 14:42
There is an effort to increase the maximum effective balance, which in theory, if many pools/validators opt-in, should reduce the number of attestations.


### 2023-09-06

**dapplion** 08:11
What you are referring to specifically is validator set capping. It is mentioned in this post by Vitalik, but I'm not aware if there's more indepth exploration of the idea https://notes.ethereum.org/@vbuterin/single_slot_finality#Idea-2-validator-set-size-capping


### 2023-09-08

**hroussille** 09:30
Hi everyone !
Currently working on Ethereum 2.0 particularly the notion of safety. 
The inactivity leak in the case of a fork and network partition seem to allow finalizing both forks. Is that correct?
If so, is there any reconciliation mechanism? (not really sure about what could be done here if two validators have conflicting canonical chains anyway).

**pietjepuk** 17:25
> The inactivity leak in the case of a fork and network partition seem to allow finalizing both forks. Is that correct?
Yes, this has happened before in test setups as well

> If so, is there any reconciliation mechanism? (not really sure about what could be done here if two validators have conflicting canonical chains anyway).
The canonical one (as far as a validator is concerned) would be the one the validator has been following and has been attesting to for months/years, not the other one that appears out of nowhere. This weak subjectivity period is also why we have checkpoint sync

**hroussille** 19:14
Thanks for your answer ! 

Okay I think I get it, then a syncing node would end up on chain A or B depending on it's subjectivity checkpoint I guess ? 

Would syncing even be possible without a subjectivity checkpoint ?

**pietjepuk** 20:12
> Okay I think I get it, then a syncing node would end up on chain A or B depending on it's subjectivity checkpoint I guess ? 
Correct. You have to ask your (trusted) friends what the current head of the chain is, and walk backwards from there. If you're synced, you can just keep following the head without issue. It's only when you're behind a couple months (weak subjectivity period), you have to ask your friends again.

> Would syncing even be possible without a subjectivity checkpoint ?
Sure, I think you're then just relying on luck to end up on the right chain. I think, without checkpoint, clients sync block by block starting from genesis. Actual CL devs probably know better what clients do though, maybe they listen to gossip for the latest block.


### 2023-09-09

**ajsutton** 00:17
You’re right about syncing - it’s basically block by block and a complete crap shoot as to whether you wind up on the right chain or not if you don’t have a checkpoint within the weak subjectivity period of some kind.


### 2023-09-19

**yokem55** 23:56
Small question about what happens when validators are ejected at the ejection balance during a non-finality situation - It seems to me that the ejection should immediately remove the low balance validators from the active set, similar to a slashing, and then the ejected validators would have to go through the exit queue where they would continue to bleed out. That would restore finality fairly quickly. 

Or, is it that the ejected validators continue to be part of the active set, and are simply in the queue to exit waiting for removal? If that is the case, if the participation rate is low enough (say the current situation on the first attempt at holesky), finality is never  gotten back because *all validators* eventually hit the ejection balance?


### 2023-09-20

**potuz** 01:18
The ejection procedure helps in case there's a large chunk of validators (say 34%) that are offline or equivalently on a different fork. Then those validators will bleed at a different rate than the active validators in the current fork. Eventually the offline validators are gone and finality is restored. This mechanism does not help recover from a bug in which 100% of the network can't produce a block and everyone is offline. Now, answering your question explicitly, the ejection mechanism triggers `initiate_validator_exit` which is just like any other exit

**yokem55** 02:00
That effectively means that there is a minimum viable participation rate needed to effect a recovery?  So, do we know what that minimum viability rate is? Right now - the first holesky attempt seems to be producing a block in about 10% of slots. Because the block rate is too low,  an otherwise properly attesting node seems to only be getting 15-20% of its attestations into the chain. That's probably too low to ever be able to recover it. Would something like 30% of slots getting proposals be needed?

**pietjepuk** 14:30
No? It's a quadratic leak (for the offline validators) if there's no finality, so it'll resolve itself quickly

**yokem55** 16:01
The question is - how 'online' do the online validators have to be to avoid hitting the ejection balance themselves while they wait for the exit queue to clear? Is getting 10-15% of your attestations in enough? Or if not, what is that threshold?

**pietjepuk** 16:52
Well, to avoid hitting the _ejection_ balance, just about anything non-zero would suffice assuming there are a lot of others that are fully offline. To avoid losing any ETH at all, I think about 80%

**pietjepuk** 16:54
Found this explanation good way back when current accounting was introduced https://youtu.be/iaAEGs1DMgQ?t=1042

**pietjepuk** 16:58
Well, on second thought, I think you're right that even with 10% you might end up hitting the ejection balance, just because exiting (but offline) validators still have proposal duties

**pietjepuk** 16:58
but the blocks that _are_ there should have plenty of room for attestations is my guess, but that depends on the size of the network


### 2023-09-21

**potuz** 00:11
Perhaps I'm missing something but I thought the first attempt to Holesky could not have a single valid block, therefore no validator can be "online"

**sproul** 00:51
some validators managed to produce blocks by re-generating the EL config and keeping the CL config the same

**sproul** 00:51
we could have rescued the whole network if we'd been dedicated to this approach


### 2023-10-11

**odyxes** 08:56
> Yes, this has happened before in test setups as well
Do you have a link with more details on what happened exactly? How fast finalization was recovered and so on?

**pietjepuk** 08:58
Nope, it was just some message here in Discord a long time ago. Not easy to find unfortunately

**odyxes** 09:17
If anyone else has data concerning a test of a fork during an inactivity leak, I'm interested

**potuz** 10:21
You can test this simply by having a single devnet and keys distributed among two separate and not connected beacons, you can start forked since genesis

**odyxes** 15:58
Yes I have simulated the time it would take in different settings, but I was looking for confirmation of my data


### 2023-10-13

**namngrg** 05:49
Hi, is there a good resource to read about all the consensus mechanisms?

**abcoathup** 07:29
Ben's Upgrading Ethereum book: https://eth2book.info/

**namngrg** 08:13
This is particularly for pos, I was asking in general - diff types possible.

**namngrg** 08:17
Vague idea - is it possible to have a unified pool for staking for a consensus mechanism for different l2s with **decentralized sequencer** (otherwise staking wont be needed (?) ).

Maybe some research has been done on this or similar previously

**namngrg** 08:29
<@755590043632140352> any views?

**m.kalinin** 08:37
There are a number of shared sequencer solutions. Re-staking can also be considered as a security pool provider for different solutions including L2s

**potuz** 10:52
Quite a lot of literature has gone in the later years about decentralized sequencers. What you're mentioning with staking sounds like Drakes "based rollups". Decentralizing the sequencer does not even need to stake it in principle. There are solutions without the sequencers being permissionless. There are solutions that only guarantee for censorship and there are solutions that also take into account tx ordering and MeV extraction. I'd recommend reading this survey to at least take a look at the kinds of properties that people have been looking at. <https://arxiv.org/pdf/2310.03616.pdf>

**m.kalinin** 14:31
Interesting reading! Based rollups are definitely the way to decetralize a sequencer with an ultimate security properties because in this case a rollup relies on L1 security which is the utmost one. My gut on emerging shared sequencers technology is that L1 consensus is slow and it could be too costly to frequently interact with L1 (even if consensus would be faster). Cross-rollup composability that shared sequencers announcing to provide seems arguable to me

**potuz** 14:36
I would disagree with this, I think there are many different guarantees that L2 users want from their decentralized sequencers without affecting their UX. I think there are many much more efficient ways of decentralizing sequencers that cater less to a MEV extracting market of off-protocol builders and protect users interests instead.

**m.kalinin** 14:38
Is the point about slow and expensive L1 consensus the one you disagree with?

**potuz** 15:06
There are many tradeoffs, centralized setups are inherently faster, off-loading block production also benefits some players without any single way of policing transaction order. There are decentralized systems that provide censorship and no-frontrunning guarantees, with the same latency or similar latency to fast L2s, the tradeoff being that the sequencers are not permissionless. Decentralization != permissionless.

**m.kalinin** 15:16
I pretty much agree with what you're saying, especially, with the point on many tradeoffs. In my view permissionless sequencing can be achieved with relatively low overhead on the BFT consensus side, this consensus can also enforce censorship resistance and no-frontrunning. The tradeoff here is the level of security that this BFT consensus can provide and UX (including transaction costs). L1 provides high level of security but as of today can be expensive and slow depending on user needs

**potuz** 15:20
I believe you in all, except perhaps the no-frontrunning part, I'm aware of some such mechanisms, but none practicable with the L1 validator set

**potuz** 15:21
If anything it seems to me that all the based rollups mechanisms (and even our own L1 structure right now) tend to be centralized and trusting in very few players to prevent front-running.

**m.kalinin** 15:22
A small validator set if trusted can agree on the order of transactions with relatively low overhead. The problem here would be trusting the validator set

**potuz** 15:24
With a small validator set you can do this in a trustless manner

**potuz** 15:24
or at least you can bound the number of malicious validators in a set that break the system

**m.kalinin** 15:27
The problem is that a small validator set is susceptible to bribing. The trust assumption depends on how this set was elected and who are the real authorities behind its participants. Though, if there is evidence of bribery then the set can be changed, potentially via social consensus

**m.kalinin** 15:28
Sorry, i have to sign off for today (late Friday evening). Thanks a lot for discussion! I think it remains open and we can proceed with it here or in some other venue


### 2023-10-15

**namngrg** 15:56
Thanks for sharing this amazing article! Took me a day to digest everything and it definitely makes a lot of sense and gave me a better understanding.
 
Glad this started a constructive convo with <@425572898787426305> 🙂


### 2023-11-02

**jgm** 08:15
Curious about fork choice (which I'll happily admit is an area in which I have very little knowledge).  Recent block on holesky https://holesky.beaconcha.in/slot/250369 arrived at my beacon node late (~6.5s into the slot).  Because of this it had 0 attestations.  But the next block still built upon it.  Is this correct/expected behavior?

**ajsutton** 08:42
Yes that’s expected. But some clients will try to reorg out late blocks and proposer boost makes that possible. I think that’s close to getting merged into the actual spec but I don’t think it’s there yet (might be wrong).

**ajsutton** 08:43
Attestations only choose between two forks. If there’s no other choice you just keep following down the chain to the last block even if it has no attestations (otherwise you wouldn’t see it as the chain head so wouldn’t attest to it and the chain would go nowhere)

**jgm** 08:54
I'd have assumed there would be a different rule for "block for current slot", as you say otherwise you would never add it to the chain, but when it comes to build on top of it that there would be an implicit "parent or grandparent?" style rule that would allow the current head to be removed if there had been no votes for it.

Would proposer boost address this, though?  I thought that it gave lower weightings to attestations for late blocks, but if a block with 0 attestations is built upon it doesn't seem that relative weights will count for much in this situation.

Or alternatively: why, as a block proposer, wouldn't I wait for ~5s into the slot before proposing given that I'm likely to gain higher transaction rewards as a result?  It doesn't seem that my chances of being orphaned are that high as long as the block is propagated before the next slot starts.

**ajsutton** 09:39
Proposer boost is what allows proposers to reorg the block out and because they’re on time they can outweigh the late block even if it got some attestations. But if the proposer doesn’t choose to reorg the block out then it will get included. That’s why Lighthouse has been so keen to get the late block reorg rolled out - without it there is no incentive to not just wait longer. Now that some clients do support it you risk having your blocked reorged out if it’s late but will sometimes get away with it.

**ajsutton** 09:39
Eventually I suspect all clients will try to reorg out late blocks to punish late block producers.

**sproul** 09:40
It also stops proposers from waiting 11s to harvest more MEV, and griefing all the attesters as a result

**sproul** 09:43
The late re-org spec is getting very close to being merge-able

**potuz** 12:44
Also notice that the client distribution on Holesky may be very different than mainnet. With lighthouse and prysm reorging by default, getting away with late proposals is hard on mainnet since about a year ago

**jgm** 12:59
Does this mean that lighthouse and prysm are using the method outlined in  https://github.com/ethereum/consensus-specs/pull/3034 ?

**potuz** 13:21
Yeah for about a year now


### 2023-11-07


### 2023-11-18

**yaxir137** 13:34
hi, quick question everyone!
if i want to create a redundant node,
i run geth and add enodes of the other geth to the geth on the new node
but how do i configure the redundancy for the lighthouse clients ?
lets say on the other node, i run beacon node (no validator clients ) and how do i sync them with beacon node from the previous node


### 2023-11-20

**dapplion** 19:03
hi! for questions regarding the operation of a client implementation it's best to ask in the client's Discord. You can find the invite here https://github.com/sigp/lighthouse#contact


### 2023-11-21

**yaxir137** 01:08
yep, already asked thanks


### 2023-11-22

**ethnical** 11:12
hey there, 
hope you are doing well I would to know some stuffs about the current ethereum working process
As there is attestation used by the committes in each slots (inside a epoch). 
A committe is at least 128 validators?
Now, we have almost 1M validators how many comittes are currently present inside a single slot for example?
I don't know if this clear, if not maybe someone has the discord of the ethereum for the builders/ security also
thanks
I tried to check more inside for example an random epoch
Like this one but in the randao value got a kind of data that I don't know: https://beaconscan.com/slot/7813471

**ethnical** 11:14
I was hoping to be able to see the numbers of comittee and the numbers of attestion on the current slots however but I should miss something there right?


### 2023-11-28

**dapplion** 12:40
The count of commitees is computed with this formula https://github.com/ethereum/consensus-specs/blob/dev/specs/phase0/beacon-chain.md#get_committee_count_per_slot and yes, they have at least 128 members and there's 64 committees per slot max. We are currently at the max


### 2023-11-29

**ethnical** 00:33
Thanks a lot!Do you know why there is not this informations displayed on the beaconscan or where can i found this information?


### 2024-01-14

**lincolnm** 01:12
I've been thinking about Vitalik's recent blog post about 8192 sigs per slot post SSF, particularly the third approach suggesting rotating participation. Is there a built-in mechanim or reason why a validator with a lot of stake would choose to put it all in one validator instead of spreading it out to mitigate the risks from, say, an inactivity leak? I know operational costs could be considered a disincentive to do this, but it also provides an added level of safety

**lincolnm** 01:14
Would it make sense to change the inactivity leak such that larger validators are penalized the same, at least at the start, as smaller validators, to ensure that the risk of running everything through one validator instance is not greater than fragmenting? Yes, it would in some sense increase centralization, but that seems to be the theme of the post (https://ethresear.ch/t/sticking-to-8192-signatures-per-slot-post-ssf-how-and-why/17989)


### 2024-01-15

**fradamt** 13:13
The way approach 3 is described in the post, it is possible to be in a scenario where most of the stake is held by pools that spread out their stake among small validators, so that even the trick of including all validators with balance >= M in every committee does not result in high economic finality (e.g. all validators just have balance 32 eth, M must be set higher than 32 eth to keep committee size < 4096, economic finality ends up being 4096*32/3 ~ 40k ETH). There are some things we can do to improve on what the worst case scenario is:
a) Cap in the worst-case, i.e., reduce to approach 1: set a minimum amount of economic finality. Do not activate new validators if they would cause economic finality going below this amount. In the good case (good stake distribution, not too much sybilling basically), we have high economic finality and no cap. 
b) Cumulative finality: we modify the protocol so that economic finality is cumulative over the committees. At the cost of added protocol complexity, the worst case goes from low economic finality to just a longer time to full finality (e.g., now we might get 40k of finality after the first finalization, a bit more after the second one etc... up to to 1/3 of the whole stake eventually). In the good case (one committee has enough economic finality), we basically revert back the non-cumulative protocol, have fast (full) finality and low lookahead, so we can still have fast withdrawals in the normal case

We might also be able to incentivize the good case. In option b for example, we could make issuance dependent not only on the total amount of stake but also on the stake of a committee relative to the total (which determines how fast fast full finality is): the higher the latter is, the more issuance approaches the maximum issuance for this total amount of stake. Pools are then incentivized to consolidate because they want overall higher issuance to collect more fees (h/t to <@555483069038198827> for the general idea).

**fradamt** 16:00
Another approach is to just run a slower full finality protocol with the whole validator set, which always guarantees full economic finality. For example this could work similarly to today, spaced out over multiple slots and epochs, but now only attempt to finalize checkpoints that are already "committee-finalized". This ends being quite similar to option b, where in the worst case we just have slower finality, except here it isn't cumulative. This is a small downside, but perhaps the whole protocol can be simpler this way.


### 2024-01-16

**potuz** 03:00
Can you describe what the advantage of b) is over the current mechanism?  Is is that reverting finality at each step is 1/3 slashable to the point of that finality? This looks to me as both quite doable and smart

**fradamt** 07:36
Yes, the advantage is that you still get economic finality immediately and building up over time, rather than it coming all at once after 2 epochs.


### 2024-01-22

**odyxes** 08:47
I'm looking at the rewards for block proposers in the consensus layer, and I see that their rewards are a portion (1/8th) of the attestation they include in their block. Does this mean that including an attestation that will only bear penalties for its validator does not yield any gain for the block proposer?

**jgm** 08:57
Yes.


### 2024-02-26

**giorgi3661** 17:59
hi all.  I had some confusions that I can't solve on my own 😦

**giorgi3661** 18:00
Assuming that there's 64 commitees in per slot and in each commitee of each slot, there's 16 aggregators, this results in the 1024 aggregator messages shared per slot. The reason for this is that if each commitee has 16 aggregators, they will share their aggregated message which will be of count 16, but since there's 64 committees, then we have 64*16 = 1024.

So in each slot, each can receive maximum of 1024 aggregated "Attestation". 

Since each commitee has 16 aggregators, there'll be 16 aggregated message broadcasted. It's highly possible that not all 16 aggregators will have the same "AttestationData" in there even though they were sent from the same commitee(while it should have the same attestationData, assume that they don't). So what does the node do at the verification step ? it has 16 aggregated messages from the same commitee, but different results. Not only that, there're 64 committes in the same slot, so 64*16 = 1024 aggregated results, which don't have to match each other(normally it would if all were honest and there was no propagation delay) but if they don't, how does node that verifies them decide which one of those is the better "attestationData" that it can remember/store in its state such as for the next propose block(in case he is a proposer), he puts it in the block ? I hope I made sense. Haven't even found a code of this in none of the documentations.


### 2024-02-27

**potuz** 00:10
Nodes keep the best possible aggregates they can using different algorithms. Prysm uses max coverage that you can read here: https://ethresear.ch/t/attestation-aggregation-heuristics/7265, you can read about lighthouse's here: https://lighthouse-blog.sigmaprime.io/optimising-attestation-packing.html

**giorgi3661** 00:20
Thanks for this. So basically I am right in what I said, it is just somehow each node decides to keep a single aggregation from those 1024 aggregations right ?

**potuz** 00:21
No, nodes keep several aggregations, a block can pack up to 128 different aggregates

**potuz** 00:22
I haven't vouched your numbers on the number of committees and aggregators though, it's late, I'm in bed with a cellphone and I'm lazy enough to pick up the consensus spec now

**giorgi3661** 00:22
so block proposer chooses 128 aggregations from 1024 right !

**potuz** 00:22
It doesn't need to pick, the node itself can aggregate

**potuz** 00:23
If the attestations are aggregatable

**giorgi3661** 00:23
Yes but it has to choose which one to aggregate from 1024 or it aggregates them all ? If so, 2 aggregations happen

**giorgi3661** 00:23
Aggregators aggregate and block proposer aggregate the aggregated ones lool

**potuz** 00:23
Not every pair of attestations can be aggregated

**potuz** 00:24
And often times a poor aggregate is completely contained in another so it's discarded

**giorgi3661** 00:24
the interesting thing is how block proposer is fast enough to include aggregated result in the blokc

**giorgi3661** 00:25
12 seconds is not much time

**giorgi3661** 00:30
All good. Thanks for pinging me. I will ask a couple of questions tomorrow if you dont mind. The help about this subject is super rare🙏

**giorgi3661** 00:30
Have a good night


### 2024-03-06

**odyxes** 11:50
Is there an app where we can see the revenue of a block proposer from the attestations included and not just the transaction fee?


### 2024-03-07

**sproul** 08:32
there's an API you can query on a supported CL archive node: <https://ethereum.github.io/beacon-APIs/?urls.primaryName=dev#/Rewards/getBlockRewards>

I'm biased but I would recommend Lighthouse with tree-states


### 2024-03-11

**musa133796** 21:36
Hello, I’m currently researching bloXroute’s Blockchain Distribution Network (BDN) (Gateway, relaying...etc.) and its impact on Ethereum’s Validator performance. I’m particularly interested in understanding how it has affected transaction and block propagation speeds, as well as the overall performance of the validator. If anyone has used the bloXroute gateway or has insights into its performance, could you please share your experiences? Thank you!


### 2024-04-09

**m.kalinin** 10:00
What's the logic that client implementations apply to attestations from a block which state transition is invalid? Do implementations call `on_attestation` regardless of the block validity or not?

**potuz** 20:34
You can't, you can only call on_attestation to blocks that are in forkchoice

**potuz** 20:35
And you won't have a block in forkchoice if it didn't pass state transition


### 2024-04-10

**m.kalinin** 05:41
I am asking about a bit different case: a block is invalid but it contains attestations to other blocks that are valid and have been applied to the fork choice

**potuz** 09:16
Ah, in this case I guess it will be implementation dependent. We will not process those attestations in forkchoice afair

**m.kalinin** 11:56
I see. Thanks for clarification! This is important for the fork choice test suite we're currently working on. It actually means that invalid block with attestations that are not included on chain in a later slot or not coming from gossip can cause a split between implementations. This is unlikely to result in any issue in the network but obviously can affect test results

**potuz** 13:26
I can double check in a couple of hours but I think we send the attestations for processing after executing state transition


### 2024-04-15

**dapplion** 05:02
There's a practical limit of validators in the chain of `MAX_COMMITTEES_PER_SLOT * MAX_VALIDATORS_PER_COMMITTEE * SLOTS_PER_EPOCH` = 4,194,304, which is 111% of current total ETH supply assuming 32 ETH validators. Assume that some point in the future mainnet surpases that number due to lower activation balance, higher issuance, no max-eb adoption. Is the best solution to increase the number of subnets? I wonder if there's some background on the choice of those constants you can link as reference


### 2024-05-07

**aragirtas** 16:37
Hi folks! I have a question regarding the penalties. (I am not 100% sure if this is the right place to ask) 
I wonder when the penalty for a missed attestation is applied. For example, assume i have an attestation duty for slot S, and i missed it. I wonder when the penalty is applied to my balance.


### 2024-05-08

**potuz** 11:38
the penalty is applied during the epoch transition, take a look at https://github.com/ethereum/consensus-specs/blob/dev/specs/altair/beacon-chain.md#rewards-and-penalties

**aragirtas** 11:46
Thank you very much <@755590043632140352> !


### 2024-05-25

**huntingisland** 01:47
Where is the Ethereum staking / issuance research discussion taking place these days?


### 2024-05-29

**barnabemonnot** 08:33
Hi! Mostly still on the posts https://ethereum-magicians.org/t/electra-issuance-curve-adjustment-proposal/18825 and https://ethresear.ch/t/endgame-staking-economics-a-case-for-targeting/18751. There is an ongoing ROP here but nothing to report yet: https://efdn.notion.site/ROP-11-The-stake-supply-curve-and-future-staking-economy-65bc0802f5814d91bd11f3207b232008?pvs=4. Our team is working on something related (penalties capping) and we hope to release something by end of June. There are also talks at conferences, e.g., this one: https://x.com/dappcon_berlin/status/1793351670920868296

**huntingisland** 16:57
Thank you very much <@486501030046203915> excellent info! Will start discussing there.

**huntingisland** 17:07
Personally I think this argument ( https://dataalways.substack.com/p/endgame-perils-of-restaking  ) is compelling, additional sources of yield now make it impossible to manage total percentage of ETH staked via any changes to reward adjustment, controlling growth now requires a limit on the validator set.


### 2024-06-01

**barnabemonnot** 11:39
Right, and it’s compelling to think that the race to extract more yield happens at any level of the staking ratio, but maybe even more so at high staking ratios, where restaking via staked assets or LSTs enjoys even more network effects


### 2024-06-03

**huntingisland** 19:17
I heard more about the proposal on Ethereum Magicians, and I do think stake % targeting can work fine if we allow negative returns. We may have to crank the dial a bit, but we can get people to unstake if we burn enough of their ETH.

**huntingisland** 19:17
🔥

**huntingisland** 19:18
The main opposition I have heard is that Lido? / some other contracts may not be able to deal with negative issuance. To which I would say "fix your contract and replace it".

**huntingisland** 19:19
I agree we need to get this done and deployed to the network in 2024.

**huntingisland** 19:20
At this point my inclination is % stake targeting, variable return, and negative return if needed to move towards the target.

**huntingisland** 19:20
"maybe even more so at high staking ratios, where restaking via staked assets or LSTs enjoys even more network effects" - this 💯

**huntingisland** 19:21
another great reason to get staking % down. Reduce systemic risk from outsized network effects from a contract / application on Ethereum leading to protocol capture.


### 2024-06-27

**prajwolrg** 08:03
Hi, I'm not sure if this is the right place to ask this question. 
But I was learning about the Ethereum PoS and was looking into the beacon chain explorer.

In the #votes tab of a slot, I saw the following
"32076 validators voted 32573 times for this block:" [Example](https://beaconcha.in/slot/9387190#votes)

How do we interpret this?

**potuz** 11:33
I think the explorer counts as vote whenever an attestation for this block appears in other blocks. The typical situation would be this
```
N <- N+1
```
During `N` validators vote for it and they are included in `N+1`, now the next block appears and does
```
N <- N+1
\_________ N+2
```
And includes again the same attestations that were included in `N+1`. I think in this case the explorer counts this attestations twice. 

On top of this, validators are allowed to include multiple times the same attestations in blocks, they are just worthless, they give nothing to the proposer nor the attester. We recently received a report that Prysm may be including twice the same attestations in some cases after 32 slots, so this would also contribute to this.

**prajwolrg** 15:25
1. In case of a fork as:
```N <- N+1
\_________ N+2
```
I understood that the 64 committees assigned for the blocks N+1 and N+2 are disjoint. So there will be no common votes.

2. For validators being allowed to include multiple attestations, how does that work? Will the validator (or maybe case the proposer)  include aggregated BLS signature of one committee (say A) as well as also include another aggregated signature that includes some members of A again?

**potuz** 15:26
1. They are both including the same committee: that of N

**prajwolrg** 15:27
Oh yea right. makes sense.

**potuz** 15:27
2 yes, and you can even include the very same aggregate if you want

**prajwolrg** 15:29
So, even though chain progress on either N+1/N+2 both the attestations are considered by the explorer?

**potuz** 15:36
That's my guess, it was like this at the beginning at least. You could check on  reorgs, not sure if it was fixed

**prajwolrg** 15:41
thanks for the answers. really appreciate it!


### 2024-07-02

**odyxes** 23:13
Hi, do you know where in the code I can find when are rewards and penalties taken into account? Like, if my attestation is included in a block and I am rewarded for it, when is my stake updated?

**potuz** 23:37
Look in https://github.com/ethereum/consensus-specs/blob/dev/specs/altair/beacon-chain.md#rewards-and-penalties

**potuz** 23:37
<@357182713440239623>


### 2024-09-28

**matthewkeil** 12:46
We posted an optimization that we found and would love to get some eyes on it for formal verification.  Its posted here 
https://ethresear.ch/t/attestation-verification-optimization/20516
Thanks!!


### 2024-11-20

**cyberpigeon_** 14:44
Hey guys, recently I am tring to understand how exactly the Beam Chain will works. I am a bit confused on chain-snarkifition .  It is said snarked stae transition  ensuring every transaction and state transition is independently verifiable, without reliance on trust-minimized sync committees.   Why state  tranisition can not be independently  in today's architecture ?


### 2025-02-22

**justindrake** 22:04
Hey, just seeing this message 🙂 In theory one could snarkify the beacon chain (and indeed some teams like Grandine are trying to do that) but the beacon chain is not snark-friendly. I expect the beam chain to be ~100x more snark-friendly than the beacon chain, e.g. thanks to friendlier hashes.


### 2025-02-26

**0xtylerholmes_** 23:30
I had a question about the methodology for calculating justified and finalized checkpoints. [link](https://github.com/ethereum/consensus-specs/blob/dev/specs/phase0/beacon-chain.md#justification-and-finalization)

The weighting for attestations does not include active_slashed validators (`get_attesting_balance`)
but it compares it to the total balance that includes slashed validators. (`get_total_active_balance`)

Am I missing something? I don't see why `active_slashed` validators get to contribute (negatively) to the voting weight of non-slashed validators?
e.g. if 1/3 of total balance weight is `active_slashed` validators we can't justify a new checkpoint.


### 2025-03-05

**mr_elton_19** 14:20
Hey guys, I was wondering if a long-range fork rule like in Mina ( https://medium.com/@haresh.gedia/mina-protocol-beginners-guide-to-ouroboros-samasika-consensus-protocol-2-448e5247b15d ) could remove the need for weak subjectity checkpoints in Ethereum ? 

The rule is: When presented with 2 or more different forks, pick the one with the highest density  ( nr. of blocks per epoch ) after the point of fork as that is the one least likely to be a product of long-range attack.


### 2025-03-30

**justindrake** 07:50
If anyone is interested in ETH issuance there's a community Telegram group on the topic. Please DM for an invite link 🙂

**potuz** 11:35
Why do these private TG groups exist on these topics when this server is precisely designed to be the central place to carry R&D. I kinda understand and have created myself some private channels for small issues like the RLND research but it was mostly not to spam here with topics that may have not been interesting to anyone. But things like issuance are surely interesting to many

**justindrake** 11:38
> private TG groups
It's a public TG group, hence why I advertise it here 🙂

**potuz** 11:42
Well no, it's gated by a DM to you

**potuz** 11:43
Same as my RNLC channel

**justindrake** 11:46
Here's a public invite link valid for 10 invitees 🙂 I'm trying to avoid spam bots, that's all https://t.me/+iZ4t-nB0bXMxYTc8

**potuz** 11:48
I understand, the argument of spam in this server was used many times before, for example it was a fear to open an ePBS channel (which is a ghost town anyway). I have tried to boycott TG channels for over a year now but failed badly 😅

**sky.cactus** 12:28
I don't think the spam bots in this Discord server are anywhere near bad enough to need a tightly controlled limited-access communication channels.

**sky.cactus** 12:30
Unless you are not talking about spam bots but rather you want to limit the set of people who participate in the conversation to some subset of the population, in which case I don't agree with that strategy.


### 2025-05-29

**chanderprakash20** 13:53
I want to join also


### 2025-07-12

**potuz** 09:10
Can anyone remind me why we keep the target checkpoint in the attestation data? <@291925846556540928> I remember vividly discussing this but I can't remember any arguments for it. Can you explain me them?

For context, we're thinking on reusing the index, that became useless in Electra, for something else. The target checkpoint would give us 40 extra bytes of information that we could use.


### 2025-07-14

**m.kalinin** 05:52
What would you use for evaluating a slashing condition if not the target checkpoint?

**potuz** 16:22
the target checkpoint, but it is entirely recoverable from the blockroot and the slot

**potuz** 16:22
it doesn't need to be in the attestation object

**potuz** 16:23
But I remember Danny giving me an actual reason for it to be, or I have the idea that he did so... memory is not the same as it used to be 🙂


### 2025-07-15

**m.kalinin** 03:59
Epoch can be recovered from the slot but in general case you may not have access to a chain to recover the checkpoint root from the head root

**potuz** 08:29
If you don't have the head root then you can't even import the attestation

**misterblonde9704** 11:45
I'd like to join too

**m.kalinin** 11:52
you don't need to import the attestations to produce attester slashing

**potuz** 12:00
Oh you mean to slash where you don't know one of the branches?

**m.kalinin** 12:25
yes, produce slashing and then process it

**m.kalinin** 12:26
I believe we can remove `epoch` from target checkpoint, this is because we can assume that slots per epoch will never change in the existing protocol. Or if they change `epoch` can be easily recoverable anyway

**potuz** 12:42
Do you need the checkpoint for slashings? Both double votes and surroundings can be checked with the slot and blockroot

**m.kalinin** 12:48
you're right, blockroot can replace checkpoint root

**m.kalinin** 12:53
an important property is that checkpoint root implies a certain blockroot

**m.kalinin** 12:58
now i am thinking about the case when attestation is included into a competing fork which doesn't know about a blockroot while the checkpoint is known

**m.kalinin** 15:53
it isn't possible to process an attestation in this case unless a checkpoint root is explicitly included

**potuz** 17:39
yes, processing of attestations would have to be different, but it's not clear to me that we care about this on-chain component, as long as the off-chain component in forkchoice is fine it's not clear to me the impact of the on-chain part


### 2025-07-16

**m.kalinin** 03:30
on chain part contributes to FFG. If there are two competing forks, the winner will be capable of including FFG votes from the other one

**potuz** 10:01
Yes, what I was thinking is on only positively counting on the states containing the checkpoint and still justifying if 2/3 is achieved on those states. Not clear to me if this is broken or not actually if the attestations are available to be included on both chains

**m.kalinin** 10:06
Currently, the `state_transition` spec uses `beacon_block_root` only in rewards computation. If implementations include attestations from competing forks then it should work


### 2026-01-12

**potuz** 12:47
What is the latest document containing the full fast confirmation rule and it's full proof of validity? also what' s the status of checking the compatibility with ePBS? cc <@390327547038007297> <@425572898787426305>

**terencechain** 21:46
I asked that a couple months back and was pointed of this paper: https://arxiv.org/abs/2405.00549
It's algo 5 / section 4
the afety and monotonicity proofs references to section 3
I have not reviewed the proof, but prysm already has this implemented and testing by running on my home server, that's hooked to a Arbitrum one nitro node following the live feed to see how often it reorgs

I have not implemented the latest spec (changes to unrealized justification tracking and start from there etc)


### 2026-01-13

**m.kalinin** 05:19
The latest document with full proofs is currently in progress. We have a draft version of all proofs, and <@1040474166400405504> is working on a new document that will contain the modified algorithm, intuition behind it and proofs.

FCR should be compatible with ePBS, the only difference after ePBS would be a delay in the payload confirmation by a slot.

**m.kalinin** 05:21
This paper has an older version of the algorithm which was proposed in an old PR to the spec

**terencechain** 05:47
Got it thanks. Will be awesome to see the new proofs soon

**luca_zanolini** 07:35
We expect the paper to be ready in about a month. We’re currently redesigning it, since the version on arXiv is quite dense, and we want to make it more accessible to a broader audience with more intuition, concrete examples, and (of course) the full updated proofs.


### 2026-01-16

**corcoranwill** 15:50
Hi all - 

In anticipation for the first FCR breakout room call on Tuesday Jan 20 at 2pm UTC, we thought it would be a nice idea to publish a primer.  This is a an hour long workshop that <@425572898787426305>  gave during Deconnect a few months ago that includes a lot of Q&A.  

https://youtu.be/D8Kh7iD6niY

The description on YT will also link you to the presentation slides and an explainer doc.

See you all on Tuesday!


### 2026-01-20

**corcoranwill** 13:56
FCR breakout room starts in 5min

**corcoranwill** 19:57
Here is a link to FCR breakout room 02 agenda, 

https://github.com/ethereum/pm/issues/1887

includes:
*minutes from today
*link to YT recording from today
*key resources
*open questions

Please comment on the issue if you have discussion topics you would like to cover in call 02.


### 2026-02-03

**luca_zanolini** 14:02
FCR breakout room started

**luca_zanolini** 14:02
https://ethereumfoundation.zoom.us/j/4840114962?pwd=S8FArsXkTutjZDmVohZ7b0VOCaY4An.1


### 2026-02-12

**corcoranwill** 15:52
Fast Confirmation Rule (FRC) breakout room update:

Below is a link to the meeting agenda for mtg 3.  It included the minutes from mtg 2. Also links to the YT playlist with a recording of mtg 2.

https://github.com/ethereum/pm/issues/1924


### 2026-02-17

**corcoranwill** 13:11
FCR Breakout room starts in ~50min!


### 2026-02-18

**corcoranwill** 22:39
https://youtu.be/XLbJVkctaFQ


### 2026-03-03

**corcoranwill** 10:17
https://github.com/ethereum/pm/issues/1939

See you all at 2pm UTC (in about ~3.75 hrs) for FCR breakout room number 4.

Lots to discuss!

**wolovim** 15:55
FCR 4


### 2026-03-11

**corcoranwill** 11:29
https://github.com/ethereum/pm/issues/1967

Hi All - 

Here is the agenda issue for the breakout room next Tuesday.  We are going to try a new time: 11am UTC.  Hope to see you there!


### 2026-03-17

**corcoranwill** 00:37
https://fastconfirm.it/

**corcoranwill** 00:37
see you all in ~10.5 hrs for the next breakout room.

also, we shipped an explainer website today.  let us know what you think.  it was a fun collaborative effort.

**corcoranwill** 11:05
https://ethereumfoundation.zoom.us/j/4840114962?pwd=S8FArsXkTutjZDmVohZ7b0VOCaY4An.1

**corcoranwill** 11:05
new zoom link


### 2026-10-03

**riko8620** 16:03
Hello! What happened to lean consensus is it stalled?


## Thread: FCR 4


### 2026-03-03

**wolovim** 15:55
https://forkcast.org/calls/fcr/004

