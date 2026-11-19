# #distributed-validators

Eth R&D Discord, category: Consensus R&D. Source: github.com/ethereum/eth-rnd-archive.


### 2020-07-16

**dankrad.eth** 16:35
👋

**maraschmiedt6542** 16:37
Welcomeeee 🙂

**sky.cactus** 16:37
This channel isn't nearly as secret as the name implies.

**sky.cactus** 16:38
On an unrelated note, having a channel topic set would be valuable.  🙂

**phil_govegan** 17:15
An advanced topic to discuss would also be how manage secret holder rotation / a change in the secret holder set.
Or maybe its trivial and I dont see it 🙂

**sacha6557** 17:32
thanks for the presentation! unfortunately I only managed to catch the last 15 minutes. will the recording be shared in this channel?

**maraschmiedt6542** 18:01
Yes will be sharing shortly

**phil_govegan** 18:45
Can you also share the slides?

**carlbeek** 19:11
Just to re-shill the work <@544848504078598144>, and I did on this topic. I think it is useful from the standpoint of formalising exactly what failure modes SSVs can prevent. (Particularly as the problem space is much bigger than "just" custodial staking.) https://notes.ethereum.org/@adiasg/preventing-eth2-validator-failure

**dankrad.eth** 19:51
> An advanced topic to discuss would also be how manage secret holder rotation / a change in the secret holder set.
> Or maybe its trivial and I dont see it 🙂
<@!311126836371259402> This is also a good question -- do we want to specify that? Because it isn't securely possible; nobody can prove that the old secret holders have deleted their secrets, and thus they will always be able to recreate the secret. So it might give people a false impression if we give a spec for that?

**dankrad.eth** 19:53
Does anyone here know how to create telegram bridges? I'd prefer to have this channel in Telegram 🙂

**djrtwo** 19:53
<@!555483069038198827> just join ussss

**djrtwo** 19:53
so much good stuff in discord these days 🙂 and not going to make a bridge for every room

**djrtwo** 19:53
but we can summon <@!191378736254287874> for help if we must

**dankrad.eth** 19:54
but more tools😩

**dankrad.eth** 19:54
and the discord app is a real resource hog

**djrtwo** 19:54
it is.

**phil_govegan** 20:08
<@!555483069038198827> `This is also a good question -- do we want to specify that? Because it isn't securely possible; nobody can prove that the old secret holders have deleted their secrets, and thus they will always be able to recreate the secret. So it might give people a false impression if we give a spec for that?`
Okay that's what I suspected.  Might be related: Isnt it possible for for minority of secret holders to take hostage the majority?

**dankrad.eth** 20:16
yes, any number >1/3 can block all signatures. But once we have withdrawal key exits, that isn't such a big problem anymore.

**dankrad.eth** 20:16
also, with >1/3 you can sign slashable messages if you can prevent the other parties from communicating with each other

**adiasg** 21:32
It's also possible to fine-tune these thresholds to your requirements.
Eg, if you're more worried about nodes crashing and going offline than nodes becoming controlled by an attacker, then you can choose to tolerate up to 1/2 nodes crashing but only up to 1/4 nodes making conflicting votes.

**dankrad.eth** 21:35
yeah. I suspect people would prefer adjusting in the other direction 😉

**adiasg** 21:40
For custodial staking solutions, yes. 
<@!550420431744794624> wants to run some of his SSVs on ESPs or such devices on his home network though! (which are more prone to crashing than malicious takeover) 😛

**dankrad.eth** 21:42
what's an ESP?

**adiasg** 21:42
https://en.wikipedia.org/wiki/ESP32

**dankrad.eth** 21:42
I wanna put some raspberry pi's under my floorboards 😉

**dankrad.eth** 21:42
aah yes

**dankrad.eth** 21:43
I think those aren't powerful enough. You can sign stuff but can't verify any state transitions

**adiasg** 21:44
Yup, I meant for Phase 0 only
Then probably should upgrade to 64-bit devices


### 2020-07-17

**maraschmiedt6542** 10:40
Hello Everyone, 

thank you for connecting to yesterday's community call!

For reference and those who were unable to attend, I have attached the details of the call recording and presentation below. 

Recording Link:
https://consensys.zoom.us/rec/play/v5F-d-ms_W03HdyX5gSDVv99W9S6fK6shyEXqfIKyEy0UyYLY1eiZOEWMLY8ml-53JjWei8U80O9uX_E
Password: 5x#.0wO1

Presentation:
https://docs.google.com/presentation/d/1XiHTOENFDbMHzvS2apd1tCNHkzgJ3KutryB8om5Ur6I/edit#slide=id.p

**tuxxy_** 11:34
Hey y’all, tux from NuCypher here

**jgm** 11:58
in https://notes.ethereum.org/@adiasg/preventing-eth2-validator-failure#Type-2 I'm curious as to the rationale behind the BNs deciding on the message to provide the VCs.

From my point of view, it would make more sense for the BNs to stay as they are today (_i.e._ possibly untrusted state providers) and instead alter VCs so they can choose which BNs they want to trust, either individually or in aggregate.

This would allow each VC to make their own decisions about what they trust enough to sign without requiring protocol changes, additional messages to manage leadership, _etc._

As for signing, separating out the signer functionality from the VC gives benefits.  Signers would be the gatekeepers to signing, so would contain slashing protection (in phase 0, at least).  This would make VCs stateless, so easier to manage and build resilient configurations, and having an m/n set of signers would result in security and resiliency.

So: BN manages chain state, VC decides what to sign, and signer does the signing.  Linkage betwen entities is loose, in that any VC can use any ephemeral combination of BCs to obtain state and VCs can use any combination of signers that meet its signing needs.

Also, BNs don't need to worry about aggregating signatures from VCs as the VC carries out the aggregation and the BN is just presented with a valid signature for a given attestation.  Which means they don't know or care if a VC is standalone, running in some threshold system, trusting the BC, using internal voting to decide on state, _etc._

**phil_govegan** 14:39
re type2: AFAIK vc are keeping track with previous signed messages, at least thats the case in prysm and lh. So I also dont understand why bns should decide on the message. I mean they could decide but this would lead unnecessarily to rejections by the vcs if that would result in a slashable msg.

**phil_govegan** 14:40
What is meant by "good" msg from bns?  Is there a ttl or how do you decide if it's not "good".

**dankrad.eth** 14:46
I don't undestand, if you want the VC to decide on which message to sign, it has to be almost a full beacon node

**phil_govegan** 14:54
Thats true. I think I might have misunderstood the proposed procedure. What does "good" msg mean in this context?

**phil_govegan** 15:10
Also, I dont see how vcs know at the end what msgs other vcs have signed and what msg has been broadcast. As vcs are keeping track of signed msgs, it is crucial that they know what has been signed to avoid slashings. IMO it would require some kind of round where they aknowledge that the threshold has been reached and to form shared knowledge.

**phil_govegan** 15:12
In the current proposal we aggregate this knowledge at bn level. But  it's vc's duty to avoid slashings so they would need to know.

**dankrad.eth** 15:13
I believe every VC should be paired with a BN 🙂

**phil_govegan** 15:13
Besides that, what's the procedure in case there is no threshold reached by vcs? Also is there a ttl?

**raulj** 15:19
> I believe every VC should be paired with a BN 🙂
<@!555483069038198827> at Prysmatic, when we originally designed the VC <> BN architecture back in Devcon Prague, the purpose of a VC was solely to serve as a lightweight wrapper around keys, with a strong assumption of trust. It was only later that it was recommended we include slashing protection in the VC. If SSV's require us to move back to the original, "full-trust" paradigm between VC <> BN I think that is fine

**dankrad.eth** 15:21
Yes, I actually think this is necessary even without SSVs

**dankrad.eth** 15:22
See this thread: https://github.com/ethereum/eth2.0-specs/issues/1969

