# #post-quantum

Eth R&D Discord, category: Cross-layer. Source: github.com/ethereum/eth-rnd-archive.


### 2025-07-25

**timbeiko** 13:49
gm <@836720546842148864> <@269786774660710400>

**corcoranwill** 13:56
One of the motivations for adding this channel is to serve as a homebase for people contributing to the new PQ-Interop Breakout Room and devnet effort.  You can learn more about the pq-interop [here](https://github.com/leanEthereum/pm/blob/main/pq-interop/pq-interop-pm.md) and find the calendar invite in the Protocol cal.  Calls are on Wed at 2pm UTC.


### 2025-07-26

**kolbyml** 14:32
hi 👋

**mrdicekel** 15:24
Hi

**shariqnaiyer** 19:58
hello 👋


### 2025-08-06

**bridge-bot** 14:45
<unnawut> @asqyzeron Thanks for your early feedback on https://github.com/leanEthereum/leanSpec/pull/5 I'm going to try out the union type for optional fields.

@gr3999 If you could have a look at this PR that'd be great. I think the major points for review are:

1. `VALIDATOR_REGISTRY_LIMIT: 4096` same as zeam's impl

2. `MAX_HISTORICAL_BLOCK_HASHES: 262144` so it's enough for 12 days with 4s slot time

3. The justifications dict becomes a List + Bitlist

4. The rest are minor like `str -> Bytes32`, `int -> uint64`, removing `state.config`, etc.

**bridge-bot** 14:46
<corcoranwill> re: **@L1zkevm_bot**
> <unnawut @asqyzeron Thanks for your early feedback on https://github.com/leanEthereum/leanSpec/pull/5 I'm going to try out the union type for optional fields.

@gr3999 If you could have a look at this PR that'd be great. I think the major points for review are:

1. `VALIDATOR_REGISTRY_LIMIT: 4096` same as zeam's impl

2. `MAX_HISTORICAL_BLOCK_HASHES: 262144` so it's enough for 12 days with 4s slot time

3. The justifications dict becomes a List + Bitlist

4. The rest are minor like `str -> Bytes32`, `int -> uint64`, removing `state.config`, etc.
Hey @pjickling it looks like the new `post-quantum` bot is cross-posting to this channel by mistake...

**m0_ox** 15:21
I think it would make a lot of sense to move some types from `consensus-specs` directly into `ethereum-types`. As I understand it, the `execution-specs` team started out with those types internal to their repo and moved them into a separate repo / dependency as `ethereum-types` so that it can serve the purpose of housing their types. If it makes sense to move the SSZ types over there, and any others, that would be quite a beneficial change to try to centralize a lot of common Ethereum Python spec types which can then be imported as a dep to `consensus-specs`, `leanSpec`, and is already the case for `execution-specs`. This would help quite a bit with the current fragmentation and help centralize for readers / implementers where to add new types and import from for specs. If moving out of current consensus-specs doesn't make sense, then at least have leanSpecs start to use it. 

cc: <@689161464829050960> <@592004585506340885>

**jtraglia** 17:16
Separate ethereum-types repo

**bridge-bot** 17:30
<corcoranwill> testing, testing, 1, 2, 3….

**corcoranwill** 17:31
ah-maze-ing 🙂

**shariqnaiyer** 17:32
hello

**bridge-bot** 17:33
<shariq> nice

**bridge-bot** 20:53
<corcoranwill> Hi All - 

Some of you were asking for more 3SF resources.  Here is a link to leanConsensus (fka beam chain) call #6:
https://youtu.be/Eft4K0lGdBo?feature=shared

The video description links to the agenda:
https://github.com/ethereum/pm/issues/1448

The agenda links to the presentation slides and 3SF mini repo.

Hope this helps.

**txtiger** 21:47
I just noticed this channel and I feel like [EIP-7932](https://eips.ethereum.org/EIPS/eip-7932) may be of interest in the PQ landscape.


### 2025-08-07

**bridge-bot** 06:36
<RobertoSaltini> Hi all, I was thinking that it might be possible to test the performance of PQ signature aggregation without using any consensus protocol. 

Aside from simplifying things, this would ensure that the performance of PQ sig. aggregation is measured in isolation and is not influence by other components such as consensus.

Here is how I think this could be achieved.
- Time is divided into slots as usual.
- We have an injective function `m(s)` to map a slot `s` to a message.
- At the beginning of each slot `s`, each node signs the the message `m(s)`.
- Aggregation is then performed during slot `s`.
- At the beginning of the next slot `s+1`, each node records data about the quality of the aggregates that they received.
- The information recorded by each node is then aggregated together.

**bridge-bot** 08:31
<unnawut> @asqyzeron Thanks for your early feedback on https://github.com/leanEthereum/leanSpec/pull/5 I'm going to try out the union type for optional fields.

@gr3999 If you could have a look at this PR that'd be great. I think the major points for review are:

1. `VALIDATOR_REGISTRY_LIMIT: 4096` same as zeam's impl

2. `MAX_HISTORICAL_BLOCK_HASHES: 262144` so it's enough for 12 days with 4s slot time

3. The justifications dict becomes a List + Bitlist

4. The rest are minor like `str -> Bytes32`, `int -> uint64`, removing `state.config`, etc.

**_shemnon** 15:41
I think we should adopt SSZ as the transaction encoding for EL PQ signatures.  One less encoding type for lean Ethereum.

**txtiger** 15:43
Should I refactor the EIP to be SSZ rather than RLP? As you do make a good point

**_shemnon** 15:44
There is a general ssz transaction EIP that it should be coordinated with.  https://eips.ethereum.org/EIPS/eip-6404

**samyxandy** 15:45
+1

**_shemnon** 15:45
That EIP does not address new signatures, so there is only a little overlap.

**_shemnon** 15:45
But I do like the signature algo field.

**txtiger** 15:46
Thank you for this, I'll give it a read

**samyxandy** 15:46
the ssz transaction is a pre-req for something like https://eips.ethereum.org/EIPS/eip-6493
where we could maybe fit in the newer signing algo ??

**bridge-bot** 15:47
<corcoranwill> re: **@RobertoSaltini**
> Hi all, I was thinking that it might be possible to test the performance of PQ signature aggregation without using any consensus protocol. 

Aside from simplifying things, this would ensure that the performance of PQ sig. aggregation is measured in isolation and is not influence by other components such as consensus.

Here is how I think this could be achieved.
- Time is divided into slots as usual.
- We have an injective function m(s) to map a slot s to a message.
- At the beginning of each slot s, each node signs the the message m(s).
- Aggregation is then performed during slot s.
- At the beginning of the next slot s+1, each node records data about the quality of the aggregates that they received.
- The information recorded by each node is then aggregated together.
This is great, Roberto.  Would you be willing to attend the call next Wed and talk thru this with the whole group?

We had a short call yesterday due to lots of people OOO.

**samyxandy** 15:47
im working on a nimbus-el with the ssz txns,receipts + withdrawal root for my cohort too 
can maybe work on top of that if required

**txtiger** 15:51
It seems that EIP-6404 is still in draft, I was hoping to get EIP-7932 included in the next hard fork so the transition to newer crypto is more seamless.

**_shemnon** 15:52
Draft is fine at this stage. Headliners get decided first.

**tersec** 15:52
EIP-6404 is part of https://eips.ethereum.org/EIPS/eip-7919 / https://ethereum-magicians.org/t/glamsterdam-headliner-proposal-pureth/24459

**txtiger** 15:53
I see now, thank you

**txtiger** 17:25
I have updated the EIP to be more aligned with EIP-6406, I'd like to ask for a little feedback before I submit a PR: https://github.com/SirSpudlington/EIPs/blob/4cbe572922fe6aa20b07c8a04e28c4c6f5a8a4f0/EIPS/eip-7932.md

**bridge-bot** 23:16
<KaydenML> For the initial devnet we are only supporting topics for Block and Attestation right?

**bridge-bot** 23:16
<KaydenML> I am going to start implementing those topics on Ream's side right now, just wanted to confirm if those are the only 2 topics being supported. As I don't think we have a combined specification yet, just the 2 proposals by Ream/Zeam which specify the topics so far


### 2025-08-08

**bridge-bot** 07:34
<unnawut> re: **@KaydenML**
> I am going to start implementing those topics on Ream's side right now, just wanted to confirm if those are the only 2 topics being supported. As I don't think we have a combined specification yet, just the 2 proposals by Ream/Zeam which specify the topics so far
We just started discussing the container specs which are not confirmed yet, but once done it should also be used for gossipsub, same as how beacon specs does this.

So yes I think it’s safe to start implementing Block and Attestation gossip topics but mindful the message may change.

**bridge-bot** 07:51
<unnawut> re: **@RobertoSaltini**
> Hi all, I was thinking that it might be possible to test the performance of PQ signature aggregation without using any consensus protocol. 

Aside from simplifying things, this would ensure that the performance of PQ sig. aggregation is measured in isolation and is not influence by other components such as consensus.

Here is how I think this could be achieved.
- Time is divided into slots as usual.
- We have an injective function m(s) to map a slot s to a message.
- At the beginning of each slot s, each node signs the the message m(s).
- Aggregation is then performed during slot s.
- At the beginning of the next slot s+1, each node records data about the quality of the aggregates that they received.
- The information recorded by each node is then aggregated together.
So actually this is what was first proposed in the 1st interop call. But by the 2nd call we leaned towards incorporating a fork choice. Iirc one of the main arguments was that this part is approximately already a fork choice and implementing an actual fork choice might actually be more practical than coming up with this stack.

> - Aggregation is then performed during slot s.
> - At the beginning of the next slot s+1, each node records data about the quality of the aggregates that they received.
> - The information recorded by each node is then aggregated together.

**bridge-bot** 07:53
<unnawut> Also both ream and zeam now have their 3SF-mini impl ported from python, and it looks achievable on a short time frame

**bridge-bot** 12:19
<corcoranwill> Forwarded from unnawut: 3SF-mini achieved internally! 😂 https://x.com/ReamLabs/status/1953744042031992861

**bridge-bot** 12:19
<corcoranwill> Very cool!  Congrats Ream Team!

**bridge-bot** 13:30
<unnawut> re: **@corcoranwill**
> Very cool!  Congrats Ream Team!
Thanks! I must point out I think we're probably still behind zeam team on 3SF impl

**bridge-bot** 18:33
<corcoranwill> The @gr3999 effect
[attachment: file_0.jpg]

**bridge-bot** 18:33
<corcoranwill> https://youtu.be/WU6y0sZv_i8?feature=shared

**bridge-bot** 18:34
<corcoranwill> Also, you will be pleased to learn - my Zoom settings are fixed - unfortunately, this did not happen until after this call - so you have a very bland recording format.  lol


### 2025-08-11

**bridge-bot** 03:33
<RobertoSaltini> re: **@unnawut**
> So actually this is what was first proposed in the 1st interop call. But by the 2nd call we leaned towards incorporating a fork choice. Iirc one of the main arguments was that this part is approximately already a fork choice and implementing an actual fork choice might actually be more practical than coming up with this stack.

> - Aggregation is then performed during slot s.
> - At the beginning of the next slot s+1, each node records data about the quality of the aggregates that they received.
> - The information recorded by each node is then aggregated together.
Sorry for not making the 2nd call.

As far as I can see, there is no fork-choice in the approach that I proposed. If we assume that clocks are roughly synchronised (which we assume anyway), then the approach that I proposed ensures perfect consensus, even regardless of network synchrony. This is because, essentially, at each slot `s` each node decides value `s` and signs a message derived from that value.

To me, this "perfect" consensus is the main benefit of this approach. If we use a Gasper/3SF fork-choice, then high network latency or partitions could very well cause nodes to have different views of the chain, leading them to sign different messages for the same slot, which therefore cannot be aggregated. This would impact the measured performance of the signature aggregation process.

If we want to test such a scenario (nodes sign different messages), the "perfect consensus" approach allows us to do so by using the node id, in addition to the slot number, to derive the message to be signed. Importantly, we can do this in a controlled manner.

**bridge-bot** 08:06
<unnawut> re: **@RobertoSaltini**
> Sorry for not making the 2nd call.

As far as I can see, there is no fork-choice in the approach that I proposed. If we assume that clocks are roughly synchronised (which we assume anyway), then the approach that I proposed ensures perfect consensus, even regardless of network synchrony. This is because, essentially, at each slot s each node decides value s and signs a message derived from that value.

To me, this "perfect" consensus is the main benefit of this approach. If we use a Gasper/3SF fork-choice, then high network latency or partitions could very well cause nodes to have different views of the chain, leading them to sign different messages for the same slot, which therefore cannot be aggregated. This would impact the measured performance of the signature aggregation process.

If we want to test such a scenario (nodes sign different messages), the "perfect consensus" approach allows us to do so by using the node id, in addition to the slot number, to derive the message to be signed. Importantly, we can do this in a controlled manner.
I see your point! <@836720546842148864> We should discuss in this week's call

**bridge-bot** 12:42
<corcoranwill> re: **@unnawut**
> I see your point! <@836720546842148864> We should discuss in this week's call
https://github.com/ethereum/pm/issues/1675

**bridge-bot** 12:43
<corcoranwill> @RobertoSaltini the time might be a challenge for you.  If you are not able to attend, it would be great if you could comment on the issue with any key points to touch on.

**bridge-bot** 12:44
<corcoranwill> @gr3999 I have a note on the agenda - carried over from last week - to review your conversation regarding Kurtosis / Genesis Tool support with <@412614104222531604> .  Not sure if that conversation has occurred yet or not so I wanted to flag.  Let me know if I should remove it.

**bridge-bot** 12:45
<corcoranwill> And, as always, anyone should feel free to comment on the issue and add items they would like to discuss.

**bridge-bot** 16:58
<gr3999> re: **@corcoranwill**
> @gr3999 I have a note on the agenda - carried over from last week - to review your conversation regarding Kurtosis / Genesis Tool support with <@412614104222531604> .  Not sure if that conversation has occurred yet or not so I wanted to flag.  Let me know if I should remove it.
i will do it tomorrow with him so that I have some update to share on this week's call


### 2025-08-12

**bridge-bot** 15:07
<wizardofmenlo> This is probably relevant to XMSS: https://datatracker.ietf.org/doc/draft-ietf-pquip-hbs-state/

**bridge-bot** 20:29
<tcoratger> Hi everyone,

For your information, we're currently working on a specification for the XMSS signature scheme. In this context, we've started by adding much more extensive documentation for the main trait of the Rust implementation here: https://github.com/b-wagn/hash-sig/pull/71

We hope this will clarify your use of this crypto library with useful information on how to use this trait 🙂


### 2025-08-13

**bridge-bot** 13:51
<salakhiev> Hey everyone!

If it is not too late, we would like to join the party and implement the devnet spec to participate as one more client team in the devnet

**bridge-bot** 13:55
<corcoranwill> re: **@salakhiev**
> Hey everyone!

If it is not too late, we would like to join the party and implement the devnet spec to participate as one more client team in the devnet
very cool!

**bridge-bot** 15:08
<ladislaus0x> I'm not sure if I fully understood the idea around "throwing away" the overwhelming amount data of a PK and retain just minimal seed data to still be able to sign with. Is this something we consider due to special constraints in local devnet environments or is this technique supposed to be applied more broadly eventually?

**bridge-bot** 15:13
<justindrake> re: **@ladislaus0x**
> I'm not sure if I fully understood the idea around "throwing away" the overwhelming amount data of a PK and retain just minimal seed data to still be able to sign with. Is this something we consider due to special constraints in local devnet environments or is this technique supposed to be applied more broadly eventually?
IMO it may make sense to apply this trick more broadly. If someone is attesting from a weak device (e.g. a Raspberry Pi) then it suffices to store the seed plus a "slice" of the Merkle tree. The height of the slice is parametrisable, but somewhere in the middle (i.e. half way between the leaves and the root) probably gives a good tradeoff between storage and key rederivation latency.

**bridge-bot** 17:00
<unnawut> @gr3999 and all including ream team as well. I've migrated the specs to markdown here while direction on the python specs will be discussed in parallel.

https://github.com/leanEthereum/leanSpec/pull/8

Please have a review when you can so we can start aligning our client impls. A lot of the content especially in networking and validator specs I'm mostly making educated guesses on what we need, so feel free to comment anything!

**bridge-bot** 17:04
<corcoranwill> https://hackmd.io/s3iZm62MROmFhxfTE66niw?view

**bridge-bot** 17:05
<corcoranwill> <@412614104222531604> @gr3999 @unnawut @justindrake @ladislaus0x @salakhiev et al: Can you please review.  If this looks directionally correct, I can open this as a PR.  

Everyone: Note for me which task (by number) you want to take on.  This is gonna take a village 🙂

**bridge-bot** 17:06
<corcoranwill> re: **@unnawut**
> @gr3999 and all including ream team as well. I've migrated the specs to markdown here while direction on the python specs will be discussed in parallel.

https://github.com/leanEthereum/leanSpec/pull/8

Please have a review when you can so we can start aligning our client impls. A lot of the content especially in networking and validator specs I'm mostly making educated guesses on what we need, so feel free to comment anything!
I am working with @mo_0x2 to get a specs best practice meeting set up for a small group of key stakeholders (team leads, etc) - prob for next week.

**bridge-bot** 18:03
<barnabasbusa> please also note, that my suggestions to fork every repo and modify it is just a suggestion, that doesn’t mean it has to go that way. I think building up new tools from scratch might be difficult first step but sometimes (when there is big enough diff) it makes sense. (think about the key generation tool - i would highly suggest to not reuse eth2-val-tool, but rather start from scratch.

**bridge-bot** 21:18
<barnabasbusa> <@808969530608451584> is on 🔥 today 

https://github.com/ethpandaops/ethereum-genesis-generator/pull/228

https://github.com/ethpandaops/eth-beacon-genesis/pull/35

https://github.com/ethpandaops/go-lean-types/pull/1

**bridge-bot** 21:24
<corcoranwill> re: **@barnabasbusa**
> <@808969530608451584> is on 🔥 today 

https://github.com/ethpandaops/ethereum-genesis-generator/pull/228

https://github.com/ethpandaops/eth-beacon-genesis/pull/35

https://github.com/ethpandaops/go-lean-types/pull/1
wow.  this looks great!  thank you both so much.  this is fun to see: `Implement fist version of pq-devnet-0 spec containers`

**bridge-bot** 21:25
<corcoranwill> lean 🤝 pandas

**bridge-bot** 21:35
<corcoranwill>
[attachment: file_1.jpg]

**bridge-bot** 21:50
<pk910> Heya @corcoranwill,
got a first implementation of the beacon state generator ready too.
I'm actually not sure if it's really that easy or if I missed something..
Does that genesis look right to you? 
https://github.com/ethpandaops/eth-beacon-genesis/pull/36
It's literally just the validator count and a few empty fields :D
(json is just for reference, usable state is in SSZ format)

**bridge-bot** 22:40
<corcoranwill> re: **@pk910**
> Heya @corcoranwill,
got a first implementation of the beacon state generator ready too.
I'm actually not sure if it's really that easy or if I missed something..
Does that genesis look right to you? 
https://github.com/ethpandaops/eth-beacon-genesis/pull/36
It's literally just the validator count and a few empty fields :D
(json is just for reference, usable state is in SSZ format)
Thanks so much <@808969530608451584> !   Regarding completeness, etc - I’ll gladly leave that to the devs.  I’m sure @gr3999 @unnawut and the their teams will evaluate in the next day or so and follow up with any comments.  Thanks again!

**corcoranwill** 22:42
We should see if we can get a group for Zeam and Ream so we can tag the teams rather than individuals.  

Thoughts?


### 2025-08-14

**bridge-bot** 10:21
<gr3999> re: **@pk910**
> Heya @corcoranwill,
got a first implementation of the beacon state generator ready too.
I'm actually not sure if it's really that easy or if I missed something..
Does that genesis look right to you? 
https://github.com/ethpandaops/eth-beacon-genesis/pull/36
It's literally just the validator count and a few empty fields :D
(json is just for reference, usable state is in SSZ format)
gave a look, great work , but we need to first agree/merge the containers spec PR

**bridge-bot** 10:23
<gr3999> re: **@postquantum_bot**
> <corcoranwill We should see if we can get a group for Zeam and Ream so we can tag the teams rather than individuals.  

Thoughts?
zeam already has a group in R&D discord, got created long time ago thanks to Tim, will get the zeam members added to it

**bridge-bot** 10:24
<gr3999> re: **@unnawut**
> @gr3999 and all including ream team as well. I've migrated the specs to markdown here while direction on the python specs will be discussed in parallel.

https://github.com/leanEthereum/leanSpec/pull/8

Please have a review when you can so we can start aligning our client impls. A lot of the content especially in networking and validator specs I'm mostly making educated guesses on what we need, so feel free to comment anything!
will review this by tomorrow so may be over weekend we can come to an agreement

**bridge-bot** 11:09
<Benewagner> Hey hey 🙂

wanted to follow up with some thoughts on a discussion from yesterday's call (also because @ladislaus0x thought it is interesting for everyone).

Context: 
- secret keys for the hash-based signature scheme are quite large
- their size scales linearly with the lifetime of the key (think: few gigabytes)
- these large keys need to be stored on disk and loaded into RAM before one can sign
- sk's can be derived from a very short seed, but deriving the full sk takes quite long (as long as key gen)
- yesterday, @justindrake  mentioned that one could derive the relevant parts of the sk on the fly from the seed instead of storing and loading the full key

I think this a reasonable approach that deserves further thought and discussion, but I think this is not something we can and should do for early devnets. 

Here are my arguments:

(1) doing this it adds a lot of complexity (you need to think about when and how much of the sk you restore) whereas just storing the key and loading it into memory when we need it is much simpler. 

(2) we don't have an implementation of that in the Rust code; as we expect people to use the Rust code as a black box, it is simply not available right now.

(3) even more relevant: it is not clear how the API for the signature scheme would look like if we want to allow this approach (currently it is the standard signature API: gen, sign, verify). But this needs to be clear, as we need to spec it and we don't want client devs to make their own implementations of the cryptography layer; from my perspective, discussing how the API should look like for this approach is a necessary next step before we can proceed with this idea, and before this can be integrated into the Rust lib.

(4) it is not entirely clear when and how you would start recomputing which part of the key. Questions like this should be answered before we can say if it is a good idea. E.g., do we really have <clipped message>

**bridge-bot** 11:27
<barnabasbusa> 6) there is a difference between needing sata disk (for historical EL data or blob data) or need nvme for state or need ram for signing. 

New gigs of nvme probably won’t hurt anyone but if the whole key needs to be loaded into ram, then ram requirements will increase significantly. Also what’s the expected key size of a validator that has a ~5 yr life?

**bridge-bot** 11:28
<barnabasbusa> Would be good to have some numbers key size vs time and key generation time speed vs time plots from let’s say 32 slots to 5-10 years

**bridge-bot** 11:30
<barnabasbusa> each key being ~5gb, you could have an issue with node operators that are running 5-10k keys on a single host…

**bridge-bot** 11:42
<Benewagner> re: **@barnabasbusa**
> 6) there is a difference between needing sata disk (for historical EL data or blob data) or need nvme for state or need ram for signing. 

New gigs of nvme probably won’t hurt anyone but if the whole key needs to be loaded into ram, then ram requirements will increase significantly. Also what’s the expected key size of a validator that has a ~5 yr life?
number of signatures * 2 * 31 bytes. That's about 2 GiB assuming one sig per slot and 4 second slots

**bridge-bot** 12:32
<ladislaus0x> re: **@barnabasbusa**
> each key being ~5gb, you could have an issue with node operators that are running 5-10k keys on a single host…
I think in a hypothetical mainnet environment, you could also take the stance and argue that larger key sizes may a) be another incentive to consolidate stake b) minimise economies of scale of larger staking entities and thus c) serve as an implicit anti-correlation penalty

**bridge-bot** 12:32
<ladislaus0x> re: **@Benewagner**
> Hey hey 🙂

wanted to follow up with some thoughts on a discussion from yesterday's call (also because @ladislaus0x thought it is interesting for everyone).

Context: 
- secret keys for the hash-based signature scheme are quite large
- their size scales linearly with the lifetime of the key (think: few gigabytes)
- these large keys need to be stored on disk and loaded into RAM before one can sign
- sk's can be derived from a very short seed, but deriving the full sk takes quite long (as long as key gen)
- yesterday, @justindrake  mentioned that one could derive the relevant parts of the sk on the fly from the seed instead of storing and loading the full key

I think this a reasonable approach that deserves further thought and discussion, but I think this is not something we can and should do for early devnets. 

Here are my arguments:

(1) doing this it adds a lot of complexity (you need to think about when and how much of the sk you restore) whereas just storing the key and loading it into memory when we need it is much simpler. 

(2) we don't have an implementation of that in the Rust code; as we expect people to use the Rust code as a black box, it is simply not available right now.

(3) even more relevant: it is not clear how the API for the signature scheme would look like if we want to allow this approach (currently it is the standard signature API: gen, sign, verify). But this needs to be clear, as we need to spec it and we don't want client devs to make their own implementations of the cryptography layer; from my perspective, discussing how the API should look like for this approach is a necessary next step before we can proceed with this idea, and before this can be integrated into the Rust lib.

(4) it is not entirely clear when and how you would start recomputing which part of the key. Questions like this should be answered before we can say if it is a good idea. E <clipped message>

**bridge-bot** 12:44
<corcoranwill> re: **@Benewagner**
> Hey hey 🙂

wanted to follow up with some thoughts on a discussion from yesterday's call (also because @ladislaus0x thought it is interesting for everyone).

Context: 
- secret keys for the hash-based signature scheme are quite large
- their size scales linearly with the lifetime of the key (think: few gigabytes)
- these large keys need to be stored on disk and loaded into RAM before one can sign
- sk's can be derived from a very short seed, but deriving the full sk takes quite long (as long as key gen)
- yesterday, @justindrake  mentioned that one could derive the relevant parts of the sk on the fly from the seed instead of storing and loading the full key

I think this a reasonable approach that deserves further thought and discussion, but I think this is not something we can and should do for early devnets. 

Here are my arguments:

(1) doing this it adds a lot of complexity (you need to think about when and how much of the sk you restore) whereas just storing the key and loading it into memory when we need it is much simpler. 

(2) we don't have an implementation of that in the Rust code; as we expect people to use the Rust code as a black box, it is simply not available right now.

(3) even more relevant: it is not clear how the API for the signature scheme would look like if we want to allow this approach (currently it is the standard signature API: gen, sign, verify). But this needs to be clear, as we need to spec it and we don't want client devs to make their own implementations of the cryptography layer; from my perspective, discussing how the API should look like for this approach is a necessary next step before we can proceed with this idea, and before this can be integrated into the Rust lib.

(4) it is not entirely clear when and how you would start recomputing which part of the key. Questions like this should be answered before we can say if it is a good idea. E <clipped message>

**bridge-bot** 12:45
<corcoranwill> also, fantastic summary @Benewagner

**bridge-bot** 12:45
<khovratovich> One thing to note is that the amount of confidential material needed to sign each slot is small and constant

**bridge-bot** 12:45
<barnabasbusa> isn't it just one time use signatures? So basically creating a new signature for each epoch.

**bridge-bot** 12:45
<barnabasbusa> so the more epochs you wanna sign, the longer "lifetime" you need, so the more signatures you gotta generate

**bridge-bot** 12:47
<khovratovich> re: **@khovratovich**
> One thing to note is that the amount of confidential material needed to sign each slot is small and constant
Thus one can derive the slot key from the seed quickly and then load the merkle tree part from the disk. The advantage of this approach is that you don't have to protect the latter, only the former. Thus no need to store large confidential data on disk at all

**bridge-bot** 12:49
<Benewagner> re: **@khovratovich**
> Thus one can derive the slot key from the seed quickly and then load the merkle tree part from the disk. The advantage of this approach is that you don't have to protect the latter, only the former. Thus no need to store large confidential data on disk at all
This is essentially what the implementation already does. Otherwise the key would be significantly bigger. The key size above is the non-confidential part. I would still say that any way of opening up the secret key is dangerous.

**bridge-bot** 12:50
<Benewagner> re: **@corcoranwill**
> can you help me better understand the concept of 'lifetime'?  


is this related to the security of the sk?  like X number of years for a classical computer to brute force hack the key?
Lifetime = maximum number of signatures you can create with one key. If we want to sign once per slot, then it is the number of slots until the key expires

**boma_naps** 13:04
This is a very important discussion, and it's great to see we are tackling these practical challenges head-on.
The good news is that we are now in a position to get the concrete data that <@412614104222531604> and others
are asking for. I have just finished a benchmarking framework that allows us to measure key generation time and key size for different lifetimes. With this framework, we can produce the "key size vs. time" and "key generation time vs. time" plots that were requested.

I've already collected our first data point: 2^10 lifetime takes 12 seconds to generate, and 2^18 lifetime is currently running.
My proposed next step is to:

My proposed next step is to systematically benchmark lifetimes from 2^13 (~8 hours) up to 2^26 (~5 years) to give us the complete scaling picture.

What are the specific lifetimes that would be most valuable for the team to see benchmarked first?
[attachment: Screenshot_2025-08-14_at_13.24.42.png]

