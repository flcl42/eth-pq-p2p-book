# #light-clients

Eth R&D Discord, category: Consensus R&D. Source: github.com/ethereum/eth-rnd-archive.


### 2019-09-01

**terencechain** 01:44
One of the condition to verify persistent committee votes > 2/3 threshold can potentially overflow

**terencechain** 01:44
`assert 3 * sum(filter(lambda i: update.aggregation_bits[i], balances)) > 2 * sum(balances)`

**terencechain** 01:46
Not possible given the current config though. Maybe 1 day when effective balance or validator count drastically increases


### 2020-04-03

**m.kalinin** 10:47
Should `LightClientVoteData` contain `finalized_checkpoint` obtained from `beacon_state.finalized_checkpoint`?

**djrtwo** 13:47
This is not strictly needed. The way sync works is that you (the light client) have some trusted finalized root (from showing up with it or from a previous sync). The light server then gives you a a good aggregate lightclientvote from the next light client period (which you have the expected committee proved against your previous root). This block root they the light client voted on has a state root in it so you can then get proofs about anything else you need (latest finalized, the next light client committee for sync, etc)

**djrtwo** 13:48
You could cut out some proof overhead in sync by including additional fields explicitly but only marginally

**m.kalinin** 13:49
Makes sense. Light client protocol should be capable of delivering any portion of the state they need.

**djrtwo** 13:50
this need to be updated, but the idea is very similar -- https://github.com/ethereum/eth2.0-specs/blob/dev/specs/phase1/light-client-sync.md

**djrtwo** 13:50
instead of using shard committee attestations (dont' exist anymore)  and getting the beacon block header from the shard block voted on, and all the upated fields from there

**djrtwo** 13:50
you use the light client committee vote on the beacon root directly


### 2020-04-06

**m.kalinin** 10:54
According to this design, light client users are getting secured by the committee randomly sampled from validator registry which drastically increases light client security. What benefits do light clients get from fraud and data availability proofs then? If beacon or a shard block is partially available or invalid then it should not gain 2/3 of the votes of light client committee.

**.vbuterin** 10:55
They would get the ability to detect a 51% attack that tries to feed invalid blocks

**m.kalinin** 10:58
Right. And it won't be able to force them through invalid chains which is essential. Thanks Vitalik. Actually, "with Dishonest Majorities" are the words in the title of the paper 🙂


### 2020-09-26

**alon.ssv.network** 16:14
<@!291925846556540928> what if the light client committee can't reach 2/3 sigs during their 24H? how does a light client recover from it?


### 2020-11-11

**alon.ssv.network** 07:36
I'm experimenting with the idea of having a light eth2 client as a smart contract. 
The syncing protocol is pretty easy to implement but i do see some issues in case the light client committee signs an invalid epoch. 
Are there fraud proofs planed specifically for the light client?


### 2020-11-16

**.vbuterin** 05:03
Don't think we need on-eth1-chain fraud proofs

**.vbuterin** 05:04
Oh btw here's my PR for the light client spec https://github.com/ethereum/eth2.0-specs/pull/2130

**alon.ssv.network** 18:24
> Oh btw here's my PR for the light client spec https://github.com/ethereum/eth2.0-specs/pull/2130
<@273808422753796097>  what happens if the light committee is malicious? Any way to prove it and recover?


### 2020-12-04

**mpetrunic** 13:00
Are there any spec tests for phase1 updates that can be generated?

**ralexstokes** 23:10
i don't think yet but soon

**ralexstokes** 23:10
keep an eye on these:

**ralexstokes** 23:10
https://github.com/ethereum/eth2.0-specs/pull/2130

**ralexstokes** 23:10
https://github.com/ethereum/eth2.0-specs/pull/2141


### 2020-12-05

**mpetrunic** 06:51
Yeah, subscribed to those. Tnx.


### 2020-12-09

**zahary.** 13:02
Just to verify my understand of the light client spec, is the idea that all validators in the sync committee will gossip a signature over every block they see on the network? And the regular block proposers will be required to aggregate the sigantures in time and include them in the block, thus allowing light client updates to be generated for any target block?

**ralexstokes** 17:53
yep thats the idea

**ralexstokes** 17:53
of course, it can scale to any subset of the current committee (not blocked on _every_ member of the committee, e.g.)

**ralexstokes** 17:54
and if required we can introduce some kind of aggregation scheme like we do for attestations so that there is less load on the proposer


### 2020-12-14

**mpetrunic** 11:49
Does anyone have some tests for generalized index of ssz object? Like combination of eth2 type and some path along with generalized index result.
Or at least some code sample where I can generate test cases myself?

**protolambda** 11:53
<@545555441518772225> pyspec has full support for them, I'll share an example

**mpetrunic** 11:54
oh awesome, tnx

**protolambda** 11:55
<@!545555441518772225> https://github.com/protolambda/eth2-py-scripts/blob/master/merkle_example.py

**mpetrunic** 11:56
Thats great, I can easily generate some test cases for me with that

**protolambda** 11:56
TLDR: import eth2spec (whatever phase module you need), import remerkleable types. Then `my_field = Path(MyType) / 'some' / 'field' / 'here'`

**protolambda** 11:57
Then you can use that path for a bunch of things, like getting the generalized index ("gindex")

**protolambda** 11:58
And paths can be combined together. I recommend building a similar API, it's quite convenient, if I can say so myself 😅

**mpetrunic** 11:58
There is initial draft here: https://github.com/ChainSafe/ssz/pull/64 🙂

**protolambda** 11:59
We don't have a standard encoding for multiproofs or such yet, but generating and verifying a single proof is easy enough, see the example functions in that doc I shared

**protolambda** 12:00
And conceptually, thinking of multi-proofs as collections of witness data and leaf data, identified with gindices, is there already (see spec doc by vitalik). We just don't have an encoding

**protolambda** 12:02
Just ping me when you need more, cool to see you working on light client things again 🙂

**mpetrunic** 12:05
You've been quite helpful, tnx. We are on our way to implement lightclient patch so we can run some prototype (I'm following other PRs to make that spec executable).


### 2020-12-17

**terencechain** 14:52
anyone knows how much has the validator duty for sync committee voting changed since the last proposal? https://github.com/ethereum/eth2.0-specs/blob/94ca95f7f0e4f488ca2edf2025a0377319c4e395/specs/phase1/validator.md#light-client-committee


### 2020-12-18

**ralexstokes** 18:59
they just need to sign over the prior beacon block and then (somehow) coordinate an aggregation that gets to the proposer

**ralexstokes** 19:01
ah i haven't looked closely at this `validator.md` -- some of the syntax has changed but basic idea is the same it looks like

**ralexstokes** 19:02
aggregation w/ a leader has been included mirroring how attestation aggregation is currently handled

**terencechain** 19:14
yeah i assume it's pretty much the same, wait 1/3 for individual vote and 2/3 for aggregated vote. Not sure if `TARGET_LIGHT_CLIENT_AGGREGATORS_PER_SLOT` stays at 8 since sync committee count has increased in the last iteration

**ralexstokes** 19:17
i'm not sure anyone has revisited this since the latest round of updates in https://github.com/ethereum/eth2.0-specs/pull/2130 and the chunk of PRs around it

**terencechain** 19:22
All good, im sure it'll be picked up comes January


### 2021-02-16

**radekkapka** 08:00
Hey guys, I am currently reading the HF1 spec and there are a few things I don't understand. I hope it's OK if I dump some questions here. Today I would like to enquire about `process_attestation`.

1. It doesn't make sense to have both `assert is_matching_source` and `if is_matching_source`, although I am not sure which one can be removed.
2. Why do we check `if is_matching_head and is_matching_target` and not just `if is_matching_head`?
3. Why do we have `+ integer_squareroot(SLOTS_PER_EPOCH)` when verifying timely source and `+ SLOTS_PER_EPOCH` when verifying timely target? Why not have the same value for both?

**arnetheduck** 14:38
I'm curious, why do we need a separate shuffling for sync committees, and would it be feasible to create a correlated shuffling, for example by running one extra round on the other committees? shuffling indices is currently the major bottleneck in the eth2 state transition - adding one more adds to the burden - the problem also grows worse with the validator set size, because more memory needs to be touched

**ralexstokes** 18:23
> 1. It doesn't make sense to have both assert is_matching_source and if is_matching_source, although I am not sure which one can be removed.

**ralexstokes** 18:24
the `assert` ensures that attestations are consistent w/ the current view of the chain, namely the current justified checkpoint

**ralexstokes** 18:24
actually seems like we can drop the conditional

**ralexstokes** 18:24
looking...

**radekkapka** 18:25
in that case the `if is_matching_source` check later on can be removed

**ralexstokes** 18:25
right

**radekkapka** 18:25
because it will always be `true`

**ralexstokes** 18:25
care to make a PR? 🙂

**djrtwo** 18:26
` if is_matching_source and state.s...` was included for symmetry with the other conditionals there

**djrtwo** 18:26
even though it was pre-validated in an above assert

**djrtwo** 18:26
I don't feel terribly strongly about it, but Justin might 😅

**djrtwo** 18:27
(2) because we don't want a scenario where you can get reward for head but no contribute to FFG finality (getting target correct)

**djrtwo** 18:28
yes, the head implies the target, but we don't check consistency for inclusion on chain

**djrtwo** 18:28
Note, this condition for reward is in phase 0 because `get_matching_head_attestations` calls `get_matching_target_attestations`

**djrtwo** 18:29
we could define `is_matching_head` as `data.beacon_block_root == get_block_root_at_slot(state, data.slot) and is_matching_target`

**djrtwo** 18:29
maybe that is a bit clearer?

**djrtwo** 18:29
all of them have an implicit `is_matching_source` because of the assertion...

**ralexstokes** 18:34
> 3. Why do we have + integer_squareroot(SLOTS_PER_EPOCH) when verifying timely source and + SLOTS_PER_EPOCH when verifying timely target? Why not have the same value for both?
this is basically an extra incentive to get the attestation on-chain quickly

**ralexstokes** 18:34
in sqrt(SLOTS_PER_EPOCH), rather than just w/in SLOTS_PER_EPOCH

**ralexstokes** 18:37
the high-level answer is security -- this shuffling is "firewalled"from the other shuffling(s) which keeps it semantically clean, a big concrete difference is that this shuffling only changes once per day, rather than every epoch

**ralexstokes** 18:38
trying to think what happens if we did the "correlated shuffling" like you suggest

**.vbuterin** 18:38
Like, just using the first 1024 validators in the beacon shuffling as the sync committee?

**.vbuterin** 18:38
hmm

**.vbuterin** 18:39
I know I did not think about it explicitly; I just have a cryptographer's "domain-separate everything by default" instinct

**.vbuterin** 18:39
I suppose it could be done that way

**terencechain** 18:48
Currently sync committee allows for duplicate indices though. It's very unlikely we'll reach that case but still

**arnetheduck** 18:49
Well, the issue came up when optimising the proposer vs committee shuffling really in the state transition - this adds one more, and there are more to come - it's something worth considering

**.vbuterin** 18:49
that's also doable with the beacon shuffling approach

**.vbuterin** 18:49
Just so `get_shuffled_index(i % committee_length)`

**arnetheduck** 18:51
Sure, I mean "security" is fine, but also.. Imprecise 😀

**arnetheduck** 18:53
And I agree, once per day isn't that bad except.. Its a cumulative effect, and at some point its good to ask the question at least

**.vbuterin** 19:30
Ah right, the fact that the shuffling is once per day means that in 255 of 256 epochs it will be mismatched with any other shuffling anyway


### 2021-02-17

**radekkapka** 08:04
Hello, I'm back with a new question - this time about sync committees. I am not sure why `BeaconBlockBody.sync_committee_bits` and `BeaconBlockBody.sync_committee_signature` are not set anywhere (they are only read from in `process_sync_committee`), and although `SyncCommittee.pubkey_aggregates` is used to create a new `SyncCommittee`, the field is not read from anywhere.

**radekkapka** 08:05
It feels like something is missing.

**terencechain** 15:14
They will be set inside the validator spec (validator.md), which is still yet to be written. 

They just need to sign over the prior beacon block and  coordinate an aggregation that gets to the proposer.

Some of the syntax may have changed, but the basic idea looks like: https://github.com/ethereum/eth2.0-specs/blob/94ca95f7f0e4f488ca2edf2025a0377319c4e395/specs/phase1/validator.md#light-client-committee


### 2021-02-23

**mpetrunic** 13:28
HF1 spec tests to save you some time: https://github.com/ChainSafe/eth2.0-spec-tests/releases/tag/v1.0.0-hf1.0
Will update tommorow with: https://github.com/ethereum/eth2.0-specs/pull/2210


### 2021-02-25

**mpetrunic** 10:23
Updated: https://github.com/ChainSafe/eth2.0-spec-tests/releases/tag/v1.0.0-hf1.1


### 2021-03-05

**djrtwo** 18:09
oh nice


### 2021-03-26

**zsfelfoldi** 13:36
I am reading up on the latest design plans concerning light clients and I have a question: while it seems to make sense that there is a separate "light client committee", how is its correctness guaranteed/incentivized? In case of attestations, there is a reward for attesting on the canonical chain and there is slashing for double attestation. Will the light committee work similarly? Is is somehow enforced that the validator's light client vote should always be the same head block as the one it's attesting to? And why do light client votes only contain the current head? Why not source/target checkpoints, just like in case of regular attestations?
I guess if it's enforced by slashing that your light vote should always equal your latest attestation target (and you only get the reward for a given slot if both of your signatures are in the final canonical aggregates) then that answers my questions but I haven't found a reference to such a requirement yet.

**zsfelfoldi** 13:37
Btw why has the original design (where light clients can follow the attestations of a random shard) been changed? It seemed to make sense to me and it did not require an extra mechanism.

**ralexstokes** 17:40
members of the sync committee are rewarded for getting valid contributions on-chain (along w/ the proposer of the block)

**ralexstokes** 17:40
a contribution is only valid if it indeed references the prior block with respect to that chain

**ralexstokes** 17:41
there is no slashing or mechanism that prevents or discourages a validator from signing two conflicting chains

**ralexstokes** 17:42
much of the security is relying on an honest majority assumption backed by the size of the sync committee

**ralexstokes** 17:43
if we assume that a majority of the entire validator set is honest then sampling a committee above a certain size also implies the committee is honest

**ralexstokes** 17:44
the size of the sync committee (~8 times the size of an attestation committee) along w/ the frequency of rotation (~1 day) also guards against adaptive attacks on the sync committee

**ralexstokes** 17:48
and re: light clients of shards, i don't see why we could not still have that design -- the sync committees in altair just allow for light client construction following the beacon chain (where you can subsequently get proofs about any facts of the shards that you would like)

**zsfelfoldi** 19:11
thanks for the detailed reply. Just to be sure that I understand correctly: is the "sync committee" the same as the "light client committee"? And it the "attestation committee" the same as the "shard committee"?
About the honest majority assumption: as far as I understand, we can have that assumption because there is a severe punishment mechanism for publishing misleading attestations that deactivates and slashes the offenders. If slashing does not work for light client committee signatures then I think it's entirely possible that an attacking group publishes correct attestations but incorrect light client votes for an extended period. So I believe that on the long term we should have a slashing mechanism for voting differently in the two committees. Probably it's not urgent though and it's something that we can easily add later.

**ralexstokes** 19:38
definitely -- so we have "sync committees" in altair and they can be used to build efficient light clients so we can go ahead and also call them "light client committees"

**ralexstokes** 19:39
then we have "beacon committees" or we can also call them "attestation committees" but "beacon" is a bit more precise imo bc their job is to attest to the beacon chain + shard chains

**ralexstokes** 19:41
there is a third committee type (although the exact specs aren't entirely finalized) that changes more slowly w/ the intent to maintain stability on each shard -- the "persistent committee" or "shard committee"

**ralexstokes** 19:42
yeah, there is room to explore some kind of slashing

**ralexstokes** 19:42
the big thing will just be keeping in-protocol complexity down for any type of disincentive

**ralexstokes** 19:43
a nearer-term idea is to just strengthen randomness (e.g. VDFs on top of the RANDAO mechanism) and use a sufficiently large/rotating sync committee (like we have in altair)

**ralexstokes** 19:44
so one thing to note is that the light client protocol does admit "finality proofs"

**ralexstokes** 19:45
so while an attacker could try to provide conflicting finality data to a light client that would imply slashable behavior that (allegedly) is captured by the broader network of full nodes

**zsfelfoldi** 21:36
I see. So the "beacon/attestation committees" create the links between beacon and shard blocks and they are frequently shuffled so that individual validators switch shards frequently. On the other hand, "shard committees" stick to each shard for a longer period (I guess the shard block proposers will be selected from these committees). Is that correct?

**zsfelfoldi** 21:36
About the "finality proof": how does finality work for light clients? Is this documented somewhere? The Casper FFG finality condition says that a justified block becomes finalized if there is a supermajority link to its direct child. But as far as I understand that's too expensive to directly verify for a light client (that's why there is the smaller "light committee").


### 2021-03-27

**ralexstokes** 01:48
exactly

**ralexstokes** 01:48
yeah so you still can do no better than honest majority for one chain vs another

**ralexstokes** 01:50
but w/ in a single chain, you can get a proof from the last accepted block root thru the state root to the latest finalized checkpoint so that a light client can know (with just a reasonably sized proof) that a given block was finalized or not by the broader validator set (as seen by the current sync committee the light client is following)

**ralexstokes** 01:50
i was thinking about this attack the other day and i believe that if a malicious sync committee did try to fork, they would have to wait a long time thru the finality leak before they could finalized a conflicting chain (wrt the "main" chain)

**ralexstokes** 01:51
so the light client would need to be eclipsed for quite some time and we could also imagine heuristics in place such that the operator at least gets some warnings if it falls into this situation

**zsfelfoldi** 11:32
I guess the client could also check a few randomly selected shard committees and do more checks if they're not all on the same chain.

**zsfelfoldi** 15:04
If i understand correctly, in the 'SyncCommittee' container (that is hashed into the beacon chain) there are 1024 bls pubkeys listed which makes sense but then there are 16 aggregates of 64 keys each. Where is this useful? Do you expect that validator participation will be so high that there's a reasonable chance that every key in a 64 group does indeed sign so it's cheaper to prove the key aggregate of the signing set?


### 2021-03-30

**pipermerriam** 22:12
Is there a good starting point on reading up on "light" beacon nodes?

**pipermerriam** 22:13
maybe found it on my own: https://github.com/ethereum/eth2.0-specs/blob/a465f21deb5df945ff629b87d3b1de229cbceb3f/specs/altair/sync-protocol.md


### 2021-04-05

**.vbuterin** 16:52
Yeah, light client section in the spec and the PRs

**ralexstokes** 22:27
right the idea w/ the aggregates is to allow light clients to follow subsets of the full sync committee up to their security preference


### 2021-04-22

**dapplion** 15:59
From today's Eth2.0 Call: Could new nodes use the light-client sync protocol to get a recent state root and then do a snapshot sync asking for that state root?

**ajsutton** 20:39
That would be an interesting way to verify the state root. Personally I’m not convinced that the p2p network is a particularly good way to distribute the state itself. Nodes already have fairly high traffic requirements and having to distribute the state to other peers is an additional burden. Plus there’s no reason for validator nodes to store finalised states. 
Whereas it is really well suited to http downloads if you are ok with a trust but verify kind of approach. Ie I’m going to trust that they give me something valid and so I don’t waste time downloading junk (reasonable if your picking something like Infura or a block explorer to download from but not safe to trust from random p2p peers). Then you can verify the block root manually by comparing with some block explorers or potentially via the light client sync protocol.  Being able to automate that check would be very useful.

**ajsutton** 20:40
The light client protocol still wouldn’t resolve the weak subjectivity period risks though (as far as I’m aware).


### 2021-04-23

**dapplion** 06:44
I agree that nodes should not serve the state itself. You would use the light-client sync protocol to get from a trusted checkpoint (say embedded in the binary) to a fairly recent state root, then go to some http provider (i.e. infura) to get the actual state

**ajsutton** 09:07
I go the other way - just get the latest finalised state from Infura so it’s as close as possible to in sync. But verifying it with light client protocol is definitely a good idea.


### 2021-04-28

**arnetheduck** 08:37
relying on infura as a single point of failure is a massive step backwards though - it has nothing to do with security at that point, ie there's no way to verify what infura is giving you if that's the only thing you use for establishing trust in the consensus (for example behind a chinese or corporate firewall where the dns is hijacked and you're eclipsed)

**ajsutton** 08:55
That’s the point of confirming it with the light client protocol. That said if you don’t have a reference within the weak subjectivity period you *have* to trust someone to give you the right state. You can check it in various ways but you have to start from something and have to have some external party you trust. That’s just the reality of weak subjectivity.

**ajsutton** 09:20
Also worth noting that if you’re eclipsed you are screwed regardless of your starting point.

**arnetheduck** 10:19
at some point of automation you effectively give up your free choice, _specially_ if there are no other mechanisms and safety nets around - it's a reality with modification - a weak subjectivity point that has sunk in and been distributed through multiple channels (newspaper, twitter and infura) will inherently be safer than "do whatever this random web site says" and from there you quickly want to forge ahead with light sync or whatever mechanism you choose to trust

**ajsutton** 10:47
Users are just as able to verify the current finalised checkpoint against the state they get as they are able to verify any older state.

I’m not entirely sure what the complaint is here. Teku takes a file path or url to an initial state. For the vast majority of users it’s going to make most sense to use the latest finalised state and get in sync quickly. Most users don’t check multiple sources for the weak subjectivity checkpoints. They grab it from the place people pointed them to. The majority of verification is when they check their head block matches what’s shown on block explorers - as long as they get there the starting point doesn’t really matter. 
If users want to start from an old state they can but for most users the age of the state won’t make any difference to how much they trust it or how much verification they do on it


### 2021-04-29

**.vbuterin** 21:43
Yeah, relying on infura seems really unnecessary and we should definitely not introduce it for things that did not need it before

**.vbuterin** 21:43
Why not just stick state files on a traditional torrent protocol?

**ajsutton** 21:50
I think the point is that you can get the initial state from anywhere - Teku takes any http url.  The only issue is that despite me repeatedly saying how great it would be if block explorers and other places made a state available, Infura is the first to actually do so.

**ajsutton** 21:51
So it's not a problem of could we get this some other way, it's a problem of someone actually making that way happen.

**.vbuterin** 22:09
Why can't we just make a proper decentralized solution and make that the default?

**.vbuterin** 22:09
It could just be a torrent magnet link if desired

**ajsutton** 22:11
Mainly because no one has.  But I'm not sure a torrent is a particularly good solution because you need to update the state quite regularly.  The state itself isn't that big so getting it from a http endpoint is very well suited technically, but other protocols would likely be fine too.

**.vbuterin** 22:12
For weak subjectivity syncing, you can focus on syncing states of one particular slot every week

**.vbuterin** 22:12
So you would only have one new file per week to distribute

**ajsutton** 22:12
Ultimately you always come back to the question of how do you know which state to get? If you get it from p2p you wind up trusting the peers you happen to find, if you get a hash of the state from somewhere, why not just get the whole state from there.  If you get it from a torrent how do you know which torrent is the right one etc.

**ajsutton** 22:13
And if you get the hash from light client protocol, how do you resolve the weak subjectivity problem to know which light clients to trust.

**.vbuterin** 22:13
> if you get a hash of the state from somewhere, why not just get the whole state from there

I think the main issue here is just that the set of users who can contribute their trust to a hash is much greater than the set of users who are capable of serving state

**.vbuterin** 22:13
Especially to large numbers of users

**.vbuterin** 22:14
And so if we promote a norm that you get the state from the same place you get the state hash, that naturally leads to more centralized trust models from the state hash

**.vbuterin** 22:15
"if we already trust user X for Y, why not just lean on that assumption further and trust X for Z" is exactly the kind of reasoning that leads to all the centralized chains we see today

**ajsutton** 22:17
I'm just not seeing the difference between get a state from somewhere convenient and then verify the hash against some decentralised protocol vs get a hash from some decentralised protocol and then hope it's actually available from somewhere.  Both wind up with the same level of verification but the first way gets you a more recent state more easily.

**.vbuterin** 22:17
In the first case, "somewhere convenient" turns into a liveness assumption

**.vbuterin** 22:18
> and then hope it's actually available from somewhere

I don't think this is what I'm advocating for. I'm advocating for downloading it from bittorrent and checking it

**.vbuterin** 22:18
liveness of bittorrent is more likely than liveness of [centralized provider X], because centralized provider X can always be one of the seeders on bittorrent

**ajsutton** 22:22
I'm totally fine with someone getting a more distributed system up and running, but I've heard talk about how it could be done for a couple of years now and it still doesn't exist.  I really don't want to let perfect be the enemy of good though.  Syncing from genesis is vulnerable to weak subjectivity problems so it's not a secure option and the user experience is awful.
Currently users either get a wss checkpoint hash from beaconscan or a full state from Infura.  The full state from Infura is by far the better option of those two.  If a third fully decentralised option comes along in the future then I'm all for it but we shouldn't let that stop us from taking smaller steps using what's available today.

**.vbuterin** 22:23
I definitely think there's a "perfect being the enemy of the good" problem with decentralized state syncing

**.vbuterin** 22:23
I think treating the state as a static file and only focusing on specific states that come once a day or once a week is a good example of something that we can safely sacrifice to make the problem easier

**.vbuterin** 22:23
And we should be open to "just sticking it on bittorrent"

**.vbuterin** 22:24
But yeah, this stuff can just be done by some team in parallel to everything else

**atoulme** 22:24
I'd be personally interested in looking at introducing bittorrent for data replication.

**.vbuterin** 22:25
It sounds like a project that the right person can hackathon out in 6 hours, no?

**atoulme** 22:25
Yes, likely, but you're probably looking for something that works for the long run too?

**.vbuterin** 22:26
One way to make it forward-compatible is for the WSS provider to provide a link, and that link can be extensible to arbitrary protocols so it can support centralized HTTP POST request, or magnet link, or IPFS link, or...

**ajsutton** 22:27
One key downside of bittorrent is that beacon node clients can't just embed it (ie I can do `teku --initial-state http://<any-node>/eth/v1/debug/beacon/states/finalized` and teku will download the state if it needs it). But it's probably reasonable to just provide a small dedicated bittorrent client that downloads the state for you.  Done right it could run as an ongoing process and start seeding new states from the node it originally supplied as time rolls forward.

**.vbuterin** 22:28
In the long run I'm sure we'll have a harmonized protocol for downloading historical blobs

**.vbuterin** 22:28
Which can apply to eth1 states and eth2 states and lumps of history

**atoulme** 22:28
how does this compare to devp2p snap/1 ? And then I'll excuse myself, I didn't mean to barge in.

**.vbuterin** 22:29
I think the harmonized protocol would be safer because it would check each chunk it receives directly against the hash

**.vbuterin** 22:29
For *any* state

**.vbuterin** 22:29
ah I guess snap sync does that for the eth1 state

**ajsutton** 22:30
Yeah doing something in libp2p is possible as well but nodes already have a pretty high bandwidth requirement so I'm not sure if we want to force them to serve states as well.  Then again, that may be the best/only way to get the decentralisation we're after.


### 2021-05-01

**arnetheduck** 16:38
the other thing I think is that weak subjectivity is but one part of the spectrum - ie it protects against one form of attack which needs to be weighted against other risks - pulling off that attack in actual reality is .. difficult, given how many keys you must end up taking over / controlling, then regenerating a new reality - one could argue though that the more people rely on infura, the more uniquely positioned they become to actually get it done - not to cast doubt on the trustworthiness of infura today, but the world has changed in more surprising ways in the past.
Per the infura argument, without any further verification, if infura was indeed a safe choice always, by extension one could keep getting the state from infura for every slot and attest this way - or indeed, all validators can rely on infura for their beacon.

**arnetheduck** 16:40
One thing is that a compressed beacon chain is about 9mb now and will maybe double after more validators join - it's a 10s transfer on any modern network - bittorrent may be .. overkill - the world will become a lot more interesting once we have actual data to transfer - the security problem isn't _really_ getting the state - it's trusting that it's the correct one, and that boils down to having a good source to trust in the first place and the mechanisms we have available to verify that trust


### 2021-05-15

**dapplion** 13:29
Could you point me to some resource to justify selection of this values?
```
SYNC_COMMITTEE_SIZE = 512
EPOCHS_PER_SYNC_COMMITTEE_PERIOD = 512
```

**dapplion** 13:30
Is there plans or a WIP for an annotated spec for Altair? That was extremely helpful to onboard externals contributors on phase0.

**potuz** 14:11
In the last call it was announced that Buterin is working on this
https://hackmd.io/@benjaminion/B1wRBDWdd


### 2021-05-18

**ralexstokes** 01:17
may be in here: https://github.com/ethereum/annotated-spec/tree/master/altair

**ralexstokes** 01:19
generally, the bigger the sync committee size, the better as for the foreseeable future, light clients will only have security guarantees up to an honest majority of this committee

**ralexstokes** 01:19
and it is harder to corrupt if the committee is bigger (requires more stake and more manipulation of the committee shuffling)

**ralexstokes** 01:20
at the same time, light clients will need to download N pubkeys for a committee of size N (so they can in fact verify committee signatures over the chain they want to follow)

**ralexstokes** 01:20
so it can't be too big

**ralexstokes** 01:21
we generally have the working rule that committees of size 128 are safe enough from epoch to epoch (there is a more rigorous derivation of this number in the phase 0 specs)

**ralexstokes** 01:22
and now the question is how much bigger should the sync committees be, given that they last for longer than an epoch (and so are that much more susceptible to adaptive adversarys) ?

**ralexstokes** 01:25
and i don't know if there was a super rigorous process here but the current spec says 512

**ralexstokes** 01:26
as for the actual period, the idea was basically "how frequently should a light client have to sync new committee data" and the approximate answer is "i can open some light client app once a day to pull new data from the network"

**ralexstokes** 01:28
the period currently in the spec is more like 2 days and the thinking was to amortize the overhead from the size of the committee (which is doubled from say 256, which even may be enough)

**ralexstokes** 01:28
but the preference is to have larger committees where possible -- esp important for high-value light clients, like bridges etc


### 2021-05-19

**.vbuterin** 20:31
Yepm that's exactly it!

**.vbuterin** 20:31
> and i don't know if there was a super rigorous process here but the current spec says 512

**.vbuterin** 20:32
It was just a matter of "the sync committee is *really really important*, more things break if the sync committee breaks, so let's make it bigger just in case"


### 2021-05-26

**potuz** 10:46
cc. <@273808422753796097> here cause it's your reform. The concern we are seeing with <@144468805697929216> is that rewards for being in a sync committee will happen very sporadically and concentrate on very few validators.  This will create a large disparity of earnings between those validators that happen to be more often in committees than those that don't. This is already notorious with block proposals, and now that blocks are not worth that much. With sync committees this becomes more so because participation is expected to be about once a year. My proposal is simply to have the weights add up to more than the denominator for example as so:
```
TIMELY_SOURCE_WEIGHT    uint64(14)
TIMELY_TARGET_WEIGHT    uint64(28)
TIMELY_HEAD_WEIGHT    uint64(14)
SYNC_PENALTY_WEIGHT    uint64(8)
PROPOSER_WEIGHT    uint64(8)
WEIGHT_DENOMINATOR    uint64(64)
```
And instead of applying a reward in process_sync_committee apply a penalty weighted by SYNC_PENALTY_WEIGHT. In the long run validators will earn the same, and well performing validators will not be penalized if their hardware allows them to check signatures each slot.

**.vbuterin** 15:15
> With sync committees this becomes more so because participation is expected to be about once a year

**.vbuterin** 15:15
wait wait how is this true

**.vbuterin** 15:16
Sync committee rewards should be 512 times smaller than proposer rewards

**.vbuterin** 15:16
Aaah the idea is that because you get into a sync committee for a long duration

**.vbuterin** 15:16
hmm, the problem with switching to penalties is that now you have an anti-lottery for anyone who's offline

**.vbuterin** 15:16
And imo anti-lotteries are worse than lotteries

**potuz** 15:19
honestly, not in this case
1) Participation rate is over 99% so this anti-lottery will be with probability of about `3*10^{-5}` 
2) The current scheme has committee members earning more than 30 times the regular amount for 2 days

**jgm** 15:20
If they're offline then the penalty should be the full reward, so no additional impact over where things are today.

**.vbuterin** 15:20
I think the sync penalty will be greater than the full reward if we do penalty-based

**potuz** 15:21
yes it will be a lot more, but again, this affects very very few validators with 3*10^{-5} probability vs the current scheme that affects essentially everyone

**potuz** 15:22
with my proposal they'll get essentially a full base reward of penalty per slot, instead of epoch

**jgm** 15:24
Any reason we can't divide the penalty by SLOTS_PER_EPOCH to fix that?

**.vbuterin** 15:25
btw I do think there's a big risk that any change that's not just a parameter tweak is too late for Altair

**potuz** 15:25
lowering the impact of the reward/penalty is fine by me, I assume that the constants were decided analyzing possible attacks. But just changing the denominator to 256 and assigning the numerator to be 2 that´s fine by me too (namely assigning very little weight to the reward)

**potuz** 15:27
Either changing the weight to be much less should be trivial. My proposal is also very simple since there is no logic change in client implementations, it's simply changing a sign in one of the functions

**.vbuterin** 15:27
I'd be ok with decreasing the weight and/or cutting committee duration to 1 day as shorter-term fixes

**potuz** 15:27
I think reverting to penalty is trivial both in the specs and in the implementations and I could submit PRs both to the specs and to prysm quickly

**jgm** 15:29
It is really important to understand that this is a serious issue for individual stakers.

If a single validator earns 7% on their 32 Ether this is ~2.24ETH per year.  With the proposed system a validator that isn't selected to be in a sync committee will have that reduced to ~1.96ETH.  If they are selected to be in a single sync committee that goes up to ~2.5ETH.  The difference is significant, and will induce validators to move towards pools so as to avoid being unlucky, in the same way that miners go to pools to have a regular payout.

(As an aside, there needs to be some time between the 10 PRs-a-day phase of an upgrade and the "it's all fixed we can't change anything" phase of an upgrade for those who aren't doing the day-to-day work of building the spec to have their say.)

**.vbuterin** 15:32
Definitely look forward to seeing what the spec diff would be like. My default instinct is that it's not that simple, but we'll see

**.vbuterin** 15:33
It's definitely not JUST "flipping signs", because you also need to make sure that expected rewards for participating validators add up to a base reward

**.vbuterin** 15:38
"No reward for participation but a penalty for non-participation" is a fundamentally new mechanic that does not yet exist in the beacon chain protocol

**potuz** 15:41
Modulo tests, the diff should be trivial. Will give it a shot later today

**potuz** 15:41
The adding up to base reward is already contemplated in my choice of weights above

**potuz** 19:17
<@!273808422753796097> It seems to me that on the `specs/altair` directory of the specs these would be the only necessary changes. Additional care perhaps needs to be taken if we do not want to penalize missed participants at the fork. Regardless I will open an issue on the specs about this. For a single staker in current mainnet, the probability of not being in a sync committee on a month, 6 months, 1 year, and 2 years are : 95,65%,  76,33%, 57,86% and 33,37%  respectively. So we will very likely see thousands of single stakers forfeiting 1/8 of their rewards in the current scheme.

**potuz** 19:17
https://github.com/ethereum/eth2.0-specs/compare/dev...potuz:penalize-sync-comiittee?expand=1

**potuz** 19:48
I haven't submitted a PR cause I haven't checked the invariant of one `base_reward` per epoch, and indeed it may be currently wrong. Need to check this.  I did submit the issue

**ajsutton** 20:25
One thing to note is that with sync committees if you get a different head root to the next block producer (ie a block received after attestation time) your contribution cannot be included at all. So if we switch to a penalty based system committee members will be penalised even when performing their duties the best they possibly could.

**.vbuterin** 20:29
oh interesting

**.vbuterin** 20:29
ok yeah I see how this is not too terrible

**potuz** 20:41
Which is something already happens for attesters. One slot penalty is not so bad for sync committee members. Offline for 2 days will be bad

**ajsutton** 20:44
Not quite the same as attesters. They can still be included so typically still get some reward. For sync committees they’d be guaranteed to receive a full penalty. 
If they can only receive penalties and never rewards that’s likely to prove unpopular. 
I’m not saying that’s a blocker but I think it’s important to factor into our considerations.

**potuz** 20:45
The penalty for a slot will be of the order of 33KGwei, a bad head vote is of the order of 14KGwei, I'd say they are both small and comparable

**pietjepuk** 20:46
Are you saying you _would_ get rewarded in this case if it's a reward and not a penalty?

**ajsutton** 20:47
No you’d miss the reward too. But missing rewards is less concerning for people than getting penalised.

**ajsutton** 20:48
A bad head vote anywhere except the first slot of the epoch (which would also be a bad target vote) would wind up earning rewards for the attestation.

**potuz** 20:49
As I said, the penalty is about 14KGWei regardless on when it's included

**pietjepuk** 20:49
Well, to some extent. But I agree with the sentiment of <@!755590043632140352>  that it depends on how regular the rewards/penalties are. If it's a rare reward, it's probably better to already slowly reward someone in pieces expecting good future behavior.

**potuz** 20:49
Not earning something is a penalty

**potuz** 20:51
The point of my proposal is that you have already earned the sync committee rewards by increasing the weights of the other rewards. So when you get a penalty is really exactly the same as not participating for it in the first place

**potuz** 20:51
so even for participants that are actually offline, the final result is exactly the same

**potuz** 20:51
as if they were offline in a rewards based system

**ajsutton** 20:53
I can see the mathematical argument for that, but from experience people freak out when their balance goes down and don't notice much if their balance doesn't go up by as much as it could.  So I don't think absence of reward is actually the same as a penalty.

**potuz** 20:53
The social impact of having +50K validators not getting 1/8 of their rewards for over 2 years I'd say that it's much worse

**pietjepuk** 20:53
I don't know... I think people get even more upset if they see someone else is getting "consistently" lucky

**potuz** 20:54
we're really talking about more than 1/3 chances of forfeiting 12,5% of your rewards

**potuz** 20:54
in two years

**potuz** 20:54
this is not trivial at all, not comparable to a "I saw some red GWei on beaconcha.in"

**potuz** 20:56
Moreover, with all these "large number law"  assumptions in ETH2: it is not even true that things even out on a per-validator basis. Supposing that your current validator actually gets to propose the average expected proposals late, you would have earned more than if you proposed regularly the average, since blocks are more valid now. The opposite will  be for sync committee members: members at earlier stages will earn more than members later. So even if included after 2 years, single stakers will be loosing money

**ajsutton** 20:56
Like I said, I don't mean this to be a blocker, but I think it is worth considering.  It is not within a validators control to perform sync committee duties perfectly and it's significantly harder to perform perfectly than for attestations.  So now being in a sync committee will be unlucky.
If we're happy with the way that works out then that's fine, but we shouldn't go in thinking that if the validator is online they won't be penalised or that it's just like attestations - the miss rate is going to be significantly higher.

**potuz** 20:57
With this I completely agree: we will be screwing 512 guys all the time

**potuz** 20:58
but I claim that it is much less evil than screwing every single staker and forcing them to go to pools

**potuz** 20:58
However, as I pointed above: the "screwing"  is only psicological: they will earn exactly the same as in the rewards system

**.vbuterin** 20:58
Moderate proposal:

* Put sync committee rewards into the same mechanism as attestations in that "if you participate you get +X, if you don't participate you get -X"
* Reduce reward from 8 to 2
* Reduce committee duration from 2 days to 1 day

**potuz** 20:58
while the second "scrwing"  is much worse

**.vbuterin** 21:00
This avoids the worst aspects of other proposals:

* We don't need to do weird things with proposer rewards, because they can still be proportional to the rewards of what they include
* Incentive to participate only drops by 2x
* Light client minimal overhead only increases by 2x (and we add a bit of security due to faster switching)
* The size of the lottery drops from ~3 months of income to ~10 days of income
* Being in a sync committee is still net-good as long as you get included >=50% of the time

**potuz** 21:00
I thought about it, this actually moves from earning 32 times the regular reward to earning 4 times the regular reward for members. Still the biggest issue is the 512/150000 quotient

**.vbuterin** 21:00
Right, but at least it cuts the lottery size down by 8x

**.vbuterin** 21:02
Another problem with being *purely* penalty-only is that you would need special-case rewards for proposers, which ruins the way that incentives become much easier to reason about in altair

**potuz** 21:04
I didn't get that last part: proposers would get the same as they do now, for each "participant"... But I am not against a proposal that reduces the weight for sync-committee and ends up being not too sporadic. Will have to do the math, thought that dividing by two the epochs but keeping the committee size would still make it highly not-trivial to be non-included in 2 years.

**.vbuterin** 21:05
Right now there's a hard rule in Altair that proposer rewards are computed *entirely* by taking the rewards of what the proposer includes and multiplying by 8/56

**potuz** 21:05
That stays the same in my proposal I think. I may have gotten that wrong though

**.vbuterin** 21:05
That's really nice because it makes the incentive alignment clear and makes it easy to adjust constants and other rules without risking accidentally making rewards not add up to a base reward

**.vbuterin** 21:05
But how is that possible if you don't have rewards for participants?

**potuz** 21:06
I kept the same rewards for proposals, but changed the rewards for inclusion

**.vbuterin** 21:06
right but then the proposer rewards are no longer a clear function of inclusion rewards

**potuz** 21:06
So there's two loops in `process_sync_commitee` now, one for inclusions, and one for the complement

**potuz** 21:07
It can of course be one loop with an if statement 🙂

**.vbuterin** 21:07
So in your proposal, as written, let's say everyone performs perfectly

**.vbuterin** 21:07
Then the rewards for everything _except_ syncing and the proposer add up to 56/64

**potuz** 21:07
Then the proposer gets exactly the same as above

**potuz** 21:07
yes exactly

**.vbuterin** 21:07
Sorry fixed line above

**.vbuterin** 21:08
Because your weights are 28 + 14 + 14 for attesting

**potuz** 21:08
oh you say that the computation for proposals I made was 8/56

**.vbuterin** 21:08
The proposer's rewards for everything _except_ including sync committee signatures are (28 + 14 + 14)/64 * 8/56

**potuz** 21:08
instead of 8/64

**.vbuterin** 21:08
right

**potuz** 21:08
which is true indeed

**potuz** 21:08
yes, that would require a change in that denominator

**potuz** 21:09
I see your point

**.vbuterin** 21:09
So this is the kind of bug that really easily happens if we get away from proposer rewards being ONLY 8/56 of inclusion rewards

**potuz** 21:09
yes, this is indeed a bad thing cause any change in the specs requires careful computation instead of just simply maintaining that invariant

**potuz** 21:09
I agree

**.vbuterin** 21:09
right

**.vbuterin** 21:10
Hence why I think having both rewards and penalties (and proposer rewards are proportional to rewards) may be the best approach

**potuz** 21:11
I agree, I pushed that change just in case, but I agree that this is bug prone

**potuz** 21:12
I'll run the numbers with 2 instead of 8 and 256 epochs instead of 512 after cooking here

**pietjepuk** 21:12
I would say that anything that gets us closer to smooth rewards/penalties without being tricky is good. Of course the "smoothest" rewarding would indeed be something like <@!755590043632140352> approach if we assume all duties are performed perfectly. And the current approach makes sort of sense if we assume the opposite. 50/50 is probably not the right trade-off (at least I _hope_ that light sync duties are performed more than 50% of the time) , but still better than assuming the worst imo.

**.vbuterin** 21:13
Sounds good!

**potuz** 21:46
Alright, the probabilities shift to 91.5%, 58%, 33,5% and 11% for not inclusion in 1 month, 6 months, 1 year and 2 years. Earnings will be now 3% that we are forfeiting though so this is much lighter: namely we expect to see at least 15K validators forfeiting 3% of their earnings in 2 years with this method.

**.vbuterin** 21:47
Forfeiting 3% of earnings is within range of what would happen to you if you just have a somewhat bad hardware/internet setup

**.vbuterin** 21:47
so.... not too bad?

**potuz** 21:50
Yeah I had computed 3% of rewards for running geth before client optimization. And Anyway I expect that timely head will cost us more. I need to sleep on this to put my vote on something: the way you explained it, it becomes an issue of having code that may require mathematical maintenance (It is still wrong the proposer_rewards in my proposal) vs something that will mostly make small stakers lose money silently.

**potuz** 21:50
albeit little this time

**jgm** 22:15
If we're tweaking constants I'd prefer to see the numerator for sync committee rewards go to 1 rather than 2, as anything that reduces the benefits of centralization has to be a Good Thing.

With sync committee rewards being 1/64 and 256 epochs per committee that moves to a model that gives ~10K validators a loss of 1.5% over 2 years.  Note, however, that these figures will increase as the total number of validators increases so although the punishment for beign unlucky is being reduced, it is still present.

**potuz** 22:20
While we are here I'd like to reinforce two points that this whole discussion brought: 1) it would be very good to know the rationale for some of these constants, I made the proposal of penalties under the assumption that 8/64 was chosen for security considerations and now I see that 1/32 would be acceptable. 
2) Jim raised an important issue: in the last couple of calls it was said that we have almost a spec freeze. For anyone that has any job besides implementing ethereum PoS, following the repo these last few weeks was impossible. This restricts the window of possible collaborators to just the few guys from the EF in charge of this sub area plus the even less from each client team working out the implementation


### 2021-05-27

**potuz** 00:33
Thinking about the issue of the `base_reward` invariant. The issue of the `8/56` was created by insisting in giving rewards for the sync committee in the first place. In fact by moving to penalties the situation simplifies as we can simply use `8/64` and disregard completely the complications of sync_committee rewards. This simplifies further the rewards for attestation inclusions as well. I don't see in fact why this will cause future bugs as long as we don't think of sync committee rewards as rewards

**potuz** 01:54
Alright, FWIW, I fixed the penalties proposals by making it invariant with respect of changing the constants. The trick in current altair is to use that the sum of all weights is the denominator and then use expressions like `WEIGHT_DENOMINATOR - PROPOSER_WEIGHT` to actually mean the sum of all other weights. So I simply changed that and I'm using also quadratic expressions for the denominator where the factor above is replaced by `sum(PARTICIPATION_FLAG_WEIGHTS) + SYNC_PENALTY_WEIGHT`. I know <@!273808422753796097>  you're probably set for the reducing constants approach, but still I'd appreciate it if you and <@!144468805697929216> could give it a look. The branch is linked in the issue:
https://github.com/ethereum/eth2.0-specs/issues/2448

**.vbuterin** 15:04
got it!

**.vbuterin** 15:04
Here's my alternative PR btw:

**.vbuterin** 15:04
https://github.com/ethereum/eth2.0-specs/pull/2453/files

**jgm** 15:52
I'd be happier if the sync committee weight dropped to 1 rather than 2, but I recognise it causes a problem of what to do with the liberated 1.

**potuz** 15:54
~~Even in Vitalik's approach we can use the same denominators than in my proposal and just require that all weights except sync add up to the weight denominator~~

**potuz** 15:54
Ah strike that

**potuz** 20:03
<@!539495253418180618> I saw you're reviewing <@!273808422753796097>'s PR, in trying to make the tests pass for my own (even if it is not approved in favor of Vitalik's is a nice excuse for me to look at how the tests work) I realized that all the logic in the tests for sync rewards seem to be wrong. Take a look at 
https://github.com/ethereum/eth2.0-specs/blob/dev/tests/core/pyspec/eth2spec/test/altair/block_processing/test_process_sync_committee.py#L118 for example and compare it with `process_sync_committee` in https://github.com/ethereum/eth2.0-specs/blob/dev/specs/altair/beacon-chain.md. The rewards in the specs are independent of the index while these functions are via their effective balances

**potuz** 20:04
I can align them with the current specs but since these may change anyway because of the issue my PR or Vitalik's is trying to address, I figured I'd call your attention to it, instead of fixing them right away

**potuz** 21:11
By the way, you'll hit the same problem that I am hitting now that the tests for deposit top ups for example, and others that rely on `build_empty_block` since this  builds blocks with no participation in the sync committee and thus the state transition penalizes some validators (both in my proposal and Vitalik's) hence the tests fail. I fixed the tests for the logic of the sync committee, but the phase0 tests are going to be a little trickier.


### 2021-05-31

**arnetheduck** 12:27
what's the reason for `SyncCommittee.pubkeys` to be public keys and not indices?

**.vbuterin** 20:47
So that a light client can make a merkle proof to the sync committee and directly get the pubkeys


### 2021-06-03

**dapplion** 14:26
Can you remind me why we don't want to have direct penalties for not doing the sync committee duties?

**dapplion** 14:28
2) Right now there is only an aggregate of all sync committee pubkeys in the state. I assume that's to allow consumers to follow updates consuming less bandwidth. Then a single sync committee member can invalidate the usefulness of that aggregate pubkey by not participating. Is that correct?

**potuz** 15:19
in both proposals that are currently involved on the topic there will be penalties for not participating


### 2021-06-22

**ralexstokes** 18:17
light clients can subtract pubkeys to match the given participation on a particular aggregate signature, the idea w/ the aggregate is to facilitate less computation in the expected/optimistic case w/ relatively high participation (only a few subtractions, rather than starting from 0 and adding the full committee together)


### 2021-06-28

**tennisbowling** 15:29
you can't use lighhouse with geth light


### 2021-07-12

**djrtwo** 14:43
<@!144468805697929216> <@!415109946682769408>  -- moving sync committee aggregation constant selection converstaion here

**djrtwo** 14:53
I'm okay with the suggestion to move to 16. We were trying to cut down on the global overhead of a not incredibly critical channel but we did that without going back to the math

**djrtwo** 14:53
16 looks like the right choice here

**djrtwo** 14:53
and if we have `64*16` messages on the global attestation aggregate channel already

**djrtwo** 14:54
it's only ~6% increase on this global aggregate gossip


### 2021-07-13

**arnetheduck** 13:10
one issue we're facing when running higher validator counts is actually checking _if_ we should be aggregators, given that we have to do this per slot, per validator - ie because we have to produce a signature to make the check, it's a bit .. slowish

**arnetheduck** 13:11
(the above applies to attestation aggregation)


### 2021-08-03

**jgm** 08:04
Quick data dump for sync committees and devnet 2.  I took 1,024 slots (which involved 1,011 blocks) from the start of the latest sync committee (slot 32,768) as my data slice.  Comments:

  - there are a number of occasions where all 512 votes were present in the block (yay)
    - including the first slot of the period (double yay)
  - some clients seem to have a much lower inclusion rate than others (surmising through the chunking of vote frequency)
  - there is no obvious "beginning of epoch" problem with a reduction in votes for lower slot-in-epoch blocks

Raw data and graphs are at https://docs.google.com/spreadsheets/d/1xatADifGpQnrgDP81uVjvmpklzLzpG4N_5ay4KGirFI/edit?usp=sharing

**ralexstokes** 17:38
that's all super exciting to hear! looking forward to watching how pyrmont shapes up


### 2021-08-04

**djrtwo** 14:25
thanks <@144468805697929216>!

<@!199561711278227457> which clients map to the index drops?

**parithosh** 14:42
here's the mapping:
```
0-500: EF teku
500-1000: EF lighthouse
1000-1500: EF lighthouse 
1500-2000: EF prysm
2000-4000: Prysm
4000-6000: Nimbus
6000-8000: Teku
8000-10000: Lighthouse
10000-12000: Lodestar
12000-13000:Teku beacon + vouch validator
```


### 2021-09-30

**pipermerriam** 16:16
FYI: I've encouraged some of the CDAP cohort-one people who are interested in beacon chain light clients to use this channel for their discussions and learning

**jinfwhuang** 16:33
<@!840137734768689163> We are suggested to use this channel as a study-group for "beacon chain light client".

**jinfwhuang** 16:48
For `#beacon-chain-light-client-study-group`, here are two topics I suggest that we will tackle next. Feel free to ask questions here for us to find out together.
1. How does "header update" work? Understand what information is required for block header transition, what is the update mechanism
2. How could a client participat in the  "portal-network" to get the necessary data to complete the header update?

**_jmc_.** 16:51
Great! Thanks for getting things moving Jin!

**obli131** 20:50
<@!646424665572507648> <@!840137734768689163> <@!428426502825050112>  looking this as a starter on light clients https://our.status.im/nimbus-fluffly/


### 2021-10-01

**jinfwhuang** 02:15
Great! Thanks. We will take a look at that as well.


### 2021-10-02

**jeremyakatsa** 22:48
Hi All.

I’m currently building an iteration of the 
``Altair Minimal Light Client Prototype`` 
in Java… 

If anyone is interested in bouncing ideas, I’m more than open to collaborating.

DMs Open 📥


### 2021-10-03

**pipermerriam** 00:38
Link?

**jeremyakatsa** 00:52
https://github.com/jeyakatsa/Altair----Minimal-Light-Client-Prototype

**_jmc_.** 09:10
<@646424665572507648>  <@744692093061955645>  <@818957367978885142> <@428426502825050112> beacon light client study group call tomorrow (Monday)? Just to chat through what we've learned and see if we can answer any of each other's outstanding questions? 1700 UTC seems like a sensible time across most time zones. Y/N?

**jeremyakatsa** 21:45
DMed you.

**jinfwhuang** 21:48
I am happy to coordinate it. Can you dm at directly with your email? I will send out a preliminary calendar invite and then coordinate from there.

**jinfwhuang** 21:52
the proposed time works for me.

**jeremyakatsa** 23:22
DMed you.


### 2021-10-04

**jinfwhuang** 18:09
<@!840137734768689163>  and I just had a one hour, unstructured study group zoom call for sharing note. We will have another call the coming Thursday 10am, PST. If you are interested in joining, feel free to DM with your email. I will add you to the calendar event.


### 2021-10-05

**caseygardiner** 06:06
I'd love to help!

**ralexstokes** 08:15
<@!646424665572507648> i'll join if i can make that time! i'll dm you

**jeremyakatsa** 12:06
Great! I’ll DM you all the details, etc later on today.


### 2021-10-07

**ralexstokes** 05:46
hey all, can't make the light client call this time but would love to join for the next one!

**_jmc_.** 07:19
sure - we will keep you posted!

**jinfwhuang** 15:52
<@!539495253418180618> , we are hoping to chat with you on understand what has been thought/written out about the "networking" part of beacon-chain light client design.

**jinfwhuang** 15:52
See: https://github.com/ethereum/portal-network-specs/issues/93

**jinfwhuang** 15:54
I am thinking that if we could sketch out some high level overviews, we should be able to make progress in both writing out the specs and also implementing some POC in the respective eth2 clients.

**jinfwhuang** 16:03
We will be having a study-group meetup in an hour. Feel free to join if you are interested. https://us04web.zoom.us/j/74438574896?pwd=V28rNXlPQzAxSXA3SWlJb3VYOUhCUT09

**qyu6306** 16:08
Thanks for sharing! I'm interested in joining the group but cannot make it today. When will be the next meetup? <@!646424665572507648>

**_jmc_.** 16:18
we haven't set the next meeting yet, but so far we have met at 1700 UTC on Mondays and Thursdays but can flex depending on what works for people

**qyu6306** 16:19
Thanks! Is there also central place that documents progress?

**_jmc_.** 16:39
just our respective notes on the cohort-one github repository so far. It's informal, the purpose is just to try to answer each other's basic questions and think through some potential specs. So far we focused on understanding the networking layer - Jin started at the consensus layer/Prysm end and worked back, I started at the execution layer/Geth end and worked forward, hopefully today we meet in the middle and decide where to go next (probably beacon portal specs)!

**jinfwhuang** 17:10
https://us02web.zoom.us/j/84563781367?pwd=aXZZN3FMWXdzaElFQXlhOXl2UEZqQT09

**jinfwhuang** 23:03
If you are interested in getting the calendar invite for the call, DM me with your email. The next meeting is set at 10am-11am, US Pacific Time, Tuesday 10/12.


### 2021-10-08

**ralexstokes** 06:11
certainly! i'll join one of the study group calls soon


### 2021-10-10

**seroze1** 11:56
sry <@!840137734768689163>  completely missed this

**seroze1** 11:57
+1

**_jmc_.** 12:32
Np, always welcome to join us another time if you feel like it , times are being posted in this channel 🖖


### 2021-10-12

**seroze1** 13:22
is the meeting happening today?

**jinfwhuang** 14:03
<@!428426502825050112> We are having the meeting tomorrow instead. Meeting time is: https://everytimezone.com/s/e2ae3092


### 2021-10-13

**jinfwhuang** 17:01
Join Zoom Meeting
https://us04web.zoom.us/j/77054719034?pwd=bFBja0puLzNuY1E4L2JMVjhlSkpxdz09

Meeting ID: 770 5471 9034
Passcode: jT5Ytq

**jinfwhuang** 17:11
Join Zoom Meeting
https://us02web.zoom.us/j/81850882027?pwd=U1pDeDQzeFJHanlsbDlCM1Erb0hxdz09

Meeting ID: 818 5088 2027
Passcode: 689084
One tap mobile
+16699009128,,81850882027#,,,,*689084# US (San Jose)
+13462487799,,81850882027#,,,,*689084# US (Houston)

Dial by your location
        +1 669 900 9128 US (San Jose)
        +1 346 248 7799 US (Houston)
        +1 253 215 8782 US (Tacoma)
        +1 646 558 8656 US (New York)
        +1 301 715 8592 US (Washington DC)
        +1 312 626 6799 US (Chicago)
Meeting ID: 818 5088 2027
Passcode: 689084
Find your local number: https://us02web.zoom.us/u/kcnplFaJpj

**ralexstokes** 17:45
https://hackmd.io/hsCz1G3BTyiwwJtjT4pe2Q?view

**ralexstokes** 17:58
https://ethereum.github.io/beacon-APIs/

**ralexstokes** 18:18
for those who missed the call just now, me and some of the CDAP participants chatted about the relationship b/t a beacon chain (consensus) light client and the efforts towards building the portal network; i think our main takeaway was that they are trying to accomplish slightly different things and that the overall design space is quite big 🙂  i think the CDAP'ers on the call are going to think a bit more about what they want to tackle during their cohort, chatting w/ them raised some  questions about how we are going to proceed w/ bootstrapping beacon chain light clients and i intend to write up some notes on this front soon


### 2021-10-14

**jeremyakatsa** 01:11
<@539495253418180618> <@646424665572507648> Any chance you guys can record the calls and post them online somewhere for others to review/comment on? 

Some people (due to time constraints) cannot attend those zoom calls at said times…

**jinfwhuang** 01:15
Sure. We can record the relevant meetings in the future.

**jeremyakatsa** 01:36
Awesome.

**potuz** 11:31
what was the verdict? I got the impression most cohort participants wanted to work on the portal network, perhaps because of Piper's presence. I'd be more interested in BC light-clients cause those can be out of paper right now and be deployed before the merge without any intervention from teams (or at least without any consensus changes).

**potuz** 11:32
I missed the call, but if anyone is planning a C++ version of such a client, I'd help

**ralexstokes** 11:33
No particular verdict, I think the CDAP participants just wanted to hear more, think they are going to consider their own path forward, we are here to support them where we can

**ralexstokes** 11:34
Yeah the point of relative timing came up — we can build beacon chain light clients today, portal network is a larger effort and still evolving from what I can tell

**potuz** 11:34
It may even be that the portal network benefits from efforts in having a finished BC light client

**ralexstokes** 11:35
Most consensus teams have some kind of beacon chain light client in the works (or even ready for mainnet, lodestar)

**potuz** 11:35
I'm only aware of chainsafe's, didn't know of others. Only heard from prysm but wasn't public

**ralexstokes** 11:35
Yeah we discussed the idea of the portal network acting as a data source for the consensus light client

**potuz** 11:36
Right, this came up the other day in <#595721451651465227> arguing with <@!301186049323958275>

**ralexstokes** 11:36
This is what I was alluding to with “big design space” above

**potuz** 11:37
So is the understanding correct that BC light clients plus some way of solving data-availability would be the main goal to attain?

**potuz** 11:37
and that the Portal Network would solve the data-availability problem for those clients.

**_jmc_.** 14:08
We didnt come to a conclusion in the call yesterday but imho a possible route forwards for the cdap group is to split into two branches, one aiming to spec out and build a BC light client on the existing p2p network and maybe a separate branch exploring how the portal network could become a de facto light client server later. We'll chat about it in our next call and see how things fall out.

**pipermerriam** 14:42
If anyone successfully wraps their head around the two ideas and how they may relate to each other (traditional beacon chain light client approach and whatever ideas there are for portal network based things) I'd be really interested in seeing that (and reading it) as a written up document that tried to capture all the moving parts.

**jeremyakatsa** 16:32
I’m already 2+ weeks into building out a version of the BC light client prototype, so I can continue being part of that branch for the P2P network.

**_jmc_.** 16:44
Hi Jeremy, awesome - we should arrange a chat in a time zone that works for you so we can coordinate

**jinfwhuang** 17:04
I am writing up something of this sort. I will share with you next week after I gather more information.

**jinfwhuang** 17:04
Very quickly, I think there could be three separate efforts.
1. beacon-chain light-client core client-side logic
2. beacon-chain light-client networking/RPC layer, similar to LES
3. portal network as a data source for beacon-chain

The easiest approach to building a functioning BC light client is probably 1+2. However, 1+3 is might be a more robust long term strategy. If we could coordinate the design, it would be best if we could build 1+2 in such a way that `2` could be swapped out easily and replace with it `3` later on.

**jinfwhuang** 17:08
As far as I could gather,
- Lodestar already has a prototype that contains elements of `1` and `2` https://hackmd.io/hsCz1G3BTyiwwJtjT4pe2Q?view

- Prysm is starting an effort along the path of `1+2`.  https://github.com/prysmaticlabs/prysm/compare/light?expand=1 
- We do not have the specs written out for the subprotocols to support `3` (portal network).

**pipermerriam** 17:27
IIUC: `1` is more about the logic for how to take the data from `2` or `3` and determine the canonical chain.  `2` and `3` are alternative ways to get the necessary protocol data in a manner that is provable/verifyable/etc.

**jinfwhuang** 17:32
yup, that is correct. `1` could be considered all client side logic. `2` and `3` are alternative ways to get the necessary data from peers.

**jinfwhuang** 17:33
If we could coordinate the design effort, we could make it such that both a **light-client** or **portal-light-client** could take advantage the same client side logic.

**jinfwhuang** 17:34
Or we could build two things `1+2`  (light-client), and then `1'+3` (portal-light-client)

**_jmc_.** 17:38
I think the client side logic for determining the canonical chain is fairly established as the current and upcoming sync committees are reported in the block headers so the block signatures can be verified. What is less clear (maybe just to me, maybe generally) is how beacon nodes will serve merkle branches to light clients making requests for specific execution data.

**djrtwo** 17:40
food for thought on how to serve data wrt (1). A gossip channel (one for per-slot, and one for per-epoch) for light-client updates would make quite a bit of sense for light  clients continually following the head. Rather than relying on a server for each update. Gossip for such updates would require just one actor to seed the gossip channel with the update

**jinfwhuang** 17:40
the client-side logic will be more than just updating to the latest header.

**jinfwhuang** 17:46
client-side work could be: updating header, using and constructing proofs, chain reorg, etc. Maybe, a light-client could replace a full client for someone who is running a validator node. If all of those codes are sufficieintly de-coupled from the "p2p" layer, then the light-client could evolve the p2p layer.

**jinfwhuang** 17:48
that is good idea.

**jinfwhuang** 17:50
it is a slight lean toward what the portal network. we could just create these gossip channels/subnet as part of the portal network.

**jeremyakatsa** 18:26
I can continue working on the logic (in Java [based off the Consensys Teku protocol])… Will sift through all this info.

**trent_vanepps** 21:57
https://twitter.com/ChainSafeth/status/1448725445038518273?s=20


### 2021-10-15

**dtb_** 17:50
basic question regarding sync committees via the altair spec. when the next sync committee is selected, it's possible for duplicate validator indices to exist if there is a small validator set of < 512 + 128. in practice, is there a situation where there would ever be a validator set that small, or is that just a general safety measure? put differently -- the active(?) validator set is around 250k right now, which would be the validator pool size the sync committee is being selected from...nothing close to the "small set" of 640 validators. just trying to understand the comment in this function: https://github.com/ethereum/annotated-spec/blob/master/altair/beacon-chain.md#get_sync_committee_indices

**dtb_** 17:50
the randomized selection process could result in dupes, but the whole committee size comment is throwing me off

**jgm** 18:57
Probability of duplicates is based off the total number of active validators, but it's always a possibility.

**potuz** 22:06
Yeah that comment is unfortunate, one thing about randomness is that no matter the committee size, as long as it's bigger than 1 we eventually expect to see duplicates


### 2021-10-16

**jeremyakatsa** 02:15
In regards to Jin's statement, the Chainsafe Team's Ethereum 2 Light Client Prototype can be found here: https://github.com/ChainSafe/eth2-light-client-demo 

Will come back tomorrow with more information about this (currently in conversation with Chainsafe).

**_jmc_.** 14:19
Cool - I also started pulling some draft notes together on this topic - WIP but perhaps useful as a basis for study group discussions?
 https://github.com/ethereum-cdap/cohort-one/blob/master/notes/j-cook/beacon-light-client-network.md

@Jeremy Akatsa#0957 let me/us know if there is a good time for you to connect this week 😊

**jeremyakatsa** 22:11
Hi team!

Updates:

Just spoke with the Teku(Consensys) team about the Java logic protocol portion of the light client… They said they don’t need one (in leu to Chainsafe’s light client demo), but, are open to having one so I’ve decided to continue the build (and hopefully finish before the CDAP program ends). 

What they need is the light client server infrastructure built into their already running Teku protocol: https://github.com/ConsenSys/teku/issues/4230 so I’ll be working on this in parallel.

**jeremyakatsa** 22:11
In conclusion: **I’ll be working closely with the Teku team at Consensys moving forward.**

I’ll hop on here for any additions/updates/questions etc.

Let me know if you all have any questions.

Thanks.


### 2021-10-19

**ralexstokes** 07:30
can't make this next call  <@!646424665572507648> with a scheduling conflict but in general that time is pretty ok for me, excited to see where these efforts go!

**ralexstokes** 07:30
sounds great jeremy, i don't work much with the teku codebase but happy to field any questions if something comes up

**raulj** 13:23
Hi Jin! I see you discovered our prototype branch. We are indeed trying out elements 1 and 2 for now, and are just working on this in our free time as there are other high priorities we need to ship at Prysm. However, I am happy to answer any questions about building light clients in Golang and/or integrating with Prysm 🙂

**jinfwhuang** 17:45
Thanks, Raul. I will reach out to ask you questions and also get your comments on how we should pursue the light client effort within the prysm codebase.

**jinfwhuang** 18:02
we are having a meetup to discuss the latest. feel free to join whomever is interested. https://us02web.zoom.us/j/86457184877?pwd=MXlld1ZOTVZTZXdRUEEwdjB3OFBtZz09

**seroze1** 18:03
i will join in 10 mins


### 2021-10-20

**jinfwhuang** 19:09
As suggested by <@!364458974906548225> , I wrote up a post on how to think about classify different level of beacon chain light client.

**jinfwhuang** 19:09
See: https://ethresear.ch/t/beacon-chain-light-client-classification/11061

**jeremyakatsa** 19:10
This is awesome man. Great work!

**jinfwhuang** 19:11
I am going to write up another post that discusses the interplay between "input data" and "networking".

**jinfwhuang** 19:13
The goal for these posts is to allow someone to more easily define a "light client proposal". That is, a light client implementation proposal should at least define two things: 1) what APIs is it capable of answering 2) where does it get its input data from.

**dtb_** 19:48
continuing yesterday's convo and "level 3" -- tbd if this case is possible, but in ideal world, it would be. however, in order to determine the set of validators attesting to or proposing blocks in each slot, a light client would need to have access to the entire state of validators to then compute attesters/proposers...which would make it much to heavy, right? just curious if/how this computation could be enabled without storing the full validator list

**dtb_** 19:48
obviously, its an idea for the future state and not fully baked...just wondering if there's any thought as to how to make it possible

**jinfwhuang** 19:51
It is possible that level 3 is a stretch; more details probably need to work out there....The attesting client only needs to know which (epoch-slot) he is assigned to and attest the blocks associated with that slot.

**jinfwhuang** 19:52
I have to double check the "committee assignment" algorithm to see how much beacon-chain state information it requires to perform that calculation. But my hunch is that it shouldn't require the full validator list.

**dtb_** 20:02
Gotcha, yeah I guess an "attesting light client" could be told what their attestation duties are and wouldnt need state for that...there'd need to be no finality delay tho such that they could be told their duties in real-time. Not my expertise on that aspect lol still learning networking. However, at least in the current specs, computing the beacon or sync committee would require full beacon state https://github.com/ethereum/consensus-specs/blob/dev/specs/phase0/beacon-chain.md#get_beacon_committee

**jinfwhuang** 20:52
Here is the post on light-client networking. https://ethresear.ch/t/beacon-chain-light-client-networking/11063

**jinfwhuang** 20:53
Look at `compute_committee` and `compute_shuffled_index`.

**dtb_** 21:25
thanks, so `compute_committee` takes a sequence of validator `indices` -- i think this is the entire active validator set of indices? and then the shuffled index is based on the length of those indices, so basically the same dependency. aka level 3 depends on whether  `indices` is or isnt the full active validator set as `indices`?

**jinfwhuang** 21:27
what if one is only interested in knowing the committee assignment of a single validator index, instead of a list ?

**dtb_** 22:08
hmm yeah i'm not sure. it seems like phase0/altair specs require state as well as an individual validator's index for most of the related functions (e.g., `is_assigned_to_sync_committee` in the altair/validator specs would kinda relate). maybe if a sync committee validator could compute a subset of light client attesters, and then they could store a list of just those indices in `LightClientUpdate` or something? to help answer the question "is this index a light-client-attester" for the light client? idk


### 2021-10-23

**jeremyakatsa** 01:37
Hi Team.

In order to expediate the R&D Light Client process, Chainsafe's Lodestar Light Client can be found here: https://github.com/ChainSafe/lodestar/tree/master/packages/light-client

**jeremyakatsa** 01:38
By the looks of it, it seems like they've already barged through Level 1 & 2 based off Jin's classifications and Piper's spotlight so as it appears, there's already a light client implementation in this language:
- Typescript(Lodestar client) {linked above}

Thus, it seems like we'll need light client implementations in these languages:
**- Go**(Prysm client)
**- Rust**(Lighthouse client),
**- Java**(Teku client)
**- Nim**(Nimbus client)
**- C#**(Cortex client)

**_jmc_.** 18:24
Great - atm Jin is working with Go and I'm on Rust (open door to collaborations as always). One thing I've been wondering though is why we actually need light clients attached to all the full clients - couldnt a light client be agnostic to the full client it queries, since it is just making http requests? I guess it makes sense from a client diversity perspective, and each full client will need to be modified to serve the light client requests anyway so perhaps that is good enough reason.

**jeremyakatsa** 19:29
As I understand it, the light clients essentially create “satellite nodes” within cellphones, laptops and other smaller devices unable to handle the throughput needed to validate full nodes.  Essentially helping to secure the network more.

More info here: https://eth.wiki/concepts/light-client-protocol

**jeremyakatsa** 20:33
Hi All 👋

Based on what I've gathered on this channel, I created a Light Client R&D aggregator where we can all source notes/findings/etc in order to declutter this channel and so everyone within the Ethereum Foundation can stay up-to-date on who is working on what, etc:
https://github.com/ethereum-cdap/cohort-one/blob/master/notes/Light-Clients-R&D.md

**jeremyakatsa** 20:33
Feel free to edit the above page and/or find a better location for it within the Ethereum Foundation Github.

All the best.

**_jmc_.** 20:51
Brilliant - thanks for doing this!


### 2021-10-26

**jinfwhuang** 03:28
I wrote a PR for a limited set of portal network subnetworks that are used by beacon chain. feel free to review and comment.  https://github.com/ethereum/portal-network-specs/pull/99/files


### 2021-10-28

**Deleted User** 06:05
Hi all 👋 
I have a basic question concerning the Ethereum light client: How does a light node, which has address X, understands that it received a transaction (to his own address X)? Any reference, possibly in the geth code, where I can refer to  the code that handles this case?  
Thanks a lot!

**jeremyakatsa** 09:39
https://github.com/ChainSafe/lodestar/tree/master/packages/light-client

**ralexstokes** 20:15
hiya -- this channel is more for consensus light clients -- if you want help with the current geth light client using LES i'd suggest you check in the geth discord; that being said, once we build out beacon chain light clients you will be able to ask for arbitrary parts of the full state at a given point in time; getting an event that address X received some interaction is a bit tricky as you need to be watching the effects of every transaction... you would either want to scan receipts of each execution block, or periodically poll X for some change in state (and possibly binary search backwards to find the block where the change happened)

**ralexstokes** 20:16
i think status has someone working on a nimbus light client, let me see if i can loop them in

**ralexstokes** 20:32
i think i'm missing some context to you and <@!646424665572507648> 's conversation but the pubkeys of the validators in a given sync committee are part of the data fed to a light client

**ralexstokes** 20:32
otherwise you need the full active validator set at a given epoch and the randao mix for that epoch, and then you have to do a bunch of shuffling

**ralexstokes** 20:33
by providing the "output" of this computation in the `SyncCommittee` data, a light client doesn't have to do all of this work

**ralexstokes** 20:33
the way the shuffling algo works, you can actually run it for one index and get back the shuffled position, but you still need to know the overall size of the set and the randomness input

**ralexstokes** 20:35
generally, the sync protocol suggested in the specs repo gives only enough data for some node to follow the finalized header chain; given this header chain, such a node can turn around and ask about "point" queries in a way that can be authenticated against their local view of the chain

**ralexstokes** 20:36
something i expect us to run into as we dig in here is what exactly we mean by "light", and that there will be a spectrum of client types as we add in various features here or there (a "reorging" light client, a gossip net for light clients, etc.)

**ralexstokes** 20:37
<@!646424665572507648> any interest to put together another light client call soon? just want to make sure i don't miss it 🙂

**jinfwhuang** 20:39
Sure. How about tomorrow morning? Let's see <@!840137734768689163> and <@!726966670211678378> are available.

**ralexstokes** 20:39
only if there is enough content/updates for a call, i'd rather they be demand-driven

**jinfwhuang** 20:39
there is.

**_jmc_.** 20:40
Great for me. And we were overdue a call anyway.

**jinfwhuang** 20:40
great.

**ralexstokes** 20:43
also <@!818957367978885142> and <@!428426502825050112> if you are interested

**ralexstokes** 20:44
11am pacific time 10/29

**dtb_** 20:45
Yup, works here too

**jinfwhuang** 20:46
I put them on the calendar invite invite as well. I know that <@!818957367978885142> usually has conflicts during daytime hours. I would like to find a time that works well for him as well. If anyone could suggest an alternative time, let's do that.

**potuz** 23:14
Are you guys recording those meetings?


### 2021-10-29

**_jmc_.** 08:22
We haven't been recording.
The idea was to have a very informal opportunity to bounce our stupidest questions around - ppl generally don't feel comfortable doing that when they're recorded.

**potuz** 08:28
Are notes being kept in one place?

**_jmc_.** 08:30
We are each making individual notes in the cohort one github and <@818957367978885142> has started a light client R&D repo (https://github.com/ethereum-cdap/cohort-one/blob/master/notes/Light-Clients-R&D.md) where we are now starting to collectively  pool info.

**dapplion** 13:14
Can I join too?

**dapplion** 13:15
<@!202397237962211328> please DM me if you are around ❤️

**ralexstokes** 13:18
Certainly

**ralexstokes** 13:19
If you dm email I’ll try to add to invite

**dapplion** 13:19
sent friend req

**potuz** 13:34
Is it still today  18UTC ?

**ralexstokes** 14:05
yep

**terencechain** 14:05
👋 interested to join, will the zoom link be shared here prior to the call?

**ralexstokes** 14:06
yeah i'll make sure we post something here

**potuz** 14:08
😩  organizing a conference and they put the meeting at that exact time here

**potuz** 14:15
I have an unrelated question about these zoom meetings. Is there any reason why they're not held directly here in this Discord server? Is there a lot of Spam?

**ralexstokes** 14:20
like using discord to host the call? no reason

**ralexstokes** 14:20
other than just what ppl are used to doing

**potuz** 14:42
It sort of I feel that I'm lurking enough that I'd see people in a room called "light client call" and just jump in. Admittedly it's useless except for those that just want to hear

**_jmc_.** 14:49
there's no specific reason behind this except that it when it started it was just Jin and I chatting and we defaulted to Zoom. We can certainly change to discord if its the preferred option.

**jinfwhuang** 17:52
Here is the zoom link. The meeting starts in 10 minutes. https://us02web.zoom.us/j/85600576409?pwd=RTlTdi8yWmxXYjJwOEo1bEFZZDhCQT09

**terencechain** 18:29
Mentioned in zoom. Here's some current light client/server API endpoints proposed and used by <@!534934855113506836> 

https://hackmd.io/hsCz1G3BTyiwwJtjT4pe2Q?view


### 2021-10-30

**ralexstokes** 09:57
<@!646424665572507648> wanted to highlight this response https://ethresear.ch/t/beacon-chain-light-client-classification/11061/2?u=ralexstokes

**ralexstokes** 09:58
we actually don't want to introduce this capability for a "light" validator, and i'd say any avenues we find to minimize the validating load should be "upstreamed" into the core consensus protocol where they exist

**_jmc_.** 10:34
Is it really a good idea to allow attestation from a light client that doesnt necessarily have staked assets at risk? Seems like a potential attack vector especially if the client is really resource-light (easy and cheap to attack using many clients). 

Levels 1 and 2 make sense to me, but they seem like consecutive stages in a development roadmap rather than a design choice to make at the outset (i.e. develop level 1 light client w client/server model then swap in p2p gossiping later).

**ralexstokes** 10:35
attestations only make sense in the context of some locked stake (otherwise anyone can go off and attest to whatever valid or invalid chain they desire)

**ralexstokes** 10:36
the idea of "level 3" is that you are still a bonded validator but you only do the attestation duty

**ralexstokes** 10:36
assuming you have dropped other data/state necessary to actually produce blocks

**ralexstokes** 10:36
but this basically makes you a "lazy validator" and for many reasons is not game-theoretically stable wrt a secure consensus protocol 🙂

**_jmc_.** 10:42
Ok I see - the l3 light client is a validator with staked eth but reduced validator duties.

**ralexstokes** 10:55
well more that they just don't do some of them

**ralexstokes** 10:56
the duties are still there, and/or should be for the "uniformity" reasons i gave in my ethresear.ch response

**ralexstokes** 10:57
we can actually search for "lazy validator" on ethresear.ch to get a view of the "literature" on this topic, if anyone wants more context

**ralexstokes** 10:57
and moreover we are trying to mitigate these issues where we can for ethereum validators, e.g. with proofs of custody


### 2021-10-31

**jinfwhuang** 01:42
I agree with many of the points that Alex raised about a light client supporting "attestations". As of now, there is definitely not enough details to define a feasible version. The classification by "functionality" is a method to think about light weight clients. Classifying light client in terms of what they could do forces us to be specific about what we mean by a light client.

I responded to Alex's discussions on "light validator" on the ethresear.ch thread. I argued that there could be value in breaking that "uniformity" ideal.

**ralexstokes** 13:42
yeah i certainly hear what you are saying 🙂 the thought exercise is definitely valuable, if it that direction became more realistic i'd say our efforts are better spent making it easier to run a beacon node before we add an entirely new class of consensus actor.... my 2 wei


### 2021-11-04

**jinfwhuang** 14:21
Here is a PR that updates the beacon-chain data type on the portal network. It addresses some issues that <@!688748669268132001> raised based on their experiences in building a light client demo in lodestar. I also think that the same data types should be adopted for the rpc approach as well. For those who are interested, please review https://github.com/ethereum/portal-network-specs/pull/102

**dapplion** 19:08
Skip sync is a cool name tho it's actually strictly continuous but with wide jump.


### 2021-11-05

**jinfwhuang** 00:41
I am down to use an alternative name as well. The idea is that it allows an outdated client to catch up to recent head without needing to use a trusted source.


### 2021-11-08

**norswap** 12:58
what is a good introductory page on light client that I can link to introduce the concept?

**dtb_** 18:33
Lodestar (the only live light client) has a write up on it here: https://medium.com/chainsafe-systems/lodestar-releases-light-client-prototype-40f300361c65 or the sync protocol spec, if you want to know the technical basics: https://github.com/ethereum/consensus-specs/blob/dev/specs/altair/sync-protocol.md

**dtb_** 18:33
if you're looking for something less technical, i have a WIP that assumes ethereum knowledge but attempts to keep it introductory (e.g., briefly touches on PoS etc and is very general about Altair/sync): https://hackmd.io/@dtb/HJOEaJPwt


### 2021-11-09

**jinfwhuang** 23:54
@here Any interest to have a catchup meeting to see what we are all are working on ? I am suggesting: https://everytimezone.com/s/82506fd4


### 2021-11-10

**dtb_** 08:28
sure, that works for me

**ralexstokes** 14:31
i can make that call

**_jmc_.** 20:16
Good for me too!

**thetaoist** 20:17
I will listen in for sure.

**potuz** 23:23
Nice I'll be able to listen once


### 2021-11-11

**terencechain** 19:03
@here call happening now

**jinfwhuang** 19:03
https://us02web.zoom.us/j/85600576409?pwd=RTlTdi8yWmxXYjJwOEo1bEFZZDhCQT09


### 2021-11-17

**dapplion** 10:35
Lodestar is pushing to do a browser based lightclient (post-merge) supported by N Infura style servers that can do basic functionality restricted to showing account balances + ERC20 token balances. 

Just spoke with <@!202397237962211328> (Geth) and he is onboard to add a new JSON RPC method to expose LES functionality through there. Specifically, given a recent state root + account + (optional) storage address return an encoded proof.

Does the EthereumJS team (cc <@!425269142615097345> <@!263093996044156938> ) have implemented functionality that could decode and validate LES style proofs and work in the browser? Otherwise what can we contribute to support the above usecase?

**zsfelfoldi** 10:44
I just checked and we already have an `eth_getProof` endpoint that might be enough for you 🙂

**dapplion** 10:45
If it's not documented in the docs, could you link to the code? https://geth.ethereum.org/docs/rpc/ns-eth

**zsfelfoldi** 10:47
https://github.com/ethereum/go-ethereum/blob/master/internal/ethapi/api.go#L653

**zsfelfoldi** 10:49
It returns the account data in json so you have to re-encode the account object. The trie nodes leading to the account are returned as hex encoded rlp so you need to decode the rlp there in order to verify the hashes.

**zsfelfoldi** 10:50
When following the address path in the trie nodes you also need to keep in mind that addresses are internally hashed so the actual path to follow in the trie is calculated as SHA3(address). Same applies for contract storage entries.

**zsfelfoldi** 10:54
Also, this proves the account/contract starting from the state root but expects block hash/number to identify the block.  So you also need to verify the EL block header on the client side.

**zsfelfoldi** 10:58
Ping me if you are stuck somewhere in the process 🙂

**holgerd77** 11:38
<@!688748669268132001> don't have the whole context here and no time to catch up on the discussion, so just to throw in the ring: we have recently implemented LES v3/v4 for our devp2p library along this PR https://github.com/ethereumjs/ethereumjs-monorepo/pull/1324, our client also somewhat supports LES but this is highly untested since it is so difficult to find any peers so we gave up at some point.

Let me know if this helps and/or if you need more context, happy to provide!

**dapplion** 12:56
To rephrase my question, does ethereumjs contain code that would be able to consume the response from https://github.com/ethereum/go-ethereum/blob/master/internal/ethapi/api.go#L653 and validate against a known state root?

I'm catching up with how eth1 proofs work, so excuse my limited understanding.

**holgerd77** 13:02
<@!688748669268132001> we have functionality in our Trie library to verify merkle proofs - see https://github.com/ethereumjs/ethereumjs-monorepo/tree/master/packages/trie#merkle-proofs - but I guess not in the given format from above.

I am not mistaken this open issue we have on `eth_getProof` (EIP-1186) https://github.com/ethereumjs/ethereumjs-monorepo/issues/1078 should be related, where we also have some implementation done but not yet merged.

**dapplion** 13:11
Thanks for the links, that's great progress! How much dev work is necessary to parse eth_getProof (EIP-1186) responses provided there's already some impl done?

**holgerd77** 13:27
<@!688748669268132001> not too much I guess, to have this specific work finalized should take roughly 2-3 weeks I guess (needs confirmation 🙂 ).

Could you redescribe your use case? What would you want to have from our side? Does our client play a role in this? Or are you requesting the data (proof) yourself from Lodestar and need just a library to verify the respective proof (that would likely/eventually our Trie library)? 🤔

//cc <@!508125616940515329>

**dapplion** 14:00
To recap, the goal is to demo a minimum viable browser based light-client that shows recent user data (no execution and no p2p networking, view only)

Specifically a browser based app (either UI or extension) that communicates via HTTP with:
- consensus client to get head + execution payload state root (dedicated REST endpoints on the beacon node, pending standardization) This part will be covered by `@chainsafe/lodestar-light-client`
- execution client to get proofs (with eth_getProof) for the user input address(es)

If EthereumJS full node is able to serve eth_getProof requests it could also be the backend for the execution part. But the blocker so far is parsing the eth_getProof responses in the browser

**holgerd77** 15:16
<@!688748669268132001> I guess as a backend our client is realistically out since we won't be able to serve you `mainnet` proofs any time soon.

We can very well provide you with the functionality though to verify these proofs in JavaScript/TypeScript though. We need to make some final design decision how to expose the functionality, I'll directly have a look and give this some write-up on the issue. Then I don't see any major obstacles why we shouldn't be able to release this within the next 2 weeks, eventually you can directly test this on the Kintsugi merge test network (if you want).

**dapplion** 15:39
That sounds great! Since this is a shorterm project we won't have to worry about mainnet size execution layer loads any time soon. As you say this will connect to Kintsugi type networks

**holgerd77** 15:43
<@!688748669268132001> ok, we'll think about if we can also provide our client as a backend, not sure if we can short-term implement the `eth_getProof` RPC endpoint though, haven't looked into the complexity.

And I guess you would need the proof verification anyhow on "your side" (so within Lodestar), is this correct? 🤔 So would need direct exposure to the `verifyProof()` functionality (?).

**dapplion** 15:46
The architecture would be some new app, lib or just site that imports code from `@chainsafe/lodestar-light-client` and from your libraries. Since Lodestar is exclusively concerned with consensus land


### 2021-11-20

**uink45** 10:52
Hi, I am trying to build a C# implementation of a beacon chain light client. I came across the constants `FINALIZED_ROOT_INDEX `and `NEXT_SYNC_COMMITTEE_INDEX`, that are calculated using the `get_generalized_index` function. The value of these constants is pre-computed in Lodestar's implementation of the light client. Am I supposed to reuse these values for my implementation or should I get them from the `get_generalized_index` function?

**jeremyakatsa** 21:22
Hi Mihir. 

What I’ve realized is that most of the verbiage used within Lodestar[Typescript] will correlate heavily within the chosen language you’re using to build.

For example, the `Vector<>` function within Lodestar’s light-client was essentially `SszVector<>` within the Teku[Java] client I’m using to build my Java version of the light-client, so I just imported that function into my light-client build.

Hope this helps.

**jeremyakatsa** 21:26
In fact, Lodestar already had a “semi light-client” built within the Altair fork (that you can all refer to) here:

https://github.com/ChainSafe/lodestar/blob/master/packages/types/src/altair/types.ts

**jeremyakatsa** 21:27
And here:

https://github.com/ChainSafe/lodestar/blob/master/packages/types/src/altair/sszTypes.ts

**uink45** 22:11
Thanks Jeremy, I will look into the links you shared. 🙂


### 2021-11-22

**.vbuterin** 15:49
When you say "no execution", do you mean no verification of the whole chain, or no execution at all? I'm thinking about how `eth_call` would be handled

**.vbuterin** 15:50
The "ideal" way for a light client to do it would be to have an in-browser EVM implementation (those exist and are up to date, right?), and then every time it makes a storage request you would ask the server for the value with a proof

**_jmc_.** 16:58
I guess as long as the `beacon_state`  is correctly serialized its Merkle tree representation will always have the same structure so the generalized indices for those objects should be consistent across the various implementations (i.e.  I think it's ok to use Lodestar's precomputed values, at least for the prototype)


### 2021-11-23

**raulj** 06:09
in Prysm we also recently added merkle tree representation for the beacon state and yes indeed, the generalized indices match lodestar's precomputed values

**raulj** 06:10
55 for next sync committee

**dapplion** 07:53
No execution at all, just retrieving data

**dapplion** 07:56
That's the end goal of course


### 2021-11-24

**.vbuterin** 03:20
So how would eth_call work in v1? Still trust infura?

**.vbuterin** 03:20
I guess that makes sense given it's a pretty significant amount of extra work

**dapplion** 09:51
I'm focusing on tackling consensus and its networking first before going into full execution. Showing balances is a sample usage to experiment on

**.vbuterin** 11:26
Got it

**.vbuterin** 11:27
makes sense!


### 2021-12-03

**uink45** 06:44
Hi, I have been trying to query the beacon chain using by sending API requests. I would like some clarification on what `{state_id}` means and what type of parameter is required. So far, I have tried passing in a slot value, however, it returns `ENOTFOUND`.

**jgm** 08:57
It is defined in each API call, for example https://ethereum.github.io/beacon-APIs/#/Beacon/getStateRoot

If your state ID is correct then it's possible that the node does not have the required information, hence the not found response.  Do you have the query you are attempting?

**uink45** 09:03
Yes, I inputted `0x316ac079b5d5a20be940f6a94736a221c163f09c5431ef5bd8bc2444bdb34396` in the `state_id` field, which is the state root taken from block header at slot 2,641,376. I have a feeling I am inputting this root in the wrong format.

**uink45** 09:08
Here is the endpoint I am trying to query: `/eth/v1/beacon/states/{state_id}/root`

**jgm** 09:40
`/eth/v1/beacon/states/0x316ac079b5d5a20be940f6a94736a221c163f09c5431ef5bd8bc2444bdb34396/root` returns a root for me from lighthouse and prysm.  It returns a not found on teku, unless the beacon node is in archive mode.

**uink45** 09:57
Right, I will try this on the Lighthouse client, thanks for this!


### 2021-12-05

**uink45** 08:23
What type of networking is required for the beacon chain light clients? I have finished implementing the Altair minimal spec in C# and would like to test the functionalities using real data from the beacon chain.

**uink45** 08:26
I have looked at the source code of Lodestar's light client demo and realized it uses a mock-server. Do I have to build something similar to this?


### 2021-12-06

**jeremyakatsa** 01:38
Hi Mihir. The best place to ask this would be within the C# team’s Discord at https://nethermind.io

**jeremyakatsa** 01:40
Hi All! So I created a topic about a project I’ve been thinking about now for quite some time… Open to any more ideas/collaborations/thoughts/etc https://ethresear.ch/t/light-client-custom-token-creation-proposal/11433

**_jmc_.** 09:28
Looking back at your previous messages it seems you are running a lighthouse client, so you can use that as the source of the `beacon_state`. As I understand it, lodestar modified their beacon nodes to store updates in a db which is then queried by light clients, whereas to achieve the same using a standard beacon node you will have to implement an intermediate 'light server' that grabs the `beacon_state` via http request to a beacon node, processes it to generate updates and then serve those updates to your light client.

**uink45** 09:32
Right, although, I do not have the right hardware to run a lighthouse client, is there a way to use DiscV5 to search for beacon nodes in the network and then request state from them? Also, is there any documentation (specification) for implementing the ‘light server’?

**_jmc_.** 09:39
Afaik if you can find an ip address for a beacon node you can make the request, but not sure specifics atm. Regarding the light server, it is basically what is in the consensus_specs up to and including building the `LightClientUpdate` object, which you would then serve over http or rpc to your light client, which then implements the parts of the spec relating to processing those updates and populating the `LightClientStore`.

**_jmc_.** 09:44
You can take a look at how I'm going about the light server side of things here, with the caveats that it is very WIP and the merkleization of the state object and proofs in the update object are dummies for now while we build out the necessary functionality in a separate repo. https://github.com/jmcook1186/beacon-light-client

**uink45** 09:46
Interesting, thanks so much! In regards to using the IP address, I think the specifics may be hidden somewhere in the GitHub networking repositories.

**jeremyakatsa** 14:30
<@624875260373762069> I second <@840137734768689163> ‘s statement. You can use his approach or you can directly build the light-client infrastructure into the forked C# Nethermind repo [and use their server to power your light-client] (and open pull requests as you go). 

Which ever approach works for you. 👍

**uink45** 20:47
Thanks Jeremy, I look forward to implementing this approach. 🙂


### 2021-12-08

**uink45** 09:15
For the `next_sync_committee_branch` and `finality_header`, where can I get the values. More specifically, what API queries do I use to retrieve these from a full client?

**_jmc_.** 21:26
The branches dont come directly from an api endpoint. You have to serialize and merkleize the `beacon_state` object and then grab the hashes in each of the nodes connecting the `sync_committee` to the state root in the merkelized state object. This is to enable a proof that the sync committee signed off the block. The leaf representing the `sync_committee` can be located from its generalized index. The `finality_header` is the block header if the block has been finalized.

**uink45** 21:28
Right, is it correct to use this API to get the beacon_state object? `eth/v1/debug/beacon/states/{state_id}`

**uink45** 21:29
Also by nodes, do you mean validators that participated in the sync committee or beacon nodes?

**ajsutton** 21:32
This is quite an expensive API endpoint to hit - it generates something like 50-100Mb of JSON data.  You can specify `Accept: application/octet-stream` to get the data as SSZ which is significantly cheaper for the beacon node (and smaller), but it's still a pretty big sledge hammer.  For an initial implementation it's probably fine but for production we should add an endpoint to get specifically the data required if there isn't already one.

**_jmc_.** 21:53
No, I meant nodes in the merkle tree representation of the `beacon_state`.

**uink45** 21:57
Oh right, makes sense, nodes as in the data structure merkle tree!


### 2021-12-14

**jinfwhuang** 01:06
I implemented a beacon-chain light-client on the prysm codebase. It is still in POC stage.

I implemented the most recent sync-protocol, as described in this post (https://notes.ethereum.org/@vbuterin/extended_light_client_protocol) and described in this consensus-spec pr: https://github.com/ethereum/consensus-specs/pull/2746.

The code is still in POC stage. But both the server and light-client should be fully functioning. Those who are interested on how the light client works could play around with it to better understand where the spec stands today and what is needed for the next steps.

Code is here: https://github.com/jinfwhuang/prysm/pull/5

In short the sync-protocol is 90% there. The most obvious next step is to discuss and define a networking layer.


### 2021-12-15

**.vbuterin** 21:09
Amazing!!

**.vbuterin** 21:09
Btw one thing we should discuss at some point is, exactly how much of this should be standardized

**.vbuterin** 21:10
There are going to be different clients that take different tradeoffs

**.vbuterin** 21:10
eg. I've advocated the N-server model

**.vbuterin** 21:11
Because it gives serious improvements over the status quo of "just trusting infura" but it's still simple enough that people are going to be willing to adopt it

**.vbuterin** 21:11
We don't want to see amazing pure solutions that nobody actually uses because figuring the p2p out is too complicated or whatever

**.vbuterin** 21:11
But then if you *do* have a node....

**.vbuterin** 21:14
Another benefit of the N-server model is that if you lean on the 1-of-N honesty assumption harder, you get a "poor man's TheGraph"

**.vbuterin** 21:15
Basically a way to answer web3 log queries ("give me all logs between block X and block Y that satisfy topic T")

**.vbuterin** 21:15
Ask N servers, get the responses, verify their merkle proofs, union them, and stop trusting any server that misses a log in their response


### 2021-12-16

**jinfwhuang** 01:30
There a few things to unpack here.

1. N server approach is definitely a viable one. The security model of 1-of-N should be sufficient for light client purposes.
2. N server approach requires some planning too and detailed specification. For example, are the N servers discovered through a p2p mechanism, or they are found out of band? What are the communication protocol, e.g. json rpc, grpc, or libp2p resp/resp.
3. I think we have 3 basic overall approaches. 
  - Define an out of band networking layer. Light client operator finds server endpoints manually and use those as parameters for the light client. This could still be a N server approach.
  - Define a N server approach networking layer based on libp2p Req/Resp. We somehow convince most client teams to enable serving light-client-updates functionality by default.
  - Use the portal network as the networking layer.
4. These efforts do not have to be mutually exclusive. We need to coordinate its design work, however.

**jinfwhuang** 01:40
There are a lot of work to be done here. I had started writing out the portal network spec. I haven't implemented anything there yet. Surprisingly, the portal network approach is the most concrete right now. Some one could start implementing a fully end-to-end light client POC with https://github.com/ethereum/portal-network-specs/tree/master/beacon-chain + https://github.com/ethereum/consensus-specs/blob/dev/specs/altair/sync-protocol.md. 
I am just starting to gather my thoughts to write down some details on a networking layer based on libp2p req/resp. I will share once I have a preliminary writeup.

After that, I think the most interesting work would be building out both of those POCs. It is very possible that there are multiple light clients. One using a libp2p networking layer, and another using portal network.

On the portal network approach, if someone is building on golang, one only needs to implement the portal network part, the light client part is already done. The portal network component is not trivial.  On the libp2p approach, implementation will likely to be much easier because libp2p exists and portal network is not implemented yet in golang. All of the portal network implementation is in Rust, by the trin team.

**.vbuterin** 13:21
> For example, are the N servers discovered through a p2p mechanism, or they are found out of band? What are the communication protocol, e.g. json rpc, grpc, or libp2p resp/resp.

I was thinking found out of band. The user supplies them through an IP config, much like how the user provides a config to metamask to connect to alternate networks today. Communication method is the same as the communication method that clients use to talk to eg. Infura today

**.vbuterin** 13:22
3. I think we have 3 basic overall approaches. 
  - Define an out of band networking layer. Light client operator finds server endpoints manually and use those as parameters for the light client. This could still be a N server approach.
  - Define a N server approach networking layer based on libp2p Req/Resp. We somehow convince most client teams to enable serving light-client-updates functionality by default.
  - Use the portal network as the networking layer.

**.vbuterin** 13:22
Do we *need* the middle approach?

**.vbuterin** 13:22
Why not just have two, N-server out-of-band and portal-based?


### 2021-12-17

**jinfwhuang** 01:34
I would not disagree with the 2 approaches framework, neither. Based on what I gathered through various discussions, the middle approach has had the most mindshare.

**jinfwhuang** 01:35
A lot of folks automatically assume that there will be a libp2p based networking layer for the light client.

**jinfwhuang** 01:38
If we could make portal network to function as designed, that would be the best case scenario. Approach 1 of explicitly setting an RPC endpoint is by far the easiest to implement.

**.vbuterin** 08:42
hmm

**.vbuterin** 08:44
For the p2p approach, the main challenge is nailing down exactly what messages get passed around the network

**.vbuterin** 08:45
Whereas in the N-server approach, it's a much simpler "client asks for what they need, all servers respond" situation

**.vbuterin** 08:46
So one question for the p2p approach is, do we start immediately standardizing it as part of the portal network, or does it live as a separate network first and then we figure out how to incorporate it into portal later? Is that the choice there?


### 2021-12-22

**jinfwhuang** 01:23
Why p2p approach has a higher requirement for the "messages" specification? The message types for both N-server approach or p2p approach should use similar message formats. Furthermore, the message formats are more or less implied based on the sync-protocol specs. The sync protocol defines what are the necessary input data already.


### 2021-12-30

**jinfwhuang** 20:57
I created this simple PR to get the conversation going about a p2p approach. As mentioned previously in this thread, we could very well dismiss this approach after some discussions. Instead, we focus on building a p2p approach based on portal network, and also a N-server approach. Regardless, it will be a very useful exercise to think through the input data for the light client. 

https://github.com/ethereum/consensus-specs/pull/2786


### 2022-01-07

**uink45** 01:16
Hi, I have implemented the beacon chain light client in C# that is ready for use. It uses a modified version of the Lodestar beacon chain client for the server part. The light client is still in the early phase as there are a number of improvements need to be made to its codebase. This includes being able to remain synced with the beacon chain when the sync committee changes. Here is the repository link: https://github.com/uink45/Beacon-Chain-Light-Client-Prototype


### 2022-01-08

**.vbuterin** 13:26
Amazing, great work to both of you!


### 2022-01-29

**etan_status** 20:09
I have a proposal for a libp2p based light client sync protocol lined up here (only most recent commit of it):
– https://github.com/ethereum/consensus-specs/pull/2802

Nimbus based server implementation here:
– https://github.com/status-im/nimbus-eth2/pull/3341

And also some smaller changes to the light client sync specs (not related to libp2p):
– https://github.com/ethereum/consensus-specs/pulls?q=is%3Apr+sort%3Aupdated-desc+author%3Aetan-status+is%3Aopen


### 2022-02-02

**Deleted User** 07:56
<@&595685821026271242>


### 2022-02-10

**ralexstokes** 18:41
hello everyone! 

i'm organizing a light client summit at devconnect along w/ some help from Phil from Lodestar and <@!363800010518822915> 

more details forthcoming but i can go ahead and share a link to a TG channel (where we will definitely post details) here: https://t.me/+CKEUoAGNyB04NTNh

join if you want to follow along!


### 2022-02-17

**frozenfire.eth** 23:14
Is anyone aware of any work to build a light client that can live within a browser context (e.g. as a browser extension or web worker)?


### 2022-02-18

**frozenfire.eth** 02:15
Cool. I'll give it a look. Thank you. 🙂

I also noticed https://github.com/ethereumjs/ethereumjs-monorepo/blob/master/packages/client/examples/light-browser-sync.md


### 2022-03-05

**.vbuterin** 22:19
Anyone here from this team btw?


### 2022-03-06

**sky.cactus** 05:42
`<@&595681771690000403>` if you want to mention them.

**sky.cactus** 05:42
Hmm, that didn't render how I intended... `@ chainsafe` (no space)

**randomishwalk** 13:53
Status is an awesome project 🔥

**randomishwalk** 14:26
Surprised tbh there's been no mention of light clients in the Brave community esp given their recent browser wallet release. Started a new thread in the Brave community forum: https://community.brave.com/t/brave-browser-light-client-support/349722?u=randomishwalk


### 2022-03-09

**philngo** 20:22
We are here! cc: <@!688748669268132001> <@!534934855113506836> <@!792822129019584562> <@!575994543527297055> <@!334521643613552653>

**philngo** 20:23
Light client summit hosted by the EF at devconnect on Apr 20 just released. Please fill this out if you are interested in participating: https://forms.gle/fZaB8AKKR3NHzvcM7


### 2022-03-10

**g11tech** 04:44
we have a wip in this direction! 🙂  https://github.com/ChainSafe/eth2-light-client-demo/pull/28

**sky.cactus** 05:18
<@552133098075193354> We should verify these are in fact all chainsafe people and get the role added to them.

**timbeiko** 14:00
done!

**philngo** 14:00
Thanks <@!552133098075193354> ! 🙏

**ralexstokes** 20:42
and to go along w/ the form -- we have a basic landing page up

http://lightclients.xyz/light-client-summit-0

if you are interested in participating that day at devconnect, please register via the google form <@!578356786889752586> posted above


### 2022-03-22

**dapplion** 06:35
<@!273808422753796097> describes in this post (https://vitalik.ca/general/2021/05/23/scaling.html) a potential attack to the protocol (PoW) where:

- Majority of miners + exchanges + explorers collude
- Mint a large amount of tokens to an address control by the cartel
- Disperse the tokens to the broad DeFi ecosystem

A successful attack means having the minted value included in the "main" chain in an irrevesible way. Where "main" is the chain with most economic value and legitimacy after settling the fork war(s)

Given that the critical infrastructure is on the malicious fork, the broader community must rally publicly to either (1) force rogue infrastructure providers to switch back, or (2) setup new infrastructure following the right chain. I fail to see how having a large quantity of non-miner user facing nodes help achieve this two objectives.

Would love some feedback to clarify the leverage that independent node runners add to fight this attack vs the default social pressure available to all participants

**dapplion** 06:54
To clarify: I'm comparing the capacity to resolve such attack in this two network situations

A) Community runs a very small amount of non-mining nodes, but enough to audit the chain and detect the invalid block immediately
B) Community runs the vast majority of non-mining nodes in the network, i.e. > 90% the rest is run by rogue infrastructure providers

**sky.cactus** 08:12
Many users only use large infrastructure providers because they can't run their own nodes.  If running a node was free (hypothetical extreme to illustrate the paint), there would be no infrastructure providers, only users.

**sky.cactus** 08:13
Infura has decision making power because users delegate their decision making to them.  They do this because they can't run their own nodes.

**dapplion** 09:38
By users you mean applications and wallets?

**sky.cactus** 09:49
No, regular people who are actually using crypto-currency for things.  i.e., end-users

**sky.cactus** 09:50
IMO, they are the only ones who really matter, people who utilize the financial system we are building to do financial things.

**sky.cactus** 09:50
Other builders aren't the target demographic, legacy institutions aren't the target demographic, VCs are not the target demographic.

**dapplion** 09:59
Agree but I did on overview research on how the most popular dapps consume blockchain data and most of them use custom rpc hosted internally. This include not limited to: Lido, Uniswap, Compound, Axie Infinity, Decentraland, Aave, Lyra, Frax finance, Nexus Mutual, OpenSea, LooksRare, ZapperFi.

**dapplion** 10:00
For some of them (like Uniswap for user balances) they connect to the injected web3 instance in the browser. Then you can add a custom RPC to your wallet provider and direct that to your own user ran node. But if the dapp's RPC is an internal URL, you can't use your own infra

**dapplion** 10:02
I 100% agree with you, I'm just reporting on the current situation. Would love to see a reversal in this trend easing self hosting requirements 👍

**sky.cactus** 10:07
Yes, I have complained to many dapps about the inability for users to provide their own JSON-RPC endpoint.


### 2022-03-23

**dapplion** 06:50
Hey <@!881905303011086387> about https://github.com/ethereum/consensus-specs/pull/2802 and our initial proposal for the lightclient REST API

There are two different security profiles for the data queried by a light-client

- **Consensus**: TTD headers (PoW) or sync-committee signed headers (PoS). An observer is not able to differentiate between a valid fork with a drop in participation and a malicious fork / genuine censorship / manipulation. Here it requires a honest majority assumption be it 2/3, 1/2, etc. Given this requirement it's important to fetch this data from a decentralized network which can give you this assurance.

- **Data w/ proofs**: Once ensuring consensus on a block hash, query any data that can be proved from it. This includes bootstrap LightClientStore, proofs in the consensus state, and proofs in the execution state. Here it just requires a 1 of many honest assumption. You can be censored but you can not consume invalid data. You can connect to many data providers and suffice for one to share your view of the chain and don't censor you.

I believe then we should separate concerns and push to boostrap a network that satisfies exclusively the consensus part. Portal network can decentralize the latter eventually


### 2022-03-26

**potuz** 15:43
I think this is fundamentally wrong unless "free" here means it requires no resources, a 10 year old can click on a Windows icon and it will sync immediately and start working flawlessly and if the user makes a mistake there will be a million barriers the software puts to prevent this (sending to a wrong address, network, paying too much gas, etc). I venture to say this will **never** happen and users will always be centralized no matter what the protocol does

**sky.cactus** 15:44
That is why I mentioned that "free" was a hypothetical extreme to illustrate the point.

**sky.cactus** 15:44
The closer we get to that hypothetical free, the better.  Just because it isn't achievable in the purest sense doesn't mean there isn't value in striving for it.

**potuz** 15:45
That I agree, but the centralization aspect I think is something we'll have to live with forever

**sky.cactus** 16:49
To some extent, yes.  However, I think we can make huge gains with in-browser light clients.

**sky.cactus** 16:50
If most dapps can operate without a centrally run node that is a huge win IMO.


### 2022-03-28

**dapplion** 05:26
<@!539495253418180618> I was wondering why it was ultimately decided not to add slashing for sync committee double voting. The nothing at stake problem applies for sync committee making their security weaker. Vitalik's ideas for tracking participation and detecting low participation as a indication of a minority fork does not apply if sync committee members just sign all forks

**dapplion** 05:35
Complexity doesn't seem to hard just copy paste the ProposerSlashing infrastructure. It's also a cheap condition to check in the slashing db. Besides faulty operators signing two heads as a sync committee member is a serious attack that justifies slashing. The problem tho is that attackers would remain in the sync committee until the next shuffling but still having a deterrence is better than none

**etan_status** 06:37
Yes, if a supermajority of a sync committee goes rogue, it can direct light clients to arbitrary chains. For the "drop in participation", it is important to try and obtain better data. On Nimbus we try obtaining better data for a while, and only accept data without supermajority participation if we receive a lot of copies of it over a longer time period. 
https://github.com/status-im/nimbus-eth2/blob/unstable/beacon_chain/gossip_processing/light_client_processor.nim#L187-L217

Slashing does not solve the issue for historic data. Even slashed sync committee members may sign arbitrary messages, the light client cannot verify that the signers are not slashed. However, at least future data could be protected by introducing slashing conditions for validators signing invalid finalized headers.

**ralexstokes** 14:52
yeah, ultimately it is a feature set to complexity ratio argument

the security of the sync committee construction comes down to the strength of the shuffling and the frequency of rotation of the shuffling

as long as a majority of the sync committee is honest then you can follow the head of the chain

note: you would need corruption of the wider validator set to produce two conflicting finalizing updates

**ralexstokes** 14:53
so even if a sync committee went rogue, they couldn't convince you that something was incorrectly finalized (w/o bigger problems on our hands)

**ralexstokes** 14:54
the current sync committee spec is definitely optimized for the finality case and i do think there is room to consider more sophisticated alternatives when designing light clients that can safely follow the head

**ralexstokes** 14:54
what <@!881905303011086387> is describing with a more heuristic approach sounds pretty interesting

**ralexstokes** 14:55
fleshing out the unfinalized following algorithm could be a great topic for the light client summit btw

**ralexstokes** 14:56
there could be interesting overlap with <@!555483069038198827> 's  work on defining a "safe head" algo

**.vbuterin** 15:48
Yeah, it's features vs complexity

**.vbuterin** 15:49
Remember that this slashing would be an aggregate signature intersection slashing


### 2022-04-04

**shresth** 14:25
I am trying to better understand the sync protocol from Altair upgrade:
1. I don't completely get the requirement of FinalisedHeader in the light client update container. I am not clear that if the Sync Committee signs the tip of the chain or the last Finalised Header? How can there be a case where the Finalised Header is not defined and the Attested Header is the Finalised Header? 
2. I don't see the spec changes for blockProposer on how the Sync Committee signatures are handled. Eg.  Does blockProposer only consider the attestation that he would agree as the last block?  Also what other checks does the blockProposer makes
3. I don't see the spec changes in the attestation rules. Eg. given that I am in the Sync Committee which header do I sign, etc

**dapplion** 15:22
Can you just craft a fake state that points to a random finalized checkpoint of your interest and get that signed by rogue sync committee participants?

**ralexstokes** 16:05
https://twitter.com/kobigurk/status/1510975607194140674?s=20&t=KSKc7ugO7imu6qqj3L7uMw

**ralexstokes** 16:26
> 1. I don't completely get the requirement of FinalisedHeader in the light client update container. I am not clear that if the Sync Committee signs the tip of the chain or the last Finalised Header? How can there be a case where the Finalised Header is not defined and the Attested Header is the Finalised Header? 
the sync committee signature in a block is always signing over the previous block root

separately, a light client can request an update and if the provider wants to provide finality information they can w/ the finalized header, but it is optional

> 2. I don't see the spec changes for blockProposer on how the Sync Committee signatures are handled. Eg.  Does blockProposer only consider the attestation that he would agree as the last block?  Also what other checks does the blockProposer makes
the details are here: https://github.com/ethereum/consensus-specs/blob/dev/specs/altair/validator.md
in short, the producer aggregates sync committee signatures that match their view of the chain and includes them in their block

> 3. I don't see the spec changes in the attestation rules. Eg. given that I am in the Sync Committee which header do I sign, etc
the sync committee responsibility is bit distinct from the attestation responsibility, as part of the sync committee you sign over the previous block root as validated here: https://github.com/ethereum/consensus-specs/blob/dev/specs/altair/beacon-chain.md#sync-aggregate-processing

**ralexstokes** 16:33
<@!563394111214714881>

**ralexstokes** 16:34
yes, i was thinking about this and what i said above was wrong or at least a bit misleading

you'd need broader knowledge of the chain activity than what you'd get from the current light client design which has a honest majority requirement on the sync committee

**dapplion** 16:45
I'm very impressed to be based in Barcelona and miss all the Barcelona events

**dapplion** 16:53
> In Celo's proof-of-stake protocol, a new validator set is elected once every 24 hours.
> 
> Plumo SNARK proofs roll up 143 such transitions, covering around 4.5 months of elections into a single proof, with the initial validator set and final validator set as outputs.

This is really cool

**ralexstokes** 16:54
yeah the only downside imo is that you need some exotic curves to make the snarks manageable

**ralexstokes** 16:54
and they are different from the one we use

**ralexstokes** 16:54
but as snark tech matures, hopefully we can develop something like this for beacon chain light clients


### 2022-04-05

**etan_status** 14:18
Re 1, some reasons to not send the finalized header are extended non-finality periods where the `finalized_header` could be very old, in which case you want to leave it out to allow updating `next_sync_committee` (which is based on `finalized_header` if present). The protocol must still work even in those situations. Also, you may have clients using checkpoint sync that simply don't have access to a finalized header for historic data.

**shresth** 14:20
I don't get the point that how does the sync committee sign the finalized header? They can only sign the block from the last slot

**shresth** 14:21
There is a mention of the case where finalized_header is not defined which implies that the attested_header is finalised header

**shresth** 14:21
I don't see how that can happen

**etan_status** 14:23
Exactly. Having a specific validator be part of the sync committee is a very rare occurrence, and due to the light client not being able to verify the current slashing status of signers, adding a new kind of slashing condition would not protect historic data where a rogue validator was already selected in the past. They can keep making signatures for those periods even when they have been slashed. So, the slashing would not primarily help the light client or network security in general; it is weaker than the existing attestation and proposer violations.

**etan_status** 14:27
`finalized_header` in `LightClientStore` is not the same concept as the regular `finalized_header`. 
It just means that the light client will not revert to data preceding it, i.e. that it now trusts the `next_sync_committee` and will no longer switch to a different one for that period.

The finalized header is not signed, it is included as a merkle proof.
`BeaconState` contains a field called `finalized_checkpoint` and that one has a `root` and `epoch`. The `root` is referring to the `finalized_header` that is included with the `LightClientUpdate`. The signature is always for `attested_header`.

**etan_status** 14:29
Like, you hash the `finalized_header` to determine its block `root`, and then verify that this `root` is inside the `finalized_checkpoint.root` field of `attested_header` using `finality_proof`.

**shresth** 14:37
I am checking the annoted doc by vitalik https://github.com/ethereum/annotated-spec/blob/master/altair/sync-protocol.md
It says `finality_header: if nonempty, the header whose signature is being verified (if empty, the signature of the header itself is being verified)` 
This phrase confuses me. As per my understanding the sync committee always signs `header` which is the last block and they can always include the last `finality_header`. They will never sign the `finality_header` itself

**etan_status** 14:40
The annotated spec is not up-to-date w.r.t. the latest spec additions. The fields have been renamed and the logic has become easier:
https://github.com/ethereum/consensus-specs/blob/v1.1.10/specs/altair/sync-protocol.md

**etan_status** 14:41
In the old version, `finality_header` was indeed the one being signed (but this was not the finalized_header actually, but instead the attested header that contains the `header` as its `finality_proof` – so `header` would now be the `finalized_header`, and `finality_header` would be named `attested_header` now ). It was a confusing naming. If there was no `finality_header`, the one being signed was `header` itself.

In the new version, `attested_header` is the always the one being signed, and `finalized_header` is the finalized_header, if supplied.

**etan_status** 14:45
Non-finalized `LightClientUpdate`:
– Old spec: `header` / New spec: `attested_header` – `next_sync_committee` is rooted in this blockheader

Finalized `LightClientUpdate`:
– Old spec: `finality_header` / New spec: `attested_header`
– Old spec: `header` / New spec: `finalized_header` – `next_sync_committee` is rooted in this blockheader

**shresth** 14:51
<@!881905303011086387> thanks for the clarification! This really made things better for me. Can you explain what is the `finalized_header` in the new spec? I was assuming it is the last `finalised_header` in the beacon chain as per the Casper FFG?

**etan_status** 14:58
As part of `LightClientUpdate`, it is the same as in Casper FFG (as in, it IS the same one referred to in the block's post-`BeaconState`'s `finalized_checkpoint.root`)
As part of `LightClientStore`, it just means that the light client considers it finalized and will not revert before it.

There are a couple conditions where the `LightClientStore`'s `finalized_header` may be updated irregularly:
– In period of extended non-finality spanning more than a sync committee period (~1 day), verifying the update would not be possible with just the `next_sync_committee`. An even later sync committee would be required to verify.
– When sync committee participation is low, there is not sufficient support to deem a `LightClientUpdate` safe.

In both of these situations, the light client is still expected to proceed / it must not become randomly stuck. The `best_update` may be applied as the next `finalized_header`, even when the light client could not determine safely that it was a finalized.

Both of the conditions are edge cases, so in normal operation, `finalized_header` is the same as for a full node.
In edge case, the `LightClientStore`'s `finalized_header` is a best-effort approximation of it.

**shresth** 15:04
<@!881905303011086387> I will re read the specs with those points in mind. Just confirming: in `LightClientUpdate` the `Finalized_Header` is always present as the last finalised block is always defined?

**etan_status** 15:10
– If `LightClientUpdate` includes a non-zero `finalized_header`, it always corresponds to the `finaliezd_checkpoint.root` at the time of `attested_header`'s post-state.
– It may still be omitted for two reasons:
   – The `finalized_header` is very old. In this case, including it would require knowledge of a far future `next_sync_committee` which the light client cannot access, to validate the `attested_header`. In this case it makes sense to omit the `finalized_header` as a server so the light client can at least follow along with `next_sync_committee` (which is rooted in `attested_header` if no `finalized_header` is included).
   – The server does not have access to the `finalized_header` or its `finality_proof` for some reason. Examples:
      –  `finalized_header` could be missing because the server is not in sync (checkpoint sync, doing backfill)
      – `finality_proof` could be unavailable because it may require rewinding to old state to compute the proof, which is a costly operation that server may not be willing to do.

**etan_status** 15:15
Updates without `finalized_header` are still useful, as a fallback for a delayed update using the `best_update` mechanism, and to update the `optimistic_header` in `LightClientStore`.

**shresth** 22:23
Hey guys! I think I found a vulnerability in the sync protocol. 

Let's suppose I have one participation in the sync committee and I control which network packets arrive at the light client. I wait for one slot update which has a 2/3 majority and is a finality update. Once the light client has accepted this (best_valid_update is none). Now I make sure no more network packets are being sent to the light client. I sign a false slot as I am in the current sync committee. I send this update to the light client (my update is the best_valid_update). After 24 hrs the light client will simply force update and consider my false update as the reality! Hacked?


### 2022-04-06

**etan_status** 09:48
You can also just "exploit" this anytime the light client is more than a sync committee period behind.
In reality, the light client should employ some protections against this, like retrying to get better updates for a bit. 
If it only receives a single update with low participation, probably best to stash it away.
The spec does not define those exact heuristics for now. You can see the one that Nimbus empoys here: 
https://discord.com/channels/595666850260713488/595701319793377299/957891212432531486

**ralexstokes** 15:36
and in the limit we would want various implementations to run different heuristics!

**ralexstokes** 15:38
<@563394111214714881> what you are describing is basically an "eclipse" attack and if you have an insufficient view of the network then there is not much the light client can do to recover

light clients can use various heuristics like <@881905303011086387> suggests to manage the data they get when exposing a view to users, and also i'd say if your light client has poor connectivity then it should surface a warning to user


### 2022-04-07

**shresth** 09:40
Why don't we increase the `MIN_SYNC_COMMITTEE_PARTICIPANTS` to a reasonable number such that this kind of attack requires a larger stake?

**pietjepuk** 11:05
If I understand your reasoning correctly, you rely on:
- an entity having a validator in the sync committee
- said entity being able to eclipse a particular light client

By that logic, increasing `MIN_SYNC_COMMITTEE_PARTICIPANTS` would only make the problem worse no?

**shresth** 18:24
Increasing `MIN_SYNC_COMMITTEE_PARTICIPANTS` would imply you would need more more participants in the sync committee consider an update valid? As per my understanding that should help

**etan_status** 21:31
It is up to the use case and the client implementation to determine what risk profile to apply. 
The standard "safe" mechanism is using 2/3 majority, as well as requires a `finality_proof`. 
This is the behaviour you get if you just never call `process_slot_for_light_client_store`. Anything else is heuristics based.

The only time when you can _realistically_ get stuck following that, is:
– no finality for an entire sync committee period
– low sync committee participation (< 2/3) for an entire sync committee period
If your use case cannot fallback to an alternate syncing mechanism to cover such edge case periods, you need a heuristic to avoid getting stuck.


### 2022-04-08

**pietjepuk** 07:25
Your premise was
> Let's suppose I have one participation in the sync committee and I control which network packets arrive at the light client. I wait for one slot update which has a 2/3 majority and is a finality update.
Unless you want raising  `MIN_SYNC_COMMITTEE_PARTICIPANTS` to lead to fewer 2/3 majority votes, I don't understand how it would help with the attack. All raising it does [0] is make the odds of the malicious validator ending up in the sync committee larger, no?

[0] Assuming an eclipse attack is possible, and the victim client is naïve in just accepting a single-vote update, which are _big_ ifs.


### 2022-04-11

**shresth** 19:12
My attack worked because the light client accepted which had a single vote. If the `MIN_SYNC_COMMITTEE_PARTICIPANTS` was higher that the attacker would need `MIN_SYNC_COMMITTEE_PARTICIPANTS` many number of participants in the sync committee which would need a higher stake

**shresth** 19:12
That makes sense

**shresth** 19:13
Is there a way to quickly fetch all the block header of the beacon chain, I would like to check stats on sync participation

**pietjepuk** 19:14
Ahh, I thought it was a constant that referred to something else, but indeed it is 1. My apologies 🙂

**shresth** 19:19
I think I know a way to elleviate the second case really stuck situation. I propose that a sync update can have multiple blocks. Instead of checking 2/3 participation on a single block of the whole sync committee period. I can check multiple blocks and if the aggregated unique signatures is  > 2/3 then I can accept on the next sync committee which should be common among these blocks. This can help me verify the next sync comittee period

**ralexstokes** 20:55
it sounds like that weakens the security of the quorum by the number of blocks in your batch

**shresth** 20:59
Can you elaborate in which way the security is weakened? To generate such a batch of blocks you would still need 2/3 of sync committee signatures, just that the signing didn't happen at the same time due to low participation/ network conditions

**ralexstokes** 21:00
right but then i make a fork and only have say 1/3 of signatures

**ralexstokes** 21:00
a distinct 1/3 has signed the prefix block

**ralexstokes** 21:01
by the established rule, no acceptance -- by your rule you will accept the fork

**ralexstokes** 21:01
like in the limit, say you only had one signature per block across the entire sync committee

**ralexstokes** 21:02
that tells you *much* less than if you had 2/3 of the committee per block

**shresth** 21:02
I don't get the fork part

**ralexstokes** 21:03
we start from genesis and the validator set builds the canonical chain

**ralexstokes** 21:03
but for whatever reason, the sync committee can only get 1 signature per block on-chain

**ralexstokes** 21:04
if the sync committee is corrupted and starts to sign off on a fork from the canonical chain, then via your algo, you would accept the fork

**ralexstokes** 21:04
you need the high threshold to have a reasonable amount of security

**shresth** 21:04
Sure! I am not agreeing on the current state of the chain. I only agree on the next sync committee. next sync committee is common across these blocks

**shresth** 21:05
But you would have to compromise 2/3 of the sync committee?

**ralexstokes** 21:07
i'm about to hop off discord but you could permute the sync committee shuffling as well to arbitrarily mutate the next sync committee

**ralexstokes** 21:08
it would depend on the distribution of votes right?

**shresth** 21:08
Can you elaborate what you mean by shuffle and mutate ?

**ralexstokes** 21:09
changing the randao enough so that the sync committee shuffling changes

**shresth** 21:09
But thats fixed during an sync comittee period

**ralexstokes** 21:09
then the next sync committees would differ across forks

**ralexstokes** 21:11
right, so then the "next next"

**shresth** 21:13
Let me explain my protocol again. Lets assume I am a light client and I have a finalised slot n. There was a very low participation rate during the current sync committee period and the next sync committee period. Now I would like to verify the next to next sync committee.  A node can give me set of blocks from the next sync committee period and I can check if it has aggregated unique 2/3 signatures pointing to the same next to next sync committee.

**shresth** 21:14
Once I have that I can be certain about the next next sync committee


### 2022-04-12

**etan_status** 10:41
Possible in theory, but in practice you usually see low participation because validators are entirely offline, so you cannot get to the unique 2/3 signatures in that case (unless it's maybe right around 64% or 65% and combining multiple partials gives you 67%, but that's rare).

**etan_status** 10:42
Not via libp2p (there is only API to download full blocks), but beaconcha.in and prater.beaconcha.in have this stats if you click on an epoch, e.g. https://prater.beaconcha.in/epoch/86579 has a "sync participation" column

**shresth** 10:44
That might be indeed true

**shresth** 10:44
I am getting all the blocks, I don't think there is any better options

**etan_status** 10:44
via REST you can get headers

**shresth** 10:45
Yaah I am using REST

**etan_status** 10:45
But yeah, what you need is in the body, that's true xD

**shresth** 10:46
I am using `eth/v2/beacon/blocks/{slot}`

**shresth** 10:47
Once I have some stats I will post them here might be useful for others as well


### 2022-04-14

**shresth** 15:07
Hey guys what are the active light client implementations for Ethereum Proof of Stake?


### 2022-04-20

**etan_status** 13:22
[attachment: libp2p.pdf]


### 2022-04-23

**shresth** 09:12
Is there any public full node or provider which exposes endpoints for fetching light client updates?


### 2022-04-24

**etan_status** 08:39
Once the light client protocols are standardized, you can expect every beacon API provider to make them available (default on / opt-out).
The current REST endpoints are being discussed here: https://github.com/ethereum/beacon-APIs/pull/181

**etan_status** 08:41
A lot of progress towards standardization of consensus light client protocols has been made during Devconnect AMS.
Summaries of technical discussions during the week can be found in the comments at the bottom of https://github.com/ethereum/consensus-specs/pull/2802#issuecomment-1107474871

**shresth** 10:22
<@881905303011086387> thanks for the clarification!


### 2022-05-09

**etan_status** 13:39
I have incorporated the feedback from Devconnect AMS into the libp2p PR, and would appreciate reviews: https://github.com/ethereum/consensus-specs/pull/2802
As the diff is quite big, each of the commits will become its own PR. I'll submit the next one as soon as previous ones are in. 
First PR is here: https://github.com/ethereum/consensus-specs/pull/2805


### 2022-05-23

**etan_status** 13:56
Nimbus (unstable) supports the latest protocols using `_v0` suffix (Kiln / Prater).

Gossipsub:
- `/eth2/00000000/light_client_finality_update_v0/ssz_snappy`
- `/eth2/00000000/light_client_optimistic_update_v0/ssz_snappy`

Req/Resp:
- `/eth2/beacon_chain/req/light_client_bootstrap/0/`
- `/eth2/beacon_chain/req/light_client_updates_by_range/0/`
- `/eth2/beacon_chain/req/light_client_finality_update/0/`
- `/eth2/beacon_chain/req/light_client_optimistic_update/0/`

**etan_status** 13:56
Still needing reviews for LC work, starting @ https://github.com/ethereum/consensus-specs/pull/2805


### 2022-05-24

**etan_status** 13:20
(also enabled on Ropsten)


### 2022-05-26

**dcposch** 01:08
<@881905303011086387> this is very cool.

> Once the light client protocols are standardized, you can expect every beacon API provider to make them available
﻿
Looking forward to this!

I tried to summarize my understanding of the near future of Eth light clients here. https://blog.dcpos.ch/an-exciting-future-for-ethereum-clients

Curious if that looks correct to you.


### 2022-05-27

**etan_status** 06:40
Thanks for the article. It is written with a lot of energy, I like it.
– re (1), support for light clients was already added to the beacon chain in Altair. It is just that no mechanism was specified to actually make the data available in a form useful for light clients. So, technically, light client support is not tied to the merge.
– re (2), the light client cannot "verify that a supermajority of all staked eth has attested the tip of the chain" as it cannot validate the majority of the signatures because light clients do not have access to all the validator keys. How the light client sync works, is that on a ~daily basis 512 validators get elected as members of the "sync committee". They are expected to only sign as part of the sync committee when they have fully locally verified that the block is good, earning a reward for doing this well. This allows the light client (that knows about the sync committee) to delegate the full verification work to the sync committee members – if a high number of sync committee participants claims that the chain tip is valid, the light client will trust it.
– There may be reasons other than censorship that a transaction may not be included. Simple example would be one with a very low fee.
- The sub-20-ms-latency claim seems to be a very specific number but lacks a source


### 2022-05-31

**dcposch** 03:06
interesting, thanks!

- 1. i meant being able to use the new light client protocol to track real Ethereum state post-merge.

- 2. interesting, thanks for the clarification. my understanding is the sync committee is chosen randomly, so unless an attacker controls a majority of all stake they are unlikely to be able to corrupt a sync committee. is that fair?

- sg, i'll add a source. ~20ms is the web2 state-of-the-art from global CDN providers like cloudflare. https://blog.cloudflare.com/cdn-latency-passive-measurement/ my point is less the exact number, more that it's a lot faster than what you get from connecting to a P2P network.

**etan_status** 12:58
@2: Yep, the sync committee is chosen randomly, once per ~day, so an attacker is unlikely to control a supermajority of the sync committee.

The same security properties apply w.r.t. weak subjectivity period, though -- if the sync process is started from outside the weak subjectivity period, there is no protocol guarantee that you will end up at the correct head. You need to seed the sync process with a sufficiently recent trusted beacon block hash, similar to checkpoint sync for full nodes.

**dcposch** 19:39
for sure, needing a recent checkpoint is inherent to PoS, to my understanding. totally reasonable and doesn't add any additional trust assumptions. you already have to trust the client developers + code reviewers (and typically, a lot else besides; the build system, the hosting system for downloading client binaries, etc). you already have to run a recent client version to use the chain safely. each client release can be built with the latest checkpoint.

there's still room for improvement, but this is already much better than the status quo. most Ethereum users today go thru Infura/Alchemy and trust a specific company to answer queries without any verification.

if i'm understanding correctly, once this new API is implemented, i can point a *light client* to Infura/Alchemy and sync eth2. i still get centralized-API-like reliability and performance, but my trust assumptions are minimized to just the open source client development+release process, plus an honest stake majority.


### 2022-06-09

**etan_status** 10:56
Still in need for reviews: https://github.com/ethereum/consensus-specs/pull/2805


### 2022-06-16

**etan_status** 17:08
Submitted PR 2/12 for review: https://github.com/ethereum/consensus-specs/pull/2916


### 2022-06-27

**etan_status** 13:14
Submitted PR 3/12 for review: https://github.com/ethereum/consensus-specs/pull/2924


### 2022-06-29

**etan_status** 11:52
Submitted PR 4/12 for review: https://github.com/ethereum/consensus-specs/pull/2927


### 2022-06-30

**etan_status** 09:58
Submitted PR 5/12 for review: https://github.com/ethereum/consensus-specs/pull/2929


### 2022-07-01

**etan_status** 22:25
Submitted PR 6/12 for review: https://github.com/ethereum/consensus-specs/pull/2932


### 2022-07-02

**shresth** 08:13
Hey <@881905303011086387> 
I see there has been lot of improvement done on the light client front since I last discussed. Are the API to fetch light client update already finalized?  Also I would like to run a RPC over my light client. Do you have rough idea how it would be possible to connect the light client with an execution client?

**etan_status** 14:47
Both libp2p and REST APIs are still being developed.
– libp2p: https://github.com/ethereum/consensus-specs/pull/2802 (about 41% merged, I guess this will be in by August)
– REST: https://github.com/ethereum/beacon-APIs/pull/181
Those APIs focus on providing access to the latest head and finalized beacon block headers.
From there, by downloading and tracking the latest blocks it is possible to drive an EL using newPayload / forkChoiceUpdated.
An API to request proofs for CL data is proposed as part of the beacon APIs (the current proposal uses a non-EF defined merkle proof format though)
An API to request end-to-end proofs for EL data is still being worked on (validating RPC proxy that only returns validated data).

Note that due to the nature of the light client sync protocol, there is a delay of at least 1 slot (12 seconds) as the sync committee signatures in a block attest to the previous block. The delay can be cut short by some seconds by listening to sync committee message gossip as well, but that also requires processing more traffic.

**etan_status** 14:48
Also keep in mind, that the "run RPC over my light client" will require the merge to have occurred. Otherwise, the CL does not have an up-to-date link to the EL that can be validated through merkle proof.


### 2022-07-03

**shresth** 15:11
Thanks <@881905303011086387> for the description. This is very helpful. Where can I look for the discussion on "API to request end-to-end proofs for EL data" and  "API to request proofs for CL data"?

**etan_status** 15:57
The API to request proofs for CL data is part of https://github.com/ethereum/beacon-APIs/pull/181 (see `proof.yaml`). The current Lodestar implementation returns a `persistent-merkle-tree` format (https://github.com/ChainSafe/ssz/tree/master/packages/persistent-merkle-tree). Nimbus does not support the proofs endpoint at this time.

API to request end-to-end proofs for EL data is not specced out yet, but functionality can be emulated by using the existing `eth_getProof` EL API, and combining it with a proof for `signedBeaconBlock.message.body.execution_payload.state_root` rooted in the latest CL block, and then combining that with a matching `LightClientOptimisticUpdate` (and potentially a `parent_root` chain proof) to infer trust for the CL block. I'll be working on an API that short-circuits this mechanism after the current light client work is adopted.

**shresth** 16:56
Wow that clears most of my doubts. This should make my job much easier. Thanks

**shresth** 17:01
I am working on building a PoC RPC over a light/superlight client

**shresth** 17:05
Btw recently completed my thesis on Superlight client for PoS Ethereum using interactive bisection games. I did some benchmarks on the time to sync and data downloaded of light client vs superlight client and results look promising. <@881905303011086387> your previous replies to my questions regarding sync protocol has been immensely helpful!! You can check out the work here
Benchmarks and PoC: https://github.com/shresthagrawal/eth-pos-superlight-client
Paper: https://github.com/shresthagrawal/eth-pos-superlight-client/blob/master/paper/thesis-signed.pdf


### 2022-07-04

**markdustin2337** 18:48
Hi


### 2022-07-11

**etan_status** 01:30
Thanks for sharing, interesting work. Would you mind elaborating how the measurements of light client sync times / downloaded data were performed? 
1 `LightClientUpdate` is about 25K of static data (SSZ snappy); up through 128 of them can be fetched per request. To verify, 1 aggregated BLS verify is needed per update.
Also, how do you guarantee being connected to an honest prover?


### 2022-07-12

**etan_status** 05:44
Submitted PR 7/12 for review: https://github.com/ethereum/consensus-specs/pull/2935

**shresth** 05:48
1. Hey <@881905303011086387> currently all the benchmarks were done where each light client update was downloaded individually. But you have a valid point and this has also been raised by some other people. I will update my implementation and benchmarks to allow for light client to download the update in batches. Can you elaborate how did you come up with 128 number? 
2. We make a non eclipsing assumption that is 1 out of n nodes that the client connects to is honest. This assumption is also required for light client or even full node to sync successfully. This is a standard assumption in a lot of the literature

**etan_status** 05:53
– The 128 is just what's currently specified in https://github.com/ethereum/consensus-specs/pull/2802 -- in practice that's more than enough, given that any sync should start within the weak subjectivity period to ensure ending up at the correct head
– Yeah, 1 will be honest, but the question is how many you should connect to before considering one honest. With the base light client protocol, the peer discovery order doesn't matter / as soon as any update is obtained with enough participation, it is applied, e.g., it is normally sufficient to just find 1 peer as the response does not need to be crosschecked against others.

**shresth** 05:58
- Thanks I will check this
- For super-light implementation also the order doesn't matter. The honest prover will always win the bisection game in the end. Afaik most of the existing literature use 8 or 12 as the number of nodes which you need to connect to consider 1 honest.


### 2022-07-14

**etan_status** 08:01
Submitted PR 8/12 for review: https://github.com/ethereum/consensus-specs/pull/2938


### 2022-07-18

**nimrodyo** 10:41
What's the reason for not running a full client on a mobile device after The Merge?

**shresth** 10:42
Wym by full client?

**nimrodyo** 10:43
I mean like a full node

**shresth** 10:43
Running a full execution + consensus client would require the similar amount of storage and network bandwidth similar to that of current full node. This is not possible to run on a mobile devide

**nimrodyo** 10:44
because of battery life and computation?

**tersec** 10:46
mainnet execution clients require hundreds of GBs of storage. The RAM might be there, though they typically want 16GB of RAM and mobile platforms such as Android and iOS are loathe to allow individual processes to use that. etc

**nimrodyo** 10:46
I assumed that after the merge, and after shards will be introduced, a full node will require less computation power

**tersec** 10:47
Whatever the future situation, the immediate post-merge situation won't have sharding (there are other EIPs addressing what sharding is/was supposed to)

**nimrodyo** 10:48
Have anyone from the FE ever addressed the potential of having full nodes executed on mobile phones? assuming the technical limitations you mentioned would be resolved?

**nimrodyo** 10:48
yes I know.

**tersec** 10:50
I don't know, it's a good question to ask them

**nimrodyo** 10:52
What channel to use then?

**tersec** 10:54
probably this one

**sky.cactus** 12:16
There are very smart people working on trying to make it so one can run a light client on a mobile device, namely the Portal Network.

**nimrodyo** 13:23
Are these the guys you were mentioning? 🙂
[attachment: unknown.png]

**nimrodyo** 13:24
Just kidding of course, ok thanks. I'll dig deeper to the Portal Network tech. BBS thanks 🙂

**jlokier** 14:21
With the most compact current methods, it is now feasible store the Mainnet execution state database, pruned (recent 90k blocks worth), in a modern mobile phone's storage, even without sharding or the Portal Network DHT. Storing block bodies in Portal reduces the space needed, and that's the simplest part of Portal I think (the block bodies are effectively just simple files without complicated latency requirements or structure). But the battery will be drained if it's trying to keep up with the network. The computations are too intensive to run all day, and the constant radio communications will also drain the battery.

**jlokier** 15:14
Above was a reply to your question, forgot to link it as a reply 🙂

**nimrodyo** 19:59
I understand, although it is possible, IMHO, that future layers will be able to execute on mobile devices and support the “Decentralized Internet”. Something like what Handshake is doing


### 2022-07-20

**etan_status** 11:35
Submitted PR 9/12 for review (libp2p interface): https://github.com/ethereum/consensus-specs/pull/2944


### 2022-07-21

**etan_status** 14:08
Submitted PR 10/12 for review: https://github.com/ethereum/consensus-specs/pull/2947

**echo_alice** 16:09
This is the second time where I fixed a bug in my light client code, then see you made a PR to the spec that would have fixed it!  Your PRs are great dood

**etan_status** 16:13
There are some test vectors that you can use to cross-check your implementation vs the spec reference. 
From `consensus-specs` repo root, use this command to generate vectors: `rm -rf ../consensus-spec-tests && make gen_light_client`.
Format of the emitted files is described here: https://github.com/ethereum/consensus-specs/tree/dev/tests/generators/light_client


### 2022-07-22

**etan_status** 14:02
Submitted PR 11/12 for review: https://github.com/ethereum/consensus-specs/pull/2951

**etan_status** 16:05
Submitted PR 12/12 for review: https://github.com/ethereum/consensus-specs/pull/2802


### 2022-07-25

**shresth** 14:40
<@881905303011086387> are the sync updates transferred as JSON objects between the fullnode and lightclient? or there is some serialisation for efficiency ?

**etan_status** 14:43
Over libp2p? It's just compressed snappy SSZ frames. Over REST? That's not standardized yet but the proof of concepts use JSON for now. SSZ would be good as an additional choice but is tricky as the response may contain multiple objects from different forks

**shresth** 14:44
can you elaborate what you mean by "is tricky as the response may contain multiple objects from different forks"

**etan_status** 14:45
https://github.com/ethereum/beacon-APIs/pull/181#issuecomment-1172910910

**etan_status** 14:45
https://github.com/ethereum/beacon-APIs/issues/167 (but this doesn't help for array responses and event streams)

**etan_status** 14:49
There are multiple ways to do it, still debating on what's best.

– HTTP chunk extensions, to annotate each chunk with the correct fork. Downside: HTTP libraries don't really support that, and it's not intended for such metadata.
– Multiple HTTP headers to describe the fork, one for each chunk. Downside: Needs to write all headers before the first body, may waste server memory to build such a response.
– Simply concatenating the individual response items. Downside: Need to lock `attested_header.slot` to be the first item forever, and is not generally applicable, e.g., states use a different offset for slot / current_fork.
– Interleaving the individual response items with forkDigest / length. Downside: Can no longer just process the HTTP response as a `LightClientUpdate` due to the leading extra data
– ...

**shresth** 14:52
I still don't understand why elements could from different forks if its SSZ serialised and not if they are JSON?

**etan_status** 14:52
Ah, they can also do that on JSON, but for JSON the existing solution already works well

**shresth** 14:53
How do we handle it for JSON?

**etan_status** 14:53
https://github.com/ethereum/beacon-APIs/blob/master/apis/beacon/blocks/block.v2.yaml
JSON includes a `version` field

**etan_status** 14:53
So, if the response is a list, each item could just include that

**etan_status** 14:54
But, the proof-of-concept light client endpoints don't include that yet, but that's trivial to add. It's better to combine this with the SSZ support, instead of breaking the API multiple times, hence it's just kept as is for now.

**shresth** 14:56
I see

**shresth** 14:56
thanks for the response, I feel I have a better understanding now


### 2022-08-09

**shresth** 17:30
Hey <@881905303011086387>, can you remind why there is no slashing condition for the sync committee to double sign?

**ralexstokes** 18:53
it reduces protocol complexity

**ralexstokes** 18:54
it could be added but it would need to be clear that it pulls its weight as a feature

**etan_status** 22:24
For the current (pre-merge / Altair) use cases, i.e., accelerating the CL sync, the worst that can happen is that you end up syncing to a wrong head, which you'll notice because the beaconcha.in app notifies you when you miss attestations. After the merge, the light client will be usable for more use cases, such as trust-minimized bridges to L2 networks. For those use cases, I agree that security should be improved, but even if there were a slashing, and even if the entire sync committee would be slashed to 0, the slashed amounts still are not comparable to the funds locked in certain L2's. Nevertheless, I agree that it would be in the spirit of the beacon-chain spec to punish malicious behaviour, and the sync committee messages are a bit of a grey-zone because they are actually not relevant at all for the security of the beacon chain itself — however, it is still a service provided by the beacon chain, and introducing a slashing condition could improve security at least somewhat.

For Capella, I am working on a proposal to introduce a slashing condition when a validator signs beacon blocks with different conflicting finalized `next_sync_committee`, with merkle proofs as evidence. This way, a misconfigured validator who temporarily forks off to a minority chain due to networking issues or out-of-date client will not be affected (same as for attestations and proposals). However, it is not possible for a misconfigured beacon node to ever finalize different `next_sync_committee` (unless it re-syncs from outside weak subjectivity period, and picks a different fork, but that can be covered by slashing protection).

**shresth** 22:36
Thanks <@881905303011086387> and <@539495253418180618> for clarification


### 2022-08-12

**echo_alice** 18:41
How can I go about implementing your light client spec tests as conformance tests <@881905303011086387> ?  I don't see any test vectors in the consensus-spec-tests repo

**etan_status** 18:43
To generate the additional test vectors, from `consensus-specs`:
```
rm -rf ../consensus-spec-tests && doctoc specs && make lint && make gen_light_client
```

**etan_status** 18:43
this will generate a directory `consensus-spec-tests` next to the `ethereum/consensus-specs` repo checkout

**etan_status** 18:52
[attachment: light-client-20220812.zip]

**etan_status** 18:52
generated them for you

**echo_alice** 18:53
Oh wow... Thanks so much


### 2022-09-16

**ogenev** 16:49
Is there any minimal light client (Altair sync) implementation in Rust?


### 2022-09-17

**echo_alice** 17:51
Yes <@690224518383534174> ! My friend Clara is building a rust implementation of a light client for a Polkadot - Ethereum bridge

**echo_alice** 17:51
https://github.com/Snowfork/snowbridge/tree/main/parachain/pallets/ethereum-beacon-client/src

**echo_alice** 21:58
A bit more than minimal I suppose… but if you can’t find anything else, this might be a good resource for ya


### 2022-09-19

**ralexstokes** 14:50
<@690224518383534174> i've been (slowly) working on building one using my rust stack (under `github.com/ralexstokes`), if you are interested to collaborate, please dm


### 2022-09-22

**etan_status** 13:07
Proposal to standardize REST api to query light client data, similar to the existing libp2p endpoints:
– https://github.com/ethereum/beacon-APIs/pull/247


### 2022-10-04

**nashatyrev** 13:39
Hello guys! 
Is there any docs regarding Light client security properties? Sorry couldn't google any by myself


### 2022-10-05

**ralexstokes** 14:25
no docs come to mind unless there is something here: https://github.com/ethereum/annotated-spec/blob/master/altair/sync-protocol.md

**ralexstokes** 14:25
at the moment, light clients have an honest majority assumption of the sync committee

**ralexstokes** 14:25
mainnet committees are 512 validators which rotate 256 epochs (about once per day)


### 2022-10-06

**nashatyrev** 07:37
Thanks <@539495253418180618> ! 
Didn't find any security analysis in the annotated spec though. 
>  light clients have an honest majority assumption of the sync committee
Is it `> 2/3` or `>1/2` in this context?

**etan_status** 10:06
Yes, https://github.com/metacraft-labs/DendrETH/tree/main/docs/long-range-syncing

**etan_status** 10:07
You can choose depending on your needs. Depending on the age from where you start syncing, you may want to increase the threshold. Default is a 2/3 supermajority threshold.


### 2022-10-07

**funnygiulio** 14:35
hi, how frequent is lightclient gossip

**funnygiulio** 14:35
I get with 5 peers and 1 message every minute consistently

**funnygiulio** 14:36
both finalty and optimistic update


### 2022-10-08

**etan_status** 15:55
optimistic update every slot, finality update every time that finalized checkpoint changes. maybe need to connect to more peers to see it all 🙂

**funnygiulio** 16:04
no i got it to work

**funnygiulio** 16:04
yes we get each slot

**funnygiulio** 16:04
and we get finalty every 6 minutes

**funnygiulio** 16:04
so makes sense


### 2022-10-11

**nashatyrev** 19:27
Thank you! This is exactly what I was looking for! 
Got that link from your presentation on DevCon and only then found you response here 😄


### 2022-10-12

**etan_status** 16:40
Feel free to check out my presentation on Friday 1pm as well — it will be focused more on the "why", the light client sync protocol itself, and will also point to the validating proxy: https://twitter.com/jcksie/status/1580201162846146565?t=XkyHhKOgmPfDVpM5fHvKvQ&s=19

**shresth** 16:48
<@881905303011086387> I didn't knew nimbus guys were working on an RPC proxy. I have been working on an RPC proxy which works with a light client https://github.com/shresthagrawal/pos-eth-lightclients

**shresth** 16:48
https://github.com/shresthagrawal/patronum

**shresth** 16:48
I also have implementation for `eth_call` and `eth_estimateGas`


### 2022-10-13

**etan_status** 13:27
Looks great! Are you at Devcon as well?

**shresth** 19:09
Sadly not

**shresth** 19:09
Did you try to use it? Would love to get your Feedback

**shresth** 19:10
We can have a quick call


### 2022-10-14

**shresth** 01:46
Btw I renamed the repo to Kevlar and publicly announced the project https://twitter.com/shresth3103/status/1580735567075377152

**etan_status** 13:33
Is it also based on the light client data provided in https://github.com/ethereum/consensus-specs/blob/dev/specs/altair/light-client/p2p-interface.md

or are you using separate way of obtaining the data?

**shresth** 13:34
As I started before this was finalized I used the lodestar api but in the next steps I would like to use the standard libp2p api

**shresth** 13:37
Most think are very modular so it should be very easy to switch

**etan_status** 14:20
OK, so all the extra “prover nodes” are not needed technically. Will give you a shoutout as well in my talk.

**etan_status** 14:21
https://github.com/ethereum/beacon-APIs/pull/247
rest is also standardized btw

**etan_status** 14:21
portal network is still an open PR

**etan_status** 14:21
https://app.devcon.org/schedule/NENCP9

**shresth** 14:25
Aah the prover nodes are currently needed for the optimistic sync. I was too lazy to fork the lodestar and add the api so I created separate provers which are themselves light clients. So to the run the sync protocol based light client no extra provers are needed

**shresth** 14:26
Thanks for the shoutout. Feel free to reach out to me if you need any other information

**etan_status** 14:26
OK, so just lmk if I should mention it as an implementation or not. The talk is about the base protocol, not about any zk based layers on top. Seems like you are there

**etan_status** 14:27
its alright if it still needs some updating to latest routes

**shresth** 14:27
No, the idea is build a light client based RPC proxy with is abstracted from how the sync happens

**shresth** 14:28
You can mention it in the talk I think

**etan_status** 14:28
yeah but I mean, the proxy itself connects to the LC api and not a different api for obtaining latest head, right?

**etan_status** 14:29
(the lodestar one is very close to the official LC api, so its alright if its that one)

**shresth** 14:29
Yaah

**shresth** 14:29
yaah

**shresth** 14:31
There are two implementation for the light client to sync: Sync Protocol and Optimitic Sync Protocol. Only the Optimitic Sync protocol need those provers. But the normal Sync Protocol doesn't need those provers and is just using the lodestar api

**shresth** 14:32
You can specify which sync method to use by `--client light` or `--client optimistic`

**etan_status** 16:06
OK that's great. Yeah, the regular one is the one that the talk is about. Will mention your implementation as well 🙂 Thanks for the explanations!

**dapplion** 20:06
That's really cool! Good to see progress on this area

**shresth** 20:12
<@688748669268132001> and <@881905303011086387> you guys should try the tool! Both of you have been very helpful for the development  of this tool. You guys answered multiple of my questions regarding Ethereum specifications

**frozenfire.eth** 20:54
<@563394111214714881> Really cool project. I'm currently integrating it with Chauffeur, the self-hosted ENS gateway (from eth.limo). 

When you get a chance, could you take a look at https://github.com/shresthagrawal/kevlar/pull/4 ? It'd be nice to be able to target a docker image under your dockerhub username, instead of using my own.

**shresth** 21:41
<@213402680637259777> amazing! I will check it out soon

**dionyziz** 22:01
Yes, the help was important! Do you folks mind if we include you on our paper acknowledgements? What are the preferred names we should use?

**frozenfire.eth** 22:01
I've been digging into how Kevlar works, and I'm super excited about it. However, question, doesn't this move the trust assumptions into eth_createAccessList?

**dionyziz** 22:01
We're getting it peer reviewed and published on a major academic conference very soon.

**shresth** 22:44
So the access list is used to know which accounts will be required for eth_call and eth_estimateGas. But every data that is pushed into the EVM state manager is verified using Merkle Inclusion proof. If eth_createAccessList returns extra accounts it doesn't hurt as they will not be used. If eth_createAccessList misses some accounts that will be used in the eth_call then ideally evm statemanager should throw the error. This is not implemented yet but it should not be very difficult to implement this

**shresth** 22:45
Feel free to reach out if you have more questions regarding the tool

**frozenfire.eth** 22:48
What I'm wondering is if the response of eth_createAccessList is semantically verified against the state root in some way that's tamper resistant? How is the access list associated with the specific contract call data in a way that doesn't presume that the RPC provider is honest?

**shresth** 22:51
So the idea is to get the verified results of eth_call and eth_estimateGas. A naive approach is to simply run an evm with a custom state manager and every time there is a storage or code access, you simply get the account, storage and do a merkle inclusion proof. But this will be extremely slow

**shresth** 22:51
To avoid this you would like to preload the evm with everything you would need

**shresth** 22:52
You can use the createAccessList to know everything that is required for the eth_call before hand

**shresth** 22:52
Fetch everything in batches, load it into the evm and then run the eth_call

**shresth** 22:53
This is much faster and easier to implement

**frozenfire.eth** 22:55
If I'm a malicious RPC, could I not respond to eth_createAccessList with data that's within the state tree, but isn't actually the data that an honest RPC would respond with? Or is there there a relationship between each piece of EVM state, and a determinstic entrypoint, such that running the eth_call with tampered data would fail?

**shresth** 22:57
So as an Malicious RPC you can either respond with Extra items or less items in the access list

**shresth** 22:57
extra items are not a problem, it might make the things slower

**shresth** 22:58
less items could be fixed on the evm level by saying if any item outside the ones we have loaded is accessed please throw an error

**shresth** 22:58
does this make sense?

**frozenfire.eth** 23:01
That part does make sense. My intuition is that this isn't easily tampered with because there's a cryptographic relationship between all of the state, and the entrypoint to a call is determined by the contract address and method signature, such that a set of parameters will traverse the provided EVM state deterministically. Just trying to actually verify that before accepting it as a valid security assumption. 🙂

**dionyziz** 23:03
"Isn't easily" is really "isn't, unless there's a hash collision found"

**dionyziz** 23:04
On the availability side of things (to make sure we receive enough data and are not eclipsed), it may make sense to connect to multiple RPCs in the future

**shresth** 23:05
yes

**frozenfire.eth** 23:06
Yeah, it would be good to surface that clearly in the README as a consideration. When I first started digging in, it wasn't immediately obvious that this was using a third-party RPC that would need to have eth_createAccessList and eth_getProof support.

**shresth** 23:06
yes

**dionyziz** 23:06
Some of our architecture is discussed in the paper.

**shresth** 23:06
we are working on this

**dionyziz** 23:06
(Although not every detail on the engineering side of things that is Ethereum-specific)

**frozenfire.eth** 23:07
Overall I'm very impressed. I might rejigger some of this for a specific use-case of proving ENS resolutions, such that we can surface that proof in eth.limo's responses.

**dionyziz** 23:07
https://arxiv.org/pdf/2209.08673.pdf

**dionyziz** 23:07
Check page 10.

**dionyziz** 23:08
Happy to help out if you need anything. Please submit issues (or PRs!) if you face any problems!

**frozenfire.eth** 23:16
Do you guys have a Discord/TG/elsewhere? Thinking about how to make this more production-ready, but those thoughts might be too low signal for here. 🙂


### 2022-10-15

**dionyziz** 00:09
Not currently, but you can submit a github issue and we can do some back and forth there?

**dionyziz** 00:09
But I think this may also be a good channel to talk for now.

**etan_status** 00:22
Etan Kissling <etan@status.im>
Nimbus, Status R&D GmbH

**shresth** 20:21
<@213402680637259777> I wrote a twitter thread explaining the inner working of RPC proxy https://twitter.com/shresth3103/status/1581370823083839488


### 2022-10-17

**shresth** 05:37
Sorry for sending the last messages they were not supposed to be send here

**shresth** 11:56
<@213402680637259777> I just merged your PR

**shresth** 11:56
for the docker build

**shresth** 11:56
Nice work

**frozenfire.eth** 16:22
Good stuff. It looks like the action ran successfully, but I can't find the image repo at https://hub.docker.com/shresthagrawal/kevlar

**shresth** 16:23
I can see it here https://hub.docker.com/r/shresthagrawal/kevlar

**frozenfire.eth** 16:24
Aha. Cool. I tried searching it, but I guess their search cache isn't updated.

**shresth** 16:24
thats weird though

**shresth** 16:25
Also `docker run -p 8546:8546 --name kevlar shresthagrawal/kevlar` doesn't work but this `docker run -p 8546:8546 --name kevlar shresthagrawal/kevlar:main` works

**frozenfire.eth** 16:25
Yeah, you'll need to tag a version in semver format

**frozenfire.eth** 16:25
The metadata builder sets latest to whatever the latest tagged version is

**shresth** 16:26
aah, so it will be there in the next release

**frozenfire.eth** 16:26
Indeed. You could tag a revision to an existing release to trigger the action automatically, I think.

**frozenfire.eth** 16:27
Not sure if there's a button you can push to do it without tagging

**shresth** 16:27
Anyways I will do a patch release soon

**frozenfire.eth** 17:40
<@563394111214714881> Before I embark on figuring it out myself, have you given any consideration to how to make Patronum's proofs efficiently portable?

**frozenfire.eth** 17:41
I'm thinking of creating a protobuf serialization of the needed data, efficiently compressed where possible.

**frozenfire.eth** 17:42
It might also be interesting to reproducibly compile the EVM simulation of the RPC call into a portable WASM

**frozenfire.eth** 17:44
That way, RPC gateways - or other gateways that need to show their work - can take on the heavy lifting, and the client can just run their semi-trusted verifier

**shresth** 18:03
I haven't really started working on the optimization side of Patronum. For now I was trying to make sure its stable and has full RPC support first

**shresth** 18:04
I don't think it's fully stable. Sometimes the gas estimates are off. Also we are missing few RPC endpoints

**shresth** 18:04
I did think about implementing everything in Rust to make it very light weight but never got time to do it

**philngo** 18:47
Hey Justin! I made a proposal at the light clients workshop at Devcon regarding this, hoping to consolidate some feedback from people working in the light client dev ecosystem about how to go about this. Unfortunately, the audio did not get recorded, but here are the slides from the presentation:
https://docs.google.com/presentation/d/1fKfsGYEYoLWoZGFjtKeLjSU8wa8GRx1brf9CvMu1LWU/edit?usp=sharing

TL;DR: I'm looking to see how we can better persist, discuss and collaborate all our efforts in this part of the ecosystem and to create a better DevEx for those looking to contribute to this effort. I'm going to start with creating a wiki of information (likely using Notion) about this ecosystem, what people are working on and references to everyone's contributed efforts.

Currently, we have a github repo (https://github.io/ethereum-light-clients), Twitter (https://twitter.com/ethlightclients), Telegram Announcements (https://t.me/+vKomz6woYTBkNGIx), Discord (this channel) and central domain (https://lightclients.xyz) - which will likely become the new wiki page.


### 2022-10-18

**domwoe** 10:05
Hey 👋  - Do we track services anywhere that provide the Beacon API ? Seems Alchemy does not and Infura just deprecated the API.

**domwoe** 10:06
<@881905303011086387>- Great presentation! Are the slides available?

**etan_status** 16:28
https://m.youtube.com/watch?v=ZHNrAXf3RDE

**0xjepsen** 17:16
great talk! I have one question (maybe silly). What is stopping the bad actor from just forging a merkle proof with the correct wallet balance and serving it to that endpoint? Thus when the user verifies, the proof is correct. Does this depend on having two RPC providers? In one of the slides you show a web3 api and a beacon chain provider.

**etan_status** 22:50
They could do that, but their fake root hash would not match the “official” root hash that you obtained via the light client protocol (from the signatures of the sync committee).

the fake root hash is not being signed by the sync committee so you would not accept it as valid


### 2022-10-19

**0xjepsen** 00:38
makes sense, so if you add a proxy that always checks an honest endpoint for comparison you can always ensure the merkle proof

**0xjepsen** 00:44
but you do always need to compare with some honest endpoint.

**domwoe** 06:34
Do you also share access to the slides? 😅

**domwoe** 06:39
Can I get the (sync-commitee) signature of the  block header from the Beacon Node REST API?


### 2022-10-22

**ralexstokes** 13:58
it is in each block as the “sync aggregate” containing the aggregate sig and a bitfield for participants

**domwoe** 15:05
hmm, but as a Light client I don‘t want to get the entire block data.

**ralexstokes** 19:34
ah there is a separate set of apis for the light clients, i can link in a bit

**philngo** 23:03
Here are the various containers for the light client sync protocol: https://github.com/ethereum/consensus-specs/blob/v1.2.0-rc.3/specs/altair/light-client/sync-protocol.md
And the beacon-APIs for getting the info you require: https://github.com/ethereum/beacon-APIs/tree/master/apis/beacon/light_client

**philngo** 23:06
Also is there anyone here writing up the proposal to add the execution head in a proof to the `LightClientUpdate` ? <@881905303011086387> ?


### 2022-10-24

**etan_status** 12:48
the endpoint itself does not need to be trusted. the data itself can be verified via merkle proof, the endpoint is solely used for availability.

**etan_status** 12:50
[attachment: Etan_Kissling_-_Light_Clients_After_the_Merge-13.pdf]

**etan_status** 12:50
The sync committee signature for a block is included in the subsequent block

**etan_status** 12:51
yes, I will create such a proposal during november

**domwoe** 12:56
Thank you!

**philngo** 20:55
Is there any persisted discussions about open research we have on light clients right now? For example, where are all the discussions for brainstorming slashing ideas for the protocol happening? Should we utilize our github.com/ethereum-light-clients repo somewhere for this? Maybe Github discussion threads? I'm working on the future lightclients.xyz site and establishing some basic organization of our collaborative activities & hoping that it's all setup properly the first time around somewhere which makes sense for us.


### 2022-10-25

**frozenfire.eth** 05:20
For eth.limo, we're talking about it internally a fair bit. Trying to figure out what endpoints should actually be exposed to the public ingress.

**frozenfire.eth** 05:21
Do we run a light server? Do we just provide beacon chain block headers as an honest peer for optimistic sync?

**frozenfire.eth** 05:30
Does anyone own a good ens name for publishing Alt-Svc redirects to where browser light clients can go to find peers?


### 2022-10-26

**80raghavendra** 02:33
I am exploring ways to use light clients for Bridges. Suppose I configure my bridge to use blocks when they are validated by at least 2/3 of the Sync committee. Then is the following confusing scenario possible?

-  A block is attested correctly with the normal beacon committees but the sync committee attestation falls short of 2/3rd possible.

Question: In that case is it correct for our bridge nodes to reject such a block?

**80raghavendra** 02:34
Or is it the case that a block is valid only if 2/3 of the Sync committee has signed it?

**80raghavendra** 03:23
Where do I get the light client and server implementations? Are they being used currently?

**ralexstokes** 13:30
you use the sync committees bc you don’t have the resources otherwise to process the full consensus 

so in this case you follow the sync committee security model which gives you safety up to your threshold, here 2/3

**ralexstokes** 13:30
if this is the case then the bridge would only accept an update if it had the required amount of signatures

**ralexstokes** 13:31
there would be no way to efficiently know anything about the activity of the broader validator set

**ralexstokes** 13:32
different teams have various different implementations at different levels of “production readiness”, id check out lodestar or nimbus


### 2022-10-27

**arnetheduck** 13:20
nimbus indeed implements both a full server and client - server is enabled by default, see https://nimbus.guide/el-light-client.html for a simple light client that can drive an execution client

**philngo** 18:09
Hey <@563394111214714881> ! Phil here from Lodestar. Incredibly happy to see your work on Kevlar and some of the other guys you're working with to push light clients forward on Ethereum. I'm trying to consolidate a bunch of work and help better coordinate light client contributors as most of the work, people, research and efforts are scattered without a place for all of us to collab. Been working on notion wiki to help people get in and familiar with the ecosystem and what's out there already. I see you guys have set it up all at https://github.com/lightclients/. I had some feedback at Devcon about having a central place for people to showcase their work and it seems to make sense to keep building upon including these types of projects in that repo. We originally setup https://github.com/ethereum-light-clients for this purpose. Does it make sense to just collaborate on putting everything on /lightclients? What else do you envision going into that repo? For example, there's a C# implementation of the light client spec from mycelium here: https://github.com/mycelium-ethereum/Beacon-Chain-Light-Client-Prototype

**shresth** 18:20
Hey <@578356786889752586> that sounds like a very good idea. I will PM you about it to discuss more

**80raghavendra** 20:40
A naive question related to light clients. In order to watch for events on Ethereum, say like a certain assets being locked in a contract in case of bridging,  can we just use this light client to monitor such events? 

My thinking here is that we need a full node to executing the blocks, and detecting the events, forming the transaction log Merkle trie. This node acts as a relayer packaging appropriate block where the event has happened to the light clients, which can then verify. Am I correct?

**ralexstokes** 21:18
light clients will have the latest block root via their sync and then can request proofs about arbitrary chain state, including receipts from full node providers

**ralexstokes** 21:19
the light client can ship w/ code to parse the log from the receipt

**ralexstokes** 21:19
and yup, sounds pretty much correct


### 2022-10-28

**80raghavendra** 03:10
Thanks. May I know the light client APIs and the full node APIs especially for querying and serving receipts with proofs?

**philngo** 05:39
<@689635476826619924>, the main stuff is here within these two repos

**shresth** 05:41
You can checkout the kevlar construction. It is a light client that exposes Json rpc so you don’t have to care about rebuilding everything

**shresth** 05:41
https://github.com/lightclients/kevlar

**shresth** 05:42
It currently doesn’t have events listener but we can quickly add that. Please create an issue in the repo and I can take it

**mynervini** 09:50
hi, where can I learn more about the current state of incentivizing full nodes to serve light client data?
I'm an EPF fellow interested in adding light client endpoints to consensus clients (i.e. "light server")
and I understand there is a sustainability question around serving light clients

**mynervini** 09:54
in particular I would love to chat with the lodestar team about their experience operating a light server for the consensus layer. hope this is the right place to ask, let me know if better elsewhere

**ralexstokes** 15:01
cc <@688748669268132001> ^

**ralexstokes** 15:03
<@178652431868100609> i think there has been ad-hoc convos around incentivization scattered across protocol work over the years; you could start a document looking at the research here and that could be a cool artifact/output of your EPF session; i'd get in touch w/ zsolt on the geth team, i think he has done the most thinking about this so far

**philngo** 17:34
Hey <@178652431868100609> !! Awesome, this is a pretty open research question and in addition to Zsolt, I'm aware of one team that is trying to solve this with POKT network. They also do this for other L1s, Will try to see if Daniel from POKT is in this channel and connect you, but he can give his POV on it.

**philngo** 17:39
We're also more active in our ChainSafe discord server: https://discord.gg/MCZ3qpHc, you can find us in the lodestar-general channel. But high-level, we've been running a public endpoint serving light client APIs for devs to use when working on their projects. It's very much a service we altruistically provide to help people but there's no other real incentive for other people to run one. Its always been a challenge to figure out how to incentivize people to run these endpoints for distribution, but for now the spec seems to be solid enough that all the consensus client teams have signalled to implement it in their clients

**mynervini** 18:00
thanks <@578356786889752586> <@539495253418180618> that’s quite helpful 🙏


### 2022-10-29

**philngo** 06:31
Found him <@178652431868100609> ! 
cc: <@396319536502145024>

**philngo** 06:32
That's Daniel from POKT


### 2022-10-31

**etan_status** 15:05
sneak peeks:
1. https://github.com/etan-status/consensus-specs/commit/lc-eph (`ExecutionPayloadHeader` in LC data from Capella onward)
2. https://github.com/etan-status/consensus-specs/commit/lc-slashing (Deterrent against attacks, Capella but possibly the one after that)
both still wip, but good enough to get an initial overview of future LC protocol work

**olshansky** 16:43
Thanks for the intro <@578356786889752586>!

At the moment, you can think of Pocket as a decentralized RPC protocol that incentivizes full nodes through tokenomic incentives; network stats at https://poktscan.com/.

I do think it's important that we incentivize serving light client data too. Ethereum is just one "chain ID", so if it's a simple JSON RPC call that's part of the RPC spec [1], it should be handled transparently. If it depends on the client implementation, and not exposed by every client, then would need to be a protocol level separation between different ETH clients and the problem becomes less trivial.

Will reach out to <@178652431868100609> directly as well to discuss in more detail.

[1] https://ethereum.org/en/developers/docs/apis/json-rpc/
[2] https://ethereum.org/en/developers/docs/nodes-and-clients/#execution-clients

**mynervini** 17:47
Awesome, thanks <@396319536502145024>, following up in DM

**etan_status** 21:59
And: https://github.com/ethereum/execution-apis/pull/318 (Engine API extension to allow light client sync)


### 2022-11-01

**80raghavendra** 03:21
Thinking about applying light clients for Bridges. Suppose I am some blockchain, and I have an honest relayer who keeps pushing me the Sync committee public keys every day (Sync committee period). Then I can just deploy a Smart Contract on my chain with the updated Sync committee addresses, and can verify Ethereum blocks on chain. Does anyone see any limitation with this approach?

**nashatyrev** 14:58
Hey <@881905303011086387> , it was really great to talk to you on DevCon 👍   (about Light client security model)
You had mentioned the [Checkpointz project](https://github.com/ethpandaops/checkpointz) and their plans to develop sync committee attestation proof to accompany a downloaded beacon state. 
Do you know if they have any papers or posts on that topic? Or somebody from the project I could chat with?

**etan_status** 14:59
Forwarded a link to your message

**dapplion** 16:23
To other CL implementors, if you need to do a blocks by range or blocks by root request; do you only pick peers that declare support for those protocols via libp2p identify or you pick some connected peer at random?

Doing the latter could result in lightclients being booted from the network much faster


### 2022-11-02

**samcm** 02:24
Heya 👋 <@181594452228308992> and I developed Checkpointz, happy to have a chat 🙂

**samcm** 02:24
We haven't looked in to the sync committee stuff at all though as an FYI

**nishant0** 03:08
Ideally lightclients aren't booted like this. There should be some heuristic all full beacon nodes follow to allow for LH clients to continue participating in gossip. It should be specced

**nishant0** 03:08
Maybe a certain max ratio of LC to Full nodes that we are connected to, etc

**ajsutton** 03:33
You'd typically only be issuing block by range requests while syncing in which case you don't want to be connected to a light client which is useless, but the light client doesn't want to be connected to you either so it works out.
Block by hash is a little more ambiguous but you can't really expect a peer to send you a block by hash if it hasn't somehow advertised that it actually has that block.

**ajsutton** 03:35
The most likely reason I'd expect light clients to find it hard to keep peers is that a full node, particularly a validating one, would likely be prioritising peers that are subscribed to attestation subnets. Non-validating nodes don't have that requirement though and would probably be enough to support light clients well. Might take a little bit of rejigging peer prioritisation rules but shouldn't be too bad.

**nashatyrev** 11:21
Ok, got it! Then may be it makes sense for me to compose some draft proposal on this then share and discuss it with you guys?


### 2022-11-03

**bridge-bot** 15:38
<pjickling> test

**bridge-bot** 15:38
<ralexstokes> all good, thank you both for your help!

**ralexstokes** 15:39
we are bridged!

**philngo** 15:39
Let's deprecate the announcements telegram channel and start migration?

**bridge-bot** 15:39
<ralexstokes> yup

**philngo** 15:40
Link to bridged telegram channel: https://t.me/+jeDCLTF-A484Njkx

**bridge-bot** 16:40
<Dolshansky> 👋 Olshansky from Pocket here


### 2022-11-07

**ncitron** 22:27
Hi all. Wanted to share a new light client I've been working on, Helios:
https://github.com/a16z/helios

It exposes most of the eth jsonrpc much like Kevlar

**ralexstokes** 22:31
<@171102499057565697> this looks awesome!

**ralexstokes** 22:31
looks like you are open to contributors and i intend to send some from the EPF your way

**ralexstokes** 22:31
was just about to start roadmapping out something along these lines, would love to collaborate on this

**shresth** 22:32
its kinda crazy that you literally ported the Kevlar code including the same commit messages

**ncitron** 22:32
Really? As you can see, I've been working on Helios since August (long before Kevlar's release)

**ncitron** 22:33
Haven't even looked at the code

**ncitron** 22:33
Although I do shoutout Kevlar in the blog post

**excib** 22:34
This is awesome. Saw it on Farcaster. Our dev is already taking a look at it to assess for use on our ethOS mobile operating system.

**ncitron** 22:34
That's amazing

**ncitron** 22:34
Looking forward to your contributions!

**shresth** 22:35
I think its just co incidentally that the commit message look very much alike

**shresth** 22:35
Any ways amazing work! Happy to see any progress made in the direction

**shresth** 22:35
Would love to collaborate as well

**ncitron** 22:36
Thanks! Awesome to see lots of people working on light clients these days

**philngo** 22:36
I've added this project to our notion project showcase page. What's the best way for potential collaborators to reach out to you?

**ncitron** 22:38
We have a telegram group linked in the repo, and folks can reach me on tg @ ncitron

**dionyziz** 22:50
<@171102499057565697> Very cool that we worked on the same problem independently on Kevlar with <@563394111214714881> ! We should compare notes. Congratulations on the launch!

**ncitron** 22:56
Definitely! Might also be a good idea to start thinking about ways in which eth1/eth2 can change to support light clients better together.

**dionyziz** 22:57
Yes we have an EIP in the works.

**shresth** 22:59
QQ <@171102499057565697> How do you do eth_call and eth_estimateGas?

**shresth** 23:00
Do you sequentially fetch storage slots during the local EVM simulation?

**ncitron** 23:06
Not quite. I first fetch an access list, then fetch state in parallel, then simulate the call (and sequentially fetch state in cases where its missing from the access list)

**shresth** 23:06
great, thats same for Kevlar

**ncitron** 23:07
Seems we are on the same wavelength lol

**shresth** 23:07
yaah

**shresth** 23:07
wanted to recommend you the accesslist trick lol, seems you already got it right

**ncitron** 23:08
I figured that one out when trying to access the uniswap frontend, and getting merked by a giant multicall to fetch 200+ token balances

**shresth** 23:09
ha ha, the Uniswap frontend does nasty calls indeed

**uink45** 23:09
Hey nice work! Does this require running a full node?

**shresth** 23:09
we used it as well to test it

**ncitron** 23:09
It requires using a full node, but you don't need to trust it

**shresth** 23:09
you need to have access to some RPC and beacon api but you don't have to run it yourself

**uink45** 23:10
Is the next approach to use the Libp2p specification for light clients in 'Consensus Specs' for automatic syncing?

**ncitron** 23:12
Yeah I have yet to implement the p2p stuff. It's on the list, but it's a daunting task

**ncitron** 23:12
For now I just use the beacon api

**uink45** 23:14
Sounds good, yeah definitely there are a lot of moving parts to it!


### 2022-11-08

**philngo** 00:22
We're really close to pushing `v1.2.0` of Lodestar which includes serving light client data via p2p from our full node implementation: https://github.com/ChainSafe/lodestar/pull/4365. We host some public endpoints for light client implementers to consume the data if you didn't want to run Lodestar yourself and will try to start pushing light client gossip to help devs out. Will definitely share details to help with you guys implementing p2p once we're there!

**dionyziz** 00:32
<@578356786889752586> we're very interested in pushing superlight RPC endpoints to lodestar (in addition to light endpoints)

**philngo** 00:47
Awesome, will DM you to dig deeper with Lodestar team

**bridge-bot** 02:37
<joeand1> Hi all, does anyone know where I can find an explanation of why light clients became much easier in PoS Ethereum? The  announcement from A16Z said Helios was only possible due to the merge, but I can't find anymore information on why that is the case

**dionyziz** 03:37
<@578356786889752586> best to talk here so that <@563394111214714881> can be involved also!

**bridge-bot** 03:53
<Dolshansky> I've been thinking about proposing that Pocket add a chain ID for ETH clients that can support light client.

We currently handle ~200MM daily ETH requests, but there is no differentiation of the consensus client relaying the RPC request.

By adding it, we could create an incentive for the network's node runners to use either the nimbus or lodesta, and others in the future.

I've already created a ticket internally to get others thinking about it, but wec ould also go via the DAO path (https://forum.pokt.network/) if others here see benefit in it as well.

**sky.cactus** 04:08
Do you have a short writeup/blog/doc about the trust model/verification mechanism you are using?

**ncitron** 04:10
Wrote a blog post that goes into a couple of the mechanisms in which it works, but doesn't go crazy deep: https://t.co/BXtuBStKVV

**ncitron** 04:10
But happy to answer any deeper questions about how it works

**sky.cactus** 04:12
Am I correct in understanding that the root of trust is a beacon blockhash within the weak subjectivity period?

**ncitron** 04:12
Yep

**sky.cactus** 04:12
How does the user provide that beacon blockhash and/or where is it sourced from?

**ncitron** 04:14
So if the user doesn't provide it, there's a hard coded value. Once the client starts though, it will cache the most recently valid finalized checkpoint hash for future use. Of course this has some problems since if the user doesn't turn their node on for greater than two weeks you can be tricked

**sky.cactus** 04:14
What happens in that scenario?

**sky.cactus** 04:14
Is the user told to go download an updated client, or is there a way for theme to provide a beacon blockhash?

**ncitron** 04:15
There is a --checkpoint flag where you can set it yourself

**sky.cactus** 04:16
Any thoughts on how this would be acquired for apps that want to embed this into their app (e.g., as WASM)?

**sky.cactus** 04:16
"An exercise for the integrator" is an acceptable answer here.  😅

**ncitron** 04:17
Yeah that's my thought. I think depending on the platform you have some options. Could just cache it in the browsers local storage or something

**sky.cactus** 04:17
Do you require a custom RPC server, or are you leaning on `eth_getProof` for the merkle proofs for state?

**ncitron** 04:17
Leaning on eth_getProof

**ncitron** 04:17
And a few other requests. Make heavy use of access lists as well

**sky.cactus** 04:17
Do you have any idea on the network data volume required to utilize an app like Uniswap?

**sky.cactus** 04:18
Merkle proofs can get crazy big for complex eth_calls...

**ncitron** 04:18
Unfortunately somewhat high, when the Uniswap app starts up, it makes a multi call to fetch like 250+ token balances. This call takes a full 10 seconds to complete due to alchemy rate limits

**ncitron** 04:19
But that's the only time I've seen calls take more than like 2 seconds

**sky.cactus** 04:19
Yeah, that is my primary concern with this approach and why I think many haven't built it.  I think everyone is waiting for Verkle trees before going hard on light clients for this exact reason.

**ncitron** 04:20
Yeah I agree. Anxiously waiting for the verge

**claravanstaden** 09:03
Great article! Why greater than 2 weeks, specifically?

**sky.cactus** 09:15
That is the weak subjectivity period length (approximately) I think.

**sky.cactus** 09:15
IIUC, an attacker can withdraw enough staked ETH over this period such that they could make you follow the wrong chain during syncing, but since they have withdrawn they cannot be punished.

**sky.cactus** 09:16
I believe it is a function of the speed at which validators can withdraw.

**sky.cactus** 09:16
(hopefully someone corrects me if I'm wrong about this!)

**claravanstaden** 09:20
I also think so. I was wondering if this points to some specific validator withdrawal period parameter.

**bridge-bot** 14:26
<Dolshansky> I believe the unbinding period is 3 weeks atm

**m.kalinin** 14:34
<@881905303011086387> could you please give me an idea how `ExecutionPayloadHeader` is gonna be obtained by light client, re: https://github.com/ethereum/execution-apis/pull/318. The problem I can see is that this header exists either in the state or in the form of a full `ExecutionPayload` included into beacon block body. Is it planned to extend Light Client protocol with execution payload header information and the corresponding proof linked to beacon block root?

**etan_status** 14:55
Yes, the LC protocol will be extended to serve `ExecutionPayloadHeader`. 
My current draft is here: https://github.com/etan-status/consensus-specs/commit/lc-eph
Check file `specs/capella/light-client/sync-protocol.md` and `specs/capella/light-client/full-node.mod`
[attachment: image.png]

**etan_status** 14:56
Currently, for it to be useful in driving LES, the RLP `transactions_hash` and RLP `withdrawals_hash` would be needed as well, so that LES can derive the full execution block header from the LC data

**etan_status** 15:06
For the light client, it is not reasonable to expect downloading full blocks, hence just including the `ExecutionPayloadHeader` is the goal there.


### 2022-11-09

**bridge-bot** 16:17
<nashatyrev_a> Hey @etan_status !
I have a question on `/eth/v1/beacon/light_client/updates` API method: 
Did I get it right that just a single `LightClientUpdate` is returned per one period (256 epochs)? 
Is it up to server to choose which `LightClientUpdate` from the whole period to be returned?

**bridge-bot** 16:35
<etan_status> That’s correct. The server decides that.

The rules how honest full nodes select the update to return are described here:
https://github.com/ethereum/consensus-specs/blob/dev/specs/altair/light-client/full-node.md

**bridge-bot** 16:35
<etan_status> in section create_light_client_update underneath the code segment

**bridge-bot** 16:36
<etan_status> The is_better_update helper can be found here:
https://github.com/ethereum/consensus-specs/blob/dev/specs/altair/light-client/sync-protocol.md#is_better_update

**bridge-bot** 16:48
<nashatyrev_a> Thanks for the info! Makes sense 👍


### 2022-11-11

**sproul** 03:02
We're just starting to build out light client server support in Lighthouse and I'm wondering how other clients are dealing with the data availability problem for historic `LightClientUpdate`s. The spec states that full nodes should serve these updates to peers for at least the last `MIN_EPOCHS_FOR_BLOCK_REQUESTS` epochs, which is around 5 months.

Constructing a `LightClientUpdate` requires a `BeaconState`, but in Lighthouse we often do not have access to the last 5 months of historic states because they get pruned. It's really only "archive nodes" that are guaranteed to have full state history. In practice a lot of Lighthouse nodes _will_ have these states because we keep all states later than the state that was used for checkpoint sync, but we are planning to change this in future so that the only states available are ones between finalization and the head.

We are planning to keep a cache of light client data in memory, one improvement might be to also persist this on disk? Then non-archive nodes that have been running continuously for >5 months would have complete light client data (same as Lighthouse nodes that checkpoint synced more than 5 months ago today).

cc <@881905303011086387> <@578356786889752586>

**ajsutton** 03:43
Teku is likely to be in the same boat - the vast majority of teku nodes don't have any states prior to the finalized epoch.  I think it would be a big ask to expect nodes to store more stuff on disk to support light clients - they're already altruistically supplying bandwidth and cpu to serve this data (admittedly minimal).  Disk IOps are in high demand these days though.

**etan_status** 05:32
Hence, SHOULD and not MUST/SHALL. On Nimbus we provide a launch option to configure the behaviour. By default, we only import data incrementally as it gets available. As in, whenever applying a new block, compute the merkle proofs on the `pre_state`, then apply the block, and then compute the light client data, run the `is_better_update` check against the best block of the period, and update it in the database if the new one is better. Likewise, if slot number is higher than latest optimistic / finality  update, update that one as well.

On Nimbus, we also opt to never delete light client data by default (beyond the 5 months). It is very cheap and only needs about 10 MB of storage (per ~half year) with tricks such as not storing a copy of the entire sync committee with every single `LightClientBootstrap`.

See https://nimbus.guide/light-client-data.html for Nimbus options

Note that both for libp2p and for REST, error codes are defined to cover the startup period where for example, latest optimistic / finality update may not yet be known (as no new block was applied, as this would require parent state to be available), or also, if no light client data is yet known for a given period. For the `/updates` endpoint, it is alright to report it on a best-effort basis as well.

**etan_status** 05:32
(also replying here, see answer above)

**sproul** 05:35
awesome, this is exactly what I wanted

I'll look into supporting a similar database of light client updates in LH as well

**sproul** 05:35
thanks

**etan_status** 05:37
Also, the merkle proofs in Nimbus design make sense to be cached for the highest known finalized head + all non-finalized blocks (i.e., any block that may become a parent block for a new block). This avoids having to run the entire `hash_tree_root` on a state repeatedly in case of heavy branching of the chain (otherwise, computing the merkle proofs on the `pre_state` may become a bottleneck).

**sproul** 05:39
yeah, we are working towards a new state model that would allow us to easily cache these as well

the cache will be finite size, but should cover most viable choices of parent block during smooth chain operation

**etan_status** 05:40
Sounds reasonable as well.

Caching:
https://github.com/status-im/nimbus-eth2/blob/stable/beacon_chain/consensus_object_pools/blockchain_dag_light_client.nim#L414

Updating LC data (using the cache)
https://github.com/status-im/nimbus-eth2/blob/stable/beacon_chain/consensus_object_pools/blockchain_dag_light_client.nim#L481

**nashatyrev** 10:31
Hey <@84562395988508672> <@181594452228308992> and <@881905303011086387> I've finally made a proposal on trustless checkpoint sync. Would be glad to get any feedback from you, guys 🙃 
https://hackmd.io/@gRwfloEASH6NWWS_KJxFGQ/HyUUJmcHs

**etan_status** 11:03
You will also need to add a call to `/finality_update` to jump from the latest period (update with highest participation) to the latest finalized head (by slot).
See https://github.com/ethereum/consensus-specs/blob/dev/specs/altair/light-client/light-client.md#light-client-sync-process

Note that for beacon node syncing purposes, it is likely alright to start way before the weak subjectivity period as well. You will notice almost immediately if you are missing attestations due to the typical monitoring by beaconcha.in. This is in line with the security tradeoffs that people accept who sync all the way from genesis (instead of using any checkpoint), so does not add additional security downsides. You may end up on a non-canonical chain this way, but you cannot get slashed (as long as you keep around slashing protection DB across re-syncs).

**etan_status** 11:05
As for "non-interactive", checkpointz showed interest in extending their caching service to also provide the light client endpoints.

**nashatyrev** 11:18
Yes, good point 👍  Syncing the whole period (in the worst case) would not be that quick

**nashatyrev** 11:20
Thanks for review <@881905303011086387> 👍


### 2022-11-14

**dapplion** 16:54
To EL devs: `eth_getProof` Accepts as 3rd params arg 

> QUANTITY|TAG - integer block number, or the string "latest" or "earliest", see the default block parameter

Can it accept the root of a block or state in order to be sure you are getting the proof against a specific root that you trust? In case of multiple blocks with the same height it's an issue to know what are you getting the proof for

**ralexstokes** 17:45
you could use `blockHash` to get the block number and use that

**ralexstokes** 17:45
i would expect that API to work against the canonical chain so you don't have that issue

**bridge-bot** 18:01
<etan_status> When you use public endpoint, you don't control what the canonical chain is (with forkchoiceUpdated)

**dapplion** 19:03
It seems like an obvious value for that parameter to be a root and eliminate the risk you get a re-org between those calls

**ajsutton** 20:46
I think you're looking for: https://github.com/ethereum/EIPs/blob/master/EIPS/eip-1898.md Geth and Besu have at least some support for it.

**ajsutton** 20:47
It does seem like a no-brainer to have to me. I was surprised it wasn't always supported.

**bridge-bot** 22:39
<Phil_ngo> Forwarded from Phil_ngo: Hey all! Wanted to open up a higher level discussion about some of the things we've been thinking of and collaborating on to further push ecosystem-wide light client discussions. Some problems we haven't figured out yet. Was thinking this could be a good place to hash out some lingering spec questions. 

1. How do we signal that a peer has "light node" capabilities? In ENR or metadata?
2. Ideas on how we prevent full nodes from downscoring light nodes on p2p?
3. Browser compatible transports... (websocket, webrtc, webtransport, ?) 

Any other lingering questions that I'm missing so far <@688748669268132001> @caymannan ?

**bridge-bot** 22:40
<Phil_ngo> Forwarded from unknown: (1) the list of libp2p req/rsp methods only contains the LC endpoints on supported nodes. but it's only after connecting to it, so the practical implementation is to just give it a try and either it works or downscore peer until finding some that serve the data needed. seems to be a temporary problem as all major CL teams will adopt LC protocol

(2) is this only a concern for a full node that is actively syncing themselves? in that case, downscore is alright because the peer is useless to them.

(3) the http SSE events endpoint supports subscribing to data, in line with other events for beacon-API. if there are other transports for beacon-API, should be a part of that effort to remain consistently compatible. otherwise, probably extending the scope to the entire beacon-API may be useful

**bridge-bot** 22:40
<Phil_ngo> Forwarded from unknown: for (2), light clients that are on p2p just for single-shot syncing are not connected long enough to get descored. for those who stay connected for longer, they participate on 2 gossipsub topics to follow latest finalized / optimistic head. not sure if it s sufficient to farm score on those topics though


### 2022-11-22

**m.kalinin** 10:32
<@881905303011086387> I am not sure I understand your comment https://github.com/ethereum/consensus-specs/pull/3078#issuecomment-1322822108. Why would BN need Patricia Trie support if RLP hashes weren't needed to be passed in the header?

**etan_status** 10:46
Assuming that the full `EL block header` needs to be reproducible from the light client data to drive LES, the light client server (BNs) needs to send all required data to do that. 

That includes:
– SSZ `ExecutionPayloadHeader` + SSZ merkle proof of inclusion into the corresponding block
– `withdrawals_trie_root = compute_trie_root_from_indexed_data(execution_payload.withdrawals)`
– `transactions_trie_root = compute_trie_root_from_indexed_data(execution_payload.transactions)`

Client can then verify, that:
– SSZ merkle proof indeed confirms `ExecutionPayloadHeader` to be included in the block

Client can then combine the SSZ `ExecutionPayloadHeader`, `withdrawals_trie_root` and `transactions_trie_root` into a `execution_payload_header_rlp`:
```
execution_payload_header_rlp = RLP([
  parent_hash,
  0x1dcc4de8dec75d7aab85b567b6ccd41ad312451b948a7413f0a142fd40d49347, # ommers hash
  coinbase,
  state_root,
  txs_root,
  receipts_root,
  logs_bloom,
  0, # difficulty
  number,
  gas_limit,
  gas_used,
  timestamp,
  extradata,
  prev_randao,
  0x0000000000000000, # nonce
  base_fee_per_gas,
  withdrawals_root,
])
```
and verify that `keccak256(execution_payload_header_rlp)` == `execution_payload.block_hash`.

If that checks out, LC gossip can be forwarded and block passed to execution engine.

**etan_status** 10:47
The `txs_root` and `withdrawals_root` are Patricia Tree root hashes of `RLP(array-index) => Transaction/Withdrawal` map

**m.kalinin** 10:48
Why EL client does need to verify the proof of header inclusion, can't CL does this part assuming trust assumptions between CL and EL?

**etan_status** 10:49
That is for the CL client

**etan_status** 10:49
the CL client obtains the data using libp2p / REST, and verifies it

**m.kalinin** 10:54
Oh, sorry, I misread. I can't see why block hash verification is needed, there are light client protocol security assumptions which remain the same regardless of `block_hash` verification.

**etan_status** 10:55
To decide whether Gossip is valid (accept/ignore/reject). Otherwise, the extra `withdrawals_trie_root` / `transactions_trie_root` are not validated at all.

**etan_status** 10:57
So, ultimately, on server side, need to compute those two extra Patricia trie root hashes (for transactions and withdrawals),
and on client side, need to form the RLP object and then verify that the keccak hash matches.

The only difference is whether EL or CL component does the computation.

**etan_status** 10:58
(And, of course, all pending assumption that `transactions_trie_root` and `withdrawals_trie_root` are actually needed for LES, or whether it could do with less than full block header as well)

**m.kalinin** 10:59
But the p2p spec doesn't require running any EL validation before propagating a block

**etan_status** 11:01
That's for full node which has a way to revert in case the EL later fails validation. For light client, there is no history, it only tracks latest finalized / optimistic header

**m.kalinin** 11:02
Why can't we rely on assumption that there is honest majority in the sync committee in this particular case?

**etan_status** 11:03
Well, that is possible, if the `withdrawals_trie_root` / `transactions_trie_root` are covered by the `ExecutionPayload` SSZ merkle proof.
But, if we don't want to extend that structure with those two extra roots, they are sent separately, not signed at all. So, doing the verification against the `execution_payload.block_hash`  wouuld be needed to re-gain the same trust assumption.

**m.kalinin** 11:05
If the payload is a part of a beacon block that sync committee has voted for then merkle data proving that this particular header is a part of this particular block is sufficiently enough (taking in account LC security assumptions) to say that the payload enveloped by the beacon block is VALID wrt execution and block hash verification

**etan_status** 11:09
Design A: trie roots NOT part of `ExecutionPayloadHeader`
```
LightClientHeader:
  beacon: BeaconBockHeader                     # Signed by sync committee
  execution: ExecutionPayloadHeader
  execution_branch: array[N, Root]             # Computed by BN serving the libp2p req
  execution_transactions_trie_root: Hash32     # Computed by BN serving the libp2p req, not covered by merkle proof
  execution_withdrawals_trie_root: Hash32      # Computed by BN serving the libp2p req, not covered by merkle proof
```
CL light client would receive this object.

To validate:
1. Check that `execution_branch` confirms `execution` to be rooted in `beacon.body_root` (SSZ merkle proof verify)
2. Form `execution_payload_header_rlp` from `execution`, `execution_transactions_trie_root` and `execution_withdrawals_root`
3. Check that `kezzak256(execution_payload_header_rlp) == execution.block_hash`

Design B: trie roots as part of `ExecutionPayloadHeader`
```
LightClientHeader:
  beacon: BeaconBlockHeader
  execution: ExecutionPayloadHeader
  execution_branch: array[N, Root]             # Computed by BN serving the libp2p req
```
To validate:
1. Check that `execution_branch` confirms `execution` to be rooted in `beacon.body_root` (SSZ merkle proof verify)
Steps 2/3 not needed, as everything is covered by the merkle proof

**m.kalinin** 11:13
Yeah, I do understand the difference between A and B. What I don't understand is why do we need the `block_hash` check at all. From my perspective, we don't gain anything by running this check, as it is just one check from a list of payload verification checks; we don't run full payload verification in LC protocol, don't we? Thus, why do we need to run one particular check while we don't run them all?

**etan_status** 11:31
When the LC retrieves data using libp2p/REST/portal, the goal of the verification is to ensure that the data is consistent in itself.
So, while you are correct that we do not need to validate the payload, we need to ensure that the payload itself corresponds to the beacon block signed by the sync committee (merkle proof).
And, likewise, we need to ensure that supplementary `trie_root`'s that we obtained correspond to the payload that we obtained.
Otherwise, we run the risk of making invalid / inconsistent data available to others (as `execution_transactions_trie_root` and `execution_withdrawals_trie_root` could be made up).

The `block_hash` is just the way to proof that the two `trie_root`'s correspond to the rest of the payload. If there is a more compact proof, that would be great, but `execution_payload_header_rlp` is just an RLP object, no tree / trie structure, so I don't think there is a better proof.

**etan_status** 11:33
The B design doesn't need the `block_hash` check, as there is no supplementary data downloaded that is not covered by the merkle proof. So we already know that everything `execution` is consistent with itself

**m.kalinin** 11:53
> When the LC retrieves data using libp2p/REST/portal

Is a payload header accompanied with the merkle proof (linked to a beacon block) in each of these cases?

**m.kalinin** 11:57
2/3 of sync committee voting for a beacon block containing payload with data inconsistent wrt `block_hash` is a byzantine failure, similarly, they can vote for a block with invalid state root

**etan_status** 12:39
Yes, the payload header is bundled with merkle proof that it matches the block signed by sync committee.

**etan_status** 12:42
The data that is downloaded here is not signed by the data provider. The sync committee only signs the beacon block root.
The assumption is that everything inside `execution_payload` including `block_hash` is correct.
But, LC also wants to obtain the `trie_root`s in order to support LES use case. Those `trie_root`'s are not part of `execution_payload`, so the data provider could lie about them. By validating them against `execution_payload.block_hash` it is possible to verify that the `trie_root` were not tampered with.

**m.kalinin** 14:06
So we do agree that there is no need to validate `block_hash` for LES to follow the head? LES needs `transaction_root` to prove tx belonging to a particular block, right? I see two potential approaches except for keeping RLP hashes in the structure. The first one is to add SSZ proof support to LES, the second one is to bundle absent RLP hashes with data requested from data provider

**etan_status** 14:17
Yes, `block_hash` is validated implicitly by being covered by the `execution_payload` merkle proof. 
Your second approach matches "design A" from above: the bundled hashes would need to be validated somehow (can be done by checking that they add up to `block_hash`).

**etan_status** 21:38
Summarized discussion here: https://github.com/ethereum/consensus-specs/pull/3078#issuecomment-1324265309

The other two designs that have not yet been evaluated deeply, are:
– Adding SSZ support to the EL, for transactions and withdrawals.
– Not passing transactions and withdrawals trie roots at all, when driving LES.


### 2022-11-23

**m.kalinin** 10:19
There are two alternatives to making CL responsible for trie root hashes computation:
- Request RLP hashes from EL network, more suitable for the case when LES doesn't need these hashes to track the chain but need them when it sees relevant block header (after checking a `logs_bloom` value). In this case LES may request a full header from the network and then read transactions from a block in a safe manner
- Request hashes via Engine API, e.g. `engine_getFullExecutionPayloadHeader` returning full header as it is represented on EL side

I don't know whether it is suboptimal or not for LES to query the network for full headers when demanded

**etan_status** 10:47
re (1), yes, that could work if the LES doesn't need them to track the chain (i.e., the "not passing trie roots at all" approach). It introduces additional logic for "having an incomplete block header" though. if it needs them to track the chain, rather avoid as it would just hit the server twice (once the CL, then the EL), increasing risk of feature getting disabled.

re (2), that would actually also be required for split block storage designs, because in that case, the CL doesn't persist transactions data, so cannot form the trie roots. The RPC call exists as `eth_getBlockByRoot` (with `includeTransactions: false`). But doing an RPC just to compute a hash, that potentially competes / interferes with other newPayload/fcU calls / validation duties, seems suboptimal as well.

**etan_status** 10:49
Regarding the "Adding SSZ support to the EL", do you know if there is already an EIP for that? Haven't found one myself but it is hard to assume that noone filed one yet. If one isn't filed yet, I'll create one, so that all approaches are tried.

**etan_status** 10:50
I would aim for just the `transactions_root`, `withdrawals_root`, and `Withdrawal` objects for consistently being stored in SSZ format. Those are not exposed to smart contracts I think, and they have the same size as the current MPT roots (and in case of withdrawals, that one hasn't shipped yet anyway)

**m.kalinin** 10:50
I don't know if there are any EIPs that require EL clients to support SSZ. Btw, good point on payload bodies deduplication

**etan_status** 10:50
Split block storage credits go to <@340345049063882753> , had a discussion with him recently

**m.kalinin** 10:52
I think that mixing RLP and SSZ is gonna be painful for EL client devs. My gut is that we should be slowly getting rid of old EL structures and getting rid of RLP alongside this process. There is an issue with old smart contracts support though (despite of other related issues which I believe there is a huge list of)

**m.kalinin** 10:57
Ideally, we don't have an EL blockchain as it is redundant and used for sync purposes and to serve JSON-RPC requests. When we cut historical blocks tail until after bellatrix, we can start looking to removing EL blockchain and block structures entirely, and replacing them in JSON-RPC and sync. Or statelessness introduction may become a trigger for this cleanup. Until that time I don't think we can get rid of RLP completely. But I agree that we should try to add SSZ support to EL when it is valuable

**etan_status** 10:57
Smart contracts only have the block hash though, not the transactions root

**m.kalinin** 10:58
Yes, but some of them are proving receipt and transaction inclusion in particular block using BLOCKHASH opcode and RLP

**etan_status** 10:59
receipts I don't need to touch

**etan_status** 10:59
It's just the transactions root (not the actual transactions), and the withdrawals, for which there is the problem that the CL and EL both represent them differently

**m.kalinin** 10:59
My comment relates to removing EL block structures in general, not to the particular case we're discussing

**etan_status** 10:59
Ah, true

**m.kalinin** 11:01
I think we need an input from <@202397237962211328> on how heavy LES depends on `transactions_root`. And what are particular scenarios when this value is used by LES client

**etan_status** 11:07
re `transactions_root`, he told me "`transactions_root` is needed sometimes when the client wants to find a certain canonical transactions".
But also, the current LES design is based on connecting to a BN via REST, obtaining the light client data and the EL block hash (Lodestar has an endpoint that allows querying CL proofs), and then fetches the RLP header via devp2p. Ideally, following the chain should not require extra network requests / the LC data should include all the info necessary to just track the chain and determine relevance of a block.

**etan_status** 11:12
The LC data is also exchanged via libp2p gossip, btw. So req/resp are actually only needed when a block has been missed. If LES wants full execution block headers, we should include all the necessary bits in the LC data. (Likewise, it is pushed via HTTP sse endpoint, so it doesn't need round trips either)

**m.kalinin** 11:22
Reading the above I can conclude that LES needs `transactions_root` to read transactions from relevant blocks. Block relevancy can be determined with data currently supplied by CL light client (without RLP hashes). I agree that ideally LES doesn't do any additional queries to the wire unless a block has been missed, but as a compromise solution it doesn't sound too bad to do network requests from time to time. Though, it depends on block relevancy criteria, maybe some clients consider every 2nd block as relevant

**m.kalinin** 11:24
> But also, the current LES design is based on connecting to a BN via REST, obtaining the light client data and the EL block hash (Lodestar has an endpoint that allows querying CL proofs)

I see, it is a bit weird as actually CL should drive LES, not LES requesting CL for information to track the head of the chain. I assume this is what is current work about, to make it work in a more natural way

**etan_status** 11:25
Yeah, the current CL light client protocol is still based on pre-merge (no execution payload), my goal is to extend it (and the engine API) so that it works more naturally

**zsfelfoldi** 12:36
Hey everyone, sorry for not following this discussion, there are just too many channels... i see there is quite a lot of discussion here about LES. I am running some errands now but later today i will read back a bit and respond or clear things up if necessary.

**zsfelfoldi** 15:16
So the thing is that with the cl/el split many different constructions are possible that could be called a "light client" and many of them might make sense for certain use cases but I see some assumptions about LES here that I never said or suggested 🙂 so the thing is that LES certainly does not expect anything from the libp2p gossip messages as it does not use libp2p gossip at all. There is a devp2p protocol for the EL part that works just fine, with years of work invested into solutions to improve service availability, peer discovery and many little practical details. I'm fine with considering new transport layers over the long term (though in that case i'd probably try to converge with portal) but if i want to make the Geth light client work asap then it's certainly not a top priority to change what works already.
Using a different p2p stack for the CL part would be a worst of both worlds solution, the client would only work if it found peers on both networks. Therefore my current solution is to fetch CL stuff through the REST api into Geth, then serve it to the Geth clients over the same channel. It is already implemented, hopefully released soon. Then we can start thinking about where to go next and how to converge protocols and p2p layers 🙂 So right now what I really need is a standardized beacon node api to get beacon state multiproofs (currently afaik only Lodestar has that).
What <@881905303011086387> does  sounds to make sense for libp2p based light client designs, it is true that the EL block header (with a proof from the beacon header) is needed in order to prove anything from the EL side. Whether you need transacions root depends on the intended application, whether you want to be able to prove canonical transactions. If you do, you can also design it so that you don't need to re-encode anything into rlp since we're talking about a new design. As far as LES is concerned, it does not need full EL header proofs or anything else from the libp2p gossip.

**zsfelfoldi** 15:18
Btw here is what I need:
https://github.com/ethereum/beacon-APIs/pull/267

**zsfelfoldi** 15:19
We discussed this in length with <@534934855113506836> and hopefully there is going to be a reference implementation in Lodestar so we can move it forward.

**etan_status** 15:20
`getStateProof` can be quite expensive, in its generic form. are there specific fields that you request? is it only covering latest state, or arbitrary states?

**zsfelfoldi** 15:26
I only expect the head state to be available on demand, otherwise see the subscribe endpoint. I am using the historical roots structure to prove old canonical blocks so i need more or less general purpose, though we can restrict it to certain fields. For example i do not want to go beyond the historical data container root hashes for each period, i maintain the trees with the individual block/state roots of old periods locally.

**zsfelfoldi** 15:30
I know that proving anything from non-head states is very expensive for CL clients other than Lodestar. So the api design ensures that most of the proofs can be generated when the state itself is generated.

**etan_status** 15:30
How does it work then if the CL is also a light client? It will not have access to full block or state data in that case

**zsfelfoldi** 15:30
It's fine if only full CL nodes support this

**zsfelfoldi** 15:31
Since it's used by a full Geth node that serves its light clients through LES.

**zsfelfoldi** 15:33
Which is typically connected to a full CL through the engine API.

**etan_status** 15:33
can also be a light CL, but yes

**etan_status** 15:36
so, LES clients are not driven by engine API at all? They are on their own network and obtain their data autonomously?

**zsfelfoldi** 15:40
Yes, it is an integrated el/cl light client

**etan_status** 15:41
I see. So, it works well with the current (Altair) `LightClientUpdate` structure.

**zsfelfoldi** 15:42
Yes

**etan_status** 15:42
At DevCon, we were discussing to extend `LightClientUpdate` with additional fields from the `ExecutionPayloadHeader`, e.g., to support the CL light client <--> EL full node pairing. Are there certain fields that would allow LES to reduce the number of network requests it needs? I think you mentioned a `logs_bloom` example

**etan_status** 15:44
For the CL light client <--> EL full node use case, the additional fields would be `beacon_block.message.body.execution_payload.{block_hash, block_number, parent_hash}`

**g11tech** 15:53
les is broken post merge

**g11tech** 15:54
not sure if the EL clients have ported the integration

**zsfelfoldi** 15:54
Yeah, maybe we misunderstood each other a bit there. We discussed it in the context that you wanted to extend the update and asked what is the minimum useful info that should be included. We concluded that for some apps like gateways the el root hash would be useful but if you want to prove further stuff from the el then you need the el header fields too. LES was only mentioned in the context that my protocol sends the rlp encoded original el header together with the beacon state proof for the el block root. You could do the same in the libp2p gossip, or prove header fields directly, but LES is not helped by adding anything to the head updates because in LES the server processes the update and requests a state proof and adds the header abyway.

**zsfelfoldi** 15:55
you don't say 🙂 obviously I'm talking about the post merge version which i wrote that is not released yet.

**g11tech** 15:56
ofcourse i was talking of current scenario 😆

**g11tech** 15:57
lodestar is currently working on also driving the EL engine api via fcU through light client

**etan_status** 15:57
Ah, got it, and yes, there are other use cases, e.g., the validating proxies that were suggested for use with wallets etc, that benefit from having access to `state_root`, or `logs_bloom`. But for these use cases, regarding `transactions_root` and `withdrawals_root`, they could obtain proofs for these also in a world where these woud be propagated in SSZ format.

**etan_status** 15:59
currently, it doesn't work, becaue you need to call `newPayload`, hence the attempt to add a new engine API method that no longer needs the full block data. But, as it seems, that we could probably go with an approach that only passes `block_hash, block_number, parent_hash`, and none of the rest.

**g11tech** 15:59
but if EL wants LES, EL will need to port engine API to LES and that way they can always be SYNCING even when they are synced to head via light client

**g11tech** 16:00
yes, we are prototyping something where we fetch the payload from the beacon network and provide it to the new payload

**zsfelfoldi** 16:00
LES clients don't need the engina api at all, it's an integrated el/cl light client

**g11tech** 16:00
it works as such, but it would be better if these things are natively available in the updates

**g11tech** 16:02
understood, but ideally in decoupled scenario, notifyFcU can just be exposed in LES scenario for light client to announce head

**g11tech** 16:02
without requiring the newPayload, which i think is doable on the EL part

**g11tech** 16:04
rest the beacon sync of EL already backfills and a toned down version could just backfill header than blocks

**etan_status** 16:04
That's an alternate design though. LES apparently does its own thing, not based on engine API

**g11tech** 16:05
no LES is just similar to full ETH protcol, its just header based without no block execution

**g11tech** 16:05
(telling from ethereumjs prespective where i have done some work)

**etan_status** 16:06
Zsolt created LES ^^

**g11tech** 16:06
post merge, LES chain building is also broken because pow/poa rules don't apply anymore

**g11tech** 16:06
so it also need head annoucements like how a normal full el node does

**g11tech** 16:07
to find the canonical chain

**g11tech** 16:07
let me know if my understanding is wrong

**wemeetagain** 16:10
Seems the difference is more a matter of client implementation specifics. Seems like geth is wanting a more unified soln vs ethereumjs which might still use a cl light client and the engine api?

**g11tech** 16:12
ohh yes ofcourse there can be two ways to solution this 🙂

**etan_status** 16:12
With "these things", do you mean the EL block header, or the ExecutionPayloadHeader?

**etan_status** 16:12
Yes, and light client protocol should not prohibit the engine API approach, and also support the validating proxies (which need the stateRoot, for example)

**g11tech** 16:13
for LES if LES has to do validation of the header hash, then EL block header has to be available

**g11tech** 16:13
payloadheader has transactions which are not required by LES

**etan_status** 16:13
Geth-LES doesn't need more data.

**g11tech** 16:13
but that could also work

**etan_status** 16:13
it doesn't, the difference is whether `transactions_root` is an SSZ root, or a Patricia trie root hash

**g11tech** 16:14
ohh sorry executionpayloadheader won't have transactions

**g11tech** 16:14
so we would need the EL block header

**etan_status** 16:15
OK, and "we" meaning ethereumjs?

**g11tech** 16:15
yes, but i think in general all ELs will require the same

**g11tech** 16:16
LES protocol on EL side is the standard one i think so under the hoob basic mechanis should be same

**etan_status** 16:16
I agree that being able to just follow the chain with _only_ the light client data, and no additional network requests, would be quite useful

**etan_status** 16:17
And reusing the existing EL block header for that purpose seems consistent as well, rather than having a special flavor for light client ELs

**g11tech** 16:17
and the need for EL block header announcement from the CL light client to identify canonical head

**g11tech** 16:18
as difficulty/signer ruleset can't be applied anymore to determine what chain is canonical

**etan_status** 16:18
Well, that is just standard `engine_forkchoiceUpdated`, and as long as we bundle `block_hash` with the light client updates, that is solved

**g11tech** 16:18
yes exactly

**g11tech** 16:19
solutioning of light client for canonical head can be coupled or embedded (Geth LES)

**g11tech** 16:19
that is my understanding 🙂

**zsfelfoldi** 16:21
I'll try to set up an experimental LES/5 server soon, so if you want to stay compatible you can experiment with implementing that protocol. In LES/5 the head announcement is a beacon header signed by a sync committee, and with a new request type you can request EL headers with beacon state proof.

**g11tech** 16:23
so beacon header signed by sync comittee + proof is what CL light client is as of now

**etan_status** 16:23
That "EL header", is the RLP EL block header, not the CL ExecutionPayloadHeader, correct?

**zsfelfoldi** 16:23
Yes, and that is integrated into LES/5 for convenience.

**etan_status** 16:24
Ooook 🙂 So we are still all on the same page, and ultimately, any EL sort of needs to obtain the EL block header at some point, including the patricia trie root hashes for `transactions_root` and `withdrawals_root`. It is just the way how to obtain those EL block headers that is different among implementations

**g11tech** 16:25
right, also EL beacon sync for LES would still be needed

**g11tech** 16:25
beacon sync just with headers to backfill to genesis

**g11tech** 16:26
unless all headers are fed sort of in normal forward sync sort of the way

**g11tech** 16:26
so may be there is how the diffrentiation between two approaches can come

**g11tech** 16:26
CL driven LES will require backfill, and LES/5 might not

**g11tech** 16:27
is there a spec document i can read to see the internals of LES/5

**zsfelfoldi** 16:27
LES/5 does not backfill, it proves old canonical blocks through the historical roots structure

**zsfelfoldi** 16:28
not yet but indeed it's about time to document it 🙂

**g11tech** 16:28
ohh that would be interesting

**g11tech** 16:29
fully synced LES clients create that structure?

**zsfelfoldi** 16:31
The servers create it and generate proofs on demand for clients, from latest beacon head through historical roots, then state roots of the old period, then the old beacon state, to the old el block root

**g11tech** 16:41
servers are again integrated geth LES nodes for e.g?

**zsfelfoldi** 16:47
Yes, Geth full nodes with LES service enabled

**wemeetagain** 17:39
The servers generating the proofs are CLs serving proofs over beacon api

**wemeetagain** 17:39
Currently only lodestar, but thats why we want to standardize some proof api endpoints

**g11tech** 18:10
understood, so this is the way to get canonical  execution header without doing backfill sync and establishing a chain till genesis

**zsfelfoldi** 18:46
I think the question here was specifically about my historic canonical block proof which is constructed by geth. But indeed it is based on the beacon state proofs of lodestar.

**etan_status** 18:55
To summarize, <@425572898787426305> <@202397237962211328> :

Having easier access to the full EL block header would be useful for certain light client designs, and can help reducing network requirements.

Specifically regarding the engine API, the three options that make sense are:
1. Just `block_hash`, `block_number`, and `parent_hash`
2. full EL block header (including hexary `transactions_root` and `withdrawals_root`)
3. full EL block

(1) would allow driving EL's without downloading full blocks
(2) would allow use cases where a light client can follow the chain and monitor it for relevant events, without needing to perform any additional network requests, just by following the CL light client event stream (via HTTP SSE, or via libp2p, or other mechanisms)
(3) is where we are today, where light clients can omit the database, but still have a large network requirement

Specifically to achieve (2), the main problem is that the CL `ExecutionPayloadHeader` is insufficient to reproduce the full EL block header. Namely, due to its `transaction_root` and `withdrawals_root` being SSZ tree roots and not hexary trie roots.

I see four different ways to continue:
(A) Including the hexary roots into the CL `ExecutionPayload`: https://github.com/ethereum/consensus-specs/pull/3078
(B) CL implementation re-computing hexary roots on demand: https://github.com/ethereum/consensus-specs/pull/3078#issuecomment-1324265309
(C) Switching the hexary roots in the EL to SSZ roots: https://ethereum-magicians.org/t/eip-4895-beacon-chain-withdrawals-as-system-level-operations/8568/28?u=etan-status
(D) Drop option (2) and focus on (1) instead. This would require light clients to obtain EL block header information through separate requests

**zsfelfoldi** 19:56
(E) prove EL block root only from beacon state and distribute original rlp EL header with the proof? Or am I missing something?

**etan_status** 20:24
the original RLP EL header is not available to the CL (who serves the light client data); the hexary `transactions_root` / `withdrawals_root` are not currently part of the CL `ExecutionPayloadHeader`, so cannot be proven using SSZ merkle proof. Options (A) and (B) allow the CL to reconstruct the RLP EL header

**zsfelfoldi** 20:56
Right... I spent my entire Ethereum career in a world where EL headers are available so I just assumed that automatically 🙂

**zsfelfoldi** 20:59
Btw you can get them from the EL node through RPC API, though I'm not sure if you'd like to rely on that 🙂 (it should be available on the same URL as the engine API so it might be a workable solution)

**tersec** 21:08
The purpose as I understand it is, yeah, to be able to do this from CL-world

**etan_status** 22:39
yes, but that RPC call may compete with resources needed for ongoing validator duties or fork choice processing via newPayload / forkchoiceUpdated. so it is not optimal either. ultimately, we just want to obtain two trie roots ^^ but yes, in split block storage designs the CL may also have discarded the transactions, so it becomes a necessity to either cache those trie roots in advance, or to use the RPC. not that easy

**uink45** 22:54
Regarding approach (A), is that change slated for Capella (as in when withdrawals are enabled)?

**etan_status** 22:55
Yes, aiming to get either one of (A), (B), (C), or (D) ready for Capella. The two trie roots are the main blocker.
Option (D) you can preview here (providing only the SSZ but not the hexary trie roots): https://github.com/etan-status/consensus-specs/commit/lc-eph

**etan_status** 22:58
Slashing slated for later, it needs more time for proper test building, to define slashing protection and honest validator rules etc

**uink45** 23:57
Also, since EL is using `hexary_trie_root([RLP.encode(Withdrawal), ...])` and not `hash_tree_root([SSZ.encode(Withdrawal), ...])`, light clients will not be verify the data because of different hashes right?


### 2022-11-24

**etan_status** 00:20
yes, the hexary RLP trie is not covered by the SSZ merkle proof. I have created proof of concept code here that details the production and verification logic: here: https://github.com/ethereum/consensus-specs/pull/3078#issuecomment-1324265309

**shresth** 09:13
I think it's sufficient to have EL header which is (2)

**etan_status** 10:28
Yes ,and (A), (B), (C) are different ways to provide the EL header. (D) doesn't provide it, but has the advantage of being straight-forward to support


### 2022-11-25

**m.kalinin** 11:30
Thanks a lot for making a summary! I would prefer option (1) and EL block header instead of a few fields, cleaner spec and implementation and payload header data might be still relevant in the future when applications learn how to prove transaction inclusion with SSZ proofs.

As for LC architecture. I think it is more native way if CL light client drives EL light client and EL client uses parts of LES client protocol to request data from EL network when needed. But this won't be LES protocol as it used to be before, if my conclusion from what <@202397237962211328> has said above is correct

**etan_status** 11:32
so, a combination of (D) and one of (A), (B), (C)? EL block header needs one of A/B/C (or extra network request, as part of D

**m.kalinin** 11:39
I would vote for (D). I am curious how do applications obtain EL payload header? via JSON RPC API?

**etan_status** 11:46
I guess it's application dependent. For `nimbus_light_client`, we are decentralized so subscribe to full blocks gossip. But the EL payload header can be added to LC gossip easily. Problems arise when one wants to obtain the EL block header (not just payload header).

**etan_status** 11:47
But ultimately, the three transports for EL block  header are devp2p, JSON RPC, or portal. or some of the other decentralized options like POKT or Geth LES

**m.kalinin** 11:59
Probably I have a misconception of LC design in my head. EL light node servers JSON-RPC requests for external applications as full EL node would do but with a limited functionality -- this is my mental model. It turns out that applications do implement EL light client and doesn't run EL nodes at all

**m.kalinin** 12:26
If the latter piece of my revisited understanding is true, then light client post merge should use CL only and can obtain EL payload header. It would be great if in this case an application would be able to work with SSZ proofs for transaction inclusion, and there would be a server that provided these proofs

**etan_status** 12:30
LC spans a broad class of use cases. Not all of them need the same data.

– Wallets / Validating RPC proxys / Embedded devices / Smart contracts ==> these solely consume data. They follow the chain, and ask other services for proofs that they can then validate against what they have. Currently, proof validation mostly uses `stateRoot` and `blockHash`. In case of wallets,  `logsBloom` is useful as well, and `transactionsRoot` / `withdrawalsRoot` would be useful to verify tx / withdrawal inclusion proofs. The other execution data proofs are all produced by the EL, and the EL doesn't know SSZ roots unless (C) is adopted, or another copy of the full EL block header is obtained (that includes the RLP trie root), via (A) or (B).

– Full node ELs driven by light client CL ==> this can be used to have the EL sync without a connected CL, or in a mixed design where the EL is given the latest block hash via light client protocol, while a full node CL is still syncing itself. These need `blockHash`, `blockNumber` and `parentHash` as part of engine API. Passing full EL block header would allow the EL to optimize some more, but is not strictly needed. Anything between the minimal three items, and the full EL block header, is not useful for the full node EL. If light client would pass SSZ txRoot, the EL would just toss that away and still needs to obtain the full block header.

– Designs such as Geth LES ==> these bridge the CL light client data into their own network, and have their own mechanism to syncing. I _think_ that they serve JSON-RPC requests as well, but they sync autonomously without engine API. For these, the current LC design seems to be perfectly fine.

**etan_status** 12:32
If "a server that provided these proofs" is the same server that provides the other execution data and proofs (`eth_getProof`, `eth_getBalance`, `eth_getStorageAt`, `eth_getTransactionCount`, `eth_getCode`, `eth_call` etc), that would essentially be (C), as in, just use SSZ in the EL side as well, for the withdrawals (and potentially the txRoot).

**etan_status** 12:33
And yes, anything beside withdrawals / transactions, is fine to use for the wallets, based on just the EL payload header. No need for full EL block header to do those

**etan_status** 12:35
Without the `withdrawalsRoot` / `txRoot` in SSZ form on EL, not sure if you could make a compact proof inside EL. The SSZ roots are not hashed into EL block hash. So, without (C), would need to use separate server for withdrawals / tx inclusion proofs, that uses the CL format.

**m.kalinin** 12:39
I am curious how a light client understands which exact transaction it want to ask a server for? Is this selection based on `logsBloom` magic?

**m.kalinin** 12:40
I think if we moved to SSZ with proving transaction inclusion then CL would be the best part to ask for a proof

**etan_status** 12:41
<@783601578779082753> <@563394111214714881> maybe you know more about this.

**etan_status** 12:42
could that interfere with tx/withdrawal proofing within smart contracts? Or would they use a different format based on RLP? Not sure if they can even access txRoot currently

**shresth** 12:43
Can you explain the problem? I am lost in so many messages before?

**etan_status** 12:45
Sure, basically we are exploring how `transactionsRoot` and `withdrawalsRoot` can be used by a light client.
For transactions root, the obvious use case is proof of inclusion for a tx, e.g., knowing when it is confirmed and when it is finalized.
But, how does the light client obtain the transaction hashes for which it should collect proofs? The ones sent by the wallet are obvious, but for the ones received by the local wallet, how does it follow them? logsBloom, then download receipts, then obtain tx hash from there? different?

**m.kalinin** 12:46
It would have to be a different schema, I believe with current subset of block data exposed at the EVM level the only way to prove anything included into a block is by utilising BLOCKHASH operation which implies having deal with RLP and full EL block header. But I do believe smart contracts and light clients that rely on API may use different approaches. The case in which this mixed approach won't work is when light client have to obtain transaction with a proof and supply it to one of the smart contracts it interacts with.

**etan_status** 12:48
That is, assuming an SSZ tx proof? With RLP tx proof it should work, by using BLOCKHASH operation, supplying full block header, and the RLP proof

**m.kalinin** 12:48
Yes, assuming SSZ proof is used

**m.kalinin** 12:48
I am trying to realize the cost of moving from RLP to SSZ in this particular context

**etan_status** 12:50
The scope is essentially:
– Withdrawal (the object itself. also, the EL currently uses wei, and the CL uses Gwei)
– withdrawalsRoot (inside the block header)
– transactionsRoot (inside the block header)
Notably, the individual transactions are also RLP encoded in CL, so they would not be affected

**shresth** 12:51
Do you mean `withdrawalRoot` in the consensus header?  
The `transactionsRoot` can be used to proof inclusion of your Tx into chain.  For any tx received by the user in native ETH there is no way to get the txs. You can only check and prove your current balance

**etan_status** 12:52
Won't `logsBloom` tell you when someone sent you a tx inside a block?

**shresth** 12:52
Afaik `logsBloom` is only for events emitted by a contract?

**shresth** 12:53
Checking again `logsBloom`

**m.kalinin** 12:53
ETH transfers doesn't emit logs, they aren't factored in `logsBloom`. What about transactions that emit events? How do one decided that there is a relevant transaction in a block, and how one requests this transaction in a light client scenario?

**m.kalinin** 12:54
Also, `logsBloom` has false positive signals

**shresth** 12:57
I don't think `logsBloom` is useful. You need to know the exact transaction where you received tokens (not native). Then you can ask for a receipt for the tx and prove the inclusion

**shresth** 12:58
Potentially you can ask any centralised block explorer for a list of tx where you received tokens and prove that list is correct using inclusion proofs

**shresth** 12:59
This doesn't guarantee completeness! A malicious explorer can still hide some txs

**m.kalinin** 13:02
One have sent transaction to the network and using it's light client wants to get a proof of this transaction included on chain. For this to become possible one would need to send transaction hash to a full node and if transaction was already included a full node would be able to respond with the corresponding proof

**shresth** 13:04
What are you trying to build?

**m.kalinin** 13:04
I am trying to understand how light clients are utilised by apps

**shresth** 13:05
Have you checked out https://github.com/lightclients/kevlar

**shresth** 13:05
Basically currently apps use RPC so as long as we can expose the RPC out of a LC we should be fine

**m.kalinin** 13:06
This understanding might be important when we try to understand how possible it is to replace Hex trie roots with binary tree roots in a block header and how LC use cases would be impacted by this replacement

**shresth** 13:07
I don't get `replace Hex trie roots with binary tree roots`

**shresth** 13:07
aah we are changing the trie data structure to be binary?

**shresth** 13:07
instead of hex tries?

**m.kalinin** 13:10
Not yet 😄 CL uses binary trees, and `ExecutionPayloadHeader.transactionsRoot` is a binary tree root, this data structure doesn't contain old fashioned RLP Hex trie roots. The main question is, If CL light client does not supply a hexary `transactionsRoot` would it still be useful for applications?

**etan_status** 13:10
Which header is kevlar currently using?
– EL block header 
– CL `ExecutionPayloadHeader`

**shresth** 13:24
So let me explain how Kevlar currently works:

Lets assume that we have synced and know the latest `SyncCommittee` . Then we first fetch and verify `/eth/v1/beacon/light_client/optimistic_update` to the `block_root` from there. Then call `/eth/v2/beacon/blocks/${slot}` to fetch the block using the root. From there we get the execution block_hash and block_number. The execution block_hash and block_number is used by Patronum (https://github.com/lightclients/patronum) to expose the RPC endpoints. 

So if you want to do `eth_getBalance` patronum would first fetch the block using `eth_getBlockByHash` , check if the hash matches the hash of the block, and take the state root from there. Then patronum does `eth_getProof` to get the proof of account and verify agains the state root.

**shresth** 13:25
Similarly if you want to do `eth_getTransactionReceipt`, first fetch and verify the block, verify the transaction in the transaction root of the block, verify the receipt in the recipt root, and then return

**etan_status** 13:26
The `/eth/v2/beacon/blocks/${slot}` will not be necessary anymore regardless of the chosen design, the EL `block_hash`, `block_number` and `parent_hash` you will get directly via `LightClientUpdate` in the future 🙂

**shresth** 13:27
Currently only the Tx root from the EL is being used

**m.kalinin** 13:27
Both of these proofs can be done with `ExecutionPayloadHeader` as it contains `stateRoot` and `receiptsRoot`

**shresth** 13:27
Yes this will be great

**shresth** 13:28
That will be helpful as well as you might not have to download the block

**m.kalinin** 13:28
I still see a value in providing a full payload header, LC may utilise `stateRoot` and `receiptsRoot` taken from it

**etan_status** 13:29
Yes, exactly, you will not just get `block_hash`, `block_number` and `parent_hash`, but instead the full CL `ExecutionPayloadHeader`.
But, as I understand, this would not be enough to kill the `eth_getBlockByHash` for your use case, because you are also using the EL block header's hex `transactionsRoot` to do transaction inclusion proofs?

**etan_status** 13:29
(It would help with the popular `stateRoot` and `receiptsRoot` use cases though ; for these, including the full payload header today would already kill the `eth_getBlockByHash` call)

**shresth** 13:30
The main bottle neck for LC at the moment are `eth_call` and `eth_getLogs`. Both of them currently need multiple RPC calls get the result. We are planning to create a PR to Execution API repo for `eth_getReceiptProof` and `eth_getCallProofs`

**m.kalinin** 13:30
Echoing, what you can't do with `ExecutionPayloadHeader` is to prove transaction inclusion. How important this capability is according to your observation?

**shresth** 13:30
yaah

**shresth** 13:34
<@881905303011086387> I think there should be a light client specification which should exactly explain how to verify each RPC after a successful light client sync

**shresth** 13:35
This will make sure that people are not reinventing the wheel

**etan_status** 13:43
Not sure about the popularity of the transaction / withdrawal inclusion usecases, personally, sadly. My goal is to cover them as broadly as possible. 
But if it is not that important, adjusting the EL format to match the CL format should not get much pushback?
And if it is an important use case, having a consistent format seems rather key, also re smart contract based verifiers.

Personally I think at the very least, we should not repeat the problem with the withdrawals. Having different hashes for the same info is confusing at best.
It is actually worse for withdrawals, because there, the actual data itself is duplicated in RLP and SSZ formats (it is not just the root hash, and it also has the Gwei vs wei thing).

For the txRoot, if there is pushback, we could just treat it as a one-time exception, and track the RLP root as part of the executionpayload as well. 
ugly, but beats injecting hex trie support into the CL (which is a push into the wrong direction, imo, as the CL managed to stay free of hex tries so far).
This way, the EL could proof _all_ execution data (pre-capella data in hex form, and withdrawals in SSZ form).

But, I can defend all the four approaches, including option D that essentially covers the use cases with exception of the tx/withdrawals root.
If we push those use cases to the future, at the very least we should have a plan on when / how to address it.
Ultimately, community should decide, based on all use cases. And, granted, the tx use cases seem to be a minority from my limited observation in this chat, compared to state proofs that provide obvious benefits. But, again, I'm looking for a generic solution here, not just a stopgap that only works because tx / withdrawals specifically happen to be not too crazily useful. The next field will come sometime 🙂

**etan_status** 13:44
Appreciate the feedback. Obviously, this is a new class of products, so we are all prototyping. Standardizing a way to obtain `ExecutionPayloadHeader` will be the next step towards unifying the wheels 🙂

**etan_status** 13:48
What I'd also like to see, is actual opposition to use SSZ for `txRoot` inside the EL with Shanghai onward. 
SSZ libraries should exist for all the programming languages, and SSZ seems to be generally regarded as "better" than hex tries (again, welcome for counter args)

**m.kalinin** 13:55
I think we will have to deal with a burden of different encoding schemes between the layers. We can try to ask EL client devs to use SSZ for withdrawals, I don't want to guess how successful this ask will be 🙂

My conclusion is that we should add `newPayloadHeader` call because `ExecutionPayloadHeader` appears to be useful in a several cases. And we shouldn't add Hexary trie roots as currently there is no scenario where having this information is a must. For `transactionsRoot` I feel like we will stay with falling back to `eth_getBlockByHash`, an alternative would be `eth_getBlockHeaderByHash` -- a more lightweight version of the previous call if having a light weight version is anyhow beneficial.

**m.kalinin** 13:56
I very much appreciate this fruitful conversation during which I learned a lot about LC. Thanks a lot for that!

**m.kalinin** 13:59
In ideal world we're getting rid of EL blockchain and using EL clients as EL state transition function providers, then different representations of the same thing will go away in a natural way

**etan_status** 13:59
re `newPayloadHeader` on engine API, I think that it would be better to use just the minimal `block_hash`, `block_number` and `parent_hash` there, and to replace it with the full header once it is possible to derive the full EL block header from the payload header.

Rationale being that the EL currently has no way to verify the SSZ roots if we pass the full payload, so it cannot issue `VALID` / `INVALID` verdicts, even on blocks that it already knows (duplicates). Without providing the full EL block header, the EL will still need to obtain the full EL block header (and in case of a full node EL, the full EL block), that would just include the data anyway that we would pass via engine.

**etan_status** 14:01
If the SSZ for withdrawals transition proves fruitful, the situation is different again (as then, it is really just the txRoot that still differs, and nothing else, including in the future). But without that going, I think just the three fields for engine is good enough (but keep full payload in the LightClientUpdate)

**etan_status** 14:01
CL ---> full payload in LightClientUpdate ---> LC --> hash/number/parent --> EL

**m.kalinin** 14:02
But full payload is heavy, right? Why would it be valuable to have it?

**etan_status** 14:02
sorry, payloadheader

**etan_status** 14:02
CL ---> full ExecuionPayloadHeader in LightClientUpdate ---> LC --> hash/number/parent --> EL

**etan_status** 14:03
it would enable the wallet use cases, for example <@563394111214714881> 's kevlar, with the exception of tx/withdrawal proofs

**m.kalinin** 14:03
I see, I still vote for full `ExecutionPayloadHeader` in the second step (sent to EL) because of simplicity and use cases utilising `stateRoot` and `receiptsRoot`

**etan_status** 14:04
that one is just for engine API

**m.kalinin** 14:04
Got it

**etan_status** 14:04
a wallet / validating proxy does not use an EL

**etan_status** 14:04
it is an integrated solution, that only operates with remote services to obtain proofs

**m.kalinin** 14:05
Can we extend forkchoiceUpdated with these handful of fields? Particularly, with two more fields

**etan_status** 14:05
Was thinking about it, but would rather not, as you may want to update finality without repeating the new head each time, and as you may want to supply headers without requesting fork choice to update

**m.kalinin** 14:05
Like add `headBlockNumber`, `headParentBlockHash`

**etan_status** 14:07
ah, you mean, only for the head not for the finality

**etan_status** 14:07
but would still rather not. it would require fork choice stores to keep those values in memory all the time

**etan_status** 14:08
the `newPayloadHeader` / `newPayloadMetadata` whatever it's called has the advantage that you can call it once when obtaining the new `ExecutionPayloadHeader`, and then just discard it

**etan_status** 14:08
fork choice only needs to remember the block hash

**etan_status** 14:08
(and `forkchoiceUpdated` is not just used by the light client, but also by full nodes)

**m.kalinin** 14:12
Very good point 👍

**m.kalinin** 14:43
I still feel like using `ExecutionPayloadHeader` is cleaner in terms of the spec and implementation, might be useful in the future, and the overhead seems negligible

**m.kalinin** 14:44
Tho, metadata required for sync won't change if payload header structure has been updated, so, it's gonna be pretty stable endpoint throughout forks

**m.kalinin** 14:54
So, I do see pros and cons for both approaches but don't have a super strong opinion to argue in favour of any of these two

**etan_status** 15:27
For the CL light client protocol, yes, full header is fine.

For the engine API, there are three levels of usefulness:
1. `block_hash`, `block_number` and `parent_hash` --> allows syncing
2. full EL block header --> allows optimizing away a couple redundant network requests
3. full EL block --> eliminates network requirements completely for the purpose of following the chain

Since EL needs to obtain the EL block header anyway, and given that it lacks any SSZ support and cannot easily judge validity of `ExecutionPayloadHeader`, I think sticking to the minimal form seems the most honest (w.r.t. current practical reality). If we see the `withdrawals` functionality being moved to SSZ, then the gap to pass full EL block header shrinks dramatically, and agree that full EL block header would be better.

Passing full payload via engine would be useful, though, in allowing the EL to transition to SSZ roots autonomously, without requiring an engine API bump. However, until that is the case, it would not be possible to validate consistency of the provided payload header within the EL (early reject logic), as the `block_hash` cannot be validated without obtaining the RLP block header. So, basically, would make it tricky to properly issue `VALID` verdict to duplicate headers.

Agree that there are valid arguments for both strategies.

Regarding "stable endpoint", not entirely true, because the engine API uses yet another serialization in form of JSON, so needs periodic updating to cover newly added fields. Also, it is kinda unique in a way because it uses a single endpoint for representing any spec fork's `ExecutionPayloadHeader` - you can use the V2 endpoint for both pre-Capella as well as post-Capella payloads.

Personally, would go for minimum to start, and, if we see the change to SSZ happening, update the API to full header. If there is pushback, keep it at minimum.
Change to SSZ should be adopted for withdrawals / txroot regardless of light client protocol.

**etan_status** 15:31
Regarding `VALID` verdict, maybe is also alright to just to `ACCEPTED`. The light client does not benefit in knowing that it's valid, I think. But still, kinda pointless to push the SSZ roots

**etan_status** 15:32
I guess it really depends about the willingness to _eventually_ move those to SSZ. If we already know that it will never happen, full header is a bit meh

**etan_status** 15:48
yeah, not sure. at least Besu right now, from what I observe, they usually process the entire block in `newPayload` then return `VALID` there. 
Ideally, the `newPayloadHeader` would follow same behaviour, and requiring the SSZ would require SSZ validation of the tx (once obtained) to match behaviour.

Not sure how big of a deal that would be though. Realistically, as `newPayloadHeader` by design will require network access to obtain body / tx (unless trivial cases like early reject INVALID due to cache or inconsistency, or early VALID due to duplicate), we should probably expect `SYNCING` from those clients as well.

There is another aspect though, namely, pessimistic sync CL. They depend on `newPayload` eventually providing a final verdict (periodic retries), and refuse to optimistically import a block and then later check it with `forkchocieUpdated`. Also sort of a niche, but I think putting stones in a way for `newPayloadHeader` to match that behaviour by requiring SSZ may hurt that case.

So, yeah, if there is willingness to eventually move certain things in EL to SSZ, I think it's alright. But if there is not, I'd stick to the minimal hash+number+parent combo for now, so that duplicate block can be reported as `VALID` without adding SSZ dependency to the EL.

**etan_status** 15:48
<@654267572107083777> maybe related to pessimistic sync.

**etan_status** 15:53
Also, given that light client delegates fork choice to the sync committee, not sure how relevant pessimistic sync actually would for that endpoint. The sync will be optimistic anyway. Pessimistic sync imo makes sense only for a node that fully validates consensus (has access to full blocks and full beaconstate).

**etan_status** 15:59
And, <@539495253418180618> , how feasible would it be to convert withdrawals to SSZ also in the EL? 
So that `ExecutionPayloadHeader.withdrawals_root` matches `ELBlockHeader.withdrawals_root`.
See https://ethereum-magicians.org/t/eip-4895-beacon-chain-withdrawals-as-system-level-operations/8568/28?u=etan-status

**tersec** 18:33
yeah, agree on those points. would be useful for this element of the protocol not to add barriers to this

**uink45** 22:30
So I am just trying to confirm: Will a consensus layer light client be able to verify transaction inclusion simply by downloading `LightClientUpdate` from the Libp2p network, rather than relying on a local RPC?

**uink45** 22:34
Based on the current specs, it seems like `LighClientUpdate` does not contain either `ExecutionPayloadHeader` or `ExecutionPayload` because that is included as a Merkle root in the `body_root` of `BeaconBlockHeader`.

**uink45** 22:50
After catching up on the discussions above, it seems like `ExecutionPayloadHeaded` will be included in `LightClientUpdate`? If that is the case, then that would be great because to prove inclusion of a transaction, you would able to fetch the Merkle proof of transactions from the Portal Network and verify if  `transactions_root` in `ExecutionPayloadHeader` is valid.


### 2022-11-26

**etan_status** 09:11
The CL would need to compute the keccak transaction hashes to serve proofs. It would also need to create a transaction index to know what block contains them. And it would restrict split block storage designs where the CL tosses the transactions data.

**etan_status** 09:16
The `transactions_root` inside the `ExecutionPayloadHeader` is an SSZ root that the EL knows nothing about. 
The `transactions_root` inside the EL block header (the one you see in the networks providing EL data, I guess Portal as well) is a hexary root.
So, for transactions / withdrawals proofs, you will need to obtain the EL block header as well (unless you want an SSZ proof, but not sure who provides them).

**uink45** 09:57
Right, makes sense! Also, how is `Transaction` type in CL serialised in the following structure:
[attachment: image.png]

**bridge-bot** 11:24
<etan_status> TX are RLP, same as in EL. it is just withdrawals that are serialized differently, and the tx/withdrawal root

**dapplion** 15:25
<@881905303011086387> Full nodes should be able to backfill lightclient updates like they do blocks, with minimal cost. Current p2p spec does not allow for that since you can only forward sync and need to know the initial sync committee

**bridge-bot** 15:47
<etan_status> You can req LC update from others, then check it against the backfilled block, no?

**bridge-bot** 15:47
<etan_status> May not give you the optimal one, but more than nothing


### 2022-11-27

**bridge-bot** 06:19
<dapplion> > <dapplion>  How can you check against the block without proofs? (re @etan_status: You can req LC update from others, then check it against the backfilled block, no?)

**bridge-bot** 07:09
<dapplion> > <dapplion>  Spec must require participants to
: 
- Backfill snapshots for past checkpoints, which can be derived from backfilling blocks
- Backfill updates for past periods, which can be verified with the sync committee pubkeys of the snapshots

The range of epocs / periods to backfil snapshots and updates should be such that there exist at least one snapshot to verify the first update of the range.

Then should that range be equal to the backfill requirement of blocks, or greater? (re @etan_status: You can req LC update from others, then check it against the backfilled block, no?)

**bridge-bot** 08:29
<etan_status> > <etan_status>  you just ask network for “best update for period X”, then hash_tree_root(update.attested_header) == hash_tree_root(backfilled block.message) and update.sync_aggregate == update.signature_slot backfilled block.message.body.sync_aggregate (re @dapplion: How can you check against the block without proofs?)

**bridge-bot** 08:37
<etan_status> > <etan_status>  Currently spec makes it a SHOULD to provide data for same retention period as blocks, because anything before that you cannot reliably verify without extra proof as you mention.

In practice, in nimbus we currently never prune either blocks nor light client data. I think pruning should be aligned with EIP4444 once that becomes relevant. An interesting use case would be to start from a block root that is ~6 month or ~12 month old. That one could be agreed-on by the community once in a while, and serve as a starting point to cross-check checkpointz.

Nimbus doesnt backfill LC data currently, the assumption is that over time enough data is collected by the network as a whole to serve the entire retention period. (re @dapplion: Spec must require participants to
: 
- Backfill snapshots for past checkpoints, which can be derived from backfilling blocks
- Backfill updates for past periods, which can be verified with the sync committee pubkeys of the snapshots

The range of epocs / periods to backfil snapshots and updates should be such that there exist at least one snapshot to verify the first update of the range.

Then should that range be equal to the backfill requirement of blocks, or greater?)

**bridge-bot** 09:33
<dapplion> > <dapplion>  I think clients MUST backfill LC data or there will be gaps and UX will suffer, at least Nimbus and Lodestar which are aligned in pushing the ecosystem (re @etan_status: Currently spec makes it a SHOULD to provide data for same retention period as blocks, because anything before that you cannot reliably verify without extra proof as you mention.

In practice, in nimbus we currently never prune either blocks nor light client data. I think pruning should be aligned with EIP4444 once that becomes relevant. An interesting use case would be to start from a block root that is ~6 month or ~12 month old. That one could be agreed-on by the community once in a while, and serve as a starting point to cross-check checkpointz.

Nimbus doesnt backfill LC data currently, the assumption is that over time enough data is collected by the network as a whole to serve the entire retention period.)

**bridge-bot** 09:33
<dapplion> > <dapplion>  How can you proof that all pubkeys in the sync committee are correct? (re @etan_status: you just ask network for “best update for period X”, then hash_tree_root(update.attested_header) == hash_tree_root(backfilled block.message) and update.sync_aggregate == update.signature_slot backfilled block.message.body.sync_aggregate)

**bridge-bot** 09:39
<etan_status> > <etan_status>  gaps < 1 day are alright though (re @dapplion: I think clients MUST backfill LC data or there will be gaps and UX will suffer, at least Nimbus and Lodestar which are aligned in pushing the ecosystem)

**bridge-bot** 09:39
<etan_status> > <etan_status>  same as the light client, by merkle proof that update.next_sync_committee is rooted in update.attested_header.state_root (re @dapplion: How can you proof that all pubkeys in the sync committee are correct?)

**bridge-bot** 09:46
<etan_status> btw, do you have practical evidence of bad LC data availability? I’m still seeing slow peer discovery especially on testnets as the bigger issue . 

and yes, nimbus/lodestar doing backfill would be great.

**bridge-bot** 12:00
<dapplion> > <dapplion>  No practical evidence just speculation on a future with decent load (re @etan_status: btw, do you have practical evidence of bad LC data availability? I’m still seeing slow peer discovery especially on testnets as the bigger issue . 

and yes, nimbus/lodestar doing backfill would be great.)


### 2022-11-28

**m.kalinin** 12:30
For the CL light client protocol yes

**ralexstokes** 22:05
the general design to date has been to keep the SSZ/RLP encodings at each respective layer

if we want to pull SSZ logic into the EL then we need to see if the EL devs are ok with that

**potuz** 23:24
Fwiw this has already caused some confusion diagnosing a prysm bug against Nethermind cc <@912415191067676693>

**potuz** 23:25
But I suppose that adopting SSZ on the EL is just as hard as adopting RLP on the CL. So probably better and more practical to document these issues


### 2022-11-29

**rubo2** 00:18
i agree. although we hit that problem, it's easier and more practical to document it than pulling ssz to el. and it sticks to the general design

**bridge-bot** 00:41
<etan_status> howso more practical?

should smart contracts / other applications use hex proofs or ssz proofs for verifying tx / withdrawals?

CL has difficulty providing proofs of either kind as it lacks tx index and may have split block storage, so if answer is SSZ the EL would likely need to compute proofs

if answer is hex proof, do we want to allow recovering EL block header from CL ExecutionPayloadHeader? doing so could eliminate eth_getBlockByRoot request in EL light client, and could eliminate fetching block header step when EL is driven by CL light client

if we want that, should we just include the two hex roots into the ExecutionPayloadHeader (in addition to the existing SSZ roots)? CL cannot be expected to always having easy way to reproduce the hex trie roots in split block storage case if it tosses tx / withdrawals data. Could request it via eth_getBlockByRoot but that adds load to the same bus that handles validator duties via engine_getPayload / fork choice etc. If we don’t want that, will that be the case in the future as well?

**potuz** 01:10
Why do we want the CL to be involved in providing these proofs? isn't the EL the natural place to provide proofs to smart contracts?

**bridge-bot** 01:17
<etan_status> If its an SSZ proof, that would need EL to track the SSZ roots (and SSZ withdrawal objects).

If its a hex proof, sure EL can do it.

**bridge-bot** 01:25
<etan_status> And CL provides ExecutionPayloadHeader to light client as starting point. That one currently only includes the SSZ roots. So, to verify any hex proofs re tx / withdrawals, need the hex root as well :-) Currently, lc hits the node once more to fetch the EL block header as well if it wants to verify those. its the less important use case though, but still one impacted by this

**mynervini** 11:20
Is anyone aware of a spec or general purpose description of computing the merkle proof for beacon state fields? or specifically for the light client fields `current_sync_committee`, `next_sync_committee` and `finalized_checkpoint.root`
I am seeking a reference for the LC full node implementation in teku
https://github.com/ethereum/consensus-specs/blob/dev/specs/altair/light-client/full-node.md#compute_merkle_proof_for_state

**etan_status** 11:41
Spec: https://github.com/ethereum/consensus-specs/blob/dev/ssz/merkle-proofs.md#merkle-multiproofs

Nim impl: https://github.com/status-im/nim-ssz-serialization/blob/639758dbd9a5f3e75a15449ddf80d6fd1cfa585e/ssz_serialization/merkleization.nim#L1404

**mynervini** 11:50
Exactly what I needed, thanks!


### 2022-11-30

**mynervini** 14:43
Question on this part of the LC spec: https://github.com/ethereum/consensus-specs/blob/dev/specs/altair/light-client/full-node.md#create_light_client_bootstrap
Given that `hash_tree_root(state) != state.latest_block_header.state_root`, what exactly is `state.latest_block_header.state_root` referring to or used for?
Edit: is it the state root we expect from applying the latest block to `state`?

**bridge-bot** 14:57
<etan_status> it is hash_tree_root() of the BeaconState after applying the corresponding BeaconBlock

**bridge-bot** 14:57
<etan_status> it is not the EL block header state_root, but instead the CL BeaconState root

**ralexstokes** 15:03
the state root is set in `process_slot` where the state root of the state after applying the previous block (which the `latest_block_header` corresponds to) is written to that location, see code here: https://github.com/ethereum/consensus-specs/blob/dev/specs/phase0/beacon-chain.md#beacon-chain-state-transition-function

**ralexstokes** 15:04
there is a circular dependency so the state root has to be written after updating the state

**mynervini** 15:39
<@539495253418180618> I think I see.. but in this case, does this indicate that the most recent `BeaconState` always has `state.latest_block.header.state_root == Bytes32()` ? as you would only update `latest_block_header.state_root` on application of the _next_ block

**ralexstokes** 15:43
it is "cleared" for each block -- see here: https://github.com/ethereum/consensus-specs/blob/dev/specs/phase0/beacon-chain.md#block-header -- and then at the start of the next slot (regardless of block!) you insert the correct state root

**ralexstokes** 15:43
this is done so that the state/block roots that are written to the history accumulator are correct

**ralexstokes** 15:44
(see the rest of `process_slot`)

**mynervini** 16:00
I see.. another way to say it is, for the `state` at slot `n` the `state.latest_block_header`  corresponds to the block with slot `n-1`, and `state.latest_block_header.state_root` is correctly set to `hash_tree_root(state)` only after receiving some block with slot `x > n`?

**ralexstokes** 16:07
the `latest_block_header` is for the block at slot `n` (or the last block, whenever that was) -- the only thing missing is the state root bc you can't compute the state root if you need the state root (the circular dep here)

**mynervini** 16:09
Ah okay right, and the state root will be set on the next call to `process_slot`, which should be when receiving a block with slot `> n`


### 2022-12-05

**etan_status** 18:05
If EL wants to stick with hex roots, and CL wants to stick with SSZ roots, anything against exporting the hex roots as part of `engine_getPayload`, beside it being "ugly"?
This way, EL block header can be reconstructed from CL `ExecutionPayloadHeader`, and there would be no awkwardness for LC that wants to do tx or withdrawal proof verification.


### 2022-12-11

**etan_status** 23:53
Submitted PR for including `ExecutionPayloadHeader` as part of light client data from Capella onwards here:
https://github.com/ethereum/consensus-specs/pull/3151 (filter to look at only the last commit of the chain)


### 2022-12-15

**geemo_candama** 21:55
To facilitate the `LightClientUpdatesByRange` request should full nodes store the best derivable `LightClientUpdate` (according to `is_better_update`) for each sync committee period?

**etan_status** 22:14
yes — see https://github.com/ethereum/consensus-specs/blob/dev/specs/altair/light-client/full-node.md#create_light_client_update
[attachment: image.png]

**geemo_candama** 22:21
<@881905303011086387> Ahh I guess I missed that part. Thanks!


### 2022-12-26

**bridge-bot** 13:50
<seunlanlege> Hello everyone, I'm currently working on an on-chain ethereum light client.

I have a question about `beacon_state.block_roots`, the specification seems to allude that this structure is a map of `slot_number` to `block_root`. Is that the correct assumption?

**bridge-bot** 17:40
<etan_status> yes, but it only goes back 8192 blocks. there is another field for history

**bridge-bot** 17:41
<etan_status> * 8192 slots

**bridge-bot** 18:15
<seunlanlege> Appreciate the response ser

**bridge-bot** 18:16
<seunlanlege> I'm aware of the limit

**bridge-bot** 18:16
<seunlanlege> The other field is the historical block roots list

**bridge-bot** 18:17
<seunlanlege> Which itself is a list of the root hash of every block_roots

**bridge-bot** 18:18
<seunlanlege> Has any one perchance seen an implementation of the ssz Merkle multi-proof in the wild?

**bridge-bot** 18:23
<etan_status> https://github.com/status-im/nim-ssz-serialization

**bridge-bot** 18:23
<etan_status> > <etan_status>  it also includes state_root list in the historical roots. (re @seunlanlege: Which itself is a list of the root hash of every block_roots)

**bridge-bot** 18:24
<seunlanlege>
[attachment: file_1.webp]

**bridge-bot** 18:24
<seunlanlege> > <seunlanlege>  Must've missed this, how ser.  🙏🏾 (re @etan_status: it also includes state_root list in the historical roots.)


### 2023-01-02

**gregnagy** 12:20
Is there a canonical list of light client implementations and approaches?

What I have found so far
- eth2/consensus LC based: https://github.com/ethereum/consensus-specs/tree/dev/specs/altair/light-client
  - https://github.com/lightclients/kevlar
  - https://github.com/a16z/helios
  - https://github.com/ChainSafe/lodestar/tree/unstable/packages/light-client
- LES based light clients and ultra light clients
  - I haven't found any specific client that implements this 
  - Afaik this is broken since the merge 
  - this model has issues around incentives/compensations — why would a node spend resources to serve these requests 
- p2p based solution aka portal network 
  - My understanding is that it's still very much in research state 
  - https://nimbus.team/docs/fluffy.html
  - https://github.com/ethereum/trin
  - https://github.com/ethereumjs/ultralight

Are there any other categories that I am missing? 
Is there any official documentation about these efforts? (If not would it make sense to put effort into creating one?)
https://ethereum.org/en/developers/docs/nodes-and-clients/#light-node - I have read this page, helped understanding the very basics but after that it took me bit of time to understand how these releate to each other.

**macmacmacprime** 15:43
might be useful to track how other ecosystems are approaching this as well: https://github.com/bitcoin/bitcoin/issues/11863

**gregnagy** 18:14
thanks for the tip. My head is already spinning but makes sense 🙂


### 2023-01-05

**etan_status** 00:01
there is http://www.lightclients.xyz <@578356786889752586> maintains it

**etan_status** 00:03
<@425572898787426305> I have visualized the different approaches for ssz vs hex roots. did I miss anything?
[attachment: elroots.pdf]

**philngo** 00:42
It's a curation of what I currently am aware of alongside what other community members here have presented or passed forward. If I'm missing anything that you're aware of or if there can be improvements made, please let me know <@894929546590163024> , thanks! 🙂

**gregnagy** 08:31
Ooo... This is amazing! Itt would have saved a lot of time for me. But when I started my research it didn’t load for some reason and then I forgot to check back on it

**bridge-bot** 09:03
<etan_status> yeah its a bit buggy, it works with http instead of https and with www

**bridge-bot** 15:53
<seunlanlege> Hey guys, I wrote an ethereum beacon chain light client specification for IBC:


https://twitter.com/seunlanlege/status/1611027062671740928

**bridge-bot** 16:09
<seunlanlege> Hey guys, I worte an ethereum beacon chain light client specification for IBC:

https://twitter.com/seunlanlege/status/1611027062671740928


### 2023-01-09

**m.kalinin** 12:37
Looks good to me! 👍  sorry for late response, just got back from vacation and catching up


### 2023-01-10

**mynervini** 15:40
Question regarding https://github.com/ethereum/beacon-APIs/pull/287
Given it modifies the altair definition, what is the upgrade process for CL clients that have the current definition implemented?
E.g. what is the impact if the client differs from the updated spec for some time?

**etan_status** 15:45
– SSZ format remains same, including the SSZ root
– JSON format gets an additional `{beacon: ...}` wrapper around the headers. The JSON format is not yet part of a tagged `beacon-APIs` release.
– The `{beacon: ...}` wrapper is part of the LC data upgrade that extends with execution data (https://github.com/ethereum/consensus-specs/pull/3151)
   So, the change to the wrapper would need to be done eventually anyway (latest with Capella).
– Doing the change also in the Altair logic means that https://github.com/ethereum/consensus-specs/pull/3150 is not required anymore, so saves on complexity longterm.

Personally, think could just yolo this one before adoption is too widespread to change this.
Database formats remain same. SSZ gossip remains same. It is just the JSON that has a change.

**etan_status** 15:46
<@415109946682769408>


### 2023-01-11

**dapplion** 00:08
Could you detail the benefits of merging this pre-emptive data structure VS just doing it latter once beacon + execution headers coexist in updates?

**etan_status** 00:20
Avoids unnecessary code complexity (e.g., #3150 in the spec). 
Simplifies client logic (beacon slot is always inside `{beacon: ...}` wrapper regardless of downloaded data version).
Light client data rollout is still relatively tiny, so change should not be too disruptive.
The actual change of updating logic to deal with the `{beacon: ...}` wrapper is needed anyway (latest when the beacon + execution headers coexist) so there is no wasted work


### 2023-01-12

**etan_status** 18:05
https://github.com/ethereum/consensus-specs/pull/3151
Capella / EIP4844 libp2p gossip updates

**geemo_candama** 20:22
It's not clear to me what `update.finalized_header` and `update.finality_branch` should be when `create_light_client_update` is called with finalized_block  == None . Could someone clear this up for me? Thanks

**etan_status** 20:24
both of those members will be filled with zeroes in that case.
it can happen, for example if you do a checkpoint sync, then the first couple blocks in your DB will point to finalized states that are before your checkpoint.

**geemo_candama** 20:30
Why wouldn't you set them to None and have the finalized_header and finality_branch fields of LightClientUpdate be optional?

**etan_status** 20:31
SSZ does not have the concept of optional fields, so on the wire it needs to be present.
as this is just for an edge case, there is not too much overall saving, and the choice was to just use the same type in either case

**etan_status** 20:31
also, it has the neat property that you can convert LightClientOptimisticUpdate to LightClientFinalityUpdate to LightClientUpdate by just filling the rest with zeroes, and then processing the same logic. reduces code size

**geemo_candama** 20:32
Ohh that makes sense thank you


### 2023-01-13

**nashatyrev** 13:04
You can actually use `Union[null, FieldType]`  to represent `Optional`

**nashatyrev** 13:05
But it looks more like a workaround TBH

**etan_status** 13:19
Unions are not too well supported among SSZ implementations, and are not currently used anywhere across core Ethereum

**mynervini** 18:12
<@881905303011086387> why is the SSZ format unaffected? if we serialize `LightClientUpdate`  per  https://github.com/ethereum/beacon-APIs/blob/master/apis/beacon/light_client/updates.yaml#L37 which will contain `LightClientHeader`

**mynervini** 18:13
separate question, how commonly is the SSZ response used over JSON?

**etan_status** 18:30
When the entire object is fixed-size, SSZ will simply send each field in sequence.
As for `hash_tree_root()`, because the extra container only has a single item, there is no extra tree layers being generated, so root is the same.

**etan_status** 18:32
SSZ is the only format used on libp2p, and is also recommended on REST in any situation, as the response size is much smaller.
the JSON format is used when easy access from JavaScript is needed, and for developers to better investigate issues.
On REST, you can select SSZ format with a HTTP `Accept` header

**etan_status** 18:33
Note that for the `/events` stream, only JSON is supported due to limitation with HTTP Server sent events

**etan_status** 18:33
At least for Nimbus, `/events` encoding was bugged until yesterday, so I doubt anyone was using that one yet

**mynervini** 18:44
ah makes sense, after the change the object is still the same on the wire
good to know re: SSZ benefits in REST
thanks!

**etan_status** 18:47
Exactly. SSZ doesn't encode the structure itself, just the content

**etan_status** 18:48
JSON is very poor for compressing all those sha256 hashes. it sends them as a hex string on the wire, needing 2 characters for each byte of data

**etan_status** 19:31
BTW: For the light server you will also need the two topics here:
https://github.com/ethereum/beacon-APIs/blob/master/apis/eventstream/index.yaml

**etan_status** 19:32
And sorry for the noise with the `beacon` wrapper while you are implementing it. Hope it's not too painful

**mynervini** 21:26
thanks I must have missed these. when are they consumed?

**mynervini** 21:27
no worries, should be easy to change 🙂

**etan_status** 21:40
just an alternative to polling. e.g., a wallet could use this endpoint to stay up to date w.r.t. latest header

**etan_status** 21:40
also useful in case you don't want to miss intermediate headers


### 2023-01-16

**etan_status** 17:28
https://github.com/ethereum/consensus-specs/pull/3151
anyone objected to merging this as capella light client format? adds `ExecutionPayloadHeader` fields into the `LightClientHeader` struct

Nimbus implementation https://github.com/status-im/nimbus-eth2/pull/4514 (~600 loc)

As usual with light client data serving, it is not required to have this implemented by launch. What would be nice is, that if you have altair implemented but not the capella format, to consider stopping gossip on the capella LC topics (to prevent conflicting data format from descoring each other)


### 2023-01-17

**mynervini** 11:22
what are use cases that currently depend on `eth_getProof` and now would leverage the  `ExecutionPayloadHeader`?

**etan_status** 11:42
e.g., wallets could verify that the balance being shown has not been tampered with by the web3 API provider.
or, IoT device could verify that remote has a specific NFT on their wallet, for example, access control (they could just send proof)
or, Portal network can provide end-to-end proofs now instead of just execution proofs.
https://www.youtube.com/watch?v=ZHNrAXf3RDE (some use cases here)


### 2023-01-18

**domwoe** 09:20
Hey - we're looking for teams interested in exploring an ETH light client implementation on the Internet Computer (IC). Smart contracts (Canisters) on the IC are WASM modules, so Rust implementations (like Helios) could provide a good starting point. Canisters can also do HTTP calls (e.g. to RPC endpoints) and can do scheduled calls, hence there's room to explore solution with and without relayers. 
https://github.com/dfinity/grant-rfps/issues/25

**etan_status** 12:05
Sounds interesting (and am also Zurich based)

**domwoe** 12:42
You should come for lunch soon!


### 2023-01-19

**etan_status** 15:17
for light client testing, on the Capella devnets:
```sh
curl 'http://127.0.0.1:5052/eth/v1/events?topics=light_client_optimistic_update'
```
should change the stream to `capella` format from `CAPELLA_FORK_EPOCH` onward. 
I think nimbus and lodestar only for now


### 2023-01-23

**uink45** 08:05
Hey <@881905303011086387>, I am not sure if there has been discussions in the past about using the beacon chain light client to drive the EL during initial syncing. Is there a specification or documentation that has shared regarding this?

**uink45** 08:07
Also, regarding the implementation of sync protocol in the Nimbus client, what changes were needed to be made to the API endpoints to allow the light client to connect to the EL client? Source: https://nimbus.guide/el-light-client.html

**etan_status** 08:34
You can use `--sync-light-client` to automatically have nimbus-eth2 pass the light client head to the EL while main sync is behind.
`--trusted-block-root` can be used to give it a recent block root (for bootstrap endpoint).

**etan_status** 08:36
It's just using standard `engine` API (`engine_newPayload` / `engine_forkchoiceUpdated`)

**uink45** 08:42
Right thanks! Also, could any implementation of sync protocol work with the engine API? As in, does the sync protocol need to be integrated with the beacon node or can it be decoupled so that you only need to run the light client and EL client? (Assuming the light client protocol is getting data through the Libp2p protocol.)

**etan_status** 08:54
that's what `nimbus_light_client` is doing (instead of `nimbus_beacon_node`) —— that's the link you shared


### 2023-01-24

**etan_status** 13:58
Notes from light client session at Capella Interop: https://notes.status.im/s/z6Cyig30g


### 2023-01-25

**claravanstaden** 06:11
https://prestwich.substack.com/p/altair?utm_source=substack&utm_medium=email&utm_content=new-from-twitter-with-post Any thoughts on this? Building a bridge using the Altair sync protocol and this raises some worrying points.

**seunlanlege** 06:30
It's pretty clear that the eth core team doesn't like bridges

**seunlanlege** 06:31
Otherwise they'd have added misbehaviour detection and slashing mechanics to the sync committee

**sproul** 09:13
IMO we should make sync committee messages slashable in a future hard fork. I think <@881905303011086387> had a PR for this but I can’t find it.

(I’m also in favour of making aggregate attestations slashable to help prevent fork choice view splits, but that’s another story).

**pawandhananjay** 09:16
I think this is the branch https://github.com/etan-status/consensus-specs/commit/lc-slashing

**etan_status** 09:22
We literally discussed this yesterday.  From the scope, slashing is probably an E-fork thing (the one after Deneb/Cancun (EIP4844))

**sproul** 09:23
Brilliant! I'm sorry I couldn't be there

**etan_status** 09:23
Meeting notes here

**claravanstaden** 09:32
Thanks <@881905303011086387> ! From a perspective of a bridge, I'm wondering if making sync committee messages slashable would make a significant difference in securing the light client? Ie if the max slashable amount for a sync committee is 512 x 32 ETH = 16 384 ETH = around $25 million, so if the bridge holds a larger value the light client protocol would no longer serve as an effective deterrent? That is also assuming the full validator balance is slashable (ie slashing penalty could be less, like 1ETH).

**seunlanlege** 10:11
If slashing is implemented, then with a challenge window you can detect equivocation and report that to the beacon chain (see https://medium.com/composable-finance/trustless-bridging-ii-byzantine-fault-tolerance-591e8b2d196e). 


If it's a data withholding attack then you'll need need an emergency shut down button (All bridges should have this)

**ralexstokes** 12:49
you don't need _slashing_ per se, you can track equivocations in the bridge and just handle the logic there

**ralexstokes** 12:49
we would have to answer what happens when the entire committee is corrupted but that is a different question

**ralexstokes** 12:50
the current protocol has an honest majority assumption and the only way to get around this is some kind of fault proof of the entire ethereum protocol

**etan_status** 12:59
For high value use cases, you could still combine this with existing security methods, e.g., a multisig.
A multisig takeover would no longer be solely sufficient to take-over the bridge, you would also have to identify and take over a supermajority of sync committee members.

Furthermore, you could require the bridge operators that can submit light client data to lock an additional stake (flexible amount), that can be made subject to additional slashing in case of abusing the protocol. As in, submitting sync committee slashing evidence would also slash that additional stake. The bridge operators would have to cross-check the sync committee messages against a locally fully validated node.

**seunlanlege** 13:01
If there's no repercussions for misbehaviour, then we're indirectly incentivizing malicious behaviour

**seunlanlege** 13:01
They only need to succeed once

**musnit** 13:08
Problem with these kinda hybrid solutions though is that although the bridge becomes more secure against fraud, it gets less secure against censorship/being shut down since the multi-sig likely gets control over availability of the bridge.

**musnit** 13:10
Isn't there also an issue where there is no equivocation to track/detect, ie, the sync committee just produces a single fraudulent block header (with no valid header, and so no equivocation to detect) and intentionally disregards their Ethereum duties to fool the bridge?

**musnit** 13:12
I suppose at least with slashing for fraudulent blocks, if there's then a valid sync committee in a later block, then that slashing and fraudulent block can be proven to the light client even when the slashing is not related to equivocation

**musnit** 13:13
Though latency to finality on the light client becomes much worse now, since it needs to wait for some additional future block to detect potential future slashing

**musnit** 13:13
(and ofc there's the risk of a compromised sync committee over multiple blocks, so the proof-of-slash is hidden from the light client longer term by the sync committees)

**etan_status** 13:14
Yeah, I was running into the same issue when sketching up a slashing mechanism. If the entire committee ever only signs a single block, and that is not part of the history, then it is not possible to punish. However, the entire committee will forfeit the entire sync committee rewards (and will also additional leak about the equal amount by missing their duties).

**etan_status** 13:14
Yes, but the new sync contribution is created by a new sync committee, so you can't really deduce which one is the incorrect one

**musnit** 13:15
unless there's a contract on-chain that can verify and incentivize fraud 😛

**musnit** 13:15
so, incentivize committees to collude after they've been created, rather than before

**musnit** 13:15
but honest majority assumption is a lot stronger over multiple blocks, so safer to rely on in that case

**etan_status** 13:16
Yes, sure, the bridge could decide to only act if it receives multiple compatible sync contributions per period

**etan_status** 13:16
Like, if you only ever receive a single contribution during a day, assume something is fishy and go into failsafe mode

**etan_status** 13:17
Overall, I'm just saying, the current protocol is not yet optimal, the slashing will not make it optimal, but it still makes sense to gradually increase security and usability.
For now, hybrid use case still beats the plain multisig on security, but doesn't improve on censorship.

**musnit** 13:38
would it not be safe to assume that if:
 - first sync contribution is created
 - no other later sync contribution contains evidence that the first contribution was slashed
 - some amount of time has passed

then the first contribution is valid?

**etan_status** 13:43
The sync committee can always just go completely rogue and sign a malicious chain during all 8192 slots. As long as they only sign a single chain, they can't be slashed.

**etan_status** 13:44
As in, operating a validator that is synced to a wrong chain is not slashable in Ethereum. Only contradicting oneselves is

**musnit** 13:44
yeah, so then "some amount of time" in the above example needs to be really long, ie, days/weeks, so in practice it doesn't really work

**musnit** 13:45
ah i think the above example also assume that this could become slashable

**etan_status** 13:47
Yeah, right now, validators can't be slashed for just syncing to the wrong head (e.g., malicious checkpoint).
You are asking for making that concept stricter overall in the context of sync committee duties

**musnit** 13:48
slashing on a single fraudulent block sounds nontrivial though, since it'd require the slashing system to understand the EVM state and state transition logic too

**etan_status** 13:48
Yeah, would prefer to split those two kinds of slashing. First, focus on the slashings that follow the same concept of only slashing on self-contradiction, but still allowing syncs to incorrect head.

**seunlanlege** 13:51
Aka data withholding attack

**musnit** 13:51
yeah - actually maybe incorrect-head slashing wouldn't be too challenging to add a slashing condition for later since it would just require comparing the sync-committee head to the real consensus head

**seunlanlege** 13:54
Slashing won't make it better, but it will at least prevent equivocation

**musnit** 13:54
yeah but the emergency shutdown solution for a data withholding attack introducing a griefing vector, unless you can prove the data withholding through a full consensus proof rather than a sync committee proof, to slash false alarms?

**seunlanlege** 13:55
Emergency shutdown should be done with some sort of admin keys

**seunlanlege** 13:55
Because there's literally no proof for it

**musnit** 13:56
meh

**seunlanlege** 13:56
Maybe if data availability proofs is introduced to the sync committee

**seunlanlege** 13:56
Then it becomes impossible for data withholding attacks

**musnit** 13:56
yeah but you could prove a false alarm by proving correct chain after the shutdown

**seunlanlege** 13:57
How do you prove that the data is available for this "correct" chain

**seunlanlege** 13:57
It's not elegant, but it'll save billions of dollars

**musnit** 13:59
yeah you'd maybe fallback to a true PoS light client proof rather than altair sync committee proof for this. Or tbh even just governance/vote to prove false alarm could be an improvement *(this could then allow anyone to emergency shutdown, for a price/stake that they risk to the false alarm governance)*

**seunlanlege** 14:00
Not everyone should be able to initiate shutdown

**seunlanlege** 14:01
Just admins

**seunlanlege** 14:01
Maybe we can add data availability proofs to sync committee <@881905303011086387> ?

**seunlanlege** 14:02
EIP-4848 should be deployed before the e-fork right?

**seunlanlege** 14:03
That and slashing and we have a really good bridge support

**seunlanlege** 14:03
L2s will need this as well

**etan_status** 14:05
EIP-4884 is D-fork

**etan_status** 14:06
Yes, slashing will need exhaustive testing, slashing protection, and thorough reviews, but EIP-4884 is already more advanced (going through devnets already). So, slashing would be the one after, to not delay EIP-4884

**ncitron** 15:32
Would slashing even be that useful since you can only slash members of the sync committee, which are relatively few? The sync committee only represents ~16k ETH, so if hacking a LC bridge yields more than $30M or so, it's advantageous to slash yourself.

**seunlanlege** 15:43
Here's a better way to think about it, There's only 2 ways the sync committee can misbehave. They double sign (equivocation), or data withholding.

In the first case, double signing is very easily detectable. You present a light client with two headers that have the same height but two different hashes and valid signatures for both. You can dis-incentivise this behaviour by allowing anyone report this equivocation back to the beacon chain.

In the second case, it's unfortunately undetectable in the cryptographic sense. Unless we add data availability commitments to sync committee.

**ncitron** 15:44
Isn't there a third case where you sign an invalid block? This can't be detected

**seunlanlege** 15:45
that's still data withholding

**seunlanlege** 15:45
because you can't gossip that block to full nodes, they'd reject it and slash you

**ncitron** 15:46
Yeah exactly, so in this case you can wreck a bridge

**ncitron** 15:46
At the cost of 30M if u slash for this offense

**seunlanlege** 15:46
Yeah for sure, the stop gap for that is admin keys that detect data withholding attacks and freeze the bridge

**seunlanlege** 15:47
But ideally, this would be prevented by the ethereum protocol itself by forcing sync committee commit to the full block data

**ncitron** 15:49
How can you enforce that beyond slashing or some (not very feasible) zk stuff

**seunlanlege** 15:49
Enforce data availability?

**seunlanlege** 15:50
beyond committing to the data, there's nothing much that can be done

**seunlanlege** 15:50
data commitments won't be zk, it'll still be the same 2d erasure coded, kzg commitments eip-4844 already uses

**ncitron** 15:52
Oh I just meant zk to provide a proof that each state transition is valid which is obviously not feasible

**seunlanlege** 15:53
yeah that's super far out


### 2023-01-26

**uink45** 05:20
Hey <@881905303011086387>, in the following function, if `store.best_valid_update.finalized_header` is being set to `store.best_valid_update.attested_header`, then wouldn't `store.best_valid_update.finality_branch` need to be modified as well so the proof corresponds to `store.best_valid_update.attested_header`? Function:
```
def process_light_client_store_force_update(store: LightClientStore, current_slot: Slot) -> None:
    if (
        current_slot > store.finalized_header.beacon.slot + UPDATE_TIMEOUT
        and store.best_valid_update is not None
    ):
        # Forced best update when the update timeout has elapsed.
        # Because the apply logic waits for `finalized_header.beacon.slot` to indicate sync committee finality,
        # the `attested_header` may be treated as `finalized_header` in extended periods of non-finality
        # to guarantee progression into later sync committee periods according to `is_better_update`.
        if store.best_valid_update.finalized_header.beacon.slot <= store.finalized_header.beacon.slot:
            store.best_valid_update.finalized_header = store.best_valid_update.attested_header
        apply_light_client_update(store, store.best_valid_update)
        store.best_valid_update = None
```

**etan_status** 08:26
In theory, yes, but `apply_light_client_update` doesn't look at `finality_branch`, and the `best_valid_update` is deleted after applying it

**etan_status** 08:27
There are folks exploring that, actually, wouldn't dismiss it as unfeasible yet

**etan_status** 16:22
https://github.com/ethereum/beacon-APIs/pull/293
beacon-APIs updated for Capella light client endpoints


### 2023-01-28

**uink45** 02:33
In the case where the sync committee produces a single fraudulent block header for a particular slot, assuming the block proposer is honest, would they not accept the fraudulent sync committee contributions? And, even if the block proposer is not honest, then by including those contributions then the network will reject the proposed block because when they process the `sync_aggregate` they will be unable to reconstruct the signing root that the malicious sync committee produced (the network will need the fraudulent block header in its head state)?

**uink45** 02:38
I was also wondering about the case where an application requests the `finality_branch` in order to check if the light client has stored `finalised_header` that has been part of the Beacon Node's state, however, if the `finality_branch` is different then it won't be able to verify that.

**etan_status** 09:28
The sync committee does not produce block headers. Its members signs CL block roots.
An honest block proposer builds on top of a fully validated chain, so can only include sync contributions signing the (validated) parent block.
The state transition function rejects blocks that do not follow validity requirements.

The attacks discussed here are about sync committee signing blocks that are not part of the canonical chain, with signatures that are never included onto the canonical chain.
A light client cannot distinguish such malicious signatures from canonical ones.

As far as the light client libp2p endpoints are concerned, they sort of suffer from the same issue, as they track the best update found so far. There may be an update that ranks better than the best canonical one. However, the full node specification contains language forbidding providing or propagating any updates that are not part of the canonical chain as selected by fork choice.

**etan_status** 09:30
The `finality_branch` is not included in `LightClientStore`. How can an application request it?
There are cases where `store.finalized_header` does not match `post_state(store.optimistic_header).finalized_checkpoints.root`, btw.
Namely, after initial bootstrap and after manual override through force update, `store.finalized_header` will match `store.optimistic_header`,

**etan_status** 09:31
Or, also, after a re-org. `store.finalized_header.slot` will always increase, but `block(post_state(store.optimistic_header).finalized_checkpoints.root).slot` can decrease.

**uink45** 09:31
Right, however, if a sync committee wanted to sign a fraudulent block header (assuming all members are malicious), they would need to agree on which fraudulent block header they want to sign. They would all need to have the fraudulent block header in their storage in order to generate its hash tree root before signing it.

**etan_status** 09:34
Sure, if they are malicious, they can just make up some own chain, sign it, and distribute those signed messages to clients (who will then switch to the malicious chain).
The libp2p network, and honest REST servers won't serve those malicious messages, but they could be produced and distributed out of band.

**uink45** 09:34
Right that makes sense!

**etan_status** 12:02
btw, tested and fixed Nimbus for capella support. If you want to play with it on devnets, image shows sample format. 
Pass custom config directory from current https://github.com/ethpandaops/withdrawals-testnet as `--network` (many of those are short-lived).
[attachment: image.png]

**etan_status** 12:03
(with caveat that the `transactions_root` and `withdrawals_root` are incompatible with the ones in EL block header. See <#779922457631916064> discussion)

**ncitron** 21:58
Hi all! I've opened a PR to the execution-apis repo detailing a new RPC method that will make it more efficient for light clients to prove a transaction receipt's correctness. Would appreciate any feedback.
https://github.com/ethereum/execution-apis/pull/372

**etan_status** 22:02
There are ongoing discussions to change `receiptsRoot` from a Merkle-Patricia trie to an SSZ tree with Deneb/Cancun (the next hard fork).
Would be great to standardize after that conversion hits.

**ncitron** 22:04
Oh interesting. Why use ssz trees? It feels a bit weird given everything else on the execution layer is an mpt

**etan_status** 22:06
The idea is to get rid of all the MPTs (except `state` which will move to a verkle trie over time).

**etan_status** 22:06
See <#779922457631916064>

**etan_status** 22:07
SSZ trees are easier to prove, and easier to verify (e.g., in a zk circuit)

**etan_status** 22:12
It also eliminates the disparity between CL `ExecutionPayload` and EL block structure

**ncitron** 22:12
Makes sense. I'll add a comment to the PR to mention this. Agree it's better to wait until those changes land.


### 2023-02-02

**etan_status** 21:46
I have created EIP-6404 to track the migration to SSZ.
https://ethereum-magicians.org/t/eip-6404-ssz-transactions-receipts-and-withdrawals/12783
It should still be compatible with the concept of a receipt proof. Do you need the `transaction_hashes_root` that I'm proposing in the EIP, or does it work without that?

**ncitron** 23:16
Yeah this would work. I don't actually need the tx hash root, since the tx list is already in the execution payload so its easy to fetch those. Could be useful to potentially reduce network usage though, since then I may be able to just download the payload header.

**bridge-bot** 23:19
<etan_status> the tx hash_tree_root from the execution payload is not the same as the tx_hash that you pass to eth_getReceipt

**bridge-bot** 23:24
<etan_status> or, you using keccak256(transaction)? that works, as long as you download full blocks (in which case, obviously, you can recompute it).

but I guess the idea of eth_getReceiptsProof is to not need full blocks anymore


### 2023-02-04

**evan8168** 12:37
woah this was super helpful. trying to figure out the current state of light client development is very hard. i have searched for hours over many days to build an understanding of what is going on.

**evan8168** 12:39
once i understood that nimus/fluffy is taking a totally different approach to helios it started to make a little more sense


### 2023-02-05

**mynervini** 17:19
Question around the spec for light client updates:

> Full nodes SHOULD provide the best derivable LightClientUpdate (according to is_better_update) for each sync committee period covering any epochs in range [max(ALTAIR_FORK_EPOCH, current_epoch - MIN_EPOCHS_FOR_BLOCK_REQUESTS), current_epoch] where current_epoch is defined by the current wall-clock time.

Does this mean strictly that nodes which provide some other LightClientUpdate for a sync committee period (i.e. one that is not the best according to `is_better_update`)  are incorrect? does it compromise the protocol to provide a different update?

**mynervini** 17:20
the context is that I don't see a way to track historic LightClientUpdates other than implementing a cache over the retention period (and I see similar discussion from other clients in the history of this channel), but as an approximation of the functionality for testing I thought whether we can implement any other update first, e.g. returning the LCU corresponding to the first slot of the period

in that implementation it suffices to read the beacon state for that slot, rather than build a cache


### 2023-02-06

**etan_status** 09:30
It is a `SHOULD`, not a `MUST`, and totally alright to provide this on a best effort basis if the absolute best one is unavailable, either because the node was checkpoint-synced after the best block already passed, or also for reasons as you are describing where the node doesn't have an effective way to recompute it.

As for the security of the protocol, please ensure that you only include `LightClientUpdate` attesting to a block on the current canonical chain according to fork choice. `LightClientUpdate` from non-canonical branches need to be filtered out even if they rank better in `is_better_update`.


### 2023-02-07

**g11tech** 07:07
<@881905303011086387> for the capella types, how is the type determined: 
1. LightClientBootstrap via header.becon.slot
2. LightClientUpdate via attestedHeader.beacon.slot or signatureSlot
3. LightClientFinalityUpdate via attestedHeader.beacon.slot or signatureSlot
4. LightClientOptimisticUpdate via attestedHeader.beacon.slot or signatureSlot
?

**g11tech** 07:22
another problem on fork boundaries, for lets say LightClientUpdate/LightClientFinalityUpdate, where attestedHeader is capella but finalizedHeader is bellatrix

**g11tech** 07:24
should the update be skipped in case the headers + signature slot don't lie in the same epoch?

**uink45** 07:25
Hey <@792822129019584562>, in that case, the `finalized_header` will need need to be upgraded using the function `upgrade_lc_update_to_capella` or `upgrade_lc_header_to_capella` before processing it. This is described in the `fork.md` document contained in: https://github.com/ethereum/consensus-specs/blob/dev/specs/capella/light-client/fork.md

**g11tech** 07:26
ok similar thing on the deneb fork boundary?

**g11tech** 07:26
before processing you mean before forming the LightClientUpdate object?

**g11tech** 07:27
Question really is can LightClientUpdate has different fork objects for attested and finalized?

**uink45** 07:27
Yeah that has also been described for  `eip4844`: https://github.com/ethereum/consensus-specs/blob/dev/specs/eip4844/light-client/fork.md

**g11tech** 07:28
processing part is understood thanks 👍 , to form and transmit these objects,(LightClientUpdate/FinalityUpdate) finalizedHeader should also be upgraded then right?

**g11tech** 07:30
which basically leads to this question as well

**uink45** 07:31
So I think before processing any of the type of updates (either `LightClientUpdate`, `LightFinalityUpdate`, or `LightClientOptimisticUpdate`) they would need to supplied to the relevant upgrader functions before processing the data.

**uink45** 07:34
In the pyspec tests, the data contained an additional field called `update_fork_digest` which allowed me to detect which fork type it belongs by recomputing the forkversion. However, I am not sure this data is available through the light client API or over p2p.

**g11tech** 07:34
and when building (even before some store could process them)

 can LightClientUpdate.attestedHeader LightClientUpdate.finalizedHeader be of different forks if they are for e.g. separated by fork boundary?

**g11tech** 07:37
for ssz based objects to be read, 

1. I am not sure if the fork context is available over p2p
2. what determines the fork of lightclientupdate/finality update: signature slot, attested header slot, or finalized slot
3. I am assuming for the ssz objects to be read/written in clean and simple manner: fork of the update will also be fork of the attestedheader/finalizedheader and the objects will need to be upgraded to the same fork if they are of lesser forks at the time object is being build/assembled

**g11tech** 07:38
my expectation for which i need confirmation:

for 1. if its not, it should be made available
for 2 it should be signature slot as its/would be the most ahead
for 3. yes all should be same fork object

**uink45** 07:49
Correct me if I am wrong here <@881905303011086387> , however, according to the specs for full nodes to generate light client data, the function `block_to_light_client_header` is extended for each fork (Capella and Deneb) to allow them to generate the object appropriate to the epoch that corresponds to the `SignedBeaconBlock`. For Capella, the function `block_to_light_client_header` is extended to: https://github.com/ethereum/consensus-specs/blob/dev/specs/eip4844/light-client/full-node.md

**g11tech** 07:53
the up-gradation path for header is clear and not the source of confusion, but the update's fork and its (attested/finalized) header's fork

**g11tech** 07:53
<@881905303011086387> does this assumption sound reasonable?

**etan_status** 12:00
On (1), it is `header.beacon.slot`.
On (2) – (4), it is `attested_header.beacon.slot`.
https://github.com/ethereum/consensus-specs/blob/dev/specs/altair/light-client/p2p-interface.md
This is documented here, e.g.,:
> The gossip ForkDigest-context is determined based on compute_fork_version(compute_epoch_at_slot(finality_update.attested_header.beacon.slot)).

**etan_status** 12:02
Yes, that can happen, and is covered in pytests. You can have updates with finalized in fork A, attested in fork B, and signature in fork C.

**etan_status** 12:04
The `attested_header.slot` determines the overall spec fork that you use for generating the `LightClientXyzUpdate`.
`create_light_client_update` calls that spec fork's `block_to_light_client_header` for both the attested and finalized header.

The upgrade thing is on the client side, when you have a local `LightClientStore` from a later fork, and want to consume existing data based on earlier forks.

**etan_status** 12:10
for 1:
– libp2p Gossip: the Fork Digest is part of the gossip Topic name string.
– libp2p Req/Resp: the Fork Digest context is sent as a prefix: https://github.com/ethereum/consensus-specs/blob/dev/specs/altair/p2p-interface.md#forkdigest-context
– REST SSZ: the Fork Digest is derivable from `Eth-Consensus-Version` HTTP header, in all responses. For `LightClientUpdate` array, it is interleaved with the data.
– REST JSON: the Fork Digest is derivable from various `version` properties

for 2:
– always attested header slot. this is the canonical format exchanged over the network

for 3:
– yes, it is always consistent. If your `LightClientStore` is from a later fork, you can use the `upgrade` helpers to convert older data to be processable with latest `LightClientStore`.

**etan_status** 12:11
Yes, `attested_header.slot` determines the update's fork. While generating the update, you use the `block_to_light_client_header` from that fork, for both attested/finalized updates.

**g11tech** 12:16
ok sounds good! thanks <@881905303011086387> and <@624875260373762069>  🙂 🙏

**etan_status** 12:20
It would be very appreciated if you could submit a PR to `ethereum/consensus-specs` to improve clarity, btw.

**g11tech** 12:22
sounds good 🙂, will PR shortly for the same

**g11tech** 12:23
will pick/copy paste from the above clarifications 😆

**etan_status** 15:01
Capella just hit on the public Zhejiang testnet! 🎉
[attachment: image.png]


### 2023-02-12

**g11tech** 16:37
lodestar also capella lightclient ready! 🚀
[attachment: image.png]

**g11tech** 17:30
available on event stream as well 🎉
[attachment: image.png]


### 2023-02-13

**etan_status** 16:19
nice. be careful with the semi-transparent terminal though. these don't seem to contain secrets, but more meant generally 😉

**g11tech** 16:20
ha ha, i know 😆

**etan_status** 16:21
if it's macos, can hit the space bar after cmd-shift-4 to kill the transparency effect for the screenshot

**g11tech** 16:22
the clarification PR is pending on me, will try sending this week 👍


### 2023-02-18

**g11tech** 14:41
<@881905303011086387> <@624875260373762069> here is the first cut of clarification PR: https://github.com/ethereum/consensus-specs/pull/3259 for your review, hope it makes sense 😆


### 2023-02-20

**etan_status** 07:27
Left some comments


### 2023-02-23

**radekkapka** 15:46
Hi <@881905303011086387> , we briefly discussed light client support in Prysm during the Austria interop. After some discussions within the team, we decided that we are not going to build a light client implementation at the moment. However we do want to support light client in our beacon node. Apart from the specs, are there any more useful resources that I can read to get up to speed?

**etan_status** 15:59
The typical challenges are:
– You have to think of the capella/deneb stuff as overlays on top of a copy of the altair spec.
– Your SSZ library needs support to obtain single-branch merkle proof by GeneralizedIndex. uint64 index is sufficient
– To answer requests, you will have to obtain merkle proof for historic BeaconState. This can be quite challenging, so Lodestar/Nimbus use a caching strategy where we persist those proofs on an ongoing basis so that we don't have to recompute them when requested. That works quite well. Database size discussed here: https://github.com/status-im/nimbus-eth2/blob/stable/beacon_chain/beacon_chain_db_light_client.nim
– Once you have the proofs, next you need to link it up with block processing, to keep track of the `best_update` per sync committee period. there needs to be a way to mark updates ineligible that are not currently selected by fork choice, but on a reorg it becomes eligible again. this is mostly relevant on sync committee period boundaries.
– Also keep in mind, that there may be networks where the sync committee period boundary does not align with the fork schedule, so the database should be flexible enough to support that.
– Once you have the data, there are two network interfaces. libp2p and REST. Both have a push component, and a req/resp component.
– For libp2p, req/resp follows ForkDigest context from altair: https://github.com/ethereum/consensus-specs/blob/dev/specs/altair/p2p-interface.md#forkdigest-context
– For libp2p, gossip encodes ForkDigest into the topic: https://github.com/ethereum/consensus-specs/blob/dev/specs/phase0/p2p-interface.md#topics-and-messages
– For REST, req/resp supports both SSZ and JSON. There is a HTTP header to indicate fork digest: https://github.com/ethereum/beacon-APIs/tree/master/apis/beacon/light_client — on JSON, there is an additional `version` field
– For REST, HTTP SSE only supports JSON: https://github.com/ethereum/beacon-APIs/blob/master/apis/eventstream/index.yaml#L84

**etan_status** 16:00
<@534934855113506836> /<@688748669268132001> re lodestar

**radekkapka** 16:08
wow, very comprehensive answer

**radekkapka** 16:08
thank you

**etan_status** 16:10
np, if you have any questions, feel free to just put them here. With Prysm serving light client data on libp2p, many of the current peer discovery pain points will just vanish. Grateful that you are looking into it 🙂


### 2023-02-25

**dapplion** 06:03
That's a great summary 🙏 <@308223150725005322> IMO between Prysm
1. implementing support at the bn to broadcast and forward lightclient consensus objects
2. Implementing a lightclient "consumer"
Option 1. brings many multiples more of value to the network


### 2023-03-09

**etan_status** 11:11
Portal network specs: https://github.com/ethereum/portal-network-specs/blob/master/beacon-chain/light-client-network.md
<@510413979080720385>

**etan_status** 14:01
Small fix for fork transition: https://github.com/ethereum/consensus-specs/pull/3284


### 2023-03-16

**bridge-bot** 14:10
<seunlanlege> Good day everyone we just open sourced a rust library for proving & verifying ethereum's consensus for light clients

https://vxtwitter.com/PolytopeLabs/status/1636367203661660163

**bridge-bot** 14:15
<etan_status> > <etan_status>  Note that there are also routes for obtaining the LC data directly: https://ethereum.github.io/beacon-APIs/?urls.primaryName=dev#/Beacon/getLightClientUpdatesByRange (re @seunlanlege: Good day everyone we just open sourced a rust library for proving & verifying ethereum's consensus for light clients

https://vxtwitter.com/PolytopeLabs/status/1636367203661660163)

**bridge-bot** 14:16
<seunlanlege> > <seunlanlege>  Ahh, thanks for this (re @etan_status: Note that there are also routes for obtaining the LC data directly: https://ethereum.github.io/beacon-APIs/?urls.primaryName=dev#/Beacon/getLightClientUpdatesByRange)

**bridge-bot** 14:16
<etan_status> > <etan_status>  It's supported in Lodestar and Nimbus beacon-nodes so far, Prysm also mentioned in linked msg that they are willing to add support for those endpoints. (re @Lightclient_bot: <Radek> Hi <@881905303011086387> , we briefly discussed light client support in Prysm during the Austria interop. After some discussions within the team, we decided that we are not going to build a light client implementation at the moment. However we do want to support light client in our beacon node. Apart from the specs, are there any more useful resources that I can read to get up to speed?)


### 2023-03-25

**ch4r10t33r** 12:07
Hello all,  My understanding is that light client support on EL clients was discontinued after Ethereum migrated to PoS. Where can I find more information about the plans for re-introducing light client support in EL nodes? I am researching to make it easier for ERC4337 bundlers nodes to work with light clients for custom tracing. Can anyone in this group please point me towards links on light client support in EL?

**bridge-bot** 13:51
<etan_status> EIP-6404 and so on (#typed-transactions) will allow using merkle proof for transaction, receipt and withdrawal structure fields. For state, there is already eth_getProof, but verkle will modernize this.


### 2023-04-01

**dapplion** 06:52
Who has ban rights on discord?

**ajsutton** 07:47
Banned. Probably best not to reply to spam on the bridge in future as it makes a copy of the original.

**ajsutton** 07:47
You can tag `@mod` you get the attention of people who can ban


### 2023-04-11

**ogenev** 16:16
Was there any specific reason for the execution payload to not be introduced in Bellatrix's  `LightClientHeader`?

**bridge-bot** 16:28
<etan_status> Bellatrix data is already collected and being served in the wild, so it is difficult to change that. With Capella/Shanghai (tomorrow), you’ll very soon have the execution paylod data available on all major networks


### 2023-04-12

**etan_status** 17:01
Summarized the current state of sync committee slashing research: https://github.com/ethereum/consensus-specs/issues/3321


### 2023-04-19

**seunlanlege** 09:01
Good day sers, i had a question about casper ffg committee attestations

**seunlanlege** 09:01
Is this place a good place to ask?

**sproul** 11:48
yeah if it relates to light clients, otherwise maybe <#598292067260825641>


### 2023-04-21

**vgeddes** 16:30
Hey <@539495253418180618>. I’m the tech lead for Snowbridge, we met once on a call with Clara. Anyway, we’re arranging to get your ssz-rs crate audited sometime around June/July. Do you feel that it is ready for auditing? If not, please let us know if there any outstanding issues we can help to address. 🙏

**bridge-bot** 16:31
<seunlanlege> Think we need to merge the merkle multi prover/verifier

**vgeddes** 16:33
Ah, I see. Makes sense. 👍


### 2023-04-23

**ralexstokes** 16:52
<@214518797736869901> hello! im tracking issues to get a v1 here: https://github.com/ralexstokes/ssz-rs/milestone/1

**ralexstokes** 16:53
AIUI snowbridge doesn't need the merkle functionality so we could consider eliding that from v1 to not block your timelines

**ralexstokes** 16:53
and issue #17 is about performance (but also a substantial change) so if you don't need that it could also be dropped wrt what snowbridge needs


### 2023-04-25

**vgeddes** 14:56
Cool, thanks Alex. I'll discuss with our team about taking on some of those V1 readiness issues. They mostly look like low-hanging fruit, except for multi-proofs and caching of merkleized types. I don't think we particularly need those for our bridge. Though we could delay audits a bit to try get them in. Will discuss more with you in a private chat.


### 2023-04-27

**uink45** 01:38
Following from the discussion with <@881905303011086387>, regarding the `Sync committee slashing #3321`, I currently don't see a way to prevent an EVM-based light client bridge from accepting a valid, but non-canonical `LightClientUpdate` from an attacker, unless there was an opcode in the EVM that allows it to get data (e.g. such as getting a `beacon_block_root` for previous blocks, similar to `BLOCKHASH`) from the beacon chain that can be used for verifying data provided in the transaction's `callData`.

I am under the impression that block proposers would only accept attestations that are aggregated in `SignedAggregateAndProof`, and if there is an attacker (who is not eligible for aggregating the attestations) that creates non-canonical attestations, then those can be rejected by the proposer as it would verify the signature. Let me know if this is the case. Also, I wanted to confirm whether slashing detection currently occurs the moment where aggregators receive attestations from committees or when proposers broadcast their block to the network?

Regarding implementing the slasher out of band, are you referring to individuals running a seperate slasher instance along with their validator stack to detect sync committee slashing? If so, then i think there is a risk that there may not be enough incentives for individuals to run that component, especially if running a slasher today has high hardware requirements and slashing itself occurs rarely.

**etan_status** 08:26
Thanks for taking a look at slashing!

EVM will get such an opcode in the next upgrade (Dencun): https://eips.ethereum.org/EIPS/eip-4788
However, for a bridge to be useful, it will have to live on a different chain. The light client sync protocol allows contracts on external chains to also follow the latest `beacon_block_root`. For example, a bridge contract living on Solana could verify that a user locked some tokens on Ethereum and then credit them on Solana.

I agree that it is not possible to prevent such a bridge to accept a malicious `LightClientUpdate`. However, slashing is not about prevention, but instead about deterrence, by making the attacker slashable. Note that this always happens after the fact.

The attack doesn't happen on the Ethereum network itself, so following any `SignedAggregateAndProof` messages won't help too much. The malicious data doesn't need to be included on chain for the attack to succeed.

A slasher would be a separate actor. For example, it could monitor the smart contract on Solana, and when it sees an update that is noncanonical being submitted, it could construct slashing evidence and submit it to Ethereum for punishment. The smart contract on Solana could also use this as a signal, to maybe, suspend its operation until the conflict is resolved through an out-of-band mechanism such as DAO vote, and pay a reward to the slasher for protecting its users.


### 2023-04-28

**uink45** 07:13
Interesting! That opcode will actually unlock a lot more use cases related to verifying data from the Beacon Chain. Is that EIP going to be considered for Dencun or in the subsequent hardfork as it has not been included in this document: https://github.com/ethereum/execution-specs/blob/master/network-upgrades/mainnet-upgrades/cancun.md

That makes sense, also, if the slasher is going to be a seperate actor who is not integral to the Beacon Chain's progression, is it possible to run into cases where there are no individuals running a sync committee slasher for the entirety of the current sync period and the sync committee is able to produce signatures for non-canonical block roots and get away without getting slashed?

**abcoathup** 10:33
ACDE call EIP4788 was added as candidate for inclusion in Dencun: https://discord.com/channels/595666850260713488/745077610685661265/1101167396435271801
PR: https://github.com/ethereum/execution-specs/pull/754/files

**uink45** 12:27
Thanks!


### 2023-05-11

**seunlanlege** 12:36
Hello everyone, I just published a SNARK based scheme for efficiently verifying Ethereum's Casper FFG consensus proofs

https://twitter.com/seunlanlege/status/1656637884718362626


### 2023-07-17

**80raghavendra** 12:18
Perhaps a silly but a beginner question. What do the sync committee sign - Block hash, State root?

**bridge-bot** 12:22
<seunlanlege> ssz block root

**80raghavendra** 12:23
Thanks. Can you please provide some links on how block root is computed?

**80raghavendra** 13:05
Why is the state_root included twice in a block - first in the the BeaconBlockHeader, and then in the execution_payload_header ?

**bridge-bot** 13:05
<etan_status> one is the execution state root, the other is the consensus state root

**bridge-bot** 13:06
<etan_status> the one in the execution_payload_header is the `state-root` you find in execution (EL) blocks:

https://github.com/ethereum/devp2p/blob/master/caps/eth.md#block-encoding-and-validity

**bridge-bot** 13:07
<etan_status> I don't have admin on Discord


### 2023-07-21

**bridge-bot** 11:22
<seunlanlege> Ayooo

**bridge-bot** 11:22
<seunlanlege> <@881905303011086387> pls ban

**bridge-bot** 11:23
<etan_status> I don't have admin on discord

**bridge-bot** 11:23
<seunlanlege> Rekt


### 2023-07-25

**80raghavendra** 14:50
I understand that Light clients need to specify a Ethereum Server end point. Where to specify this? Can we configure on how often we PULL updates from Ethereum Server? Or is it the case that the Server needs to PUSH updates?

**etan_status** 14:57
Depends on what software you are using. Light client data is available on libp2p (decentralized) and REST (via beacon-API). You pull the full `LightClientUpdate` to track the sync committee, and can use either pull or push mechanisms for following `LightClientFinalityUpdate` and `LightClientOptimisticUpdate`.
See https://github.com/ethereum/consensus-specs/blob/dev/specs/altair/light-client/light-client.md

For libp2p, no server needs to be specified. An example could be https://nimbus.guide/el-light-client.html
For REST, a server needs to be specified, but all information sent by the server is verifiable. The server is only trusted for data availability. Example: https://eth-light.xyz

**80raghavendra** 15:01
Thank you. A newbie question: How does one connect to a P2P network so that the updates are pushed rather than pulled?

**etan_status** 15:04
the pull/push mechanism is also available via REST (pull via HTTP call, and push via HTTP EventSource)

**etan_status** 15:04
You can use a libp2p library to connect to the network. Then, the equivalent to the push mechanism are the gossip topics, and the pull mechanism is req/resp

**etan_status** 15:05
https://github.com/ethereum/consensus-specs/blob/dev/specs/altair/light-client/p2p-interface.md

**80raghavendra** 15:05
So, we can set up our own BeaconNode and allow it to be a REST endpoint for our light clients. Correct?

**etan_status** 15:05
REST:
https://ethereum.github.io/beacon-APIs/#/Beacon/getLightClientBootstrap
https://ethereum.github.io/beacon-APIs/#/Beacon/getLightClientUpdatesByRange
https://ethereum.github.io/beacon-APIs/#/Beacon/getLightClientFinalityUpdate
https://ethereum.github.io/beacon-APIs/#/Beacon/getLightClientOptimisticUpdate
https://ethereum.github.io/beacon-APIs/#/Events/eventstream (push)

**etan_status** 15:06
yes

**etan_status** 15:07
not all beacon nodes support light client endpoint. lodestar and nimbus support it, I think prysm also has it or is working on it

**80raghavendra** 15:07
Thanks. I understand

**80raghavendra** 15:16
One more question. Suppose I want to validate an event e on Ethereum. Then one way could be to set up a node and run a Beacon client and Ethereum execution full node client on that node. Set up a light client and subscribe to the light client updates. Additionally subscribe to the events of my interest from my Ethereum execution full node client. And validate that my interested events are correct by checking the receipts_root and the Merkle proofs for it.  Is this a (1) correct and (2) efficient way to go about it?

**etan_status** 15:19
Sounds good, yeah. Until EIP-6466, you will have to obtain the full receipt + merkle proof within receipts_root. With EIP-6466, you can obtain proof just for an individual event.

**etan_status** 15:20
And, there is no standardized proof endpoint yet, so if you want to go with public APIs, you will have to obtain _all_ receipts in a block, then check them against receipts_root.
Standardizing before EIP-6466 doesn't make too much sense, as the proof format will change.

**80raghavendra** 15:21
I thought receipt = event. But looks like it is not. Receipt can contain many events?

**etan_status** 15:22
Receipt contains all info from a single transaction. There may be mulitple operations within a transaction

**80raghavendra** 15:23
I see. Thanks for all the info


### 2023-08-02

**philngo** 15:59
Hey all! We have a timeslot for Devconnect in Istanbul on Nov 18! Please signal here if you have a presentation you'd like to make so we can create an agenda for the day's activities. Presentations that qualify for inclusion include projects/research relating to the advancement and use cases of the light client protocol on Ethereum. Ticketing information to be posted on (https://lightclients.xyz) and on Twitter (https://twitter.com/EthLightClients) as we get closer to the actual event.

**seunlanlege** 16:04
Would be interested in presenting this

**bridge-bot** 16:11
<chrishobcroft> gm

**bridge-bot** 16:34
<chrishobcroft> was it something I said?


### 2023-08-21

**romandvo** 14:51
Hello everyone! I am curious at what stage is the lightclient landscape? The spec says its WIP, and various projects with implementations have statuses such as beta, prototype...
Is there a timeline for light client development? Thanks 🙂

**dapplion** 20:01
Hey! So let's break down each area:
**Spec**
At the protocol level the altair spec is quite final at this point, <@881905303011086387> should it acknowledged somewhere? There are initiatives like adding slashing but those are far from consensus
**Protocol adoption**
The major implementations don't have stable support yet to serve lightclient data via p2p or API, which hinders adoption a bit. Hopefully an EPF fellow could bridge that gap!
**Lightclient impl**
There's been really nice progress in the last year, a16z/helios and lodestar/prover can be used today by JSON RPC consumers.


### 2023-08-22

**romandvo** 15:02
I see, thanks for the reply and helpful breakdown!
I tested helios and and lodestar and had great experience, that's why I wondered if this is considered the final stage. Interesting point about protocol adoption, hope to see it widely adopted soon 🙂


### 2023-08-30

**cryptoschindler** 17:40
hoi, happy to here. i'm looking into deploying a light client into a smart contract running on a non evm l1. this is part of a solution to enable secret auctions on ethereum. is anyone aware of something like this already existing?

**etan_status** 17:54
https://github.com/metacraft-labs/DendrETH does something compatible with Solana. <@553610810652622860>


### 2023-09-07

**romandvo** 10:14
We (Fireblocks) would be interested in presenting a project we are working on of integrating the lodestar lightclient to verify the state of Fireblocks user console


### 2023-09-16

**jason.carver** 01:42
👋 I'm preparing a talk about how we can strip the full execution client out of staking setups, with the help of Portal. What do I do to request that it be added to the schedule for the light client summit?

**sky.cactus** 04:28
<@552133098075193354> usually has connections to the conference scene and can probably point you in the right direction for how to get things on the agenda.

**potuz** 09:03
I'm just curious how do validators check validity of execution if they're using portal? The thought experiment is: if every single validator runs on portal instead of local execution, who is checking the execution validity?

**jason.carver** 18:30
Sure, the long answer to that question is the essence of the talk. To tease it (probably enough that you can fill in the gaps): Portal can't do it all alone, for example Verkle has to be deployed to mainnet

**potuz** 23:21
Ah sure but with stateless eth then pbs should do it, regardless of portal or not


### 2023-09-17

**jason.carver** 03:38
Yup I mostly agree with you. Though perhaps "just have a stateless eth client" is doing a lot of heavy lifting, with some subtlety in the implementation. Also maybe no one else is stepping up for putting that client into production yet?

**potuz** 07:34
Portal or some other method is needed for da if we move to stateless clients since some will need to sync


### 2023-10-02

**bridge-bot** 16:29
<marek_celo> Hi everyone! Is there a submission form for talks for the Light Client Summit? 

We would love to submit an Eth-Plumo talk 🙌

**bridge-bot** 16:30
<Phil_ngo> No official form as of right now. Feel free to pitch/signal it in here and when we organize the schedule we’ll reach out!


### 2023-10-04

**dionysuzx** 09:02
also curious about this! this is Dave from Taiko Labs


### 2023-10-06

**bridge-bot** 18:37
<marek_celo> > <marek_celo>  Great! Here's the 1 sentence pitch. Let us know if you want more detail:

This talk would outline our experience building a Halo2 prover/verifier that can verify BW6 groth16 proofs efficiently on Ethereum, allowing us to verify Celo's Plumo light client proofs efficiently on Ethereum. (re @Phil_ngo: No official form as of right now. Feel free to pitch/signal it in here and when we organize the schedule we’ll reach out!)


### 2023-10-09

**bridge-bot** 09:02
<AJ777Josh> GM


### 2023-10-10

**bridge-bot** 18:20
<nataliaroseweber> Hey all, I'm with Risc Zero and we are interested in joining the Light Client Summit with at least one attendee. We're not sure who tha main organizer is, perhaps we missed some previous communication. We'd love some more info

**bridge-bot** 21:41
<marek_celo> > <marek_celo>  Great! Here's the 1 sentence pitch. Let us know if you want more detail:

This talk would outline our experience building a Halo2 prover/verifier that can verify BW6 groth16 proofs efficiently on Ethereum, allowing us to verify Celo's Plumo light client proofs efficiently on Ethereum.

With Celo transitioning to an L2 and validators transitioning to decentralized sequencers, this light client would transition to an efficient way to determine the Celo decentralized sequencer set on Ethereum. (re @Phil_ngo: No official form as of right now. Feel free to pitch/signal it in here and when we organize the schedule we’ll reach out!)


### 2023-10-11

**bridge-bot** 13:21
<elenoushka> Hi everyone!
I cannot see any pinned messages or previous history of messages in this group, so I'll just go ahead with my question and hopefully won't break any rules.

Where can I find info on how to run a workshop and speak at the Light Client Summit?

**bridge-bot** 13:24
<JasonJiao> The official notion said waiting for ticket...

**bridge-bot** 13:25
<elenoushka> In other words, there will be separate link for speakers application? 
For regular attendance there is already a link

**bridge-bot** 14:01
<Phil_ngo> Hey all! We'll be announcing ticketing after our Twitter spaces with a few contributors later today. https://x.com/EFDevconnect/status/1712046168967160119?s=20

For speaker pitches, we don't officially have a form, but if you've pitched it in this channel, we are aware of it as we build the speaker list.

**bridge-bot** 16:59
<ralexstokes> > <ralexstokes>  what's the topic? you can also dm me if you want to chat further (re @elenoushka: Hi everyone!
I cannot see any pinned messages or previous history of messages in this group, so I'll just go ahead with my question and hopefully won't break any rules.

Where can I find info on how to run a workshop and speak at the Light Client Summit?)

**philngo** 17:57
Tickets are out! 
https://x.com/ethlightclients/status/1712165035286380548?s=46&t=d2o6RfMiHx-acD__nIjlMg

**potuz** 22:06
I bet I got the first one after they went public 😄


### 2023-10-12

**bridge-bot** 08:12
<op56804> the light client summit at turkey ticket was sold out right ?

**bridge-bot** 08:12
<op56804> would love to join very much

**dirkjaeckel** 21:10
Altair based light-client implementations
https://github.com/ethereum/consensus-specs/blob/dev/specs/altair/light-client/full-node.md lists several features as SHOULD. Is there a list of (full node) clients that actually implement this behaviour?


### 2023-10-13

**garvit_electron** 09:42
The Light client event is already filled out?

**garvit_electron** 13:05
Hi,

I want to make a pitch for inclusion in the light client summit presentations - 

This is Garvit from Electron. We are building a ZK-prover for full ethereum consensus. For many use cases, folks are relying on the Altair Light Client, which inherits limited Ethereum security. This is because the full Ethereum consensus node is computationally expensive to run. Hence, we want to "zk-compress" this, such that it can become cheap to verify full ethereum consensus.
We have also written a draft paper on this, and I am happy to share it in case it helps with our application 🙂

Company twitter - https://twitter.com/labs_electron

**ogenev** 13:12
Hey I would like to give a 20 min talk about light clients and the portal beacon network at the light client summit event at Devconnect.


### 2023-10-14

**bridge-bot** 00:55
<etan_status> > <etan_status>  Lodestar / Nimbus have it, I think Prysm also made some progress

Its SHOULD because it is not mandatory for consensus (re @Lightclient_bot: <dirkjaeckel> Altair based light-client implementations
https://github.com/ethereum/consensus-specs/blob/dev/specs/altair/light-client/full-node.md lists several features as SHOULD. Is there a list of (full node) clients that actually implement this behaviour?)

**dirkjaeckel** 09:28
What does SHOULD exactly mean? That a feature is optional, right? Even if the developers implement it although they don't have to. What if users demand to be able to disable these optional features? 

Will a client be able to claim it is Altair compliant without implementing these features?

**dirkjaeckel** 09:30
And even more importantly: As a light client can I select contacting only nodes that implement this? Or do I have to try and if they don't drop the connection and try to find one that does? How does this work with optional features?


### 2023-10-15

**sproul** 09:26
> Will a client be able to claim it is Altair compliant without implementing these features?

Yes. There are 6 consensus clients and they are all Altair compliant, despite the spotty light client protocol support. We started building some light client server support in Lighthouse, but gave up when it turned out to be more complicated, more onerous (extra compute & data) and less useful than originally thought. IMO the fact that light client messages aren't slashable severely limits its usefulness. My (personal) hot take is that we should never have bothered with the Altair light client features, and should have waited until people tried to build light clients, and could integrate their feedback into the protocol. Now that we've got the Altair light client protocol, I think we should fix it (make sync committee messages slashable), and roll out optional support.

Alternatively, we give up, delete the sync committees and let people do cool stuff like this: <https://ethresear.ch/t/zkcasper-a-snark-based-protocol-for-verifying-casper-ffg-consensus/15559>.

**bridge-bot** 22:21
<JuampiHernandez> gm

**bridge-bot** 22:21
<JuampiHernandez> who can I talk with about tickets?


### 2023-10-16

**dapplion** 17:49
The random sample on a huge validator set provides a minimal economic security sufficient for wallets and other low TVL features. I would never put funds a bridge _solely_ supported by the altair lightclient, but hybrid models do have value. I don't think making messages slash-able significantly increases the economic security of the feature. So basically:
- low value consumers (wallets) use altair lc as is
- high value consumers (bridges) wait for a full consensus zk circuit

**dapplion** 17:51
it would be interesting to understand the compute & data cost that you experienced in your implementation and see if we can come up with optimizations to bring them down to a level that would be acceptable

**sproul** 21:14
One of the issues was computing the LC proof with respect to the parent of the head state, which requires keeping it around. Easy if you've got tree-states, but not so straightforward otherwise.

**bridge-bot** 21:35
<Phil_ngo> > <Phil_ngo>  Hey @JuampiHernandez, tickets have already been released and sold out. Unfortunately due to venue constraints, a limited number of tickets were available. There will however be a recorded livestream for the talks and many of the light client contributors will be around throughout Devconnect and reachable through here. (re @JuampiHernandez: who can I talk with about tickets?)


### 2023-10-17

**uink45** 02:09
Is there any possibility of improving support for light client data over Libp2p? It would be useful for tracking sync committee participation without relying on RPC endpoints.

**sproul** 02:14
Yeah, it's just a matter of implementing it. Lodestar and Nimbus are the only clients with complete impls AFAIK

**dapplion** 06:34
tree states coming soon? 😎

**dapplion** 06:35
one strategy is to compute those proofs ahead of time when the state is guaranteed to be available (after block processing), and then retrieve to produce the full lc message

**sproul** 06:48
Yeah I think we came to the same conclusion, but had an external contrib working on it and not enough momentum. I think some of us (not me) are looking to revive the light client server in LH, so it may be coming 🔜

**dirkjaeckel** 16:20
That is really unfortunate. As a light client is there any way to only create connections to nodes that do implement the optional functionality? If that is not possible, can the light client query implementation and version of the node and determine whether is is supposed to support the optional methods? And then create a list of nodes not to contact again?

**sproul** 22:59
This is beyond my level of networking knowledge, but I think you might want the discv5 topic-based discovery mentioned here, if it's implemented: <https://github.com/ethereum/consensus-specs/blob/dev/specs/phase0/p2p-interface.md#how-are-we-going-to-discover-peers-in-a-gossipsub-topic>. You want to discover peers on the `light_client_finality_update` and `light_client_optimistic_update` topics.

**sproul** 23:17
^I checked with <@498009160982724610> and topic-based discovery isn't implemented yet (it's harder than you might think).

Maybe <@688748669268132001> or <@881905303011086387> could weigh in on whether Nimbus/Lodestar have agreed on an ENR extension for these topics?

**potuz** 23:32
Cc <@476250636548308992>


### 2023-10-18

**nishant0** 00:22
As michael mentioned there is no way to determine this from discovery right now. Although to use discovery requires a small change for clients which support light client servers, so its just a matter of updating the networking spec for it with the change.

Without discovery, you would have to connect with random nodes to determine which gossipsub topics they are subscribed to and using that determine if you want to stay connected or not to them

**dirkjaeckel** 12:41
I found the following in the document you referenced: "Nodes operating behind a NAT, or otherwise undialable by default (e.g. container runtime, firewall, etc.), MUST have their infrastructure configured to enable inbound traffic on the announced public listening endpoint."

As far as I know most mobile devices (using cellular networks) are behind a NAT gateway and they cannot ask for port forwardings. Will they still be able and allowed to participate?

**dapplion** 20:47
No way to gather that data with discovery. You have to connect to the node and upon establishing the libp2p session check if it's a LC server


### 2023-10-19

**philngo** 20:32
Hey everyone! If you’re still planning to pitch a talk/presentation for the light client summit in Istanbul, please ensure you’ve signalled here with your pitch. Deadline for submission is Sunday Oct 22

**philngo** 20:37
For those who already have access to the co-working space at the Istanbul Congress Center, if you didn’t manage to get a ticket in time for the light client summit due to room capacity restrictions, you can show up on the day of to see if we can fit you in (basically a standby line). No guarantees for access, but that’s the best chance at this point.


### 2023-10-20

**dirkjaeckel** 08:54
I am looking for discv5 implementations (in Java or Kotlin) that can be used on Android devices. I found https://github.com/Consensys/discovery. Unfortunately I could not find any documentation for it. 
I also found: https://github.com/apache/incubator-tuweni but it has been archived as of Aug 1, 2023. Is there a successor repository?

**daniellehrner** 10:27
https://github.com/Consensys/discovery is used in Teku and is battle tested. I think the Tuweni library is not used much. So I would recommend to check how the discovery library is used in https://github.com/Consensys/teku and used that as an example.


### 2023-10-23

**bridge-bot** 12:58
<etan_status> > <etan_status>  no ENR extension planned, as there were plans by prysm/lighthouse to also support serving the data, which makes it highly likely to connect to a peer serving the data.

regarding implementation, the easiest is to just cache the merkle proofs when applying a new block (when pre-state is available), and then just serving the cached proofs from DB (re @Lightclient_bot: <sproul> ^I checked with @agemanning and topic-based discovery isn't implemented yet (it's harder than you might think).

Maybe <@688748669268132001> or @etan_status could weigh in on whether Nimbus/Lodestar have agreed on an ENR extension for these topics?)

**bridge-bot** 16:12
<adriazero> Hi all!

I'm Adrià working in the PSE with the zkEVM, anybody working or knows any project verifying concensus blocks via HALO2 Snarks?


### 2023-10-26

**orenyomtov** 15:59
Is the summit still open for proposals?

**philngo** 16:11
Sorry, speaker proposals have concluded


### 2023-10-27

**orenyomtov** 11:56
Do current consensus clients that support the light client apis save the sync committee attestations for each block? I want to add an endpoint to get sync committee attestations for a specific block, but not sure if anybody has saved these historic attestations, or were they discarded because they were considered ephemeral

**bridge-bot** 12:03
<etan_status> the cnonical one you can find in the subsequent block's `sync_aggregate`. but anything that's not included there is discarded in nimbus case

**orenyomtov** 12:04
Thanks for the info about Nimbus, does anyone know the situation in Lodestar's implementation?

**peersky** 19:02
Hi Everyone. Im trying to sync in my brain  what is the state of light nodes future seen today by community? Are there any roadmap for broad adaption of these in some future? 

I wrote up some thoughts on how this could be tackled in research forum 
https://ethresear.ch/t/economics-for-p2p-rpc-data-marketplace/17214

Would love to hear feedback.


### 2023-10-30

**bridge-bot** 11:24
<etan_status> regarding p2p incentivization, for L1 consensus data (LightClientUpdate and so on) the current spec puts the effort of gossipping that data onto the active sync committee, which is sort of incentivized by sync committee rewards. note there is no actual check that one also broadcasts the data, but there are rewards for thematically related validator duties (the sync committee messages and sync aggregates). for historical data, the protocol is designed in a way that it doesnt produce significant load and is serveable with just a couple memcpy from a database containing cached data.

it gets tricky for execution side, because light client may be interested in different aspects of the data. there are some efforts to move it into portal network, and there is also geth LES protocol. besides that, there are attempts to push centrally hosted infrastructure that serves json-rpc to include correctness proofs for any served data. which could then as a followup help with privacy because you no longer have to trust exit nodes of anonymization services to not tamper with the json-rpc response data. for state, there’s eth_getProof, for tx/receipt/withdrawal there is EIP-6493, EIP-6466 and EIP-6465. those lay the ground for allowing clients to be built in a forward compatible way so that proofs continue to work even as unrelated aspects of ethereum evolve. what’s still missing is transaction simulation, which is not perfectly solvable as it may depend on other transactions that execute before the simulated tx actually gets executed.

besides that, there are some ZK efforts to make things faster / more compact


### 2023-10-31

**etan_status** 12:45
Would be great to see Checkpointz caching and serving light client data as well: https://github.com/ethpandaops/checkpointz/issues/143

**parithosh** 13:38
cc <@84562395988508672>

**bridge-bot** 15:04
<aumerez> Hello Everyone!

**bridge-bot** 15:04
<aumerez> I'm trying to get the ticket for Light Client Summit

**bridge-bot** 15:04
<aumerez> But is sold out

**philngo** 15:06
Hey Aumerez, please see the message above. There's potentially a bunch of cancellations with some protocol individuals no longer attending Devconnect so I'd recommend just coming on the day of. If there's still room available, we'll be able to let more people in in lieu of no-shows


### 2023-11-01

**philngo** 14:46
Hey all, here is the list of presentations for the light client summit at Devconnect on November 18, 2023:

9:55am: Opening Keynote (Alex Stokes/Phil Ngo)
10:00am: Lodestar Prover (Nazar Hussain - ChainSafe)
10:20am: Building a trustless light-client assistant in your browser (Roman Dvorkin - Fireblocks)
10:40am: Celestia Light Clients (Hlib Kanunnikob - Celestia)
11:00am: BREAK
11:10am: The ongoing pilgrimage to lightweight access to the Ethereum protocol (Piper Merriam - EF)
11:30am: Portal Network (Jason Carver - EF)
11:50am: Beacon Portal Network and Light Clients (Ognyan Genev - EF)
12:10pm: LUNCH
1:00pm: EF ZK Research: PoC for a zk proof of state that can be verified by light clients (Adrià - EF)
1:20pm: Verify Celo's Plumo light client proofs efficiently on Ethereum (Marek - Celo)
1:40pm: The Verge and the ZK future of full and light nodes (Steven Li - RISC Zero)
2:00pm: Presenting ZK-Beacon: ZK-proving Full Ethereum Consensus and Enabling Layer2 Light Clients (Garvit Goel - Electron Labs)
2:20pm: Working Groups

**bridge-bot** 16:45
<garvit_electron> Will this get posted on twitter? It would be great to do some marketing

**bridge-bot** 18:01
<Phil_ngo> > <Phil_ngo>  Yes! We post it all on here: https://twitter.com/EthLightClients/status/1719730224110125443 (re @garvit_electron: Will this get posted on twitter? It would be great to do some marketing)

**ncitron** 18:54
Will the events be live streamed?

**philngo** 19:00
Yes! They will be livestreamed and recorded.


### 2023-11-02

**bridge-bot** 18:30
<mhaas_eth> Gm!


### 2023-11-05

**mhaas_eth** 23:03
Hey! Stupid question, but one person from our team sadly missed the mark for a ticket to the event, is there any way he can get one atm? He's the designer of ethOS, and designed the LightNode app on ethOS 🙂
[attachment: signal-2023-11-06-000301.png]


### 2023-11-06

**philngo** 08:05
He can try to show up at the location on the day of to see if there’s extra space. Can’t issue out more tickets due to capacity limitations but I don’t suspect everyone who booked a ticket to show up

**mhaas_eth** 09:35
Awesome thanks 🙂


### 2023-11-07

**orenyomtov** 12:26
I'm looking for a list of projects that are using a light client - does anyone know of any? Even specific examples you you of would be very useful

**etan_status** 12:39
https://eth-light.xyz uses a light client to follow the chain, and allows displaying how transactions / receipts are encoded on the wire (RLP button), and also shows how it would be encoded in EIP-6493 SSZ format


### 2023-11-12

**bridge-bot** 21:54
<sefadedebek> Hey everyone


### 2023-11-13

**seunlanlege** 13:43
Hello everyone, I requested to present zkCasper at the light client summit. Is there any reason my talk wasn't selected?

**seunlanlege** 13:44
cc: <@578356786889752586> seeing as you acknowledged my request


### 2023-11-14

**dapplion** 16:48
I would love to see your presentation, please attend anyway we'll find a slot

**seunlanlege** 16:57
Yeah i'm attending, see you there


### 2023-11-15

**bridge-bot** 08:33
<garvit_electron> Hi @Phil_ngo what should we expect in terms of audience's technical background?

**bridge-bot** 08:35
<Phil_ngo> Intermediate to advanced. All likely builders

**bridge-bot** 08:35
<garvit_electron> awesome

**bridge-bot** 10:51
<jiangplus> Will there be any recording for the event?

**bridge-bot** 11:38
<Phil_ngo> Yes, StreamETH will be recording it. Livestream link is here: https://app.streameth.org/devconnect/light_client_summit


### 2023-11-16

**aeryzk** 13:45
Hey, I'm Abdullah, working on some stuff that involves using light clients. During the light client update, I would like to also access to the data related to the justified checkpoint so that based on the finality requirements of the protocol, I can have the option to use the justified checkpoint instead of only the attested or the finalized. Would it make sense to include it to the `LightClientUpdate`? 
Also see the relevant issue: https://github.com/ethereum/consensus-specs/issues/3502

**bridge-bot** 14:14
<etan_status> > <etan_status>  There is ongoing work independent of LC to introduce “Confirmation Rule” at some point. Which would be much better for UX than the justified checkpoint. If you rely on justified cp, while you may lower the wait time for finality from 12 min to 6 min, its not a substantially different UX.

Personally would recommend waiting for confirmation rule to be ready before extending LC update structures (re @Lightclient_bot: <aeryzk> Hey, I'm Abdullah, working on some stuff that involves using light clients. During the light client update, I would like to also access to the data related to the justified checkpoint so that based on the finality requirements of the protocol, I can have the option to use the justified checkpoint instead of only the attested or the finalized. Would it make sense to include it to the `LightClientUpdate`? 
Also see the relevant issue: https://github.com/ethereum/consensus-specs/issues/3502)

**philngo** 15:14
Hey everyone, regarding LCS#2 at Devconnect:

We've finalized the speaker list. There was one timing change and one addition to the speakers. All the information can be found here: https://lightclients.eventbrite.com 

We will be located in Event Room: 3B/36 of the co-working space. 

This event was oversubscribed with a turnout larger than we expected. Due to the size of the room, we had to limit the tickets we issued and cannot guarantee access to those without tickets. If you would like to try, please ask the check-in desk throughout the day of the event and we can try to accommodate if there are no-shows.

Those with tickets, please arrive before 9:55am or we will try to fill the extra space with any standby/interested attendees that show up. You will need to provide your ticket/e-mail address which was registered for the event. 

Feel free to use this channel to collaborate or coordinate with others during the Light Client Summit as there will be many interested parties around and more space outside of the event room to continue conversations. 

For those who couldn't attend, the livestream will be located here: https://app.streameth.org/devconnect/light_client_summit and will be recorded by StreamETH.


### 2023-11-18

**macmacmacprime** 08:04
do you have any space now? if i run over to co-working in the rain can I get in?

**macmacmacprime** 08:04
I tried to ask a question on stream-eth but it didn't get ack'd

**macmacmacprime** 08:53
i made it!


### 2023-11-23

**erayack** 16:12
How can I track developments on CL light client? https://x.com/vdwijden/status/1727704235318419838?s=46&t=HeLdxx2ALGlL0lpHyPvUFQ

**bridge-bot** 16:34
<etan_status> > <etan_status>  there are different strategies.

- use smth like nimbus_light_client and connect it to your light EL using regular engine API

- use smth like libnimbus_lc and then feed it with light clientdata from a hosted REST API (Lodestar / Nimbus server only). example: https://eth-light.xyz (desktop only, no mobile)

- connect directly to libp2p and pull the light client data from there. like rest, there are both req/resp pull and gossipsub event push mechanisms. can also use libnimbus_lc to process it: https://github.com/status-im/nimbus-eth2/blob/stable/beacon_chain/libnimbus_lc/libnimbus_lc.h

of course, all the protocols are open specifications and can be manually implemented.

- https://github.com/ethereum/consensus-specs/blob/dev/specs/altair/light-client/sync-protocol.md
- https://ethereum.github.io/beacon-APIs/#/Beacon/getLightClientUpdatesByRange
- https://ethereum.github.io/beacon-APIs/#/Events/eventstream (re @Lightclient_bot: <erayack> How can I track developments on CL light client? https://x.com/vdwijden/status/1727704235318419838?s=46&t=HeLdxx2ALGlL0lpHyPvUFQ)

**bridge-bot** 16:36
<etan_status> @Phil_ngo in case more broad developments in light client space are meant. as the CL was mentioned specifically, have also provided technical pointers above for getting started.

**philngo** 17:29
Thanks Etan for putting those together, will need to definitely update https://lightclients.xyz website with more up to date info. Also for those who weren't able to attend, the presentations for Light Client Summit Devconnect Istanbul are here: https://app.streameth.org/devconnect/light_client_summit/archive

**erayack** 19:35
I was there; it was an amazing event. Currently, I am exploring the Lodestar Prover.


### 2024-01-25

**0xparti** 13:17
Hey everyone! 
I'm looking into light client-based bridges and noticed some concerns regarding the weak economic security of the sync committee and the possibility of them colliding to sign an invalid block (https://lagrange-labs.gitbook.io/lagrange-labs/overview/overview-of-existing-cross-chain-security-models). According to the Altair specs (https://github.com/ethereum/annotated-spec/blob/master/altair/sync-protocol.md), light clients verify the signatures from the committee to the block header, so for them to sign an invalid block and be accepted, the header the light client receives should also be invalid. Hence, a coordinated attack would require sync committee corruption + header provider corruption.
What is unclear from the specs is where the light client should get the header from (if there is a requirement). I checked some implementations, and they seem to be using RPCs, but I guess the ideal would be p2p, making an attack infeasible. Does anyone know about this?
I'm not sure if this is the right place to ask this question; let me know if I should move it to a different place.

**etan_status** 13:33
libp2p endpoints are standardized and documented in:
- https://github.com/ethereum/consensus-specs/blob/dev/specs/altair/p2p-interface.md
- https://github.com/ethereum/consensus-specs/blob/dev/specs/capella/light-client/p2p-interface.md
- https://github.com/ethereum/consensus-specs/blob/dev/specs/deneb/light-client/p2p-interface.md
note that for certain clients, e.g., web browser, it may not be feasible to connect to p2p, so the beacon-API REST endpoints or portal network are also provided.

regardless of where you obtain the data from, the sync committee may still sign invalid blocks without repercussions, the current state of mitigation ideas can be found here:
- https://github.com/ethereum/consensus-specs/issues/3321
invalid data may still propagate through libp2p, although at a slower rate as it is rejected by honest network participants. that's no guarantee, though.

**etan_status** 13:36
for bridges, it is not currently recommended to solely rely on the sync committee for security. even if a slashing were to be defined, the maximum slashable amount is capped by 32 ETH x SYNC_COMMITTEE_SIZE. you can still use the sync committee as an additional security layer, or require staking of additional value in order to submit light client data to the bridge. in which case, that additionally staked amount should be incentive enough for submitters to cross-check their submitted light client data against a fully validating node.

**0xparti** 13:50
Thank you very much for the detailed answer! 
What's still not clear to me is that by corrupting the sync committee alone, a light client can be fooled. I understand that if the light client receives an invalid beacon block root, the sync committee can sign to it, and the BLS check on the light client side will pass. But that would imply that the root provider, which is not the sync committee, is also corrupted and should be added to the equation. Is my reasoning wrong?

**etan_status** 13:59
yes, but a provider that gives you invalid light client data can also give you invalid block headers.

**0xparti** 14:06
Agree. That's the point of failure. 
Is using p2p not a good enough solution to it? I do understand, as you mentioned, that is not feasible in every case. But for a bridging solution that uses SNARKs of light-client proofs, I picture they could include the p2p connection in their proof and get rid of the sync committee corruption risk.

**etan_status** 14:14
there is no punishment for sync committee validators to sign malicious headers. 
how you validate the data, whether using a full light client data validation, or a SNARK that compresses the same validation, doesn't matter.

**0xparti** 14:28
yes, I understand that. What I meant was the following:
- to fool a light client, you need to fool BLS into accepting an invalid root. 
- the inputs for BLS are public keys, signatures and the message to sign (the root).
- The light-client provider cannot craft artificial signatures on behalf of others, but could corrupt 2/3 of the sync committee to sign an invalid root AND send the corresponding invalid root. (They could also change the public keys of the committee to some of their own)
- if the light client uses the p2p network as a data provider, the chances of it being malicious decrease drastically. The tradeoff is of course more load for the p2p network.
- I know the SNARK makes no difference in security compared to a full validation. What I meant with the SNARK is that they could do it for a circuit that includes p2p as a provider. It's not the SNARK per se that gives any extra security, but the fact that you are using the trust minimized provider and you can prove it.
does it make more sense now?

**etan_status** 14:41
The SNARK circuit cannot prove that data was received over libp2p vs REST, it operates on the same light client data regardless where it originated from. 
And, if you try to prove that it was processed by some specific networking logic, that portion could be forged as there are no secret keys involved.

The light client would accept the data if it appears valid; you can try to ask the data from multiple peers to see whether they all agree on it, but at some point the client has to decide whether it accepts it. The libp2p network may help reducing the propagation of bad data, but likewise a trusted server that the bridge operators control, can also do so. 

The discussion is solely about the "firewall" mechanism to avoid processing of bad data. Libp2p vs REST both don't provide high security guarantees for that. You can either use trusted nodes / servers, and/or add a mechanism where data can only be submitted to the bridge from trusted operators (with additional stake), and/or add different mechanisms to shield the bridge contract from blindly processing bad light client data such as a multisig that needs to approve the update. Once such bad data hits the contract, the bridge has no chance to detect that it was fraudulent, regardless of full circuit or SNARK or whatever.

**0xparti** 18:28
ok, I thought you could include inside the SNARK the computation that made sure you were feeding in with the right library (of course, not where the data came from).
I agree with the rest; it seems like a flawed design choice for a bridge.
Appreciate your answers. They helped me a lot to clarify the trust assumptions of these systems ❤️

**etan_status** 20:19
someone could feed the malicious data through the same library to obtain a trace that makes it appear to have been received via libp2p, then create a zk proof for it.
or, even simpler, someone could directly connect to your node as a peer and send you the malicious data


### 2024-01-28

**eenti** 02:26
There's a sentence I just can't wrap my head around in the annotated sync committee spec for the `LightClientState` container. It says:

> If the light client sees a valid LightClientUpdate containing a finality_header, and with at least 2/3 of the sync committee participating, it accepts the update.header as the new snapshot header. Note that the light client uses the signature to verify update.finality_header (which would in practice often be one of the most recent blocks, and not yet finalized), and then uses the Merkle branch from the update.finality_header to the finalized checkpoint in its post-state to verify the update.header. If update.finality_header is a valid block, then update.header actually is finalized.

What does "uses the Merkle branch from the update.finality_header to the finalized checkpoint in its post-state to verify the update.header" mean? It's a bit confusing.


### 2024-01-30

**eenti** 15:40
bumping this heh ^

**sproul** 23:08
the `finalized_header` in the `LightClientUpdate` is the block header for the `attested_block`'s finalized checkpoint, i.e. the block with `attested_state.finalized_checkpoint.root`. The `finality_branch` is a merkle proof for `attested_state.finalized_checkpoint.root`, i.e. a proof that connects the `finalized_header` to the `state_root` in the `attested_block`.

**sproul** 23:09
have a look at how updates are constructed, this might be illustrative: <https://github.com/ethereum/consensus-specs/blob/dev/specs/altair/light-client/full-node.md#create_light_client_update>


### 2024-02-08

**eenti** 17:18
Thanks! Do you know where the lc gets `finalized_checkpoint`? That's not on the beacon block

**etan_status** 18:00
https://ethereum.github.io/beacon-APIs/#/Beacon/getLightClientUpdatesByRange

**etan_status** 18:01
it's from the beacon state, you can validate that finalized_header is correct by checking the Merkle proof in LightClientUpdate

**eenti** 18:09
thanks ser!


### 2024-02-14

**aeryzk** 10:35
Hey, since the `LightClientHeader` does not include the attestations, is there a way for the light client to compute whether a checkpoint got justified(garnered supermajority of the attestations)?

**etan_status** 10:38
nope, but there is ongoing work from <@544848504078598144> for a confirmation rule that will replace justified as the metric of 'safe block' / unlikely to be reorged.
adding the justified checkpoint does not drastically change UX, as the justified CP still lags minutes behind. so, the cost of including it in the packets so far was not considered to be worth it.

**etan_status** 15:33
I have created a document explaining the current state of light clients, and what could be reasonable to include with Electra: https://hackmd.io/@etan-status/electra-lc


### 2024-02-26

**philngo** 13:45
Thanks for putting together this doc <@881905303011086387>. I'd like to also discuss with you and more broadly with people here what use cases this portion of the protocol is actually useful for in the long-term with end-users (not just engineers)... given the current constraints we have on the security threshold of it. What can people do with the light client protocol now or into the future with the current state of this design? I'm a little hesitant on dedicating more resources here if we're not clear on who's actually using/building on light clients and what their main concerns + needs are from the protocol.


### 2024-02-27

**philngo** 17:11
<@881905303011086387> , during our team standup today, we did have enough interest to justify having some sort of an informal discovery/breakout call on this document which we'd like to also open up to other interested parties. There is some interest in understanding the benefits and requirements for some of this stuff, especially the slashing component as we _think_ a lot of hesitancy in using this part of the protocol is due to the low security assurances. Ideally before next ACDC if you can participate . Thinking about March 6 @ 1400 UTC.

**etan_status** 19:06
sure, do you want to open this up for others as well? <@552133098075193354> could create a breakout call for light clients, the time is fine for me

**philngo** 19:07
Some guys from Lodestar will be there, and anybody else who follows this channel and went through your doc

**uink45** 20:33
Hey <@578356786889752586>, I would be keen on attending the call as well. That time is also fine.


### 2024-02-28

**timbeiko** 01:47
Who wants to run the call 🙂 ? I have a placeholder issue for it here: https://github.com/ethereum/pm/issues/971

<@881905303011086387> <@578356786889752586> could either of you propose agenda items in the comments and I'll update?

**philngo** 05:24
Thanks <@552133098075193354> ! Just proposed an agenda on there. Can run the call for us.

**etan_status** 23:07
Thanks for the help! Would be nice if someone could also mention it at ACDE tomorrow, seems like this may be interesting for both execution and consensus folks


### 2024-03-05

**philngo** 20:07
A quick reminder that there will be a breakout call in ~20hrs to discuss some points relating to the light client roadmap and proposals from <@881905303011086387> and also to hear from light client builders about their needs from this part of the protocol. More details here: https://github.com/ethereum/pm/issues/971


### 2024-03-06

**philngo** 14:03
Breakout session starting now! https://ethereumfoundation.zoom.us/j/83997163873?pwd=G61BbEGb4nUrIzanhyMpQNaZoaTEbb.1


### 2024-03-07

**kolbyml** 07:26
Could you send me the recording

**etan_status** 09:05
https://hackmd.io/@philknows/ryMFFQUpT
there's a summary here. not sure who has the recording


### 2024-03-19

**adiraviraj** 13:32
hi, i had a couple of questions:
1. is there an ethereum light client in production or being worked on that tracks the full Eth valset and not just the sync committee?
2. are there any updates/developments on implementing slashing within the Altair spec? i found this open issue (https://github.com/ethereum/consensus-specs/issues/3321) but couldn't find any ongoing work related to this. is it even worth implementing slashing for the sync committee?


### 2024-03-21

**joakimeq** 18:03
1. zkCasper
2. I have same question

**joakimeq** 18:03
lol

**joakimeq** 18:04
Anyone have more light clients that im missing here?
[attachment: image.png]

**philngo** 19:39
2. It was briefly presented by <@881905303011086387> today at ACDC 130 (https://github.com/ethereum/pm/issues/987#issuecomment-2012282610) . Would need some stronger signal from the community to push devs into merging + implementing. The case was also made today about it in conjunction with maxEB benefits.

**philngo** 19:43
There was a very brief discussion on it and without understanding the timelines of zkSync, it's still up for debate how relevant the sync committee will be up until that point. The longer we keep delaying these changes, the more irrelevant it will be once other solutions are ready imo. Anybody in the community that relies on this protocol should review the newest spec here by Etan and signal for it: https://github.com/ethereum/EIPs/pull/8340. This includes the light client backfill: https://github.com/ethereum/EIPs/pull/8341

**joakimeq** 19:46
how is zksync relevant to what Ethereum is doing?

**joakimeq** 19:47
What other solutions are in the works? Super intriguing!

**philngo** 19:54
Oops sorry I meant efforts in R&D to ZK the finality aspect of FFG. But it's currently unknown where those efforts are at, so these proposals from Etan are useful for today and the near future. More context from the call here: https://www.youtube.com/live/3rRJ1H0MJDY?si=HuVY60RXYFDZdHHF&t=4753

**joakimeq** 20:08
thank you!

**joakimeq** 20:09
so anyone know if this project went anywhre?
https://research.polytope.technology/zkcasper

Are there others?


### 2024-04-09

**zsfelfoldi** 15:03
Hey everyone! Has the `light_client` namespace spec changed recently? `https://www.lightclientdata.org/eth/v1/light_client/optmistic_update` and other endpoints I used earlier do not work now while other non-light-client endpoints seem to work on the same server.

**bridge-bot** 20:51
<etan_status> You have a typo in the URL (optmistic vs optimistic) and are lacking the /beacon component in the path.

https://www.lightclientdata.org/eth/v1/beacon/light_client/optimistic_update

**bridge-bot** 20:52
<etan_status> https://ethereum.github.io/beacon-APIs/#/Beacon/getLightClientOptimisticUpdate
endpoint description here


### 2024-04-10

**zsfelfoldi** 07:14
Oh, thanks. I copied that link from some old place to do a quick check but apparently I screwed it up prorerly 🙂 Now I found the actual reason why my client could not sync up. Apparently I copied an execution block hash as a bootstrap checkpoint 🙂


### 2024-04-15

**ncitron** 14:33
Is the `FinalityUpdate` guaranteed to have the same `attested_header` value as a `OptimisticUpdate`. If so, this would mean a light client could make a single request to the light client server to get both an optimistic and finality update which is a nice optimization.


### 2024-04-16

**etan_status** 09:45
yep. you can also subscribe to both events at same time and will receive opt update when there's a new attested_header and a fin update when the finalized_header also changed

**etan_status** 19:29
EIP to transition consensus data structures to StableContainer as well: https://ethereum-magicians.org/t/eip-7688-forward-compatible-consensus-data-structures/19673


### 2024-04-23

**philngo** 17:21
Some great posts here to outline the current state of light clients:
Builders: https://twitter.com/equilibrium_co/status/1782410381236764839
Light client roadmap: https://twitter.com/eawosikaa/status/1781672875545534605
Sync committee slashing: https://twitter.com/eawosikaa/status/1781659545846136876

**bridge-bot** 17:31
<Jommi> > <Jommi>  ty for the mention! (re @Lightclient_bot: <philngo> Some great posts here to outline the current state of light clients:
Builders: https://twitter.com/equilibrium_co/status/1782410381236764839
Light client roadmap: https://twitter.com/eawosikaa/status/1781672875545534605
Sync committee slashing: https://twitter.com/eawosikaa/status/1781659545846136876)

**__flcl** 18:14
Hi guys. Is this the best channel to discuss SSZ? Wanted to ask was there any intention to bring dsl for it? Seems funny and useful thing to do


### 2024-04-24

**1soxgrpui** 18:20
<@578356786889752586>Hi phil, can Holesky be exchanged for sepolia?

**philngo** 19:45
I'm not aware of any Sepolia <> Holesky bridges


### 2024-04-25

**bridge-bot** 03:08
<etan_status> > <etan_status>  the idea has been discussed in here: https://hackmd.io/@etan-status/electra-lc

all of this needs support for EIP-6493 and EIP-7688 though. frel free to comment on the corresponding ethereum magicians posts as well (re @Lightclient_bot: <FLCL> Hi guys. Is this the best channel to discuss SSZ? Wanted to ask was there any intention to bring dsl for it? Seems funny and useful thing to do)

**kboom_ro** 05:50
thank you, this will be very helpful in the light-clients EPS write-up🙏


### 2024-04-30

**alexmmueller** 07:45
Hey <@924421930994516078> ! We are working on such a bridge app and plan to launch it later this quarter. You can follow the Sygma X account to stay in the loop! 

https://twitter.com/buildwithsygma

CC <@578356786889752586>


### 2024-05-15

**claravanstaden** 11:45
Looking to discuss a light client protocol edge case. Perhaps <@881905303011086387> or <@539495253418180618>  is the best to weigh in here, anyone else welcome. Light client scenario:

Lc stored_period = 1
Lc has next sync committee in period 2
Lc receives a header in period 2, without the next sync committee update (for period 3).
Lc will verify header successfully using sync committee in period 2: https://github.com/ethereum/consensus-specs/blob/dev/specs/altair/light-client/sync-protocol.md#validate_light_client_update (using the `next_sync_committee`):

```
# Verify sync committee aggregate signature
  if update_signature_period == store_period:
      sync_committee = store.current_sync_committee
  else:
      sync_committee = store.next_sync_committee
```

Lc will effectively advance the `stored_period` by moving the `next_sync_committee` to `current_sync_committee` and setting `next_sync_committee` to an empty value: https://github.com/ethereum/consensus-specs/blob/dev/specs/altair/light-client/sync-protocol.md#apply_light_client_update

```
elif update_finalized_period == store_period + 1:
    store.current_sync_committee = store.next_sync_committee
    store.next_sync_committee = update.next_sync_committee
    store.previous_max_active_participants = store.current_max_active_participants
    store.current_max_active_participants = 0
```

My questions are:
- Are these assumptions correct? Ie the light client period should be able to be advanced by a LightClientUpdate without the next sync committee?
- Would it be incorrect to reject an update in `store_period + 1` and rather only allow updates in `store_period`?

**bridge-bot** 12:07
<Jommi> https://twitter.com/onbjerg/status/1790336133433348143

**bridge-bot** 12:07
<Jommi> we failed guys

**bridge-bot** 12:08
<Jommi> and girls

**bridge-bot** 12:08
<mhaas_eth> Lol

**etan_status** 13:50
That seems to be the intended flow, and also what you initially have after doing only the `bootstrap` step. Before the end of the new period, you'll have to obtain at least one update that contains a sync committee. Could you replicate a scenario that triggers a bug?

**claravanstaden** 14:04
Thanks for the feedback. It doesn't look like a bug on the consensus spec, more something we missed while implementing the spec. The different language constructs come into play, because in the Python spec it wasn't immediately clear that `store.next_sync_committee = update.next_sync_committee` could actually be setting the next sync committee to an empty value.

We are going to reject `state_period + 1`  updates if it does not contain a sync committee update for now, it seems safer even if more restrictive.

**bridge-bot** 17:50
<etan_status> If you wait for next sync committee to finalize, you’d miss the first 12 minutes of eacch sync committee period, though. without finality, even if its present it would not immediately apply ;-)


### 2024-05-16

**claravanstaden** 06:52
That's true, that is a downside. Although I think it is a more conservative approach and has less code paths to take into account in `apply_update`.


### 2024-05-29

**uink45** 04:24
Hey <@881905303011086387>, I am just currently in the process of implementing parts of the `p2p-interface.md` for `Phase0`, however, I was wondering whether light clients need to add `attnets` entry in their ENR record? 

The `p2p-interface.md` in `altair/light-client` does not mention any specific requirements regarding the ENR records for light clients trying to connect using Libp2p.

**bridge-bot** 08:03
<etan_status> no ENR changes, the idea is that over time the majority of full nodes just serve the data

**bridge-bot** 09:29
<uink45> Thanks that makes sense!


### 2024-06-03

**bridge-bot** 07:58
<seunlanlege> uhm guys???

**seunlanlege** 07:59
<@881905303011086387>

**etan_status** 08:08
<@&595685821026271242>


### 2024-06-10

**tr1.xxy** 19:41
When are light client discussions held?


### 2024-06-12

**philngo** 00:45
At anytime through here 🙂

**tr1.xxy** 07:35
so are they kind of ad-hoc?

**kolbyml** 07:38
There are discussions here and there normally there is a light client summit thing at devconnect/devcon too

Are you interested in consensus or execution light clients?

**tr1.xxy** 07:40
consensus

**kolbyml** 07:41
https://discord.com/channels/595666850260713488/595701319793377299/1232890908522057819

**kolbyml** 07:41
Have you seen the consensus light client roadmap?

**tr1.xxy** 07:41
nope I'll check it out

**tr1.xxy** 07:42
thanks

**ken_kaneki420** 12:42
Hi there, i was wondering what are the production ready light clients?

**kolbyml** 13:43
For consensus light clients there is Helios in Rust. Lodestar and Nimbus also include consensus light client modes

**ken_kaneki420** 13:46
Thanks


### 2024-06-22

**etan_status** 08:50
https://github.com/ethereum/consensus-specs/pull/3811/files
Have updated light client protocol specs for current Electra (keep in mind Electra is still subject to change)


### 2024-06-25

**ncitron** 21:39
Hey all! I made a Farcaster channel dedicated to discussing light clients. I'm hoping it can be a more casual place to help educate people on the importance of light clients and to disseminate new releases, clients, and ideas to the broader community. Would love to see some of you on there!
https://warpcast.com/~/channel/lightclients


### 2024-06-27

**etan_status** 15:01
EthereumJS + Nimbus now support EIP-6493 SSZ Transactions as an early-access preview. https://stabilitynow.box
[attachment: 6493demo.txt]


### 2024-07-01

**uink45** 02:36
Hey <@881905303011086387>, are Libp2p light clients expected to publish the gossip topics `light_client_finality_update` and `light_client_optimistic_update` assuming the objects pass the validation rules or it is only full nodes that are supposed to publish?

**etan_status** 12:04
https://github.com/ethereum/consensus-specs/blob/dev/specs/altair/light-client/p2p-interface.md#light_client_finality_update
Light client rules are specified here.
> [IGNORE] The finality_update advances the finalized_header of the local LightClientStore
If the finality_update is valid and advances `store.finalized_header.beacon.slot` the update is re-published (accept), otherwise it's ignored.


### 2024-07-05

**zsfelfoldi** 13:18
Hey everyone! I have an EIP draft that's almost finished and I wanted to share it here first for a quick preview. It's a new data structure replacing log bloom filters in EL headers and it is supposed to make log filtering light client friendly and generally much more efficient. Some high level general feedback would be appreciated about whether the document is easy to understand and whether anyone here would find this interesting enough to care about.

**zsfelfoldi** 13:18
https://gist.github.com/zsfelfoldi/1ea898e5ad242c70f5b800cda7233adf

**ncitron** 21:04
Hey everyone! I have an EIP draft that's


### 2024-07-17

**zsfelfoldi** 15:15
https://github.com/ethereum/EIPs/pull/8740
https://ethereum-magicians.org/t/new-log-filter-data-structure/20580


### 2024-07-19

**80raghavendra** 02:01
Is there an API or block explorer chart that show Ethereum current state size? Not the full sync one, which we can get from ycharts

**bridge-bot** 02:02
<grapebaba> I remembered paradigm data developed a similar one

**80raghavendra** 06:37
How to see how many light clients are running currently?

**inspector.butters** 10:15
is that even possible?

**80raghavendra** 13:56
Do we get any numbers somewhere on
- number of downloads of light client software?
- number of light client requests does a full node RPC serve?

**inspector.butters** 14:09
1. I don't think so. it might be possible to see the number of helios downloads from github somehow. but that does not relate to the number of light nodes running. 
2. not to my knowledge. the full nodes don't store the lightclient data /request count. 

it is probably useful to see this data somewhere. but in my opinion the design of light clients, which are not meant to stay online, but to just become online on demand, makes it difficult and maybe not even meaningful to obtain such metrics. 

but hypothetically, full nodes could store the number of requests served to unique light nodes per day or some period of time.


### 2024-09-03

**claravanstaden** 07:34
In [validate_light_client_update](https://github.com/ethereum/consensus-specs/blob/dev/specs/altair/light-client/sync-protocol.md#validate_light_client_update), why is the condition `update_attested_slot > store.finalized_header.beacon.slot` instead of `update_finalized_slot > store.finalized_header.beacon.slot`?

```
# Verify update is relevant
update_attested_period = compute_sync_committee_period_at_slot(update_attested_slot)
update_has_next_sync_committee = not is_next_sync_committee_known(store) and (
    is_sync_committee_update(update) and update_attested_period == store_period
)
assert (
    update_attested_slot > store.finalized_header.beacon.slot
    or update_has_next_sync_committee
)
```

There is a case where a newer attested header is received but attests to a finalized header already imported in the store, rendering the update essentially irrelevant.

**inspector.butters** 09:12
this is correct. it checks if the slot that the update is attesting to, is higher than our already saved finalized slot. which would be true unless it's and old update. 

`update_finalized_slot > store.finalized_header.beacon.slot` this would be wrong, because not all updates have a `finalized_header`. (e.g. Optimistic updates)

> There is a case where a newer attested header is received but attests to a finalized header already imported in the store
This is a normal case. the attested_header_slot would be higher than the locally saved finalized_header_slot. it's not irrelevant, it's valid.

**claravanstaden** 09:15
And in a case where a light client only stores finalized headers, not optimistic updates?

**inspector.butters** 10:31
the code is still correct. if the attested_header_slot is not higher than the local finalized_header_slot, then the incoming finalized_header_slot is definitely not higher than the local one. 
you would just have to add additional logic to only store new updates with finalized headers.

**claravanstaden** 10:49
Yeah but is `update_finalized_slot > store.finalized_header.beacon.slot`  not more correct then? Because otherwise the update could contain a more recent attested header but the finalized header it attests too is the same as a previously imported header?

**inspector.butters** 10:54
in your case, yes. but you have to keep in mind that the received update might not have a finalized header. so check that to not get an error. or just listen to the finalityUpdate feed.

**claravanstaden** 11:09
Thanks for confirming. [Our payload](https://github.com/Snowfork/polkadot-sdk/blob/snowbridge/bridges/snowbridge/primitives/beacon/src/updates.rs#L46) always has a finalized header, so it would not be a concern.


### 2024-10-07

**tr1.xxy** 14:29
There isn't any difference between [Deneb lc full node](https://github.com/ethereum/consensus-specs/blob/dev/specs/deneb/light-client/full-node.md#modified-block_to_light_client_header) and [Electra lc full node](https://github.com/ethereum/consensus-specs/blob/dev/specs/electra/light-client/full-node.md#modified-block_to_light_client_header) right now (apart from some removed comments). Is it something still WIP, otherwise why don't we just remove the Electra one?


### 2024-10-08

**etan_status** 11:15
`BeaconState` proof length is different, but it can probably be simplified, indeed.
<@425572898787426305> have you considered putting all the new fields for maxEB into a sub-`Container` to avoid the reindexing issue?
e.g. if all the new fields were in a new `state.validator_churn.foo` then the total fields in `BeaconState` would no longer hit a new power of 2 in Electra.


### 2024-10-09

**m.kalinin** 07:08
no, we didn't. we anyway likely to hit 32 fields some time in the future. Might we do it now and unlock a plenty of empty slots (26) till the next bump?

**etan_status** 07:39
hmm, not sure about bumping just for the sake of bumping, as it means work for eip-4788 based smart contracts. agree on it just being a delay, though, we'll likely need more than 32 at some time. still better to use sth like 7688 to bump all of the container limits at the same time, rather than breaking an individual one every other fork.

another aspect to consider is that a sub-container allows extending this part lateron with new validator request specific fields, nicely grouping them together. with the append-only nature of `BeaconState`, if a new validator request gets introduced, its field would be fragmented from the rest.

personally fine with either, slight preference for the subcontainer just to avoid adding work for eip-4788 folks (even if they are not many). means we could also get rid of Electra specific LC logic in our own specs until other changes actually require a new fork spec.

**m.kalinin** 13:52
I am trying to find a way to logically group Electra fields added to the state. There are only 3 slots to avoid bumping the size of the proof, and there seem to be no way for grouping them gracefully


### 2024-10-10

**etan_status** 18:24
I guess could combine them all into 1 subcontainer, they are all related to validator requests handling. but if that doesn't fit thematically, maybe it's better to leave as is and accept the breakage for eip-4788 developers? I'm not too deep into the various request APIs to understand the exact interactions between all the variables


### 2024-10-11

**tersec** 02:27
consolidations/withdrawals/deposits?
- consolidations: `consolidation_balance_to_consume`, `earliest_consolidation_epoch`, and `pending_consolidations`

**tersec** 02:28
- withdrawals: `exit_balance_to_consume`, `earliest_exit_epoch`, `pending_partial_withdrawals`
- deposits: `deposit_requests_start_index`, `deposit_balance_to_consume`, `pending_deposits`

**m.kalinin** 05:42
`exit_balance_to_consume`, `earliest_exit_epoch` aren't related to withdrawal requests, those are artefacts of switching the churn from validator count to the amount of stake.

**m.kalinin** 05:43
i think we should raise this on one of the calls and be vocal about it, so 4788 devs can reach out to us and raise their concerns

**etan_status** 13:27
so I guess one would need 4 groups, which wouldn't prevent going over 32 fields. or, a single `request_processing` / `validator_churn` / `churn_management` group that contains all of them. one issue is that 4788 devs are not well represented in the calls. but highlighting it to at least have a chance for collecting feedback makes sense to me.

**etan_status** 13:31
for context, RocketPool (https://x.com/KaneWallmann/status/1816729724145795258), EigenLayer (https://ethereum-magicians.org/t/eip-7688-forward-compatible-consensus-data-structures/19673/7), as well as research (https://ethresear.ch/t/slashing-proofoor-on-chain-slashed-validator-proofs/19421/3), and even our own light client protocol (https://github.com/ethereum/consensus-specs/blob/dev/specs/electra/light-client/sync-protocol.md) are affected by the reindexing, but for electra it's more of an annoyance rather than a large issue. while it would be nice if one could avoid the reindexing, if there is no logical grouping possible that prevents the problem, I think that reindexing is acceptable, especially as historically, forward compatibility was never guaranteed for EIP-4788.


### 2024-10-25

**ncitron** 15:30
Hey all. We added an OP Stack verifier to Helios in our most recent release based of of signed sequencer preconfirmations. It's not a perfect design, but we're going to be iterating on a few other verification mechanisms soon. Lots of more info in my post (https://x.com/NoahCitron/status/1849829449166094582). I'll also be talking at devcon about more advanced strategies for L2 light client verification, but if anyone wants to jam on ideas before then feel free to DM.


### 2024-10-28

**radekkapka** 15:42
Hi <@881905303011086387> , I am trying to implement the p2p spec in Prysm and there is one thing in the Req/Resp I can't figure out. Looking at the bootstrap spec, it says
> A ForkDigest-context based on compute_fork_version(compute_epoch_at_slot(bootstrap.header.beacon.slot)) is used to select the fork namespace of the Response type.

I think the most straightforward example is when we are in Deneb and we get a bootstrap request for a block in Capella. Its `attested_header.beacon.slot` will still be in Capella, so we should return a `capella.LightClientBootstrap`. But if the implementation constructs the update from scratch, then since we are already in Deneb we have to execute Deneb's version of `block_to_light_client_header`, which will return a header that only fits `deneb.LightClientBootstrap`.

This could probably be solved by creating and saving bootstraps as we receive blocks, but this feels very inefficient. Regular updates, which I haven't thought about yet, surely have a similar problem. Finality and optimistic updates don't have this issue because clients will surely cache the last one of each.

**radekkapka** 15:45
I haven't thought what are the implications of changing the spec to base the digest on the current epoch

**etan_status** 19:35
In Nimbus, that's what we do -- we create and save bootstraps and updates as we receive blocks. It was not viable to compute data on-demand in interactive scenarios, because for the various branches rooted in `BeaconState` you need the state to be loaded and hot, as in, state root has to be actively recomputed / cached to create the proofs. I have provided an implementation that does that caching in the tests as part of this PR as well: https://github.com/ethereum/consensus-specs/pull/3553 

for the `current_sync_committee_branch` within the `capella.LightClientBootstrap` you'll need the Capella post-state after applying `attested_header.beacon.slot` (without any extra empty slots applied).


### 2024-10-29

**radekkapka** 07:01
You're right. We'll be much better off with saving bootstraps to the DB as we receive blocks


### 2025-02-10

**radekkapka** 12:50
How does https://github.com/ethereum/consensus-specs/pull/3553 help with backfilling?

**etan_status** 13:20
in any backfill protocol, the backfilled data has to be verifiable by the node downloading it. 
proving that data was present on some other orphaned fork of the chain is challenging, and may also not be expected -- orphaned data is not exposed on any other RPCs as well except query specifically by root for introspection / debugging purpose.
so, with this PR, it is ensured that only canonical data is collected.
that canonical data is provable using historical roots, and a backfill protocol can be built based on the canonical data


### 2025-02-21

**0xunclebill** 16:36
who is responsible for initially gossiping light client data to the network? I understand that theres validation requirements in the spec for re-publishing light client data. but whose responsible for the initial publishing?

**0xunclebill** 22:00
I ask because if all light client enabled BN's were to broadcast light client data for each slot, it seems we'd be wasting network bandwidth at a certain point


### 2025-02-23

**bridge-bot** 12:48
<etan_status> Initially, it was only supported by Lodestar / Nimbus so was just everyone (because not guaranteed that theres someone part of the sync committee that runs those minority mpl). When Prsym or Lighthouse have impls ready it can be restricted to the sync committee if libp2p doesnt behave efficiently when the same msg is sent by multiple peers.


### 2025-03-19

**inspector.butters** 11:07
How should the SSZ response of the `/light_client/updates` be made? where is the wire encoding defined?

should it be like this? :
`response_chunk_len, (chunk0.context, chunk0.payload_offset),  (chunk1.context, chunk2.payload_offset), ..., payload0, payload1, ...`

I can't find much info on this except https://ethereum.github.io/beacon-APIs/#/Beacon/getLightClientUpdatesByRange

CC. <@881905303011086387> <@358120958726373381>

**jgm** 11:11
<@1234160924953411674> scammer <@&595685821026271242> 

(Seriously, what are they even doing in this server?)

**bridge-bot** 11:24
<etan_status> Select "application/octet-stream" under "media type", and then click on "Schema" under the dropdown to see the format.

```

Sequence of zero or more response_chunk. Each successful response_chunk MUST contain a single LightClientUpdate payload:
(
  response_chunk_len: Little-endian Uint64 byte length of `response_chunk`
  response_chunk: (
    context: 4 byte `ForkDigest`
    payload: SSZ serialized payload bytes
  )
)```
 (re @Lightclient_bot: <inspector.butters> How should the SSZ response of the `/light_client/updates` be made? where is the wire encoding defined?

should it be like this? :
`response_chunk_len, (chunk0.context, chunk0.payload_offset),  (chunk1.context, chunk2.payload_offset), ..., payload0, payload1, ...`

I can't find much info on this except https://ethereum.github.io/beacon-APIs/#/Beacon/getLightClientUpdatesByRange

CC. <@881905303011086387> @0xunclebill)

**bridge-bot** 11:24
<etan_status> so, it's the payload directly, inline, no offset

**bridge-bot** 11:25
<etan_status> you can compare against http://unstable.sepolia.beacon-api.nimbus.team for example

**inspector.butters** 12:35
so like this?

`response_chunk_len, chunk0.context, chunk0.payload, chunk1.context, chunk1.payload, ...`

**etan_status** 12:37
the `response_chunk_len` is only over an individual chunk, so:
`chunks[0].context.len + chunks[0].payload.len, chunks[0].context, chunks[0].payload, chunks[1].context.len + chunks[1].payload.len, chunks[1].context, chunks[1].payload, ...`

**inspector.butters** 13:17
in that case, I think the lighthouse implementation might be wrong. I'm looking for a beacon endpoint if you have one from them. 

https://github.com/sigp/lighthouse/blob/stable/beacon_node/http_api/src/light_client.rs#L34

**etan_status** 13:18
http://unstable.sepolia.beacon-api.nimbus.team/ try this one on sepolia

**etan_status** 13:18
or https://www.lightclientdata.org for mainnet

**inspector.butters** 13:18
I meant for lighthouse

**etan_status** 13:19
I'm using https://www.lightclientdata.org in https://eth-light.xyz - it syncs all the blocks based on SSZ endpoint

**inspector.butters** 13:19
yes I've verified using those already
https://s1na.github.io/light-sync-endpoints/ has them listed.

**etan_status** 14:33
Do you know what's the current state of adoption across clients? for light client data on libp2p? and is it turned on by default?

**inspector.butters** 14:38
not sure. 
prysm is not gossiping yet, but soon will be. and I'm hoping we can have it on by default.  
I assume lighthouse does. (and it's turned on by default). 
I think nimbus and lodestar do as well, and I have no info on teku and grandine

**0xunclebill** 18:56
Lighthouse will be broadcasting by default soon

we already validate + rebroadcast by default

**0xunclebill** 19:03
Our plan is to only broadcast when the validator attached to a LH bn is in an active sync committee


### 2025-03-20

**etan_status** 07:37
what about req/resp?

**0xunclebill** 13:55
req/resp is also enabled by default


### 2025-03-21

**inspector.butters** 12:27
<@881905303011086387> when we are in the first slot of a new fork and the attested header points to the previous fork, should the fork digest be for the new fork or the previous one? (both in broadcast, and updates_by_range ssz response)


### 2025-03-24

**etan_status** 11:22
https://github.com/ethereum/consensus-specs/blob/dev/specs/altair/light-client/p2p-interface.md
> The gossip ForkDigestValue is determined based on `compute_fork_version(compute_epoch_at_slot(finality_update.attested_header.beacon.slot))`.
--> attested header

**etan_status** 11:22
there are tests for this, btw. https://github.com/ethereum/consensus-specs/blob/dev/tests/formats/light_client/sync.md

**etan_status** 11:23
and, https://github.com/ethereum/consensus-specs/blob/dev/tests/formats/light_client/data_collection.md (for the server side if you are locally collecting the LC data as a BN)

**inspector.butters** 11:26
Thanks <@881905303011086387>

**etan_status** 11:41
np. and also, keep in mind there can be slots without blocks. the situation you describe can happen not only in the first slot of a new fork.
the tests are quite exhaustive and cover scenarios where `finalized_header`, `attested_header`, `fork_version_slot`, and `signature_slot` all come from four different forks.

**etan_status** 11:44
that way, it will still work even if there happens to be an emergency fork in some future where forks are not 8192-slot aligned (Altair for example also wasn't 8192 slot aligned)

**inspector.butters** 11:45
nice. I will try the tests.


### 2025-04-04

**bridge-bot** 00:02
<cryptodavidw> Yoyo

**bridge-bot** 00:11
<cryptodavidw> /me trying to understand the altair spec. Wondering why there are finality updates with empty next sync committee and normal updates. Aren't all updates finalized?

**bridge-bot** 01:54
<etan_status> the signature_slot determines the signing sync committee

if attested_slot is from an earlier sync committee, you already have to know the next sync committee in order to validate the message, so it doesnt make sense to include the same sync committee as part of the update

**bridge-bot** 01:58
<etan_status> if you are referring to the reason why there is LightClientFinalityUpdate and LightClientOptimisticUpdate, thats just to reduce message size. finality only changes at max every epoch, and the sync committee only changes every 8192 slots

**bridge-bot** 13:58
<cryptodavidw> refering to this BTW
[attachment: file_2.jpg]

**bridge-bot** 13:58
<cryptodavidw> (helios implementation)

**bridge-bot** 14:01
<cryptodavidw> > if attested_slot is from an earlier sync committee, you already have to know the next sync committee in order to validate the message

I think I'm confused as to why there is both an attested and a finalized header, and why they can be in different sync period. Isn't the finalized_header the one that matters here and that should be verifiyable with your current sync committee?

**bridge-bot** 14:06
<etan_status> the attested_header is the one being signed

the signature_slot is the slot at which the sig was made (usually attested +1 but can be more)

the finalized header is the finalized_checkpoint.rootat attested_header.beacon.state_root

its documented in the consensus-specs repo

**bridge-bot** 14:11
<cryptodavidw> oh OK I see that now
[attachment: file_3.jpg]

**bridge-bot** 14:12
<cryptodavidw> so finalized_header is not of type LightClientHeader here right?

**bridge-bot** 15:10
<cryptodavidw> perhaps from https://www.youtube.com/watch?v=85MeiMA4dD8 I understand that the sync committee signs a block, which is a parent of the attested_header, which is a parent of the finalized_header
[attachment: file_4.jpg]

**bridge-bot** 15:16
<etan_status> re: **@cryptodavidw**
> perhaps from https://www.youtube.com/watch?v=85MeiMA4dD8 I understand that the sync committee signs a block, which is a parent of the attested_header, which is a parent of the finalized_header
slot number increases from left to right.

the sync committee signature is included in the red block to the right.

it signs the parent block (blue / attested_header)

that one's post state_root has a finalized_checkpoint.root that refers to the green block.

green block < blue block < red block.

everything up to the green block is finalized (meaning, there is only a single canonical chain / no more reorgs).

everything up to the blue block is attested (meaning, the sync committee believes it will become canonical, but there may still be reorgs).

the red block just contains the signature, but it was not signed itself yet (so we cannot assume it is valid yet)

**bridge-bot** 15:17
<etan_status> finalized is an ancestor of attested (about ~64-96 slots between normally)

attested is the parent of the signature block

**bridge-bot** 15:23
<cryptodavidw> oh wow OK this makes it really clear, thanks so much for that answer!

**bridge-bot** 15:23
<cryptodavidw> so it is clearly a PBFT-style chain happening on top of the blocks

**bridge-bot** 15:25
<etan_status> well, it's a simplified view over that, so that a light client can follow it without running the full state transition validation

**bridge-bot** 19:59
<cryptodavidw> BTW it would be nice to have an overview in the spec, and some text on rationales. I don't know if the altair spec is set in stone at this point, but it's not always clear what are the intentions and how functions are supposed to be used by the implementor

**inspector.butters** 20:38
Etan's videos are perfect for understanding the concepts. And feel free to ask any questions here.

**bridge-bot** 23:12
<cryptodavidw> BTW the only difference between a finality update and an update is that the finality update omits the next_sync_comittee with it right?

**bridge-bot** 23:22
<etan_status> yes, you only need 1 full update per sync committee period. 

the process is described here:
- https://github.com/ethereum/consensus-specs/blob/dev/specs/altair/light-client/light-client.md

**bridge-bot** 23:23
<etan_status> generally, the ethereum/consensus-specs repo does not offer rationale. the light client spec are consistent in that regard with the rest. @jtraglia


### 2025-04-05

**bridge-bot** 00:13
<cryptodavidw> maybe a stupid question, but if I sync with a chain with chain id A, which then forks into two blockchains with another taking chain id B (and the sync committee and other validators agree to run two chains in parallel) how would I know that I'm now syncing with chain id A which is the one I was interested in? Can I get a proof that the state I'm looking it at is the one from chain id A?

**bridge-bot** 00:15
<cryptodavidw> looking at https://github.com/ethereum/EIPs/blob/master/EIPS/eip-155.md it seems like the chainID is only a way to domain separate transactions, but it doesn't seem like there's a way to distinguish which chain you're on if they came from the same trusted block root

**bridge-bot** 06:11
<etan_status> there is a fork digest which you use for verifying the sync committee signature. on such a split, it would also use a new fork digest. thats how you can also separate mainnet from testnet today, they use separate fork digests on consensus signatures

**bridge-bot** 16:05
<cryptodavidw> ah I see! so in helios this would happen here:
[attachment: file_5.jpg]

**bridge-bot** 16:10
<etan_status> yes, fork_data_root


### 2025-04-30

**0xunclebill** 23:58
At fork boundaries, for at least the first two epochs (until an epoch in the new fork finalizes) we have a situation where the attested light client header and finalized light client header for light client objects can be from different forks.

When requesting light client data over rpc, we use  the consensus version header to decode the correct lc variant. And when receiving lc data over gossip we use the fork digest.

This causes issues at fork boundaries because the consensus version header/fork digest isn't enough to correctly decode a lc object. We've put a fallback in place to where if decoding fails for the attested/finalized lc header we return our "default" header value (i.e. everything zeroed out) 

We were debating not computing/gossiping light client data at fork boundaries until an epoch in the new fork finalizes 

We can also fallback  to the previous fork variant if ssz decoding fails.

Not sure theres a better solution here, and its a pretty small edge case. Was wondering how other teams were handling this


### 2025-05-01

**0xunclebill** 00:26
> We can also fallback  to the previous fork variant if ssz decoding fails.

were going in this direction now

**bridge-bot** 06:48
<etan_status> The consensus version header / fork digest tells you the SSZ type for the light client object. It is always derived from attested_header.beacon.slot

The finalized_header.beacon.slot tells you what fork to use to compute the historical hash_tree_root.

There are teste in consensus-spec-tests specifically around fork boundaries, would recommend looking into them.

**bridge-bot** 06:52
<etan_status> When creating LC data, the historical header is migrated to the fork that matches the object fork.

When processing the LC data, need to convert it back to its original fork to validate hash_tree_root based on slot.

EIP-7688 StableContainer can resolve this, as it ensures that hash_tree_root computation becomes stable across forks. Feel free to comment on it :-)


### 2025-05-14

**meldsun** 18:25
is there any light client in java?


### 2025-05-28

**0xunclebill** 20:10
came across a bit of an edge case w/ the light client header. pre-cappela the light client header is fixed ssz len, while capella and later its variable length. this causes a bit of an issue when ssz decoding in lighthouse. we don't know the variant of the light client header (in the case of the finalized header for example), without first decoding its `finalized_header.beacon.slot` but in order to register the type for decoding we need to know if its fixed len or variable len beforehand. i'm wondering if anyone else has come across a similar situation, or if this is maybe just a quirk of our ssz library

**bridge-bot** 20:27
<etan_status> the variant is provided by context metadata.

if you use libp2p, it comes in form of the ForkDigest-context.

if you use JSON beacon-API it is next to the `data` field

is you use SSZ beacon-API it is in the HTTP header

**bridge-bot** 20:29
<etan_status> to properly check, the flow is:

1. infer the fork from metadata (e.g., the gossip-topic contains the fork as part of the topic string. and for req/resp there is a wrapper around the SSZ payload that contains ForkDigest)

2. parse the data according to the inferred fork

3. check that attested_header.beacon.slot actually uses that fork (consistency check), as in, the data should actually be assigned to this fork and does not just randomly parse correctly

**bridge-bot** 20:31
<etan_status> finalized_header does not determine the fork btw, the entire object is based on attested_header.beacon.slot

**bridge-bot** 20:31
<etan_status> possibly with zero padding (if the newer fork added extra fields for execution_payload for example, you have to convert back to the object from the old fork).

**bridge-bot** 20:32
<etan_status> there are tests in consensus-spec-tests that cover fork transitions, btw. there is a meta.yaml / steps.yaml that contains all the fork information


### 2025-06-03

**shantikiranc** 20:18
When using blsync with Geth, the docs recommend selecting a checkpoint that’s ideally “within 1 hour” of the current time.
I’m wondering if it has to be a block that is finalized more recently? I was running into some issues with using an older block hash. Here is the docs in reference: https://geth.ethereum.org/docs/fundamentals/blsync

**inspector.butters** 21:49
you can use the latest (most recent) finalized checkpoint. it should be fine. 
an older one should also technically work.


### 2025-06-04

**shantikiranc** 00:46
Gotcha that sounds good, I did try the older one and it didn't seem to work


### 2025-06-06

**etan_status** 07:04
https://ethereum-magicians.org/t/eip-7773-glamsterdam-network-upgrade-meta-thread/21195/6?u=etan-status


### 2025-06-20

**radekkapka** 10:26
1. For https://ethereum.github.io/beacon-APIs/?urls.primaryName=dev#/Beacon/getLightClientOptimisticUpdate, if the incoming block is in fork `B` and the attested header's block is in fork `A`, what should be in the `version` field?
2. For https://ethereum.github.io/beacon-APIs/?urls.primaryName=dev#/Beacon/getLightClientFinalityUpdate, if the incoming block is in fork `C`, the attested header's block is in fork `B` and the finalized header's block is in fork `A`, what should be in the `version` field?

**radekkapka** 10:26
My answers:
1. `B`
2. `C`

**dirkjaeckel** 13:59
I hope this is the right channel for my questions. If not, please point me to a more appropriate place.

I am trying to develop an Android wallet that doesn't need an RPC backend, but is still able to receive the necessary data in a permissionless and verifiable way (trustless). 

What minimal data does a wallet need?
- past transactions that affect the accounts balance for ETH and ERC-20 token
- The ETH balance of a given account
- The nonce for the account (to create transactions)
- The balance for ERC-20 contracts
- A way to submit transactions to the network
- Am I missing something?

I was planning to use Trueblocks for the past transactions and the Portal Network for transaction data and the balance and the nonce. But with the recent changes to the Portal Network scope, that seems not to be an option anymore. 

What currently available features in the EL and CL can I use alternatively?
Trueblocks gives me pairs of block number and index of relevant transactions. But not the block data itself. 

I should be able to get these blocks from EL nodes. But how can I verify they are correct? As I understand it, I can get the block hashes of recent blocks via sync committees. What else if anything can I get via sync committees?

Is there any way to get the ETH balance in a verifiable way? 
Is there any way to get the ERC-20 balance for a certain account?
Is there any way to get the current nonce?

I am happy to integrate a devp2p client and a libp2p client to participate in the EL and CL networks. 

If I can't get everything right now. What future development would help me and when might they be available?
For example: Would the "Pureeth Meta" proposal help me significantly? https://eips.ethereum.org/EIPS/eip-7919
What about the Verge? Would that allow me to get the data I need (permissionless and trustless)?

**dirkjaeckel** 14:00
What advice can you give me to proceed without the Portal network? As I understand the recent development, the future history network will not provide verifiable block data. The assumption is that a Portal Network client is not stand alone but part of an EL full node. A full node can verify the correctness of the blocks it receives via Portal (As I understand it). 

Are there any developments outside Ethereum that might help me?

**etan_status** 14:04
1. A, it's always based on attested header slot
2. B, it's always based on attested header slot. if finalized header is earlier, have to convert it to fit into the datatype (then as part of validation recover original type for hashing)

**etan_status** 14:09
there are two problems mixed here: a source to obtain the data from, and verifiability. note that once you have verifiability, you can use anonymizing networks to access the RPCs to protect privacy.

eth_getProof gives you account balance, account nonce, code, and storage slots.
you can use it to fetch any state and then simulate eth_call by running a local EVM and filling in missing pieces with eth_getProof.
that's what the products such as a16z/helios are doing.

Pureth Meta helps with the missing pieces that live outside the state trie, mostly for eth_getLogs, and for transaction / receipt access.
Verge affects state, you can already get all the state with eth_getProof.

"past transactions that affect the accounts balance for ETH"  – this information is not recorded anywhere today, you have to do check the balance after each individual transaction, or run the debug trace on every single transaction to accurately follow ETH transfers. pureth would make it available

**dirkjaeckel** 14:21
What RPC node can I use permissionless that provide eth_getProofs? Meaning without an API key?

**dirkjaeckel** 14:23
I get the transaction coordinates (block number and index) from Trueblocks data. Admittedly I cannot verify the completeness. I was hoping to mitigate that by comparing it to the balance.

**dirkjaeckel** 14:37
Apparently there are RPC providers with getProof and a limited free tier. Maybe I can find a way to use that.

**dirkjaeckel** 14:37
Thank you. I will look into that.

**inspector.butters** 17:01
could you please explain more about why it's always based on the attested header slot?

**etan_status** 17:29
the data being signed by the sync committee _is_ the attested header, so that is the exact data type that the signature pertains to

**inspector.butters** 20:53
thank you


### 2025-06-23

**radekkapka** 11:22
I don't really care that much which version we return, so I am OK with returning the attested header's version, but it's not aligned with how the rest of the Beacon API works.

The description of `Eth-Consensus-Version` is "The active consensus version to which the data belongs" (and the `version` field must have the same value as this header). The light client update object contains more things than just the attested header, most importantly it contains a sync aggregate which is taken from the *incoming block which is always in the current fork*. Theoretically, if the sync aggregate object changes in a future fork, the version will be misleading in case the attested header is still before the change, and the client can have trouble unmarshalling the response. Similarly if any field is added/modified/removed from any of the returned objects. More generally, that's how all Beacon API endpoints work. If you consider https://ethereum.github.io/beacon-APIs/?urls.primaryName=dev#/Beacon/getBlockAttestationsV2, the attestation type did not change between Phase0 and Deneb, but the version is the version of the block because this data comes from the block. For attestations we take them directly from the block. For light client updates, we take some data from the block directly (e.g. sync aggregate) and create the rest indirectly (taking the parent root of the incoming block as the attested block etc), but the data still originates in the incoming block.

**etan_status** 11:35
it's a matter of perspective; it is true that the LC updates are unique in being spread across multiple data types. for attestations they never bothered to include phase0 attestations in electra data structures, we can't do that here though because there is only one aggregate signature per slot. 

keep in mind, the signature_slot is not being signed over and only serves as a hint; there are also approaches that try to further reduce LC latency by fetching an early sync_aggregate _during_ the attested_header.beacon.slot (before a canonical sync_aggregate gets included in the next block). the model essentially being that slot N is the attested_header.beacon.slot, with signature possibly included in N+1 or later, and finalized pointing to an earlier slot (except genesis where it's same)

practically, the Eth-Consensus-Version is used by clients to determine how to parse the object. as the signature is produced during attested_header.beaacon.slot and the data being signed is also from attested_header.beacon.slot, one can also argue for "the data belongs" being the attested_header.

**radekkapka** 11:51
Sure, let's keep it as is, your reasoning makes perfect sense. Both approaches work similarly after all:
- if we take the version from the incoming block, the client has to inspect `attested_header.beacon.slot` to know the exact structure of the attested header
- if we take the version from the attested header, the client has to inspect `signature_slot` to know the exact structure of the update

**etan_status** 11:53
yep, either works. it's just a matter of which one is considered to be the primary one


### 2025-06-26

**radekkapka** 12:46
We had a chat with <@1057691141237125190> about this and we came to the conclusion that using the attested header's version is inferior, particularly when you consider `/eth/v1/beacon/light_client/updates`. If the returned range of updates crosses a fork boundary, then shortly after the fork happens, the attested header can be either from the current fork or from the old fork. If we use the attested header for `version`, then the client has to look at the `signature_slot` to determine the actual structure type so that it can unmarshal the data. This is not that hard with JSON, but much harder for SSZ (the client has to either inspect raw bytes or try unmarshaling to different types until they get the right one, which is not that terrible but somewhat awkward). Using the update itself for `version` makes things cleaner - unmarshaling always succeeds and then it's just a matter of inspecting `attested_header.beacon.slot` to know the fork of the attested block.

**radekkapka** 12:47
Changing this now is probably impossible and I am not sure how feasible it would be in a future fork in case we wanted to switch

**etan_status** 13:35
The actual structure type is also depending on the attested header, though

**etan_status** 13:40
Precisely, because cannot look at the `signature_slot` without already having decoded the object, when SSZ decoding.

**etan_status** 13:42
Flow is:

1. Look at the prefix (either HTTP Eth-Consensus-Version header, or libp2p forkdigest context in req/resp or topic name in gossip).
2. decode the data according to that prefix
3. look at attested_header.beacon.slot, check if it matches the prefix

if consuming the data as a LightClientStore
4. upgrade the data to whatever format the local LightClientStore expects
5. feed it into the LightClientStore

**radekkapka** 14:26
> upgrade the data to whatever format the local LightClientStore expects

All right, so I expect this is precisely the source of my confusion. If the attested header is in a previous fork, should the full node **NOT** upgrade it by zeroing out fields for the new fork? I thought it has to because of the below, but maybe this is just an exception so that updates for Bellatrix attested blocks can work?
```
# Note that during fork transitions, `finalized_header` may still point to earlier forks.
# While Bellatrix blocks also contain an `ExecutionPayload` (minus `withdrawals_root`),
# it was not included in the corresponding light client data. To ensure compatibility
# with legacy data going through `upgrade_lc_header_to_capella`, leave out execution data.
execution_header = ExecutionPayloadHeader()
execution_branch = ExecutionBranch()
```

**radekkapka** 14:30
Actually the below is also very confusing because it sets Deneb fields on the existing header object in case the epoch is in Deneb, so I assumed these fields are in the structure
```
execution_header = ExecutionPayloadHeader(
            parent_hash=payload.parent_hash,
            fee_recipient=payload.fee_recipient,
            state_root=payload.state_root,
            receipts_root=payload.receipts_root,
            logs_bloom=payload.logs_bloom,
            prev_randao=payload.prev_randao,
            block_number=payload.block_number,
            gas_limit=payload.gas_limit,
            gas_used=payload.gas_used,
            timestamp=payload.timestamp,
            extra_data=payload.extra_data,
            base_fee_per_gas=payload.base_fee_per_gas,
            block_hash=payload.block_hash,
            transactions_root=hash_tree_root(payload.transactions),
            withdrawals_root=hash_tree_root(payload.withdrawals),
        )

        # [New in Deneb:EIP4844]
        if epoch >= DENEB_FORK_EPOCH:
            execution_header.blob_gas_used = payload.blob_gas_used
            execution_header.excess_blob_gas = payload.excess_blob_gas
```

**radekkapka** 14:31
I must say I did not pay much attention to the consumer spec, but the full node spec led me to believe all header structures should be "lifted" to the current fork

**bridge-bot** 14:33
<etan_status> the data on libp2p / from rpc is always using datatype based on attested_header.beacon.slot

the upgrade process is used in two cases.

1. if finalized slot is from an earlier fork. then the finalized_header has to be upgraded to the attested_header type so that it fits in the datatype. 

2. when consuming, the LightClientStore may be from a future fork. for example, it could be an Electra store. but because the data from libp2p/rpc is static, before feeding it into the LightClientStore it has to be upgraded to whatever fork it expects. as in, upgrade both finalized and attested header to the LightClientStore’s fork. this is just a local processing step, the data out in the world remains at attested_header.beacon.slot

**radekkapka** 14:40
> the data on libp2p / from rpc is always using datatype based on attested_header.beacon.slot
For Electra, the size of the finality branch changed, so if you send an Electra update with a Deneb attested header and announce it as `deneb`, unmarshaling will fail

**radekkapka** 14:41
Well, not even the unmarshaling, even the sending part - you can't construct a valid finality branch if you are to send a Deneb update when the incoming block is in Electra

**bridge-bot** 14:42
<etan_status> if it has a deneb attested header it has a deneb finalitybranch. the finality branch is rooted in attested_header.beacon.state_root

**radekkapka** 14:44
you're right

**radekkapka** 14:48
I need to think about this some more, but I believe you are correct and everything will work. The way the spec is written is confusing (at least to me) because of using a single type/object in the full node spec, which led me to believe the headers must match the incoming block, and all extra fields should be zeroed out if the header references a past fork


### 2025-07-17

**shantikiranc** 11:36
Hi guys! I’m wondering if there’s currently a standardized or recommended way to obtain light client compatible consensus-layer proofs regarding finalized beacon block roots for a given execution block. Is there any supported endpoint for CL that I can call to retrieve a proof attesting to a finalized beacon block root that includes a given execution block hash or number?


### 2025-07-18

**junsong_eth** 08:23
Hi guys! I’m wondering if there’s


### 2025-08-08

**bridge-bot** 06:22
<etan_status> it can he older, no problem. but it has to be a checkpoint block, meaning latest block root at first slot of epoch. if the first slot has a block, the root of that block. othetwise, the latest block in the prior epoch


### 2025-09-20

**inspector.butters** 16:11
I have a question regarding the light client gossipsub rules. in this part of the spec, it says:

> For full nodes, the following validations MUST additionally pass before forwarding the finality_update on the network.
> 
> [IGNORE] The received finality_update matches the locally computed one exactly (as defined in create_light_client_finality_update)

this is the same for optimistic_update. 

my question is that, in the case that the full node has processed the update before receiving it from gossip, then it must have broadcasted it already, and the received update will not be forwarded because it's not newer.
AND in the case that for some reason the full node has not been able to process the local update, then it has nothing to compare to when receiving it from gossip. 

so what does this rule mean? cc. <@881905303011086387>

**bridge-bot** 16:14
<etan_status> the data is sent 4s into the slot so the local data is expected to be available.

only validators in the sync committee initially send data. this rule is for every full node and ensures that only expected data is propagated further

**inspector.butters** 16:26
ah interesting. I missed the "only validators in the sync committee initially send data" part. 
and if we don't have the locally computed update (due to unexpected behavior), we just ignore the received message?

**bridge-bot** 21:01
<etan_status> yep

**inspector.butters** 22:07
thank you


### 2025-11-04

**etan_status** 16:26
https://pureth.guide/glamsterdam/ Glamsterdam scope proposal from light client perspective


### 2025-11-26

**__flcl** 12:27
What's wrong with such idea: given state root of a block, account, storage cell (or balance) and its value, we can try to generate a proof for every cell (that it is in trie with such root and account, and has certain value) using a ZK VM that includes just merkle trie calculations, and host it as historical data, without need in intermediate trie nodes in a light clients network? And allow to retrieve any cell (or balance) and verify it locally?

**sky.cactus** 13:14
Practically, getting people to serve heavyweight RPC endpoints for free is the hard part.  For situations where you have some paid/centralized data provider, you can still be censored (this happens in the real world).

**sky.cactus** 13:15
Separately, while ZK proofs would be smaller on the wire than ZK proofs of the same thing and maybe similar resources to verify, the resources it takes the server to generate them are still orders of magnitude bigger I believe so it is unclear this would be a net win in the real world.

**__flcl** 13:20
When generated they are just stored and easily retrievable, with no processing needed. Generation may be heavy, but 1. it seems like proof calculation steps can be shared among proofs for different cells 2. proofs can be generated in such way that 1-5% of them are created by a specific node and then shared using a Kademilia based storage among full nodes and nodes similar to portal network nodes

**sky.cactus** 13:21
The idea is that the network would maintain an always-up-to-date proof for every storage slot?  How much space would that take up?

**__flcl** 13:26
Good questions. I think such proofs will be more compact than witness for sure, but still will take lot of space, which partially solved by storing in KAD. And I'm not sure whether we even need all the history or just the tip. Let me calculate the potential requirements. Can it remove need in verkle and trie transition? Can it be historical state storage with no expiry?

**__flcl** 13:29
> always-up-to-date proof for every storage slot
yes and balance probably

**__flcl** 15:37
It will be just 2TB for all the state, confirming

**sky.cactus** 17:53
What would the disk growth look like per 32 byte slot?

**sky.cactus** 17:53
And what would be the worst case disk growth if someone spammed SSTOREs?

**__flcl** 18:11
I guess something like 32? proof + 32 slot value + 48? slot path = 112b


### 2025-12-03

**anuragchvn** 11:45
Built an SSZ verifier with zero dependencies. 118 tests passing across TypeScript, C, and Rust implementations.

Targeting embedded systems and zkVMs. C implementation works with no_std, AFL++ fuzzing found zero crashes after 584K iterations.
code: https://github.com/anuragchvn-blip/ssz-universal-verifier

Looking for feedback on the implementation and testing approaches. Anyone working with SSZ in resource constrained environments?


### 2025-12-11

**etan_status** 15:29
is this one compatible with progressive types as well? (eip-7688)
would be great to have your feedback included there, in case you see a way to make it much more zk friendly etc


### 2026-01-29

**dirkjaeckel** 16:07
Apparently the Ecosystem Support Program (ESP) is putting together a new wishlist for potential funding opportunities: https://esp.ethereum.foundation/applicants/wishlist
I’ve heard they’re currently gathering ideas from various EF teams.
I’m trying to figure out which team might be interested in proposals aimed at enabling permissionless and trustless mobile wallets. My long‑term goal is a mobile wallet that can operate without any centralized backend. It would be great to see a wishlist item that encourages proposals aligned with this goal.


### 2026-02-10

**inspector.butters** 12:56
how do we get the `execution` and `execution_branch` fields from `LightClientHeader` now that there is no execution payload in the gloas block? do we wait for the `ExecutionPayloadEnvelope` and only then start processing the LC update? 
cc <@881905303011086387>

**bridge-bot** 12:58
<etan_status> re: **@Lightclient_bot**
> <inspector.butters> how do we get the `execution` and `execution_branch` fields from `LightClientHeader` now that there is no execution payload in the gloas block? do we wait for the `ExecutionPayloadEnvelope` and only then start processing the LC update? 
cc <@881905303011086387>
see #ssz channel, deferred until there is a decision on 7688 inclusion and epbs containers are final (they still change on every alpha version)


### 2026-03-15

**dirkjaeckel** 23:40
I made a POC to verify that a light client without a centralized server (JSON-RPC or otherwise) is possible. https://github.com/biafra23/devp2p-playground?tab=readme-ov-file#devp2p-playground Currently missing (AFAICT),  is the history of past transactions and the proofs for older block verification (plans for that are mentioned in the README.md). Block numbers (and indices) of past transaction will come from Trueblocks via IPFS.

I hope the limitations are mentioned properly in the README. Let me know if not. Also let me know if you have problems building and/or running this thing. Or open an issue, please.


### 2026-03-24

**dirkjaeckel** 11:14
I made a POC to verify that a light

**bridge-bot** 12:00
<b1afra> Apparently threads in Discord don't work well with the bridge.

**bridge-bot** 12:02
<b1afra> re: **@Lightclient_bot**
> <dirkjaeckel> I made a POC to verify that a light client without a centralized server (JSON-RPC or otherwise) is possible. https://github.com/biafra23/devp2p-playground?tab=readme-ov-file#devp2p-playground Currently missing (AFAICT),  is the history of past transactions and the proofs for older block verification (plans for that are mentioned in the README.md). Block numbers (and indices) of past transaction will come from Trueblocks via IPFS.

I hope the limitations are mentioned properly in the README. Let me know if not. Also let me know if you have problems building and/or running this thing. Or open an issue, please.
Update: Trueblocks integration for past transactions is now exposed as: get-transactions <address>


### 2026-04-20

**bridge-bot** 08:35
<Jommi> if only layerzero used lightclients huh

**bridge-bot** 08:36
<etan_status> or any larger setup than 1/1, tbh. lightclient as a 2/2 is always nice, though, because you get an extra entity controlling the second factor

**bridge-bot** 08:39
<jorkleo> re: **@Jommi**
> if only layerzero used lightclients huh
What you need is a client that does local verification —> colibri stateless 
https://github.com/corpus-core/colibri-stateless

**bridge-bot** 08:40
<etan_status> the tricky part is getting colibri / nimbus verified proxy / helios into the smart contract that accepts the data

**bridge-bot** 08:40
<etan_status> ethereum data structures today are simply not very efficient to prove, and efforts to make them more efficient have been lower priority compared to scaling efforts

**bridge-bot** 08:56
<stkux> re: **@etan_status**
> the tricky part is getting colibri / nimbus verified proxy / helios into the smart contract that accepts the data
What do you mean with that? Of course, there could be optimizations to make it more efficient. But proofing state, logs, eth_call, etc. together with efficient consensus proof is possible, as it is implemented in colibri.stateless (see https://corpuscore.tech)

**bridge-bot** 08:57
<etan_status> higher gas cost, compared to status quo

**bridge-bot** 08:57
<etan_status> "there could be optimizations to make it more efficient" -> due to this, essentially

**bridge-bot** 10:07
<stkux> re: **@etan_status**
> higher gas cost, compared to status quo
What gas costs? This doesn't effect any cost on chain. Of course, generating the proofs is more effort on the RPC side (btw. we have different modi for that: 
1. local prover - data is read from RPC and the proofs are generated locally and more RPC requests (e.g., for eth_getProof, data from beacon chain for consensus proof) are needed. Also, there are restriction with historical data.
2. prover service -  the data is read from RPC and the proofs are provided by prover services (still fully trustless) - which is more performant and no restrictions with historical data
3. vRPC (verifiable RPC) - Data and proofs are provided by the RPC provider -> RPC becomes trustless.

So, yes, it is more data read from the RPC which might consume a little bit more request tokens. Also, the latency for generating the proofs will add to the RPC's latency, but this is in the milliseconds area...

**bridge-bot** 10:11
<etan_status> if the 1/1 signer itself is compromised, it can just be patched to.. ignore the proofs

**bridge-bot** 10:26
<stkux> re: **@etan_status**
> if the 1/1 signer itself is compromised, it can just be patched to.. ignore the proofs
If the signer is compromised, it can ignore proofs - or could do anything else. 
What we solve with stateless clients is NOT that an app can't be compromised but that an app must not trust any data it receives from data providers. So, the app can't be tricked by manipulated data.

**bridge-bot** 10:29
<etan_status> ... unless the contract accepting the sig itself contains the LC verifier, which, today, is unnecessarily inefficient

**bridge-bot** 10:31
<etan_status> I agree with you, though, that colibri/helios/nimbus on the RPC client side always is better than not having it 🙂 would have at least caught that the local geth is compromised


### 2026-05-07

**bridge-bot** 23:49
<chrishobcroft> When are we gonna get a trustless light client running on a watch? Is it a pipe-dream, or is it even incoming? I don't need an exact date / fork / etc. obviously, I just want a feeling from you.


### 2026-05-08

**bridge-bot** 04:33
<b1afra> re: **@chrishobcroft**
> When are we gonna get a trustless light client running on a watch? Is it a pipe-dream, or is it even incoming? I don't need an exact date / fork / etc. obviously, I just want a feeling from you.
Why on a watch? What kind of watch (iOS or Android)? Why not on a phone? When do you only have your watch with you? 
Can you be more specific, what you would need it to be able to do? Just sync committee bootstrap and updates? And then verifying proofs?
And how would you envision a user interface?

**bridge-bot** 05:45
<stkux> re: **@chrishobcroft**
> When are we gonna get a trustless light client running on a watch? Is it a pipe-dream, or is it even incoming? I don't need an exact date / fork / etc. obviously, I just want a feeling from you.
With colibri, this is possible right now. It needs about 250k only. It runs on microcontrollers (Esp32 is enough). So, a smartwatch should have enough resources.

With colibri, you don't need any sync. You just get the data and the proof. That means, only, if you need verifiable information, you have traffic. 

Do you have a use-case where it could be integrated?

**bridge-bot** 07:42
<chrishobcroft> Use case: the watch is your only battery-powered personal device. It's your daily-driver

It can be attached your wrist/your person, with little screen for doing little things like reading messages, navigating, confirming. It's connected to headphones with a natural language Voice User Interface (VUI) e.g. "Hey Claude help me and Dirk.eth meet up now for tea at a comfy tea shop" for on-the-go usage.

Then for more visually-immersive HCI, the screen can be mirrored (wired/wirelessly) to a (touch)screen, with optional keyboard/mouse, for Phone/Tablet/Desktop/Movie-Watching User Interface e.g. a phone-like peripheral, a tablet-like peripheral, a laptop-like peripheral, a keyboard-mouse-monitor-like peripheral set, a TV/projector-with-remotecontrol-like peripheral set, a car-like peripheral.

Why on a watch? Harder to steal off your wrist compared to a phone. Smaller potential cost entry-point for mass adoption.

Which kind of watch (iOS or Android)? Could it conceivably be neither? Maybe Linux/BSD? Something risc-y? And I am not at all talking about these (actually-dumb) "smart" watches which are essentially gimmicky peripherals to the "actually-smart" phone, I mean an "actually-smart" watch with own network stack and sovereignty.

Why not a phone? I mean, you would still be able to mirror it to a phone-like peripheral if you are so addicted to this kind of pacifier.

You only have your watch with you whenever you want to have it on, whenever you want to have a way to sign, to communicate, to navigate, to talk to.

The main usage I consider right now for having this synched to the chain is for verifying the anchors of your human-to-human connections.

**bridge-bot** 07:43
<chrishobcroft> re: **@b1afra**
> Why on a watch? What kind of watch (iOS or Android)? Why not on a phone? When do you only have your watch with you? 
Can you be more specific, what you would need it to be able to do? Just sync committee bootstrap and updates? And then verifying proofs?
And how would you envision a user interface?
Use case: the watch is your only battery-powered personal device. It's your daily-driver

It can be attached your wrist/your person, with little screen for doing little things like reading messages, navigating, confirming. It's connected to headphones with a natural language Voice User Interface (VUI) e.g. "Hey Claude help me and Dirk.eth meet up now for tea at a comfy tea shop" for on-the-go usage.

Then for more visually-immersive HCI, the screen can be mirrored (wired/wirelessly) to a (touch)screen, with optional keyboard/mouse, for Phone/Tablet/Desktop/Movie-Watching User Interface e.g. a phone-like peripheral, a tablet-like peripheral, a laptop-like peripheral, a keyboard-mouse-monitor-like peripheral set, a TV/projector-with-remotecontrol-like peripheral set, a car-like peripheral.

Why on a watch? Harder to steal off your wrist compared to a phone. Smaller potential cost entry-point for mass adoption.

Which kind of watch (iOS or Android)? Could it conceivably be neither? Maybe Linux/BSD? Something risc-y? And I am not at all talking about these (actually-dumb) "smart" watches which are essentially gimmicky peripherals to the "actually-smart" phone, I mean an "actually-smart" watch with own network stack and sovereignty.

Why not a phone? I mean, you would still be able to mirror it to a phone-like peripheral if you are so addicted to this kind of pacifier.

You only have your watch with you whenever you want to have it on, whenever you want to have a way to sign, to communicate, to navigate, to talk to.

The main usage I consider right now for having this synched to the chain is f <clipped message>

**bridge-bot** 08:14
<Dirk2342> re: **@chrishobcroft**
> Use case: the watch is your only battery-powered personal device. It's your daily-driver

It can be attached your wrist/your person, with little screen for doing little things like reading messages, navigating, confirming. It's connected to headphones with a natural language Voice User Interface (VUI) e.g. "Hey Claude help me and Dirk.eth meet up now for tea at a comfy tea shop" for on-the-go usage.

Then for more visually-immersive HCI, the screen can be mirrored (wired/wirelessly) to a (touch)screen, with optional keyboard/mouse, for Phone/Tablet/Desktop/Movie-Watching User Interface e.g. a phone-like peripheral, a tablet-like peripheral, a laptop-like peripheral, a keyboard-mouse-monitor-like peripheral set, a TV/projector-with-remotecontrol-like peripheral set, a car-like peripheral.

Why on a watch? Harder to steal off your wrist compared to a phone. Smaller potential cost entry-point for mass adoption.

Which kind of watch (iOS or Android)? Could it conceivably be neither? Maybe Linux/BSD? Something risc-y? And I am not at all talking about these (actually-dumb) "smart" watches which are essentially gimmicky peripherals to the "actually-smart" phone, I mean an "actually-smart" watch with own network stack and sovereignty.

Why not a phone? I mean, you would still be able to mirror it to a phone-like peripheral if you are so addicted to this kind of pacifier.

You only have your watch with you whenever you want to have it on, whenever you want to have a way to sign, to communicate, to navigate, to talk to.

The main usage I consider right now for having this synched to the chain is for verifying the anchors of your human-to-human connections.
Understood. My use case for the watch is different. The only time I don't have my phone with me, but my watch. Is when I swim or jog. I use the watch almost exclusively as a companion to my pjone. Or the other way round. 
Technical <clipped message>

**bridge-bot** 08:41
<chrishobcroft> They don't really. But with Google closed-sourced WearOS and Apple being Apple, I think we will have an even harder time infecting those devices with chain stuff than we have with phones. So we need a different approach.

**bridge-bot** 09:11
<stkux> re: **@chrishobcroft**
> They don't really. But with Google closed-sourced WearOS and Apple being Apple, I think we will have an even harder time infecting those devices with chain stuff than we have with phones. So we need a different approach.
I don't expect that this will be more complicated than having a stateless client in a smartphone app. As such an app can communicate with an RPC, it also can fetch data with proofs - so, technically it is not a problem.


### 2026-06-10

**dirkjaeckel** 21:23
BTW: Major update for my project Myotis (https://github.com/biafra23/myotis#myotis). I implemented a JSON-RPC server and was able to use it with MetaMask (on Android) to create, estimate, send and verify inclusion in a block without any modifications to MetaMask except pointing it to http://localhost:8545 as the RPC service.


### 2026-06-11

**razorclients** 07:16
👀👀👀


### 2026-06-13

**dirkjaeckel** 00:20
GitHub - biafra23/myotis: myotis is sync...


### 2026-08-18

**prabal04das** 14:58
<@257827563882151937> Is Myotis light client Stateful(i.e. stores last state before going offline) or Stateless?

**dirkjaeckel** 17:44
It stores several things. 1. A cache of peers that were helpful the last time
2. Sync committee: light client bootstrap and light client updates
3. Optional: logindex data for certain contracts

 That's it from the top of my head. There might be more.

It is definitely not stateless.

Does that answer your question?


### 2026-08-19

**prabal04das** 09:01
So, it is like while going offline, it saves the sync committee and after coming online, it starts from that committee up to current sync committee linearly. If so, then how long can the client remain offline before its stored sync committee is considered unsafe? Thanks for the clarifications 🙂

**dirkjaeckel** 09:04
Why would a past verified sync committee be considered unsafe ever? The only problem I see is that the sync committee is so old that the client has a harder time finding cl nodes that still serve the update. In my experience a month's old sync committee update is not a problem.

**prabal04das** 09:29
That's fair in practice, but even if acquiring old keys has a high coordination barrier in practice, how does the client formally defend against long-range attacks once the weak subjectivity period passes? In that scenario, does Myotis invalidate its stored state and require the user to bootstrap again from a fresh trusted checkpoint?

**dirkjaeckel** 20:24
Thank you for pointing this out! ATM the weak subjectivity period is ignored. I will change this to the following behaviour: 1. If the trust anchor (block root) is older than the chains weak subjectivity period and the last LC update is also not newer there will be a warning to the user with an explanation and the user will be able to enter their own block root for a more recent period. 2. ATM the android app updates the LC every night if power is connected. If the last LC update is older than the WS period there is again a warning to the user with the ability to ignore it. 3. Every proper release will contain an updated block root as the trust anchor

**dirkjaeckel** 20:26
Unfortunately the WS period for mainnet seems to be only 2 weeks. I am not sure I will make a release every 2 weeks. But maybe I should.

**dirkjaeckel** 20:29
As long as the app is started every week and loads the latest LC updates an update of the embedded checkpoint (block root) should not be necessary.


### 2026-08-20

**prabal04das** 08:42
Thanks for the detailed breakdown! Background sync on charging combined with manual root entry makes total sense from an engineering perspective to avoid bi-weekly store releases.

**prabal04das** 08:43
I was looking at this primarily through the lens of formal PoS security assumptions and light client protocol theory. Thanks for clarifying how Myotis manages the practical part!

**dirkjaeckel** 18:13
I just found out that the weak subjectivity window for Gnosis chain is only 34 hours. 🙁


### 2026-08-21

**prabal04das** 08:18
Then its quite impractical for such chains


### 2026-09-21

**dirkjaeckel** 21:37
So I created this library and app that can disintermediate JSON-RPC services. How do I find projects and users that are interested in using such a library? So far I have made it work with freedom-browser (ENS) and Swarm. 

The EF mandate specifically mentions RPC services as a choke point. But nobody in the EF showed an interest in my project. (Except Kohaku. But they have been dissolved in the meantime 🙁 )

Is that part of the EF mandate only a lip service?


## Thread: GitHub - biafra23_myotis_ myotis is sync...


### 2026-06-13

**dirkjaeckel** 00:20
I was also able to us the command line daemon in a JVM as a backend for rotki. But I am not sure I triggered all the things rotki does with an RPC backend so I am not sure it can just yet replace the other RPC services. But it looks promising.


## Thread: I made a POC to verify that a light


### 2026-03-24

**dirkjaeckel** 11:14
Update: Trueblocks integration for past transactions is now exposed as: get-transactions <address>

**dirkjaeckel** 11:15
Also there is a document that reflect the current status of the implementation: https://github.com/biafra23/devp2p-playground/blob/main/docs/implementation-status.md