**carlbeek** 15:26
> It was only later that it was recommended we include slashing protection in the VC. 
This is what I remember too from that session, although others (who weren't a part of that group) remember differently.

**carlbeek** 15:27
[attachment: IMG_20181029_130716.jpg]

**carlbeek** 15:27
Those are the notes from that discussion

**raulj** 15:27
wow my handwriting is embarrassing 😅

**carlbeek** 15:28
I am not necessarily advocating that we stick to the same setup moving forward tho.

**djrtwo** 15:28
I've wanted the VC to (1) be a small piece of software with a very limited communications surface and (2) to be able to protect itself from slashing since early. not sure when (2) came around
(1) is very important in an environment where we have hot keys. (2) opens up many more designs but is not 1000% critical

**djrtwo** 15:29
that said, if/when we move to fraud proofs for bad state transitions, it would be best to preserve optionlity on (2) if at all possible, but it does seem like a hard problem.

**raulj** 15:30
we should maintain (1) as an invariant as it simplifies a lot of things

**djrtwo** 15:30
agreed

**djrtwo** 15:30
and opens up more designs (even without (2)) -- e.g. trust one BN but broadcast to many

**djrtwo** 15:30
or load balance many vals against many trusted BNs

**carlbeek** 15:31
Unfortunately, the roll of (2) becomes very similar (operationally) to a BN in a world with fraud proofs

**djrtwo** 15:31
yes, it does

**dankrad.eth** 15:32
we can also introduce a new notion of a "state transition only bn"

**djrtwo** 15:32
although with statelessness or some sort of pre-state passing, the VC could just have state transition logic (no networking, block/state db, etc)

**djrtwo** 15:32
right

**djrtwo** 15:32
not a great compromise imo but something to consider

**dankrad.eth** 15:32
This could be run on any trusted hardware that is able to execute those and would protect from slashing like the current design

**djrtwo** 15:32
right

**dankrad.eth** 15:33
it's basically the same as putting it into the VC, but without having to duplicate code

**dankrad.eth** 15:33
and with some separation of concerns in terms of what code can actually access the key. The code that has full key access (VC) still stays simple

**carlbeek** 15:34
If it is possible to run multiple state transition functions as well as many BNs and VCs with (BFT) agreement, then I'd argue either we're overpaying for security, or our code is very unreliable.

**dankrad.eth** 15:37
it is certainly possible, always a matter of resources

**adiasg** 15:38
> <@!144468805697929216> 
> in https://notes.ethereum.org/@adiasg/preventing-eth2-validator-failure#Type-2 I'm curious as to the rationale behind the BNs deciding on the message to provide the VCs.
That is how it works today. The VC requests the message to be signed from the BN.

**adiasg** 15:41
> So: BN manages chain state, VC decides what to sign, and signer does the signing.
The first two things are tightly coupled (and gets even more so in Phase 1+). I don't see an immediate advantage by making these two components be able to not trust each other. It would result in a lot of redundancy without any benefits -- chain state will have to be managed at both BN and VC. (see https://github.com/ethereum/eth2.0-specs/issues/1969#issuecomment-659008908)

**adiasg** 15:43
> <@!311126836371259402> 
> What is meant by "good" msg from bns?  Is there a ttl or how do you decide if it's not "good".
Meaning that the message shouldn't be one that causes a slashing, from the perspective of that VC.

**adiasg** 15:55
> <@!555483069038198827> 
> This could be run on any trusted hardware that is able to execute those and would protect from slashing like the current design
Oooooooh this is a neat solution. Not sure how much effort is needed for implementing such software, but makes perfect sense in theory!

**jgm** 16:09
<@!544848504078598144> the BN doesn't send a message to the VC, the VC requests it.  This is an important distinction, as the VC can decide from where to fetch its data to sign (including such items as random sampling or even proofs to confirm the data it is signing is correct) without needing the trust relationship.

As for the BN/VC coupling, in phase 0 they are not coupled because although a bad proposal or attestation would not make the validator any money it is not a slashable offense.  As such, there is no trust requirement between the two: if a VC decides that a BN is feeding it bad information it can go talk to a different one without any significant downside.

If a signer cannot potect against slashing without knowing a significant amount about state it has a serious impact on validator security.  There needs to be some consideration of the balance between network security and validator security: so far it has all been in the favour of the network, and if that continues it will make it hard for people to stake.

**phil_govegan** 16:15
I think type2 implies a different relationship of bn/vc as it is implemented in clients currently, eg vc getting to know what msg reached threshhold from bn or bn giving vc msg to sign instead of requesting. Not that I am per se against it but I think it needs more clarification in the doc.

**adiasg** 16:21
> If a signer cannot potect against slashing without knowing a significant amount about state it has a serious impact on validator security.
For phase 1+, the slashing rules are (yet to be finalized, but generally seem to be) such that they require some state handling. This has minimal impact on the performance & security of a monolithic, trusted (BN+VC) client application.

If the trust assumptions between the BN and VC change, wherein the VC doesn't trust the BN's output to protect against slashing (like in SSVs), then the VC will have to re-verify it. This re-verification process (that requires state handling in the VC) is caused by the change in trust assumptions, and not really the validator architecture itself.

**jgm** 16:52
> This has minimal impact on the performance & security of a monolithic, trusted (BN+VC) client application.

Perhaps, but the point I keep trying to make is that there is no trust required between BN and VC in phase 0, and people are building solutions on that basis.  For example, HSMs could have a perfectly valid anti-slashing system built in to them for phase 0 that would suddenly be inadequate come phase 1.

If there needs to be a move from BN->VC->signer to BN+VC->signer then it either needs to be built with the ability for phase 1 validators to continue with valid phase 0 architectures or there needs to be a way for phase 0 validators to regain control of their funds before phase 1 lands.

**dankrad.eth** 18:03
I think we need to clearly communicate that unless your HSM is powerful enough to run full state transitions, it is not going to protect you from slashing

**dankrad.eth** 18:04
we cannot let the accident that slashing protection was very easy (computationally) in phase 0 lock us into a future where we can't do more complex fraud proofs

**sacha6557** 18:16
> There needs to be some consideration of the balance between network security and validator security: so far it has all been in the favour of the network, and if that continues it will make it hard for people to stake.
<@!144468805697929216> 

Agree. And we must not forget that the two are inextricably linked.

If we make design decisions that make it harder for folks to run their own validators, then this will inevitably have a centralising effect on voting power within the network (even with secret-shared). 

This makes it easier for a majority to be coerced into being dishonest (through the influence of a cartel, or government coercion on exchanges, for example).

**sacha6557** 18:16
> we cannot let the accident that slashing protection was very easy (computationally) in phase 0 lock us into a future where we can't do more complex fraud proofs
<@!555483069038198827> 

If fraud proofs are the motivating factor, then we also have to take into account that raising the barrier to staking will have a centralising effect on voting power, which somewhat paradoxically increases the need for fraud proofs...

This brings me to a paragraph that you wrote in the discussion here: https://github.com/ethereum/eth2.0-specs/issues/1969

> We can potentially get *a bit* more decentralisation (by making secure staking more accessible), by leaving out all these extra fraud proofs. The disadvantage is that we lose a lot of protection from dishonest majorities that we were planning to have with Eth2. I reckon that the latter are more important and that it's ok to have a slightly higher bar for staking.

I see this as the crux of the matter. Why do we assume that making secure staking more accessible has the potential to lead to *a bit* more decentralisation, and not *a lot* more?

If it turns out we can get *a lot* more, then it's not clear that the benefits of complex fraud proofs outweigh the benefits of safe-and-easy staking, Because, in such a world, it's much harder for the majority to be coerced into being dishonest in the first place.

**jgm** 19:06
> I think we need to clearly communicate that unless your HSM is powerful enough to run full state transitions, it is not going to protect you from slashing
<@555483069038198827> It isn't just power, it is connectivity.  The model moves from the signer needing nothing more than a communications channel to a VC to it needing full p2p connectivity, time sync, etc. It is totally different.

**dankrad.eth** 22:40
So I cannot quantify the exact difference this makes in decentralization. I can only say that I have always seen staking as having some minimal technical competence requirement -- that of setting up a Linux box, keeping it up to date, securely generating keys etc. This will essentially stay the same.

**dankrad.eth** 22:42
What I however can emphasize is that it makes a *huge* difference to the actual security. Without these fraud proofs, one random shard assignment that puts in a dishonest majority in a shard and votes for an invalid state transition, can mess up the whole system forever -- it's an unrecoverable fault. It could create a trillion ETH. I think that is simply unacceptable.

**dankrad.eth** 22:44
The second thing is that it means that without those fraud proofs, Ethereum simply cannot secure assets that are far beyond it's own market cap. That is crazy. If the world's financial system will eventually run on Ethereum (not a definite but something I would like to be possible), then it would be insane to have as a first "requirement" for that that the ETH market cap is half of the value of that whole system. Simply not gonna happen.

**dankrad.eth** 22:45
In the end, we are talking about the balance of making things easy for users or making things easy for validators. Because if things are easy for validators (no fraud proofs), they are hard for users: They will suddenly have to check insane amounts of data to be sure that no fraud has happened. I think that's the wrong tradeoff. I think when we encounter this kind of tradeoff, it should always be resolved in favour of users


### 2020-07-18

**sacha6557** 10:54
Thanks for taking the time to offer such a clear response. I understand the utility of fraud proofs better now.
 
> I can only say that I have always seen staking as having some minimal technical competence requirement -- that of setting up a Linux box...

On this, I disagree, I'd love to see a world in which validating doesn't require any technical competence whatsoever. Just an understanding of the risks and responsibilities involved.

> Without these fraud proofs, one random shard assignment that puts in a dishonest majority in a shard and votes for an invalid state transition, can mess up the whole system forever...

Right, but on the other hand, the easier it is to validate, the more signing power is decentralised, and the lower the risk that a random shard assignment puts a dishonest majority in a shard.

As you know, eth2's security model rests on the idea that committees are more or less an accurate statistical representation of the overall validator set. As it stands, the chance of an attacker with 1/3 of the validators gaining control of > 2/3 of a committee in a random shard is vanishingly small (probability less than 2^-40).

However, if signing power is concentrated amongst a few exchanges -- which we seem to be encouraging with SSVs -- I fear this model breaks down, and fraud proofs will most certainly be required to keep that power in check.

Why? In a sense, SSVs add more insurance against the behaviour of centralised actors. And this will lead to more people using centralised actors because the insurance makes it safer... **We may well be helping to create a world in which a cartel of 5 exchanges controls > 2/3 of all validators. Would we be happy with that outcome?**

I guess one thing i'm trying to get at is the following: is there more or less a consensus that fraud proofs will be required, SSVs or not? Or do SSVs help tip the balance in favour of fraud proofs?

**dankrad.eth** 14:42
> 
> On this, I disagree, I'd love to see a world in which validating doesn't require any technical competence whatsoever. Just an understanding of the risks and responsibilities involved.
This may almost be a philosophical question. If you don't have any technical capabilities at all, not even verifying a bit of source code when someone tells you it is dangerous and an attack, are you actually adding anything to the network? You are basically 100% depending on what someone sends you as code and are in a way only their "extended arm" on the network.

> 
> As you know, eth2's security model rests on the idea that committees are more or less an accurate statistical representation of the overall validator set. As it stands, the chance of an attacker with 1/3 of the validators gaining control of > 2/3 of a committee in a random shard is vanishingly small (probability less than 2^-40).
Under the assumption of a non-adaptive adversary. If the adversary can hack some nodes after they are assigned to a shard, it looks very different.

Further, we may want to lower the thresholds in case the network gets bogged down (because otherwise shards can't make any progress when there's some latency or some validators are down).

**dankrad.eth** 14:48
> 
> However, if signing power is concentrated amongst a few exchanges -- which we seem to be encouraging with SSVs -- I fear this model breaks down, and fraud proofs will most certainly be required to keep that power in check.
> 
> Why? In a sense, SSVs add more insurance against the behaviour of centralised actors. And this will lead to more people using centralised actors because the insurance makes it safer... **We may well be helping to create a world in which a cartel of 5 exchanges controls > 2/3 of all validators. Would we be happy with that outcome?**
I would probably be happier in that world, assuming that fraud proofs exist (and thus, the only choice they can make is to keep being honest or being slashed), than in a world where it's more distributed, but if an invalid state transition ever happens, the network has no way to recover from it other than a hard fork.

> 
> I guess one thing i'm trying to get at is the following: is there more or less a consensus that fraud proofs will be required, SSVs or not? Or do SSVs help tip the balance in favour of fraud proofs?
IMO fraud proofs are definitely on the roadmap and always were so.

**sky.cactus** 15:58
> This may almost be a philosophical question. If you don't have any technical capabilities at all, not even verifying a bit of source code when someone tells you it is dangerous and an attack, are you actually adding anything to the network? You are basically 100% depending on what someone sends you as code and are in a way only their "extended arm" on the network.
I would say yes.  IMO, one of the primary purposes of many-validators is to protect against capture and/or censorship which comes with centralization.  The lower the barrier to entry, the more validators there can be and thus the more resistant validators as a whole are to capture, coercion, censorship, etc.


### 2020-07-22

**dankrad.eth** 08:27
Right. Imagine you can build two castles: One is where the walls are twice as high, to stop invaders from taking the castle. The second one has only normal height walls, but an underground system of tunnels where you can retreat if you are invaded, and rebuild a new castle elsewhere. Fraud proofs basically give you the ability to do the second. And we will never be able to build walls high enough to secure, say, 10s of trillions worth of assets

**collin.myersobolnetwork** 08:31
This is one of the best analogies I have heard 🦾🌊🏄‍♂️

**eth2_gitter_bot** 16:27
<Souptacular> Testing Telegram bridge

**hudsonjameson** 16:27
Yay it worked!

**dankrad.eth** 22:00
There's now a telegram bridge for this channel, invite link: https://t.me/joinchat/H5nvw0gh2hbBeGhMZZJGSA


### 2020-07-26

**maraschmiedt6542** 17:25
> However, if signing power is concentrated amongst a few exchanges -- which we seem to be encouraging with SSVs -- I fear this model breaks down, and fraud proofs will most certainly be required to keep that power in check.
> 
> Why? In a sense, SSVs add more insurance against the behaviour of centralised actors. And this will lead to more people using centralised actors because the insurance makes it safer... **We may well be helping to create a world in which a cartel of 5 exchanges controls > 2/3 of all validators. Would we be happy with that outcome?**

There is and will be an addressable market for centralized providers so long as staking requires a minimum amount of technical literacy and providers are able to offer value-added and tangental services with a convenience factor. 

The majority of folks who plan to stake with a provider (1/3 of all respondents we asked in a study) already hold a big chunk of their eth on centralized exchanges - it's a sticky business and market shares are concentrated. 

SSVs will likely have a stronger impact on decentralizing the signing power of the leading 1-2 providers (e.g. through relative inclusion of smaller providers that may be favourable for anti-correlation strategies), compared to the aggregate traction that enhanced insurance via SSVs will have on those 5+ providers IMO.

**maraschmiedt6542** 17:29
> Just to re-shill the work <@!544848504078598144>, and I did on this topic. I think it is useful from the standpoint of formalising exactly what failure modes SSVs can prevent. (Particularly as the problem space is much bigger than "just" custodial staking.) https://notes.ethereum.org/@adiasg/preventing-eth2-validator-failure

On that note, would like to re-highlight this comment by <@!550420431744794624>. Fully agree that it will be critical to surface and communicate the role SSVs may have on failure prevention to a problem space that extends far beyond centralized providers.


### 2020-07-27

**sacha6557** 12:39
> SSVs will likely have a stronger impact on decentralizing the signing power of the leading 1-2 providers (e.g. through relative inclusion of smaller providers that may be favourable for anti-correlation strategies), compared to the aggregate traction that enhanced insurance via SSVs will have on those 5+ providers IMO.

What's your reasoning here?

The anti-correlation incentives already act as a check on a single provider becoming too powerful.

If power does centralise at the start, it's self-correcting over time. Because even if the leading 1-2 providers are careful about both geographical and client software decentralisation, discorrelating themselves from all possible hacks (due to either social engineering, an external actor breaking in, or someone internal going rogue) is almost impossible.

What they're less good at protecting against is a cartel of providers reducing shared risk in precisely the ways SSVs encourage.


### 2020-08-03

**alon.ssv.network** 07:47
Hi everyone, just discovered this group and wanted to share our research into staking pools. 
From a high level it's a protocol that enables participants to join open pools by:
1) secret share validator keys
2) coordinate pools to sign duties
3) new pool formation 
4) rotation of participants between pools to prevent takeover (especially when forming new pools) 