**boma_naps** 13:04
lifetime 10 keys are 71K (secret) and 60 bytes (public)

**boma_naps** 13:06
<@836720546842148864>

**boma_naps** 13:07
For 2^18 took about 1,836 seconds (30.6 minutes)

**bridge-bot** 13:12
<Benewagner> is this the right instantiation? This one: https://github.com/b-wagn/hash-sig/blob/main/src/signature/generalized_xmss/instantiations_poseidon_top_level.rs#L131

**boma_naps** 13:14
So about the RAM requirement question from <@412614104222531604> <@1196861125267030038> 

Multi-validator impact: 10k validators × 71 KB = 710 MB RAM (just for 1-hour keys)
Storage scaling: 71 KB for 1-hour lifetime suggests ~18 MB for 1-week lifetime (if linear)
Time scaling: Exponential (2x per bit)

**boma_naps** 13:15
Yes I think so cause that’s what am using

**bridge-bot** 13:31
<Benewagner> re: **@postquantum_bot**
> <boma_naps So about the RAM requirement question from <@412614104222531604> @benediktwagner_62658 

Multi-validator impact: 10k validators × 71 KB = 710 MB RAM (just for 1-hour keys)
Storage scaling: 71 KB for 1-hour lifetime suggests ~18 MB for 1-week lifetime (if linear)
Time scaling: Exponential (2x per bit)
what is time scaling here?

**bridge-bot** 13:31
<Benewagner> I don't see anything that is exponential

**bridge-bot** 13:37
<Benewagner> and what does per bit mean

**bridge-bot** 13:37
<Benewagner> key generation time scales linearly with lifetime. signing time is constant in the current implementation

**boma_naps** 13:39
Sorry it’s linear scaling

**boma_naps** 13:51
<@1196861125267030038> The data I have now 
2^10 (1,024 signatures): 12 seconds, 71 KB
2^18 (262,144 signatures): ~1,800 seconds, 18 MB
Key generation time - 1,800 seconds ÷ 12 seconds = 150x time increase
(150x time for 256x lifetime = slightly sub-linear)
Secret key size - 18 MB = 18,000 KB
18,000 KB ÷ 71 KB = 253x key size increase
(253x size for 256x lifetime = nearly perfect linear)
Public key size is constant at 60 bytes 
Multi validator storage requirements 
1,000 validators with 2^18 lifetime keys: 18 GB RAM
10,000 validators with 2^18 lifetime keys: 180 GB RAM

**bridge-bot** 13:53
<barnabasbusa> nobody on mainnet will run with 2^18 lifetime keys

**boma_naps** 14:06
Am following the the original benchmarking plan from the hackmd will shared the key point is to help decide on pre gen vs on demand and seeing this there is a lot of of security risk attached to it

**bridge-bot** 15:10
<ladislaus0x> re: **@barnabasbusa**
> nobody on mainnet will run with 2^18 lifetime keys
Agree. If I had to guess, production usecases would be somewhere between 2^24 and 2^27 lifetime slots assuming 4second slot times

**boma_naps** 15:55
I’m a bit confused by this If 2^18 already creates concerning RAM requirements (180 GB for large operators), how would 2^24+ be practical with multi-TB RAM needs per 10k validators?

**bridge-bot** 16:15
<khovratovich> where are 10k validators coming from?

**bridge-bot** 16:20
<barnabasbusa> re: **@khovratovich**
> where are 10k validators coming from?
large node operators may operate up to 10k keys

**bridge-bot** 16:26
<khovratovich> re: **@barnabasbusa**
> large node operators may operate up to 10k keys
with Orbit?

**bridge-bot** 16:37
<tcoratger> re: **@ladislaus0x**
> Agree. If I had to guess, production usecases would be somewhere between 2^24 and 2^27 lifetime slots assuming 4second slot times
I think that we discussed that a bit with @Benewagner to know which lifetime to include in the python spec and it seems like the 2**32 is a good candidate. 

With the recent changes in th rust repo especially some small tricks and usage of Plonky3 for the field, I expect that we have more performant key generation algorithm (and a more performant repo overall) than what we had before but I don't have the precise numbers to confirm that.

**bridge-bot** 16:49
<ladislaus0x> re: **@postquantum_bot**
> <boma_naps [reply]: I’m a bit confused by this If 2^18 already creates concerning RAM requirements (180 GB for large operators), how would 2^24+ be practical with multi-TB RAM needs per 10k validators?
Just to quickly add to this: There are a lot of moving parts around how many validators the network will have to handle once PQ signatures land on mainnet. Close to perfect consolidation through MaxEB allows an operator with 10k keys to achieve a 64x reduction to ~200 keys today already

**bridge-bot** 17:09
<Benewagner> re: **@tcoratger**
> I think that we discussed that a bit with @Benewagner to know which lifetime to include in the python spec and it seems like the 2**32 is a good candidate. 

With the recent changes in th rust repo especially some small tricks and usage of Plonky3 for the field, I expect that we have more performant key generation algorithm (and a more performant repo overall) than what we had before but I don't have the precise numbers to confirm that.
To clarify: 2^32 max lifetime. Every validator can freely pick its lifetime smaller

**bridge-bot** 17:14
<tersec> MaxEB is available today and mostly not happening at close to "perfect" scale, though?

**bridge-bot** 17:19
<unnawut> After discussing with Ladislaus I think I’m missing something so please ignore this. I was assuming that generating a subset was possible without first generating for the entire lifetime.

=====

Would it be worth looking from throughput perspective than timespan? Then consider just-in-time key generation? 

If it takes a few hours to generate enough keys to sign for multiple years (sorry I couldn’t find the numbers quickly), and we know the max key consumption is` 60/4 = 15 keys/minutes `for 4s slots, then it seems possible to JIT key generation on a fraction of validator’s compute power as long as it can generate 15 keys/min?

Then we also avoid security implication around key storage + continuous key generation sounds more manageable than a once-in-a-big-while operation.

**bridge-bot** 17:24
<ladislaus0x> re: **@tersec**
> MaxEB is available today and mostly not happening at close to "perfect" scale, though?
Right. One reason potentially is around a lack of incentives to do so. Other reasons I can think of are fairly practical: lack of (confidence in) tooling, concerns around touching withdrawal credentials, lack of proper accounting/tracking tooling, tax implications of auto-compounding, ...
[Some low indices validators may as well never consolidate due to prestige and/or potential airdrop eligibility]

I believe some bigger operators have already signaled their intent to consolidate, but just not executed yet.

**bridge-bot** 17:27
<tersec> Well, the incentivization question is tricky, because incentivizing it too much would risk to belie a claim by the EF to care particularly about, say, homestakers, which has been the EF's public line for a while. Even the existence of consolidations as a separate, queue-bypassing mechanism is a minor incentivization though.

That said, sure, there are practical concerns. The broader point is that the fact that a technical mechanism exists which might mitigate the costs of private key storage doesn't mean it will be used. Rainbow staking can help here, to incentivize this

**bridge-bot** 17:31
<unnawut> re: **@unnawut**
> After discussing with Ladislaus I think I’m missing something so please ignore this. I was assuming that generating a subset was possible without first generating for the entire lifetime.

=====

Would it be worth looking from throughput perspective than timespan? Then consider just-in-time key generation? 

If it takes a few hours to generate enough keys to sign for multiple years (sorry I couldn’t find the numbers quickly), and we know the max key consumption is 60/4 = 15 keys/minutes for 4s slots, then it seems possible to JIT key generation on a fraction of validator’s compute power as long as it can generate 15 keys/min?

Then we also avoid security implication around key storage + continuous key generation sounds more manageable than a once-in-a-big-while operation.
After discussing with Ladislaus I think I’m missing something so please ignore this. I was assuming that generating a subset was possible without first generating for the entire lifetime.

=====

Quoting Justin’s update in the larger group some time ago.

“* *keygen*: 3.5h on a 10-core Macbook Pro for 8 years of lifetime”

This is` (8 * 365 * 24 * 60 * 60 / 6) / (3.5 * 60) = ~200000 `slots

**corcoranwill** 18:58
https://github.com/leanEthereum/pm/blob/main/breakout-rooms/leanConsensus/pq-interop/meetings/meeting-05.md

**corcoranwill** 18:59
Here are the meeting notes / transcript and link to YT recording of PQ Interop #5 from yesterday


### 2025-08-15

**bridge-bot** 12:51
<corcoranwill> https://github.com/ethereum/pm/issues/1690

**bridge-bot** 12:51
<corcoranwill> Agenda for call 6 on Wed Aug 20

**corcoranwill** 13:46
<@564345498471759890>


### 2025-08-19

**bridge-bot** 08:28
<gr3999> re: **@postquantum_bot**
> <boma_naps This is a very important discussion, and it's great to see we are tackling these practical challenges head-on.
The good news is that we are now in a position to get the concrete data that <@412614104222531604> and others
are asking for. I have just finished a benchmarking framework that allows us to measure key generation time and key size for different lifetimes. With this framework, we can produce the "key size vs. time" and "key generation time vs. time" plots that were requested.

I've already collected our first data point: 2^10 lifetime takes 12 seconds to generate, and 2^18 lifetime is currently running.
My proposed next step is to:

My proposed next step is to systematically benchmark lifetimes from 2^13 (~8 hours) up to 2^26 (~5 years) to give us the complete scaling picture.

What are the specific lifetimes that would be most valuable for the team to see benchmarked first?
https://cdn.discordapp.com/attachments/1398301046085914745/1405537536956305428/Screenshot_2025-08-14_at_13.24.42.png?ex=689f3056&is=689dded6&hm=9d1ffebfa7b03224a67e65962c14baddc16e5e4257d5c21a138364f3027b9465&
@Klean_b could you please document this in a hackmd document and present this in tomorrow's call?

**bridge-bot** 08:30
<gr3999> also @Benewagner / @tcoratger , pls help pick the params and the exact signature size:
https://github.com/leanEthereum/leanSpec/pull/8/files#r2284520274

**bridge-bot** 09:41
<Klean_b> re: **@gr3999**
> @Klean_b could you please document this in a hackmd document and present this in tomorrow's call?
Yes I will

**bridge-bot** 09:43
<khovratovich> re: **@gr3999**
> also @Benewagner / @tcoratger , pls help pick the params and the exact signature size:
https://github.com/leanEthereum/leanSpec/pull/8/files#r2284520274
This table is outdated, the idea is to switch to one candidate from https://eprint.iacr.org/2025/1332.pdf#page=11.08 for example the first one

**bridge-bot** 10:01
<tcoratger> re: **@gr3999**
> also @Benewagner / @tcoratger , pls help pick the params and the exact signature size:
https://github.com/leanEthereum/leanSpec/pull/8/files#r2284520274
Here you have the candidate that should be the one to pick: https://github.com/leanEthereum/leanSpec/pull/9

Should be this one https://github.com/b-wagn/hash-sig/blob/287517a763edba7e518b0c1ee5beb868f26f1f66/src/signature/generalized_xmss/instantiations_poseidon_top_level.rs#L85

**bridge-bot** 12:05
<gr3999> should we encode signature as variable bytes with some max length? (4k bytes) ?

**bridge-bot** 12:06
<gr3999> or we also make signature as a ssz container with type byte and the signature bytes ?

**bridge-bot** 13:49
<ch4r10t33r> re: **@gr3999**
> or we also make signature as a ssz container with type byte and the signature bytes ?
IMHO, this works better.

**bridge-bot** 15:28
<unnawut> Would this be the signature container definition? https://github.com/leanEthereum/leanSpec/pull/9/files#diff-7f9e5d9af3ea8188ef7d2b28735ed2c5dc69095e455954f1ca0345df75973147R56-R64, i.e. path, rho and hashes

**bridge-bot** 15:31
<tcoratger> Here this is intended to represent the structures that need to be implemented to satisfy the exact same behaviour as the Rust implementation:
- `key_gen` and `sign` will certainly be left empty for now (please just refer to the rust implementation and to the paper)
- `verify` should be specify soon https://github.com/leanEthereum/leanSpec/pull/9/files#diff-25f559bf3d4410ad1f77f6fadb07949ad6323ecc2b51a9eb3d1dcddd91832216R107-R109 because this is the thing we will use inside the proof system for example in order to verify the signatures

**corcoranwill** 18:50
Notes / Transcript / Links Discussed / Recording of `leanSpecs` conversation from earlier today.  Thanks to all that attended.  Happy to review on the PQ-Interop call tomorrow.

[Link](https://hackmd.io/@willcorcoran/HkgjGSfKlg)

cc: <@547171287831805972> <@796570016966770688> <@689161464829050960> <@592004585506340885> <@269786774660710400> <@741988705656635394> <@&1373340279687610409> <@889157410923614209>


### 2025-08-20

**bridge-bot** 06:48
<unnawut> re: **@unnawut**
> Would this be the signature container definition? https://github.com/leanEthereum/leanSpec/pull/9/files#diff-7f9e5d9af3ea8188ef7d2b28735ed2c5dc69095e455954f1ca0345df75973147R56-R64, i.e. path, rho and hashes
Ah for each attribute, yeah I agree wrapping in a container + fixed bytes is better for the signature hashes:

1. More efficient than a variable list that allocates max length that's never used

2. Signature size won't change on the fly (right?) Unless changing in a hard fork, which means we can update the container type anyway

**bridge-bot** 06:48
<unnawut> `signature.path` however I think needs to be a variable list? I'm assuming keys with different `activation_epoch` and `num_active_epochs` generate different sized merkle tree...

**bridge-bot** 07:27
<Benewagner> re: **@unnawut**
> signature.path however I think needs to be a variable list? I'm assuming keys with different activation_epoch and num_active_epochs generate different sized merkle tree...
No

**bridge-bot** 07:28
<Benewagner> The tree is always of depth 32 as we have max lifetime 2^32

**bridge-bot** 07:28
<Benewagner> The path is also always the same size.

**bridge-bot** 07:28
<Benewagner> Keys and signatures with different activation times look the same to an outsider

**bridge-bot** 12:30
<Klean_b> re: **@gr3999**
> @Klean_b could you please document this in a hackmd document and present this in tomorrow's call?
https://hackmd.io/@bomanaps/HkoenFfYll (https://hackmd.io/@bomanaps/HkoenFfYll)

**bridge-bot** 15:23
<tcoratger> re: **@Klean_b**
> https://hackmd.io/@bomanaps/HkoenFfYll
About the benchmarking of the key generation with the set of parameters that we want, I think this just correspond to this benchmark

https://github.com/b-wagn/hash-sig/blob/287517a763edba7e518b0c1ee5beb868f26f1f66/benches/benchmark_poseidon_top_level.rs#L111C5-L111-L116 that you can run with `cargo bench` and probably by commenting out the other calls to `benchmark_signature_scheme` that you will not need, only this should be relevant

```

// benchmarking lifetime 2^32 - hashing optimized
    benchmark_signature_scheme::<SIGTopLevelTargetSumLifetime32Dim64Base8>(
        c,
        &format!(
            "Top Level TS, Lifetime 2^32, Activation 2^{MAX_LOG_ACTIVATION_DURATION}, Dimension 64, Base 8 (Hashing Optimized)"
        ),
    );```

**bridge-bot** 16:03
<tcoratger> Hey @unnawut 

What do you think to have this kind of subspec here in Python? https://github.com/leanEthereum/leanSpec/pull/11

I just took your markdown about the chain constant and transformed it into Python. For the `uint64` I used an ultra simplistic type that I just defined on purpose. If this kind of simple thing is our unique blocker then we can just define super simple types meanwhile and just change when needed, this is a super simple PR just to switch this to any `uint64` we want.

**bridge-bot** 16:43
<unnawut> re: **@tcoratger**
> Hey @unnawut 

What do you think to have this kind of subspec here in Python? https://github.com/leanEthereum/leanSpec/pull/11

I just took your markdown about the chain constant and transformed it into Python. For the uint64 I used an ultra simplistic type that I just defined on purpose. If this kind of simple thing is our unique blocker then we can just define super simple types meanwhile and just change when needed, this is a super simple PR just to switch this to any uint64 we want.
Thanks! What would it look like if we were to define a generic type e.g. a List that takes a type and max_length?

**bridge-bot** 16:47
<tcoratger> For some followup pr you mean? because for this one we don’t need list no? These are just constants no?

**bridge-bot** 16:47
<unnawut> re: **@tcoratger**
> For some followup pr you mean? because for this one we don’t need list no? These are just constants no?
yeah sorry I meant follow up PRs

**bridge-bot** 16:48
<tcoratger> We have a usage of list here for example https://github.com/leanEthereum/leanSpec/blob/36a137e161a4ed796d0862da2cd47849e068eafb/src/lean_spec/subspecs/poseidon2/permutation.py#L51C5-L51C26

**bridge-bot** 16:58
<tcoratger> re: **@tcoratger**
> Hey @unnawut 

What do you think to have this kind of subspec here in Python? https://github.com/leanEthereum/leanSpec/pull/11

I just took your markdown about the chain constant and transformed it into Python. For the uint64 I used an ultra simplistic type that I just defined on purpose. If this kind of simple thing is our unique blocker then we can just define super simple types meanwhile and just change when needed, this is a super simple PR just to switch this to any uint64 we want.
Let me know if https://github.com/leanEthereum/leanSpec/pull/11 makes sense, I can merge and we can iterate, no problem if we need to further modify any parameter

**bridge-bot** 17:00
<tcoratger> ———

Also as Benedikt is on vacation for a few weeks and he had done a first review before leaving, I merged this one https://github.com/leanEthereum/leanSpec/pull/9 so that you guys have a first idea of the XMSS spec (this may evolve and Benedikt may make changes but this is a first scaffolding).

**bridge-bot** 17:03
<Klean_b> re: **@tcoratger**
> About the benchmarking of the key generation with the set of parameters that we want, I think this just correspond to this benchmark

https://github.com/b-wagn/hash-sig/blob/287517a763edba7e518b0c1ee5beb868f26f1f66/benches/benchmark_poseidon_top_level.rs#L111C5-L111-L116 that you can run with cargo bench and probably by commenting out the other calls to benchmark_signature_scheme that you will not need, only this should be relevant


// benchmarking lifetime 2^32 - hashing optimized
    benchmark_signature_scheme::<SIGTopLevelTargetSumLifetime32Dim64Base8>(
        c,
        &format!(
            "Top Level TS, Lifetime 2^32, Activation 2^{MAX_LOG_ACTIVATION_DURATION}, Dimension 64, Base 8 (Hashing Optimized)"
        ),
    );
Okay I will still need to modify it to test 2^10to2^16 lifetimes then re run

**bridge-bot** 17:28
<unnawut> re: **@tcoratger**
> Let me know if https://github.com/leanEthereum/leanSpec/pull/11 makes sense, I can merge and we can iterate, no problem if we need to further modify any parameter
Ah ok! Logically makes sense and the field conditions look accurate. If we should discuss the specs formatting separately, this PR looks good to me.

**bridge-bot** 17:29
<unnawut> Formatting/structuring wise, I do have a general feeling though that this is quite a lot of python/pydantic boilerplate. E.g. it takes a field with default=4000 to mean it is a constant with value 4000. It's not too obvious from specs reading perspective.

**bridge-bot** 17:29
<unnawut> Or maybe this is just me being naive 🙇‍♂️

**bridge-bot** 17:37
<unnawut> re: **@unnawut**
> Formatting/structuring wise, I do have a general feeling though that this is quite a lot of python/pydantic boilerplate. E.g. it takes a field with default=4000 to mean it is a constant with value 4000. It's not too obvious from specs reading perspective.
But for type definitions like` uint64 = Annotated[int, Field(ge=0, lt=UINT64_MAX)] `I think it's fine and I like its descriptiveness. Plus we can hide its definition away in e.g.` types.py `and only see its import everywhere else.

**bridge-bot** 17:38
<tcoratger> Yep I’m working right now on a modification taking into account your comments, will share the update soon

**bridge-bot** 17:46
<tcoratger> @unnawut should be fixed in the last commit, let me know if this is ok to you (don’t hesitate to let comments on the pr or to approve if everything is fine to you)

**bridge-bot** 17:48
<unnawut> re: **@tcoratger**
> @unnawut should be fixed in the last commit, let me know if this is ok to you (don’t hesitate to let comments on the pr or to approve if everything is fine to you)
Woah amazing! Thank you!

**bridge-bot** 17:49
<unnawut> I'm happy to try bring the rest of the specs over

**bridge-bot** 17:54
<tcoratger> re: **@unnawut**
> I'm happy to try bring the rest of the specs over
Nice I’ve just merged (feel free to iterate from here). You can modify anything you want

I’ll fix the small ci issue soon but this still work

**bridge-bot** 18:07
<Benewagner> re: **@Klean_b**
> Okay I will still need to modify it to test 2^10to2^16 lifetimes then re run
You should not change any lifetime constants but activation duration which is input into key gen.

**bridge-bot** 18:11
<Benewagner> The lifetime constant is just fixed to 2^32

**bridge-bot** 18:22
<Klean_b> re: **@Benewagner**
> You should not change any lifetime constants but activation duration which is input into key gen.
Alright got it

**bridge-bot** 18:26
<barnabasbusa> re: **@Benewagner**
> The lifetime constant is just fixed to 2^32
lifetime generally means in seconds or in slots ?

**bridge-bot** 18:32
<unnawut> re: **@barnabasbusa**
> lifetime generally means in seconds or in slots ?
definitely slots


### 2025-08-21

**bridge-bot** 08:54
<gr3999> re: **@barnabasbusa**
> lifetime generally means in seconds or in slots ?
lifetime = how many times can you sign (since these scheme are extended form of one time signature schemes).

if in current beacon scenario, it would be epochs (thats why you will see some epoch terminology here and there)
but for our current case of pqdevnet we are using 3SF mini where validators vote in all slots, so lifetime here is slots.

but may be we have some different finality mechanism where all validators have some other frequency of voting, so lifetime there would mean that instances there.

also note that extra signature is consumed each time validator proposes, but in terms of the lifetime numbers but all those will be inconsequential to the lifetime number we will choose.

**bridge-bot** 09:02
<gr3999> by the way Justin/Benedikt/Thomas:

will we be keeping track of last signed leaf index of a validator in the state or leave the security of the signature totally up to the validator? This will be relvant for e.g. there isa fresh instance of validator being spinned up on a new machine or system crash?

also what if the signature was on wire and not included, but has been revealed to the world, so validator can't actually use that index again. There is another edge case in that scenario that validator signed, signature onwire and disk crash so validator doesn't know that it actually consumed some particular lead index

**bridge-bot** 09:03
<gr3999> re: **@gr3999**
> by the way Justin/Benedikt/Thomas:

will we be keeping track of last signed leaf index of a validator in the state or leave the security of the signature totally up to the validator? This will be relvant for e.g. there isa fresh instance of validator being spinned up on a new machine or system crash?

also what if the signature was on wire and not included, but has been revealed to the world, so validator can't actually use that index again. There is another edge case in that scenario that validator signed, signature onwire and disk crash so validator doesn't know that it actually consumed some particular lead index
ahh I realize the easy solution to this is that slot is the index, in which case lifetime will always be slots, except when validator also has to sign block proposal, but the solution to that could be a second key to sign that

**bridge-bot** 09:04
<khovratovich> re: **@gr3999**
> by the way Justin/Benedikt/Thomas:

will we be keeping track of last signed leaf index of a validator in the state or leave the security of the signature totally up to the validator? This will be relvant for e.g. there isa fresh instance of validator being spinned up on a new machine or system crash?

also what if the signature was on wire and not included, but has been revealed to the world, so validator can't actually use that index again. There is another edge case in that scenario that validator signed, signature onwire and disk crash so validator doesn't know that it actually consumed some particular lead index
keeping the last index for each validator can be quite expensive

**bridge-bot** 09:05
<khovratovich> yes indeed the slot should be the index so that each validator can deduce the index to sign

**bridge-bot** 09:07
<gr3999> so we will need to enroll two pks for the validator, one for attestation, other for proposal. infacct one for each type if one has to also sign other messages like slashing

Or we can do index = slot * 10 + key_type , where key types range from 0 to 9, but then we need 10X key space for e.g. where we provision for 10 such type of messages

**bridge-bot** 09:10
<ch4r10t33r> re: **@gr3999**
> so we will need to enroll two pks for the validator, one for attestation, other for proposal. infacct one for each type if one has to also sign other messages like slashing

Or we can do index = slot * 10 + key_type , where key types range from 0 to 9, but then we need 10X key space for e.g. where we provision for 10 such type of messages
Generating multiple keys with 2^18 lifetime can be time consuming. Can't we use the same pk for all these attestations (but use it only once per each data)?

**bridge-bot** 09:12
<gr3999> we can in essence generate keys for different lifetimes as per their anticipated use (so proposal one will be smaller lifetimes) and then hash root them to get the one final pk, because signature is actual ots signature plus merkle proof to the root

**bridge-bot** 09:14
<Benewagner> re: **@gr3999**
> so we will need to enroll two pks for the validator, one for attestation, other for proposal. infacct one for each type if one has to also sign other messages like slashing

Or we can do index = slot * 10 + key_type , where key types range from 0 to 9, but then we need 10X key space for e.g. where we provision for 10 such type of messages
You can also pack the Attestation and proposal in one message and sign them together?

**bridge-bot** 09:15
<gr3999> attestation will be independently aggregated so will need to be independently signed

**bridge-bot** 09:20
<ch4r10t33r> re: **@gr3999**
> we can in essence generate keys for different lifetimes as per their anticipated use (so proposal one will be smaller lifetimes) and then hash root them to get the one final pk, because signature is actual ots signature plus merkle proof to the root
I’m not sure I fully understand, could you please elaborate? Are you suggesting that we generate two separate keys (each with different lifetimes), then concatenate them and derive a hash root? And afterward, use the individual keys separately for signing proposals and attestations, while managing their states independently?

**bridge-bot** 09:29
<gr3999> > concatenate them
ssz hash tree root of the list of all pk of keys types of a validator, but yes in essence

**bridge-bot** 09:30
<gr3999> > use the individual keys separately for signing proposals and attestations, while managing their states
state is key index which is slot, and then the signing is merkle proof to the final root, not much of a state to manage (anyway we  will do that for the extended signature)

**bridge-bot** 09:32
<gr3999> re: **@gr3999**
> so we will need to enroll two pks for the validator, one for attestation, other for proposal. infacct one for each type if one has to also sign other messages like slashing

Or we can do index = slot * 10 + key_type , where key types range from 0 to 9, but then we need 10X key space for e.g. where we provision for 10 such type of messages
Or we do the `index = slot * 10 + key_type ` bit here, but then we will anyway have to gen more leaf keys

**bridge-bot** 09:36
<gr3999> Or we enroll all key types pks in the validator in the state list. but then we also will need to modify validator type via hardfork each time we want to use key for something new. however that might not happen too often (or even ever) as from beacon we already know what key types we need. 

but in any case we will need to generate keys for each type of messages we might want to sign in a slot

**bridge-bot** 09:41
<gr3999> Or we track the last used key index of the validators, which isn't actually hard (monotonically bump up the index as per the last message seen) 

but has the issue of the validator signing and publishing some message and if not being included in state and also validator loosing its DB lets say in a disk crash and not knowing if it used the index post the last index the state would show

**bridge-bot** 09:45
<gr3999> re: **@gr3999**
> Or we track the last used key index of the validators, which isn't actually hard (monotonically bump up the index as per the last message seen) 

but has the issue of the validator signing and publishing some message and if not being included in state and also validator loosing its DB lets say in a disk crash and not knowing if it used the index post the last index the state would show
however this is resolvable if each time on a fresh install/crash restore validator bumps its index by lets say 1000 and then continue further. its no more riskier than loosing the slashing protection db (however this risk analysis might need to be thought through properly)

**bridge-bot** 09:47
<unnawut> What about tracking the global index for each action type? And then sign by that global index?

**bridge-bot** 09:47
<ch4r10t33r> re: **@gr3999**
> Or we do the index = slot * 10 + key_type  bit here, but then we will anyway have to gen more leaf keys
What is the `key_type` here?

**bridge-bot** 09:47
<unnawut> e.g. say latest index of state.slashings

**bridge-bot** 09:48
<Benewagner> I think for aggregation it would be good if all used the same index.

**bridge-bot** 10:50
<gr3999> re: **@unnawut**
> What about tracking the global index for each action type? And then sign by that global index?
global as in?

**bridge-bot** 10:50
<gr3999> re: **@ch4r10t33r**
> What is the key_type here?
for e.g 0 for attestation, 1 for proposal ...

**bridge-bot** 13:07
<corcoranwill> @gr3999 @unnawut @KolbyML <@543071464212004864> <@269786774660710400> @noopursingh23 @asqyzeron @mo_0x2 you have all been added to the PM repo and should be able to modify the project board and affiliated issued in the PM repo.

**corcoranwill** 14:39
https://github.com/leanEthereum/pm/blob/main/breakout-rooms/leanConsensus/pq-interop/meetings/meeting-06.md

**corcoranwill** 14:39
link to recording within

**bridge-bot** 14:47
<corcoranwill> re: **@corcoranwill**
> @gr3999 @unnawut @KolbyML <@543071464212004864> <@269786774660710400> @noopursingh23 @asqyzeron @mo_0x2 you have all been added to the PM repo and should be able to modify the project board and affiliated issued in the PM repo.
GOAL:

By next Wed, can we aim to finish enumerating everything that needs to be done in order to ship pq-devnet-0:
- Remove items that I added that do not need to be there (h/t @unnawut for already doing his)
- Add items that were missed
- Make sure every item has an assignee (let me know if anyone needs to be added to the repo)
- Establish any parent / child dependencies
- Set a tenative due date

**bridge-bot** 14:53
<unnawut> re: **@gr3999**
> global as in?
As in derived from the state. E.g. for slashing: `sign(slashing_message, slashing_key, length(state.slashings))`?

**bridge-bot** 14:53
<unnawut> re: **@gr3999**
> so we will need to enroll two pks for the validator, one for attestation, other for proposal. infacct one for each type if one has to also sign other messages like slashing

Or we can do index = slot * 10 + key_type , where key types range from 0 to 9, but then we need 10X key space for e.g. where we provision for 10 such type of messages
to address this point

**potuz** 20:40
Pretty please 🥺: Can someone add me to this TG channel? Unfortunately it seems most activity is there, rendering the Discord channel unreadable.

**bridge-bot** 20:50
<barnabasbusa>
[attachment: file_2.jpg]


### 2025-08-22

**sky.cactus** 04:22
Someone should put together an EF grant to improve the bridge bot so it is more useful.
Someone should put together another EF grant to convince people that Telegram is terrible and they should use Discord.

**corcoranwill** 12:49
[attachment: image.png]
[attachment: image.png]

**corcoranwill** 12:50
Hey <@889157410923614209> - I will answer your DM here so others see.  ( cc: <@792822129019584562> etc )

**corcoranwill** 12:51
I created two Milestones in the Issues log : pq-devnet-0 and pq-devnet-1.  Now you can associate Issues on the Project Board with the correct Milestone

**corcoranwill** 12:51
I set the date for 0 to 9.10.25 and 1 to 10.6.25

**bridge-bot** 12:52
<corcoranwill>
[attachment: file_3.jpg]

**bridge-bot** 14:11
<gr3999> just want to add a clarification for devnet-0: 

there WILL be validator voting but without signatures, I will also add some more changes to @unnawut 's PR to add few more things in state for this

**jveer634** 17:55
Hello <@836720546842148864> 

I have filled the form for PQ interop meetings calendar like  2 times and haven't got any reply for that

**corcoranwill** 18:00
Can you post the link here?  I am not aware of a calendar form

**bridge-bot** 18:14
<unnawut> re: **@gr3999**
> just want to add a clarification for devnet-0: 

there WILL be validator voting but without signatures, I will also add some more changes to @unnawut 's PR to add few more things in state for this
I think only 3 comments left in my PR that I'd love your inputs before I finish it off, so we can start new PRs for specific changes/additions. Can you help check? @gr3999

1. gossip/reqresp protocol ID structure

2. ENR for ed25519. Kolby mentioned it should be supported but I just want to confirm with you also

3. naming block vs lean_block

**bridge-bot** 18:21
<unnawut> Btw, I got asked whether we're going for md or python specs, so just for clarity, to avoid specs delay I think we should stick to the markdown specs as source of truth for devnet0 (interop without pqsig)

I'll try port the entire devnet0 markdown specs to python next week so we can decide md vs python before going into devnet1.

**bridge-bot** 18:26
<gr3999> re: **@unnawut**
> I think only 3 comments left in my PR that I'd love your inputs before I finish it off, so we can start new PRs for specific changes/additions. Can you help check? @gr3999

1. gossip/reqresp protocol ID structure

2. ENR for ed25519. Kolby mentioned it should be supported but I just want to confirm with you also

3. naming block vs lean_block
will review by tomorrow and close anything left in DM with you


### 2025-08-23

**jveer634** 11:20
https://docs.google.com/forms/d/e/1FAIpQLSfMFEJmyVgjLuiipgxprEkiQXwwK3F_PfGbWvU8ZmV6e_ka0A/viewform

**jveer634** 11:21
I took from the interops issue https://github.com/ethereum/pm/issues/1694

**grapebaba** 11:24
This is l2 interop not PQ interop

**jveer634** 11:25
Oh.. how can i get the PQ interop calendar  ?

**grapebaba** 11:27
https://calendar.google.com/calendar/u/0/embed?src=c_upaofong8mgrmrkegn7ic7hk5s@group.calendar.google.com

**bridge-bot** 14:40
<gr3999> so for confirmation, validator pk (tree root) = 8 FE = 248 bits? (for our chosen params) ?


### 2025-08-24

**potuz** 16:52
<@&595685821026271242>


### 2025-08-25

**bridge-bot** 09:09
<unnawut> re: **@tcoratger**
> Here you have the candidate that should be the one to pick: https://github.com/leanEthereum/leanSpec/pull/9

Should be this one https://github.com/b-wagn/hash-sig/blob/287517a763edba7e518b0c1ee5beb868f26f1f66/src/signature/generalized_xmss/instantiations_poseidon_top_level.rs#L85
Is there an easy way to calculate the signature size by plugging the params from https://github.com/leanEthereum/leanSpec/pull/9/files#diff-08804a712172c6f21080d7b0e13ffa13bc2789648a62bb41be7b31bbb1934185

into https://github.com/b-wagn/hashsig-parameters ? Or other better ways?

**bridge-bot** 09:19
<tcoratger> re: **@unnawut**
> Is there an easy way to calculate the signature size by plugging the params from https://github.com/leanEthereum/leanSpec/pull/9/files#diff-08804a712172c6f21080d7b0e13ffa13bc2789648a62bb41be7b31bbb1934185

into https://github.com/b-wagn/hashsig-parameters ? Or other better ways?
Yes here you have a dedicated function https://github.com/b-wagn/hashsig-parameters/blob/95a80bcd3ac73f67d9a322a83b2b6819d36a5c66/parameters/common.py#L155

But I’m not sure this repo was updated with the last top level encoding paper thing, do you know if this is the case @khovratovich? I don’t know if this will necessarily change the function here

**bridge-bot** 09:23
<khovratovich> re: **@tcoratger**
> Yes here you have a dedicated function https://github.com/b-wagn/hashsig-parameters/blob/95a80bcd3ac73f67d9a322a83b2b6819d36a5c66/parameters/common.py#L155

But I’m not sure this repo was updated with the last top level encoding paper thing, do you know if this is the case @khovratovich? I don’t know if this will necessarily change the function here
this one was not updated AFAIK

**bridge-bot** 09:25
<Benewagner> The correct script / repo is linked in the most recent paper and the hashsig rust code repo

**bridge-bot** 09:25
<Benewagner> There is an equivalent function

**bridge-bot** 09:27
<tcoratger> FYI @unnawut : https://github.com/b-wagn/hypercube-hashsig-parameters/blob/9b08163f7e916ddbd8676d4d49e60438c891862f/hypercube.py#L341

**bridge-bot** 14:05
<tcoratger> Hey,

For your information, I've just merged this one into the spec: https://github.com/leanEthereum/leanSpec/pull/6 which introduces the appropriate Poseidon2 round constants from the paper using this script: https://github.com/HorizenLabs/poseidon2/blob/main/poseidon2_rust_params.sage

**bridge-bot** 14:12
<gr3999> just fyi: have started the PR for adding the STF, will likely complete by tomorrow

**bridge-bot** 14:12
<Kami_official0531> I wanted to test (benchmark) Ream's 3sf-mini implementation inside a zkVm (particularly the process_block operation https://github.com/ReamLabs/ream/blob/master/crates/common/consensus/lean/src/lib.rs#L43). 
Since there are no spec-tests data for pre and post state and block snappy files like we had for beacon states and beacon blocks, what would be the correct way to myself create mock data for Lean state and block in order to benchmark it inside zkVm?

**bridge-bot** 16:37
<unnawut> re: **@Kami_official0531**
> I wanted to test (benchmark) Ream's 3sf-mini implementation inside a zkVm (particularly the process_block operation https://github.com/ReamLabs/ream/blob/master/crates/common/consensus/lean/src/lib.rs#L43). 
Since there are no spec-tests data for pre and post state and block snappy files like we had for beacon states and beacon blocks, what would be the correct way to myself create mock data for Lean state and block in order to benchmark it inside zkVm?
Hey Utsav I'm not sure this group can answer about 3SF-mini in zkVM since we're focusing on pqsignature right now.

But pqdevnet0 specs wise, Gaijinder is writing the STF functions at the moment. Once that's done we should be able convert to full python specs. Not sure how far it would still be from python specs to generating test vectors. <@592004585506340885> @mo_0x2 do you know, for the leanSpec repo to generate test vectors?

**bridge-bot** 16:50
<Kami_official0531> re: **@unnawut**
> Hey Utsav I'm not sure this group can answer about 3SF-mini in zkVM since we're focusing on pqsignature right now.

But pqdevnet0 specs wise, Gaijinder is writing the STF functions at the moment. Once that's done we should be able convert to full python specs. Not sure how far it would still be from python specs to generating test vectors. <@592004585506340885> @mo_0x2 do you know, for the leanSpec repo to generate test vectors?
aah I see sorry for that. 
Alright then I'll wait for the STF functions to be completed.

**bridge-bot** 19:34
<mo_0x2> re: **@unnawut**
> Hey Utsav I'm not sure this group can answer about 3SF-mini in zkVM since we're focusing on pqsignature right now.

But pqdevnet0 specs wise, Gaijinder is writing the STF functions at the moment. Once that's done we should be able convert to full python specs. Not sure how far it would still be from python specs to generating test vectors. <@592004585506340885> @mo_0x2 do you know, for the leanSpec repo to generate test vectors?
Do you mean here generating test vectors to be run against client implementations? That hasn't been explored yet but it's a conversation I'd be happy to be a part of.

**bridge-bot** 19:43
<mo_0x2> We use pytest plugins for this in execution-spec-tests which is an approach I'd highly recommend as pytest does a lot of the heavy lifting. There's a concept of filling tests using the specs as the source and then the execution of those tests against clients. We'd need to explore what vectors should look like, payloads, etc and go from there. I'm not familiar with how the current consensus test vectors look so I have some disconnect there.

**bridge-bot** 20:31
<tcoratger> re: **@Kami_official0531**
> aah I see sorry for that. 
Alright then I'll wait for the STF functions to be completed.
Exactly, we're trying to operate step by step here. We started by defining the spec for some crypto ingredients because they're independent of the rest, so we can move at our own pace.

But we're starting to move toward the full consensus spec, step by step.

- We started here with some chain model constants: https://github.com/leanEthereum/leanSpec/pull/11
- I'll then build on this one: https://github.com/leanEthereum/leanSpec/pull/15 in order to start completing the spec with the STF and 3SF mini in Python.

Once we have this, I'll check how to properly test it by establishing reference vectors and cases to test everything as reliably as possible.

This won't help you much with your question, but we've started doing this here http://github.com/leanEthereum/leanSpec/blob/main/tests/lean_spec/subspecs/poseidon2/test_permutation.py for the Poseidon permutation in order to have a reference test that should test the Poseidon2 behavior completely. I hope to do the same with the rest of the spec.

**bridge-bot** 20:42
<tcoratger> re: **@gr3999**
> just fyi: have started the PR for adding the STF, will likely complete by tomorrow
please ping me when ready, I’ll check this and start the traduction in Python to move forward on the STF + 3SF mini

**bridge-bot** 21:38
<Kami_official0531> thanks a lot @mo_0x2 @tcoratger I'll wait for developments and maybe look myself into it as well.


### 2025-08-26

**bridge-bot** 08:19
<unnawut> re: **@tcoratger**
> FYI @unnawut : https://github.com/b-wagn/hypercube-hashsig-parameters/blob/9b08163f7e916ddbd8676d4d49e60438c891862f/hypercube.py#L341
@khovratovich @Benewagner I'm try to double check that I'm generating parameters for the specs in https://github.com/leanEthereum/leanSpec/pull/9/files#diff-08804a712172c6f21080d7b0e13ffa13bc2789648a62bb41be7b31bbb1934185 

So I printed more columns to compare. I'm getting the same values as most of the xmss specs PR, but I'm still missing one:

- Mapping: [XMSS Specs PR] -> [hypercube-hashsig-parameters]

*- MESSAGE_LENGTH -> ?*
- LOG_LIFETIME = 32 -> log_lifetime = 32
- DIMENSION = 64 -> num_chains = 64
- BASE = 8 -> chain_length = 8
- FINAL_LAYER = 77 -> domain_layer = 77
- TARGET_SUM = 375 -> exact match
- PARAMETER_LEN = 5 -> exact match
- TWEAK_LEN_FE = 2 -> exact match
- MSG_LEN_FE = 9 -> fixed value of 9 in the generator
- RAND_LEN_FE = 7 -> exact match
- HASH_LEN_FE = 8 -> exact match
- CAPACITY = 9 -> exact match
- POS_OUTPUT_LEN_PER_INV_FE = 15 -> mh_elements_per_invocation = 15
- POS_INVOCATIONS = 1 -> mh_pos_invocations = 1

The closest constant to the spec's `MESSAGE_LENGTH` is the generator's `PERMUTATION_WIDTH_MESSAGE_HASH` but it's set to 24 so I'm not sure. 

Can I safely assume that `hypercube-hashsig-parameters` works with `MESSAGE_LENGTH` by default?

**bridge-bot** 08:19
<unnawut>
[attachment: file_4.jpg]

**bridge-bot** 09:15
<Benewagner> Message length in field element is just set high enough such that you can encode 32 bytes with it, and the script (and code) asserts somewhere that this is not too large for hashing it with tweaks etc using Poseidon 24

**bridge-bot** 09:20
<unnawut> Thanks!

**bridge-bot** 12:10
<gr3999> re: **@tcoratger**
> please ping me when ready, I’ll check this and start the traduction in Python to move forward on the STF + 3SF mini
Almost there, but will still need a few hours, but hoping to wrap it up today itself. 

here is the draft PR: https://github.com/leanEthereum/leanSpec/pull/15

**bridge-bot** 18:00
<gr3999> re: **@gr3999**
> Almost there, but will still need a few hours, but hoping to wrap it up today itself. 

here is the draft PR: https://github.com/leanEthereum/leanSpec/pull/15
I am mostly done, but will do another 2-3 rounds of self review and refinement, in any case lets pre discuss this tomorrow @unnawut before we have the PQ call. I will coordinate with you directly for that.

Post this, will followup with the forkchoice specs, which I will intend to complete by friday but shouldn't stop teams, genesis generators, spec tests team to start running.

**bridge-bot** 19:35
<tcoratger> re: **@gr3999**
> I am mostly done, but will do another 2-3 rounds of self review and refinement, in any case lets pre discuss this tomorrow @unnawut before we have the PQ call. I will coordinate with you directly for that.

Post this, will followup with the forkchoice specs, which I will intend to complete by friday but shouldn't stop teams, genesis generators, spec tests team to start running.
Yep no problem, just let me know when the one with the stf is, let us say at a « final state » so that I can translate into python and see how we can arrange this cleanly.

I'm just waiting for that moment to be sure that the markdown I'll study will be the one that best represents your needs as client teams and check how I can transform into an Ethereum spec 🙂


### 2025-08-27

**bridge-bot** 09:19
<noopursingh23> <@836720546842148864> can you please provide write access to me for PQ interop task list

**bridge-bot** 12:33
<corcoranwill> re: **@noopursingh23**
> <@836720546842148864> can you please provide write access to me for PQ interop task list
Hey @noopursingh23 are you referring to the project board?

**bridge-bot** 12:35
<noopursingh23> yes

**bridge-bot** 12:35
<corcoranwill>
[attachment: file_5.jpg]

**bridge-bot** 12:35
<corcoranwill> this your handle?

**bridge-bot** 12:35
<noopursingh23> yes

**bridge-bot** 12:35
<corcoranwill> I sent the invite last week

**bridge-bot** 12:36
<corcoranwill> I will canel it and send it again

**bridge-bot** 12:37
<corcoranwill> looks like you are in now

**bridge-bot** 12:37
<noopursingh23> its ok.. I accepted it, it was still valid

**bridge-bot** 12:37
<noopursingh23> Thank you !

**bridge-bot** 12:38
<corcoranwill> you got it.  let me know if you have any issues accessing / editing the project board

**corcoranwill** 12:41
https://github.com/ethereum/pm/issues/1698

**corcoranwill** 12:42
Reminder: PQ Interop starts in ~90 min.  Please review the agenda / project board and comment on the agenda issue if anything is missing

**bridge-bot** 15:03
<unnawut> Rought dates I managed to note down from today’s call,  might be wrong

29 aug - devnet0 specs done
5 sep - all clients finish implementing devnet0 specs
12 sep - spec test vectors ready for client to implement
19 sep - 
26 sep - successful devnet0 interop
3 oct - initial discussion(s) on devnet1 with pqsig

**bridge-bot** 15:05
<corcoranwill> re: **@unnawut**
> Rought dates I managed to note down from today’s call,  might be wrong

29 aug - devnet0 specs done
5 sep - all clients finish implementing devnet0 specs
12 sep - spec test vectors ready for client to implement
19 sep - 
26 sep - successful devnet0 interop
3 oct - initial discussion(s) on devnet1 with pqsig
Thanks @unnawut I will gladly make milestones for these so issues in the PM repo can be assigned to them

**bridge-bot** 15:09
<corcoranwill> <@543071464212004864> here is the forkmon repo (h/t @asqyzeron )

UPDATE: @asqyzeron please confirm that is the correct repo

**bridge-bot** 15:09
<corcoranwill> https://github.com/ethereum/nodemonitor

**bridge-bot** 15:12
<junsong_eth> re: **@corcoranwill**
> <@543071464212004864> here is the forkmon repo (h/t @asqyzeron )

UPDATE: @asqyzeron please confirm that is the correct repo
Got it, I guess it's correct. Targetting the minimum functionality like forkmon would be more feasible than Dora.

https://github.com/leanEthereum/pm/issues/20
I guess building a forkmon for lean is under this issue, but I can make new issue and self-assign me as well.

**frangio_** 17:30
one of the reasons the discord channel is unreadable is that bridged replies aren't rendered correctly. only the first paragraph of a reply appears quoted, and the rest looks like part of the new message

**bridge-bot** 19:56
<asqyzeron> re: **@corcoranwill**
> https://github.com/ethereum/nodemonitor
yes this is the one. I initially thought that was another one (sorry for the false info @unnawut) which this one seems to be forked off - but it's the one that ethpandaops is using.

**bridge-bot** 20:32
<tcoratger> @gr3999 and @unnawut please let me know if this one is ok for you and I’ll merge? https://github.com/leanEthereum/leanSpec/pull/18

(I just took the .md containers and transform into python so nothing fancy here)


### 2025-08-28

**bridge-bot** 04:12
<unnawut> re: **@tcoratger**
> @gr3999 and @unnawut please let me know if this one is ok for you and I’ll merge? https://github.com/leanEthereum/leanSpec/pull/18

(I just took the .md containers and transform into python so nothing fancy here)
Super fast work! Similar question to the previous PR on readability, is there a way to represent this:

```

historical_block_hashes: Annotated[
    list[Bytes32],
    Field(max_length=DEVNET_CONFIG.historical_roots_limit),
]
```


closer to this?

```

historical_block_hashes: List[Bytes32, DEVNET_CONFIG.historical_roots_limit]```

**bridge-bot** 15:19
<tcoratger> @gr3999 @unnawut These ones are ready for merge when you validate: 
- https://github.com/leanEthereum/leanSpec/pull/19
- https://github.com/leanEthereum/leanSpec/pull/20


### 2025-08-29

**bridge-bot** 00:08
<corcoranwill> Eng goal: successfully launch a series of devnets focused on aggregating post-quantum multiSig signatures used for attesting to the validity of block headers.  

This effort, PQ Interop is the first in a series of targeted, iterative devnets on the path to leanConsensus aka "beacon chain 2.0" a consensus protocol featuring post-quantum security, finality in seconds, real-time snarkification on a CPU

**bridge-bot** 00:08
<corcoranwill> re: **@corcoranwill**
> Eng goal: successfully launch a series of devnets focused on post-quantum multiSig signatures.  This is the first step on the path to leanConsensus aka "beacon chain 2.0" a consensus protocol featuring post-quantum security, finality in seconds, real-time snarkification on a CPU

**bridge-bot** 06:47
<unnawut> For configuring peer addresses, is exposing cli argument `--bootnodes <enr1,enr2,enr3,...>` enough? This is ream's default way to config the peer addresses currently

**bridge-bot** 07:02
<salakhiev> what if there are dozens or hundreds of addresses?
Maybe we should also be able to load them from nodes.yaml

**bridge-bot** 07:25
<gr3999> re: **@unnawut**
> For configuring peer addresses, is exposing cli argument --bootnodes <enr1,enr2,enr3,...> enough? This is ream's default way to config the peer addresses currently
the config generator would also generate the ENRs I believe in a file right <@412614104222531604> / <@808969530608451584> ? so ability to pick from file would be good to have

**bridge-bot** 07:29
<parithoshj> re: **@gr3999**
> the config generator would also generate the ENRs I believe in a file right <@412614104222531604> / <@808969530608451584> ? so ability to pick from file would be good to have
The config generator won't, but once you deploy the devnet - ansible would do a post task where it fetches all the enrs + enodes and puts it into a file. It looks like this:
https://github.com/ethpandaops/fusaka-devnets/tree/master/network-configs/devnet-3/metadata

but yeah you can expect a nodes.yaml file, that feels like a standard way to go forward

**bridge-bot** 07:47
<gr3999> re: **@parithoshj**
> The config generator won't, but once you deploy the devnet - ansible would do a post task where it fetches all the enrs + enodes and puts it into a file. It looks like this:
https://github.com/ethpandaops/fusaka-devnets/tree/master/network-configs/devnet-3/metadata

but yeah you can expect a nodes.yaml file, that feels like a standard way to go forward
how do you peer the nodes, restart them with the nodes.yaml? the better way would be to build a nodes.yaml in the config generator itself and sort of assign the enrs

**bridge-bot** 07:53
<parithoshj> re: **@gr3999**
> how do you peer the nodes, restart them with the nodes.yaml? the better way would be to build a nodes.yaml in the config generator itself and sort of assign the enrs
we normally start one bootnode, take its values and then start the other nodes. the bootnode ofc has no enr/enode info of the other nodes

**bridge-bot** 08:00
<gr3999> that might not just work here because we Zeam are not adding discovery, so we won't be able to discover other peers and would need a flat list to begin with, so would be good if we can pre generate the ENRs

**bridge-bot** 08:03
<parithoshj> Is it just a limitation for now or for later as well?

if so:
- we need to be able to pass a sk to the client and get an enr we can predict
- logic in the genesis generator to do the same

**bridge-bot** 08:15
<gr3999> well my comment was for now 

but I take that back as well for zeam because right now we are running a rust libp2p bridge so it we will be able to do what is the current mechanism. ream would be able to do as well and I suppose quadrivium as well @salakhiev ?

**bridge-bot** 08:21
<salakhiev> I think we discussed previously that there won't be discovery mechanism for now, so we will be just adding nodes from nodes.yaml

**bridge-bot** 08:26
<gr3999> re: **@parithoshj**
> Is it just a limitation for now or for later as well?

if so:
- we need to be able to pass a sk to the client and get an enr we can predict
- logic in the genesis generator to do the same
ok so we need to have this logic, generating enr from sk and assigned ip/port configuration should be a client independent process, so any client cli can be used in this, zeam can provide this in its cli cc <@822475622956662814> 

then we can add its invocation in genesis generator

**bridge-bot** 09:04
<grapebaba> https://github.com/blockblaz/zeam/issues/130 created an issue for this


### 2025-08-30

**bridge-bot** 21:35
<tcoratger> Hi everyone,

Just an update on the progress of the spec.

- For the past few days, I've been working on the full spec for the signature scheme and merged it today here: https://github.com/leanEthereum/leanSpec/pull/24. Initially, I thought we could just have a spec for the `verify` but with empty implementations for the `key_gen` and `sign` algorithms. But now that we had the reference implementation in Rust, it didn't take much time to translate it to Python, so I just did it. Also, I merged directly because we have lots of tests to cover the implementation and they all pass. Also, this is just a preliminary version and Benedikt/Dmitry will definitely want to take a look at it to fix some details. In any case, it's ready and merged to main. I've created 2 sets of constant parameters: the other for "production" like the devnet and another ones for tests so that we can run the test suite and play with it without having to wait a lot for the key generation to happen.

TLDR: you have now the `key_gen`, `sign` and `verify` methods available in the Python.

- The PR about the containers here https://github.com/leanEthereum/leanSpec/pull/18 is also merged on main, meaning that we should already have a good number of containers, sufficient for what we want to work with (at least in the short term).

- Same about the toy proposer selection algo: https://github.com/leanEthereum/leanSpec/pull/19.

- Networking subspec skeleton was also merged here https://github.com/leanEthereum/leanSpec/pull/20 so that we have something to play with and continue working.

In any case, don't hesitate to submit PRs or change anything if necessary. Nothing is definitive of course so that this is really a moving repo.


### 2025-08-31

**bridge-bot** 00:19
<corcoranwill> re: **@tcoratger**
> Hi everyone,

Just an update on the progress of the spec.

- For the past few days, I've been working on the full spec for the signature scheme and merged it today here: https://github.com/leanEthereum/leanSpec/pull/24. Initially, I thought we could just have a spec for the verify but with empty implementations for the key_gen and sign algorithms. But now that we had the reference implementation in Rust, it didn't take much time to translate it to Python, so I just did it. Also, I merged directly because we have lots of tests to cover the implementation and they all pass. Also, this is just a preliminary version and Benedikt/Dmitry will definitely want to take a look at it to fix some details. In any case, it's ready and merged to main. I've created 2 sets of constant parameters: the other for "production" like the devnet and another ones for tests so that we can run the test suite and play with it without having to wait a lot for the key generation to happen.

TLDR: you have now the key_gen, sign and verify methods available in the Python.

- The PR about the containers here https://github.com/leanEthereum/leanSpec/pull/18 is also merged on main, meaning that we should already have a good number of containers, sufficient for what we want to work with (at least in the short term).

- Same about the toy proposer selection algo: https://github.com/leanEthereum/leanSpec/pull/19.

- Networking subspec skeleton was also merged here https://github.com/leanEthereum/leanSpec/pull/20 so that we have something to play with and continue working.

In any case, don't hesitate to submit PRs or change anything if necessary. Nothing is definitive of course so that this is really a moving repo.
Amazing!  I’m sure you are going to speak about the spec at length next Friday, but if you are interested in doing a line by line walkthrough on the Wed call, that would be incredible

**bridge-bot** 05:08
<tcoratger> re: **@corcoranwill**
> Amazing!  I’m sure you are going to speak about the spec at length next Friday, but if you are interested in doing a line by line walkthrough on the Wed call, that would be incredible
Yep definitely. The code here is quite big to do a strict line by line but for sure I'll do something like this to walk through the code in details :)

**bridge-bot** 11:09
<potuz0> re: **@tcoratger**
> Hi everyone,

Just an update on the progress of the spec.

- For the past few days, I've been working on the full spec for the signature scheme and merged it today here: https://github.com/leanEthereum/leanSpec/pull/24. Initially, I thought we could just have a spec for the verify but with empty implementations for the key_gen and sign algorithms. But now that we had the reference implementation in Rust, it didn't take much time to translate it to Python, so I just did it. Also, I merged directly because we have lots of tests to cover the implementation and they all pass. Also, this is just a preliminary version and Benedikt/Dmitry will definitely want to take a look at it to fix some details. In any case, it's ready and merged to main. I've created 2 sets of constant parameters: the other for "production" like the devnet and another ones for tests so that we can run the test suite and play with it without having to wait a lot for the key generation to happen.

TLDR: you have now the key_gen, sign and verify methods available in the Python.

- The PR about the containers here https://github.com/leanEthereum/leanSpec/pull/18 is also merged on main, meaning that we should already have a good number of containers, sufficient for what we want to work with (at least in the short term).

- Same about the toy proposer selection algo: https://github.com/leanEthereum/leanSpec/pull/19.

- Networking subspec skeleton was also merged here https://github.com/leanEthereum/leanSpec/pull/20 so that we have something to play with and continue working.

In any case, don't hesitate to submit PRs or change anything if necessary. Nothing is definitive of course so that this is really a moving repo.
Coming late to this party but is there any design specification that I can read? all those PRs are merged without a review and without a single line of description in the pull itself. Where can I read whe <clipped message>

**bridge-bot** 11:15
<tcoratger> For the xmss PR:
- Reference code: https://github.com/b-wagn/hash-sig
- Written spec: https://eprint.iacr.org/2025/055.pdf and https://eprint.iacr.org/2025/1332

Attention on this part, we at the EF, provide the reference Rust implementation and the Python spec here is just intended to define things clearly and to be able to play with it if needed. But we do not recommend client teams to make their own implementation which could be risky from a security perspective. The best would be to rely on the Rust implementation or bindings.

For Poseidon:
- Reference code: https://github.com/Plonky3/Plonky3/tree/main/poseidon2
- Written spec: https://eprint.iacr.org/2023/323

For the rest:
- More documentation: https://github.com/leanEthereum/leanSpec/tree/main/docs

But throughout the code, I hope to have put enough documentation (I put a lot of it) so that everything is understandable by reading the codebase.

**bridge-bot** 11:18
<tcoratger> re: **@potuz0**
> Coming late to this party but is there any design specification that I can read? all those PRs are merged without a review and without a single line of description in the pull itself. Where can I read where are these based from?
The point of having all this merge quickly is to be able to have things ready for devnet 0 which will occur very soon (in September). So we are in a fast iteration mode and a lot of things change day after day. But of course if you find some doc or some links missing please let me know or open a PR, I will review it directly 🙂

**bridge-bot** 11:45
<potuz0> Thanks for the crypto reference. I'm mostly interested in the spec ones and how parts fit together, eg why this or that signing system has been decided makes sense once I know the features that are needed by the protocol. I assume these details will probably be found in the calls minutes, will wait a bit until the spec matures somewhat until an annotated form starts to creep from the community

**bridge-bot** 12:00
<jih2nn> re: **@potuz0**
> Thanks for the crypto reference. I'm mostly interested in the spec ones and how parts fit together, eg why this or that signing system has been decided makes sense once I know the features that are needed by the protocol. I assume these details will probably be found in the calls minutes, will wait a bit until the spec matures somewhat until an annotated form starts to creep from the community
I'm not sure but if what you're interested in is consensus part, it's based off of 3SF (https://github.com/ethereum/research/tree/master/3sf-mini), modified a little bit to make it align with the beacon spec such as adding `BlockBody`

**bridge-bot** 13:30
<gr3999> the draft PR (with almost high level parts) for forkchoice (still pending cleanup/review iterations and few pending handlers):

https://github.com/g11tech/leanSpec/pull/1
(created against previous devnet0-stf branch, but will be updated to main branch of leanSpec as devnet0-stf merges)

this needs to follow with another PR to spec block proposal because it has a tricky bit on how to include votes in the proposal

**bridge-bot** 13:32
<gr3999> re: **@gr3999**
> the draft PR (with almost high level parts) for forkchoice (still pending cleanup/review iterations and few pending handlers):

https://github.com/g11tech/leanSpec/pull/1
(created against previous devnet0-stf branch, but will be updated to main branch of leanSpec as devnet0-stf merges)

this needs to follow with another PR to spec block proposal because it has a tricky bit on how to include votes in the proposal
@unnawut will DM you to setup a call through this tomorrow for internal review

**bridge-bot** 14:24
<Benewagner> re: **@potuz0**
> Thanks for the crypto reference. I'm mostly interested in the spec ones and how parts fit together, eg why this or that signing system has been decided makes sense once I know the features that are needed by the protocol. I assume these details will probably be found in the calls minutes, will wait a bit until the spec matures somewhat until an annotated form starts to creep from the community
A discussion why this signature scheme is well suited for Ethereum can be found in the first paper that Thomas linked 😊 there is a long discussion of related work and why other schemes do not work well for us

**bridge-bot** 14:35
<potuz0> re: **@Benewagner**
> A discussion why this signature scheme is well suited for Ethereum can be found in the first paper that Thomas linked 😊 there is a long discussion of related work and why other schemes do not work well for us
That is a justificative for this particular primitive. Not a design doc.  Perhaps my question can be phrased in a different way. There's already a second devnet and for those not involved every day it's pretty hard if not impossible to catch up or even have a clue besides of a high level roadmap. It's not a complain at all. I'm pretty sure it's the same with ePBS. Eventually things will mature and will be easy to onboard existing CL clients


### 2025-09-01

**bridge-bot** 16:10
<tcoratger> @gr3999 can i merge this one? https://github.com/leanEthereum/leanSpec/pull/23

**bridge-bot** 19:54
<gr3999> yes all good, approved

**bridge-bot** 20:09
<potuz0>
[attachment: file_6.oga.ogg]

**bridge-bot** 20:10
<potuz0> Wtf

**bridge-bot** 20:10
<potuz0> Sorry, taking my phone from my pocket


### 2025-09-02

**bridge-bot** 18:28
<corcoranwill> https://github.com/ethereum/pm/issues/1712

**bridge-bot** 18:29
<corcoranwill> Agenda for tomorrow.  Please add any revisions / additions to the issue comments


### 2025-09-03

**bridge-bot** 01:25
<KaydenML>
[attachment: file_7.jpg]

**bridge-bot** 01:27
<KaydenML> Just seen this posted here and now it's gone

**ajsutton** 01:29
I banned the poster on the discord side and deleted all their posts.

**shariqnaiyer** 01:34
Another bridgebot issue: 

Something unsent on Discord gets deleted on telegram. However, unsending a message on telegram does not unsend it on Discord. 

I wonder if that's intentional?

**bridge-bot** 09:37
<khovratovich> re: **@corcoranwill**
> Agenda for tomorrow.  Please add any revisions / additions to the issue comments
Can I get an invite?

**bridge-bot** 13:49
<gr3999> re: **@gr3999**
> the draft PR (with almost high level parts) for forkchoice (still pending cleanup/review iterations and few pending handlers):

https://github.com/g11tech/leanSpec/pull/1
(created against previous devnet0-stf branch, but will be updated to main branch of leanSpec as devnet0-stf merges)

this needs to follow with another PR to spec block proposal because it has a tricky bit on how to include votes in the proposal
I have sort of completed the PR @unnawut <@543071464212004864> and added proposal and on_block bit too, though it needs cleanup

will do a round of review of the STF PR and merge that one and lets aim to merge this one by friday

**bridge-bot** 14:04
<corcoranwill> @gr3999 are you able to make the call?

**bridge-bot** 14:04
<noopursingh23> <@836720546842148864> we are having trouble joining the call

**bridge-bot** 14:05
<gr3999> zoom can't seem to connect, tried from phone 5G as well

**bridge-bot** 15:01
<salakhiev> The report I just went through: https://hackmd.io/@kamilsa/ry3sOVBLex

**bridge-bot** 23:13
<corcoranwill> https://youtu.be/buacaj50n_Y?si=BnIXBtull-oBm7F4


### 2025-09-04

**bridge-bot** 18:50
<gr3999> @unnawut <@543071464212004864> 

updated some containers related to vote/attestation in STF PR to keep aggregation in mind: Lets get on a call tomorrow and close out the PR
https://github.com/leanEthereum/leanSpec/pull/15/commits/f6f9d2773900ba7dea3ffb559956ddf280f98971

cc @salakhiev @tcoratger


### 2025-09-05

**bridge-bot** 04:22
<unnawut> re: **@gr3999**
> @unnawut <@543071464212004864> 

updated some containers related to vote/attestation in STF PR to keep aggregation in mind: Lets get on a call tomorrow and close out the PR
https://github.com/leanEthereum/leanSpec/pull/15/commits/f6f9d2773900ba7dea3ffb559956ddf280f98971

cc @salakhiev @tcoratger
I can do any time today up to the lean consensus call. Also should we aim to merge the forkchoice PR together too?

**bridge-bot** 12:21
<corcoranwill> Hey @unnawut @gr3999 @tcoratger - at the start of this effort my goal was to use the link below as the cannonical, source of truth for folks to know what is included in pq-devnet-0 - and then make a new version for each subsequent devnet

https://github.com/leanEthereum/pm/blob/main/breakout-rooms/leanConsensus/pq-interop/pq-devnet-0.md

following the design pattern seen in the OG PM folder - like this :https://github.com/ethereum/pm/blob/master/Network-Upgrade-Archive/Dencun/dencun-pm.md

My question: Is there a high-level doc somewhere that you all have been working against to reach devnet-0 ready?  If so, can you point me to it / them?

**bridge-bot** 12:23
<gr3999> getting a 404 on the links to see what was in there
[attachment: file_8.jpg]

**bridge-bot** 12:29
<corcoranwill> re: **@gr3999**
> getting a 404 on the links to see what was in there
https://github.com/ethereum/pm/blob/master/Network-Upgrade-Archive/Dencun/devnet-12.md

**bridge-bot** 12:29
<corcoranwill> for some reason the root URL is messed up with all of those - try using:
`https://github.com/ethereum/pm/blob/master/Network-Upgrade-Archive/Dencun/` + filename.md

**bridge-bot** 12:30
<tcoratger> re: **@corcoranwill**
> Hey @unnawut @gr3999 @tcoratger - at the start of this effort my goal was to use the link below as the cannonical, source of truth for folks to know what is included in pq-devnet-0 - and then make a new version for each subsequent devnet

https://github.com/leanEthereum/pm/blob/main/breakout-rooms/leanConsensus/pq-interop/pq-devnet-0.md

following the design pattern seen in the OG PM folder - like this :https://github.com/ethereum/pm/blob/master/Network-Upgrade-Archive/Dencun/dencun-pm.md

My question: Is there a high-level doc somewhere that you all have been working against to reach devnet-0 ready?  If so, can you point me to it / them?
Hey,

This way of doing things sounds good to me. In my case I just looked at what was in the leanSpec repo but this is not really a proper documentation, this is more exchange of information between devs. I don't have a central place where I check/write/modify the documentation except this https://github.com/leanEthereum/leanSpec/tree/main/docs

**bridge-bot** 12:34
<gr3999> we have this: https://github.com/leanEthereum/leanSpec/blob/main/docs/client/chain.md#devnet-0-functionality
 to explain the scope a bit, but yes it would be nice to have each devnet document pinned to a commit version of spec

**bridge-bot** 12:34
<corcoranwill> https://notes.ethereum.org/@ethpandaops/epbs-devnet-0

**bridge-bot** 12:35
<corcoranwill> re: **@corcoranwill**
> https://notes.ethereum.org/@ethpandaops/epbs-devnet-0
this is the empty devnet template Barnabas made for ePBS.  this is the framework I was thinking we would shoot for... one of these for each devnet.

**bridge-bot** 12:38
<gr3999> I think what we only need now is the functionality/spec PRs + spec test version . other bits will evolve and get added, but yes such a document is super useful

**bridge-bot** 12:40
<corcoranwill> @tcoratger curious if you plan to format package up all of the specs as a release like this:
https://github.com/ethereum/consensus-specs/releases/tag/v1.5.0

and/or have a fork- / scope-based directory like this:
https://github.com/ethereum/consensus-specs/tree/master/specs

only asking, so i know what to point to in the pq-devnet-0-spec markdown...

perhaps, for now, i can just list the individual specs / subspecs because there are not very many

**bridge-bot** 12:55
<tcoratger> re: **@corcoranwill**
> this is the empty devnet template Barnabas made for ePBS.  this is the framework I was thinking we would shoot for... one of these for each devnet.
This is a very good idea to package information, right now information is scattered everywhere and you have to know where to look for it but having that is a really cool idea. 

Simple example: the signature parameters (constants) can be found in the leanSpec code and some of them can be found here https://github.com/leanEthereum/pm/blob/main/breakout-rooms/leanConsensus/pq-interop/pq-devnet-0.md but there is no central and fully complete place so this is very good to have.

**bridge-bot** 13:03
<tcoratger> re: **@corcoranwill**
> @tcoratger curious if you plan to format package up all of the specs as a release like this:
https://github.com/ethereum/consensus-specs/releases/tag/v1.5.0

and/or have a fork- / scope-based directory like this:
https://github.com/ethereum/consensus-specs/tree/master/specs

only asking, so i know what to point to in the pq-devnet-0-spec markdown...

perhaps, for now, i can just list the individual specs / subspecs because there are not very many
This is a very interesting question, and I don't know, haha. I know that the current consensus-specs framework works with folders, each corresponding to a fork. But to be honest, I don't really like it.

The advantages are obviously that everything is directly and super easily accessible. But on the other hand, it requires constant maintenance of legacy code, and the codebase is constantly growing because each new fork brings a new folder... And sometimes, for example, if we update Python, it can require changing everything, including all the old forks.

I would prefer, if possible, to stick to something release-based, so that we have a release per fork, and if we want to go back to an older release, we just have to change the fork. But of course, I'm not the only decision-maker, and I imagine there are many arguments in both directions.

In any case I think that for the moment, at least for the devnets that are coming, we can concentrate on a single repo and a single folder in it as everything will change very fast. Only `main` branch and the `src` folder count.

**corcoranwill** 14:00
https://ethereumfoundation.zoom.us/my/justindrake?pwd=YmprOHJOZWlFQW8wSEVFVEVQanFvQT09

**corcoranwill** 14:00
leanConsensus call starting now!


### 2025-09-08

**bridge-bot** 10:09
<tcoratger> Hello everyone,

I just noticed that we have this PR in the spec repo that is super interesting: https://github.com/leanEthereum/leanSpec/pull/36

It's about integrating the primitives for rainbow staking and this is super good to have this early in the process of the spec like that we get a head start. But this will require some discussions to make this properly as we never touched this topic in the discussion.

I'll have a detailed look at the PR asap but if you can please feel free to check it as well 🙂

**bridge-bot** 10:20
<justindrake> re: **@tcoratger**
> Hello everyone,

I just noticed that we have this PR in the spec repo that is super interesting: https://github.com/leanEthereum/leanSpec/pull/36

It's about integrating the primitives for rainbow staking and this is super good to have this early in the process of the spec like that we get a head start. But this will require some discussions to make this properly as we never touched this topic in the discussion.

I'll have a detailed look at the PR asap but if you can please feel free to check it as well 🙂
Alex Vlad (@vlladin) and Dan Goron (@Ox_Dan) are working on rainbow staking. I added Alex to this group, as well as shared an invite link to Dan.

I think this PR is meant to be a conversation starter. Alongside fast finality, rainbow staking is one of the key discussion topics for EF researchers in Cambridge during the retreat Oct 7-9.

I'm thinking of having a lean consensus call in November dedicated to rainbow staking. Until then my suggestion would be for PQ devnets to not worry too much about it :)

**bridge-bot** 10:25
<tcoratger> re: **@justindrake**
> Alex Vlad (@vlladin) and Dan Goron (@Ox_Dan) are working on rainbow staking. I added Alex to this group, as well as shared an invite link to Dan.

I think this PR is meant to be a conversation starter. Alongside fast finality, rainbow staking is one of the key discussion topics for EF researchers in Cambridge during the retreat Oct 7-9.

I'm thinking of having a lean consensus call in November dedicated to rainbow staking. Until then my suggestion would be for PQ devnets to not worry too much about it :)
Yes, for now, we will not consider this in the first devnets (devnet 0 and 1 at least).

But I feel like it's good to have such primitives already, so we can get a head start on what's next. Something that could be nice is to start discussins/merging some primitives that don't affect the rest of the code, so we can start preparing and leave the field open for future modifications based on developments.

Small question: will this channel become the one for lean consensus interop discussions as a general rule (in which case it's relevant to discuss something other than post-quantum here), or is it intended solely for post-quantum matters?

**bridge-bot** 10:53
<Ox_Dan> But I feel like it's good to have such primitives already, so we can get a head start on what's next. Something that could be nice is to start discussins/merging some primitives that don't affect the rest of the code, so we can start preparing and leave the field open for future modifications based on developments. 

I think this is a very sane approach, especially considering that lean-rainbowstaking is mostly about delegation, and delegation and lean-consesus are so intertwined in the primitives design, that speccing one means speccing the other


### 2025-09-09

**bridge-bot** 09:29
<noopursingh23> <@543071464212004864> For https://github.com/leanEthereum/pm/issues/40#issue-3361925789 creating a visualization app for devnet what APIs are required from Zeam ?

**bridge-bot** 12:45
<Ox_Dan> re: **@tcoratger**
> Hello everyone,

I just noticed that we have this PR in the spec repo that is super interesting: https://github.com/leanEthereum/leanSpec/pull/36

It's about integrating the primitives for rainbow staking and this is super good to have this early in the process of the spec like that we get a head start. But this will require some discussions to make this properly as we never touched this topic in the discussion.

I'll have a detailed look at the PR asap but if you can please feel free to check it as well 🙂
Everyone, the rainbow staking PR is opened as draft, with the intent to be, as stated, a discussion starter. However, we also find this to be a good occasion to set the foundation for integrating the Validator-to-Staker paradigm change, and the delegation primitives, into lean consensus. 

Reiterating what @tcoratger wrote above, we strongly believe that it would be of value to identify which delegation / rainbow staking parts can be defined early in the lean consensus specification process, get them merged and set the stage for future developments (even if it's only types or terminology or design decisions in some parts)

This being said, I welcome comments on the existing PR, so we can advance towards something concrete

**bridge-bot** 12:50
<Ox_Dan> I'm aware that the rainbowstaking discussions will advance with more vigor after the Cambridge retreat, but a head start would still be good, so let's advance with what can be done until then

**bridge-bot** 12:50
<junsong_eth> re: **@noopursingh23**
> <@543071464212004864> For https://github.com/leanEthereum/pm/issues/40#issue-3361925789 creating a visualization app for devnet what APIs are required from Zeam ?
Hey, currently I only implemented those three endpoints. It works similarly with current Beacon APIs.

- GET `/lean/v0/headers/{block_id}`
- GET `/lean/v0/blocks/{block_id}`
- GET `/lean/v0/node/version`

**bridge-bot** 13:10
<tcoratger> re: **@Ox_Dan**
> Everyone, the rainbow staking PR is opened as draft, with the intent to be, as stated, a discussion starter. However, we also find this to be a good occasion to set the foundation for integrating the Validator-to-Staker paradigm change, and the delegation primitives, into lean consensus. 

Reiterating what @tcoratger wrote above, we strongly believe that it would be of value to identify which delegation / rainbow staking parts can be defined early in the lean consensus specification process, get them merged and set the stage for future developments (even if it's only types or terminology or design decisions in some parts)

This being said, I welcome comments on the existing PR, so we can advance towards something concrete
Yes definitely I love the approach of merging some primitives in advance so that we can think about it carefully and make them evolve with time. Give me a few hours/days and I'll check that is depth and review the PR so that we can merge asap. I need to read the EIP/doc as well to think about it more carefully.

**bridge-bot** 13:19
<Ox_Dan> Are you joining the lean rainbowstaking group? We had some discussions there in the last 2 weeks

**bridge-bot** 13:20
<Ox_Dan> And we can share resources there, if that's preferable to here

**bridge-bot** 13:21
<tcoratger> Ah yeah sure please add me here 🙂 I think I’m not there

**bridge-bot** 13:25
<Ox_Dan> Done

**bridge-bot** 13:25
<Ox_Dan> Let's continue rainbow talks there

**bridge-bot** 14:50
<corcoranwill> PSA:  If you get an invite to thie GH org - just know it is legit.  Its related to a need for hosting a new grafana instance for lean consensus devnets.
[attachment: file_9.jpg]

**bridge-bot** 14:51
<corcoranwill> PSA:  If you get an invite to this GH org - just know it is legit.  Its related to a need for hosting a new grafana instance for lean consensus devnets.
[attachment: file_9.jpg]

**bridge-bot** 16:04
<noopursingh23> re: **@junsong_eth**
> Hey, currently I only implemented those three endpoints. It works similarly with current Beacon APIs.

- GET /lean/v0/headers/{block_id}
- GET /lean/v0/blocks/{block_id}
- GET /lean/v0/node/version
Do you have a list of beacon APIs that you will implement ?

**bridge-bot** 16:05
<junsong_eth> re: **@noopursingh23**
> Do you have a list of beacon APIs that you will implement ?
You can easily find them by switching lean to eth.

**bridge-bot** 16:07
<noopursingh23> re: **@junsong_eth**
> You can easily find them by switching lean to eth.
aah ok. Thanks !


### 2025-09-10

**bridge-bot** 12:43
<corcoranwill> https://github.com/ethereum/pm/issues/1722

**bridge-bot** 12:44
<corcoranwill> PQ Interop in ~90 mins.  If you have any discussion topics or open / recently closed PRs to discuss please comment / link to them on the issue.

**corcoranwill** 18:07
https://x.com/corcoranwill/status/1965839443681804306

**corcoranwill** 18:07
Summary and recording of todays call


### 2025-09-11

**bridge-bot** 20:38
<tcoratger> Hello everyone,

For your information, with the help of @mo_0x2 for a few days we pushed a lot of efforts to have a clean minimal spec:
- SSZ is feature complete, probably very tiny adjustments/rare bugs could be found but this is usable as is and it seems to pass all the reference tests of the remerkleable library. So that you can find this here: https://github.com/leanEthereum/leanSpec/tree/main/src/lean_spec/subspecs/ssz and the test suite in the test folder. Of course, we want this to be super lean so that we are open to any contributions, Pythonic adjustments, more tests. And @mo_0x2 will check this soon also, probably bringing even nicer things to the game.

- I've implemented everything related to the state including state transition function here: https://github.com/leanEthereum/leanSpec/blob/main/src/lean_spec/subspecs/containers/state.py with the tests in the test folder.

I merged these things without a review because it's way too big to review this properly and I made a lot of changes along the way so it wasn't appropriate for a review but more in a fast iteration mode. In all cases we will become aware of potential bugs as we go along, we will also add tests. Please if you are interested or involved, check the code carefully and reach ouf or open a PR if you find something is unclear or wrong.

Also the good news is that we will now be able to write everything in Python from day 1 for each new part of the spec. For example, @gr3999, I think it might make sense to directly make this in Python https://github.com/leanEthereum/leanSpec/pull/29. Of course, if this represents too much work for you at this time, as the PR is now well advanced, I can take care of this once merged.

But for future use, I'd say it's better to do everything directly in Python and even delete the elements we have in the `doc/` folder, as we have the equivalent (with tests that provide much more security) in Python. <clipped message>


### 2025-09-12

**bridge-bot** 15:26
<corcoranwill> https://x.com/tkstanczak/status/1966289852263231921

**bridge-bot** 15:27
<corcoranwill> shout-out REAM team 🙂


### 2025-09-13

**bridge-bot** 18:37
<tcoratger> Hello everyone,

Just an update to let you know that know the forkchoice is also implemented in Python in the leanspec repo so that we should have exactly the same features in the markdown files and in the Python.

- Python spec: https://github.com/leanEthereum/leanSpec/tree/main/src/lean_spec
- Tests: https://github.com/leanEthereum/leanSpec/tree/main/tests

From now on we will switch towards full Python for each new spec element introduced in the repo so that we avoid confusions, we can create tests directly to test the spec we write and we save time compared to writing the spec in markdown.

Please feel free to submit any PR if you feel something is unclear, missing or wrong.


### 2025-09-16

**bridge-bot** 16:33
<corcoranwill> https://github.com/ethereum/pm/issues/1728

**bridge-bot** 16:33
<corcoranwill> Hi All.  See you in ~24hrs.  Please add discussion items to the issue comments.


### 2025-09-17

**bridge-bot** 13:38
<corcoranwill> re: **@corcoranwill**
> https://github.com/ethereum/pm/issues/1728
see you all in ~24 min - add your discussion items 🙂

**bridge-bot** 14:18
<gr3999> https://github.com/ethpandaops/eth-beacon-genesis/pull/36#issuecomment-3288340601

cc @salakhiev for genesis generator


### 2025-09-18

**bridge-bot** 14:11
<corcoranwill> https://github.com/ethereum/pm/issues/1728

**bridge-bot** 14:11
<corcoranwill> https://youtu.be/JeeFrwmdX8I

**bridge-bot** 14:26
<corcoranwill> https://github.com/leanEthereum/pm/blob/main/breakout-rooms/leanConsensus/pq-interop/pq-interop-pm.md

**bridge-bot** 14:27
<corcoranwill> Meeting Minutes / Recordings for meeting 1 thru 10 (minus the recording for 3, my dog ate it)


### 2025-09-23

**bridge-bot** 21:04
<corcoranwill> https://github.com/ethereum/pm/issues/1742

**bridge-bot** 21:04
<corcoranwill> See you all tomorrow.  Please comment on the issue if you have anything to discuss.  We will start with client update:
- Ream
- Zeam
- qlean


### 2025-09-24

**bridge-bot** 13:36
<corcoranwill> Reminder of this.  See you all in ~25min

**bridge-bot** 14:35
<shariq> I have started a document to track discussion around leanMetrics. I have started by bringing over metrics from the beacon interop metrics. 

This document is a work in progress so feel free to add any metrics or discussion around metrics.

https://hackmd.io/xBW8aPcARrajXovUl0Szpw?view


### 2025-09-29

**vidkersic** 10:47
Was the call recorded?


### 2025-09-30

**sibkatya** 14:59
Devnet 0 metrics


### 2025-10-01

**bridge-bot** 12:51
<gr3999> hey @unnawut @salakhiev 

We have created a small shell utility (as a short term replacement for kurtosis) to locally spinup nodes and do interop consuming the genesis config files, and we can now integrated ream and quadrivium. DM me your command lines/spinup links so can integrate them

**bridge-bot** 13:04
<unnawut> re: **@gr3999**
> hey @unnawut @salakhiev 

We have created a small shell utility (as a short term replacement for kurtosis) to locally spinup nodes and do interop consuming the genesis config files, and we can now integrated ream and quadrivium. DM me your command lines/spinup links so can integrate them
@junsong_eth You know better than me on this, can you help?

**bridge-bot** 13:12
<junsong_eth> @gr3999 

https://github.com/ReamLabs/local-pq-devnet/blob/919e0e06509145579171eea50387f8de3b8dcd24/docker-compose.yml#L8-L22

You can see full command in this docker compose file.

**bridge-bot** 15:07
<katya_rz> Devnet 0 metrics. Feel free to discuss and comment.
https://github.com/leanEthereum/leanMetrics/pull/4


### 2025-10-02

**bridge-bot** 17:47
<katya_rz> re: **@katya_rz**
> Devnet 0 metrics. Feel free to discuss and comment.
https://github.com/leanEthereum/leanMetrics/pull/4
added some fixes. Thanks @serenita_luca for the review


### 2025-10-03

**grapebaba** 06:02
<@412614104222531604> have you retried this build https://github.com/ethpandaops/eth-client-docker-image-builder/actions/runs/18087107869/job/51459998960 , it seems an occasional case since Zig http implementation not stable

**bridge-bot** 06:03
<barnabasbusa> re: **@postquantum_bot**
> <grapebaba <@412614104222531604> have you retried this build https://github.com/ethpandaops/eth-client-docker-image-builder/actions/runs/18087107869/job/51459998960 , it seems an occasional case since Zig http implementation not stable
we try once an hour

**bridge-bot** 06:46
<grapebaba> Hmm...

**bridge-bot** 06:57
<grapebaba> is it behind proxy https://github.com/ziglang/zig/issues/21792

**bridge-bot** 09:18
<gr3999> <@412614104222531604> can you help qlean @salakhiev to setup their image builder as well like for zeam and ream

**bridge-bot** 09:19
<barnabasbusa> re: **@gr3999**
> <@412614104222531604> can you help qlean @salakhiev to setup their image builder as well like for zeam and ream
got an issue?

**bridge-bot** 09:26
<salakhiev> re: **@barnabasbusa**
> got an issue?
Hey! 
qlean-mini is the 3rd devnet client. IIUC we could push our builds to ethpandaops as well. 
We almost finished with Dockerfiles required for building the image. If it is okay I may ping you once they are ready, so you can pick them up to set up the build on your side

**bridge-bot** 10:51
<katya_rz> Do we need reorg metrics for `Devnet0`? React with emoji, please.
➕ Yes
➖ No
❔Have no strong opinion on this

**bridge-bot** 10:56
<Klean_b> re: **@katya_rz**
> Do we need reorg metrics for Devnet0? React with emoji, please.
➕ Yes
➖ No
❔Have no strong opinion on this
Cc @asqyzeron

**bridge-bot** 14:55
<grapebaba> re: **@postquantum_bot**
> <grapebaba <@412614104222531604> have you retried this build https://github.com/ethpandaops/eth-client-docker-image-builder/actions/runs/18087107869/job/51459998960 , it seems an occasional case since Zig http implementation not stable
@asqyzeron I suspect the issue related to this https://github.com/ziglang/zig/issues/17472

**bridge-bot** 14:59
<barnabasbusa> re: **@salakhiev**
> Hey! 
qlean-mini is the 3rd devnet client. IIUC we could push our builds to ethpandaops as well. 
We almost finished with Dockerfiles required for building the image. If it is okay I may ping you once they are ready, so you can pick them up to set up the build on your side
just create an issue when you feel like you are ready

**bridge-bot** 14:59
<barnabasbusa> and I'll get to it when I can

**bridge-bot** 14:59
<asqyzeron> I'm not sure, the errors I could find during the build were related to the branch being wrong

**bridge-bot** 14:59
<asqyzeron> it's trying to git clone from `origin/stable` and we don't have a stable branch

**bridge-bot** 15:00
<asqyzeron> described here https://github.com/ethpandaops/eth-client-docker-image-builder/actions/runs/18120923615/job/51565348574#step:4:156

**bridge-bot** 15:02
<barnabasbusa> re: **@asqyzeron**
> described here https://github.com/ethpandaops/eth-client-docker-image-builder/actions/runs/18120923615/job/51565348574#step:4:156
fixed

**bridge-bot** 15:02
<barnabasbusa> https://github.com/ethpandaops/eth-client-docker-image-builder/commit/5b073becf55f56a319b76b20671ef824ce6eaed7

**bridge-bot** 15:04
<barnabasbusa> Our bot will pick up the change in the next hour

**bridge-bot** 15:04
<barnabasbusa> but this shouldn't have affected the scheduled image builder

**bridge-bot** 15:04
<barnabasbusa> that's a different bug


### 2025-10-04

**bridge-bot** 10:14
<corcoranwill> https://x.com/corcoranwill/status/1974417509773353230


### 2025-10-08

**bridge-bot** 13:43
<barnabasbusa> we are still seeing the same build issues on btw.

**bridge-bot** 13:44
<barnabasbusa> https://github.com/ethpandaops/eth-client-docker-image-builder/actions/runs/18345446030/job/52250946250


### 2025-10-09

**bridge-bot** 13:03
<barnabasbusa> disabled hourly build till its fixed upstream.

**bridge-bot** 13:04
<barnabasbusa> As we keep getting notifications about the broken image building

**bridge-bot** 14:05
<gr3999> hey Thomas/Benedikt

for my signature unification proposal/PR (one unified aggregated singnature for everything in a block)

if: I have a vote (Vx) which I didn't get from network but from a block (B1) lets say on a side branch, so the signature I have is aggregated with the block and I dont have separate signature

and If I want to repack the vote into lets say a different branch in block B2, I should be able to prove/aggregate in that block B2's aggregated signature that this vote Vx was in a valid block signature B1,

I should be able to to generated an aggregated proof signature for B1 like this right?

(so the minimal signature VM can support these proof statements?)

**bridge-bot** 16:42
<Benewagner> not sure I fully understand what you want and why you want that. You want to prove in B2 that you know the signature in B1? Why would that be useful for B2? In terms of feasibility, note that you cannot do something like this with BLS (IIUC what you want), while it is in principle possible with generic STARKs. I assume it can be done with lean VM, but the VM is probably not optimized for that. @tcoratger , maybe you can comment

**bridge-bot** 16:59
<gr3999> lets say the signature was packed in B1, but helps achieve justification in B2

**bridge-bot** 17:01
<tcoratger> I'm not sure I understand either. Let me check if I understand your scenario correctly.

- Block `B1` is created: It contains a set of data, including a specific vote you care about, `Vx`.
- `AggSig_B1` is formed: The individual signature for `Vx` is mathematically combined with all other signatures in the block to create the single `AggSig_B1`.
- `B1` is finally not the direction of the chain: The network consensus moves in a different direction. `B1` is a valid block, but it does not become part of the canonical, final chain. It is now on a "side branch".
- Your problem: The vote `Vx` is valid and useful work done by a validator. You want to include it in a new block, `B2`, which is on the canonical chain. However, you do not possess the original, standalone signature for `Vx`; it is part of `AggSig_B1`.

Do I understand correctly?

If so, I think that this would complexify a lot of things in the VM design because right now, the goal of the VM is of two types:
- Aggregate a number X of fresh signatures and produce a proof of this.
- Merge previous proofs of signature aggregation.

But once the proofs are produced, the goal is precisely to no longer have to worry about individual signatures so that the VM was not at all a designer for the use case that you have in mind I guess.

**bridge-bot** 17:05
<gr3999> re: **@tcoratger**
> I'm not sure I understand either. Let me check if I understand your scenario correctly.

- Block B1 is created: It contains a set of data, including a specific vote you care about, Vx.
- AggSig_B1 is formed: The individual signature for Vx is mathematically combined with all other signatures in the block to create the single AggSig_B1.
- B1 is finally not the direction of the chain: The network consensus moves in a different direction. B1 is a valid block, but it does not become part of the canonical, final chain. It is now on a "side branch".
- Your problem: The vote Vx is valid and useful work done by a validator. You want to include it in a new block, B2, which is on the canonical chain. However, you do not possess the original, standalone signature for Vx; it is part of AggSig_B1.

Do I understand correctly?

If so, I think that this would complexify a lot of things in the VM design because right now, the goal of the VM is of two types:
- Aggregate a number X of fresh signatures and produce a proof of this.
- Merge previous proofs of signature aggregation.

But once the proofs are produced, the goal is precisely to no longer have to worry about individual signatures so that the VM was not at all a designer for the use case that you have in mind I guess.
yes this is the scenario

but this is sort of merging a previous signature proof with a different proof path, these are some edge cases which would be very meanigful when handling forky and non finalizing network,  so even if its not fully optimized but can be done with reasonable perf, it would make sense to accomodate this

**bridge-bot** 17:07
<tcoratger> re: **@gr3999**
> yes this is the scenario

but this is sort of merging a previous signature proof with a different proof path, these are some edge cases which would be very meanigful when handling forky and non finalizing network,  so even if its not fully optimized but can be done with reasonable perf, it would make sense to accomodate this
That is possible because the VM is capable of ingesting X proofs and producing a single resulting proof as a proof of aggregation of the other proofs. So this is possible.

**bridge-bot** 17:10
<gr3999> ok so for the purposes of the PR that I am doing to merge/aggregate the block signatures I will assume that this can be handled while block producer generates an aggregated signature, even though for the current iteration the aggregated signature is just concatenation so individual signatures are recoverable

**bridge-bot** 17:19
<tcoratger> Yes as long as what you feed the VM with is either fresh signatures or proofs of previous aggregation, the VM can output a proof.

But I think that in your case this requires some tweaks because what we have in `B1` is not only `V(x)` ​​but a proof of aggregation of all the signatures which are found in `B1` (not only V(x) but hundreds of others) and from the proof you cannot really isolate one signature.

**bridge-bot** 18:03
<potuz0> re: **@tcoratger**
> I'm not sure I understand either. Let me check if I understand your scenario correctly.

- Block B1 is created: It contains a set of data, including a specific vote you care about, Vx.
- AggSig_B1 is formed: The individual signature for Vx is mathematically combined with all other signatures in the block to create the single AggSig_B1.
- B1 is finally not the direction of the chain: The network consensus moves in a different direction. B1 is a valid block, but it does not become part of the canonical, final chain. It is now on a "side branch".
- Your problem: The vote Vx is valid and useful work done by a validator. You want to include it in a new block, B2, which is on the canonical chain. However, you do not possess the original, standalone signature for Vx; it is part of AggSig_B1.

Do I understand correctly?

If so, I think that this would complexify a lot of things in the VM design because right now, the goal of the VM is of two types:
- Aggregate a number X of fresh signatures and produce a proof of this.
- Merge previous proofs of signature aggregation.

But once the proofs are produced, the goal is precisely to no longer have to worry about individual signatures so that the VM was not at all a designer for the use case that you have in mind I guess.
> If so, I think that this would complexify a lot of things in the VM design 

This needs to be considered in conjunction with Forkchoice design. In the current Forkchoice of FFG + LMD, not being able to do this would invalidate some of the assumptions about forkchoice. Clients rely on the hability of being able to take out attestations from every block in a reorged branch and reinsert them all in the canonical branch after a reorg. 

Depending on the flavor of 3SF this may no longer be mandatory or that important. But it will will be a feature that needs to be decided among three players: the finality gadget, the aggregation <clipped message>

**bridge-bot** 18:14
<tcoratger> Yes I see we need to think about this further, this could probably be integrated into the VM relatively well. I need to think about this further. For now we are on the simplest case of Aggregate/Merge and this is already super complex but yes I guess once the VM is stable with these 2 features we could think about it further as I know this should be possible

**bridge-bot** 18:22
<Benewagner> Tbh, this sounds very complex to me, and error prone. It also makes the design of the VM and the program we run with it harder, which already feels like a complex beast to me. 

Do we then need more complex arguments why the resulting consensus protocol is secure? 
As you cannot have this with BLS, I assume this does not show up in the design and analysis of the current protocol, and in the analysis of 3SF, no?

**bridge-bot** 18:29
<potuz0> re: **@Benewagner**
> Tbh, this sounds very complex to me, and error prone. It also makes the design of the VM and the program we run with it harder, which already feels like a complex beast to me. 

Do we then need more complex arguments why the resulting consensus protocol is secure? 
As you cannot have this with BLS, I assume this does not show up in the design and analysis of the current protocol, and in the analysis of 3SF, no?
I think you must be confused by something because 1) we currently do this with BLS, the reason we can is that the attestation is not tied to any particular block to contain it and 2) current Ethereum would not work without this. Would not work in the sense that the only guarantee that Ethereum gives: economic safety, would not be true without this. 

So I think you must be thinking on some other property and not this issue of reinsertion

**bridge-bot** 18:50
<Benewagner> Yeah, if we do it with BLS then I think I don’t understand what property you want. For BLS, you cannot take an individual signature out of an aggregate signature and aggregate it into another one. You would need the corresponding sk for it. But probably that’s not what was wanted here

**bridge-bot** 18:50
<potuz0> no, for BLS we take the whole aggregate and we add it back to another block

**bridge-bot** 18:50
<potuz0> we definitely cannot do this with single attestations

**bridge-bot** 18:52
<potuz0> but again this is both necessary and needed because of our current forkchoice, in which two attestations for different LMD head blocks on contending chains even, can be attesting for the same finality gadget checkpoint... if in Lean your attestations are only for head say for example, then there's no reason to be moving them around. But I think for 3SF these can be useful if there's no quorum on either branch

**bridge-bot** 18:53
<Benewagner> re: **@potuz0**
> we definitely cannot do this with single attestations
Right this is what I thought was wanted, then we are on the same page

**bridge-bot** 18:53
<tcoratger> re: **@potuz0**
> no, for BLS we take the whole aggregate and we add it back to another block
That is natively possible with the new VM

**bridge-bot** 18:54
<potuz0> but presumably you are aggregating a lot of things now however right?

**bridge-bot** 18:54
<potuz0> so the full aggregate may not be useful in the other chain

**bridge-bot** 18:56
<tcoratger> Yes in this case this is more costly since instead of simply aggregating the only signature that matters to you with the new chain, you must aggregate a whole proof of signature aggregation with the new chain and that is more costly because then we have to do recursion.


### 2025-10-10

**bridge-bot** 09:00
<gr3999> I don't think we should try to have parity with BLS and that is the point of lean consensus, to fundamentally rethink this. the  work/PR I am proposing is to just have one signature for the entire block, which can eventually be replaced by just one proof for the block which verifies blocks as well as signatures

So being able to recursively rely on a previous block's proof for validity of the data packed in it would be a huge upside and what could be a truly ZK native approach

**bridge-bot** 09:47
<potuz0> I think this also depends on forkchoice. For the current forkchoice it is not true that an attestation that is valid on one side of the fork will be valid to be included in the other branch. When we reorg we need to extract attestations from the reorged blocks, *revalidate them* and then insert them again. From what you guys are saying above the aggregation itself comes with a proof of validity that both a) ties it to a branch and b) proves its own validity. I don't see how these two will allow that aggregation  to be placed on a different branch without reproving