The research repo also includes a preliminary POC for signing and participant rotation.

https://ethresear.ch/t/trustless-staking-pools-with-a-consensus-layer-and-slashed-pool-participant-replacement/7198

https://github.com/bloxapp/eth2-staking-pools-research


### 2020-08-20

**eth2_gitter_bot** 06:05
<DavidShoots> Is there a follow-up meeting on this topic?

**eth2_gitter_bot** 06:06
<maraschmiedt> Hi David, we are planning to schedule the follow up community call next week!

**eth2_gitter_bot** 06:07
<DavidShoots> awesome - was worried i missed something.  to be announced in this channel I hope?

**eth2_gitter_bot** 06:11
<maraschmiedt> 👍👍

**eth2_gitter_bot** 06:11
<DavidShoots> so yeah - look here for details on next sync?

**eth2_gitter_bot** 06:58
<maraschmiedt> We’ll post here and to the folks on the email list. Let me know if anyone else from the BT side wants to join @DavidShoots

**eth2_gitter_bot** 18:37
<DavidShoots> Thanks!  Is nick on the list?


### 2020-08-27

**eth2_gitter_bot** 10:35
<maraschmiedt> Pinged you on DM @DavidShoots


### 2020-09-24

**eth2_gitter_bot** 13:31
<dankrad> First secret shared validator PoC is live!
[attachment: file_8.jpg]

**eth2_gitter_bot** 13:32
<dankrad> https://medalla.beaconcha.in/validator/93bea3dfb67529d94cd45d90ed80d764bb92e4972d7a6dc003b2c0f054e78933c74da43b02a3ce113fdb9044fdf0b207#attestations

**eth2_gitter_bot** 13:34
<dankrad> 4 VCs with a threshold key, coming to consensus on which attestation to sign via Istanbul BFT

**eth2_gitter_bot** 13:35
<DavidShoots> 🎉

**eth2_gitter_bot** 13:35
<OxAshish> 👌😎 (re @dankrad: )

**eth2_gitter_bot** 13:52
<maraschmiedt> 🔥


### 2020-09-26

**.lanski** 03:57
Do they have to all sign? or 3/4 would work?

**alon.ssv.network** 05:01
you can set a threshold

**eth2_gitter_bot** 08:18
<dankrad> 3/4 is enough

**eth2_gitter_bot** 08:18
<dankrad> It's threshold


### 2020-10-02

**maraschmiedt6542** 12:48
Hey everyone! We've got the second SSV community call scheduled for today 14:30pm UTC. Come join us for a demo on the live PoC and development roadmap presented by <@!555483069038198827>  and <@!636950487089938462> !!

**maraschmiedt6542** 12:48
meet.google.com/csc-bgya-byo

**eth2_gitter_bot** 15:05
<dankrad> Thanks everyone for joining the call :) Here is the link to the repo of the PoC if anyone wants to play with it: https://github.com/dankrad/python-ssv


### 2020-10-05

**Deleted User** 07:50
Hey, is there a recording of the call ?

**maraschmiedt6542** 16:44
Hi <@456226577798135808> unfortunately we were unable to record the meeting. 

For everyone who was unable to join or would like a quick recap of our conversation please see below for further details on our updates, progress and next steps:

**1) First SSV PoC Live: **
Thanks to Dankrad's great work the first SSV PoC is now live on Medalla. The PoC leverages a threshold key to allow VCs to come to consensus on attestation signing via Istanbul BFT.

Check out the repo and please test it yourself! https://github.com/dankrad/python-ssv

**2) From PoC to Production**
We are thrilled to announce that the Blox team will be leading the work and project management on the official spec and implementation with a target go-live timeline for Q1/Q2 of next year. 
Please reach out to Alon (@amthatsme) to help out on any particular part of the spec or implementation (DKG, key splitting, sig reconstruction, testing etc.) 
Check out the high-level implementation plan here: https://docs.google.com/presentation/d/1JNRfYSmCzFSZ2f-tAc1m6OgGC8uDkMpB1u-qt0qFcTo/edit#slide=id.g9befc0d429_0_0

We've spoken with many of you already and have been excited about your openness to support funding for this effort. We will be opening a grants round for the SSV effort in the coming weeks and look forward to your support in making eth2 more secure!


### 2020-10-06

**Deleted User** 09:24
thanks for the update ! 🙏


### 2020-12-08

**maraschmiedt6542** 15:04
Hello Everyone, 

We are excited to host the next SSV community call this Friday at 11:30am ET and are excited for you to join us during this discussion.

Now that we have gotten to genesis, the core contributors team is commencing the work on the open-source specification and audited implementation of Secret Shared Validators for Ethereum 2.0 including the implementation of an SSV node, an SSV client (initially based on Prysm with connectivity to Prysm’s BN) and a distributed key generation and sharing toolkit. 

Since Secret Shared Validators on Ethereum 2.0 present a path to improved resiliency and decentralization for at-home validator setups, infrastructure providers and trustless staking pools alike, we will be focusing the upcoming series of community calls to deep-dive on each use case. 

On this week's agenda we will be focusing the discussion on a comparative analysis of SSV-based versus single validator staking pools. 

Unable to join this call? No problem, we will be circulating the takeaways and relevant recordings with you after the call. 

Best wishes,
Mara

**<maraschmiedt>** 19:05
Hi Everyone, accidentally shared the wrong TG link to this group on the email invite. Please use this thread for community comms on the SSV effort.

**<maraschmiedt>** 19:05
@Souptacular if you could share the TG group link here that would be awesome!


### 2020-12-09

**<Souptacular>** 07:40
Hey @maraschmiedt! I have promoted you to admin on this TG group.
Here is the TG invite link to the channel. Please only invite individual users and don't post in large chat groups where spammers can find it more easily. Thanks!
https://t.me/joinchat/HMU2_Ugh2hZPAbKor6erPg

**<maraschmiedt>** 14:29
Thanks Hudson!

**ralexstokes** 17:01
<@!617067920367026177> hi! is the call at 11:30am ET or 11:30pm ET? twitter says something else, want to make sure i have the right time 🙂

**<maraschmiedt>** 23:40
Hi there, it's at 11:30am ET!


### 2020-12-10

**<ralexstokes>** 01:28
Thank you!

**tsudmi** 22:54
Hey, I’ve created a tool for generating shared BLS keys in a trustless manner. It’s more useful for the withdrawal key rather than the validator key as some of the steps should be performed on an air-gapped machine and are interactive. I think it can be modified for running fully automated and could be useful for the SSV. Check it out here: https://github.com/stakewise/bls-horcrux

**<kiriyha1>** 22:54
🔥


### 2020-12-17

**maraschmiedt6542** 18:16
Hi All, 

thanks for those of you who attended our community call last week. 

In the event you were not able to dial in or would like to revisit the discussion on 'SSV-based Staking Pools versus Single-Validator Staking Pools'  please find the link to the slide deck and recording here:

https://docs.google.com/presentation/u/1/d/1t2qkIRaQ76hBXCfTqTlZYV88868YIgiBCpXKHXSTA6c/edit?urp=gmail_link&gxids=7628#slide=id.g9bd7459738_3_0

https://drive.google.com/file/u/1/d/12a3rWtM6KbGIUExJpblTA59HnIXiRVPq/view?usp=sharing

As mentioned in the previous email, the upcoming series of SSV calls including the one from last week will comprise a discussion of the different use cases for the implementation. On the agenda for the next call: How SSV's can Improve Resiliency for Staking Providers and Institutional Infrastructure Setups.

If you have any comments, questions or would like to contribute to the effort please feel free to jump in the Discord.

Best wishes,
Mara


### 2021-01-21

**.lanski** 20:17
Hi guys! I'm trying to catch up on the SSV state of affairs - I understand that Blox will be leading the work and project management on the official spec and implementation with a target go-live timeline for Q1/Q2. Where could I find the official spec and is the current implementation repo public?

**alon.ssv.network** 20:19
Hi! 
We are working on the official spec (could use all the help we can get)
The repo is this one: 

https://github.com/bloxapp/ssv

**.lanski** 20:24
Thanks a lot 🙂


### 2021-02-22

**maraschmiedtcoinbasecloud0533** 20:29
Join us for a Fireside Chat w/ the EF this Wed at 11am ET to learn more about how SSVs can improve your eth2 infrastructure setup including staking provider, at-home validator and pool operator use cases and benefits.

RSVP here: https://docs.google.com/forms/d/e/1FAIpQLSfyCWNQ6wnPmUFRrU6DVnF8jbP-fX-bMDUyxaXYJTxKBTniWw/viewform?usp=sf_link

Or join the livestream: https://youtu.be/MJj10GG5FqU


### 2021-02-24

**collin.myersobolnetwork** 15:29
Hey Everyone - Below is a post Mara and I put together on SSV's. Hope everyone can join the call today!

https://medium.com/coinmonks/eth2-secret-shared-validators-85824df8cbc0?source=rss----721b17443fd5---4


### 2021-03-02

**alon.ssv.network** 08:49
Please join us for the 4th SSV community call this Wedensday 11AM ET.
https://www.youtube.com/watch?v=eFAw8QC1oMg&feature=youtu.be


### 2021-03-03

**lior.ru** 17:36
Well written <@!591364117592539137> & <@!795715315182075904>.
added to the SSV project readme
https://github.com/bloxapp/ssv#research


### 2021-03-04

**proofofjk** 00:50
<@!103118784230866944> Here!

**deni64k** 00:55
Ah ha!

**deni64k** 01:38
Hi there! A few questions:
* Can you share links to those SSVs running on Pyrmont?
* How do SSVs look in Beacon Chain's perspective? Is it all one validator abstracted by one index?
* If a slashing committed by SSV (if preventative measures fail), does it mean the whole group of the SSV gets slashed?

**deni64k** 01:59
Is this an error?
https://github.com/alonmuroch/prysm/blob/88f2b2e25ecaee0df108533134d99dd4c9d2ee8c/slasher/detection/detect.go#L219

**deni64k** 02:35
This call `GetDuties` has to be optimized. Calling `GetDuties` on every "partial" attestation is very slow and won't work in case of many validators.
https://github.com/prysmaticlabs/prysm/compare/develop...alonmuroch:ssv#diff-5674756280c70dbd14773c3f1bfa41f30db23afe568d8f3c1cbc761e04c49ea1R88

**deni64k** 03:02
I see `ssvnode` works only with a single validator. Are there any plans to scale it on, say, 100 validators per process?

**alon.ssv.network** 06:53
on what branch are you on? seems really old

**alon.ssv.network** 06:53
yeah for sure, a single SSV should be able to manage lots of validators

**lior.ru** 08:22
Hi <@!103118784230866944> 
* link to our current test ssv validator:
https://pyrmont.beaconcha.in/validator/b4dbeb61df8d810ff7c3d319716c867ac8d717ac6037413e66f543ec031fd23f10d58cf0f94831ec4963b9dc6d6555ad#attestations
* How do SSVs look in Beacon Chain's perspective? Is it all one validator abstracted by one index? yep thats correct, its transparent to the BC
* If a slashing committed by SSV (if preventative measures fail), does it mean the whole group of the SSV gets slashed? not sure what you mean here,  if one SSV node is "faulty" then the IBFT mechanism either won’t  reach consensus (not submitted  to BC)  or will reach it without it (if there are enough other SSV nodes)