**bridge-bot** 09:54
<gr3999> the repackaging in the new block will revalidate them according to the STF and hence it will be re-proved, but one also needs to assert that they were validly casted by the validator relying on proof recursion since you won't have the original signature

**bridge-bot** 10:39
<potuz0> re: **@gr3999**
> the repackaging in the new block will revalidate them according to the STF and hence it will be re-proved, but one also needs to assert that they were validly casted by the validator relying on proof recursion since you won't have the original signature
I mean something else: unless you've changed validity of attestations, some cannot even be included on the other side of the fork. In fact if you're on a fork in which two different blocks A and B exist at slot N, attestations included in a block A will most likely be invalid in B

**bridge-bot** 10:50
<gr3999> yes I understand, I just want to cover edge cases where they might be

**bridge-bot** 10:51
<gr3999> the votes for different heads but same target can be useful to move the justification forward

**bridge-bot** 11:00
<potuz0> Even if the target is the same validity depends on the branch. So the mechanism should allow for cheap verification of the aggregate and reinclusion. Otherwise forkchoice itself should make this whole on chain reintroduction irrelevant

**bridge-bot** 11:17
<potuz0> Hmm actually I take this ^  one back: with same source and target I think validity is the same at the same slot. Shuffling couldn't have changed.


### 2025-10-11

**bridge-bot** 12:52
<gr3999> re: **@tcoratger**
> Yes I see we need to think about this further, this could probably be integrated into the VM relatively well. I need to think about this further. For now we are on the simplest case of Aggregate/Merge and this is already super complex but yes I guess once the VM is stable with these 2 features we could think about it further as I know this should be possible
@tcoratger  @Benewagner actually we might need the new feature right away:

since proposer would now pack and sign their vote as the block signature, with full block as data (because of the OTS limitation we will already need to go beyond simple merge/aggregate

**bridge-bot** 13:19
<gr3999> comments are invited on the proposed container changes for devnet 1:

https://github.com/leanEthereum/leanSpec/pull/67/files#diff-2125e997632f26307bfecdca904ab86653f70f04d2e3a1041f5d3ad97b422609

**bridge-bot** 18:52
<Benewagner> re: **@gr3999**
> @tcoratger  @Benewagner actually we might need the new feature right away:

since proposer would now pack and sign their vote as the block signature, with full block as data (because of the OTS limitation we will already need to go beyond simple merge/aggregate
I don’t understand what you mean.

**bridge-bot** 18:56
<gr3999> since there is no separate proposer vote because of OTS limitation and will be embedded in block body directly, there is no corresponding vote signature but signature over the entire block.

so if that vote needs to be repacked by some other block/aggregator, one will need to use the block aggregated signature proof as the input to the aggregated VM

so the signature VM needs to handle such proving from day 1 (devnet2, in devnet1 we can just do vote signature by the proposer instead of full block signature so that dependency on this part being ready is reduced)

**bridge-bot** 19:00
<Benewagner> I thought devnet 1 has signatures but no leanVM / proving / aggregation yet. Wasn’t that the plan?

**bridge-bot** 19:01
<gr3999> yes in devnet1 we can just do vote signature by the proposer instead of full block signature so that dependency on this part being ready is reduced

so for devnet2

**bridge-bot** 19:05
<gr3999> just bringing up the scenario that we will need to consider aggregated block signature as some vote signature for further aggregation in the lean VM from day 1 unless we just say that the block proposer vote can't be repacked (so in another branch)

**bridge-bot** 20:19
<tcoratger> I would say that for the moment we don't have to worry more than that as we won't have an aggregation in devnet1.

Then we can bring this back to the table but I think that we will need some doc to clarify exactly what are the different scenarios we envision, in order to reach a global agreement between everyone on exactly what we will need to support or not support.

To give you more context, in the next few weeks the focus for us will be 100% on achieving the required performances for the Aggregate/Merge program. This is already a very very challenging cryptographic challenge. For now, we need a 6x performance improvement only for the simple Aggregate program to reach the 1000 signatures aggregated per second and we have not started to take care of the full Merge program. Then as the VM is designed to be modular, we can add new programs in there, but we will need to reach agreement on the exact needs that we have.


### 2025-10-13

**bridge-bot** 09:40
<gr3999> @tcoratger in devnet1 we want to embed validator pub keys in state, can you tell me how many bytes is their extact size

**bridge-bot** 09:55
<tcoratger> In the current scheme and with the configuration we target for production (the one in the spec), the public key is composed of:
- the root of the merkle tree (an array of 8 finite field elements),
- a parameter for the tweakable hash (an array of 5 finite field elements).

Each finite field element is stored as a 32-bit element. This means 32/8 * (8 + 5) = 52 bytes if my calculations are correct.

**bridge-bot** 10:04
<Benewagner> 31 bit per FE should be enough, no?

**bridge-bot** 10:04
<Benewagner> But yeah, 52 byte seems correct

**bridge-bot** 10:06
<tcoratger> re: **@Benewagner**
> 31 bit per FE should be enough, no?
Yeah but I think that during the serialization field element -> bytes this is counted as 32 bits

**bridge-bot** 10:08
<Benewagner> makes sense

**bridge-bot** 11:03
<wizardofmenlo> re: **@tcoratger**
> Yeah but I think that during the serialization field element -> bytes this is counted as 32 bits
You can probably zip it tough ;)

**bridge-bot** 11:25
<gr3999> re: **@Benewagner**
> But yeah, 52 byte seems correct
currently going with this for devnet 1

**bridge-bot** 20:20
<tcoratger> Hey,

Just for your information, here https://github.com/leanEthereum/leanSpec/pull/74 we have removed all of the code snippets in the markdown files so that from now only the Python files counts from a spec point of view.

Internally we are working on a first proposal to have test vectors available for client teams to consume, I’ll update you on this front asap.


### 2025-10-14

**bridge-bot** 13:00
<RobertoSaltini> Which Dynamically Available protocol are you guys implementing at the moment?
LMD-GHOST, RLMD, something else?

**bridge-bot** 13:54
<tcoratger> re: **@RobertoSaltini**
> Which Dynamically Available protocol are you guys implementing at the moment?
LMD-GHOST, RLMD, something else?
LMD GHOST for now https://github.com/leanEthereum/leanSpec/blob/632a7b78b00bdf2825aba85fe5b4d0f9dd92a2f5/docs/client/forkchoice.md?plain=1#L6 unless you client teams have something else in mind for upcoming devnets? But I guess this is something we could experiment with since for now devnets are really small in terms of code

**bridge-bot** 20:15
<corcoranwill> https://github.com/ethereum/pm/issues/1763

**bridge-bot** 20:16
<corcoranwill> Hi All!  Tomorrow we get back to our weekly call.  Has much happened in the last 2 weeks 🙂 ?

If you are new here and want to join - please do.  The Zoom link is in the agenda issue above.

Also, please feel free to comment on the issue if you would like to add anything to the agenda.


### 2025-10-15

**bridge-bot** 11:45
<katya_rz> Tiny metrics interop 😁 Waiting for further metrics implementations
[attachment: file_11.jpg]

**bridge-bot** 15:05
<unnawut> @uink45 Didn't get to reply in the call but the devnet config currently stays here: https://github.com/leanEthereum/leanSpec/blob/main/src/lean_spec/subspecs/chain/config.py

**bridge-bot** 15:06
<unnawut> I don't think we're planing to separate config repo per devnet like hoodi, etc. because I don't think we plan to run previous devnets after it's done

**bridge-bot** 15:06
<uink45> re: **@unnawut**
> @uink45 Didn't get to reply in the call but the devnet config currently stays here: https://github.com/leanEthereum/leanSpec/blob/main/src/lean_spec/subspecs/chain/config.py
Thanks! We will start working on implementing this.

**bridge-bot** 15:22
<ch4r10t33r> @Benewagner @tcoratger Would it be possible for the reference implementation to include a custom instantiation with a smaller lifetime (e.g. 2^10)? This would make it much easier to test accuracy and compatibility against the Zig implementation. At the moment, generating keys with a 2^18 lifetime is quite slow on older Macs.


### 2025-10-16

**bridge-bot** 10:02
<unnawut> re: **@ch4r10t33r**
> @Benewagner @tcoratger Would it be possible for the reference implementation to include a custom instantiation with a smaller lifetime (e.g. 2^10)? This would make it much easier to test accuracy and compatibility against the Zig implementation. At the moment, generating keys with a 2^18 lifetime is quite slow on older Macs.
Doesn't changing the ``key_gen()`` `'s 3rd param to other value work? From the hash-sig readme this would be changing `T::LIFETIME`` to 10:

```

let (pk, sk) = T::key_gen(&mut rng, 0, T::LIFETIME as usize);```

**bridge-bot** 10:08
<Benewagner> re: **@unnawut**
> Doesn't changing the key_gen()`'s 3rd param to other value work? From the hash-sig readme this would be changing `T::LIFETIME to 10:


let (pk, sk) = T::key_gen(&mut rng, 0, T::LIFETIME as usize);
Yes exactly. The max lifetime (T::LIFETIME) for everything we test should be 2^32. the activation time can be much shorter.

**bridge-bot** 10:09
<Benewagner> The running time of key gen is  something like O(activation_duration + Log Lifetime).

**bridge-bot** 10:10
<Benewagner> But after the new PR is merged, it will be O(max{sqrt(Lifetime),activation_duration}).

**bridge-bot** 10:12
<ch4r10t33r> re: **@unnawut**
> Doesn't changing the `key_gen()` 's 3rd param to other value work? From the hash-sig readme this would be changing `T::LIFETIME` to 10:


let (pk, sk) = T::key_gen(&mut rng, 0, T::LIFETIME as usize);
Yes, but this generates empty leaves for the other epochs, which results in a different hash from the zig implementation. I know, I can change the zig implementation also to do the same thing as the reference implementation. I was just wondering if there is a simpler way to compare.

**bridge-bot** 10:14
<Benewagner> I see. If you want, we can add a small instantiation just for testing compatibility and clearly document that this should not be used elsewhere (won’t have time to do that this week though)

**bridge-bot** 10:15
<ch4r10t33r> re: **@Benewagner**
> I see. If you want, we can add a small instantiation just for testing compatibility and clearly document that this should not be used elsewhere (won’t have time to do that this week though)
yes, please. This will be really helpful. Thank you.

**bridge-bot** 13:47
<KolbyML> Is it intended for hashsig to not be compilable to zkVM's?

**bridge-bot** 14:14
<khovratovich> re: **@KolbyML**
> Is it intended for hashsig to not be compilable to zkVM's?
Is it not compilable?


### 2025-10-17

**bridge-bot** 05:09
<KolbyML> @khovratovich https://github.com/KolbyML/compile-hashsig-to-risc0

hashsig pulls in getrandom from Plonky3's crate's, I guess we can submit a issue upstream

and use 

```
[target.'cfg(target_os = "zkvm")']
rustflags = ["--cfg", "getrandom_backend=\"custom\""]```

^ for the time being locally, which would fix the issue for us specifically, in `.cargo/config` which was identified by @shariqnaiyer/@junsong_eth 

But it would nice for hashsig to have getrandom as optional, or have Plonky3 resolve the issue upstream

I asked @shariqnaiyer to make issues for this

**bridge-bot** 07:04
<tcoratger> re: **@KolbyML**
> @khovratovich https://github.com/KolbyML/compile-hashsig-to-risc0

hashsig pulls in getrandom from Plonky3's crate's, I guess we can submit a issue upstream

and use 

[target.'cfg(target_os = "zkvm")']
rustflags = ["--cfg", "getrandom_backend=\"custom\""]
^ for the time being locally, which would fix the issue for us specifically, in .cargo/config which was identified by @shariqnaiyer/@junsong_eth 

But it would nice for hashsig to have getrandom as optional, or have Plonky3 resolve the issue upstream

I asked @shariqnaiyer to make issues for this
I guess this is because we are using the last commits of Plonky3 because they contain what we need for Poseidon. If you know where the problem is exactly with Plonky3 please submit an issue and I'll check

**bridge-bot** 07:07
<shariqnaiyer> I believe the issue lies here:

/// Poseidon2 permutation (width 24)
pub(crate) fn poseidon2_24() -> Poseidon2KoalaBear<24> {
    POSEIDON2_24
        .get_or_init(default_koalabear_poseidon2_24)
        .clone()
}


I have created an issue: https://github.com/b-wagn/hash-sig/issues/90

**bridge-bot** 07:08
<shariqnaiyer> The believe the following function is the issue: 

default_koalabear_poseidon2_24()

The plonky3-risc0 repo I created is a a very tiny rust file that uses that function and it fails to build for zkvms.

**bridge-bot** 07:08
<Benewagner> the dependency chain looks more like it is because we sample random field elements in hash-sig?

**bridge-bot** 07:09
<Benewagner> and that can for sure not be avoided.


### 2025-10-22

**corcoranwill** 12:42
<@86976728848687104> I accidentally booted the TG bridge bot while trying to delete some spam.  can you please add it back?  thanks!

**bridge-bot** 13:46
<corcoranwill> see you all in ~15min - add agenda items here:

https://github.com/ethereum/pm/issues/1768

**bridge-bot** 14:31
<gr3999> https://github.com/blockblaz/lean-quickstart/pull/27

cc <@412614104222531604> , the PR to PK's genesis generator tool still needs to be done but might not be required, since I don't think any of the team uses genesis.ssz generated by the tool (PR 67 will change the gensis state to enroll the generated public keys in genesis)

(so basically clients can just consume the files and PK's tool output files to spin the nodes for now)

**bridge-bot** 16:18
<corcoranwill> https://x.com/sundarpichai/status/1981013746698100811?s=46


### 2025-10-24

**bridge-bot** 07:20
<unnawut> Ream, Zeam and Qlean have wrapped up devnet0! https://x.com/ReamLabs/status/1981616044537168035

Full writeup at https://hackmd.io/@reamlabs/ryYUl04Rle

**bridge-bot** 09:34
<potuz0> re: **@unnawut**
> Ream, Zeam and Qlean have wrapped up devnet0! https://x.com/ReamLabs/status/1981616044537168035

Full writeup at https://hackmd.io/@reamlabs/ryYUl04Rle
Where can I read the specs for the devnets? I'm particularly interested in P2P. I read in your hackmd that gossipsub parameters were the biggest hurdle so I assume that networking hasn't changed on the CL side? How about the EL?

**bridge-bot** 09:39
<salakhiev> there is no EL for now in the devnets

**bridge-bot** 09:40
<potuz0> Oh, blocks are empty? Ok cool and P2P is discv5?

**bridge-bot** 09:42
<salakhiev> there is no discovery as well:) all ENR addresses are included into nodes.yaml which is used by all clients

**bridge-bot** 09:44
<potuz0> Oh ok, is there a central spec with all this info?

**bridge-bot** 09:45
<potuz0> Will see if I eventually catch up with something like "clean" and start a C++ client

**bridge-bot** 09:46
<tcoratger> The best that we have in terms of spec is here: https://github.com/leanEthereum/leanSpec (under constant evolution)

**bridge-bot** 09:46
<grapebaba> https://github.com/leanEthereum/leanSpec/blob/main/docs/client/networking.md

**bridge-bot** 09:47
<salakhiev> re: **@potuz0**
> Will see if I eventually catch up with something like "clean" and start a C++ client
*qlean 😊

**bridge-bot** 09:47
<potuz0> re: **@tcoratger**
> The best that we have in terms of spec is here: https://github.com/leanEthereum/leanSpec (under constant evolution)
Thanks, I feel I must have gotten that link like ten times and fail to bookmark it as the main spec

**bridge-bot** 09:49
<potuz0> re: **@grapebaba**
> https://github.com/leanEthereum/leanSpec/blob/main/docs/client/networking.md
But the devnet parameters must be somewhere right? A list of topics, identifiers, hashes etc. The markdown there is a stub

**bridge-bot** 09:50
<jih2nn> If it's for devnet0 spec, perhaps the spec at this specifc version would be helpful? https://github.com/leanEthereum/leanSpec/tree/4b750f2748a3718fe3e1e9cdb3c65e3a7ddabff5

**bridge-bot** 09:53
<tcoratger> By the way, we have a channel for devs for this spec, please let us know if you want to be involved in it (this is valid for everyone here). This is mainly dev discussions and Python stuff, much less general purpose than here. But if you want to take part in writing the spec on a daily basis, this channel is for you 🙂

**bridge-bot** 09:55
<potuz0> re: **@jih2nn**
> If it's for devnet0 spec, perhaps the spec at this specifc version would be helpful? https://github.com/leanEthereum/leanSpec/tree/4b750f2748a3718fe3e1e9cdb3c65e3a7ddabff5
Thanks ok I think I got enough to see blocks are just attestations and finalization can be handled immediately in this minimal version. P2P is the biggest hurdle for a new implementation (is the main reason not to have a C++ CL client) I'll be curious to see what stack is chosen but it seems that may be unchanged from today.

**bridge-bot** 09:56
<potuz0> re: **@tcoratger**
> By the way, we have a channel for devs for this spec, please let us know if you want to be involved in it (this is valid for everyone here). This is mainly dev discussions and Python stuff, much less general purpose than here. But if you want to take part in writing the spec on a daily basis, this channel is for you 🙂
Any hope that it moves to Discord? Only reason I'm here is that the Discord channel is unreadable cause the bot sucks

**bridge-bot** 09:57
<tcoratger> re: **@potuz0**
> Any hope that it moves to Discord? Only reason I'm here is that the Discord channel is unreadable cause the bot sucks
Ahah not sure, @gr3999 created this channel, any opinion?

**bridge-bot** 09:57
<potuz0> Just add a lean channel on R&D, is not like you guys have a lot of volume

**bridge-bot** 09:57
<potuz0> A single channel should work more than fine

**bridge-bot** 10:02
<unnawut> re: **@potuz0**
> Thanks ok I think I got enough to see blocks are just attestations and finalization can be handled immediately in this minimal version. P2P is the biggest hurdle for a new implementation (is the main reason not to have a C++ CL client) I'll be curious to see what stack is chosen but it seems that may be unchanged from today.
p2p work is mostly led by @raulkr I think if you’re interested on that front there’re separate calls and chats on that

**bridge-bot** 10:05
<salakhiev> re: **@potuz0**
> Thanks ok I think I got enough to see blocks are just attestations and finalization can be handled immediately in this minimal version. P2P is the biggest hurdle for a new implementation (is the main reason not to have a C++ CL client) I'll be curious to see what stack is chosen but it seems that may be unchanged from today.
For qlean we wrote https://github.com/qdrvm/leanp2p – a modern version of https://github.com/libp2p/cpp-libp2p/

**bridge-bot** 10:07
<potuz0> re: **@salakhiev**
> For qlean we wrote https://github.com/qdrvm/leanp2p – a modern version of https://github.com/libp2p/cpp-libp2p/
Ah yeah I've seen this indeed

**bridge-bot** 10:08
<raulkr> re: **@potuz0**
> Thanks ok I think I got enough to see blocks are just attestations and finalization can be handled immediately in this minimal version. P2P is the biggest hurdle for a new implementation (is the main reason not to have a C++ CL client) I'll be curious to see what stack is chosen but it seems that may be unchanged from today.
Hey! For teams it was easiest to adopt something off the shelf vs start fresh at this stage. We want to start simple, with prearranged topologies instead of unstructured pubsub, and focus on the pipelining architecture itself to discover what base throughput we can achieve before starting to introduce P2P tradeoffs

**bridge-bot** 10:09
<corcoranwill> re: **@potuz0**
> Any hope that it moves to Discord? Only reason I'm here is that the Discord channel is unreadable cause the bot sucks
Initially started on TG out of an over abundance of caution - we really don’t want to be seen as a distraction to core devs while they focus on shipping Fusaka, glam, H.  

Do you think it would add value for the channel to migrate to Discord, Potuz?

**bridge-bot** 10:10
<potuz0> re: **@salakhiev**
> For qlean we wrote https://github.com/qdrvm/leanp2p – a modern version of https://github.com/libp2p/cpp-libp2p/
There's also previous work of silkworm that should eventually be useful

**bridge-bot** 10:10
<raulkr> In parallel there’s the minp2p and ethp2p efforts, which are lean-specific, but that cross feeds into lean network choices

**bridge-bot** 10:13
<potuz0> re: **@corcoranwill**
> Initially started on TG out of an over abundance of caution - we really don’t want to be seen as a distraction to core devs while they focus on shipping Fusaka, glam, H.  

Do you think it would add value for the channel to migrate to Discord, Potuz?
I've heard this many times and tg channels pop up everywhere and in fact (at least my experience) this disrupts more our lives cause we have to be tracking a lot of different noise instead of a central server that we already have for this. Also, Discord is open for everyone to see, transparent and everyone is already in that server. I've been trying to move all discussions except personal dms as much as possible there. If possible I would encourage this one as well, it's open, transparent and you may gain some lurkers that end up being helpful to the protocol. Many of us started just reading on Discord R&D

**bridge-bot** 10:14
<potuz0> re: **@raulkr**
> In parallel there’s the minp2p and ethp2p efforts, which are lean-specific, but that cross feeds into lean network choices
Where are these?

**bridge-bot** 10:39
<gr3999> re: **@tcoratger**
> Ahah not sure, @gr3999 created this channel, any opinion?
actually <@836720546842148864> is the owner, we moved away from previous channel I created :)
tbh I have come to hate discord, why can't we get the bot to work?