**lior.ru** 08:27
<@!103118784230866944> that is not the SSV repository .
This is the correct one:
https://github.com/bloxapp/ssv


### 2021-04-13

**collin.myersobolnetwork** 09:48
Hey Everyone - Thanks for joining the call yesterday to discuss Testnet Phase 1. As a follow up, below you will find the deck we went through yesterday. 

https://docs.google.com/presentation/d/1zr3u9f9-Ld0obThoFnIxcPcDDPANHCnMuTefQ3VwzPg/edit?usp=sharing


### 2021-04-17

**phil_govegan** 17:06
Hey, I was just trying to set up my ssv node.
I am getting a segfault though:

```
2021/04/17 16:44:08 IP address is not accessibledial tcp XXX.XXX.XXX.XXX:YYYY: i/o timeout

panic: runtime error: invalid memory address or nil pointer dereference
[signal SIGSEGV: segmentation violation code=0x1 addr=0x18 pc=0x123a801]

goroutine 1 [running]:
github.com/bloxapp/ssv/network/p2p.New(0x19a1a80, 0xc000044078, 0xc00059a240, 0xc000d77f40, 0x16a8632, 0x7, 0xc0000489f0, 0x30)
    /go/src/github.com/bloxapp/ssv/network/p2p/p2p.go:169 +0xba1
github.com/bloxapp/ssv/cli.glob..func3(0x2247a80, 0xc000d77ea0, 0x0, 0xa)
    /go/src/github.com/bloxapp/ssv/cli/node.go:133 +0x2cb1
github.com/spf13/cobra.(*Command).execute(0x2247a80, 0xc000d77d60, 0xa, 0xa, 0x2247a80, 0xc000d77d60)
    /go/pkg/mod/github.com/spf13/cobra@v1.1.1/command.go:854 +0x2c2
github.com/spf13/cobra.(*Command).ExecuteC(0x2247540, 0x7, 0xc00099feff, 0xc000013d40)
    /go/pkg/mod/github.com/spf13/cobra@v1.1.1/command.go:958 +0x375
github.com/spf13/cobra.(*Command).Execute(...)
    /go/pkg/mod/github.com/spf13/cobra@v1.1.1/command.go:895
github.com/bloxapp/ssv/cli.Execute(0x16a7951, 0x7, 0x16a6aa2, 0x6)
    /go/src/github.com/bloxapp/ssv/cli/cli.go:26 +0xdb
main.main()
    /go/src/github.com/bloxapp/ssv/cmd/ssvnode/main.go:16 +0x51
make: *** [Makefile:86: start-node] Error 2
```
My address on the custom ports is reachable though, checked it twice. The port mapping to the docker host is also correct.

**phil_govegan** 17:09
<@!636950487089938462> Any idea whats wrong?

**alon.ssv.network** 17:31
what you mean by custom port? did you open the necessary ports on your machine?

**lior.ru** 17:52
<@311126836371259402> this usually means your address is not properly exposed to the network, I'll dm you

**phil_govegan** 19:04
Can't use 12000,13000 so changed tcp and udp port.

**alon.ssv.network** 19:07
We don’t have port customization just yet, can you make it with the existing default ports?

**phil_govegan** 19:11
No, cant use those ports.


### 2021-04-19

**paulhauner** 04:00
I think my node is running:

```
2021/04/19 03:57:47 -------- Peers Check ----- [16Uiu2HAkxEoHB3PC3St2NDmJqFBjToVuAG2kve5u3NUv6D1gtU6F]
2021/04/19 03:57:49 -------- Peers Check ----- [16Uiu2HAkxEoHB3PC3St2NDmJqFBjToVuAG2kve5u3NUv6D1gtU6F 16Uiu2HAmNBWu1d8EcMzPj7kZFW2gywgnSYEUvmxrr6q1YcSTcAWW]
2021/04/19 03:57:51 -------- Peers Check ----- [16Uiu2HAmNBWu1d8EcMzPj7kZFW2gywgnSYEUvmxrr6q1YcSTcAWW 16Uiu2HAkxEoHB3PC3St2NDmJqFBjToVuAG2kve5u3NUv6D1gtU6F]
2021/04/19 03:57:53 -------- Peers Check ----- [16Uiu2HAkxEoHB3PC3St2NDmJqFBjToVuAG2kve5u3NUv6D1gtU6F 16Uiu2HAmNBWu1d8EcMzPj7kZFW2gywgnSYEUvmxrr6q1YcSTcAWW]
2021/04/19 03:57:55 -------- Peers Check ----- [16Uiu2HAmNBWu1d8EcMzPj7kZFW2gywgnSYEUvmxrr6q1YcSTcAWW 16Uiu2HAkxEoHB3PC3St2NDmJqFBjToVuAG2kve5u3NUv6D1gtU6F]
{"level":"DEBUG","time":"2021-04-19T04:00:07.787093Z","caller":"node/node.go:103","message":"skipping slot, lower than genesis","app":"SSV-CLI","node_id":X,"eth2Network":"pyrmont","discovery-type":"discv5","val":"validation","beacon-addr":"eth2-4000-prysm-ext.stage.bloxinfra.com:80","validator":"XXXXX...","genesis_slot":1104000,"slot":1092027}
```

**paulhauner** 04:01
It looks like the first line of my logs contains my private key. Perhaps everyone should be careful about copy/pasting their logs in here.

**paulhauner** 04:17
We wouldn't want anyone sharing validator secrets in here (geddit?)

**lior.ru** 08:00
Good point, opened an issue for it
https://github.com/ethereum/eth2-ssv/issues/30

**lior.ru** 08:05
Guys, we would be happy to hear more feedback from the setup process, here or as github issue

**phil_govegan** 11:31
I opened two issues: 
https://github.com/ethereum/eth2-ssv/issues/31
https://github.com/ethereum/eth2-ssv/issues/32

**alon.ssv.network** 13:59
Thanks!

**okyne** 16:47
Think I'm up and ready
```
{"level":"INFO","time":"2021-04-19T16:43:04.388215Z","caller":"cli/node.go:98","message":"Running node with genesis epoch","app":"SSV-CLI","epoch":34500}
2021/04/19 16:43:04 TEST ip ---172.17.0.2
2021/04/19 16:43:04 ENR: enr:-Jy4QGC6wzCp4y9xpSmqdh9JWcBjdFr8zrBVMnzvZP1VcDlmacs05Bw0pIncfOm5vKrhS24Lw8NZ4sRjvrYkMpxmoKYBh2F0dG5ldHOIAAAAAAAAAACCaWSCdjSCaXCEFENsX4lzZWNwMjU2azGhAgkbkqDB1S3BrIaLhlNrDwBum97GDyXUW4gQPWV6PdZgg3RjcIIyyIN1ZHCCLuA
{"level":"INFO","time":"2021-04-19T16:43:04.421556Z","caller":"node/node.go:142","message":"start listening slot queue","app":"SSV-CLI","node_id":4,"eth2Network":"pyrmont","discovery-type":"discv5","val":"validation","beacon-addr":"eth2-4000-prysm-ext.stage.bloxinfra.com:80","validator":"0x919be6832b27..."}
{"level":"INFO","time":"2021-04-19T16:43:04.776243Z","caller":"node/node.go:91","message":"start streaming duties","app":"SSV-CLI","node_id":4,"eth2Network":"pyrmont","discovery-type":"discv5","val":"validation","beacon-addr":"eth2-4000-prysm-ext.stage.bloxinfra.com:80","validator":"0x919be6832b27..."}
{"level":"DEBUG","time":"2021-04-19T16:43:05.260039Z","caller":"node/node.go:103","message":"skipping slot, lower than genesis","app":"SSV-CLI","node_id":4,"eth2Network":"pyrmont","discovery-type":"discv5","val":"validation","beacon-addr":"eth2-4000-prysm-ext.stage.bloxinfra.com:80","validator":"0x919be6832b27...","genesis_slot":1104000,"slot":1095835}
2021/04/19 16:43:06 -------- Peers Check ----- [16Uiu2HAkxEoHB3PC3St2NDmJqFBjToVuAG2kve5u3NUv6D1gtU6F]
```

**lior.ru** 17:25
Getting excited for tomorrow 😃
We have 8 out of 12 nodes up

**collin.myersobolnetwork** 17:50
I am up and running!

**alon.ssv.network** 18:03
You are the 9th I think.. 3 to go 😉

**collin.myersobolnetwork** 18:10
[attachment: unknown.png]

**collin.myersobolnetwork** 18:39
Genesis Countdown Timer

**collin.myersobolnetwork** 18:39
https://www.timeanddate.com/countdown/launch?iso=20210420T22&p0=31&font=cursive

**chris.eth** 19:24
```2021-04-19T19:23:15.828772Z    INFO    cli/node.go:115    Running node with ports    {"app": "Starts an instance of SSV node", "tcp": 13000, "udp": 12000}
2021-04-19T19:23:15.828948Z    INFO    cli/node.go:116    Running node with genesis epoch    {"app": "Starts an instance of SSV node", "epoch": 34500}
2021-04-19T19:23:15.858975Z    INFO    p2p/p2p.go:104    New peer created    {"app": "Starts an instance of SSV node", "node_id": 4, "id": "16Uiu2HAmGcpJ2VDAaGTmpFrhhH6rAwMHphWdx7vwqP5DGhDo66Bt", "Topic": "b3119aa267189ba9069cbb93900b70f0b837ed944334f92122d95b72eb1791ccd890c9396aea890f29b9e97b5ff7b13f"}
2021-04-19T19:23:15.861071Z    INFO    p2p/discovery.go:222    ENR    {"app": "Starts an instance of SSV node", "node_id": 4, "id": "16Uiu2HAmGcpJ2VDAaGTmpFrhhH6rAwMHphWdx7vwqP5DGhDo66Bt", "Topic": "b3119aa267189ba9069cbb93900b70f0b837ed944334f92122d95b72eb1791ccd890c9396aea890f29b9e97b5ff7b13f", "enr": "enr:-Jy4QISQh5sKW___dXIPgad9vyJrvCm4FNS_e5bnc1GrRYinPU70q5C9qs3cUFar2a95yxyZQryA2FHrJlO2VAc8_2EBh2F0dG5ldHOIAAAAAAAAAACCaWSCdjSCaXCEMw9kKYlzZWNwMjU2azGhAzrgNyZ7rE2sHg58HpbXAmrQWAXVKNKzc3k96U2UWkbTg3RjcIIyyIN1ZHCCLuA"}
2021-04-19T19:23:15.863229Z    INFO    node/node.go:142    start listening slot queue    {"app": "Starts an instance of SSV node", "node_id": 4}
2021-04-19T19:23:16.185822Z    INFO    node/node.go:91    start streaming duties    {"app": "Starts an instance of SSV node", "node_id": 4}
2021-04-19T19:24:15.863207Z    INFO    p2p/p2p.go:192    Current peers status    {"app": "Starts an instance of SSV node", "node_id": 4, "id": "16Uiu2HAmGcpJ2VDAaGTmpFrhhH6rAwMHphWdx7vwqP5DGhDo66Bt", "Topic": "b3119aa267189ba9069cbb93900b70f0b837ed944334f92122d95b72eb1791ccd890c9396aea890f29b9e97b5ff7b13f", "peers": ["16Uiu2HAmSHgTd3NGx9h4xW7DsBCBZPjKk6qP23V5AYbNbpK4pbxy","16Uiu2HAkzTHjgsTaYHyf3c28SauMA9Spe2Ph543BmFLwiSqDNqyJ"]}```

**chris.eth** 19:24
👍

**bridge-bot** 19:25
<dankrad> Hey guys, am I up?

**lior.ru** 19:51
11 nodes are online, just one more