**bridge-bot** 10:40
<potuz0> re: **@gr3999**
> actually <@836720546842148864> is the owner, we moved away from previous channel I created :)
tbh I have come to hate discord, why can't we get the bot to work?
Go to that channel and try to read any conversation tell me if it's readable to you

**bridge-bot** 10:41
<gr3999> I am not disputing what you are saying, just curious why can't we get bridge bot to work

**sky.cactus** 13:02
The problem is that all of the messages are from the bot, so even if you fixed all of the problems with message editing, reactions, message deletion, avatar syncing, quoting, replying, message linking, threads, and mentions you would *still* have the problem that every message comes from the same "account" on both sides of the bridge.

**sky.cactus** 13:02
It has always baffled me why people prefer Telegram over Discord.  The only answer I have ever received that was even mildly compelling was, "that is where all my existing contacts are".  Discord is more feature rich, equally centralized, and it now even has E2EE voice channels (not stages).

**frangio_** 13:21
the big problem with telegram imo is the need to be invited to channels. you need to be in circles, this is against ethereum ethos imo. discord r&d is a single place people can join and lurk on all ongoing r&d without having to ask

**bridge-bot** 14:34
<corcoranwill> https://x.com/corcoranwill/status/1981729293727043864


### 2025-10-28

**arxis75** 13:46
https://www.youtube.com/watch?v=OkVYJx1iLNs


### 2025-10-29

**bridge-bot** 03:48
<unnawut> Hey all, @Benewagner mentioned in last month's workshop that the signature size might go up to ~4000 bytes, is there a definite number + reference code yet? Thanks!

**bridge-bot** 07:54
<Benewagner> No, this all depends on if we change the encoding again and how we change it. This is still unclear and explored. I think you can assume the current parameters for now

**bridge-bot** 12:54
<corcoranwill> https://github.com/ethereum/pm/issues/1779

**bridge-bot** 12:54
<corcoranwill> GM PQ'ers.  See you in ~60mins.  BOYUpdates

**bridge-bot** 14:15
<salakhiev> WFR gossip performance that I just mentioned
[attachment: file_12.jpg]

**bridge-bot** 14:15
<junsong_eth> https://ethresear.ch/t/the-paths-of-least-resistance-introducing-wfr-gossip/22671

**bridge-bot** 14:15
<salakhiev> https://ethresear.ch/t/selecting-optimal-outbound-neighbors-soon-for-fast-bandwidth-efficient-propagation-in-p2p-networks/23358/1

**bridge-bot** 14:16
<salakhiev> re: **@salakhiev**
> https://ethresear.ch/t/selecting-optimal-outbound-neighbors-soon-for-fast-bandwidth-efficient-propagation-in-p2p-networks/23358/1
this is the more fresh article, trying to implement it there

**bridge-bot** 14:16
<Benewagner> re: **@salakhiev**
> WFR gossip performance that I just mentioned
haha, can you change the colors for colorblind people? Or add markers that help to distinguish?

**bridge-bot** 14:20
<salakhiev> re: **@Benewagner**
> haha, can you change the colors for colorblind people? Or add markers that help to distinguish?
this is not the final version. We will experiment more with soon and then definetely create more fancy plots:)


### 2025-11-05

**bridge-bot** 14:03
<corcoranwill> https://github.com/ethereum/pm/issues/1794

**bridge-bot** 14:04
<corcoranwill> Starting Now!

**bridge-bot** 14:04
<corcoranwill> 2pm UTC

**bridge-bot** 14:06
<corcoranwill> https://ethereumfoundation.zoom.us/j/4840114962?pwd=S8FArsXkTutjZDmVohZ7b0VOCaY4An.1

**bridge-bot** 14:06
<corcoranwill> this link @unnawut


### 2025-11-06

**bridge-bot** 16:02
<shemnon> Has there been any discussion about PQ unrelated to consensus (EOAs, blob proofs, p2p handshake)? Would this be the right place or should we start up a new place to discuss it?

**bridge-bot** 16:36
<gr3999> we have been keeping those topics at bay but its now worthwhile to discuss them imo


### 2025-11-12

**bridge-bot** 08:26
<gr3999> https://x.com/zeamETH/status/1988523572298645755

**bridge-bot** 13:49
<gr3999> Call in 10 mins

**bridge-bot** 13:50
<gr3999> Forwarded from unknown: https://github.com/ethereum/pm/issues/1796

**bridge-bot** 13:59
<justindrake> Will can't make it today—the new Zoom link is https://ethereumfoundation.zoom.us/j/8286061638?pwd=YmprOHJOZWlFQW8wSEVFVEVQanFvQT09

**bridge-bot** 19:22
<shariqnaiyer> https://youtu.be/WaNgzP3OlWk?si=9CIgByVDRpOthWby

**bridge-bot** 19:22
<shariqnaiyer> This is so hard. Crazy cinematography.

**bridge-bot** 19:26
<corcoranwill> re: **@shariqnaiyer**
> This is so hard. Crazy cinematography.
you found it :)


### 2025-11-13

**bridge-bot** 06:32
<KolbyML> @gr3999 @salakhiev @tcoratger recently we have been updating our devnet0 implementation following the specs for devnet 1. I noticed that qlean/zeam are still using the process_attestations() implementation from devnet 0. We need to do more testing, but maybe the the `process_attestations()` implementation from the spec is broken? or we made a mistake implementating the updated specs.

Either way for devnet1 are we keeping the devnet0 `process_attestations()` implementation` or are we updating to the leanSpec version?

**bridge-bot** 06:33
<KolbyML> Anyways I guess we will try reverting our updated `process_attestations()` implementation and seeing if it works with the rest of our code being updated.

We haven't finished integrating the leanSpec test cases, so maybe that will make things more clear idk

**bridge-bot** 06:36
<salakhiev> re: **@KolbyML**
> @gr3999 @salakhiev @tcoratger recently we have been updating our devnet0 implementation following the specs for devnet 1. I noticed that qlean/zeam are still using the process_attestations() implementation from devnet 0. We need to do more testing, but maybe the the process_attestations() implementation from the spec is broken? or we made a mistake implementating the updated specs.

Either way for devnet1 are we keeping the devnet0 process_attestations() implementation` or are we updating to the leanSpec version?
For qlean, did you check the master or PR with the latest spec updates: https://github.com/qdrvm/qlean-mini/pull/31

**bridge-bot** 06:36
<KolbyML> re: **@salakhiev**
> For qlean, did you check the master or PR with the latest spec updates: https://github.com/qdrvm/qlean-mini/pull/31
I checked the pr

**bridge-bot** 06:42
<KolbyML> re: **@KolbyML**
> @gr3999 @salakhiev @tcoratger recently we have been updating our devnet0 implementation following the specs for devnet 1. I noticed that qlean/zeam are still using the process_attestations() implementation from devnet 0. We need to do more testing, but maybe the the process_attestations() implementation from the spec is broken? or we made a mistake implementating the updated specs.

Either way for devnet1 are we keeping the devnet0 process_attestations() implementation` or are we updating to the leanSpec version?
I forgot to say currently we are unable to finalize*

**bridge-bot** 07:21
<KaydenML> I just reverted the function and finalization works again
[attachment: file_13.jpg]

**bridge-bot** 07:21
<KaydenML> I just reverted the function and finalization works again `process_attestations()`
[attachment: file_13.jpg]

**bridge-bot** 07:28
<unnawut> re: **@KaydenML**
> I just reverted the function and finalization works again `process_attestations()`
I think the python spec for this part looked very different from what was in https://github.com/leanEthereum/leanSpec/blob/4b750f2748a3718fe3e1e9cdb3c65e3a7ddabff5/docs/client/chain.md#operations I don't think we intended to change it. Maybe it was an error during markdown -> pyspec migration. I'm working on a fix to the spec

**bridge-bot** 08:14
<grapebaba> this logic mismatch cause zeam failed one spec test

**bridge-bot** 08:19
<gr3999> the logic should remain unchanged, can you explain what change is to be done?

**bridge-bot** 08:19
<gr3999> for attestation processing

**bridge-bot** 08:20
<gr3999> I think the markdown is/was incorrect CORRECT in terms of justification determination 
<@822475622956662814> pls make a PR for correcting markdown python code

**bridge-bot** 08:25
<gr3999> re: **@unnawut**
> I think the python spec for this part looked very different from what was in https://github.com/leanEthereum/leanSpec/blob/4b750f2748a3718fe3e1e9cdb3c65e3a7ddabff5/docs/client/chain.md#operations I don't think we intended to change it. Maybe it was an error during markdown -> pyspec migration. I'm working on a fix to the spec
ahh super @unnawut is already working on it :) just catching up with everything 🙏

**bridge-bot** 08:36
<unnawut> I havn't self-reviewed or added tests, but opened this PR draft in case anyone wants to reference the python specs. Will follow up with self-review and adding tests now.

https://github.com/leanEthereum/leanSpec/pull/160

**bridge-bot** 08:39
<gr3999> re: **@unnawut**
> I havn't self-reviewed or added tests, but opened this PR draft in case anyone wants to reference the python specs. Will follow up with self-review and adding tests now.

https://github.com/leanEthereum/leanSpec/pull/160
looks good to me <@822475622956662814> see if we have matching code and approve the PR

**bridge-bot** 08:44
<tcoratger> re: **@unnawut**
> I havn't self-reviewed or added tests, but opened this PR draft in case anyone wants to reference the python specs. Will follow up with self-review and adding tests now.

https://github.com/leanEthereum/leanSpec/pull/160
Thanks a lot for this, please let me know when I should check this one 🙂

**bridge-bot** 09:02
<KolbyML>
[attachment: file_14.jpg]

**bridge-bot** 09:03
<KolbyML> Optimism is moving away from Kurtosis

**bridge-bot** 09:07
<unnawut> hmm never heard of sysgo before

**bridge-bot** 09:08
<unnawut> i guess op-acceptor is custom built

**bridge-bot** 19:57
<parithoshj> re: **@KolbyML**
> 
Yeah we're discussing it with them as well. TLDR: They had two engineers working on it, they aren't at OP anymore and the org decided to move towards something more lightweight.

**bridge-bot** 19:57
<parithoshj> You guys arent affected right?

**bridge-bot** 19:58
<KolbyML> I just thought it was interesting, we aren’t affected by their choice 👍


### 2025-11-14

**bridge-bot** 05:59
<gr3999> re: **@parithoshj**
> You guys arent affected right?
No we have lean-quickstart 😃

**bridge-bot** 22:32
<KaydenML> Are we standardizing around a common keystore format for devnet-1?


### 2025-11-15

**bridge-bot** 06:02
<KaydenML> I ended up just adding the public key and private key to the validator registry
```
ream_0:
- id: 0
  public_key: 0xabc
  private_key: 0xyz
- id: 1
  public_key: 0xabc
  private_key: 0xyz
- id: 2
  public_key: 0xabc
  private_key: 0xyz
- id: 3
  public_key: 0xabc
  private_key: 0xyz```

**bridge-bot** 06:21
<uink45> re: **@KaydenML**
> I ended up just adding the public key and private key to the validator registry
ream_0:
- id: 0
  public_key: 0xabc
  private_key: 0xyz
- id: 1
  public_key: 0xabc
  private_key: 0xyz
- id: 2
  public_key: 0xabc
  private_key: 0xyz
- id: 3
  public_key: 0xabc
  private_key: 0xyz
Hi @KaydenML, for Lantern, we ended up using the JSON format that is being used by `lean-quickstart`: https://github.com/blockblaz/lean-quickstart?tab=readme-ov-file#verifying-keys

However, can adjust our approach if the standard ended up changing.

**bridge-bot** 06:23
<KolbyML> I think storing the public key and private key in a separate file is fine, but I don't think they should be stored in json files

**bridge-bot** 06:23
<KolbyML> I think it is best if we are consistent and use yaml files

**bridge-bot** 06:27
<KolbyML> re: **@uink45**
> Hi @KaydenML, for Lantern, we ended up using the JSON format that is being used by lean-quickstart: https://github.com/blockblaz/lean-quickstart?tab=readme-ov-file#verifying-keys

However, can adjust our approach if the standard ended up changing.
Thank you for sharing this btw 🙏

**bridge-bot** 06:35
<KolbyML> @gr3999 using `lean-quickstart` do you guys expect each node to run one validator? or how do you guys specify which validator_id's belong to which node?

**bridge-bot** 06:40
<ch4r10t33r> re: **@KolbyML**
> @gr3999 using lean-quickstart do you guys expect each node to run one validator? or how do you guys specify which validator_id's belong to which node?
Yes, one validator per node. All of this is defined in validator-config.yaml (https://github.com/blockblaz/lean-quickstart/blob/main/local-devnet/genesis/validator-config.yaml)

**bridge-bot** 07:33
<gr3999> 1. in term of validator indices, you can specify how many you want to allocate to a node in validator-config (`count` yaml property)
    - all the counts are summed up to get the total validator count for the genesis
    - those many keypairs are generated and a `validator-keys-manifest.yaml` is also generated, format shared in the repo's readme.md)
    - `activeEpoch` for key's lifetime is picked again from validator-config.yaml
    - `config.yaml` is also generated, for devnet0 the total `count` is dumped there as num_validators I think), will get it updated to have genesis-validators propertly to list all the pub keys for the genesis so that its handy for the clients to generate it

2. PK's genesis generator generates validators.yaml that actually assigns the indices, the nodes are supposed to pick their indices from the file as the `node-key` is passed to the nodes via their `client-cmds` arg script

**corcoranwill** 15:20
Hello to anyone on Discord visiting the <#1398301046085914745> channel.  First, welcome!  Second, the conversations in this channel originate from a Telegram channel so the messages you see here might not include all of the context you get from the original TG conversations.  If you would like to join the TG channel, you can do so here:

https://t.me/+jC1NjvzXTekwYWFh

**corcoranwill** 15:21
<@&595685821026271242> could someone please pin the note above to this channel?  thanks very much!


### 2025-11-16

**bridge-bot** 18:10
<gr3999> re: **@postquantum_bot**
> <corcoranwill> Hello to anyone on Discord visiting the #ID:1398301046085914745 channel.  First, welcome!  Second, the conversations in this channel originate from a Telegram channel so the messages you see here might not include all of the context you get from the original TG conversations.  If you would like to join the TG channel, you can do so here:

https://t.me/+jC1NjvzXTekwYWFh


### 2025-11-17

**bridge-bot** 13:23
<Benewagner> Info: as already mentioned last week, we moved the hash sig repo to the leanEthereum org. The old repo still exists (so that the references to it remain valid, e.g., in the academic paper) but will no longer be maintained. All optimizations and changes that we make from now will be in the new one under leanEthereum. It is here (https://github.com/leanEthereum/leanSig). You can now also update all references that you have to point to this instead the b-wagn one.

**bridge-bot** 23:06
<corcoranwill> Hi All. Due to lots of people being at Devconnect we are going to cancel the PQ Interop call this Wed.  Thanks


### 2025-11-21

**bridge-bot** 12:27
<gr3999> lean quickstart is ready for devnet1 interop, pls reach out for integration


### 2025-11-23

**corcoranwill** 19:47
<@&595685821026271242> please ban


### 2025-11-25

**bridge-bot** 16:25
<corcoranwill> https://github.com/ethereum/pm/issues/1814

**bridge-bot** 16:27
<corcoranwill> Hi All - 

Back online after missing the last two calls due to Devconnect-related travel.  Thanks for @gr3999 for covering for me.  Here is the agenda for tomorrow.  Its a bit empty at the moment (because I've been out) so, please feel free to add any comments, discussion topics, open PRs, etc to the issue.  See you all tomorrow.


### 2025-11-28

**bridge-bot** 13:47
<gr3999> https://x.com/zeamETH/status/1994402317903552962

**bridge-bot** 13:47
<gr3999> https://x.com/ReamLabs/status/1994293885477245378

**soispoke** 14:06
<@&595685821026271242>

**sibkatya** 17:58
**METRICS UPDATES**

Today I am running the default `lean-quickstart` config.

- **Qlean:** exposes metrics by default.  
- **Ream:** requires the `--metrics` flag to expose metrics.  
- **Zeam:** requires the `--metrics_enable` flag to expose metrics. Currently, I only see the old Zeam metrics (as shown in the screenshot). There might be a bug with the latest metrics updates. I also pulled the main branch today and checked locally, with the same result.

My proposal is to add a global `--metrics` flag to `lean-quickstart`, which would activate metrics for all clients. If there are no objections, I can open a PR for that.

On my side, the finalization didn’t happen. Maybe you’re using updated images; I used the default ones.

I’m satisfied with the initial result 😊 — two clients showing on the dashboard. Now we can investigate the metrics bugs for each client. For example, why Qlean shows three validators instead of one, why Ream doesn’t update the head slot, etc. Once we polish the metrics, monitoring will be easier and more insightful.
[attachment: Screenshot_2025-11-28_at_18.32.00.png]
[attachment: Screenshot_2025-11-28_at_18.31.23.png]
[attachment: Screenshot_2025-11-28_at_18.07.37.png]
[attachment: Screenshot_2025-11-28_at_18.43.29.png]

**sibkatya** 22:20
Alright, the Zeam issue was on my side, a port conflict between OrbStack and Zeam. Everything looks good now, and finality is observable.
[attachment: Screenshot_2025-11-28_at_23.16.38.png]


### 2025-12-01

**bridge-bot** 10:50
<unnawut> I just realized we don't have any metrics on pq signature signing & verification yet so I'm submitting as a PR to leanMetrics here: https://github.com/leanEthereum/leanMetrics/pull/6

**bridge-bot** 10:52
<unnawut> Also since signature size is a concern should we also track network throughput as well?

**bridge-bot** 10:56
<salakhiev> If needed we can measure attestations propagation in devnet1 for different number of validators and different bandwidths using shadow

**bridge-bot** 11:08
<katya_rz> re: **@unnawut**
> I just realized we don't have any metrics on pq signature signing & verification yet so I'm submitting as a PR to leanMetrics here: https://github.com/leanEthereum/leanMetrics/pull/6
Does it make sense to measure the size in bytes of a signed attestation? I think it's also good to know

**bridge-bot** 11:14
<salakhiev> I think it has a fixed size. So probably having a metric for that is overkill

**bridge-bot** 11:59
<katya_rz> re: **@unnawut**
> Also since signature size is a concern should we also track network throughput as well?
This one is tricky but important. What comes into my mind is outbound/inbound gossip messages size. But probably not enough. Can we measure it using libp2p metrics/methods? @salakhiev you might know more about it.

**bridge-bot** 12:03
<salakhiev> We do snappy compression for all messages (before gossip)

**bridge-bot** 12:30
<katya_rz> re: **@salakhiev**
> We do snappy compression for all messages (before gossip)
When receiving messages, there will be duplicated ones as well. For throughput we need to measure all of them.

**bridge-bot** 22:46
<corcoranwill> https://github.com/ethereum/pm/issues/1828

**bridge-bot** 22:47
<corcoranwill> Agenda issue for Weds call (summarizing the previous call).  Please add any discussion items or open PRs you would like to discuss to the comments below the issue.  Thanks


### 2025-12-03

**bridge-bot** 16:29
<unnawut> PR submitted for pq-devnet-2 draft high level plan: https://github.com/leanEthereum/pm/pull/48/files

I took the number from https://github.com/leanEthereum/leanMultisig?tab=readme-ov-file#xmss-aggregation to assume that we might be able to do almost 400-signatures aggregation, hence the 400 validators target and not yet accounting for validator duty overheads


### 2025-12-04

**bridge-bot** 14:56
<katya_rz> Question to the Lantern team: do you have a cli flag activating metrics?

**bridge-bot** 21:47
<uink45> re: **@katya_rz**
> Question to the Lantern team: do you have a cli flag activating metrics?
Hi @katya_rz, metrics will be enabled if the flag` --metrics-port `has been specified. In the` lean-quickstart `repo, this flag has been set in Lantern’s command line: 

https://github.com/blockblaz/lean-quickstart/blob/main/client-cmds/lantern-cmd.sh


### 2025-12-05

**bridge-bot** 09:58
<gr3999> <@412614104222531604>  @parithoshj <@808969530608451584> 
we need some machines to long run our network, would it be possible for ethpandaops to setup & provide access. so:
1. ansible master to run lean-quickstart ansible for deployment
2. attached slave nodes to run the actual nodes, connected to the ansible master

For now 5 such machines would be required (1 ansible + 4 nodes). Machine config is right now what you generally use for beacon testnets

**bridge-bot** 10:00
<barnabasbusa> can you give some more info regarding how big these machines have to be?

**bridge-bot** 10:00
<barnabasbusa> and how long you want to run them?

**bridge-bot** 12:07
<gr3999> we want to start from a day and then extend it to a month - resolving issues that might come up . so a month is our target, but as we roll with devnets quickly (1.5 months each devnet), we will always be spinning devnets on them

size: as of now 8GB ram machines with 512GB disk & 4-8 core 4Ghz processor will suffice

**bridge-bot** 12:54
<katya_rz> PQ signature metrics are merged and ready for clients implementations

https://github.com/leanEthereum/leanMetrics/pull/6

**bridge-bot** 13:09
<barnabasbusa> re: **@gr3999**
> we want to start from a day and then extend it to a month - resolving issues that might come up . so a month is our target, but as we roll with devnets quickly (1.5 months each devnet), we will always be spinning devnets on them

size: as of now 8GB ram machines with 512GB disk & 4-8 core 4Ghz processor will suffice
is disk requirement really that high?

**bridge-bot** 13:26
<gr3999> we can start with 50gbs and re-provision if the need arises


### 2025-12-08

**bridge-bot** 17:56
<katya_rz> Client interop dashboard has been added. Feel free to use when running Lean-quickstart.

https://github.com/leanEthereum/leanMetrics/pull/8


### 2025-12-09

**bridge-bot** 13:13
<katya_rz> Lantern joined the dashboard. Welcome! 🤗
[attachment: file_15.jpg]

**bridge-bot** 14:07
<katya_rz> Currently Lantern is not finalizing. It's rejecting the votes with reason=unknown:
14:04:37.291 INFO [gossip] rejected vote validator=0 slot=462 head=0x549cdd0ce00c5eb43e948dd920ee9abc49391eef67fabec401dee28f9335f9b0 target=0x81c44c75236e609817c9126eb4058edd90c7cf974d3e6abc51ad9ca3cdca9726@456 source=0x81c44c75236e609817c9126eb4058edd90c7cf974d3e6abc51ad9ca3cdca9726@456 reason=unknown source root=0x81c44c75236e609817c9126eb4058edd90c7cf974d3e6abc51ad9ca3cdca9726 slot=456  validator=lantern_0 peer=16Uiu2HA..
[attachment: file_16.jpg]

**bridge-bot** 14:07
<katya_rz> Are we currently on devnet0 for gossipsub messages?
```
14:01:44.468 INFO [gossip] subscribed gossipsub topic=/leanconsensus/devnet0/block/ssz_snappy  peer=devnet0```

**bridge-bot** 14:08
<uink45> re: **@katya_rz**
> Currently Lantern is not finalizing. It's rejecting the votes with reason=unknown:
14:04:37.291 INFO [gossip] rejected vote validator=0 slot=462 head=0x549cdd0ce00c5eb43e948dd920ee9abc49391eef67fabec401dee28f9335f9b0 target=0x81c44c75236e609817c9126eb4058edd90c7cf974d3e6abc51ad9ca3cdca9726@456 source=0x81c44c75236e609817c9126eb4058edd90c7cf974d3e6abc51ad9ca3cdca9726@456 reason=unknown source root=0x81c44c75236e609817c9126eb4058edd90c7cf974d3e6abc51ad9ca3cdca9726 slot=456  validator=lantern_0 peer=16Uiu2HA..
Hi @katya_rz, I have pushed a fix for this today. Can you confirm the commit hash you are using for Lantern’s repo?

**bridge-bot** 14:10
<katya_rz> re: **@uink45**
> Hi @katya_rz, I have pushed a fix for this today. Can you confirm the commit hash you are using for Lantern’s repo?
Hi @uink45, I am using lean-quickstart which should upload the latest image automatically. How is the image update process going for Lantern?

**bridge-bot** 14:11
<barnabasbusa> re: **@gr3999**
> we want to start from a day and then extend it to a month - resolving issues that might come up . so a month is our target, but as we roll with devnets quickly (1.5 months each devnet), we will always be spinning devnets on them

size: as of now 8GB ram machines with 512GB disk & 4-8 core 4Ghz processor will suffice
bootnode-1 ansible_host=46.224.123.223 ipv6=2a01:4f8:c2c:e60d::1 
bootnode-2 ansible_host=46.224.135.169 ipv6=2a01:4f8:c014:1b0a::1 
bootnode-3 ansible_host=77.42.27.219 ipv6=2a01:4f9:c013:707a::1 
bootnode-4 ansible_host=46.224.123.220 ipv6=2a01:4f8:1c1a:1f22::1 
bootnode-5 ansible_host=46.224.135.177 ipv6=2a01:4f8:c014:1b06::1

**bridge-bot** 14:12
<uink45> re: **@katya_rz**
> Hi @uink45, I am using lean-quickstart which should upload the latest image automatically. How is the image update process going for Lantern?
Right, at the moment it will clone from` main branch` and then it will build the docker image locally. 

I will be submitting a PR in` lean-quickstart `for adding a pre-built Docker image.

Would be great if you can confirm whether the following commit hash is being used for Lantern: 
`
91481f93e3678e8033bd42ffecf326dbffebb379`

**bridge-bot** 14:16
<barnabasbusa> re: **@barnabasbusa**
> bootnode-1 ansible_host=46.224.123.223 ipv6=2a01:4f8:c2c:e60d::1 
bootnode-2 ansible_host=46.224.135.169 ipv6=2a01:4f8:c014:1b0a::1 
bootnode-3 ansible_host=77.42.27.219 ipv6=2a01:4f9:c013:707a::1 
bootnode-4 ansible_host=46.224.123.220 ipv6=2a01:4f8:1c1a:1f22::1 
bootnode-5 ansible_host=46.224.135.177 ipv6=2a01:4f8:c014:1b06::1
@gr3999 login root, with your ssh key

**bridge-bot** 14:29
<katya_rz> re: **@uink45**
> Right, at the moment it will clone from main branch and then it will build the docker image locally. 

I will be submitting a PR in lean-quickstart for adding a pre-built Docker image.

Would be great if you can confirm whether the following commit hash is being used for Lantern: 

91481f93e3678e8033bd42ffecf326dbffebb379
I am outdated. On the yesterday's PR #17. Checking out how this local rebuild works. Thanks! Will come back with the updates.

**bridge-bot** 14:37
<gr3999> re: **@barnabasbusa**
> bootnode-1 ansible_host=46.224.123.223 ipv6=2a01:4f8:c2c:e60d::1 
bootnode-2 ansible_host=46.224.135.169 ipv6=2a01:4f8:c014:1b0a::1 
bootnode-3 ansible_host=77.42.27.219 ipv6=2a01:4f9:c013:707a::1 
bootnode-4 ansible_host=46.224.123.220 ipv6=2a01:4f8:1c1a:1f22::1 
bootnode-5 ansible_host=46.224.135.177 ipv6=2a01:4f8:c014:1b06::1
thanks, I will start trying out the ansible PR for lean quickstart over this

@ch4r10t33r can you setup your ansible PR to use this infra with ansible set on the bootnode-1

<@412614104222531604> can you also provide https://github.com/ch4r10t33r ssh root access as well to this github as well

Partha you need to export your ssh pubkeys on the github so that this url works: https://github.com/ch4r10t33r.keys

**bridge-bot** 14:40
<gr3999> @unnawut @KolbyML can we have a lean-quickstart PR to integrate the UI tool you guys came up with? we can specify which node to spin it with (zeam_0, ream_0 etc) via validator-config.yaml itself. This would provide a quite holistic view

**bridge-bot** 14:48
<KolbyML> re: **@gr3999**
> @unnawut @KolbyML can we have a lean-quickstart PR to integrate the UI tool you guys came up with? we can specify which node to spin it with (zeam_0, ream_0 etc) via validator-config.yaml itself. This would provide a quite holistic view
can you send a screenshot of the UI tool

**bridge-bot** 14:54
<ch4r10t33r> re: **@gr3999**
> thanks, I will start trying out the ansible PR for lean quickstart over this

@ch4r10t33r can you setup your ansible PR to use this infra with ansible set on the bootnode-1

<@412614104222531604> can you also provide https://github.com/ch4r10t33r ssh root access as well to this github as well

Partha you need to export your ssh pubkeys on the github so that this url works: https://github.com/ch4r10t33r.keys
This is done. Thanks @gr3999

**bridge-bot** 14:59
<gr3999> re: **@KolbyML**
> can you send a screenshot of the UI tool
I meant the dora like UI which ream developed for looking at proposed blocks/network

**barnabasbusa** 15:01
Done

**bridge-bot** 15:55
<katya_rz> re: **@uink45**
> Right, at the moment it will clone from main branch and then it will build the docker image locally. 

I will be submitting a PR in lean-quickstart for adding a pre-built Docker image.

Would be great if you can confirm whether the following commit hash is being used for Lantern: 

91481f93e3678e8033bd42ffecf326dbffebb379
Now I am here, on this commit. Still having issues. Do you have finalization on your side?

**bridge-bot** 16:03
<unnawut> re: **@gr3999**
> @unnawut @KolbyML can we have a lean-quickstart PR to integrate the UI tool you guys came up with? we can specify which node to spin it with (zeam_0, ream_0 etc) via validator-config.yaml itself. This would provide a quite holistic view
ah you mean https://github.com/syjn99/leanView, yeah we can work on that

**bridge-bot** 16:15
<katya_rz> re: **@katya_rz**
> Now I am here, on this commit. Still having issues. Do you have finalization on your side?
@uink45 I restarted it, now it works fine. I've got finalization.


### 2025-12-10

**bridge-bot** 00:17
<corcoranwill> https://github.com/ethereum/pm/issues/1840

**bridge-bot** 00:17
<corcoranwill> Agenda for tomorrow call - please add discussion items / PRs in the comments

**bridge-bot** 03:07
<uink45> re: **@katya_rz**
> @uink45 I restarted it, now it works fine. I've got finalization.
Great to see!

Also, I have submitted a PR in `lean-quickstart` to add support for pre-built Docker images for Lantern: https://github.com/blockblaz/lean-quickstart/pull/67

**bridge-bot** 14:05
<barnabasbusa> re: **@gr3999**
> thanks, I will start trying out the ansible PR for lean quickstart over this

@ch4r10t33r can you setup your ansible PR to use this infra with ansible set on the bootnode-1

<@412614104222531604> can you also provide https://github.com/ch4r10t33r ssh root access as well to this github as well

Partha you need to export your ssh pubkeys on the github so that this url works: https://github.com/ch4r10t33r.keys
done

**bridge-bot** 14:33
<ch4r10t33r> A quick follow-up from today’s call: which parameters differ between XMSS of leanSig and leanMultisig? Is it only the encoding scheme, or do any of the hypercube parameters change as well? I’m asking so I can apply the corresponding updates in hash-zig. @Benewagner @tcoratger

**bridge-bot** 14:56
<Benewagner> As far as I know, leanMultisig does not use tweaks, a different encoding, and maybe other sizes of hashes. Also potentially other hypercube parameters

**bridge-bot** 14:57
<Benewagner> In the long run, we want to use the provably secure version (ie leanSig) potentially with another encoding so that leanVM can aggregate it

**bridge-bot** 14:58
<DivyaRanjan1905> re: **@ch4r10t33r**
> A quick follow-up from today’s call: which parameters differ between XMSS of leanSig and leanMultisig? Is it only the encoding scheme, or do any of the hypercube parameters change as well? I’m asking so I can apply the corresponding updates in hash-zig. @Benewagner @tcoratger
From what I understand, mostly the encoding scheme and the aggregation part differ. leanMultisig also doesn't use tweaks. The core XMSS parameters are more or less similar. Verification in leanMultisig happens inside a proof.

**bridge-bot** 15:13
<corcoranwill> I forgot to mention on the call earlier -

*next Wed's call will be the final pq-interop call for 2025*

the following two calls fall on Dec 24th and Dec 31st which are holidays on the EF's office calendar and I will be OOO.

Please let me know if anyone has concerns with this - if so, I am sure we can work something out.

**bridge-bot** 15:13
<corcoranwill> this means we will start 2026 with lucky number call 21 🙂


### 2025-12-12

**bridge-bot** 10:18
<katya_rz> Labels for valid/invalid attestations metrics have been merged. `is_from_block=true` means `source=block`, `is_from_block=false` corresponds to `source=gossip` based on the [specs](https://github.com/leanEthereum/leanSpec/blob/main/src/lean_spec/subspecs/forkchoice/store.py#L251-L253). Feel free to update the metrics in your clients.

https://github.com/leanEthereum/leanMetrics/pull/15


### 2025-12-15

**bridge-bot** 21:00
<ch4r10t33r> @salakhiev On the long-running devnet on the remote server, we’re observing that Qlean crashes fairly often due to OOM errors. See https://github.com/leanEthereum/pm/issues/50
 for details. @katya_rz will be updating this issues with more logs.


### 2025-12-16

**bridge-bot** 04:30
<salakhiev> re: **@ch4r10t33r**
> @salakhiev On the long-running devnet on the remote server, we’re observing that Qlean crashes fairly often due to OOM errors. See https://github.com/leanEthereum/pm/issues/50
 for details. @katya_rz will be updating this issues with more logs.
thanks for reporting. Yes, this is likely due to the lack of persistent storage. It will be added in ~2 weeks

**bridge-bot** 15:03
<katya_rz> @uink45 would it be possible to add the date to the logs? I currently see only time. For long time running and investigations it's confusing 🙏
```
13:15:00.648 INFO [http] http server listening port=5055```


### 2025-12-17

**bridge-bot** 00:40
<corcoranwill> https://github.com/ethereum/pm/issues/1847

**bridge-bot** 00:41
<corcoranwill> Hi all -

See you at 2pm UTC tomorrrow.  Here are the notes from our previous call - please add any fresh discussion items in the comments.

Reminder: This is our last call of 2025!

**bridge-bot** 07:51
<Klean_b> Hello @Benewagner @tcoratger 
I was looking at the key_gen function for GeneralizedXMSSSignatureScheme and i have 2a question about the RNG parameter.
Right now key_gen (and the underlying PRF / parameter generation) accepts any R: Rng, which  includes deterministic/test RNGs. I wrote a small test using a simple LCG-based RNG with a fixed seed and I was able to  fully reconstruct the secret key and forge valid signatures just by replaying the same seed and calling key_gen again. Is the intent that callers must always pass a cryptographically secure RNG here, even though the type bound is only R: Rng? If so, would it make sense to tighten this to require a CSPRNG at the type level, e.g.
pub fn key_gen<R: Rng + CryptoRng>(...)
(or R: CryptoRng + RngCore) to prevent accidental use of weak RNGs? or am I  missing something about why we need to support non-cryptographic RNGs here?

**bridge-bot** 08:09
<Benewagner> users should pick secure PRGs yes

**bridge-bot** 08:09
<Benewagner> Tightening the requirement may make sense, but is maybe bad for testing, idk.

**bridge-bot** 08:10
<Benewagner> But I think the README clearly documents that? I thought I added that at some point

**bridge-bot** 08:10
<Benewagner> yeah I think it does

**bridge-bot** 08:23
<Klean_b> re: **@Benewagner**
> But I think the README clearly documents that? I thought I added that at some point
Oh, okay — thanks! Sorry, I totally missed that note in the README.

**bridge-bot** 14:53
<salakhiev> https://hackmd.io/@kamilsa/rJl-K-WeQ-g


### 2025-12-18

**bridge-bot** 16:53
<katya_rz> Lean devnets observability is up and running 🫡  More updates coming soon.
[attachment: file_17.jpg]

**bridge-bot** 16:55
<katya_rz> Thinking of restart metric, would be great to have. Will open a PR shortly

**bridge-bot** 20:09
<katya_rz> Lean devnets observability is up and running 🫡  More updates coming soon.
[attachment: file_17.jpg]


### 2025-12-19

**bridge-bot** 18:03
<corcoranwill> PQ day—FORT MODE

(register now)
https://luma.com/fort_mode
[attachment: file_18.jpg]


### 2025-12-20

**bridge-bot** 09:23
<corcoranwill> PQ day—FORT MODE

(register now)
https://luma.com/fort_mode
[attachment: file_18.jpg]


### 2025-12-22

**bridge-bot** 10:23
<katya_rz> Hello Lean teams, could you please confirm that the syncing mechanism is integrated into your clients and working properly? I need to understand the current status for long-running devnets.

**bridge-bot** 10:23
<katya_rz> By working properly I mean expected to work properly

**bridge-bot** 11:06
<salakhiev> Syncing works for qlean<->qlean networks, but we couldn't verify it is compatibility with other clients yet

**bridge-bot** 11:26
<uink45> We have this functionality in place, however, are yet to test this with other client implementations. Will confirm with this by performing local testing soon.


### 2025-12-23

**bridge-bot** 17:35
<katya_rz> New metrics to improve observability 📈  Please check out and share your opinions. It's a draft PR, would like to hear from client teams, especially regarding the labels. Currently we're struggling with finality on devnet-1. These ones would be helpful.

https://github.com/leanEthereum/leanMetrics/pull/16


### 2025-12-24

**bridge-bot** 13:45
<katya_rz> Which client teams have a debug flag for extra logs? 🙏

**bridge-bot** 13:46
<salakhiev> all?)

**bridge-bot** 13:46
<katya_rz> re: **@salakhiev**
> all?)
at the moment may not all

**bridge-bot** 13:47
<salakhiev> in qlean it is `-ldebug` to enable all logs or `-l<module-name>=debug` only for particular module

**bridge-bot** 13:47
<katya_rz> We are going to add debug mode activation into lean-quickstart

**bridge-bot** 13:48
<uink45> re: **@katya_rz**
> at the moment may not all
Confirming Lantern supports debug logs. This is already enabled as default in lean-quickstart: https://github.com/blockblaz/lean-quickstart/blob/main/client-cmds/lantern-cmd.sh#L38


### 2025-12-25

**bridge-bot** 16:04
<turuslan> re: **@salakhiev**
> Syncing works for qlean<->qlean networks, but we couldn't verify it is compatibility with other clients yet
Tried syncing zeam node from qlean node (qlean branch (https://github.com/qdrvm/qlean-mini/pull/50)).

Started single qlean node first to generate chain of blocks,
then started zeam node to sync these blocks.

Couldn't test that scenario with ream ("Expected Ream to be started before genesis time").

Zeam requested head block,
but couldn't import it ("error.MissingPreState"),
maybe it didn't request parent block before importing.



Also found two inconsistencies between zeam/ream implementations and spec.

1. zeam (https://github.com/blockblaz/zeam/blob/03e19111c28cc134482351940537d93b296bd444/rust/libp2p-glue/src/req_resp/inbound_protocol.rs#L76-L92) and ream (https://github.com/ReamLabs/ream/blob/f8f1a8b0ac6d1c3b9a2b7d97f6173adba0550aa2/crates/networking/p2p/src/req_resp/inbound_protocol.rs#L133-L139) request-response protocols expect extra "response status" byte before varint prefixed response frame.
Couldn't find "response status" in spec.

2. according to spec (https://github.com/leanEthereum/leanSpec/blob/5eb470832733e26087c633081b51f875fc4c7102/src/lean_spec/subspecs/networking/reqresp/message.py#L80-L83) block request protocol response contains list of blocks,
but in zeam (https://github.com/blockblaz/zeam/blob/03e19111c28cc134482351940537d93b296bd444/pkgs/network/src/interface.zig#L346-L347) and ream (https://github.com/ReamLabs/ream/blob/f8f1a8b0ac6d1c3b9a2b7d97f6173adba0550aa2/crates/networking/p2p/src/req_resp/lean/messages/mod.rs#L39-L41) response is single block.
What is expected response type?

**bridge-bot** 18:11
<Klean_b> re: **@turuslan**
> Tried syncing zeam node from qlean node (qlean branch).

Started single qlean node first to generate chain of blocks,
then started zeam node to sync these blocks.

Couldn't test that scenario with ream ("Expected Ream to be started before genesis time").

Zeam requested head block,
but couldn't import it ("error.MissingPreState"),
maybe it didn't request parent block before importing.



Also found two inconsistencies between zeam/ream implementations and spec.

1. zeam and ream request-response protocols expect extra "response status" byte before varint prefixed response frame.
Couldn't find "response status" in spec.

2. according to spec block request protocol response contains list of blocks,
but in zeam and ream response is single block.
What is expected response type?
I looked into this and yes, zeam and ream prepend a 1-byte status code to responses
  zeam/ream:   [status_u8][varint_length][ssz_snappy_payload]
  qlean-mini:  [varint_length][ssz_snappy_payload] the spec does not define a response status byte  I think we copied this from Ethereum Beacon Chain also, the term response_chunk is never defined in the spec zeam/qlean are wire-incompatible right now.


### 2025-12-26

**bridge-bot** 03:05
<grapebaba> https://github.com/ethereum/consensus-specs/blob/master/specs/phase0/p2p-interface.md#reqresp-interaction

**bridge-bot** 03:06
<grapebaba> Reused beacon p2p spec


### 2026-01-06

**bridge-bot** 22:08
<corcoranwill> https://github.com/ethereum/pm/issues/1850

Hi all - 

See you all at 2pm UTC tomorrow for PQ interop cal #21 and the first call of 2026!


### 2026-01-07

**bridge-bot** 14:57
<salakhiev> The beamsim work that we did and was mentioned on the meeting: https://hackmd.io/@kamilsa/ry3sOVBLex
cc @Manas

**bridge-bot** 14:58
<hopinheimer> Thanks kamil!

**bridge-bot** 15:53
<gr3999> something that we noticed :
https://github.com/leanEthereum/leanSpec/pull/258

**bridge-bot** 18:55
<corcoranwill> Great call today all!  Very cool to have updates from SEVEN teams now.

As reminder, the next calls agenda (always in the Ethereum/PM repo as an issue) also contains the minutes from the previous call.  

Here is a link to next weeks agenda / this weeks minutes.
[attachment: file_19.jpg]


### 2026-01-09

**bridge-bot** 07:38
<Benewagner> Hey all 🙂 happy to share a new work with @khovratovich, Gotti, Mike, and Stefano: https://eprint.iacr.org/2026/016.pdf TLDR: we have developed a new cryptographic framework, which allows as to more easily build and analyze new proving-friendly encodings for leanSig. Two are already presented in the paper 🙂 another nice application of the framework is a new abstraction for grinding in Fiat-Shamir 🙂

**bridge-bot** 09:00
<Mathijs_nd> Anyone know of any projects that are raising? Series A series B seed round. Hit me up

Looking for a new opportunity to dive in.

**bridge-bot** 14:51
<TomasGruner> Hello guys! Here's an update on current ethlambda client status:

lean-quickstart integration is currently working, the client already connects to devnet peers and receives new blocks, exposing the latest slot in metrics (as specced in leanMetrics repo).
Next step is implementing the state transition function.

I'm planning to send weekly updates here, with more frequent updates in https://t.me/ethlambda_client, but let me know if there's a better channel for these.


### 2026-01-13

**bridge-bot** 12:53
<sauliusgr> Hey, a new Lean client https://x.com/grandineio/status/2011057996172767568?s=46 !

**bridge-bot** 12:55
<Mathijs_nd> Anyone know of any projects that are raising? Series A series B seed round. Hit me up

Looking for a new opportunity to dive in.

**bridge-bot** 13:33
<TomasGruner> Hey guys! I wanted to talk a bit with other client teams about current lean status and ask some questions. Any client teams up for a meet?

**bridge-bot** 13:35
<justindrake> re: **@sauliusgr**
> Hey, a new Lean client https://x.com/grandineio/status/2011057996172767568?s=46 !
Does it have a name? Grandean? :)

**bridge-bot** 13:36
<sauliusgr> I guess beacon chain consensus clients will inherit the same name.

**bridge-bot** 13:37
<sauliusgr> we later plan to move the code to the Grandine's repo once lean becomes a bit more mature and becomes more clear how to share the code.

**bridge-bot** 13:38
<sauliusgr> the goal would be to inherit the structure/architecture of Grandine without copy/pasting it.

**bridge-bot** 13:39
<corcoranwill> re: **@TomasGruner**
> Hey guys! I wanted to talk a bit with other client teams about current lean status and ask some questions. Any client teams up for a meet?
hey @TomasGruner happy to set aside some time on the call tomorrow to this, if that helps


### 2026-01-14

**bridge-bot** 14:03
<corcoranwill> https://ethereumfoundation.zoom.us/j/4840114962?pwd=S8FArsXkTutjZDmVohZ7b0VOCaY4An.1

**bridge-bot** 14:03
<corcoranwill> reminder that the weekly breakout room is starting right now

**bridge-bot** 15:47
<Abhij55t> re: **@corcoranwill**
> https://ethereumfoundation.zoom.us/j/4840114962?pwd=S8FArsXkTutjZDmVohZ7b0VOCaY4An.1
Is the recording available?

**bridge-bot** 15:47
<corcoranwill> re: **@Abhij55t**
> Is the recording available?
soonTM

**bridge-bot** 15:48
<corcoranwill> there is a YouTube playlist of all the calls.  I’ll post today’s call in a few hrs

**bridge-bot** 15:58
<Abhij55t> re: **@corcoranwill**
> there is a YouTube playlist of all the calls.  I’ll post today’s call in a few hrs
Can you pls share the playlist.. I am new here

**bridge-bot** 16:00
<corcoranwill> re: **@Abhij55t**
> Can you pls share the playlist.. I am new here
https://www.youtube.com/watch?v=AeCY-vabyuY&list=PLJqWcTqh_zKF_Q9HNXBLW_AtktsjToTIu

**bridge-bot** 16:00
<corcoranwill> ofc and welcome!

**bridge-bot** 16:01
<Abhij55t> re: **@corcoranwill**
> ofc and welcome!
Thanks

**bridge-bot** 16:01
<corcoranwill> @unnawut <@313376704712278017> would it be possible to add the playlist to leanroadmap?

**bridge-bot** 16:02
<unnawut> Already here
[attachment: file_20.jpg]

**bridge-bot** 16:02
<unnawut> Maybe it needs a better title? 🤔

**bridge-bot** 16:02
<corcoranwill> re: **@unnawut**
> Already here
my eye missed it.  thanks!


### 2026-01-19

**bridge-bot** 13:29
<corcoranwill> Hi all - 

*the breakout room YT playlist (https://www.youtube.com/playlist?list=PLJqWcTqh_zKF_Q9HNXBLW_AtktsjToTIu) has been updated and now includes the two most recent calls
*an issue has been opened for call #23 (https://github.com/ethereum/pm/issues/1880)—as usual, this includes the notes from call #22

please feel free to add any commens on the issue if you have specific topics or PQs to discuss on Wed at 2pm UTC (the time and day for our _weekly_ breakout room)


### 2026-01-21

**bridge-bot** 15:12
<katya_rz> Discord channels example. We may have it inside R&D or separate, depending on authorization and joining complexity. But if the final goal is to join efforts with CL/EL, then it probably makes sense to start it in R&D to avoid migrating later and splitting discussions between two servers.

My main takes are:
- threads
- flexible user groups
- all the channels in one place
[attachment: file_21.jpg]

**bridge-bot** 15:15
<corcoranwill> re: **@katya_rz**
> Discord channels example. We may have it inside R&D or separate, depending on authorization and joining complexity. But if the final goal is to join efforts with CL/EL, then it probably makes sense to start it in R&D to avoid migrating later and splitting discussions between two servers.

My main takes are:
- threads
- flexible user groups
- all the channels in one place
thanks for the feedback!  as noted on the call, we are going to start off by consolidating various Telegram discussions into a single Telegram group w/ multiple threads—so, we will def have threads and channels will be in one place.

**bridge-bot** 15:20
<KolbyML> re: **@katya_rz**
> Discord channels example. We may have it inside R&D or separate, depending on authorization and joining complexity. But if the final goal is to join efforts with CL/EL, then it probably makes sense to start it in R&D to avoid migrating later and splitting discussions between two servers.

My main takes are:
- threads
- flexible user groups
- all the channels in one place
I think having discord channels in the main R&D server is good. I think we should get Paul from devops to have bridges between the channels, as Discord notifications are not the best. Often times even if I do enable discord notifications they are often delayed 10-30 minutes. So being able to stay on telegram, but get the benefits of collaboration on the main R&D server would be greatly beneficial

**bridge-bot** 15:22
<KolbyML> I think the context discovery of having all things take place on 1 telegram group will increase productivity as information is spread more efficiently to participants

**bridge-bot** 15:24
<KolbyML> re: **@katya_rz**
> Discord channels example. We may have it inside R&D or separate, depending on authorization and joining complexity. But if the final goal is to join efforts with CL/EL, then it probably makes sense to start it in R&D to avoid migrating later and splitting discussions between two servers.

My main takes are:
- threads
- flexible user groups
- all the channels in one place
I don’t think we should have a separate discord server for leanEthereum being disconnected from the main R&D would have bad second order affects

**bridge-bot** 15:24
<KolbyML> Long term

**bridge-bot** 15:25
<KolbyML> I don’t think anyone would have an issue with Ethereum R&D happening on the Ethereum R&D server

**bridge-bot** 15:25
<katya_rz> The more we delay moving to discord, the more painful it will be later when we merge with CL/EL. If we will merge

**bridge-bot** 15:25
<KolbyML> re: **@KolbyML**
> I think having discord channels in the main R&D server is good. I think we should get Paul from devops to have bridges between the channels, as Discord notifications are not the best. Often times even if I do enable discord notifications they are often delayed 10-30 minutes. So being able to stay on telegram, but get the benefits of collaboration on the main R&D server would be greatly beneficial
Doesn’t this solve your concerns?

**bridge-bot** 15:26
<KolbyML> We can make 1 for 1 channels for the discord/telegram channel/threads now

**bridge-bot** 15:26
<KolbyML> @pjickling that shouldn’t be a problem right?

**bridge-bot** 15:26
<katya_rz> re: **@KolbyML**
> Doesn’t this solve your concerns?
how to migrate threads? Is it possible?

**bridge-bot** 15:27
<katya_rz> or pinning the user groups

**bridge-bot** 15:27
<KolbyML> I think we shouldn’t use discord threads

**bridge-bot** 15:27
<KolbyML> We can disable them on the channels

**bridge-bot** 15:28
<KolbyML> re: **@katya_rz**
> or pinning the user groups
Not sure what you mean by that but we can cross link invites using pins

**bridge-bot** 15:29
<katya_rz> re: **@KolbyML**
> I think we shouldn’t use discord threads
But that's the one of the main PROs. Example: if I need to investigate an issue between Ream and Zeam only, I am making a thread to avoid the noise in the channel. Or other cases.

**bridge-bot** 15:31
<KolbyML> re: **@katya_rz**
> But that's the one of the main PROs. Example: if I need to investigate an issue between Ream and Zeam only, I am making a thread to avoid the noise in the channel. Or other cases.
I think the main advantage of discord is collaboration and not growing the leanEthereum effort in a bubble that one day could pop. Maybe there is a way to do temp channels on TG @pjickling might know more. If there is a client interop problem I don't think that should be discussed on Ethereum R&D discord either way

**bridge-bot** 15:38
<KolbyML> The problem can be brought up there of course, but the debugging is best elsewhere to clarify my statement

**bridge-bot** 15:42
<KolbyML> I am also fine for the debugging to be in the channels themselves

**bridge-bot** 15:50
<corcoranwill> https://t.me/+DInGSHzyFZg2ZTdh

**bridge-bot** 15:50
<KolbyML> I guess I am saying the biggest CONs of discord are
- bad notifications
- discord threads
IMO

- flexible user groups
- all the channels in one place
^ these are all solvable on TG?

But the main reason we want to be on the Ethereum R&D server is to not grow isolated in our own environment to find out we are misaligned when we do try to align, we should be as aligned as possible at all times

**bridge-bot** 15:53
<KolbyML> which is solvable via TG/Discord bridge?

**bridge-bot** 16:12
<potuz0> re: **@KolbyML**
> We can make 1 for 1 channels for the discord/telegram channel/threads now
discord bridge is horrible. For anyone that wants to follow what's going on 
1) Telegram is impossible to discover
2) The bridge is unreadable. 

There is already a server for Ethereum R&D. The fact that new random TG groups keep popping up for research is crazy to me

**bridge-bot** 16:14
<KolbyML> re: **@potuz0**
> discord bridge is horrible. For anyone that wants to follow what's going on 
1) Telegram is impossible to discover
2) The bridge is unreadable. 

There is already a server for Ethereum R&D. The fact that new random TG groups keep popping up for research is crazy to me
Ethereum R&D telegram server? I never seen an invite to it, for 1) we should pin an invite to TG/Discord in all relevant channels, 2) you are more versed in it then me, I don't think I can comment on that

**bridge-bot** 16:18
<potuz0> re: **@KolbyML**
> Ethereum R&D telegram server? I never seen an invite to it, for 1) we should pin an invite to TG/Discord in all relevant channels, 2) you are more versed in it then me, I don't think I can comment on that
Ethereum R&D Discord Server!

**sky.cactus** 19:31
It may be worth figuring out why your notifications are broken.  On my desktop, all notifications are ~instant.  On GrapheneOS with Google Play Services disabled I don't get any notifications (because Discord uses Google Play Services to handle notifications).  On Android with Google Play Services notifications are ~instant.

**bridge-bot** 19:49
<KolbyML> re: **@postquantum_bot**
> <sky.cactus> [reply]: It may be worth figuring out why your notifications are broken.  On my desktop, all notifications are ~instant.  On GrapheneOS with Google Play Services disabled I don't get any notifications (because Discord uses Google Play Services to handle notifications).  On Android with Google Play Services notifications are ~instant.
Notifications for everything are instant on desktop. My problems are on iOS, telegram works fine, every other messaging app notifications are instant, it is just discord.


### 2026-01-22

**sky.cactus** 08:54
A quick internet search suggests this isn't a terribly uncommon problem, and it can have one of several causes, all of which are fixable via various configuration settings.  A couple likely candidates are idle delay on desktop (Discord routes messages to desktop by default until you are "inactive" on it for a configurable amount of time) and iPhone Background App Refresh settings.


### 2026-02-15

**jasper.the.friendly.ghost** 18:43
Excuse my laity, but this seems like a massive result. Do we feel comfortable about current timelines still?

https://www.preprints.org/manuscript/202510.1649

**bridge-bot** 18:45
<potuz0> re: **@postquantum_bot**
> <jasper.the.friendly.ghost> Excuse my laity, but this seems like a massive result. Do we feel comfortable about current timelines still?

https://www.preprints.org/manuscript/202510.1649
Had I known about Twitter before I would probably have gotten more traction on susy vertex algebras


### 2026-02-16

**.fjl** 08:20
Regarding discussions about lean Ethereum, I can only say, Discord R&D server is the place! The discussion should def. be moved here, and channels should be created.


### 2026-02-25

**wolovim** 21:11
first pq interop call up on forkcast: https://forkcast.org/calls/pqi/028

**bridge-bot** 21:14
<shariqnaiyer> clean


### 2026-02-27

**0xblacktemplar** 22:33
Are there discussion / ideas / plans for how to handle EOA accounts that don't migrate to quantum-secure signatures? Are we just letting attackers take those assets as a honeypot or are we freezing/burning them or something more advanced like the need to prove pocession of the seed phrase (which would at least help all the accounts that use seed phrases)?


### 2026-03-04

**wolovim** 20:58
- pq interop #29: https://forkcast.org/calls/pqi/029
- pq tx sigs #3: https://forkcast.org/calls/pqts/003


### 2026-03-11

**wolovim** 20:12
https://forkcast.org/calls/pqi/030/


### 2026-03-25

**dionysuzx** 21:34
https://forkcast.org/calls/pqi/033


### 2026-04-01

**dionysuzx** 16:22
https://forkcast.org/calls/pqts/005


### 2026-04-02

**exploittheexploit** 06:17
<@129305432891195393>  timed-me out for posting this. Hilarious, biased fart faces want to tell you what to implement.

That post-quantum algorithm that standardized by NIST got cracked on a weekend on a single notebook. It’s a scam what NIST have. Intentionally limiting security levels because “no need for more” and encourage even to aim for maximum performance over SECURITY completely ignoring Moore’s Law.

**_shemnon** 16:21
I see you've found dbj's blogs. While cryptodevs may not have cryptographers this group does, and are aware of the issues and don't need the flashy hype around it. Your telling elides significant details.

**exploittheexploit** 21:43
I don't "found", I probably know it longer than anyone else here. Need "flashy hype" when there is a need to respond to those who making dangerously wrong claims. 

I'm currently filing a national patent, I will have 12 months to initiate PCT at WIPO and after some time to file patent in other nations.  If anyone in the U.S.A or other countries members of WIPO trying to steal my work and claim patent, I have a bad news for them. Their trademark will be thrown out to the trash because even if I filed in another country first, PCT will use the national application filling so I can block globally any attempt to patent my cryptographic software which I designed for ultra-high post-quantum security.

There is no NIST algorithm that comes even close to the security I have. At the lowest tier I have smaller signatures then NIST has at the highest Level 5 tier (128-bit).

**shariqnaiyer** 21:47
have fun bro

**exploittheexploit** 22:00
The largest tier I offer is 16384-bit QUANTUM! You have no idea what's going on. Unlikely someone need this big key, but you can use today comfortably 512-bit QUANTUM. 

NIST has a strong incentive to limit at 128-bit (so as they claim) while ML-KEM on all levels in reality only provides 93-bit. NIST is a scam! **One of their standardized post-quantum algorithm got rekt by a guy on a weekend with a single notebook!!!**

Clowns like to depend on NIST. <:crazycry:932693133546889216> 🤡

**shariqnaiyer** 22:01
<@&595685821026271242>

**nixo.eth** 23:28
<@1471370091462656051> put you in a timeout, please stay civil here


### 2026-04-07

**sky.cactus** 14:57
Which version (if any or all) of TLS is minimum for quantum resistance?


### 2026-04-08

**bridge-bot** 08:24
<yorickdowne> Did you even try to Google that? Bang this into a Google search prompt: “which version of tls supports quantum resistant algorithms?”

**sky.cactus** 09:25
My trust of the people in this room is much higher than my trust of Google results these days.  That being said, you are right that this is probably something more appropriate for an LLM chat, so I'll follow-up there.

**_shemnon** 15:21
There are some builds of TLS 1.3 that support hybrid x-wing style protocols, which are an EC algo (X25519, P256, P384) with ML-KEM (768 or 1024) - but like all tls you need to limit your accepted suites to prevent protocol downgrade by your counterpart.  TLS 1.2 is all EC IIRC

**_shemnon** 15:22
And PQC only matters durrng the handshake, AES (at 256 bits) is already quantum secure

**bridge-bot** 15:22
<potuz0> re: **@postquantum_bot**
> <_shemnon> There are some builds of TLS 1.3 that support hybrid x-wing style protocols, which are an EC algo (X25519, P256, P384) with ML-KEM (768 or 1024) - but like all tls you need to limit your accepted suites to prevent protocol downgrade by your counterpart.  TLS 1.2 is all EC IIRC
Also authentication still relies on the certificates which are RSA/ECDSA so no full quantum requests

**bridge-bot** 15:23
<potuz0> re: **@postquantum_bot**
> <_shemnon> And PQC only matters durrng the handshake, AES (at 256 bits) is already quantum secure
ahh jinx

**_shemnon** 15:25
Certs can be pure-pq or hybrid in 1.3, that is something you need to ensure if you are making a fully resistant path.  Browser support is still a work in progress.

**bridge-bot** 15:35
<potuz0> re: **@postquantum_bot**
> <_shemnon> Certs can be pure-pq or hybrid in 1.3, that is something you need to ensure if you are making a fully resistant path.  Browser support is still a work in progress.
yes in theory 1.3 accepts pq certs, but the whole PKI ecosystem needs to change.

**_shemnon** 15:38
I think that's the signal that needs to be surfaced.  Solutions exist, they are not being used.  Add WiFi gear to that list too, as WPA3 is entirely EC dependent.

**bridge-bot** 16:05
<yorickdowne> Google is part of the supporters of the ISRG who run Let's Encrypt. I'm assuming that by 2029, that infra will have been hardened, same for Chrome and other browsers

**bridge-bot** 16:07
<yorickdowne> "In the next few years at the latest", as candidates are vetted

https://community.letsencrypt.org/t/post-quantum-crypto-roadmap/245173

**bridge-bot** 16:10
<shemnon> Diffusion of use is a major concern.  For certs it's easy because they expire and a coordinated "PQ-only" mandate for new certs can be created.  For optional stuff like WiFi? That's the tail risk.  The way this translates into Eth is that consensus and blobs will be fairly short lived transitions (built in protocol deadlines), but the end user accounts will take forever to migrate without some serious incentives or heavy handed "No EC past 2035" rules like OP is imposing.

**bridge-bot** 16:14
<yorickdowne> Your saving grace for a while there is going to be the cost of attack. And yes, WiFi needs to move - which on the corporate and consumer side only happens when new gen gear is out, with a one-to-two gen lag. 

WiFi 9 is slated to get PQ  cryptography. That's in the 2030s.

Expect that to roll out gradually over 10 years after that

**bridge-bot** 16:17
<yorickdowne> WiFi 6 already supports group key rotation. An org that has a reason to worry about an attack against their WiFi (nation states and their defense contractors, for example) could do key rotation now, and hop to WiFi 9 as soon as gear is out by their vendor of choice (Cisco, Juniper, Ruckus, etc etc)

**bridge-bot** 16:18
<yorickdowne> Whether they actually will - well, let's say IT departments aren't always on the ball :/

**bridge-bot** 16:19
<shemnon> key rotation doesn't stop HNDL, it just makes it more expensive.

**bridge-bot** 16:20
<yorickdowne> Correct. Or it can stop it if it rotates faster than current hardware can break. As far as we can tell no current hardware can break.

**bridge-bot** 16:20
<yorickdowne> And with a say 10% chance of "quantum day" by 2032, WiFi 9 would be there in time

**bridge-bot** 16:20
<yorickdowne> Make it too expensive to bother now; upgrade when you can; don't worry if your secrets are worth peanuts

**bridge-bot** 16:21
<yorickdowne> And "a few million" is peanuts compared to the initial cost of a quantum break

**bridge-bot** 16:21
<shemnon> HNDL doesn't worry about live decryption, you "decrypt later"

**bridge-bot** 16:22
<yorickdowne> For some value of "stop", obviously .. yeah

**bridge-bot** 16:22
<yorickdowne> That. So, still, world is not ending.

**wolovim** 17:26
https://forkcast.org/calls/pqi/034

**bridge-bot** 17:33
<corcoranwill> thanks, Marc!


### 2026-04-09

**bridge-bot** 09:15
<sebastiengllmt> is there any document that talks about what Ethereum addresses will look like in a post-quantum world?
i.e. will it still be a keccak hash of a public key (just of some post-quantum scheme's public key), or will the address format visually change?

**_shemnon** 16:02
Nothing is fixed, but all the proposals I've seen are still trimmed keccak hashes of the public key, differing only on wether domain separation bytes are applied.

Changing the address touches on an old but still live issue about "Address Space Expansion" - the key barrier being any EVM opcode taking an address trims the register to the bottom twenty bytes. Some contracts have taken advantage of that to pack data and not clean it up before use, so simply expanding those opcodes it is not a zero-impact change.

My thought is the correct place to address this is when zkVM guest programs are adopted, as it's a fresh system with no baggage. There are a number of ways to map this into EVM when calling an EVM contract that are best examined at the correct time.


### 2026-04-15

**dionysuzx** 17:09
todays post quantum interop call: https://forkcast.org/calls/pqi/035

**dionysuzx** 17:10
todays post quantum tx sigs call: https://forkcast.org/calls/pqts/006


### 2026-05-06

**dionysuzx** 17:27
https://forkcast.org/calls/pqi/038


### 2026-05-13

**dionysuzx** 17:14
todays post quantum interop call: https://forkcast.org/calls/pqi/039
todays post quantum tx sigs call: https://forkcast.org/calls/pqts/008


### 2026-05-29

**bridge-bot** 01:20
<yorickdowne> Google is part of the supporters of the ISRG who run Let's Encrypt. I'm assuming that by 2029, that infra will have been hardened, same for Chrome and other browsers


### 2026-06-24

**bridge-bot** 16:19
<potuz0> What's the size of the aggregated attestations for 1M validators divided by 32?

**bridge-bot** 16:19
<potuz0> PQ I mean

**bridge-bot** 16:33
<GottfriedHerold> 32 bits or 32 bytes?

**bridge-bot** 16:33
<emile17> re: **@potuz0**
> What's the size of the aggregated attestations for 1M validators divided by 32?
The stark size doesn't grow that much with the number of aggregated signatures: O(log(n).log(log(n))). What matters is really the rate of the Reed Solomon code. As a general answer I would say ≈ 256 KiB. If you are fine waiting a bit (300ms) more in the final recursive aggregation, you can even get to 128 KiB. Details can be found here (https://github.com/leanEthereum/leanVM/blob/main/misc/images/fancy-aggregation.png) (last column).

**bridge-bot** 16:34
<Benewagner> re: **@emile17**
> The stark size doesn't grow that much with the number of aggregated signatures: O(log(n).log(log(n))). What matters is really the rate of the Reed Solomon code. As a general answer I would say ≈ 256 KiB. If you are fine waiting a bit (300ms) more in the final recursive aggregation, you can even get to 128 KiB. Details can be found here (last column).
That’s the size of an aggregate. If you want to divide that by 32 you get 8 KiB or 4 KiB respectively

**bridge-bot** 16:36
<potuz0> re: **@GottfriedHerold**
> 32 bits or 32 bytes?
1M/32 meaning approx 31K keys. Didn't want to do the division :)

**bridge-bot** 16:39
<potuz0> re: **@emile17**
> The stark size doesn't grow that much with the number of aggregated signatures: O(log(n).log(log(n))). What matters is really the rate of the Reed Solomon code. As a general answer I would say ≈ 256 KiB. If you are fine waiting a bit (300ms) more in the final recursive aggregation, you can even get to 128 KiB. Details can be found here (last column).
Thanks! So if I keep parameters as today and take about 8 different aggregates per block I'd expect 2MB blocks? Or is it guaranteed that we would have an overlapping system that will guarantee a single aggregate is enough?

**bridge-bot** 16:40
<potuz0> Nvm, I guess 2Mb is realistic

**bridge-bot** 16:40
<emile17> you can always further aggregate your 8 previously aggregated signatures, with or without overlap.

**bridge-bot** 16:40
<potuz0> re: **@emile17**
> you can always further aggregate your 8 previously aggregated signatures, with or without overlap.
Not if they are for different heada

**bridge-bot** 16:40
<emile17> You can still do it ;)

**bridge-bot** 16:43
<emile17> See for instance here (https://github.com/leanEthereum/leanVM/blob/3ed1241b5e9c10d88764c2f4f453b0d5e5e4d4f4/tests/test_multisignatures.rs#L121): `single_message_a` and `single_message_b`, two previously aggregated signatures, on different messages (i.e. different heads) are aggregated together

**bridge-bot** 16:44
<potuz0> Ok, so just to be clear, you're telling me that the aggregation scheme is such that the proposer will be able to pack 31K attestations, evenly split among 8 different heads, with the proof to verify them in 256KBytes, is this the expectation?

**bridge-bot** 16:45
<emile17> Yes

**bridge-bot** 16:45
<potuz0> Thanks

**bridge-bot** 16:59
<potuz0> Reason I ask is because I am trying unsuccesfully to get some feedback/immediate blocker as to why not go with the following. 

1. Attester has on-chain a PQ safe pubkey. 
2. Every epoch it generates a BLS keypair, this generation is deterministic, it takes as seed the PQ secret, an anchor root and a slot when it's going to attest. 
3. During the epoch they broadcast a message signed with the PQ key with the BLS pubkey (or a variant in which they only send the hash instead if you're worried that it can be cracked in minutes) and a ZK proof of correct derivation. The attester has minutes to generate this proof. The purpose of the proof is to ensure that the attester cannot equivocate on this message. 
4. At attestation time the attester simply signs with the provided BLS pair and anyone can aggregate. In the variant where it sent a hash it also needs to provide an opening, point being that anyone forging this attestation has to crack it in milliseconds, not seconds, not minutes. 
5. Anyone can aggregate these attestations and we do not need to rely on centralized aggregators or a new role for aggregators. 
6. Only people that have seen the broadcast in 3 can verify such aggregates. But anyone that has seen the messages can verify if the aggregate is invalid. 
7. Proposer only includes aggregations that it can verify. Because of the non-equivocation property of 3, only malicious proposers can include invalid aggregates. 
8. Attesters that have seen the message 3 can verify the aggregate/block and will only attest to blocks they can verify. Blocks with invalid aggregates can be made canonical, aggregation verification is not part of the STF. But because of the non-equivocating nature, only malicious attesters can vote for invalid aggregates. 
9. Anyone can prove that an attester/proposer is malicious by providing the original PQ signed message that had deterministic BLS key. So both proposers including <clipped message>

**bridge-bot** 17:04
<mratsim> re: **@potuz0**
> Reason I ask is because I am trying unsuccesfully to get some feedback/immediate blocker as to why not go with the following. 

1. Attester has on-chain a PQ safe pubkey. 
2. Every epoch it generates a BLS keypair, this generation is deterministic, it takes as seed the PQ secret, an anchor root and a slot when it's going to attest. 
3. During the epoch they broadcast a message signed with the PQ key with the BLS pubkey (or a variant in which they only send the hash instead if you're worried that it can be cracked in minutes) and a ZK proof of correct derivation. The attester has minutes to generate this proof. The purpose of the proof is to ensure that the attester cannot equivocate on this message. 
4. At attestation time the attester simply signs with the provided BLS pair and anyone can aggregate. In the variant where it sent a hash it also needs to provide an opening, point being that anyone forging this attestation has to crack it in milliseconds, not seconds, not minutes. 
5. Anyone can aggregate these attestations and we do not need to rely on centralized aggregators or a new role for aggregators. 
6. Only people that have seen the broadcast in 3 can verify such aggregates. But anyone that has seen the messages can verify if the aggregate is invalid. 
7. Proposer only includes aggregations that it can verify. Because of the non-equivocation property of 3, only malicious proposers can include invalid aggregates. 
8. Attesters that have seen the message 3 can verify the aggregate/block and will only attest to blocks they can verify. Blocks with invalid aggregates can be made canonical, aggregation verification is not part of the STF. But because of the non-equivocating nature, only malicious attesters can vote for invalid aggregates. 
9. Anyone can prove that an attester/proposer is malicious by providing the original PQ signed message that had deterministic BLS key. So both p <clipped message>

**bridge-bot** 17:05
<potuz0> re: **@mratsim**
> Is the PQ safe pubkey coming from EIP-2333?
I don't undersand, the PQ safe pubkey has to be an actual PQ-safe signing scheme

**bridge-bot** 17:05
<potuz0> whatever you have now in mind using Hash based systems, lattice, whatever you want to use, but I want to take the PQ-signing out of the hot path

**bridge-bot** 17:07
<potuz0> One of the biggest flaws of the above design is about slashing: an attacker can break the BLS key after the fact and submit a slashable offense, however, I believe this to be pretty contained given the anchor root and slot being already set, so no double signing on different shufflings for example

**bridge-bot** 17:08
<emile17> re: **@potuz0**
> Reason I ask is because I am trying unsuccesfully to get some feedback/immediate blocker as to why not go with the following. 

1. Attester has on-chain a PQ safe pubkey. 
2. Every epoch it generates a BLS keypair, this generation is deterministic, it takes as seed the PQ secret, an anchor root and a slot when it's going to attest. 
3. During the epoch they broadcast a message signed with the PQ key with the BLS pubkey (or a variant in which they only send the hash instead if you're worried that it can be cracked in minutes) and a ZK proof of correct derivation. The attester has minutes to generate this proof. The purpose of the proof is to ensure that the attester cannot equivocate on this message. 
4. At attestation time the attester simply signs with the provided BLS pair and anyone can aggregate. In the variant where it sent a hash it also needs to provide an opening, point being that anyone forging this attestation has to crack it in milliseconds, not seconds, not minutes. 
5. Anyone can aggregate these attestations and we do not need to rely on centralized aggregators or a new role for aggregators. 
6. Only people that have seen the broadcast in 3 can verify such aggregates. But anyone that has seen the messages can verify if the aggregate is invalid. 
7. Proposer only includes aggregations that it can verify. Because of the non-equivocation property of 3, only malicious proposers can include invalid aggregates. 
8. Attesters that have seen the message 3 can verify the aggregate/block and will only attest to blocks they can verify. Blocks with invalid aggregates can be made canonical, aggregation verification is not part of the STF. But because of the non-equivocating nature, only malicious attesters can vote for invalid aggregates. 
9. Anyone can prove that an attester/proposer is malicious by providing the original PQ signed message that had deterministic BLS key. So both p <clipped message>

**bridge-bot** 17:12
<potuz0> re: **@emile17**
> Iiuc, at every epoch, a validator would have to download in total 1M (total number of validators) * 128 KiB (size of a zk-stark) = 128 GiB, what do I miss ?
yeah if the minimum size to prove correct generation is 128KB then that's a killer immediately

**bridge-bot** 17:13
<potuz0> or even proof correct signing is 128KB

**bridge-bot** 17:14
<potuz0> But then an aggregator in the current scheme would have such requirements as well isn't it?

**bridge-bot** 17:14
<potuz0> at least divided by the committee

**bridge-bot** 17:18
<emile17> re: **@potuz0**
> yeah if the minimum size to prove correct generation is 128KB then that's a killer immediately
We can improve. I recall a zk-stark developped by starkware: ziggy (https://x.com/EliBenSasson/status/1332057814131494917?s=20), to create a signature where the private key is a hash-preimage, that was arround 10 KiB (likely with conjectures). But it would still be 10 GiB of download, per epoch, per validator.

**bridge-bot** 17:25
<emile17> re: **@potuz0**
> But then an aggregator in the current scheme would have such requirements as well isn't it?
I don't think so, because in the current scheme, as an aggregator, you see either raw XMSS signatures (on the order of the kilobyte), or previously aggregated signatures (a few hundreds bytes per attestation, potentially even less, thanks to zk-stark compression).

**bridge-bot** 17:31
<potuz0> Thanks a lot this has been quite instructive. So If instead of sending a zk proof of correct derivation I send just the signature, then I can count with 1KB, but then I need to deal with equivocations somehow

**bridge-bot** 17:33
<mratsim> re: **@potuz0**
> I don't undersand, the PQ safe pubkey has to be an actual PQ-safe signing scheme
EIP-2333 generates a PQ safe secret key. Then deriving a PQ safe keypair from it is just deriving a pubkey from a seckey

**bridge-bot** 17:35
<mratsim> This allows validators to reuse their seed phrase

**bridge-bot** 18:00
<potuz0> re: **@mratsim**
> EIP-2333 generates a PQ safe secret key. Then deriving a PQ safe keypair from it is just deriving a pubkey from a seckey
But that BLS key can only be used once right? In that case yes you could envision systems with ephemeral BLS keys that keep rotating on chain. But the fundamental problem I think I have is dealing with the equivocation on the message: "I'm going to be attesting with this next BLS key" . I believe if we solve this problem all others are minor. But @emile17 seems to be hinting (well more than hinting, stating) that zk proofs are no solution to this. And yeah this seems to be fundamental

**bridge-bot** 18:05
<emile17> re: **@potuz0**
> But that BLS key can only be used once right? In that case yes you could envision systems with ephemeral BLS keys that keep rotating on chain. But the fundamental problem I think I have is dealing with the equivocation on the message: "I'm going to be attesting with this next BLS key" . I believe if we solve this problem all others are minor. But @emile17 seems to be hinting (well more than hinting, stating) that zk proofs are no solution to this. And yeah this seems to be fundamental
One solution to reduce bandwidth usage could be to aggregate (via recursion) the ZK-STARKs attesting correct derivation of the BLS pubkey.

**bridge-bot** 18:10
<potuz0> re: **@emile17**
> One solution to reduce bandwidth usage could be to aggregate (via recursion) the ZK-STARKs attesting correct derivation of the BLS pubkey.
That brings me back to the problem I want to solve which is to avoid the need of aggregators. Although it's already a good improvement in that aggregation is off the hot path

**bridge-bot** 18:20
<TomasGruner> re: **@potuz0**
> That brings me back to the problem I want to solve which is to avoid the need of aggregators. Although it's already a good improvement in that aggregation is off the hot path
@potuz0 About moving aggregation off the hot-path, one solution is having Goldfish as fork-choice, with a "heartbeat committee" of ~256 validators driving the non-finalized chain. Since there's a small number of signatures, we can skip aggregation for them (2Kb x 256 = ~0.5Mb, there are ways to further reduce this), leaving the need of aggregation for finality votes only, which can be aggregated in the background over multiple slots.

**bridge-bot** 18:56
<potuz0> re: **@TomasGruner**
> @potuz0 About moving aggregation off the hot-path, one solution is having Goldfish as fork-choice, with a "heartbeat committee" of ~256 validators driving the non-finalized chain. Since there's a small number of signatures, we can skip aggregation for them (2Kb x 256 = ~0.5Mb, there are ways to further reduce this), leaving the need of aggregation for finality votes only, which can be aggregated in the background over multiple slots.
Yeah, I'm aware of this being the plan, but I'm very skeptical of a system in which the whole finality gadget is gatekeeped by a smaller set of aggregators. Perhaps the idea of using ephemeral keys is useless but I suspect that if equivocation on the ephemereal key can be ruled out, all the other problems are minor, and we can get rid of the aggregators


### 2026-06-29

**bridge-bot** 19:46
<potuz0> Hey @emile17 Sorry to keep banging on the same drum but I am still puzzled by your comment on the size of the ZK starks. I assume that your complain about the bandwidth necessary for validation in the scheme I mentioned is because of the ZK proof of correct generation that each attester needs to send to prove that they aren't equivocating in their message right? this is not about the PQ signature of that message in itself. Is this statement correct?

**bridge-bot** 19:52
<emile17> Correct, I would add that in your construction iiuc you don’t even need a real PQ signature like sphincs. Each validator could instead publicly register hash(secret_seed), and when a validator generates a ZK-STARK of correct derivation, it proves knowledge “in ZK” of the preimage of the hash (same idea as ziggy (https://x.com/EliBenSasson/status/1332057814131494917?s=20) actually)

**bridge-bot** 20:10
<emile17> re: **@potuz0**
> Hey @emile17 Sorry to keep banging on the same drum but I am still puzzled by your comment on the size of the ZK starks. I assume that your complain about the bandwidth necessary for validation in the scheme I mentioned is because of the ZK proof of correct generation that each attester needs to send to prove that they aren't equivocating in their message right? this is not about the PQ signature of that message in itself. Is this statement correct?
One way to reduce bandwidth could be to generate many (like 100) BLS keypairs, instead of only one, per ZK-STARK?

**bridge-bot** 20:59
<tcoratger> @potuz0 am I wrong if I say that your approach aims to limit the centralization due to the post quantum signature scheme with aggregation requiring a new aggregator special role?

If this is the case I really don't think it's a major problem because everything that we are doing right now for leanVM and the aggregation machinery is CPU based and so the aggregator role just requires you to buy a laptop (leanVM benchmarks are run by @emile17 on a M4 which is very far from the GPU clusters for real time block proving where the question of centralization can arise) or maybe I missed something in the conversation.

**bridge-bot** 21:27
<potuz0> re: **@tcoratger**
> @potuz0 am I wrong if I say that your approach aims to limit the centralization due to the post quantum signature scheme with aggregation requiring a new aggregator special role?

If this is the case I really don't think it's a major problem because everything that we are doing right now for leanVM and the aggregation machinery is CPU based and so the aggregator role just requires you to buy a laptop (leanVM benchmarks are run by @emile17 on a M4 which is very far from the GPU clusters for real time block proving where the question of centralization can arise) or maybe I missed something in the conversation.
yes, my main concern is the new aggregator role. I dislike the fact that offchain forkchoice may have a different view than onchain forkchoice and therefore finality because of aggregators only including some attestations. I believe using ephemeral keys is a promising way of keeping the attesting set and the aggregating set being the same set. I can deal with issues like an attacker "breaking an ephemeral BLS key and sending a slashable offsense" type of attacks by simply noticing that only valid attestations need to be slashed for finality safety issues (today we slash any attestation, valid or not) and we can make sure that the attacker can only produce invalid attestations  (for finality purposes). The main problem I cannot solve is how to make sure that attesters do not equivocate in their BLS key generation. Anyway, perhaps this is a deadend, but I lose nothing looking into it.

**bridge-bot** 21:27
<potuz0> keeping attestation signature to be BLS would also make client pipeline simpler IMO


### 2026-06-30

**minage_17933** 23:53
[attachment: image.jpeg]
[attachment: image.jpeg]


### 2026-07-01

**bridge-bot** 15:01
<potuz0> re: **@emile17**
> Correct, I would add that in your construction iiuc you don’t even need a real PQ signature like sphincs. Each validator could instead publicly register hash(secret_seed), and when a validator generates a ZK-STARK of correct derivation, it proves knowledge “in ZK” of the preimage of the hash (same idea as ziggy actually)
yes, right, and also right that they could send many keypairs in advance. There are a number of different tradeoffs though, if they send pubkeys, then those don't need to be later included in messages for verification but an attacker can have minutes to break them (or several minutes if you send many of them). If you send hashes that's fine but then 1) openings need to be included with the aggregate and 2) you don't get the benefit that the anchor seed can be the latest justified checkpoint and thus avoid any after-the-fact breaking of the BLS key and sending an equivocating attestation for a different branch. I'll write down in full the protocol as I am thinking it in the current status and the tradeoffs to forkchoice safety + slashing mechanisms (for example we now slash any attestation even if they are invalid, although slashing only valid ones would be fine, only valid includable attestations can cause trouble, in the above proposal the attacker can create a slashable attestation but only invalid ones). 

At any rate, the crytographers at Offchainlabs (Pranay Achnury, Matteo Campanelli, Rosario Gennaro and  Mahimnha Kelkar) tell me that they have a PQ secure way of doing what I want without a ZK Snark and with less than 1Kb per message, so that's promissing.


### 2026-07-29

**wolovim** 20:28
https://forkcast.org/calls/pqi/049


### 2026-08-19

**wolovim** 16:45
https://forkcast.org/calls/pqts/013


### 2026-09-02

**wolovim** 17:40
https://forkcast.org/calls/pqts/014/


### 2026-09-16

**dhanush0512** 19:02
https://eipsinsight.com/calls/pqts/015

**wolovim** 19:21
¯\_(ツ)_/¯
https://forkcast.org/calls/pqts/015/?summary=notes


### 2026-09-25

**bridge-bot** 15:12
<nicolasgimenez> @Ounomachi i can't send you a dm, your talk in UBA is only for UBA's alumni? I have people from Bariloche and Hurlingham interested in participate. They work in quantum computing too.

**bridge-bot** 15:22
<Ounomachi> I guess it’s open for everyone

**bridge-bot** 15:22
<Ounomachi> We can share the form


### 2026-09-30

**tomaj2** 15:33
Hello! Big news: ethlambda, Lean Ethereum consensus client, is adding support for Ethereum mainnet
https://x.com/ethlambda_lean/status/2105304986930536626

We're currently finishing work on the Validator API and testing Glamsterdam support. Performance is already at around 500ms per block, but we have some improvements in the pipeline that should make this match the performance of other clients.

Feedback is more than welcome

**wolovim** 17:52
https://forkcast.org/calls/pqts/016/?summary=notes