**bridge-bot** 19:56
<dankrad> 2021-04-19T19:56:06.645041Z  INFO  p2p/p2p.go:192  Current peers status  {"app": "Starts an instance of SSV node", "node_id": 2, "id": "16Uiu2HAmB5wDf5AjpZMTpKfCdKv7Lbi4XQocJNRw14YfiX7YBRHx", "Topic": "aa96176258df64d1a83c9a1669b3f119065df40f7b7b6f1e22b3e3b1ddec7dc890698b11d0f5a293494d8813c6aa149c", "peers": ["16Uiu2HAmBBWgGoyozMij1AmCE6JuMfJNx5VoEBt6jKwDw1yicDk4","16Uiu2HAm8UL2HwUc6U2pR1BBaSneGUHxurSmd3JQHpLASMD3bmWZ"]}

**bridge-bot** 19:56
<dankrad> I assume that means my node is running and seeing 2 peers?

**bridge-bot** 19:57
<dankrad> so one missing in my SSV?

**lior.ru** 20:04
<@826829234685214772> yes, that's correct

**superphiz** 20:22
[attachment: Screenshot_from_2021-04-19_15-22-45.png]

**superphiz** 20:23
I think I'm good, just confirming.

**phil_govegan** 20:29
looks good

**phil_govegan** 20:36
btw, would be nice if the logs would show the peering status regularly and not just when initially connecting.

**alon.ssv.network** 20:41
Yep, could you open an issue for that?

**alon.ssv.network** 20:44
I think you were the last node (to complete the original 12) to go online! Congrats everyone

**alon.ssv.network** 20:44
Now we wait

**superphiz** 20:46
Mine has been up for about two days, I'm not sure I was the one you were waiting on (?)

**alon.ssv.network** 20:46
Ahh ok so we still missing 1

**phil_govegan** 20:51
node 3, I am connected to 3 peers. So node 3 should be fine.


### 2021-04-20

**niv.mubloxstaking.com** 06:33
Looks like all 12 nodes are up and connected 💪

**bridge-bot** 11:34
<dankrad> Yay!

**bridge-bot** 19:56
<dankrad> will we have a zoom call for the genesis?

**bridge-bot** 19:56
<dankrad> and have we got a nice dashboard somewhere?

**lior.ru** 19:58
mmm zoom was not planned as I know, but i think its a good idea

**lior.ru** 19:58
no dashboard yet

**bridge-bot** 19:59
<dankrad> https://ethereumfoundation.zoom.us/j/94107052718?pwd=bkZlVWtKRHNWWVpDMUNUWmI5SVM3Zz09

**niv.mubloxstaking.com** 20:00
Hey guys, attached links to all 3 validators - 
https://pyrmont.beaconcha.in/validator/b3119aa267189ba9069cbb93900b70f0b837ed944334f92122d95b72eb1791ccd890c9396aea890f29b9e97b5ff7b13f#attestations
https://pyrmont.beaconcha.in/validator/919be6832b27567a7ee2792417dfe27f9c2263a763ca600ab395f74e05187435b16418d825da490fed83115e19365e50#attestations
https://pyrmont.beaconcha.in/validator/aa96176258df64d1a83c9a1669b3f119065df40f7b7b6f1e22b3e3b1ddec7dc890698b11d0f5a293494d8813c6aa149c#attestations

**lior.ru** 20:03
first ssv attestation

**phil_govegan** 20:04
```
goroutine 1109882 [running]:
github.com/herumi/bls-eth-go-binary/bls.(*PublicKey).Deserialize.func1(0x400006a120, 0x40006adc90, 0x400198e508)
        /home/pi/go/pkg/mod/github.com/herumi/bls-eth-go-binary@v0.0.0-20210102080045-a126987eca2b/bls/bls.go:396 +0xb0
github.com/herumi/bls-eth-go-binary/bls.(*PublicKey).Deserialize(0x400006a120, 0x2316428, 0x0, 0x0, 0x40002f6001, 0x8)
        /home/pi/go/pkg/mod/github.com/herumi/bls-eth-go-binary@v0.0.0-20210102080045-a126987eca2b/bls/bls.go:396 +0x30
github.com/bloxapp/ssv/ibft/proto.(*InstanceParams).PubKeysByID(0x40011eeb10, 0x4001268ee0, 0x1, 0x4, 0x1, 0x40011dda40, 0x40006add78, 0xe48efc, 0x1253c20)
        /home/pi/ssv/eth2-ssv/ibft/proto/params.go:47 +0xf0
github.com/bloxapp/ssv/ibft/pipeline/auth.AuthorizeMsg.func1(0x40010d2120, 0x0, 0x0)
        /home/pi/ssv/eth2-ssv/ibft/pipeline/auth/msg_auth.go:12 +0x44
github.com/bloxapp/ssv/ibft/pipeline.(*pipelineFunc).Run(0x400198e4f8, 0x40010d2120, 0x0, 0x0)
        /home/pi/ssv/eth2-ssv/ibft/pipeline/pipeline.go:53 +0x34
github.com/bloxapp/ssv/ibft/pipeline.(*pipelinesCombination).Run(0x400058d240, 0x40010d2120, 0x400058d240, 0x40005523f0)
        /home/pi/ssv/eth2-ssv/ibft/pipeline/pipeline.go:32 +0x70
github.com/bloxapp/ssv/ibft.(*Instance).ProcessMessage(0x40015dd380, 0xd17b00, 0x0, 0x0)
        /home/pi/ssv/eth2-ssv/ibft/pipeline.go:28 +0x1b8
github.com/bloxapp/ssv/ibft.(*Instance).StartMessagePipeline(0x40015dd380)
        /home/pi/ssv/eth2-ssv/ibft/instance.go:186 +0x30
created by github.com/bloxapp/ssv/ibft.(*ibftImpl).StartInstance
        /home/pi/ssv/eth2-ssv/ibft/ibft.go:110 +0x21c
ssvnode.service: Main process exited, code=exited, status=2/INVALIDARGUMENT
ssvnode.service: Failed with result 'exit-code'.
```

**phil_govegan** 20:06
before that there was this DEBUG msg
```
2021-04-20T20:01:48.138489Z     DEBUG   p2p/p2p.go:280  Got message from peer   {"app": "Starts an instance of SSV node", "node_id": 3, "id": "16Uiu2HAmNwnTFm2gT2JhwrNwM2eReKNhXAwn269e19bV3igC5g6i", "Topic": "b3119aa267189ba9069cbb93900b70f0b837ed944334f92122d95b72eb1791ccd890c9396aea890f29b9e97b5ff7b13f", "sender peerId": "16Uiu2HAmGcpJ2VDAaGTmpFrhhH6rAwMHphWdx7vwqP5DGhDo66Bt", "msg": "message:<type:Prepare round:1 lambda:\"1104008_ATTESTER\" previous_lambda:\"\\000\\000\\000\\000\\000\\000\\000\\000\" value:\"{\\\"Attestation\\\":{\\\"data\\\":{\\\"slot\\\":1104008,\\\"committee_index\\\":6,\\\"beacon_block_root\\\":\\\"Y+6pwuHpPZ8T2DDA8PSEc219zas2JzhYNOQLDFm9pPA=\\\",\\\"source\\\":{\\\"epoch\\\":34499,\\\"root\\\":\\\"nbbjEnry1ex7qNADxdGMI5o4BrdmysY0Ye52C8Z11lg=\\\"},\\\"target\\\":{\\\"epoch\\\":34500,\\\"root\\\":\\\"UduGkjDvYh9xVfRW0m6CQPC6UKdfevfYem7DAVF2TtU=\\\"}}}}\" > signature:\"\\210\\323\\227j-\\315\\326K\\353J,Zu\\351\\t$\\320\\212\\3608/\\200}\\355\\232*\\234l\\347\\221\\263\\240\\316\\215\\006B\\225\\367\\206\\216k\\216\\217\\246\\215\\303\\274\\016\\031\\010\\241\\303\\206\\220?\\327\\027(\\315\\253\\361bc\\204Uk\\\"':\\3322\\272i'\\026}4\\246\\201x\\026>\\335sq\\264\\223_Z&2D\\374_\\337\\262\" signer_ids:1 "}
```

**okyne** 20:06
Looks good on my end
```
{"level":"INFO","time":"2021-04-20T20:02:49.016843Z","caller":"node/signature.go:115","message":"submitting attestation","app":"SSV-CLI","node_id":4,"eth2Network":"pyrmont","discovery-type":"discv5","val":"validation","beacon-addr":"eth2-4000-prysm-ext.stage.bloxinfra.com:80","validator":"0x919be6832b27...","start_time":"2021-04-20T20:02:43.000000Z","committee_index":9,"slot":1104013,"role":"ATTESTER"}
2021/04/20 20:02:49 aggregation_bits:"\000\000\000\000\000\000\010\000\000\000\000\000\000\000\000\000\002" data:<slot:1104013 committee_index:9 beacon_block_root:"|\316o2\260\217%\324\203\302\"\366kU\232rcJ\206\264\376]\340\372\275b\276\026\212E\205B" source:<epoch:34499 root:"\235\266\343\022z\362\325\354{\250\320\003\305\321\214#\2328\006\267f\312\3064a\356v\013\306u\326X" > target:<epoch:34500 root:"Q\333\206\2220\357b\037qU\364V\322n\202@\360\272P\247_z\367\330zn\303\001QvN\325" > > signature:"\217\365\354\206?f\307\201F0\331Y\207\256\r\305\223S\366\332\247|>p!\014\357\277l\nqQ\030\231\264\001\317\037)\334\277XOF\224\243G\367\024g\360\322\301\250\311\363<Y\"\231\3002\332\357\377\253V\200n\311\021\370\364xJ\346\326\216\335`\000\262\004@\363#\234\367\232\227\274>\037\277\035U" , 100158
{"level":"INFO","time":"2021-04-20T20:02:49.458901Z","caller":"node/duty_execution.go:125","message":"Successfully submitted role!","app":"SSV-CLI","node_id":4,"eth2Network":"pyrmont","discovery-type":"discv5","val":"validation","beacon-addr":"eth2-4000-prysm-ext.stage.bloxinfra.com:80","validator":"0x919be6832b27...","start_time":"2021-04-20T20:02:43.000000Z","committee_index":9,"slot":1104013,"role":"ATTESTER"}
```

**superphiz** 20:07
Looking good for me as well:
{"level":"INFO","time":"2021-04-20T20:06:36.787116Z","caller":"node/signature.go:115","message":"submitting attestation","app":"SSV-CLI","node_id":1,"eth2Network":"pyrmont","discovery-type":"discv5","val":"validation","beacon-addr":"eth2-4000-prysm-ext.stage.bloxinfra.com:80","validator":"0xaa96176258df...","start_time":"2021-04-20T20:06:31.000000Z","committee_index":14,"slot":1104032,"role":"ATTESTER"}
2021/04/20 20:06:36 aggregation_bits:"\000\000\000\000\000\000\000\000\000 \000\000\000\000\000\000\002" data:<slot:1104032 committee_index:14 beacon_block_root:"\222WC4\010\3519T\215'\331\247\205\003\261~|\255\367J\272\346\"\010'\030V\266\207\201\207$" source:<epoch:34500 root:"Q\333\206\2220\357b\037qU\364V\322n\202@\360\272P\247_z\367\330zn\303\001QvN\325" > target:<epoch:34501 root:"\222WC4\010\3519T\215'\331\247\205\003\261~|\255\367J\272\346\"\010'\030V\266\207\201\207$" > > signature:"\225:>\221\2522\032}\323'`\356\236\353\353W\370\024\026y\031)\222\0045\227CP\241-\266\352~H$\316\205Ypb\2754\250\377 \276e1\010\201\2448b\211z*\\t\340U\204\000\242\356V\201\266g\351wG;;\374\377\021\240yzhd(\310\226V-\216\026\365\021\006\271\256\021\265\343" , 100159
{"level":"INFO","time":"2021-04-20T20:06:37.091110Z","caller":"node/duty_execution.go:125","message":"Successfully submitted role!","app":"SSV-CLI","node_id":1,"eth2Network":"pyrmont","discovery-type":"discv5","val":"validation","beacon-addr":"eth2-4000-prysm-ext.stage.bloxinfra.com:80","validator":"0xaa96176258df...","start_time":"2021-04-20T20:06:31.000000Z","committee_index":14,"slot":1104032,"role":"ATTESTER"}

**collin.myersobolnetwork** 20:09
All things look good on my side as well!!

**collin.myersobolnetwork** 20:10
2021/04/20 20:02:49 --------- TEST GOT MSG ------
{"level":"INFO","time":"2021-04-20T20:02:49.105779Z","caller":"node/duty_execution.go:125","message":"Successfully submitted role!","app":"SSV-CLI
","node_id":3,"eth2Network":"pyrmont","discovery-type":"discv5","val":"validation","beacon-addr":"eth2-4000-prysm-ext.stage.bloxinfra.com:80","val
idator":"0x919be6832b27...","start_time":"2021-04-20T20:02:43.000000Z","committee_index":9,"slot":1104013,"role":"ATTESTER"}
{"level":"INFO","time":"2021-04-20T20:06:31.782192Z","caller":"node/node.go:107","message":"scheduling duty processing start for slot","app":"SSV-
CLI","node_id":3,"eth2Network":"pyrmont","discovery-type":"discv5","val":"validation","beacon-addr":"eth2-4000-prysm-ext.stage.bloxinfra.com:80","
validator":"0x919be6832b27...","start_time":"2021-04-20T20:10:55.000000Z","committee_index":17,"slot":1104054}
^[^C

**tsudmi** 20:11
looks good on my side as well 💪 
```
{"level":"INFO","time":"2021-04-20T20:11:01.203749Z","caller":"node/duty_execution.go:125","message":"Successfully submitted role!","app":"SSV-CLI","node_id":1,"eth2Network":"pyrmont","discovery-type":"discv5","val":"validation","beacon-addr":"eth2-4000-prysm-ext.stage.bloxinfra.com:80","validator":"0x919be6832b27...","start_time":"2021-04-20T20:10:55.000000Z","committee_index":17,"slot":1104054,"role":"ATTESTER"}
```

**paulhauner** 20:11
Also looks good here:

```
{"level":"INFO","time":"2021-04-20T20:11:00.985400Z","caller":"node/signature.go:110","message":"signatures successfully reconstructed","app":"SSV-CLI","node_id":2,"eth2Network":"pyrmont","discovery-type":"discv5","val":"validation","beacon-addr":"eth2-4000-prysm-ext.stage.bloxinfra.com:80","validator":"0x919be6832b27...","start_time":"2021-04-20T20:10:55.000000Z","committee_index":17,"slot":1104054,"role":"ATTESTER","signature":"gptO92m6bXqv7bLdCl9DXY3YUK9B/QaHMK4b+PxFdfwTvtg4SgxZfhcbGgcSeDXcGb0EBFwOakDskd//tuj4uIJReKww7/ePg66CWQVfGKajaCe29TVlmlcOBg/A8/qv"}
```

**chris.eth** 20:14
Everything looks good on my side. Node 4 of b3119aa267189ba9069cbb93900b70f0b837ed944334f92122d95b72eb1791ccd890c9396aea890f29b9e97b5ff7b13f.

**chris.eth** 20:15
```2021-04-20T20:09:00.861280Z    INFO    node/signature.go:110    signatures successfully reconstructed    {"app": "Starts an instance of SSV node", "node_id": 4, "start_time": "2021-04-20T20:08:55.000000Z", "committee_index": 0, "slot": 1104044, "role": "ATTESTER", "signature": "sFgBG2fIDaNbw2Xi6sd6m75t5AeOKez34N18N6Zl/frdwFbkdGHzy3thaJQHDD+GAqu0WtdEiYKUwE2tQ2UhLhp6gZWtSidoqsuY5XtYlWAPoBtJJWsH66a2OiPGA7+q"}
2021-04-20T20:09:00.861411Z    INFO    node/signature.go:115    submitting attestation    {"app": "Starts an instance of SSV node", "node_id": 4, "start_time": "2021-04-20T20:08:55.000000Z", "committee_index": 0, "slot": 1104044, "role": "ATTESTER"}
2021/04/20 20:09:00 aggregation_bits:"\000\000\000\000\000\000\000\000\000\000\000\020\000\000\000\000\002" data:<slot:1104044 beacon_block_root:"15mM\204\354\220\013\277\264x?\324\352\271y\350\332\334\037\303\313*\363O_\335\212*\021\322\320" source:<epoch:34500 root:"Q\333\206\2220\357b\037qU\364V\322n\202@\360\272P\247_z\367\330zn\303\001QvN\325" > target:<epoch:34501 root:"\222WC4\010\3519T\215'\331\247\205\003\261~|\255\367J\272\346\"\010'\030V\266\207\201\207$" > > signature:"\260X\001\033g\310\r\243[\303e\342\352\307z\233\276m\344\007\216)\354\367\340\335|7\246e\375\372\335\300V\344ta\363\313{ah\224\007\014?\206\002\253\264Z\327D\211\202\224\300M\255Ce!.\032z\201\225\255J'h\252\313\230\345{X\225`\017\240\033I%k\007\353\246\266:#\306\003\277\252" , 100157
2021-04-20T20:09:01.376097Z    INFO    node/duty_execution.go:125    Successfully submitted role!    {"app": "Starts an instance of SSV node", "node_id": 4, "start_time": "2021-04-20T20:08:55.000000Z", "committee_index": 0, "slot": 1104044, "role": "ATTESTER"}```

**bridge-bot** 20:15
<dankrad> 2021-04-20T20:14:36.515787Z  ERROR  node/duty_execution.go:63  received invalid signature  {"app": "Starts an instance of SSV node", "node_id": 2, "start_time": "2021-04-20T20:14:31.000000Z", "committee_index": 0, "slot": 1104072, "role": "ATTESTER", "error": "could not verify signature from iBFT member 3", "errorVerbose": "could not verify signature from iBFT member 3\ngithub.com/bloxapp/ssv/node.(*ssvNode).verifyPartialSignature\n\t/go/src/github.com/bloxapp/ssv/node/signature.go:35\ngithub.com/bloxapp/ssv/node.(*ssvNode).waitForSignatureCollection\n\t/go/src/github.com/bloxapp/ssv/node/duty_execution.go:62\ngithub.com/bloxapp/ssv/node.(*ssvNode).postConsensusDutyExecution\n\t/go/src/github.com/bloxapp/ssv/node/duty_execution.go:111\ngithub.com/bloxapp/ssv/node.(*ssvNode).executeDuty.func1\n\t/go/src/github.com/bloxapp/ssv/node/duty_execution.go:230\nruntime.goexit\n\t/usr/local/go/src/runtime/asm_amd64.s:1374"}

**chris.eth** 20:17
[attachment: logs_from_round_1]

**bridge-bot** 20:17
<dankrad> 2021-04-20T20:14:31.052212Z  ERROR  node/duty_execution.go:222  could not come to consensus  {"app": "Starts an instance of SSV node", "node_id": 2, "start_time": "2021-04-20T20:14:31.000000Z", "committee_index": 0, "slot": 1104072, "error": "unknown role: AGGREGATOR", "errorVerbose": "unknown role: AGGREGATOR\ngithub.com/bloxapp/ssv/node.(*ssvNode).comeToConsensusOnInputValue\n\t/go/src/github.com/bloxapp/ssv/node/duty_execution.go:176\ngithub.com/bloxapp/ssv/node.(*ssvNode).executeDuty.func1\n\t/go/src/github.com/bloxapp/ssv/node/duty_execution.go:220\nruntime.goexit\n\t/usr/local/go/src/runtime/asm_amd64.s:1374"}

**alon.ssv.network** 20:50
Looking good everyone:)
We are really excited about the launch!
We are currently monitoring it for att. rate.
Feel free to open issues on GitHub if you see a weird log or something which doesn’t work

**adiasg** 20:51
This is very exciting! Thanks for your efforts <@!636950487089938462> & team! 😃

**adiasg** 20:53
It's amazing -- no other blockchain platform is even thinking about anything like this. And we already have a working prototype! 😁

**djrtwo** 20:55
🚀🎉🚀🎉🚀

**phil_govegan** 20:55
[attachment: 20210420_225340.jpg]

**phil_govegan** 20:56
My rpi ssv node is running like a charm 🙂

**alon.ssv.network** 20:57
I’d say more than a prototype at this point, we got an alpha ;)
From here to a public testnet shouldn’t take too much time

**alon.ssv.network** 20:57
Oh nice! We should get an SSV sticker haha

**alon.ssv.network** 21:15
<@361447803194441738> <@584920944762552346> <@311126836371259402> <@161241965181140994> <@543760088993890334> <@701487973530599524> awesome to see everything is up and running!
If you see any issue please don’t hesitate to open an issue on GitHub:)


### 2021-04-21

**chris.eth** 17:01
Occasionally seeing:
```2021-04-21T16:59:12.705773Z    ERROR    node/duty_execution.go:63    received invalid signature    {"app": "Starts an instance of SSV node", "node_id": 4, "start_time": "2021-04-21T16:59:07.000000Z", "committee_index": 12, "slot": 1110295, "role": "ATTESTER", "error": "could not verify signature from iBFT member 2", "errorVerbose": "could not verify signature from iBFT member 2\ngithub.com/bloxapp/ssv/node.(*ssvNode).verifyPartialSignature\n\t/go/src/github.com/bloxapp/ssv/node/signature.go:35\ngithub.com/bloxapp/ssv/node.(*ssvNode).waitForSignatureCollection\n\t/go/src/github.com/bloxapp/ssv/node/duty_execution.go:62\ngithub.com/bloxapp/ssv/node.(*ssvNode).postConsensusDutyExecution\n\t/go/src/github.com/bloxapp/ssv/node/duty_execution.go:111\ngithub.com/bloxapp/ssv/node.(*ssvNode).executeDuty.func1\n\t/go/src/github.com/bloxapp/ssv/node/duty_execution.go:230\nruntime.goexit\n\t/usr/local/go/src/runtime/asm_amd64.s:1374"}```

**chris.eth** 17:01
Always from iBFT member 2. I'm node 4 in b3119aa267189ba9069cbb93900b70f0b837ed944334f92122d95b72eb1791ccd890c9396aea890f29b9e97b5ff7b13f.


### 2021-04-22

**collin.myersobolnetwork** 08:56
Status report on Validator x919

Randomly will have a very large inclusion distance (12 - 30). No patterns found in how often this happens


{"level":"INFO","time":"2021-04-22T08:49:48.712909Z","caller":"node/duty_execution.go:109","message":"broadcasted partial signature post consensus
","app":"SSV-CLI","node_id":3,"eth2Network":"pyrmont","discovery-type":"discv5","val":"validation","beacon-addr":"eth2-4000-prysm-ext.stage.bloxin
fra.com:80","validator":"0x919be6832b27...","start_time":"2021-04-22T08:49:43.000000Z","committee_index":11,"slot":1115048,"role":"ATTESTER"}
2021/04/22 08:49:48 --------- TEST GOT MSG ------
{"level":"ERROR","time":"2021-04-22T08:49:48.719409Z","caller":"node/duty_execution.go:63","message":"received invalid signature","app":"SSV-CLI",
"node_id":3,"eth2Network":"pyrmont","discovery-type":"discv5","val":"validation","beacon-addr":"eth2-4000-prysm-ext.stage.bloxinfra.com:80","valid
ator":"0x919be6832b27...","start_time":"2021-04-22T08:49:43.000000Z","committee_index":11,"slot":1115048,"role":"ATTESTER","error":"could not veri
fy signature from iBFT member 2","errorVerbose":"could not verify signature from iBFT member 2\ngithub.com/bloxapp/ssv/node.(*ssvNode).verifyParti
alSignature\n\t/go/src/github.com/bloxapp/ssv/node/signature.go:35\ngithub.com/bloxapp/ssv/node.(*ssvNode).waitForSignatureCollection\n\t/go/src/g
ithub.com/bloxapp/ssv/node/duty_execution.go:62\ngithub.com/bloxapp/ssv/node.(*ssvNode).postConsensusDutyExecution\n\t/go/src/github.com/bloxapp/s
sv/node/duty_execution.go:111\ngithub.com/bloxapp/ssv/node.(*ssvNode).executeDuty.func1\n\t/go/src/github.com/bloxapp/ssv/node/duty_execution.go:2
30\nruntime.goexit\n\t/usr/local/go/src/runtime/asm_amd64.s:1374"}

**collin.myersobolnetwork** 08:57
Also the signature of node 2 for x919 can now not be verified

**alon.ssv.network** 13:46
<@!591364117592539137> <@!161241965181140994> We got an open issue for that. We are pushing some more logs to get a better view of the issue. Will let you guys know, it will require updating your node version.

https://github.com/ethereum/eth2-ssv/issues/40

**chris.eth** 13:47
Sounds good! Shout if any more logs/debugging would be helpful.


### 2021-04-24

**alon.ssv.network** 07:02
<@!161241965181140994> <@!591364117592539137> PR for the fix
https://github.com/ethereum/eth2-ssv/pull/48

**bridge-bot** 11:13
<undefinedza> Nice one! Ready to deploy when its merged.


### 2021-04-26

**alon.ssv.network** 09:21
<@!161241965181140994> <@!311126836371259402> <@!584920944762552346> we've released a fix for the invalid signature, feel free to upgrade.

**chris.eth** 12:23
Rolled out! Thanks!


### 2021-04-27

**alon.ssv.network** 18:13
This could be very interesting for SSV.

https://ethresear.ch/t/adding-pos-validator-key-changes/9264/2


### 2021-05-05

**phil_govegan** 02:19
what are the next steps? 
If the 'happy world' test part has ended please give me green light to mess up with the setups (:

**alon.ssv.network** 05:14
Definitely you can mess up as much as you want 😉 phase 1 testing is over.

We will release a summary for phase 1 this week. 
Next step is phase 2 which is a public testnet where anyone can join as an operator and anyone can run their own validator on the network by selecting operators from the network.
We aim for June! 
Very ambitious but we want to move fast before the merge happens

**potuz** 13:03
where/when can I start reading about joining this testnet as an operator?

**alon.ssv.network** 14:30
In phase 2 testnet you mean?

**potuz** 14:34
Yes

**alon.ssv.network** 14:38
You can run a local SSV network today, or if there are 2-3 other members here who wants to join we can have a 4 node network running a Pyrmont validator setup pretty quick.

For phase 2 we aim it for June

**potuz** 14:39
thanks, but before joining any network, any document I should be reading? more than the specifications for SSV I mean the actual implementation

**alon.ssv.network** 15:20
I've just made a quick getting started doc, let me know if it's missing anything.
https://github.com/ethereum/eth2-ssv/blob/stage/internals/documentation/operator_getting_started.md

**potuz** 17:49
Thank you! I'll give a spin tomorrow and bug you if something goes wrong.


### 2021-05-06

**alon.ssv.network** 14:07
After months of hard work we are thrilled to share the results for phase 1 SSV testnet!
Thank you <@!555483069038198827> <@!544848504078598144> <@!550420431744794624> <@!591364117592539137> <@!617067920367026177> <@!399309815517544451> <@!361447803194441738> <@!311126836371259402> <@!161241965181140994> <@!584920944762552346> <@!135786298844774400> <@!695568381591683162> and everyone else for participating!

https://medium.com/bloxstaking/secret-shared-validator-ssv-phase-1-testing-summary-5e3f5ab06083


### 2021-06-01

**drdoggyballs** 01:50
Some really cool ideas being explored ...

**drdoggyballs** 01:50
https://youtu.be/_mH50vGlQeY


### 2021-08-13

**nexosynths** 12:24
I’m new to ssv and am wondering if it would be possible/feasible to run an operator on an AWS server?

**okyne** 12:40
Yes that shouldn't be a problem <@!839608868891525120>

**alon.ssv.network** 12:45
Give it a spin

https://docs.ssv.network/operators/installation-operator-1


### 2021-08-15

**nexosynths** 04:12
Thanks! Do you know if the basic AWS package would cover the bandwidth necessary to be an operator?

**nexosynths** 04:26
And this is still testnet, correct?


### 2021-08-16

**alon.ssv.network** 05:01
We have an aws specific guideline to use

**alon.ssv.network** 05:01
https://github.com/bloxapp/ssv/blob/main/docs/OPERATOR_GETTING_STARTED.md

**alon.ssv.network** 05:01
Yes, on the prater testnet

**nexosynths** 06:23
Thank you! I looked through the guide earlier today. Appreciate it! I will try giving it a go on the testnet.


### 2021-12-15

**.vbuterin** 21:12
Should we rename this channel #distributed-validators btw?

**.vbuterin** 21:12
Seems like that's the new name

**bridge-bot** 21:17
<maraschmiedt> Yes sir - believe @Souptacular is the channel admin


### 2021-12-16

**battenfield** 18:37
+1 on renaming to #distributed-validators

**collin.myersobolnetwork** 18:37
Supportive! I thought danny had permissions - maybe hudson?


### 2021-12-27

**fod8970** 16:21
<@!273808422753796097> 
I saw DV at the top of your recent roadmap, but I rarely hear about it outside of the DV communities. Can you please articulate the value you see in this advancement and maybe describe your vision for it?

Beyond the vanilla implementation of the SSV approach, the DV projects seem fairly open-ended in regards to their supporting features and priorities. The community has the power to influence them in a positive direction, but unfortunately, most people seem to be missing the complete picture.


### 2022-01-10

**.vbuterin** 09:31
I think we just want to get onto a point where it's practical for

(i) a single user to run a DV between eg. their home and two servers
(ii) a group of friends to come together and make a pool using DV

And there's really easy tools for users to do things like this


### 2022-01-21

**okyne** 14:17
> Can you please articulate the value you see in this advancement and maybe describe your vision for it?

I may not be <@!273808422753796097> but I have finally posted an article I have been working on about the value DVs can bring and my outlook for how they can lower the risks and costs of validating Ethereum and adding decentralisation in depth to the protocol into the future. Thoughts and feedback welcome. 🙂 

https://blog.obol.tech/tackling-the-staking-problem/

**fod8970** 16:21
Thanks for the post and for working on this problem! I'm very excited to see progress in this space.

I'm curious though. Can you help me understand the differences between Obol and ssv.network? You seem to be using the same underlying technology (the SSV approach), but is there something that Obol will be adding that will set them apart and create additional value? Or are these just two competing projects trying to do the exact same thing in parallel?

After doing a deep dive, I found that it seems like the near-term objectives are clear and that different implementations will probably just converge to a single point -- minimizing risk, cost; maximizing decentralization, robustness, performance; creating interfaces for a next-gen pool, DIY stakers, and existing staking providers. This is in contrast to the landscape of L2s that use various technologies with their own advantages and disadvantages. With DVs, the SSV approach seems to be all there is and all there will be, at least for a while. Therefore, I don’t quite see the value in multiple implementations as they have been described so far, other than to raise the probability that one will succeed and gain traction. Am I missing something?

**okyne** 22:09
Thanks for the kind words and support 🙂 We will be outlining our architecture in more detail shortly, but I would push back on your framing that there is only one solution in this problem space, and as you have outlined yourself, there are huge numbers of ways to apply this technology and niches to focus on and specialise in.

I believe there could be as many ways to implement and adopt DVT as there are rollup approaches. You could also view rollups as just "competing projects trying to do the exact same thing in parallel". 

> With DVs, the SSV approach seems to be all there is and all there will be, at least for a while.

I don't agree here. The only thing I will say on this is that to my knowledge SSV is based upon Prysm and is a full validator client that pulls its private keys from smart contracts on chain. Charon (our unreleased client) sits as a middleware between a validator client and a beacon node, and doesn't hold the private key shares at all. 

Regardless, I am a builder at heart, and I support and respect those who build and ship. I don't think it is worthwhile picking out pros and cons of architecture decisions when we are both so early in our journey. I think if I were to outline a load of bullet points now about our differences, I would look back on this answer in a few years and cringe because of how far both projects will have progressed from here. I think multiple funded implementations will add credibility to the paradigm and be positive sum for the DVT space, not zero sum. You are also probably aware of the unannounced standardisation/spec/FV effort on DVs that is underway, so there is a decent chance that Obol and SSV are interoperable in the future, decentralising both of us even further. 

Nonetheless, I appreciate you holding us to account, and I hope you are open to us working to raise the bar and making both of us better for it. I believe we all want the same thing in the long run, and I don't believe DVT is a winner take all market. 🙂


### 2022-01-22

**fod8970** 17:56
Thanks for the thorough response. I appreciate that you see this as non-zero sum, and I've heard similar from the ssv.network team. I think there's room for both (and probably more) to succeed.

It does sound like both projects are using the Secret Shared Validators approach but are implementing it within different architectures, which is what I meant by saying that SSV is the only approach currently available under the DV umbrella. But regardless, I’m glad to see divergence on the architectural front, and I’m sure many lessons will be learned along the way (where’s the fun if it’s not difficult? 🙂). 

> Nonetheless, I appreciate you holding us to account, and I hope you are open to us working to raise the bar and making both of us better for it. I believe we all want the same thing in the long run

Absolutely! That’s the goal, right?... to make these projects as strong as possible so that Ethereum as a whole will be as strong as possible. And as I said, the objectives seem clear, so I guess the community’s job is just to make sure you stay pointed at those objectives and cheer on the developers through the process 🙂


### 2022-01-23

**alon.ssv.network** 14:10
That's not true, SSV.Network is not based on any other code. Not sure how you came to posses this opinion, surely not from looking at the code. 

The SSV.Network node has a signer interface in it, the goal is to make it compatible with well used remote signers. As the name suggests it's a node to the network, it shouldn't and wouldn't manage keys.


### 2022-02-02

**Deleted User** 07:57
<@&595685821026271242>


### 2022-02-10

**steven_lll** 07:15
I noticed there are two repos https://github.com/ethereum/ssv and https://github.com/bloxapp/ssv, may I ask what is difference between these two repos?


### 2022-02-14

**alon.ssv.network** 15:24
We (ssv.network) used to push code a while back to ethereum/ssv but now we push it to bloxapp/ssv


### 2022-02-16

**steven_lll** 08:33
Thank you


### 2022-02-23

**collin.myersobolnetwork** 23:20
Hey Everyone 👋🏻 

Today we are honored to launch the Obol Proto Community, an onramp to organize, educate, and incentivize community members contributing to DVT and the Obol Ecosystem.

The Proto Community will fuse the different subcommunities of Obol and offer community members the opportunity to participate in the development and testing of the Network!

For more info on how you can get involved please see the twitter thread below!

We appreciate the support from everyone! Exciting times

https://twitter.com/ObolNetwork/status/1496609820262027265?s=20&t=LF8LiQGLxbTyqpccvC5mSQ


### 2022-05-07

**andrei12750755** 16:12
<#732947259897151530>


### 2022-05-20

**steven_lll** 14:34
Hi everyone any update here?


### 2022-06-02

**leolara** 10:04
Hi, this is Leo from the Core Developer Apprenticeship Program. I am looking into this: https://github.com/ethereum/distributed-validator-specs , is there any open source project that is actually following this spec already? Other projects seems to do not be following that spec

**leolara** 10:26
I really like the spec btw


### 2022-06-08

**timbeiko** 18:54
Obol and SSV are two projects who were looking into this, but I'm not sure how much they've diverged from the spec


### 2022-07-04

**matty1335** 08:34
Feel free to check us out: https://github.com/bloxapp/ssv-web 
100% open source. If you do need more documentation, feel free to DM me 🙂


### 2022-09-02

**ctrl_alt_lulz** 19:49
Hi all! Former Coinbase Cloud Ethereum merge lead. Recently left to focus on creating a startup that helps make widespread decentralized/distributed/solo validator operation a reality in part by creating software that assists and abstracts much of the technical complexity of operations. Would love to have a quick chat with you all at Obol/SSV to learn about what pain points you've seen and experienced and your thoughts on how validator operation can become more decentralized. Not sure which channel this might be best for, could also create a telegram channel for us.

**alon.ssv.network** 19:51
Hi, would love to chat. DM me

**bridge-bot** 19:56
<maraschmiedt> > <maraschmiedt>  Hi - want to shoot me a DM :) 

@maraschmiedt on Telegram (re @eth1x_bridge_bot: <ctrl-alt-lulz> Hi all! Former Coinbase Cloud Ethereum merge lead. Recently left to focus on creating a startup that helps make widespread decentralized/distributed/solo validator operation a reality in part by creating software that assists and abstracts much of the technical complexity of operations. Would love to have a quick chat with you all at Obol/SSV to learn about what pain points you've seen and experienced and your thoughts on how validator operation can become more decentralized. Not sure which channel this might be best for, could also create a telegram channel for us.)

**ctrl_alt_lulz** 20:08
Hi Mara! I'll send you a DM on telegram 🙂


### 2022-10-12

**robertosaltini9500** 16:59
Hi all, tomorrow (Thursday 13) at 1.30pm in the Talk 4 - River room at Devcon, I will present on our work to Formally Specify and Verify the DVT protocol
https://app.devcon.org/schedule/bvmsng
If you are attending Devcon, I look forward to seeing you there.


### 2022-10-14

**.paulharris** 00:05
https://github.com/ethereum/beacon-APIs/pull/224 wondering what the advantage of pushing signature in the api is? i'm assuming theres a reason behind that which Im not across...
I mean I understand that its to allow us to determine which is the aggregator, I'm just wondering if the determination that you're an aggregator somehow isn't present under the distributed model, so it needs to be determined via the BN or something?

**alon.ssv.network** 05:11
Under the emerging DVT spec the DVT node is connected to a remote signer and BN. It handles internally some VC functions (like isAggregator) so to not force BN changes, simplicity and overall easier development. Under that spec no need to change the Beacon API.
I'm guessing this is something Obol specific.

https://github.com/ethereum/distributed-validator-specs/tree/dev/src/dvspec#operation-of-distributed-validator-client-dvc

**.paulharris** 10:29
ok, that makes more sense to me... I'll have a read, thanks for the explanation


### 2023-01-16

**ncitron** 18:22
Is the networking and consensus for DVT well specified enough so that different implementations can be used in the same validator (for example a distributed node with half running obol and the other half running ssv)?

**ralexstokes** 18:29
<@550420431744794624> <@555483069038198827> ^

**okyne** 18:41
Right now the two implementations are not compatible with one another but at some point both hope to have multiple independent interoperable clients

**ncitron** 18:43
Is there a reason why the two haven't come together to standardize? Increased interop between them (and others) seems like a good goal

**okyne** 18:46
We at obol went the route of implementing Obol as a distributed validator middleware that allows the existing validator clients to operate together as a distributed validator. The specs right now entail creating a standalone validator client. You can read more about our approach here https://ethresear.ch/t/distributed-validator-middlewares-and-the-aggregation-duty/13044

**alon.ssv.network** 18:46
There is an emerging EF spec but it’s far from complete.
SSV has a pretty complete spec detailed here

https://github.com/bloxapp/ssv-spec

**alon.ssv.network** 18:48
Current EF spec uses a remote signer approach and doesn’t require any ethereum spec/ standard changes

**ncitron** 18:49
Interesting. Thanks for the info


### 2024-01-23

**papajm** 18:57
Hello working on a project preparing a pitch for point of sale machines running nodes trying to figure out the tokenomics and get funded, am I in the right place? Is this what distributed validators could mean? I can understand the high level overview and business but not so much tech deep could this idea be of interest to decentralised networks?

**papajm** 19:09
For anyone interested this is my presentation https://www.canva.com/design/DAFRSi88pU0/DrGz_x91OiB0CYC1MhvwGg/edit?utm_content=DAFRSi88pU0&utm_campaign=designshare&utm_medium=link2&utm_source=sharebutton

**papajm** 19:55
I am sorry i just realised this is for devs but for decentralisation +1  or in general if you like this use case... let me know 🙂


### 2024-01-26

**papajm** 15:03
I am trying to build this project for over 5 years…. Pls someone help 🥹

**sky.cactus** 15:10
This server is for Ethereum R&D, not for funding or discussion of how to get funding.

**papajm** 17:33
Ok so technical question, what would the most effective way to integrate distributed validators on a decentralised financial infrastructure, payment’s networks (machine PoS and ATMs) can it be done and how? How does the initiative align with community values? What would it’s impact be if implemented?

**papajm** 17:35
If this could be answered I might be able to figure out the rest 🙏

**papajm** 18:07
If you can please share link to another server or guide me where to go for funding assistance

**sky.cactus** 18:11
Ideally you don't.  It is a damaging to the security of the network for the people who are taking on validator risk to be anyone other than those deciding which algorithm to run.


### 2024-01-27

**papajm** 07:45
In response to concerns about decentralizing validator responsibilities, our proposal seeks to balance innovation with security. By selectively integrating distributed validators across various devices in a controlled, community-engaged manner, we aim to maintain network integrity while expanding participation. This approach contrasts with current centralized systems and Ethereum's single-validator model by enhancing fault tolerance without compromising decision-making quality. It represents a thoughtful evolution, ensuring only stakeholders with a commitment to the network's health partake in validation, thereby aligning with the core principles of blockchain security and decentralization.

**papajm** 07:50
Our solution introduces a decentralized finance infrastructure leveraging Secret Shared Validators (SSV) to distribute Ethereum validator duties across POS systems, ATMs, and mobile devices. This innovative approach aims to enhance network security and resilience by ensuring no single point of failure, promoting broader participation while maintaining integrity. By incorporating stakeholders committed to the network's health into the validation process, our model strikes a balance between decentralization and secure, informed decision-making, marking a significant step forward in the evolution of blockchain technology.

**papajm** 07:58
For the decentralized finance infrastructure utilizing SSV, implementing a one-click install system for businesses and users to join the distributed validators pool is crucial. This system should be designed to be user-friendly, ensuring ease of setup on devices like mobiles, POS systems, and ATMs. To achieve this, focus on simplifying the software integration process, automating configuration, and providing clear, concise instructions for users. Ensuring compatibility across different device types and operating systems will be essential for widespread adoption. Additionally, maintaining high security and regulatory compliance in this streamlined setup process is paramount.

**papajm** 08:01
Vitalik Buterin's vision focuses on making Distributed Validators (DV) practical and accessible for individual users and small groups, like a single person running a DV across multiple locations or friends pooling resources. This approach emphasizes user empowerment and accessibility. In contrast, my proposal leans towards an enterprise-level implementation, integrating DV technology into businesses' infrastructure, such as POS systems and ATMs. While both visions aim to broaden DV application, my targets a larger scale, potentially offering significant impact on the broader financial ecosystem by leveraging established business networks.

**sky.cactus** 08:08
Current Ethereum nodes are too heavy to run on mobile/PoS devices.  After verkle trees light client validators *may* be possible, but even then I think something like the Portal Network is probably required.

**papajm** 10:22
Thanks for the references, I’ll add them to my research and development plan 🧐


### 2024-01-29

**papajm** 15:21
i think the question from my end should be, how to become a Mainnet Verified Operator.

**sky.cactus** 15:51
Follow instructions at https://ethereum.org/staking for "Solo home staking".  Hardest part is coming up with 32 ETH.  😖  The rest is just "run some software".


### 2024-02-04

**papajm** 13:15
hmm now imagine something like solana mobile (not just that but the complete financial infrastructure,) that comes with a certain prestaked eth , on the Point of Sale machine or ATM or even hardware wallet, users dont even need to know whats happening, all they care about is letting them know that they can save on fees vs other payment networks, and even make money

**papajm** 13:19
alternatively, or better complimentary would be for a home server that Vitalik proposed could come prestaked a smart home server, something more advanced than alexa or siri and manages all smart devices in your home, this can also be decentralised compute cloud also

**sky.cactus** 13:33
It is certainly easy to make it so anyone can run some code on a small device.  The hard part is doing it in a way that maintains Ethereum's censorship resistance, permissionless, and trustless properties.  Doing *that* on a small device is what is hard.

**papajm** 13:35
i am not a technical guy but i can imagine a more light version that can use distributed validator technology and several authentication steps, up to layer 0.

what are the curent specs

**papajm** 13:36
it does not seem something that you cant solve with enough resources

**sky.cactus** 13:38
There are people who have thought a lot about this and solutions to the problems are in the works (like Portal Network, verkle trees, stateless, and zkproofs).  However, all of these are large undertakings that will, optimistically, take many years to build, test, deploy.

**sky.cactus** 13:38
So yes, it is a solvable problem, in theory.  In practice with an existing chain it is a very hard problem.

**papajm** 13:42
looking at the specs can be run on 300 to 1000 dollars pc, only the 32eth is hard to come by if one would want to participate

**papajm** 13:43
at 73k cost

**papajm** 13:57
i dont think its super relevant but i thought i might reference this https://ethereumclassic.org/blog/2023-09-05-etc-spotlight-etcmc-ethereum-classic-plug-and-play-node-part-i to get some feedback from people who understand what this is better than me, maybe connect the chain with an LLM put an ai in that box?


### 2024-02-16

**papajm** 14:16
zk-STARKs work without the trusted setup of a CRS and utilize publicly verifiable randomness. They exhibit more scalability, with proving complexity scaling quasilinearly in response to computation complexity, as opposed to the linear scaling in zk-SNARKs. zk-STARKs prove to be more suitable for applications managing substantial transaction volumes, thanks to their effective handling of larger computations. Despite these advantages, they have a higher verification overhead compared to zk-SNARKs.

https://medium.com/@matthew-pan/is-zero-knowledge-machine-learning-zkml-legit-da312e46505f 

it could be trained on financial data, ensuring privacy, allowing collaborative learning and building a highly autonomus and decentralised network


### 2024-02-25

**papajm** 17:49
https://ethosmobile.readme.io/docs/light-node maybe run validator service here using this?


### 2025-05-08

**sky.cactus** 11:16
<@&595685821026271242> Scam/phishing: https://discord.com/channels/595666850260713488/732947259897151530/1369993650007969884 `1156690726407651359`


### 2025-06-26

**_.x.senpai.x._** 20:24
what's the current progress around DVT? 
only existing implementations I have found are : 
https://github.com/ssvlabs/ssv
https://github.com/ObolNetwork/charon

Have there been more developments around this?


### 2025-06-29

**0xunclebill** 09:14
https://github.com/sigp/anchor


### 2025-07-01

**milo.yang** 08:53
Hi,I have a 0x02 type validator with 2048 ETH. It has been active for 12 days. From the probability point of view, The validator should have synced blocks and synchronization committees, but our validator has none. Why is that?Can anyone help answer this?https://hoodi.beaconcha.in/validator/b57b724396574ffed6b0cad3ded4b6712c0b60b0bb6a945fe80e4489c4447f9c838d0e378905959fada172d5d16bd584#deposits


### 2025-07-06

**potuz** 10:08
It has proposed blocks. Sync committees are much more unlikely


### 2025-07-07

**milo.yang** 01:58
Thanks


### 2025-07-08

**manunlp** 20:51
To give you a rough idea, mainnet validator 0 (genesis) never went into sync committee.
https://beaconcha.in/validator/0

Sync committees were introduced in Altair (not genesis) and this validator has 32 effective balance, but it shows you sync committee participation is really rare, even for a 2048 ETH validator.


### 2025-07-10

**milo.yang** 01:56
Thanks


### 2026-07-20

**nixo.eth** 20:01
this channel hasn't been used in ~12 months. if no one has any objections, will archive in ~48 hours


### 2026-10-09

**jtraglia** 13:28
Should we archive this? 😄

