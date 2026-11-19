# #networking

Eth R&D Discord, category: Consensus Layer. Source: github.com/ethereum/eth-rnd-archive.


### 2019-12-04

**djrtwo** 12:49
networking call in 10 minutes 
zoom: https://ethereumfoundation.zoom.us/j/497474289
agenda: https://github.com/ethereum/eth2.0-pm/issues/106

**djrtwo** 17:47
chat/links from today
[attachment: meeting_saved_chat.txt]


### 2019-12-09

**agemanning** 11:58
Hey all, does anyone use the `step` parameter in the `beacon_blocks_by_range` RPC method?

**nishant0** 11:58
Hey <@498009160982724610> , yeap we do

**agemanning** 11:58
Are you using it to interleave blocks from multiple peers?

**nishant0** 11:59
We use as part of our initial sync routine to distribute requested blocks across peers

**nishant0** 11:59
Yeap

**agemanning** 11:59
How do you handle a peer sending you an invalid block or an empty slot?

**nishant0** 12:01
if its a skip slot its easy to handle, as you can infer it when processing all the received blocks in one go. If a peer cant respond to our request, we redistribute it to our remaining peers

**nishant0** 12:02
We dont have any logic currently to ban/score peers for sending us invalid blocks

**agemanning** 12:02
Also, if you set the start slot to 0 and count to 100.. and skip slot is 2 for example.. and there are 50 skip slots, do you expect blocks over slot 100 to be returned?

**agemanning** 12:03
Yep, so to clarify.. consider 2 peers with interleved blocks. You get 50 blocks and every second one comes from a different peer. When you process them, you have a system of identifying which peer has sent the wrong block and remove it from sync?

**nishant0** 12:07
In the case of skip slots, we expect peers not to send us any blocks in that case. So we expect the slot to still be 100. 

We dont have anyway to identify if a peer did send us a bad block

**nishant0** 12:08
So we aggregate all our interleaved blocks

**nishant0** 12:08
And then process them

**agemanning** 12:08
ok cool. So the RPC response is always in the range `[start_slot, start_slot+count)` correct?

**agemanning** 12:10
I'm asking because we currently only use step=1 and I should add support to what you guys expect and perhaps make the spec a lil more explicit

**nishant0** 12:15
Ah no

**nishant0** 12:16
Actually it would be  
```
[Start_slot, start_slot + count *step]
```

**agemanning** 12:17
Ah yep, my bad. And skip-slots don't effect this range? and the last block there is non-inclusive right?

**nishant0** 12:18
The last block is inclusive

**nishant0** 12:18
Is the spec non-inclusive ?

**agemanning** 12:18
So if start_slot = 1 and count =100 and step=1.. you would expect 101 blocks to be returned?

**nishant0** 12:18
Nope skip slots dont affect this range

**nishant0** 12:20
Would the first slot be inclusive ? If not we might defer there

**agemanning** 12:20
Yeah. I take the first slot and inclusive and the last as exclusive

**nishant0** 12:21
Ah k I think we are on the same page then

**nishant0** 12:21
The count will be the number of blocks returned

**nishant0** 12:21
So 100 should be correct

**agemanning** 12:22
Ok, cool thanks. Will conform 🙂

**nishant0** 12:36
Great 😀


### 2019-12-10

**jgm** 09:03
Any thoughts on adding a `client` field to the `status` message?  Format would be `product/major.minor.patch` e.g. ` prysm/1.2.3`.

Rationale behind this is there will inevitably be problems with some particular versions of particular clients, and at current there is no way of knowing if a peer is a problematic node or not.

Downside of this is we would be sending static data in `status`.  There could be a separate `hello` message that contains this information but that would be a larger change to the spec.


### 2019-12-11

**mratsim** 18:23
Isn't the graffiti field made for that?

**mratsim** 18:24
ah maybe there is no equivalent in the networking spec

**jgm** 18:35
Yeah this isn't for blocks, this is for the nodes themselves.

**prestonvanloon** 18:42
Is that an existing field in the hello?

**prestonvanloon** 18:43
I’m happy to support that if it can be done with existing message, hello is a spec object so we’d have to propose it upstream first if we wanted to add another field

**jgm** 19:01
<@399309815517544451> what's the process to do that?  Create a PR?

**prestonvanloon** 19:13
I would start a convo in the ETH2 discord in networking channel. If there is no clear objection, then I think it’s a good approach to start with a PR or GitHub issue

**jgm** 19:14
Umm... isn't that here?

**prestonvanloon** 19:14
Oh... we are in ETH2 discord lol

**prestonvanloon** 19:14
My bad, discord confusion, too many servers 😂

**prestonvanloon** 19:15
I support this idea, but looking forward to hearing any critical feedback. I’d expect this is an optional field, which may or may not be accurate depending on the intention of the user

**prestonvanloon** 19:15
These messages are also infrequent, so they are low impact on performance, in my opinion

**mpetrunic** 19:25
Wouldn't that hurt privacy and enable people to block certain clients? 🙂

**prestonvanloon** 19:26
why would someone block certain clients? isn't it beneficial to be connected to anyone that will give you data?

**prestonvanloon** 19:27
regarding privacy, is this a concern? I thought eth1 clients advertise their client name and version

**mpetrunic** 19:36
For syncing it doesn't make sense to block, but if you deny syncing to other clients your client will apear to sync faster. 
I don't think this theory is viable because someone would figure out and it won't benefit client doing it in the long run.

Other thing is it would make quite easy to find nodes with vulnerable software that forgot to update and expose it (increase in attack vector).
Just went and checked, aparently eth1 clients don't advertise it: https://github.com/ethereum/devp2p/blob/master/caps/eth.md#status-0x00

**jgm** 19:46
<@545555441518772225> yes you could use it to block certain node software, but the only useful reason to do this would be if there was a problem with such software (sending incorrect data, not throttling, etc.)  So there are legitimate reasons for doing so that improve overall network health.

**jgm** 19:47
As for denying connections to other clients, you can do that regardless of the type and version of node software they are using

**mpetrunic** 19:47
you have peerReputation for that though

**mpetrunic** 19:48
That first thing was just first thing that came to mind, second is probably more important

**jgm** 19:49
Peer reputation is based on the instance though, not the software

**jgm** 19:50
(Is there anything out there that describes peer reputation in detail?)

**mpetrunic** 19:51
not really AFAIK but not sure if I understand why is blocking on misbehaviour detection problematic?

**jgm** 19:53
It's not just blocking on problematic behaviour, it can be custom handling of requests/responses based on the quirks of any given software/version combination.

**mpetrunic** 19:54
It might be better to include protocolVersion field like in eth1 then?

**jgm** 19:55
Also, peeer reputation is reactive (the client has to misbehave for its reputation to be decreased) rather than proactive

**dryajov** 19:55
<@!144468805697929216> imo, adding a clientid field makes a lot of sense...

**jgm** 19:55
Protocol ID says what it is meant to do, doesn't give us any information about if it does it properly or not

**mpetrunic** 19:59
That seems like bad practice to allow software to behave incorrectly by handling invalid protocol messages, also you are not suppose to crash if you encounter invalid data.
That said, I don't believe blocking peers based on software name and version is the way to go. #EveryNewPeerIsEqual 😄

**dryajov** 20:03
There might be known buggy clients that one might want to disconnect from (or avoid connecting to)  as soon as possible, this would allow for it. IMO, it's pretty standard practice to provide some client versioning in application level protocols. I see clear benefits from adding this and not a lot of drawbacks. My .2c.

**mpetrunic** 20:08
I would argue that somebody would run buggy client if it doesn't work. If he is doing it intentionally, I don't think client name will make his job harder 🙂

**jgm** 20:13
Let's take a hypothetical example.  There is a version of software out there that, for some reason, sends transfer messages with sender and recipient reversed.  This version of the software has been out there for a while and no-one realised the issue (because transfers weren't enabled until just now).  This version of the software is also very popular, so lots of nodes out there are running it.

So, there are messages going around the network that fail the signature check.  These could all be thrown out due to this, or other node software *could* know the fields are reversed (because it knows the client software version) and swap the fields internally before they carry out validation.

This is very much a contrived example, but the general point is that working around popular node issues is going to be a better solution that writing them off as "bad", or having on-going struggles across the network with problem nodes we can't recognise because we have to work on the assumption that all nodes are both equal and "good".

And most "bad" nodes are going to be there because users won't upgrade if they don't see problems, rather than because they are being malicious.

**dryajov** 20:16
Agree, plus being an open network, I can fork any client and run my own version, just as it happens with Eth1 right now - there are tons of nodes from all sorts of experiments, testnets, forks floating around. The standard practice is to talk to only a few well know clients and discard the rest.

**jgm** 20:20
Yep could have inclusion lists, exclusion lists, down to the node.  But being able to handle different client software versions differently is usually one of those things that goes in after the fact when you find out you *really* need it.  Would be nice to get ahead of the game


### 2019-12-15

**.fjl** 14:25
<@453997683431178243> what do you mean by 'the standard practice is to talk only a few well-known clients'

**.fjl** 14:25
that's definitely not something that's happening in the eth1 network

**.fjl** 14:25
we do have a client identification field, but the only real use of that is debugging


### 2019-12-16

**dryajov** 17:24
<@!194432762315407360> standard practice might have been an overstatement, but there is at least one place where this is is a thing - https://github.com/ethereumjs/ethereumjs-devp2p/blob/master/src/rlpx/peer.js#L213-L219. What would be the reason to not make use of this feature more widely?

**dryajov** 17:25
in other words, what are your thought on it overall? (for eth1&eth2, for example)


### 2019-12-17

**arnetheduck** 10:08
generally, if clients start abusing the id field by providing poor connectivity, the slighted software will soon include a spoofing option to use a custom client id

**arnetheduck** 10:09
then we can have an arms race: who will fingerprint the remote client the best? 🙂

**jgm** 10:11
It is more useful for honest-but-misguided software, rather then malicious software. Simple bugs and the like

**jgm** 13:57
I spent some time looking at the network layer in prysm, specifically how libp2p interacts with our protocol layer.  After some thought <@!476250636548308992> and I came up with a doc that attempts to explain some of the issues we're seeing and how we believe some additional hooks in libp2p could help us to create and maintain a stable network and reduce unnecessary traffic.  Before I send it over to the libp2p folks it would be great if other teams could take a look at this and let me know their thoughts.  Please ask if there are any details that appear unclear; thanks.
https://hackmd.io/@jgm/SJGg_VLCS

**dryajov** 14:40
Back to the version field, I second <@144468805697929216> , this isn't about malicious clients, this is more about client identification. This is even used in libp2p  itself, where such info is exchanged during identify, obviously libp2p specific. Same for browsers, the useragent field has turned out usefully beyond just debugging.

**arnetheduck** 14:42
keep in mind that you do not want too much fanciness or memory in these things - take a simple example: several peers connecting from a NAT - until you've done a handshake, you don't know if they're the same or not - likewise for a software upgrade - etc etc. before making any such "optimizations", did you measure how much cpu/bandwidth they actually do take up, as a percentage of useful throughput?

**jgm** 14:43
I put together an issue at https://github.com/ethereum/eth2.0-specs/issues/1531 that talks about a "hello" message

**arnetheduck** 14:44
generally, what p2p clients usually do is to score peers indeed, and keep a pool of high-score peers as well as a bottom layer that gets periodically refreshed to allow for benign churn / new peers

**jgm** 14:44
<@!449019668296892420> a hello message would be a good way to do fast scoring ,at least initially

**arnetheduck** 14:44
the bottom layer, you kick out slow/bad peers and have a few slots for connection attempts etc so that you're not negatively influenced by DoS

**arnetheduck** 14:46
so basically, the good peers you have, you keep them, but it's also normal to have a "churn area" for experiments - there are studies that show how much should be geared towards new node exploration and how much to allocate to existing nodes etc

**arnetheduck** 14:47
well, that brings us back to my original question: can you quantify how much of a problem this actually is, in libp2p?

**arnetheduck** 14:49
as to hello - as <@!498009160982724610> says, some of it is covered by libp2p itself already - adding a special message with the "at-connection" semantic represents an implementation burden, so it should be considered carefully in that light as well

**arnetheduck** 14:49
vs simply adding a field or two to `status` if really deemed necessary

**jgm** 14:51
Are we talking specifically about why a hello message would be a good thing?  Well, we already have 1 node misbehaving on the network.  But the point isn't so much the problems we have now, it's the problems we may have down the line.

For example. release V1.0.0 of code is found to be sending bad data.  V1.0.1 is released as a patch, but not everyone upgrades immediately.  Without some way of knowing which peer is in V1.0.0 and which in V1.0.1 we won't know if to talk to the peer or not.

**dryajov** 14:51
I would say, scoring is in a completely different realm and afair, these isn't an easy way of sharing this info from libp2p

**jgm** 14:52
As for the question of if we should add to `status`, there is a rationale in the issue I linked.

**dryajov** 14:52
Most implementations i know of, don't share that info with the app level , it's internal to libp2p, if at all present

**arnetheduck** 14:52
yeah, but the question is, is the optimization because it's static worth it, considering the other reasons

**arnetheduck** 14:53
<@!453997683431178243> well, scoring is a client implementation detail that has no network-level implications so I don't see why it necessarily has to be specified by libp2p

**arnetheduck** 14:53
though libp2p could present suggestions

**dryajov** 14:53
Well, there should be a way to at least blacklist peers from the in libp2p

**dryajov** 14:53
This isn't possible right now

**jgm** 14:54
Optimisation being a different message rather than adding to `status`?  Personally I think that the former will be cleaner and more extensible, as well as reducing bandwidth usage, but if it ends up being added to `status` I won't weep.  The more important thing is to have the data available

**arnetheduck** 14:54
well, yeah, what I'm saying is that it's an implementation detail: we can add blacklisting to nim-libp2p without involving anyone else

**jgm** 14:54
(Note that blacklisting and peer scoring are discussed in https://hackmd.io/@jgm/SJGg_VLCS)

**dryajov** 14:55
We can, but it's missing from libp2p at the spec level, something I'd like to see change

**arnetheduck** 15:08
have you looked at how eth1/bitcoin does peer selection/scoring, in comparison?

**nishant0** 15:14
Scoring peers would make sense if these were valid peers, but if you had peers that constantly failed handshakes because they were on a different fork etc. It wouldnt make sense to still keep them in our set of connected peers, having a separation between peers considered valid by protocol vs network would lead to higher quality of messages being gossiped in the network.

**nishant0** 15:15
from what I previously remember geth did not use peer scoring, <@!194432762315407360> can confirm on this

**.fjl** 15:17
there is no peer scoring in geth

**.fjl** 15:17
for us, there is a really simple tactic that has always worked

**.fjl** 15:18
disconnect the peer for any protocol breach

**.fjl** 15:18
additionally, maintain a heap of recent connections and prevent reconnects for some amount of time after disconnect

**.fjl** 15:25
any reputation system can be gamed in some way

**.fjl** 15:25
any whitelist/blacklist circumvented

**dryajov** 15:30
Scoring peers should be internal to the client, beyond that it as <@!194432762315407360> says, it can be gamed. The advantage of "protocol vs network" as mentioned by <@!476250636548308992> is in how soon a peer can be identified as useful/valid. If a significant amount of data needs to be exchanged before the peer is deemed to be on a different fork, then having a way of filtering (well behaved) peers early on is quite significant.

**dryajov** 15:30
global scoring is possible, but would involve some consensus protocol to determine if the global score is valid...

**jgm** 15:31
It's important to remember that blacklisting and scoring as outlined in the doc isn't meant to be some way to stop malicious peers, but a way to handle well-intentioned-but-wayward peers.  It should help to ensure a good and stable network as long as all peers fall in to the well-intentioned category.

**.fjl** 15:32
I'm actually not sure if chain identification has been worked out for eth2 yet

**jgm** 15:32
And scoring isn't purely a measure of how ill-behaved a client is.  It could involve response time, for example.

**.fjl** 15:33
What I mean is, what kind of information is being exchanged in 'hello' to identify the eth2 chain the peers will talk about?

**dryajov** 15:33
I'm also interested in this, it sounds like with LMD Ghost you'd require to walk the chain before realizing if it's valid?

**jgm** 15:34
genesis fork version and genesis root should be enough to decide if we are starting from the same point.  It won't allow us to work out if the chains have diverged since then, but that's partly what we get from `status`

**.fjl** 15:34
<@144468805697929216> I think your example of well intentioned but broken clients is unrealistic. If clients properly validate all protocol messages, you won't even get to the point where there is a broken popular client

**.fjl** 15:34
you guys might be interested in https://eips.ethereum.org/EIPS/eip-2124

**jgm** 15:35
Broken could mean many things.  Bugs in the code, bad network connectivity, etc

**.fjl** 15:35
we just shipped that in eth1

**jgm** 15:39
Interesting.  I do think that we'll need something similar at some stage (a great candidate to add to the nascent hello message 🙂 ) as people start coming up with interesting (and badly thought-out) ways to fork Ethereum 2

**arnetheduck** 15:53
jgm the genesis information, if anywhere, belongs in the discovery protocol, so that "good" citizens don't connect at all

**arnetheduck** 15:54
but it's really an optimization that should be quantified before implementation - I mean from the logs it might look like it's a big deal, but handling a few connections now and then really shouldn't be, compared to what the protocol will be consuming overall

**jgm** 15:58
I'm not sure what you mean by "discovery protocol".  The proposed hello would pretty much *be* the discovery protocol, as far as I'm aware (given that libp2p is indiscriminate in terms of connecting to peers that the protocol layer may already consider bad).

**arnetheduck** 16:00
discv5 - the protocol used to discover peers in the network (ie to find addresses to connect to)

**arnetheduck** 16:01
or whatever else we end up using in case discv5 ends up not covering our needs (ie there's a kad2 being developed for libp2p - not sure what progress looks like there)

**jgm** 16:06
If the information ends up being passed around at a lower level that's great, but I don't see that existing today.

**dryajov** 16:08
<@!449019668296892420> the info in the discovery layer can become stale, do we know how often it gets updated and weather version/agent is going to be part of it? In any case, if a massive rollout is happening, for a hardfork for example, and there is a transitional period where there are lots of incompatible clients in the network, it is a good thing to be able to tell them apart quickly

**arnetheduck** 16:09
that's why forkversion is in `status` - it's concievable to add genesis in there too

**arnetheduck** 16:10
comes down to how we manage forkversion - ie testnets have their own space etc.. it's a socially coordinated field

**dryajov** 16:10
is the status message exchanged often or only once?

**jgm** 16:11
As for the question of quantification: I think it's bad enough with the 100-or so active nodes in the prysm testnet now that scaling up to thousands or tens of thousands of nodes will cause real problems.  The `hello` message would give well-behaved nodes a chance to gate their behaviour, and the libp2p tweaks as mentioned in the doc would allow stable pubsub meshes to be formed between peers that are likely to keep up long-term connections with each other.

**dryajov** 16:20
<@!144468805697929216> in the doc, the scoring system you're proposing, is it local to the peer, or some global score that everybody shares?

**dryajov** 16:21
other than that, more hooks in libp2p to allow the application layer more control over the mesh forming, is IMO a good thing.

**jgm** 16:21
I'm not proposing any particular system, just stating that if libp2p had a way of us ordering their potential peers we could think about building one.

**jgm** 16:22
Personally I'd start with a local one; not sure that a global one would give significant benefit compared to the pain that would be involved in protecting it from attack (or from bugs)

**dryajov** 16:23
right, a standard way of scoring peers within libp2p would be a good addition, but any sort of global scoring is  complicated and a bit of a can of worms IMO

**jgm** 16:25
Yeah thinking about it, it would be a whole system to carry out checks and protections.  Peers do okay with local scoring (prysm has a simple 'bad responses' count, for example, that stops use from interacting with the bad-uns at the protocol layer)

**dryajov** 16:27
yes, it's an interesting problem to play with for sure, but remains to be seen how practical it actually is... tho we do have a synchronization primitive in the beacon chain already, perhaps we can piggy back on it somehow - this is probably the least of our problems right now tho 🙂

**jgm** 16:33
And a quick note on quantification: I just ran a prysm beacon node for 5 minutes with some additional monitoring turned on for rejections and the numbers are:

```
p2p_message_discarded_total{topic="/eth2/beacon_attestation/ssz/ssz"} 419
p2p_message_discarded_total{topic="/eth2/beacon_block/ssz/ssz"} 7
p2p_message_received_total{topic="/eth2/beacon_attestation/ssz/ssz"} 633
p2p_message_received_total{topic="/eth2/beacon_block/ssz/ssz"} 11
```

So that's about 2/3 of the messages received are discarded due to being from peers we have not yet completed a handshake with.  Having a `hello` gate plus the libp2p changes should go some way to help this.

**dryajov** 16:36
But looking at the status message, it already provides most of the information, sans the client name and supported versions?

**dryajov** 16:36
here it is for reference - https://github.com/ethereum/eth2.0-specs/blob/dev/specs/networking/p2p-interface.md#status

**dryajov** 16:36
unless the status message is intended to be exchanged periodically, this is the hello message?

**dryajov** 16:36
I'm still in favor of some client id field, but not sure about a new, dedicated hello message

**jgm** 16:37
As I said earlier, I don't care if the required info is added to the `status` message instead of a new message.  `status` is sent on a periodic basis, so it will take up more bandwidth than a dedicated message over time.

**dryajov** 16:38
yes, in that case I agree - we need a static handshake message

**dryajov** 16:46
I can't find any place in the spec that states that the status message should be exchanged on a periodic basis, <@!449019668296892420> is that the case, or is it a static message used in place of the hello? Furthermore, whats the need to exchange this information on aperiodic basis? To signal new blocks/slots?

**jgm** 16:50
prysm updates them at least every 6 minutes.  Given they have information that changes each block in them the messages do become stale pretty quickly.  If that matters or not depends on what people use that information for (prysm uses it to select nodes with which to sync, for example).

**.fjl** 17:57
about passing chain identification in discovery: this is part of eip-2124 (the one I linked earlier)

**.fjl** 17:57
the forkID specified there is part of the node record in the "eth" entry

**.fjl** 17:58
we should think about the format of the "eth2" entry soon.

**.fjl** 18:00
as discussed in networking call 0, if eth2 uses 64 shards initially, shard participation could be a bitmap because it fits into ENR

**atoulme** 18:01
initially what will use discovery? Just beacon nodes right?

**atoulme** 18:02
Do they need to participate in a specific shard? I thought phase 0 didn't have sharding quite yet, just use beacon chain as a basic, simple PoS chain

**djrtwo** 18:20
Phase 0 does not have shards but _does_ have the basic notion of different committees sending messages on subnets. These subnets loosely map to shard subnets that will fully form in phase 1.
I just put up a PR that adds a `shards` entry to the ENR which is a bitfield corresponding to committee_index in phase0  and which will map into shards in phase 1.

https://github.com/ethereum/eth2.0-specs/pull/1534


### 2019-12-18

**arnetheduck** 08:15
when the `status` message is exchanged is up to each client as it sees fit - generally, there's no reason to exchange them unless you want to sync with that client - under normal operation, you're getting everything you need from gossip, so it's only while syncing that you might be interested in status. when you're syncing, you're transferring blocks - if a block is 10kb and you add 100 bytes of status every time you request a block, that's a 1% overhead. Most of the time though, you'll likely be requesting a range of blocks at a time, driving the status down further.

**arnetheduck** 08:19
for sync, you can probably get away with updating it once per epoch, given that finalization only happens then - whatever information is in `head` is likely to change while your request is in flight, so it doesn't matter that much if it's 1, 2, or 5 blocks behind as long as it's within the finalized period

**arnetheduck** 08:20
that said, we're anticipating a few changes to both the status and the sync protocol as we gain experience with the messages - the current spec is a first cut meant as a starting point for discussion - it should be good enough to use as a baseline from which quantified changes can be made

**arnetheduck** 08:21
we have one such change lined up: we currently require that block requests send at least one `response_chunk` - we'll likely be proposing that this requirement be dropped

**arnetheduck** 08:24
consider a block range request: it might end up with no blocks because it's slot-based: currently if the request selects an empty range, there's no way to respond "correctly" - it can be resolved either by having no `response_chunk` or having a special "no data" error code, or potentially including a "null" marker in a "success" chunk. the first option seems the easiest and most consistent.

**arnetheduck** 08:27
coming back to `status`, the general idea in most protocols is that you want the cost for a potential attacker to be at least as high as that on the node - a classic example of this is that the listener is typically silent until the initiator provides some information - in libp2p, there will be a protocol negotiation taking place early on, with cipher suites and network protocol version / capabilities etc - it's only after that negotiation has taken place that `status` becomes relevant

**dryajov** 14:26
off-topic, is there a telegram bridge for this channel?

**protolambda** 14:26
No, do we really need one?

**dryajov** 14:27
a few people stir away from discord

**dryajov** 14:27
I personally don't like it - just got a ping from Mikerah asking for it 🙂

**dryajov** 14:27
lets make one?

**protolambda** 14:29
If you've the work bandwidth to help set it up, yes. I can make one too, but not sure how quick I can launch that

**dryajov** 14:29
never set one up, no idea what it involves - do I need some special permissions for that?

**protolambda** 14:31
For discord I helped with the initial main bridge. Discord has a bot account token thing that things like matterbridge and teddy bridge software use to access the discord api as a bot user

**dryajov** 14:32
thanks! I'll poke around

**protolambda** 14:35
Lmk how that goes. If you give me some time I can do the set up too.

**dryajov** 14:36
yeah for sure, I don't think there is a rush, but we'd sure get more participation with a telegram bridge...


### 2019-12-19

**nishant0** 13:14
Hey <@203220829473996800> , yesterday you mentioned of an ethstats like interface to display all the nodes in the network. What data would you require for this ? We can get basic node informtation from their multiaddr/enr. If you wanted to know more about a node , we could use their status response. So we could evaluate how it is doing compared to the network,etc

**protolambda** 13:55
Updating zrnt to v0.9.3 first today, and will then open an issue for building ethstats, with requirements and existing work. Using the status response sounds like a good start

**protolambda** 23:11
<@!476250636548308992> Created an issue in the pm repo: https://github.com/ethereum/eth2.0-pm/issues/116


### 2019-12-20

**nishant0** 00:30
Great, thanks for creating this 👍

**arnetheduck** 10:51
https://github.com/ethereum/eth2.0-specs/pull/1549


### 2020-01-16

**jgm** 23:23
The p2p spec for `BeaconBlocksByRange` says:

Requests count beacon blocks from the peer starting from `start_slot` on the chain defined by `head_block_root (= hash_tree_root(SignedBeaconBlock.message))`

Should `head_block_root` be of any particular block, or can it be of any block on the chain?


### 2020-01-17

**protolambda** 00:01
<@!144468805697929216> The chain is define by genesis (implicit) to head (explicit). And then that api request type range-selects from that chain of blocks. Head can be after the range. But if before the end of the range, I don't think clients will give a stable answer, or if any at all. The spec does not require anything there (afaik). Could be no response, capped, or default to some later block in the subtree of your specified head. I would ask in the Prysm API discord chat if that's what you're working with.

**jgm** 00:11
Thanks for the response.  At current we (prysm) ignore this value when serving blocks, which is partly where the question came from.

> But if before the end of the range, I don't think clients will give a stable answer, or if any at all

This is the bit I was wondering about.  It's easy to give a head root of a block I already know, but that's not particularly helpful when the future blocks could fork.  If I have a lot of peers with the majority having the same finalized epoch and head root (from the `status` request) I'm okay, but if down to a single peer I guess I'll have to just trust its announced head root.


### 2020-01-25

**protolambda** 01:15
Everyone likes networking problems https://xkcd.com/2259/

**jgm** 09:51
I always found this one to be a good reminder: https://twitter.com/sarah_edo/status/712482904090128387


### 2020-01-27

**arnetheduck** 09:58
<@144468805697929216> if you want to make a correct request, `head_block_root` has to be a block that's not yet been finalized by the responding client - a safe bet is to use the head block root reported by the client in the `Status` message, and rerequest `Status` periodically (ie after an epoch of wall-clock time has passed)

**arnetheduck** 10:01
wall-clock, because finalization lags behind head by ~3 epochs, so if you receive a status message, the block root will remain valid for requests for that much time, but you want some safety margin to account for travel time and.. throttling 🙂


### 2020-01-31

**trent_vanepps** 20:15
hello lovely eth2 folks: 

Whiteblock just published a short summary of the gossipsub research we have been working on over the past few months. Many thanks to Raúl, <@!203220829473996800> and <@!291925846556540928> for the feedback along the way.

access the full report here: https://github.com/whiteblock/gossipsub-testing
Summary article: https://medium.com/whiteblock/testing-gossipsub-with-genesis-6f89e845b7c1
Discussion on our community forum: https://community.whiteblock.io/t/testing-gossipsub-with-genesis-the-results/81


### 2020-02-01

**protolambda** 17:37
<@!449019668296892420> <@!498009160982724610> <@!476250636548308992> How are you all doing the length prefixes in sync rpc, when doing compression?

When reading responses, the length of the compressed data seems pretty useless if you already read to EOF, and can decompress like a stream (by snappy-chunks internally), not requiring a lot of pre-allocation for the de-compression step. Meanwhile if you want to stream that into SSZ decoding, it would be super useful to have the actual message length known, to not have to buffer all data just to derive some list lengths from the scope during decoding.

When writing responses I also think it should be the length of the actual response data, not the length of the compressed data. You can more often than not compute the ssz-length from just the type, or some fast navigation around the ssz value (e.g. a list of fixed size elements: multiply length by element type size). For encoding the compressed length however, you need to buffer the full compressed data before being able to write it.

Can we solve that TODO point in the spec about length-prefix benefits, and clarify the "encoding dependent header" part? I think actual message length makes sense. Compressed length not so. Am I missing something? (FYI: I'm implementing a minimal RPC implementation in Go for testing and tooling purposes. Almost done, but blocked by this confusing bit).

**nishant0** 22:09
<@!203220829473996800> you don't actually have to read it till EOF, since the first byte is the length prefix of the incoming chunk, you can allocate the corresponding size in your buffer and only read the data till there

> For encoding the compressed length however, you need to buffer the full compressed data before being able to write it.
For decompressed data, you would still have to hold the serialized object in memory, no ? It doesn't seem like a big issue to me. Having the length prefix of the decompressed data does not make sense here

**protolambda** 22:10
Deserialization can be streamed if you already know the amount of the bytes you are about to read

**protolambda** 22:12
>  you don't actually have to read it till EOF,
Yes, but yet we do, as it is single stream per request/response, and spec says EOF otherwise is handled as failure

**protolambda** 22:13
And snappy has "frames", so you can stream the decompression

**protolambda** 22:14
So if I had the length known of the actual data, and read till EOF while decompressing on the fly, I stream responses directly into (in my case Golang, using zssz) data structures

**protolambda** 22:18
And by using that actual length instead, you can compress on the fly, and don't need to buffer the full compressed thing. Getting the byte-length of an ssz value should be super cheap to compute too in comparison

**nishant0** 23:24
> Yes, but yet we do, as it is single stream per request/response, and spec says EOF otherwise is handled as failure

On this part it is easy enough to check if this is an invalid request/response, according to the spec 

> If there are any length assertions for length N, it should read exactly N bytes from the stream, at which point an EOF should arise (no more bytes). Should this not be the case, it should be treated as a failure.

we would not need to hold the whole req/response chunk in the buffer, if it exceeds the expected length, we can mark it as a failure and move on

> So if I had the length known of the actual data, and read till EOF while decompressing on the fly, I stream responses directly into (in my case Golang, using zssz) data structures
> And by using that actual length instead, you can compress on the fly, and don't need to buffer the full compressed thing. 

I guess this might make sense if we were streaming large objects over the network, but with the largest objects being blocks ,if I am not wrong , this would have minimal gains. I would be interested to know what the other client teams thought on this


### 2020-02-03

**protolambda** 08:36
The choice really is: A) we prefix the length of the compressor output to then decompress and decode the chunk as whole. B) we prefix the length of the actual data, stream compression and decompression, stream encoding and decoding, except for calculation of the encoded size to write the prefix.

Prysm has implemented A. Others don't seem to have compression support yet (lighthouse has WIP PR, others just pull in snappy and don't seem to use the dependency). If chunks can be big, I like B better. If not, then stay with A.
Mostly worried that because we don't know what other types of chunks we will send as chunks, it may turn out to be a bad decision.
Maybe we can do an option C: length prefix for both the compressed as uncompressed chunk payload?
Or just commit to simplicity and current chunks. Hmmm


### 2020-02-04

**agemanning** 03:09
I believe originally we include the payload length prefix so that a receiver can read that exact number of bytes then drop the stream. If the length is too large we can drop the stream immediately. As it's stated in the spec, this isn't really necessary as a receiver can try and read `MAX_CHUNK_SIZE` then drop the stream once we hit that size. 
snappy compression prefixes the uncompressed length, so if I'm not mistaken, <@!203220829473996800> B suggestion is to simply remove the `encoding-dependent-header` for snappy compression. 
I don't see any issues with doing this. It saves us a bit of redundant information and allows streaming compression. We're happy to go down this path, although would like to hear others thoughts also

**protolambda** 09:14
Right, removing it for snappy is one thing to discuss. But I still like it for the actual ssz data length, as that enables streaming decoding of the chunk. Argument also being that writing it is much cheaper, as in most cases it can be calculated by just checking a few list lengths in the value. And we get that `ssz_snappy == compress(prefix ++ ssz contents)`, and still `ssz == prefix ++ ssz contents`. So everyone who already has ssz should be able to support snappy super easily

**protolambda** 09:40
If we're ok with reading the bytes of a chunk fully, then encoding the length of the compressor output is good. But Snappy has two modes: block and frame (streaming) mode. With the latter we could stream chunk contents, right into ssz decoder, right into the destination memory structure. With the modification that we need the ssz length to be known in advance

**protolambda** 09:43
Or we stick to fully reading the compressor output bytes, decoding it as a block, then decoding the output buffer into memory. But that means we'll have 3 copies (assuming snappy is not too effective) of the chunk in memory. Fine if we don't plan for big chunks, but not pretty

**zahary.** 09:55
The reason we used the wording "encoding dependent header" was exactly due to snappy, which can provide the length of the SSZ payload. This makes the use of length prefix at the chunk level optional and thus encoding-dependent. 

Right now, we just need to specify what would be the concrete snappy scheme being used (block vs frames).

**protolambda** 09:59
Right, but if we use frames we can't know the full eth2 rpc chunk chunk length in advance, so no streaming if we changed status quo to use frames

**zahary.** 10:18
The snappy framing format is described like this:

https://github.com/google/snappy/blob/master/framing_format.txt
> 1. General structure
> 
> The file consists solely of chunks, lying back-to-back with no padding in between. Each chunk consists first a single byte of chunk identifier, then a three-byte little-endian length of the chunk in bytes (from 0 to 16777215, inclusive), and then the data if any. The four bytes of chunk header is not counted in the data length.
> 
> The different chunk types are listed below. The first chunk must always be the stream identifier chunk (see section 4.1, below). The stream ends when the file ends -- there is no explicit end-of-file marker.

So, each frame has a built-in length prefix and we can perhaps extend the format with a single bit indicating that a particular frame is the last one. You would find the end of the chunk by consuming all snappy frames

**protolambda** 13:23
That's not exactly what I was asking/looking for, but thanks <@!553610810652622860>

**protolambda** 13:24
I made this PR with a proposal, and an updated networking doc that explains it best: https://github.com/ethereum/eth2.0-specs/pull/1606
Please review if you are interested in compression on RPC. Regular uncompressed ssz rpc is still the same.


### 2020-02-07

**ralexstokes** 00:58
double-checking: for `mainnet`, we can have multiple types of public keys (according to what `noise` supports), rather than just `secp256k1` right? looking at this line in the network guide: `The compressed secp256k1 publickey, 33 bytes (secp256k1 field).` under ENR structure

**ralexstokes** 01:10
actually looks like this was settled here: https://github.com/ethereum/eth2.0-specs/pull/1607


### 2020-02-08

**arnetheduck** 17:44
regarding gossip topics: when we perform a hard fork, it may (likely) happen that broadcast messages become incompatible. also, more generally, it would be nice to be able to subscribe to a specific eth2 network without having to listen to all of them (ie etc vs eth).. a natural way to do this is to introduce `state.fork.current_version` in the topic - but - which state should this be? there's a few candidates:
* head - always use whatever fork is newest, same as in the status message - problem: how to encode messages referring to old forks, like slashings?
* close-to-data-published: for blocks, obiously the corresponding state, but for slashings, there are multiple states involved potentially (?)
* something else?

**trent_vanepps** 22:07
<@!449019668296892420> is this at all aligned with EIP 1344?

https://github.com/ethereum/EIPs/blob/master/EIPS/eip-1344.md


### 2020-02-09

**arnetheduck** 19:35
<@!420951281910284289> no, that eip is about a VM opcode for getting the chain id - this pr is about using the fork version, whose contents haven't been specified, in broadcasts. I don't remember the rationale for the `fork` layout - it has crossed my mind that there would be benefits to aligning it with eth1 and/or providing guidelines for its contents


### 2020-02-13

**wemeetagain** 04:38
It looks like gossip messages can have multiple topicIDs. Is anyone else doing any special handling on gossip with multiple topicIDs?

**protolambda** 04:42
Either gracefully process for each topic, or discard (with an error log) to catch accidental multiple topic IDs


### 2020-02-17

**arnetheduck** 08:15
hey <@!476250636548308992> <@!399309815517544451> - were you perhaps able to pull some snappy compression statistics from your network?

**arnetheduck** 09:08
https://github.com/ethereum/eth2.0-specs/pull/1624 - WIP PR for the gossip topic issue above

**nishant0** 09:18
afaik we dont have any explicit statistics on it, <@!399309815517544451> might have a better idea regarding this

**nishant0** 09:50
for the PR above 
> Gossipsub peers are separate from the ETH2 RPC protocol, and thus cannot
> rely on the application-level Status negotiation to establish if
> they're on the same network.

Unless I am missing something, will there ever be a situation where our peers from eth2 rpc will be different from our gossip peers ?

**arnetheduck** 10:19
they are separate protocols, you can ostensibly create a peer that does only gossip for example. also, the application-level negotiation of `Status` happens separately from gossipsub - the flow is such that you generally shouldn't have to wait for RPC to connect to gossip

**arnetheduck** 10:20
in fact, to implement a correct sync protocol, you should start collecting gossip attestations/blocks before you start requesting blocks - this makes it easier to avoid some race conditions that would otherwise require more complex logic to deal with

**nishant0** 10:46
fair enough that makes sense

**nishant0** 10:47
also I can see that there would be a subset of peers that only want to participate in gossip and not rpc

**jgm** 13:05
What is the chain ID equivalent here? Or are we assuming no overlap on fork versions (which seems brave)

**arnetheduck** 15:57
hoping for non-overlapping chain id's is equally brave

**arnetheduck** 16:02
but in general, I haven't seen much rationale around the fork version design or any recommendations for typical uses (ie forking) - one could in theory separate versions of the same "socially agreed" chain (ETH hard forks) and the same version of different chains (ETH vs ETC), but the distinction is somewhat fuzzy - one would encode the ruleset, the other the social bit, maybe, but it's questionable whether that's a meaningful distinction

**jgm** 18:52
> hoping for non-overlapping chain id's is equally brave

I would say the difference is that setting a chain ID is a one-off activity that takes place at the time of the split and creates a separate domain that can be relatively easily tracked external to the protocol.  Keeping track of all fork versions across all products that share a similar root would be an on-going problem that would need to be revisited each time a chain went ahead with a fork.

**jgm** 18:52
Agree that there is not a lot out there in terms of the forking process, however.


### 2020-02-20

**.fjl** 20:34
<@144468805697929216> that's what forkID is for in the eth1 network protocol

**.fjl** 20:35
(Referring to 'keeping track of all fork versions across...')


### 2020-02-25

**mratsim** 13:24
<@!291925846556540928> The networking call will be this week or next week

**ralexstokes** 16:48
<@!570268431522201601> if you look over in <#598292067260825641> danny says he is thinking to put the networking call _next_ week

**mratsim** 19:03
but he said that last week 😉


### 2020-02-27

**ralexstokes** 02:12
until we have topic advertisement in discv5, it seems like it could be challenging to find some attestation subnets (esp. if i have poor connectivity) -- has anyone seen this become an issue in practice?

**ralexstokes** 02:13
as i'm interpreting it now, it seems that i will just have to walk the discv5 DHT until i find enough nodes/ENRs to give me pointers to nodes on all the subnets

**agemanning** 02:29
Haven't seen issue in practice yet. But this is why nodes with validators should be randomly subscribed to topics and also the topics they need. We are giving ourselves an epoch in advance to search for peers on subnets. 
I'm going to attempt to randomly search for peers rather than crawl and see how that goes. 
I might add a special search that can specify an ENR predicate which only counts peers in a query if the predicate is satisfied. In effect it will crawl the DHT until enough peers are found, but this could take a while depending on your UDP packet  timeout.

**agemanning** 02:30
I hear there is progress on the topic research, so we might not have to wait long for topics

**arnetheduck** 11:15
our "workaround" for now is to subscribe to _all_ topics 😉

**djrtwo** 13:24
I believe prysm is using that "workaround" too...
That will become unsustainable quickly

**terencechain** 13:29
That's correct. The biggest bottleneck of this "workaround" is having to verify signatures of all unaggregated atts

**djrtwo** 13:30
interesting to know CPU gets you before bandwidth

**nishant0** 13:30
It can cause large spikes in CPU usage

**nishant0** 13:30
especially in periods without finality

**nishant0** 13:31
when you have a lot of attestations flying around


### 2020-02-29

**protolambda** 02:47
FYI: updated Rumor REPL with bugfixes: using a lexer to parse string arguments properly, and re-initializing some background things to work around Cobra (cli library) not supporting resetting flags to defaults (i.e. previously, after --tcp=9001, it defaulted to 9001 instead)

**Deleted User** 19:10
btw. When is the next networking call?

**djrtwo** 21:49
Wednesday 1pm UTC.  Will post info about it today


### 2020-03-04

**protolambda** 12:39
Some of us are watching an eth2 talk now, should end right in time for the call, but we may still start a few minutes late.

**mpetrunic** 12:39
We have the room at ethcc, waiting for instructions to get to room

**protolambda** 12:40
At 2pm already? <@545555441518772225>

**mpetrunic** 12:41
oh heck, no 3pm.I thought call is at 3pm 😞

**mpetrunic** 12:42
damm those timezones

**protolambda** 12:42
I mean, happy to use it for co-working after call.

**mpetrunic** 12:43
I guess its too late to move the call now

**nicolasliochon** 12:44
Anyplace we can go for the talk?

**nicolasliochon** 12:45
/talk/call

**protolambda** 12:46
I'm thinking we could try go to floor 4 or up, see if it's quiet there

**djrtwo** 12:54
zoom https://ethereumfoundation.zoom.us/j/332459229

**protolambda** 12:55
We're going downstairs instead

**protolambda** 12:56
For those at ethcc

**djrtwo** 13:01
cool

**dryajov** 16:02
<@!203220829473996800> and I put this testing strategy together - https://gist.github.com/dryajov/91300c9c02fc48a1c0ff29708e562369

**dryajov** 16:02
feedback welcome

**dryajov** 16:52
Just to clarify, this can be scripted over <@203220829473996800> rumor tool, which makes this testing pretty convenient

**dryajov** 16:52
https://github.com/protolambda/rumor


### 2020-03-05

**agemanning** 12:57
Hey all. Wondering what others are using to check for peer liveness? 
Libp2p has a ping protocol, but it's not spec'd for eth2. We were using that but are thinking of potentially using STATUS to act as the ping. 
Curious what others are using?

**arnetheduck** 12:59
technically, if you're gossiping with the peer, can't you make an assumption about traffic / bytes on wire and some timeout?

**agemanning** 13:01
Sure. But couldn't we have peers that are not on any of our subscribed topics, so won't receive traffic?

**agemanning** 13:01
I guess we should get at least get gossip on the main channels

**jgm** 13:02
Prysm fetches status from all connected peers periodically, and drops them if they don't respond

**dryajov** 13:03
That's actually a bit of a problem in libp2p, there is no way of actively detect dead peers, as <@498009160982724610> has noted. Status could work, but it might be too heavy for that.

**agemanning** 13:03
^ I was thinking this. 
Also we haven't really discussed the option of peers supporting gossip and not rpc

**dryajov** 13:04
One way of doing it, is to have a ping when the peer has been silent for some time in order to not to spam the peer too heavyly

**agemanning** 13:04
Yeah, so the question becomes, do we use a seperate protocol, or try use one of the ones we have specd

**dryajov** 13:06
I think a separate protocol is more flexible, how heavy is the status message and do you have to send it periodically, if yes then that could work

**dryajov** 13:06
If not, I'd say it probably end up being too chatty

**jgm** 13:07
Fetching status periodically is useful for us as we use the information from it to decide who to sync against if we fall behind.  And if a fork occurred we would use it to drop peers that are on a different fork

**agemanning** 13:08
How often do you status? Is it a fixed time or dependent on some peer heuristic?

**jgm** 13:12
*Think* it's twice an epoch but not 100% on that

**agemanning** 13:13
Yeah cool thanks. I think I'll adopt this approach for the time being, unless we decide to do a ping-like protocol


### 2020-03-15

**protolambda** 01:39
*super experimental*: a python wrapper around Rumor, to script network programs elegantly: https://github.com/protolambda/pyrum

**protolambda** 01:40
Plan is to improve Rumor with more functionality and better field-logging (less data in the message, more as log fields), and then write tests in python.

**protolambda** 01:42
Still undecided for the client<>test setup approach. We probably need to restart a client for each serious test. Suggestions welcome.

**djrtwo** 22:43
Thoughts on methods for seeding client with state and data (blocks, attestations, etc)?
Or do you anticipate just using a start-with-genesis-state feature on the client and seeding relevant info the client via Rumor and normal network operations

**protolambda** 22:48
The latter sounds better, avoiding special testing API requirements after already running a client would be good. The newer eth1 clients liked that as approach.

**protolambda** 22:50
Another thing; I'm adding a background feature to Rumor soon so that tasks can truely run concurrently, managed with async from the python script.


### 2020-03-16

**arnetheduck** 07:19
regarding testing, I remember the libp2p folks presented a "generic" distributed systems test framework - anyone looked into that? just like we have a state transition conformance test, we'd love to see one for libp2p and one for the eth2 messages

**arnetheduck** 07:24
seeding is fine to a certain extent, though we might have to keep some data external (ie validator key etc) - for example, can test that gossip doesn't spread junk but other things are a bit more fishy: if a block was gossiped, is the client obliged to respond to a block request? kind of not really, but "good" clients will.. it would be interesting to have some stress tests in there as well - for example "servers" that misbehave when answering to requests: send unexpected blocks as responses etc

**arnetheduck** 07:25
specially the latter part is interesting because the clients we develop are unlikely to have these "features" of spreading misinformation, so having a dedicated bad actor would be good

**Deleted User** 10:47
You mean a chaos monkey

**tersec** 13:13
metaphorically maybe -- my understanding is that the original namesake mostly turned on/off systems/networks/etc (I could be totally wrong on this), but that it would help to have a way of testing empirically the extent to which eth2 is defensible from something closer to byzantine threats

**Deleted User** 13:14
The thing is having a "skynet": Multiple agents deployed around the testnet, that mostly behave normal, but would send RPC calls to a central to get scripted actions (their "battle orders")

**tersec** 13:14
I'm thinking those BT clients which provide false hashes for blocks to try to sabotage torrents

**Deleted User** 13:16
The scripted actions being orchestrated attacks. Once it is learned how to do the attacks, the next phase is randomizing them.

**Deleted User** 13:17
_Rumor_ to be seen as a T-800 😎

**tersec** 13:20
That seems reasonable

**Deleted User** 13:24
Rumor is perfect, so the only enhancement to add it is the ability to HTTP query a central (so we don't need to open for them an extra listening port) to receive its "battle orders" (I don't know what's the term in english 🇬🇧 )

**Deleted User** 13:25
I should do that instead of posting "it would be nice" messages 😓

**tersec** 13:25
"order of battle"

**tersec** 13:26
(it must be a relatively literal translation from some other language -- it doesn't come across as idiomatic in English IMO)

**pipermerriam** 13:31
<@203220829473996800> for the python bindings I highly recommend porting to use trio over asyncio

**protolambda** 17:48
It worked fine so far, does trio have any particular feature that asyncio doesn't provide? I know Trinity switched, but unclear why. I just need simple awaits to work mostly. And pyrum reads/writes from rumor using asyncio subprocess. <@364458974906548225>

**protolambda** 17:49
The idea is to keep the python layer thin. Just provide elegant async scripting. And do concurrent networking in rumor (Go, with all the upstream libp2p and dv5 libraries)


### 2020-03-17

**ralexstokes** 22:00
aiui the findings w/ trinity have essentially been that "`asyncio` doesn't scale" as your use case gets more complex

**ralexstokes** 22:00
if you notice having issues w/ getting `pyrum` to do what you want then i'd consider looking at `trio`

**ralexstokes** 22:01
it is basically the Go concurrency model written in python

**protolambda** 22:01
So far it has been very elegant to work with asyncio, since we move all true concurrency to Rumor anyway.

**ralexstokes** 22:01
and when i say "doesn't scale" what i mean in particular is issues w/ cancellations actually doing the cancelling

**ralexstokes** 22:02
great -- but `trio` is at least worth being aware of

**protolambda** 22:02
You mean, futures not completing? Or not being able to stop a future?

**protolambda** 22:04
At this point Pyrum is small enough to rewrite it in an hour or two if you've the right idea (knowing what it does now, why it works), I'm not too worried, but will keep an eye out for trio if we have tests with flaky async behavior

**ralexstokes** 22:11
i think a little of both but other trinity team members have more direct experience w/ it

**ralexstokes** 22:11
yeah sounds good

**ralexstokes** 22:12
the other thing to be aware of is that you can't mix usage of `asyncio` and `trio` in the same process


### 2020-03-19

**agemanning** 23:50
Hey all. We're chasing at building something that solves this: https://github.com/ethereum/eth2.0-specs/issues/1637

A related issue, is that currently we haven't specified a ping protcol in libp2p. I.e to check peer liveness. We could use STATUS messages to check peer liveness. Adding the subnet bitfield to STATUS messages breaks backwards compatibility, but is one way to go, as it gives us peer's subnet bitfields regularly.

Another solution would be to add a discv5-like PING protocol to our RPC. This would be another method that just sends our ENR seq number to a peer to check its liveness. The peer responds with their seq number. If the seq number is higher than what we know about we have a method to request the ENR. This approach gives us access to all peers ENR's in the case that we want to add further fields, not just the subnet bitfields to ENRs to access in our clients.

I'm chasing people's preference on which way to go, before we start building this. Or alternative solutions.


### 2020-03-20

**djrtwo** 01:14
On the networking call, we figured there might be other items in the future that we want to exchange on a regular interval. A general ping with a light payload seems reasonable. Do we want it to just be a general sequence number about the full payload (decouple from ENR) or have enr seq number as one piece of the (potentially bigger) ping payload

**nishant0** 02:23
I would actually prefer 2, that we request for a peer's ENR if the remote peer dials us. This allows us to keep track of all the peers that are connected to us in our dht, otherwise there will always be a gap between , peers from discovery and those that we are connected to through tcp. Although one caveat is we would have two rounds of serialization 
enr -> rlp -> ssz -> 

But i would assume that we wouldnt be doing this too often, so shouldn't be too much of an issue

**agemanning** 02:58
@nishant as long as we get the Enr somehow, we can add connected peers to the local node routing table. However, I don't think we can assume all connected peers are in the DHT. We could have 17 peers which all exist in the same bucket and a bucket can only contain 16 peers, so 1 peer wouldn't be in our routing table in this instance. 

To be clear. Your preference is for another RPC method? What are your thoughts about a ping like method with one that can then get Enrs and other info?

**nishant0** 03:30
Yeap that is correct, it would be another RPC like ping method to retrieve ENRs etc. For dynamic subnets, there are some issues on how to appropriately account for subnets registered by  peers from inbound connections. Having this would help mitigate that at least

**agemanning** 03:56
Awesome, I'll see what others think then draft something up

**jgm** 07:44
What should a beacon node do if it receives an attestation for a subnet to which it isn't subscribed (this would be direct from a local validator, rather than over the network)?

**agemanning** 07:50
It should still publish it. Gossipsub has a collection of peers called a "fanout". So even if we are not subscribed to a topic we can still publish, which works provided some of our connected peers are on the subnet. The node should log a warning in this case I imagine

**jgm** 08:00
Thanks.  Is fanout multi-hop?  Say I'm only connected to a single peer, and neither of us are connected to a given attestation subnet (but my peer in turn has peers that are), could I still broadcast the message and expect it to reach the subscribers?

**agemanning** 08:09
Nope. That peer won't be in your fanout, so you won't send it to that peer


### 2020-03-23

**jonny.derp** 20:52
Question about the networking spec with respect to peer reputation.  I believe it is only mentioned twice in the networking spec and seems to be limited to req/resp section:
            https://github.com/ethereum/eth2.0-specs/blob/master/specs/phase0/p2p-interface.md#responding-side

https://github.com/ethereum/eth2.0-specs/blob/master/specs/phase0/p2p-interface.md#reqresp-interaction

Are there plans to add more provide more guidance on how clients should track peer reputation?

**jonny.derp** 20:54
As a follow-up question, I'm curious what additional logic client teams have included already to discourage peers that are behaving badly.

**jgm** 22:36
Prysm doesn't have peer reputation _per se_, but for any single run of a beacon node it will keep track of incorrect fork versions, failure to connect properly _etc._ and can mark peers as bad when they trip a counter.  The beacon node will then refuse to connect to the peer, and refuse connections from the peer (well, it will disconnect any connections it finds to said peers because libp2p doesn't ask us before it does its thing).  The "peer badness" ticks down over time, to give bad peers a chance in case they sort themselves out.

**agemanning** 22:56
I think any reputation system will be quite subjective and implementations are free to build whatever system they like. I'm not sure we should  specify a system in the spec. I think it's safe to drop peers that don't conform with the specification (don't abide by the MUST's)

**jonny.derp** 22:59
> I think any reputation system will be quite subjective and implementations are free to build whatever system they like. 

<@498009160982724610> thanks.  With that in mind,  should we remove the to references to peer reputation that is in the spec?

**agemanning** 23:04
I see your point, it's not referenced anywhere else. I think originally it was put in there as a hint that it might be a good idea to use these events if a reputation system was built for a client. If someone opened a PR to remove the two references, I wouldn't be opposed.

**jonny.derp** 23:08
> I think it's safe to drop peers that don't conform with the specification (don't abide by the MUST's)
<@498009160982724610> I'm trying to think through how this rule of thumb will affect light clients.  Will they be able to follow all the MUST's?  What gossip channels will they participate in?

**jonny.derp** 23:08
Curious if you or others have some insight

**agemanning** 23:11
Tbh I haven't thought through light clients entirely. But if they don't/can't  abide by the MUSTs we would need to modify the spec. I imagine they would only need to subscribe mainly to the block publishing channel (assuming they are not validating). Although many people here have been thinking through light clients and will have better answers than me

**jonny.derp** 23:26
I *think* light clients would be incapable of implementing all of the req/res messages.  If so, should they only advertise the messages they can   implement (maybe just status and goodbye)?  Will nodes refuse to connect with them if they don't implement all of the req/res methods? Furthermore, that would essentially make it trivial to tell the difference between nodes and light clients.  Which, in some ways, would be unfortunate bc in the future...large numbers of light clients (I imagine) would help make it more difficult to find and possibly DoS validating nodes.  Maybe it's something worth bringing up in the next networking meeting if there is time.  I'm sure someone has thought thru this (I certainly haven't) and I'd love to hear from them as well.

**agemanning** 23:28
Yep, there have been a few discussions about allowing nodes to support gossipsub but not support the RPC entirely. This hasn't made the spec yet however.

**jonny.derp** 23:29
> Yep, there has been a few discussions about allowing nodes to support gossipsub but not support the RPC entirely. This hasn't made the spec yet however.
<@498009160982724610> cool...maybe I'll bring it up the question in the meeting


### 2020-03-24

**ralexstokes** 01:15
yeah just to chime in here i'd think whatever a light client ultimately does is not super related to the "beacon full node" networking spec

**ralexstokes** 01:15
for example, we would want a way to move headers around for bandwidth efficiency and there is no way to do that w/ this spec ( 😦 )

**jonny.derp** 01:36
> yeah just to chime in here i'd think whatever a light client ultimately does is not super related to the "beacon full node" networking spec
<@539495253418180618> 

It does have something to do with it if we are saying that nodes should drop peers that don't implement all the req/res messages.

**jonny.derp** 01:37
Even if it isn't said...there should be some clarity on how full nodes treat light clients

**jonny.derp** 01:40
In other words, all beacon node implementations should treat light clients the same.

**protolambda** 02:08
We can discuss this during the network call. Lightclients require more network changes as Alex said, but I do think we can adapt the spec to be a little more clear about current expectations. Also for tooling and other users who may just connect to nodes already for various purposes.

**jonny.derp** 02:13
> We can discuss this during the network call. Lightclients require more network changes as Alex said, but I do think we can adapt the spec to be a little more clear about current expectations. Also for tooling and other users who may just connect to nodes already for various purposes.
<@203220829473996800> 
Totally understand what you guys are saying.  The additional clarity would be super helpful to have.  I'll add a comment to discuss for the next call.  Thanks everyone

**ralexstokes** 02:58
and to be precise, a good outcome here is that you can't (readily) distinguish a light peer from a full peer -- this would help us avoid the situation on eth1 where there are basically no light client servers

**jonny.derp** 03:03
> and to be precise, a good outcome here is that you can't (readily) distinguish a light peer from a full peer -- this would help us avoid the situation on eth1 where there are basically no light client servers
<@539495253418180618> 

Ok interesting.  So in order to make them indistinguishable they would need to implement all the req/resp messages, right?  How do u see this working?

**ralexstokes** 03:14
yeah so like if `eth` and `les` subprotocols were union'd

**ralexstokes** 03:14
but then you are correct you can't drop a peer bc they don't have a capability you are after

**ralexstokes** 03:14
its a different trade off to make w/ _different_ implications on peer reputation strategies

**m.kalinin** 13:39
Probably someone has already mentioned that but light client couldn't participate in any gossip topics due to lack of resources to check all the validity conditions. Honest light client will never propagate a block. Thus, there are two options for them, listen to gossipsub topic and doesn't participate in dissemination or use req/resp to request blocks. The latter is inconvenient, the former weakens BFT properties of the mesh.


### 2020-03-25

**benjaminion** 14:24
My call notes here: https://hackmd.io/@benjaminion/rkEn7C_88

**benjaminion** 14:24
Please lmk or edit directly if any typos/inaccuracies 😄

**djrtwo** 16:13
thanks ben! notes look great

**djrtwo** 16:17
(unlisted) link to networking call -- https://youtu.be/F6c6BJ285Mc
[cc <@!491624610215886849> ]

**pawandhananjay** 16:18
Thanks <@291925846556540928>

**terencechain** 16:19
I want to clarify the language here for verifying a gossip'ed block

**terencechain** 16:19
> The proposer signature, signed_beacon_block.signature, is valid

**terencechain** 16:20
The proposer index is not in play right? (ie it doesn't have to be the correct proposer index corresponding to the slot of the block)

**djrtwo** 16:21
we've added a  condition in `v011x` to be released asap. first, we check that the proposer index is correct wrt expected shuffling (and if we can't immediately tell, we MAY queue the block as we go calculate shuffling)

https://github.com/ethereum/eth2.0-specs/blob/v011x/specs/phase0/p2p-interface.md#global-topics

**terencechain** 16:21
Ahh ok thanks. I thought that was weird. Glad I asked

**djrtwo** 16:21
This ensures that we don't have a size N-1 DoS vector at each slot (for non-assigned proposers)

**raulj** 17:26
Hey <@!291925846556540928> pre-genesis, should we be skipping the eth2 enrforkID verification checks?

**raulj** 17:27
doesnt make sense to have to wait till chainstart to find and connect to peers

**djrtwo** 17:27
ah, yes we talked about this a little on a previous call but didn't address it in the spec. We do need an allowance to find peers prior to genesis...

**djrtwo** 17:28
we can bypass forkid.. could also potentially use the deposit contract address, but that doesn't map well to non-eth1 started eth2 chains

**raulj** 17:29
the bypass would work for us for now

**djrtwo** 17:30
it's fine today, but might make it hard to find (good) peers when starting up testnets and things after we start mainnet

**djrtwo** 17:30
working on a couple of networking PRs right now. I'll come back to this shortly

**paulhauner** 23:36
> we've added a  condition in `v011x` to be released asap. first, we check that the proposer index is correct wrt expected shuffling (and if we can't immediately tell, we MAY queue the block as we go calculate shuffling)
> 
> https://github.com/ethereum/eth2.0-specs/blob/v011x/specs/phase0/p2p-interface.md#global-topics
<@!291925846556540928> I would have thought it sensible to verify the signature, _then_ verify that the proposer index is correct for the shuffling. That way we're protected against random people (i.e., not deposited validators) from causing us to load some obscure state from disk and process a bunch of skip slots.


### 2020-03-26

**djrtwo** 17:19
I see
that's why I added the "MAY queue" to assess the shuffling instead of MUST. This leaves the client able to make a decision on if it's worth investigating (e.g. might be if just a singular instance, but might not be if you just got flooded with weird looking fork blocks). 

But I see your point, limiting scope of attack to a reduced set (validators) does  seem like the right way to go. 

A malicious set of validators could then attempt to DoS you with N blocks. You would verify the sigs and then if you decided to go investigate the past states, it would be costly but these messages wouldn't make it far in the gossip. I think "MAY queue" is still correct here to reduce the required workload when under this type of attack because otherwise, a set of N validators has an N-1 allowance per slot to get you to lookup past states.

**paulhauner** 22:59
> I think "MAY queue" is still correct here to reduce the required workload when under this type of attack because otherwise, a set of N validators has an N-1 allowance per slot to get you to lookup past states.
<@!291925846556540928> so the MAY here means that we don't necessarily have to check the shuffling before gossiping? Or do you queue, check shuffling then publish?

**djrtwo** 22:59
MAY is in reference to queuing and coming back to it for potential gossip

**djrtwo** 22:59
otherwise the condition would fail and you drop

**djrtwo** 23:00
Gives optionality in investigating some weird fork blocks but not requiring to do it for all

**djrtwo** 23:00
Especially considering a cartel of N validators have an allowance of at least N-1 valid looking sigs per slot

**paulhauner** 23:07
Cool, thanks. What's a valid-looking sig?

**paulhauner** 23:08
Oh a signature for a slot where you're not a proposer?

**djrtwo** 23:15
yeah sorry, a block made by some random validator

**djrtwo** 23:15
beacuse slashing is making two of those blocks per slot, anyone not assigned to a slot can make a block with a valid sig

**djrtwo** 23:16
you could then point to some old block (say last epoch or the one before) as the parent even if the resulting shuffling doesn't dictate that that validator is the proposer at the slot on that fork

**djrtwo** 23:16
but you'd have to go dig it up to know for sure

**paulhauner** 23:16
i feel you, this is what my nightmares consist of 😛

**paulhauner** 23:16
"noooo reading old states from the database"

**djrtwo** 23:17
yup.

**paulhauner** 23:17
such slow, many allocation

**djrtwo** 23:18
if you locally are seeing tons of attestations on some good looking blocks, might not be worth your time

Or if you only see one of these come in from time to time, might be worth your time

but if you get a ton (especially for same slot), red flag, dos, drop most of them


### 2020-03-27

**protolambda** 15:17
<@539495253418180618> I refactored pyrum to use trio after giving it another look, hope you like it :)

**ralexstokes** 15:54
Nice, I’ll take a look; we definitely have some trio fans on the python team (me included :))


### 2020-03-31

**raulj** 15:51
Hey <@!291925846556540928> , pre-genesis, we dont validate the fork digest portion of the ENR when connecting to peers

**raulj** 15:51
However, after genesis is reached, seems like we'll have to modify our ENR and basically resubscribe to all gossip topics, re-validating all our peers

**raulj** 15:52
seems really brutal, is there a better approach here?

**raulj** 15:52
it basically seems the same as not peering at all until genesis, because we'll have to find new peers anyways

**djrtwo** 16:14
> seems like we'll have to modify our ENR and basically resubscribe to all gossip topics
I see you'd have to mod the ENR, but why need to resubscribe to all topics?

**nishant0** 16:15
We would have a different fork digest now

**nishant0** 16:16
due to there being a different genesis validator root 
instead of `0x00000000`

**djrtwo** 16:16
Right, I understand the ENR churn, but I don't understand why resubscribing the topics

**djrtwo** 16:16
Also, remember that genesis happens 24-48 hours after the genesis state is known

**nishant0** 16:17
aren't topics now 
```
/eth2/fork-digest/topic/encoding
```
?

**djrtwo** 16:18
yup, missed that

**djrtwo** 16:18
hmm, so you would need to do your subscriptions at the point of knowing the genesis, but you wouldn't need to get new peers

**djrtwo** 16:19
and again, with  at least 24 hours of leadtime

**djrtwo** 16:19
do you estimate this is a problem?

**nishant0** 16:21
you would need to re-validate all your peers though to ensure their fork-digest is the same as yours and  and so on, although 48 hours technically should be fine in this case. Although there might be some peer churn from this

**djrtwo** 16:23
got it. mgiht be reason to put fork_digest in MetaData so that it can naturally be fixed with pings instead of having to go to ENR

**djrtwo** 16:24
We still need to come up with a solution to pre-genesis peer finding so maybe what we decide here might inform this corner case.

**djrtwo** 16:24
I'll make an issue to make sure we prioritize this

**nishant0** 16:25
great, thanks for that

**djrtwo** 16:25
thank you!

**djrtwo** 16:37
https://github.com/ethereum/eth2.0-specs/issues/1700


### 2020-04-02

**arnetheduck** 09:25
speaking of genesis, `GENESIS_FORK_VERSION` seems like a value for mainnet - should we use the same for testnets and should we have it in the spec so strongly (what if I want to launch a private chain?)

**protolambda** 10:08
Between these spec config values there's definitely varying degrees of ideal flexibility in a client. But breaking up the config, or making every config value super dynamic, doesn't feel right either. Open for suggestions here. And yes, for testnets it's better to use alternative forkversions


### 2020-04-07

**nishant0** 00:12
hey I just wanted to clarify this in 
https://github.com/ethereum/eth2.0-specs/blob/dev/specs/phase0/p2p-interface.md#global-topics
```
The block is proposed by the expected proposer_index for the block's slot in the context of the current shuffling (defined by parent_root/slot). If the proposer_index cannot immediately be verified against the expected shuffling, the block MAY be queued for later processing while proposers for the block's branch are calculated.
```
For this do we require that we have each block's parent saved and processed before processing the current block. Or do we just need to simply verify that the block is valid according to the current shuffling ?


### 2020-04-10

**raulj** 20:07
Hey <@!291925846556540928> are NOISE handshakes something we must support by default? we want to restart our testnet ASAP but theres a bug in libp2p-noise we are still investigating. would it be possible to enable it in-flight once the testnet is running?

**djrtwo** 20:11
The way libp2p protocols work is that you should be able to upgrade in-flight without any issue

Main problem will be that other clients wont support an alternative so if they join the net, they'll fail to connect to any non-noise supporting node

**djrtwo** 20:11
The infliggt upgrade of a libp2p protocol might be interesting to test anyway...

**djrtwo** 20:12
So the upgraded nodes would support noise and the original protocol with a priority with noise. That way new nodes would choose to speak noise and new nodes talking to old nodes would fallback to the original protocl

**djrtwo** 20:13
And by original protocol, Im assuming secio. That correct?

**djrtwo** 20:16
So to be clear, for prysm to be an effective testnet for other clients to test against, you'll need the majority of nodes to upgrade and support noise. Otherwise, these external clients will have trouble finding nodes they can speak with

**raulj** 20:16
correct

**raulj** 20:17
Sounds good, good to know that we should be able to upgrade in-flight

**raulj** 20:17
as long as the fallback works


### 2020-04-28

**donschoe** 09:11
Hi everyone, please convince me why ENR is a good idea. From an operational perspective, it only has downsides and wiring two nodes is more complicated than ever. I want to learn more about the design decision to adapt ENR for ETH2.

**agemanning** 10:39
Is the main issue that you can't manually edit them by hand and read their default base64 encoding via eyeballing them?

**agemanning** 10:39
Perhaps <@194432762315407360> has some strong opinions here

**donschoe** 10:41
Issues:
- ENR does not allow to see the IP/Port without 3rd party tooling
- ENR does not allow to modify IP/Port or issue a new ENR without going through the client
- Clients can update ENR at will which invalidates old ENR (apparently?)
- Clients are unable to get public IP or lack of system knowledge to select proper IP

**donschoe** 10:43
I've read EIP 778 but cannot seem to undersand what the strong benefit of ENR is compared to the flexible multiaddress format from the operations perspective. I understand there might be benefits from the client developer perspective. I want to learn more about that.

**mpetrunic** 10:45
I was talking to cayman, we could deploy some website to decode, edit and encode enrs

**mpetrunic** 10:45
cc <@!534934855113506836> ^^

**donschoe** 10:46
> I was talking to cayman, we could deploy some website to decode, edit and encode enrs
<@!545555441518772225> that a nice idea, but it does not address the underlying issue. I want to understand _why_ ENR in first place.

**donschoe** 10:46
Also, can you easily edit an ENR? Doesn't that involve key management and signing?

**agemanning** 10:47
Sure. I won't waste your time with my opinions here. I'm sure <@194432762315407360> has thought about all of these in greater detail than myself. A few comments however:
1 - We could print the ENR like an ennode id if we wanted, (Everytime lighthouse prints an ENR we show the IP/PORT) but we could standardise this
2 - This is true. We can't just edit it, because they are signed. We need the key to edit, so a generic website wont be able to modify unless we have the key that generated it
3 - ENR's have a seq no, clients can keep the seq number if they want. If they increase it, then it signifies the enr has changed and the discv5 protocol knows to fetch an updated ENR. 
4 - This seems independent of the ENR. The ENR just stores IP/PORT and signs it... clients can use arbitrary technologies to discover their external IPs and update their ENRs. 

I'll leave the "why" question to <@!194432762315407360>

**mpetrunic** 10:53
> Also, can you easily edit an ENR? Doesn't that involve key management and signing?
<@!557201004060213248> Yeah but you can provide key if you wan't to change your enr to include public IP. I know it's not really safe, but it's cool until clients have better way to determine their public ip. But decoding on it's own should be useful as first step

**protolambda** 10:54
<@!557201004060213248> both my ZCLI and Rumor tools have commands to view ENR contents for debugging

**nishant0** 10:55
> 1 - We could print the ENR like an ennode id if we wanted, (Everytime lighthouse prints an ENR we show the IP/PORT) but we could standardise this
I think doing this will take a way a lot of the pain of trying to decode enrs

**donschoe** 11:00
> <@!557201004060213248> both my ZCLI and Rumor tools have commands to view ENR contents for debugging
<@!203220829473996800> Yes, I use the rust `enr-cli` but as I said, I still need a 3rd tool to verify my bootnode ENR to then just find out it's wrong and then being unable to change the IP easily.

**donschoe** 11:00
Having a multiaddress, I can just swap out the IP in my records

**donschoe** 11:01
So the problem is not only decoding but also encoding.

**donschoe** 11:01
So, wondering why we decided to use ENR in first place. There must be something 😉

**agemanning** 11:13
So ENR is not eth2 specific. ENR are required by the discv5 protocol. So we require them for peer discovery. When connected to a new peer we need it's ENR so it can participate discv5. There is a short FAQ which I'm sure you've read: https://github.com/ethereum/eth2.0-specs/blob/dev/specs/phase0/p2p-interface.md#what-is-the-difference-between-an-enr-and-a-multiaddr-and-why-are-we-using-enrs

I think your question is fundamentally why discv5 is using ENR's. I think there may be some history there with maybe some issues in previous discoveries in eth 1. <@!194432762315407360> will know best here. It seems sensible to me that having a signed record for peer identification could prevent various attacks, maybe sybil if the peer_ids are hard to achieve (I think <@194432762315407360> was looking into doing proof of work here).

**agemanning** 11:16
There is some relevant information here: https://github.com/ethereum/devp2p/blob/master/discv5/discv5-rationale.md

**agemanning** 11:17
" Signing records prevents any intermediary node from changing the content of a record. Any node's information is either available in the exact form it was published or not at all.  "

**donschoe** 11:28
Thanks, I'll dig through the discv5 rationale

**m.kalinin** 11:55
<@!557201004060213248> ENRs allows for distinguishing nodes by their capabilities during discovery state, without connecting and requesting the info about subprotocols that we used to have in Eth1. At the current design stage (until topic discovery is in production) ENRs are used by network participants to indicate the subnet they have joined to. These subnets are mostly synthetic atm and are used for attestation aggregation. Since Phase 1 these subnets will distinguish subnets on a shard basis, persistent committee (block producers) of particular shard will have to join to the subnet and update its ENRs to indicate that they are capable of serving data for particular shard.

What you're saying looks more like tooling issue rather than the issue with ENR itself. In Eth1 you're able to update TCP port, for example, and it has to be signed by the private key by discovery service, right? How big does it differ from ENRs signature and its seq number? Probably, we need better tooling here?

**m.kalinin** 12:00
IIRC, IP:PORT pair is tightly coupled with NodeId in Eth1 clients for the sake of DoS protection. We might want to do the same in Eth2 which would restrict updates of IP address in ENR.

**donschoe** 12:07
> What you're saying looks more like tooling issue rather than the issue with ENR itself. In Eth1 you're able to update TCP port, for example, and it has to be signed by the private key by discovery service, right? How big does it differ from ENRs signature and its seq number? Probably, we need better tooling here?
So, ideally, I don't even want to deal with ENR. From what I read this should be something internally not even visble to the end users and node operators.

**donschoe** 12:07
> IIRC, IP:PORT pair is tightly coupled with NodeId in Eth1 clients for the sake of DoS protection. We might want to do the same in Eth2 which would restrict updates of IP address in ENR.
Yes please 🙏

**donschoe** 12:07
Or, to put it nicely: As a node operator, I want to be able to connect to a node using their public key, ip, and port.

**donschoe** 12:08
👨‍💻

**m.kalinin** 12:16
It sounds like pretty reasonable feature request. It probably worth to file an issue.

**donschoe** 12:32
ok

**.fjl** 19:09
just saw this discussion now

**.fjl** 19:09
I think all the questions have already been answered here

**.fjl** 19:10
It's true, you cannot edit ENRs, or just type them in

**.fjl** 19:10
They're not meant for that

**.fjl** 19:11
Multiaddr and ENR are not directly comparable because they solve different problems

**.fjl** 19:12
ENR is a metadata container format. It's useful to have this format because it gives you all info you could ever need to make a connectivity decision.

**jonny.derp** 20:27
From the rationale portion of the networking spec.  

```
We assume that Eth 1.0 nodes will evolve to support discv5. By sharing the discovery network between Eth 1.0 and 2.0, we benefit from the additive effect on network size that enhances resilience and resistance against certain attacks, to which smaller networks are more vulnerable. It should also help light clients of both networks find nodes with specific capabilities.
```
Do we foresee any issues sharing a node table between eth1, eth2 and all the testnets?  My understanding was that topic discovery will not be ready for phase 0 and it seems like this could significantly slow down the search for peers within specific attestation subnets.


### 2020-04-29

**jonny.derp** 00:57
created an issue after talking to <@!498009160982724610> and <@!291925846556540928>.  Curious what others think as well   
https://github.com/ethereum/eth2.0-specs/issues/1770

**nishant0** 01:04
Wonder if thats something we should be doing ? Restricting the peers entered into the routing table to have the same digest would solve our problem. But doesn't it go against the goal to have one global dht which has peers of varying protocols ? Eth2,eth1,etc

**jonny.derp** 01:14
Ya it definitely goes against the `global dht` goal, but i would categorize it as a workaround for phase0 until we have topic discovery.  Definitely open to other ideas

**donschoe** 09:12
> Multiaddr and ENR are not directly comparable because they solve different problems
Exactly. So why can't we just use Multiaddr for bootnode records for example?

**donschoe** 09:13
And use ENR internally

**ajsutton** 10:53
I could be wrong but I don't think you can convert a Multiaddr to the same details an ENR provides to connect to a bootnode in discv5.  discv5 requires the public key but the Multiaddr peer ID is a hash of the public key.

**nishant0** 11:06
Yeap, I don't think it will work. Although we could use an enode url, like in eth1 currently . There are currently discv5 bootnodes running with `enode url` as their identitites 
https://github.com/ethereum/go-ethereum/blob/master/params/bootnodes.go#L68

Are there any known downsides to connecting to bootnodes via this method ? it has the node id + ip + port, which is all is needed for a remote peer to initiate the connection.

**donschoe** 11:16
Ah, I didn't know it's just the hash of the pubkey.


### 2020-05-06

**djrtwo** 18:28
networking call from today -- https://youtu.be/VPgMe6CVf5Q


### 2020-05-07

**m.kalinin** 10:23
A question about fork digest. Why only the current version is mixed in? Why not the whole `Fork` object?

**jonny.derp** 12:47
<@425572898787426305>   so fork digest is calculated from the fork data object...which includes current version and genesis validator root.  The fork object includes previous version, current version and epoch - no genesis validator root.  Are u asking why forkdata doesn't have the other fields of the fork object?

**m.kalinin** 13:03
> Are u asking why forkdata doesn't have the other fields of the fork object?
Yes, I was curious about this. But then realised that even if contentious fork would have a similar fork, likewise ETH vs ETC forks, it could decouple the fork version with setting a few highest bits to `1`.

**noslav** 15:43
I'm new here, apologies in advance if this is superfluous what is the current estimated date of the next hard fork and does it have a codename?

**protolambda** 15:44
Eth2 is in a testnets phase. If you are looking for ethereum 1 network upgrades, you should try other communication channels.

**noslav** 15:45
this channel is within ETH1x research

**protolambda** 15:45
If you want to learn more about Eth2, visit: http://eth2.info or https://ethos.dev/

**djrtwo** 15:46
> this channel is within ETH1x research
this channel is under eth2 research!

**noslav** 15:46
indeed my bad, apply(apologies in advance)

**djrtwo** 15:47
all good

**djrtwo** 15:47
the general <#688075293562503241> channel might be the place

**noslav** 15:47
thank you very much 🙂

**noslav** 15:48
<@!203220829473996800>  thanks for those resources.


### 2020-05-11

**lsankar** 16:55
Hey all! I mentioned https://github.com/lsankar4033/stethoscope on the last networking call. My hope is to get a bunch of networking test cases in here that are easy to read/run against all clients by anyone. The test runner is now stable to run and if you have the time to try running it, I'd love to get feedback/thoughts on:
1. test cases to put in here
2. startup scripts for specific clients (I only have lighthouse implemented so far: https://github.com/lsankar4033/stethoscope/tree/master/clients/lighthouse)


### 2020-05-13

**nashatyrev** 09:01
Hey channel! Are we going to make Gossip v1.1 a part of the spec v.0.12 ?

**jgm** 09:07
<@!425567222635954178> already happened, I believe https://github.com/ethereum/eth2.0-specs/pull/1796

**nashatyrev** 09:31
<@!144468805697929216> Ok, thanks! Missed it cause the protocol version wasn't changed in the spec `/meshsub/1.0.0` 
Shouldn't it also be upgraded to `/meshsub/1.1.0`?
https://github.com/ethereum/eth2.0-specs/blob/dev/specs/phase0/p2p-interface.md#the-gossip-domain-gossipsub

**djrtwo** 13:34
<@!425567222635954178> I couldn't find the protocol version changing in the gossipsub specs so I didn't bump it. I think the reason it doesn't change is that v1.1 is fully backwards compatible with v1.0 (and even floodsub!)

**m.kalinin** 14:01
<@!291925846556540928> it's specified in the overview section https://github.com/libp2p/specs/blob/master/pubsub/gossipsub/gossipsub-v1.1.md#overview

**m.kalinin** 14:01
> Peers that implement these extensions, advertise v1.1 of the protocol using /meshsub/1.1.0 as the protocol string.

**djrtwo** 14:01
oh whoops!

**djrtwo** 14:07
thanks <@!425572898787426305> and <@!425567222635954178> for pointing that out


### 2020-05-15

**ajsutton** 00:11
For discv5, how extreme should we be about enforcing the right eth2 field in the ENR.  There's no point trying to connect at the `libp2p` layer but should nodes without a matching ENR be in the discovery node table at all or just ignore them?

**nishant0** 01:30
I think if we are including nodes from different networks in the discovery table, we should also be including enr's without any eth2 field in the local table


### 2020-05-19

**arnetheduck** 08:05
quick poll: if a client connects to you and only supports gossip, do you disconnect them? (no sync, status, ping, etc)

**jonny.derp** 14:11
> quick poll: if a client connects to you and only supports gossip, do you disconnect them? (no sync, status, ping, etc)
<@449019668296892420> 

Prysm and lighthouse allow me to stay connected in those cases.  Iirc, prysm's rationale is that I might be a relay node

**agemanning** 21:50
Yeah, we are currently playing nice with everyone. I've not yet decided how restrictive to be for mainnet. My current thinking, is to require all protocols. I might be less restrictive and allow just gossipsub, or just the RPC  (but all RPC protocols).


### 2020-05-20

**ralexstokes** 16:04
i'm looking at the p2p spec and see this:
> A response therefore has the form of one or more response_chunks, each structured as follows:

**ralexstokes** 16:04
but the "grammar" has this:
> response  ::= <response_chunk>*

**ralexstokes** 16:04
suggesting zero or more

**protolambda** 16:05
Ah, good catch. Something related to this, and range sync, is being clarified in a PR

**ralexstokes** 16:05
the thinking is that you could just not read from the stream (so zero chunks, defo error), could read one error chunk, or read many chunks?

**protolambda** 16:05
It really depends on the method how many response chunks there will be

**ralexstokes** 16:05
yeah that is what it seems

**ralexstokes** 16:05
thanks

**arnetheduck** 17:28
grrr, I remember patching that up a bit some time ago - will have to dig through the commit log

**djrtwo** 17:28
_runs and hides. worried I'll come up in the git blame_

**ralexstokes** 18:50
what is the purpose of the `Goodbye` req/resp _response_?

**ralexstokes** 18:50
the request says "hey im leaving, here's why", the spec suggests the client should respond...

**ralexstokes** 18:50
echoing the reason?

**arnetheduck** 19:48
it's mostly a debugging help, doesn't have any utility beyond that

**ralexstokes** 19:49
But what should the response be?

**ralexstokes** 19:49
Just mirror the remote peers reason?

**arnetheduck** 20:01
don't have the doc in front of me, but reasonable would be to respond that you got the goodbye and are therefore shutting down (and  not some other reason)

**arnetheduck** 20:03
> worried I'll come up in the git blam
when my pr's get plagiated for the git fame, that's the price

**protolambda** 20:04
Add me to the status org so I can push to your PR, lol. Jk, rebased nicely so you keep your commits


### 2020-05-21

**ralexstokes** 02:20
question about beacon blocks by root:

**ralexstokes** 02:20
```
(
  []Root
)
```

**ralexstokes** 02:21
if i have this request spec and want to query 3 roots, do i serialize this as 3 * 32 bytes

**ralexstokes** 02:21
or do i need to serialize it as `List[MAX_REQ_RESP // 32](*roots)`

**ralexstokes** 02:21
i.e. an actual SSZ list

**ralexstokes** 02:22
if an actual list, then the limit should be the maximum request size divided by the size of a root, right?


### 2020-05-28

**zahary.** 17:37
<@!194432762315407360>, after some discussions with the team regarding MultiAddress and discv5, one clearly viable solution is to define a special MultiAddress form that will contain all the information stored in the ENR (addresses, ports, the custom fields such as fork id, attnets, etc). It will also contain the signature, so it's essentially just a different serialization scheme for the ENR.

Alternatively, if we fail to include all the data, the client must implement a new category of discovery v5 records, which we can call "trusted" records (because they lack a proper signature). It's a bit awkward to support this as an additional type in the code and such addresses can't be included in the routing tables and shared with other peers through the protocol

cc <@!498009160982724610>

**djrtwo** 17:38
<@!553610810652622860>, be sure to check out the <#682024484689149955> channel for some convo that happened after the call today. and maybe repost there

**zahary.** 17:39
ah, thanks Danny, I didn't notice that channel

**zahary.** 17:46
The solution proposed by <@!194432762315407360> looks promising, we'll try to explore it


### 2020-05-29

**nishant0** 10:08
hey currently I am testing out v0.12 in Prysm with gossipsub v1.1 . I have been looking to run it with  peer scoring so as to utilize with the extended validators. However in order to run peer scoring there are quite a few fixed parameters to define with regards to it. https://github.com/libp2p/specs/blob/master/pubsub/gossipsub/gossipsub-v1.1.md#peer-scoring 
The spec doesn't specify anything regarding it, wanted to know what is the plan currently for it. Will this be left to individual clients separately to decide on the params, or will we come to a common parameter values to use in the future after more simulation/testing ?

**djrtwo** 13:04
I think i have some recs from protocol labs. Ill check into that and if so, release asap

**nishant0** 13:07
great, thanks. Although we are blocked on utilizing peer scoring for now in Prysm for v1.1
https://github.com/libp2p/go-libp2p-pubsub/issues/346

Dynamic topic subscriptions aren't supported yet

**djrtwo** 13:14
Hmm my brief understanding of that issue is that you need to know all possible topics when initializing which we do. Rather than need to be subscribed to them at the start

**djrtwo** 13:15
We dont have any topics that are created dynamically in the protocol

**djrtwo** 13:15
Just joined dynamically

**nishant0** 13:18
hmm good point, let me think about this a bit more. It kind of changes the subscription pattern though, you would now need to initalize each topic with the relative params at the start rather than when you need it. Also it necessitates subscribing to all subnets in that case

**nishant0** 13:18
rather than those you are assigned to

**djrtwo** 13:19
Can you not initialize with params without subscribing?

**nishant0** 13:19
those params are topic specific

**djrtwo** 13:19
We can wait for a response and find out their thoughts

**nishant0** 13:19
sure thing, would be interested to know if there are workarounds for this

**djrtwo** 13:20
Yeah, after re-reading it, you might be right. I'll ask david around lunch if we havent gotten a response


### 2020-05-30

**agemanning** 01:53
When I was looking at the topics scores, my understanding was that as long as the topic was in here: https://github.com/libp2p/go-libp2p-pubsub/blob/master/score_params.go#L54 
It will get scored. 
Seems you can set this here: https://github.com/libp2p/go-libp2p-pubsub/blob/master/gossipsub.go#L205
So , for go, can you just add all the topics to the peer score params?

**nishant0** 02:13
Yeah you could also do that, but the issue would necessitate adding params for all possible topics at node start. Also it is a bit wierd to have to set the params of a topic you arent subscribed to and may never be subsribed to.

 Was hoping there would be something nicer, if not i would just go that way.

**agemanning** 02:37
Yeah, my plan is to build a default set which will be applied to all topics we subscribe to

**nishant0** 02:38
that sounds good, how close is rust-libp2p to v1.1 ?

**agemanning** 03:05
would have said halfway.. but am now rebuilding discv5, so its on hold for a bit


### 2020-06-18

**paulhauner** 09:02
This is an interesting edge-case that we discovered recently:


> ...  the allocation of an attestation to a subnet is fork-dependant. I.e., two attestations with the same index and slot, but different beacon_block_root can be required to be published in two different subnets (only in rare circumstances)


https://github.com/ethereum/eth2.0-APIs/issues/52

**nishant0** 09:19
ah nice catch


### 2020-06-25

**agemanning** 02:49
Hey all, 
Can everyone post their extended goodbye numbers, we may as well spec them so that we can interpret other clients goodbye's. 
I'm using (but can change to whatever) 
250 = BadScore (we disconnect you if you have behaved badly)
251 = Banned (You got banned)
I saw Teku were using a number that we didn't know of, curious if others have their own goodbye's also

**agemanning** 02:52
I might add some others like 
252 = Stale (Cycle peers to let new ones in and you got disconnected)
253 = Full (Have reached max peer count)

**paulhauner** 02:53
Don't forget 418: I'm a teapot

**agemanning** 02:54
oh yeah of course, its high on our priority, 418 = I'm a teapot

**agemanning** 02:54
everytime we send a goodbye we should do a coin flip to send 418

**ajsutton** 02:55
We have 129 - too many peers and 128 - failed to verify network (I think that's if the peer fails to respond to our initial requests to confirm their finalized state matches ours)

**agemanning** 02:55
oh awesome! good to know. I think we've hit one of those recently

**ajsutton** 02:57
Our too many peers is a bit like stale as well - we can send it even if you've been connected for a while because we got new peers that pushed us over the peer limit and we decided they were better than you.

**agemanning** 02:58
ahah yeah. I guess I could combine Full and Stale. I imagine Full we would send when being dialed, and Stale we send spotaneously. In either case, I'll make sure our Full is 129 to match you guys

**nishant0** 03:03
That makes sense, we haven't had any extra goodbye message codes because of the fact that the other clients wouldn't understand it lol

**nishant0** 03:03
on this 
> 250 = BadScore (we disconnect you if you have behaved badly)
> 251 = Banned (You got banned)
This would be the same no ?

**nishant0** 03:04
if a peer tries to reconnect, we would end up disconnecting anyway because they have a bad score

**agemanning** 03:06
No, they are different for us.. because peers can do different things.. depending on what you've done, we may disconnect you.. if it's not severe, we let you reconnect if you want (provided we have enough spots available for you).

**agemanning** 03:07
Banning kicks you for quite an amount of time.

**nishant0** 03:07
gotcha, so if they reconnect back , you wont hold their previous behaviour against them depending on their score ?

**agemanning** 03:08
yeah we will.. they can reconnect, but will have to work harder to increase their score, if they do more  bad things, they'll likely get banned

**nishant0** 03:08
gotcha makes sense

**agemanning** 03:09
🤷‍♂️ - This is initial logic, will be very much exerpimenting with the scoring with the testnets, so nothing is set in stone yet

**nishant0** 03:09
also how does peer scoring work right now in lighthouse ? what values/actions do you guys use
when deciding how to positively/negatively score a peer

**agemanning** 03:11
There's a whole heap of things that can go wrong. Some are verifibly malicious, others could be due to chain pruning etc and forks.. so for example if we ask for a block with a hash and you respond with some other block that doesn't match that hash, that's bad. However if you return that you don't know of a block that one of your attestations referenced, it oculd be that you've pruned that block, so you get scored less harshly... Theres a whole heap in sync that  can go wrong also

**agemanning** 03:11
Encoding errors and junk sent.. or duplicates on gossip, things like these

**nishant0** 03:17
interesting, that makes sense. There are definitely some things that we can mark as malicious and appropriately score them, while for others less so. Are you guys planning on using the peer scoring in gossipsub 1.1 to influence your global peer score ?

**agemanning** 03:18
not sure. It's very experimental at the moment. The gossipscore should be good for handling malicious attacks on gossip, we might include it in, but weight it very low

**agemanning** 03:18
not really thought through the consequences of using gossipscore yet

**nishant0** 03:25
yeah I was looking at using gossip scoring, but still haven't found a way to not get a peer negatively scored when syncing.

**agemanning** 03:43
If you wanted to, you could identify syncing peers via range requests and add them to the allow list (forgot the gossipsub name)

**arnetheduck** 07:08
which of these numbers do you actively use in logic? else, we can add a string like in the request error reason - basically, whatever number the peer sends, the logic on the oher side will be similar: reconnect later (ie even if a peer sends "you got banned", the rational thing for me to do is to try and reconnect (because it might have been a bug in that client, they might have restarted etc)

**arnetheduck** 07:08
thus, it's mostly a debugging help what happened and in that case, we don't really need numbers

**arnetheduck** 07:09
another example: "irrelevantnetwork" is something I can detect without the other client telling me, in a goodbye: we do a status exchange

**arnetheduck** 07:10
point is, often these error numbers end up just being volumnious annoyances in the spec that people need to implement but don't really end up using actively, beyond displaying them

**nishant0** 15:01
On using NOISE as the default instead of SECIO , I do not have an issue with it. Although I would like to confirm that NOISE works as expected with other clients before Altona's genesis, otherwise we would have a messy altona launch 🙂


### 2020-06-30

**arnetheduck** 15:28
I've been running an altona node on noise exclusively for some time - it anecdotally gets maybe 80% peers of what my noise + secio nodes get

**arnetheduck** 15:47
on the plus side, I see at least one of teku, lighthouse and prysm connected to this node so it's looking good


### 2020-07-07

**djrtwo** 17:22
Least Authority audit on gossipsub v1.1
https://leastauthority.com/blog/audit-of-gossipsub-v1-1-for-protocol-labs/


### 2020-07-08

**djrtwo** 23:27
does anyone see any value in keeping non-snappy for req/resp?
https://github.com/ethereum/eth2.0-specs/issues/1931


### 2020-07-09

**agemanning** 01:48
I liked the idea of keeping it there, just because we have the code, and makes it easier for new tools to connect to eth2 peers. But if it is somehow a security risk or we think it's best to remove redundant functionality, happy to remove. No strong opinions from us on this.

**ajsutton** 01:51
Teku doesn't mix and match snappy and non-snappy.  Either all rpc and gossip use snappy or none do.  That wasn't a particularly deliberate decision, just what was easier to implement and I don't see a lot of value in supporting both for RPC when gossip has to use one or the other exclusively.

**arnetheduck** 04:46
we support both through advertisement - there will be a slight simplification if we can support only one but both snappy and non-snappy are already on the critical path so it's not much different

**arnetheduck** 04:49
I'd probably remove it because supporting both, when writing a new client, is more work (ie with gossip being snappy-only, supporting non-snappy is an additional data pipeline variation) - that said, even if it's removed from the standard, we might keep supporting it out-of-band


### 2020-07-23

**protolambda** 15:16
For everyone who missed the call, or just needs more details about the gossipsub seqno/from/signature discussion, please have a look at: https://github.com/libp2p/go-libp2p-pubsub/pull/359

The TLDR:
- fields in the Message protobuf in gossipsub are optional
- some clients use it, some randomize it, some verify it
- it's a privacy issue
- with enough effort, you can cause a little peer-scoring chaos in the network by crafting bad messages

What now?
- Not part of the planned spec release. No immediate breaking changes.
- Need to coordinate to disable verification of From/Seqno/Signature/Key (we don't use it, message-ID is content-based, it only uses Data), and accept it if the data is omitted from  any message (already `optional` in protobuf definition)
- Proposal: Give it a week or two for every Medalla node to update into no-verification mode, where these fields can be nil
- Then later move into strict mode, where messages that use any of the fields are not accepted anymore.
- Result: avoid privacy and verification issues of fields that are not used in Eth2.

**protolambda** 15:23
Specs issue for comments: https://github.com/ethereum/eth2.0-specs/issues/1981


### 2020-07-27

**agemanning** 07:55
While we're here, the gossipsub specs have changed a little, in that message-id's no longer need to be strings and can be bytes. So we don't need to base64 encode our message-id's now if we don't want.

**protolambda** 12:51
Yea I was wondering about that when going through it for the seq/sig/from stuff. Quite odd to base64 encode. This clears that up, thanks. We probably should change it, but it's more breaking, so let's discuss how it should work and how it could update in some GitHub issue.

**djrtwo** 12:53
Is message ID  included in the packet payload or just used locally?

**protolambda** 12:54
I think it's part of some of the gossip control type messages, let me check the spec. Not part of the main type at least

**agemanning** 12:54
It's in the payload for ihave and Iwant messages

**djrtwo** 12:55
Right. Forgot about the ihave/iwant

Is there byte-size savings to be had if we change?

**protolambda** 12:57
Base 64 has a `4/3` overhead, plus a few chars padding maybe

**agemanning** 12:57
Yeah in principle. Bytes would be smaller


### 2020-08-04

**mpetrunic** 08:49
> Received goodbye request from 16Uiu2HAmAQE5mrh46ErJqEvW4MK6koKkWycV8oJBneC5pWbemgWC, reason=129 
Whats reason 129?

**nishant0** 08:56
Not part of the spec, but I know teku uses it to state that they are 'full', and so are not accepting new peers

**mpetrunic** 08:56
ah, tnx

**benjaminion** 08:57
Yes, can confirm that Teku uses the 129 reason for "too many peers".

**mpetrunic** 18:09
<@!573787335796326400> 
Seems like teku doesn't return status response when there is "129" situation

**mpetrunic** 18:09
Is that by design?

**mpetrunic** 18:10
I see in logs I've sent status request, and I get from that peer goodbye request with 129 and no response for status

**benjaminion** 18:35
<@!545555441518772225> sorry, I need to defer to someone who actually understands the networking for the actual mechanics of that. Tagging <@!340345049063882753> for when the sun next rises in Australia...

**mpetrunic** 18:38
sure 🙂

**ajsutton** 21:54
<@!545555441518772225> I suspect we disconnect before we ever read the status request. We check if we've exceeded maximum peer count as soon as the libp2p handshake completes.  It may be worth being more forgiving about this so we start showing up in node crawling stats which never seem to find us.


### 2020-08-05

**p_bitfly** 08:55
hope this is the right channel, currently it is very easy to identify validating nodes by their attestation subnetwork subscriptions that are advertized via the p2p protocol. this makes them an easy dos target, wouldn't it make sense for all nodes to subscribe to a random number of attestation subnetworks to not make validating nodes that easy to identify?

**nishant0** 09:00
that is kind of the case currently, all validators are randomly subscribed to subnets:
https://github.com/ethereum/eth2.0-specs/blob/dev/specs/phase0/validator.md#phase-0-attestation-subnet-stability

**nishant0** 09:01
not really a foolproof way, but it does help

**p_bitfly** 09:37
ah okay good to know


### 2020-08-24

**agemanning** 02:09
Hey everyone. Two things I'd like to address: 
1. Gossip anonymity. It would be ideal that all our implementations support empty protobuf fields in the message.source, message.sequence_number and message.signature

(We don't want the publisher to be verified or known for that matter. Also we don't require sequence numbers). 

What is the state of everyone's implementation to support this?

2. I'm looking at designing a set of gossipsub 1.1 scoring parameters. One in particular defines how many messages we expect per topic. Peer's that don't propagate this minimum threshold get scored negatively. Peers also shouldn't propagate messages whilst they are syncing because they cannot verify them. 
One potential way around this could be setting mesh_n and mesh_high to 0 whilst syncing. This way you won't join/GRAFT to the mesh of any other peer and so don't require to meet the tolerance. 
Alternatively, we could avoid subscribing during sync. 
If peers are currently subscribing during sync and dropping messages, it's not great for our overlay network as we've got nodes acting as sinks (censoring) preventing propagation. 
Can people weigh in with the current state of these two points for their clients and/or thoughts moving forward. 
Cheers

**nishant0** 02:38
1) For us it should be easy enough to implement this. <@!203220829473996800> already added it to the go pubsub repo over here so I can get started on changing it.
https://github.com/libp2p/go-libp2p-pubsub/pull/359

2)  
> Alternatively, we could avoid subscribing during sync.
This would require more work to implement as this can make subscription and re-syncing logic complicated for us. We generally subscribe to all topics at startup(excluding subnets) . Although there is incoming support for dynamic registration of topics for peer scoring in go-libp2p so that might ease our burden here.

> One potential way around this could be setting mesh_n and mesh_high to 0 whilst syncing. This way you won't join/GRAFT to the mesh of any other peer and so don't require to meet the tolerance. 
This would be easier to implement although this does seem more hacky than the first solution.

We would have to eventually implement some way to disable gossip while syncing so I can take a deeper look at it for any other solutions on our end. The obvious solution would be the first one I guess. Curious on what solutions other clients are looking at for this. What is lighthouse's current position on this ?

**agemanning** 02:43
Thanks! 
For 1. We are using a dummy peer_id for pseudo-anonymity. It needs a "hack" of sorts in 1.1. We're ready to switch to sending empty protobuf fields for everything (which would make everything a bit cleaner and still be backwards compatible, however we need other clients to not instantly reject our gossip messages before switching over). 

For 2. We also are currently subscribing on startup and haven't switched over because of the intricacies of sync as you've mentioned. 
We're going to not subscribe on start up and as soon as sync completes subscribe (and stay subscribed regardless of sync status). We may implement some heuristics that unsubscribe us if we are far from head and syncing again, but that will be  a second order modification.

**agemanning** 02:47
For 2. One reason for losing attestations could be that we have enough clients syncing on the aggregate attestation channel and dropping the aggregates such that they don't all propagate to listening peers (i think we'd need a good % of censoring nodes, but could be a contributing factor)

**nishant0** 02:55
> For 1. We are using a dummy peer_id for pseudo-anonymity. It needs a "hack" of sorts in 1.1. We're ready to switch to sending empty protobuf fields for everything (which would make everything a bit cleaner and still be backwards compatible, however we need other clients to not instantly reject our gossip messages before switching over). 
great, sounds good.

> For 2. We also are currently subscribing on startup and haven't switched over because of the intricacies of sync as you've mentioned. 
> We're going to not subscribe on start up and as soon as sync completes subscribe (and stay subscribed regardless of sync status). We may implement some heuristics that unsubscribe us if we are far from head and syncing again, but that will be  a second order modification.

That makes sense too, although I wonder how something like this would play in the situation we had last week. Gossip was very much fragmented for a while because no peer could reliably verify an incoming block/attestation as they didn't have its parent/target object. This would appear to external peers as censoring and might entrench network partitions where each peer is stuck on the same fork with the same set of peers and is unable to follow the 'correct' fork

**agemanning** 03:02
Yes. The weighting for block gossipsub censoring would be low, I imagine. However, with Lighthouse, we don't rely on block gossip to find the current head of the chain, rather the RPC and status messages. For us, scoring peers down that didn't recpricate our block gossip would have been better to prevent constant block gossip from peers on forks. It would have been nicer to discriminate these peers easier so we could partition the network to peers following the correct chain. I think this is a good thing? It definately would have helped us sync faster and deal with long forks if we could have just removed those peers easily from our peer list.

**nishant0** 03:16
> It would have been nicer to discriminate these peers easier so we could partition the network to peers following the correct chain. I think this is a good thing?
Dont we want peers to eventually know about all know forks so that they can appropriately decide on which fork to follow ? While rpc and status messages are most effective for us to sync to the most 'current' head, once we are synced there is always the chance that we might end up following the wrong fork.

**agemanning** 03:30
Yep thats right. Block gossip is useful for finding diverging peers. 
A diverging peer should rejoin the canonical chain relatively quickly via gossip. If it continues to diverge for a long period of time, i think it's reasonable to penalize it

**nishant0** 03:35
> If it continues to diverge for a long period of time, i think it's reasonable to penalize it
Makes sense, it should mostly resolve in the short term.  I guess any potential issues will come up in the simulation. In the previous call, you mentioned that lighthouse was performing simulation experiments for the scoring params. How would the simulation set up be like ?

**agemanning** 03:37
Yep, we wanted to test our rust implementation, but there's quite a bit of overhead in doing that. 
There are testground plans already establishing with malicious nodes (that were used to test the 1.1 implementation and scoring parameters). We're modifying these, using paramters that closely fit the eth2 network and seeing how it behaves. 

We plan on integrating into lighthouse and spinning up some testnets to see how the rust-impl performs with the params on a live network. Perhaps its useful to have a multi-client testnet, to check them also

**nishant0** 03:44
Great  looking forward to that 👍

**protolambda** 09:04
We could extend the fafafa nimbus-lighthouse net to more clients. I think nimbus wanted to try their gossipsub with more clients anyway, now that it's more stable. Or we spin up another net

**djrtwo** 15:53
We've discussed a migration path for (1) on Medalla. Essentially,
a. have all gossipsub implementations add support for empty fields conforming the go-libp2p implementation
b. roll this out as a default to clients, but do not put strict validation requirement on them being empty
c. swap to strict validation requirement ~10 days after initial release [potentially monitoring traffic to estimate % swap over]

**djrtwo** 15:54
We should do [a] and [b] immediately

**djrtwo** 15:56
If current implementations flat out reject empty source fields, then we need to do an [a.1] that is roll out a libp2p upgrade that doesn't drop empty messages

**djrtwo** 15:56
then move only [b] a week later

**protolambda** 16:57
For the latest state of that:
specs issue, need teku to confirm their status change, but it looks like they are ready from what I heard from nishant - https://github.com/ethereum/eth2.0-specs/issues/1981#issuecomment-679152075
prysm PR to start omitting the fields: https://github.com/prysmaticlabs/prysm/pull/7093

**ajsutton** 20:49
Yes, Teku should be fine with empty source fields now.

**protolambda** 20:52
Ok, will update the table in the github issue, thanks

**protolambda** 20:53
We can then move into the "allow omitting seqno/signature/from field" period, start testing to omit it, and plan to completely omit the fields in ~2 weeks from now or so.

**protolambda** 20:55
Technically, if clients all already support omitting fields for a while, we may already omit the data. Just like to give testnet users some time to update

**ajsutton** 20:57
We were seeing massive numbers of errors without that PR so I'd be very surprised if anyone is still running it on Medalla.

**djrtwo** 21:44
Which pr <@340345049063882753>?

**ajsutton** 21:55
<@!291925846556540928> https://github.com/libp2p/jvm-libp2p/pull/132 Sorry, wound up having this conversation across a few channels.

**djrtwo** 22:01
got it

so we seem to be at [a.1] where these fields are considered optional across the board


### 2020-08-25

**0x1dea** 00:03
2) we (nimbus) indeed subscribed to all topics but stopped doing this, 
Curiously this also made our of our tools "inspector" useless, that tool was a passive listener of gossip, but 1.1 spec made such possibility useless

**0x1dea** 00:04
I'm currently rewriting the multinet scripts, into a runnable automated test 
https://github.com/sinkingsugar/multinet

The purpose would be to test nimbus, LH, prysm for now up to N finalization and that would test gossip and its countless parameters

**djrtwo** 03:06
Thats awesome!
Something like a nightly build to sanity check current client versions play nicely?

**jonny.derp** 03:25
ya that's handy. it would be nice if there was a CI job that checked out a predefined tag that each client repo kept updated to point to the latest multiclient compatible candidate.  running nightly would make it easier see what changes are breaking before they make it to the testnet... it wouldn't catch everything, but it's seems like a good starting point

**jonny.derp** 03:26
I think that's what the moloch grant from last year intended to accomplish, but it wasn't maintained unfortunately


### 2020-08-28

**agemanning** 07:20
Hey all. 
I'm looking through some gossipsub messages. It seems someone is sending a sequence number of 0. 
If a sequence number is present we check to see if its u64. We don't check if the sequence number is not present. 
It seems someone is sending with a sequence number present but not a u64. We are dropping these gossip messages as invalid.

**nashatyrev** 08:42
<@!498009160982724610> not sure I got why the seqno of `0` is not a `u64`

**agemanning** 08:44
If I recall correctly - I modelled the go-code. The protobuf is an optional bytes. The go implementation from memory will encode 0 as 8 0 bytes. 
So anything that isn't of 8 bytes in len, we consider invalid.

**agemanning** 08:45
Potentially this is too strict, but it had seemed to be fine, until recently (or I've just not noticed us dropping these). I could allow < 8 bytes.

**nashatyrev** 08:51
So do you mean that someone is sending _empty_ `seqno` protobuf field?

**agemanning** 08:57
Going to check what is actually sent. 2 secs

**agemanning** 08:57
I think its giving me an empty byte array, rather than nothing.

**agemanning** 09:02
Yeah. I'm getting empty bytes rather than nothing. It sounds like an implementation bug

**agemanning** 09:03
Prysm seem to ignore it and forward it, and the source field is empty, so I don't know who is making them. But I'm not getting lots so its likely a minority client

**nishant0** 09:05
any chance to know by the agent string ?

**nishant0** 09:05
for that particular peer

**agemanning** 09:07
The peer that propagated it to me was prysm. But I'm assuming prysm just don't check th seq_no and pass it on

**nashatyrev** 09:08
Yeah, empty bytes I suppose is not a valid `seqno`, though I suppose Teku would also ignore this and forward 'as is'

**agemanning** 09:10
So potentially nimbus or lodestar?

**nishant0** 09:12
Yeah we dont really enforce that seq_no, is empty here.

**agemanning** 09:13
Yeah, i built a range of validation methods. The one I'm currently using, is "If it exists, validate it".

**agemanning** 09:14
The main reason being, I don't want to propagate invalid messages. 
Because if another implementation decides to validate something I've sent, they could think I'm malicious

**nashatyrev** 09:20
Yep, good point 👍

**nashatyrev** 09:22
BTW do you assume _absent_ `seqno` as valid?

**agemanning** 09:23
Yep, if it doesn't exist it's fine

**nishant0** 10:23
Should we simply then enforce that it doesn't set anything instead across all clients then ? Having a few only validating it makes it possible to have a normal peer being unfairly penalised

**nashatyrev** 10:24
> Should we simply then enforce that it doesn't set anything instead across all clients then ?
+1

**agemanning** 11:15
> We've discussed a migration path for (1) on Medalla. Essentially,
> a. have all gossipsub implementations add support for empty fields conforming the go-libp2p implementation
> b. roll this out as a default to clients, but do not put strict validation requirement on them being empty
> c. swap to strict validation requirement ~10 days after initial release [potentially monitoring traffic to estimate % swap over]
Yes this is the plan. See Danny's message above

**nishant0** 11:17
Ah k, thanks. Must have missed this


### 2020-08-29

**agemanning** 02:22
Lighthouse seems to be filtering quite a bit of these messages.  <@534934855113506836> <@553610810652622860> potentially nimbus or lodestar? 
This will contribute to attestation loss.

**wemeetagain** 04:51
Lodestar should be sending random bytes as seq no


### 2020-08-31

**nashatyrev** 15:43
Hey channel! 
Gossip 1.1 has `flood publish` option which is handy to push own validator attestations and blocks for better propagation time. 

However inbound attestations are not propagated via regular Gossip mechanism but aggregated and also published as outbound. The `flood publish` option though can only be enabled globally and there is no ways to publish some messages with 'flood' option and some messages without 'flood' option

Curious if anyone already hit this limitation and rise any issue/discussion for Libp2p?

**djrtwo** 17:12
> However inbound attestations are not propagated via regular Gossip mechanism but aggregated and also published as outbound.
I'm not sure I understand here

**djrtwo** 17:13
non-aggregated attestations are gossiped in their non-aggregated form through the attestation subnets

**djrtwo** 17:13
aggregated attestations are then published (and gossiped) on a separate aggregate channel

**djrtwo** 17:13
I think the "flood publish" should be fine for both of these

**nashatyrev** 17:52
<@!291925846556540928> Oh, right. Seems like I've lost the track on this topic at some point

**djrtwo** 18:05
all good! 
I was just looking at the flood publish option the other day. I think in general that we should use it across the board on our topics

**nashatyrev** 18:20
Yes, we were discussing this option in Teku team. For some reason I thought that non-aggregated attestations are not propagated immediately by peers (right after validation) and the 'flood publish' option needs to be adjusted. But it looks now like good thing to go.

**djrtwo** 18:24
On your end, I would enable the option for now
For that and all of the other gossipsub v1.1 params (especially scoring params), we'll release spec configuration in the next month. We need to run some similuations with our expected network load to tune the scoring params first


### 2020-09-04

**nishant0** 11:35
<@!203220829473996800> what is the link again to the attacknet block explorer ?

**protolambda** 12:27
Not sure if there was a block explorer up, but we do have eth2stats: https://attacknet.eth2.wtf/#/

**nishant0** 12:42
ok thanks

**nishant0** 12:42
that will do for now I guess


### 2020-09-08

**djrtwo** 16:54
Reminder: Networking call in 21 hours
https://github.com/ethereum/eth2.0-pm/issues/180


### 2020-09-09

**djrtwo** 12:49
Call in 1 hour

**benjaminion** 15:05
Notes from the networking call: https://hackmd.io/@benjaminion/HJjKsILED


### 2020-09-14

**ajsutton** 03:12
Found a client responding to block by range requests with:
```[Code -128] Rate limited: wait 400.633933ms```
Any idea what client that is and is it worth standardising a rate limited error code and message format so that calling clients can actually respect the request to back off?

**agemanning** 03:20
That is us. It will likely be due to the new changes we've added that prevents large step-sizes being used. 
I think this may be of interest: https://github.com/ethereum/eth2.0-specs/pull/1577

**ajsutton** 03:22
It was with a step size of 1, but I was very likely hammering it for all it was worth at the time, so not particularly surprised to be rate limited.

**ajsutton** 03:23
I think it's the first time I've seen a rate limiting error code rather than just being disconnected though which seems quite helpful.

**ajsutton** 03:23
I had not see that PR before...

**agemanning** 03:23
Yeah. I used the same response code you guys used for this reason 🙂

**arnetheduck** 08:07
well, it remains the case that it seems a lot more complex to send error code and handle the error on the client side, rather than just rate limiting on server side (by responding slower) and disconnecting spammers - when you give them an error message, that's nice debugging (now) but also wastes resources on spammers

**arnetheduck** 08:08
if sending a large step size is wrong, it would make more sense to put a limit on it in the spec

**arnetheduck** 08:08
(or remove stepsize altogether)

**arnetheduck** 08:10
if a rate limiting error is added to the spec, then it's expected that clients will implement back-offs - that in consequence means that hammering small requests until rate limited is an expected behaviour

**nishant0** 08:10
> if sending a large step size is wrong, it would make more sense to put a limit on it in the spec
It makes sense to add a limit for step sizes to the spec, I dont see any reason to have unbounded step sizes. I think the majority of clients request with step sizes of 1 anyway.

**agemanning** 08:58
<@!449019668296892420> - We started going down the path of handling requests per peer and slowing down responses, but it got rather complex pretty quick. 
We need to handle all the requests per peer and manage responses based on our resources. If a peer asks many requests, eventually we will slow them down and will hit the RPC timeout. There are things to deal with queuing the requests and making sure each response is within the timeout. If we did a FIFO or LIFO queue, some responses will inevitabely timeout. 
Then the requesting peer will see timeouts and likely penalize it. 

A requesting peer seeing a timeout could then deduce either it has been rate limited, or it the responding peer has over connected to peers and just simply doesnt having the resources to handle all its requests. 

Having an RPC rate limit message distinguishes the two and allows clients to implement back-offs if they want to. It seemed to be the simpler/less complex solution to me.

**arnetheduck** 09:02
well, if your peer doesn't have the resources to process rpc requests, disconnecting seems.. correct?

**arnetheduck** 09:04
ie hitting a 10s timeout on an rpc request means exactly that: way too much to do (not just a little bit, but really a lot)

**arnetheduck** 09:05
at that point, why do you want to keep the resource hogs around and waste even more resources on them to send them rate limiting messages?

**agemanning** 09:09
In smaller networks, lighthouse can sync very fast and hit standard rate limits. If a single node has many peers it distributes the requests. But if it has a single peer (let's say) it's does many requests quite rapidly from one peer. 
Rather than being disconnected from that peer, I'd prefer it send me a rate limit, such that I slow down my requests/sync and continue on the chain whilst I find more peers.

**arnetheduck** 09:26
I'm not sure I follow though - you want to put a cap on the number of stuffs a remote client requests from you, and I guess you want some fairness perhaps, so there are two limits, a global and a local one - if a peer is exceeding either budget, you can tell in how many  time units it will be within limit again and wait for that long before processing their request - what am I missing?

**arnetheduck** 09:31
in our initial discussions, this was also why we didn't put a strict requirement on responding fully to a request - if they make an outrageous request, you can simply create a smaller response - as much as you're willing to spend on that peer and request at that time

**djrtwo** 23:03
I'm working on tracking our progress on the discv5.1. Can teams please respond with current status on 5.1 implementations?
https://github.com/ethereum/eth2.0-specs/issues/2059


### 2020-09-18

**agemanning** 02:08
FYI: We are shifting our gossipsub validation to reject messages that have either a `from`, `seqno` or `signature` field. I'm under the impression now that all clients are not sending these fields.

**agemanning** 06:39
There's lots of messages out there that have non-empty seqno and signatures. It's hard to identify the source, because all peers currently propagate it. 

I guess these are all about to be filtered tho so, it will become evident soon.

**nishant0** 06:41
<@!498009160982724610> I think that would be nimbus 
https://discordapp.com/channels/595666850260713488/595701087499976854/755009408592904203
It seems like it should be fixed soon


### 2020-09-22

**agemanning** 01:44
Hey all. 
I've been thinking about the upgrade to path to discv5.1. For us, Lighthouse nodes will re-inject past known ENR's. However our discovery queries will not return any of the results that are non-contactable (i.e don't support 5.1). 

So, I think we might fragment the network if all Lighthouse nodes update to 5.1 and will only really be connected to other nodes via the bootnodes. 

Was wondering for a rough eta for everyone to have discv5.1 so we can potentially line an update time. 

Another hack solution was to try and dial all known enr's on boot, in which case we should hopefully get a few nodes on v5.0 also.

**nishant0** 03:24
Not sure what would be an easy upgrade path for this, we would need to force all the nodes to update at the same time. Afaik even with regular releases most users take a while to update their nodes(3 - 4 weeks) from what I have seen.

**agemanning** 03:34
I dont think it would be that bad. If we dialed nodes we already know about we will connect between different versions and gossipsub should hopefully handle this. But it would be nice if we had releases, say all in the same week which did the upgrade

**nishant0** 03:45
Yeap it would need to be a co-ordinated release of switching bootnodes to v5.1 at the same time as the upgrade in all the clients

**nishant0** 03:46
Alternatively we could just have different bootnodes supporting v5 and v5.1 separately, to reduce the amount of fragmentation


### 2020-10-15

**agemanning** 00:40
Hey all. We've been holding off merging gossip scoring, because we're affraid lighthouse will segregate itself on the network unless we all agree on specific gossip params. Curious about where everyone is at with:
- The latest message id: https://github.com/ethereum/eth2.0-specs/pull/2089
- Invalids: I.e from, seq_no, sig fields must be Nil.  (Strict verification)

If we mismatch on these our scoring will mismatch and we will segregate the gossip layer.

**nishant0** 01:22
The latter has been the default for a while, however we havent updated our message id yet

**nishant0** 01:22
We have like 4 different versions of the message id right now in medalla

**nishant0** 01:23
We can maybe coincide the message id change along with the v5.1 update across clients

**nishant0** 15:17
Hey just wanted  to gauge what other clients are doing for this. We ran into an issue on how to handle pubsub messages before chainstart

Given genesis delay can be up to a week, there is the possibility of receiving pre chainstart pubsub messages. The straightforward thing would be to either ignore/reject those messages. However some messages like (exits? ) can be valid . So was wondering what the behaviour is across clients, as with peer scoring different behaviours by clients could lead to a partitioned gossip network before chainstart.


### 2020-10-19

**agemanning** 00:28
We haven't considered this so far I dont think. 
I think potentially two ways to handle it. 
1. Don't enable scoring (or have 0 scoring params before genesis). 
2. Don't subscribe to topics that we don't expect messages on before genesis. 

What do you think?

**agemanning** 00:29
Have you guys enabled scoring params on medalla yet? 
We're thinking of starting to include it to, monitor how it behaves

**nishant0** 00:56
I think 1 is better , to not enable scoring till genesis starts

**nishant0** 00:56
We are just going to ignore all messages we receive rather than rejecting them


### 2020-10-29

**djrtwo** 16:59
Some thoughts on BlocksByRange requests in the context of WS sync re: our discussion on the call today
https://github.com/ethereum/eth2.0-specs/issues/2116


### 2020-11-04

**agemanning** 00:36
How do we all feel about starting a testnet next week with latest spec and gossipsub 1.1 parameters. 
It can be tricky to get all clients to abide by the scoring parameters. Even if everyone is to spec and a client stops propagating messages (i.e if syncing or stalled) they can get penalized. 
It would be good to test this out to iron out any issues.

**protolambda** 00:45
I'm happy to help with testnet devops work

**nishant0** 00:45
Sounds good to me

**nishant0** 00:46
Are the gossip scoring params checked into the specs repo ?

**agemanning** 00:48
I don't think so. We are using these: https://gist.github.com/blacktemplar/5c1862cb3f0e32a1a7fb0b25e79e6e2c#file-generate-scoring-params-py

**agemanning** 00:50
There is a posted version of template scoring from which these are derived in a common telegram group. 
Even if they are not implemented in all clients, it would still be useful to have a testnet of up-to-date clients, so clients can individually test their own scoring params against each other to see if we all abide by what we expect and adjust accordingly.

**agemanning** 00:52
This is the relevant post: https://github.com/ethereum/eth2.0-specs/issues/2009#issuecomment-712190681

**nishant0** 00:54
Ok great thanks for this, we can definitely start a testnet to test this out. I will try to get my PR into prysm master by end of this week, so that we can also start testing and playing around with it

**agemanning** 00:57
Yeah. Its not a requirement to have scoring on the testnet when it launches. But it would be a good testing ground for when scoring is implemented. Clients could add it later and see how it performs

**agemanning** 00:58
For us, we could help identify any gossip behaviours that are unexpected

**nishant0** 01:05
Yeap agreed, would be good to have  it running for everyone

**agemanning** 01:06
The requirement would be to have gossipsub to spec (strict validation, current message-id) also not subscribing whilst syncing.


### 2020-11-09

**nishant0** 16:22
For gossipsub params, was there a particular reason `mcache_gossip` was set as 3 ? Currently we are seeing a few unfulfilled promises in medalla, while not very often they do happen once in a while.  With heartbeats being 700ms, that gives a window of only 2.1 seconds till a node can give a valid response to the corresponding `IWANT` from a remote peer. Curious to know if any other clients might have come across similar issues


### 2020-11-10

**agemanning** 13:30
Doesn't the spec say the mcache Len is 6? We should store for 6 heartbeats and only gossip about messages in the last 3 heartbeats

**nishant0** 13:55
Yeap that is correct, but with heartbeats being 0.7 seconds , I wonder having a buffer of 3 heartbeats would be enough to fulfill all requested `IWANT` messages

**agemanning** 21:58
Sure. If you are seeing unfulfilled promises I'm not opposed to increasing the memcache Len. We could set it to 12, just increases ram usage a bit. 
Are you seeing failed promises from all clients?

**nishant0** 23:23
Yeap, i wanted to maybe try this out in toledo and see if increasing the mcache length helps. We probably dont need to double it to 12 but 7, 8 would help. I have just seen it for prysm and nimbus so far. The only lighthouse ones I have seen are from v0.2.x , which i am assuming has the older mesaage id format. So i am disregarding it for now


### 2020-11-11

**agemanning** 01:16
Yeah. We are basing all our scoring on Toledo.


### 2020-11-18

**megamanx666** 22:28
hi there.  is there a comprehensive list of all the goodbye reason codes that are being used for all eth2 clients?


### 2020-11-19

**nishant0** 13:12
<@!601886811031076867> these are those that I am aware of
https://github.com/prysmaticlabs/prysm/blob/master/beacon-chain/p2p/types/rpc_goodbye_codes.go#L8


### 2021-01-19

**dapplion** 08:24
Does someone have a working interop script (with current client versions) to run some or all clients with an interop validator set?


### 2021-01-28

**mratsim** 12:13
It might need updating: https://github.com/eth2-clients/multinet

**dapplion** 14:34
Thanks! Def need updating tho

**dapplion** 14:36
For sync there's a key metric = min distance between a peer and a node to consider triggering a finalized sync. Seems like Lighthouse has it set to 2 epochs while Prysm 1 epoch (not versed in all languages so I might be wrong). Could each team share if there is a reasoning for this values?

**dapplion** 14:38
Also, most clients seem to wait to have some min peers before starting a finalized sync from them. Do team have any experience or advice on what is good min peers value and why?

**mratsim** 14:46
Only votes for the last 2 epochs count. So a client can considered itself synced at least when it makes sense for it to vote.

**mratsim** 14:47
Nimbus considers itself synced when it's within the last 2 epochs as well.

**dapplion** 14:49
Thanks! Does Nimbus has a notion of min peers for syncing?

**mratsim** 14:50
There is a warning if you have low peer count but no low peer count doesn't prevent syncing.

**agemanning** 14:52
For us, there is a race-condition of sorts. If we start syncing with a peer, we fix a specific slot to sync to. In the time it takes to sync, the chain is likely to have advanced. We repeat the process. If the sync process is slow then the difference between our head and the peer we are syncing from grows a bit. We consider 2 epochs synced, because there's not too much overhead to ask for individual blocks in the same process that occurs if a synced peer forks or deviates from our current head slightly

**agemanning** 14:52
We dont have a min peer count to start syncing. We can sync with a single peer. We are careful about eclipses via our discovery mechanism

**dapplion** 14:53
Would it be possible if you were connected to a single peer (attacker) to get fed a wrong finalized fork? If then, the node connects to good peers who continue on the main fork (now conflicting), could the node recover on its own?

**mratsim** 14:54
It will replay from the fork and will recover though it will be busy because replaying is costly.

**mratsim** 14:54
also we randomly accept peers to avoid eclipse attacks.

**dapplion** 14:55
Thanks! Would you mind linking to the relevant code that handles eclipses?

**agemanning** 14:56
A single peer (who is a valid validator) could feed a chain with lots of empty and a few valid slots (this wouldn't be finalized however) after a good peer sent the correct chain, fork-choice would select the honest chain (with the most validator votes)

**agemanning** 14:58
The code is somewhat complicated, I can link you. But essentially its based on kademlia queries. We pick a random distance and find nodes close to that distance. We dont return the query early until all nodes close to a random distance have been contacted.

**agemanning** 14:58
It makes it hard for an attacker to generate and posses sall nodes closer to random distances than we can find on the DHT

**agemanning** 15:01
Basic query logic is here if you are interested: https://github.com/sigp/discv5/blob/master/src/query_pool/peers/closest.rs#L127

**dapplion** 15:03
Thanks! Related, do you have practical testing or historical reasoning on this value, and why not 1? (from Lighthouse's ChainCollection)
```rs
/// The number of head syncing chains to sync at a time.
const PARALLEL_HEAD_CHAINS: usize = 2;
```

**dapplion** 15:27
Do you keep track of peers that have banned you and avoid connecting to them for some time?

**agemanning** 15:44
Yes. It used to be unlimited. There are issues with networks with a high degree of forking. If the forks are very long, think 1000 blocks, syncing many in parallel is highly imeffecient as you download many duplicates. 
If you only do 1 at a time, you could get stuck on a non canonical fork for a long time when another could make it obsolete.

**agemanning** 15:45
Peers that ban us disconnect from us. We just find other peers to fill reach our target peer count

**dapplion** 15:45
What prevents you from finding the same peer again?

**agemanning** 15:46
Nothing, but if it has banned us it won't accept a reconnection.


### 2021-02-02

**pestilence2960** 00:29
Not entirely sure which channel this question would best to ask this, but a quick one: is 30311 used by anything eth-related? Suddenly getting a lot of (blocked) connections here on my staking machine that I don't recall seeing before.

**protolambda** 04:08
I don't recognize the port, but it looks similar to 30303 which is used by eth1 nodes for TCP (regular p2p traffic) and UDP (discovery). And 30301 is used by some discv4 discovery bootnodes iirc. I think they recently enabled discv5 in Geth, sharing the discovery layer with Eth2, maybe that's what you're seeing. Just guessing though, not enough context. Maybe <@194432762315407360> knows


### 2021-02-16

**dapplion** 21:46
Is there any reason or issue to keep a certain ratio of inbound vs outbound peers? i.e. any issues with having ~100% of your peers inbound?

**ajsutton** 21:58
You'd be much more susceptible to an eclipse attack in that scenario.  Having a minimum number of outbound peers ensures that you chose at least some of your peers.


### 2021-02-17

**dapplion** 07:20
What specific numbers are you targeting in your implmentation?

**ajsutton** 08:02
I don’t remember off the top of my head. I think it’s 10% are entirely randomly selected outbound connections.


### 2021-03-05

**dapplion** 23:00
In Lodestar during sync we get disconnected from our peers relatively often with reason `Client has too many peers`. I assume it's because our score isn't higher than synced nodes so we are more likely to get disconnected. If true, is that expected? Is it possible to maintain a more stable peer set during sync with the current score rules? There are goodbyes from all clients


### 2021-03-06

**ajsutton** 06:31
My impression is that there are a very significant number of nodes which don’t accept inbound connections meaning the ones that do tend to be quite heavily in demand and you get these too many peers rejections a lot. 
The flip side is that if you ensure your ports are open so inbound connections work I’ve found you wind up getting all the peers you can handle. Takes a bit for discovery to make your node known enough but definitely much better connectivity.


### 2021-03-23

**dapplion** 17:58
How long it takes for your eth2 clients to validate an aggregate attestation from gossip (process slot + bls agg verify-s). On Prater Lodestar is doing at 14-16ms


### 2021-06-29

**brockzillla5849** 23:07
Who is supposed to pay the server fee for hosting the beacon chain?

**brockzillla5849** 23:17
because the only way i see a shard working is by having the chain hosted on a server cloud for easy shard implantation.............

**ajsutton** 23:17
<@!848401002108682261> Please stop posting the same comments across multiple channels (and servers).

**brockzillla5849** 23:19
still didnt answer the question?

**ajsutton** 23:22
I think you've fundamentally misunderstood how the chain works.  I'd suggest reading the introductory resources listed at http://eth2.info  as a starting point.

**brockzillla5849** 23:26
who is hosting the chain? rpc an ipc calls dont call it anymore? adrian you dont know how the chain works.....if i have the lead beacon chain node then whole network tries to hook up to one node rpc ipc calls kept kicking me off so i had it put into the cloud thanks to a friend of mine Woz

**brockzillla5849** 23:30
current slot on my time is 1515500


### 2021-06-30

**hudsonjameson** 01:07
Hey <@!848401002108682261> please do not post the same comments across multiple channels/servers. Give time for people to answer your question and if it isn't getting answered try a different venue (Reddit, Twitter, etc.)

**brockzillla5849** 02:56
still didn't answer the question.

**tqpcharlie** 02:56
no one person hosts the chain, every node hosts a copy of it.

**sky.cactus** 02:56
> who is hosting the chain?
Everyone is.

**sky.cactus** 02:57
Every user of Ethereum has a full copy of the entire database and runs the entire execution environment.

**brockzillla5849** 02:57
no someone has the lead node....

**sky.cactus** 02:57
There is no leader, there is no authority.

**brockzillla5849** 02:57
the block count comes from the one person giving out the slot numbers......................................

**sky.cactus** 02:57
All clients on the network are equal to each other, no one has any preferential treatment.

**tqpcharlie** 02:57
the block count is automated... ?

**sky.cactus** 02:58
Blocks are currently produced by a "game" (proof of work).  The game takes about 14 seconds on average to play and the winner is the first person to solve a particular puzzle.

**brockzillla5849** 02:58
yes it is

**brockzillla5849** 02:58
automation the blocks are blank

**sky.cactus** 02:59
Anyone can participate in this game (mining), and the winner is different each round.

**brockzillla5849** 02:59
then validator validates the slot the blocks are assigned numbers an the they are filled with transactions

**tqpcharlie** 02:59
I think <@!848401002108682261> is talking about the Beacon Chain.

**tqpcharlie** 02:59
but idk

**sky.cactus** 02:59
If you are talking about proof of stake, there is a selection system for deciding who is next.  Look for articles on RANDAO for details.

**brockzillla5849** 02:59
notice how RPC went to gRPC

**brockzillla5849** 03:00
i had to host the chain on the cloud

**sky.cactus** 03:00
You can run your client wherever you like.  On a computer at home, or in the cloud, or you can outsource hosting to a third party.

**sky.cactus** 03:00
Everyone who uses Ethereum and/or participates in consensus has a similar choice.

**brockzillla5849** 03:00
beacon chain is being mined by eth1 miners look at a tx score

**tqpcharlie** 03:01
yes, you can host a node on cloud services, but that doesn't mean someone controls the block numbers

**brockzillla5849** 03:01
its slot number produces 10 blocks per slot

**brockzillla5849** 03:04
i have a node that is counting out the slots then its handed over to validation aka eth1 miners for block registry. go check eth1 miner mining beacon chaoin blocks

**brockzillla5849** 03:06
eth1 miners are giving out the block numbers for beacon chain does that mean they are already intergraded?

**brockzillla5849** 04:30
beaconcha.in is where u can view the eth1 deposit via MV3

**brockzillla5849** 04:35
something is wrong with etherscan.io an beaconscan.com


### 2021-08-07

**bd_0** 08:29
Hi everyone, I want to ask few questions regarding spam prevention at the p2p interface, more specifically at the gossipsub domain. I've read the spec and went through the rationale, but I couldn't figure out what are the spam prevention measures taken at this level. Gossipsub-v1.1 has some flags for peer scoring and that is the main way for dismissing peers that spam (although this is on local level, as each node maintains the reputation list for his peers). However, I don't see those flags used (at least they are not defined in the spec). I see that Extended Validators are defined and each message is classified as ACCEPT, REJECT or IGNORE, which based on this classification the peers would be scored, but again I don't see how the P4 penalty would be triggered as the P4 flags are not explicitly defined.

My main questions are:
- What happens if the nodes spam the network with junk messages that result in IGNORE?
- What happens if the nodes spam the network with junk messages that result in REJECT?

Basically my concern is that nodes can spam the network with junk messages, without being punished/slashed as they don't violate any of slashing rules and also peer scoring rules. 

I couldn't figure out at this point from the specification how much the peer scoring features are used as in the specification this is mentioned "Note: Gossipsub v1.1 introduces a number of additional parameters for peer scoring and other attack mitigations. These are currently under investigation and will be spec'd and released to mainnet when they are ready.", however reading various github issues P4 weights are mentioned and other peer scoring features. 
In my opinion the spec should have more explicit description on this topic.


### 2021-08-12

**sauliusgrigaitis** 10:36
You can read about Gossipsub 1.1 scoring here https://github.com/libp2p/specs/blob/master/pubsub/gossipsub/gossipsub-v1.1.md . Application specific spec 
is here https://github.com/ethereum/eth2.0-specs/blob/dev/specs/phase0/p2p-interface.md . These documents together should give a good picture. REJECT eventually should lead to a ban, so the spammer will need to figure out how to reestablish its score. IGNORE is a bit more tricky as often it's about the cases where it's not clear whether node is misbehaving or it's just a network condition, so spamming is more viable via IGNORE messages. We will see if the setup is good enough after The Merge as then it will be much high motivation to attack the network.

**bd_0** 14:05
Hi, thanks for your response. I've read the documents in depth and i agree REJECT is not big concern. However from the gossipsub-v1.1 spec, as I understand it there are no default weights set for the P4 score and in my understanding if those are not set then that score is not taken into consideration. The p2p-interface spec (both phase0 and altair) doesn't include any specific weight parameters for the peer-scoring function, so it is very unclear from that standpoint. From my current reading and understanding, there is a spam attack vector by flooding the network with messages which result in IGNORE. Those messages won't be propagated further nor delivered in the layers above, but I think it is important consideration because they require processing power from the peer.

**bd_0** 14:07
and as I see the native spam protection measures (i.e. the peer scoring function weights and params) from gossipsub-v1.1 are not leveraged (at least it doesn't look like it is, I need to check actual client implementation as the p2p spec is a bit ambiguous in the part) so the REJECT messages are not banned either

**bd_0** 14:12
also the peer scores are local (per node) and probably this is sufficient for eth2 as sybil attacks would be hard to do (assuming the validator requirements), but probably the local scoring is not enough spam prevention measure in cases of coordinated spam attack, even if the gossipsub-v1.1 params are leveraged


### 2021-08-18

**djrtwo** 22:08
We're moving <#682024484689149955>  and <#595701087499976854> into the graveyard as part of a larger server cleanup. Please utilize <#646778960830660623> for these topics


### 2021-08-19

**agemanning** 05:52
<@!825130769902731284> - I think you may be missing duplicate filtering. 
In order to spam gossipsub, you cannot send the same message many times. Doing so will just get filtered (if we have seen it before) without any extensive processing. If you want to send mesages with slight modifications, most of the time the messages are signed and you'd need to be a valid validator to have a valid signature of the modified message. If you give bad signatures, you'll get kicked, if you are a validator and you provide valid signatures but your messages are junk, you'll also get kicked. 

Do you have a specific example of what messages you would be spamming? If they are non-unique they will get filtered. Perhaps a specific example of which messages you are spamming, i could help pinpoint the exact rules which may handle it.

**agemanning** 05:54
The gossipsub scoring parameters have been proposed amongst clients, but ultimately each client will tweak and modify their parameters based on the network. We are currently re-adjusting ours as we see some changes in the network behaviour with higher validator counts

**bd_0** 12:21
<@!498009160982724610> thanks for the detailed reply. I am not concerned about the duplicates as as you mention those are filtered out, but junk messages with slight modifications in the scenario where the message producer is an active validator (thus the messages are signed properly). Could you explain the "kicking" part in more details? 

My concern is what happens if a lot of active validators (let's assume coordination) start producing unique messages which are signed properly, but when 'Extended Validator' logic is applied for their processing they result in IGNORE (as specified here: https://github.com/ethereum/consensus-specs/blob/master/specs/phase0/p2p-interface.md#the-gossip-domain-gossipsub). So the messages are being flagged as IGNORE on gossipsub level, thus they are not propagated on higher level and the consensus rules for slashing are not triggered.
As an example, let's say the topic is `beacon_block` (global topic) and the message is containing a block from a future slot, but every time the block is different (thus message is unique). 
Is there a mechanism to kick out such validators, and is this a concern for network congestion? This is purely at gossipsub network level.
Basically what is blurry for me is what is the protection against such validators.

Let's ignore the questions if this is a reasonable attack from game theory perspective and why would someone do this, but view this purely from a practical feasibility perspective.

Also don't you think there should be more details about the gossipsub peer scoring params on the spec level (at least some reasonable defaults)? Maybe just for the purposes to give more context and their purpose.

**bd_0** 12:25
Also are the spam protection measures offered by gossipsub-v1.1 enough for the eth2 network or more robust spam measures are needed? The peer scoring that gossipsub-v1.1 provides is local (each peer manages it's own scoring list which is not shared)

**arnetheduck** 14:06
you can, to a certain extent, craft messages that are unique and spam these to your neighbours - but you cannot really do much more - the cost to you is about equal to the cost for the rest of the network - you do not even have to be a validator to do this kind of spamming (the signature check confirming that you're a validator is done last because it's generally the most expensive one), but the important point to understand is that you need to spend an equal amount of sending bandwidth as the amount of "damage" you can cause - there's no amplification factor to exploit (per IGNORE)

**arnetheduck** 14:10
> As an example, let's say the topic is beacon_block (global topic) and the message is containing a block from a future slot, but every time the block is different (thus message is unique). 
specifically to this example, a block with a future slot will be ignored - the only thing you've accomplished is that you've wasted a bit of bandwidth sending the block data to someone else causing them to throw it away and ignore it - "the network" as a whole will never see it.

**bd_0** 21:02
thanks for the response, but I guess the amplification comes in when group of validators coordinate (again not implying if it is profitable or any specific reasons), obviously just sending messages as a single peer to the local peers doesn't mean anything


### 2021-08-20

**agemanning** 00:37
This is a bit clearer. 
So a lot of network security, like DoS attacks falls into the domain of client implementors hands, not the consensus-level specification. Clients often implement various caches for network traffic as an example and need to make sure the way they are handling incoming traffic is not vulnerable to various attacks. The network specifications aren't really there to handle all the various network attack vectors. 
That being said tho, as you've seen we do specify which messages should be rejected and which should not be propagated. 
Lets take your example where one or many validators try sending many unique future blocks. 
The specs say we ignore the message. So if its flood-publishing, its sending it to all its peers not just mesh peers. Because we ignore it, all the peers that receive it, shouldn't repropagate it and it shouldn't flood the network. I.e the message should only get sent to the malicious peers immediate connections. In lighthouse, its handled here: https://github.com/sigp/lighthouse/blob/unstable/beacon_node/network/src/beacon_processor/worker/gossip_methods.rs#L342

As you can see, we have implemented our own peer scoring system and peers that send us a future block get penalized. If they do this enough they will get kicked and banned. Thus if the node is a validator, Lighthouse nodes will ignore its attestations and real blocks if it offends enough of the lighthouse nodes. Our scoring system is not in the specifications, this is up to each client team to handle. I can't speak for other clients, but assume they are doing a similar thing

**arnetheduck** 09:13
another important point with regards to the network level of things is that you don't need to be a validator to participate in the protocol! anybody can send data to another node, but all honest nodes on the network will ensure that only valid data from validators will be _propagated_ - what this means effectively is that although a well-funded effort to knock a single node off the network is fairly easy to pull off, the network as a whole remains resilient because it would be expensive to knock out many nodes this way


### 2021-08-24

**agemanning** 04:48
There are some substantial changes happening soon in libp2p and we should probably coordinate/update specifications to suit. Specifically, upgrading multistream select to protocol-select (https://github.com/libp2p/specs/pull/349). This is like the multistream-select-2 we were talking about way back. Also, it looks like the encryption protocols is going to be split out and added into multiaddrs (https://github.com/libp2p/specs/pull/353). 

I guess this is for everyone to be aware of upcomming changes and provide feedback. Also we should coordinate and probably follow the suggested rollout phases amongst clients.

**nishant0** 08:52
Until the specs are finalized and implemented into the respective libp2p implementations it would be hard to finalize this. But if we were to provide an upgrade path for this:
-> Support both multistream select + protocol-select for a while so that it remains backward compatible.
-> At a decided HF, make protocol-select as the only stream negotiation protocol across all clients. Unless we have reasons to keep using multistream select. 
-> These changes would also apply to the new multiaddress types

**agemanning** 11:33
There is an outline for a potential upgrade process from multistream-select: (https://github.com/libp2p/specs/blob/3a0c2f382cdb75d573e37333263359317487788c/protocol-select/README.md#transitioning-from-multistream-select). 
We can have a transitional period supporting both, i think its just a matter of co-ordination with all client teams to get a good portion of the network over to the new protocol before removing backwards compatibility. Not sure if we need a HF to do this.

**nishant0** 11:38
we cant really remove support for the multistream select, until we are sure that all clients running in the network support the new protocol. Some node operators only update unless absolutely necessary(HF). Also it gives all clients a specific point till which they know they can safely drop off support for the older protocol.


### 2021-08-25

**Deleted User** 13:07
Hi everyone,

This is Max (https://github.com/mxinden/), maintainer of (rust-) libp2p, engineer at Protocol Labs, one of the authors of the above discussed _Protocol Select_ (https://github.com/libp2p/specs/pull/349) protocol specification and the _Security-Protocol-in-Multiaddr_ (https://github.com/libp2p/specs/pull/353) proposal.

Great to see the two proposals mentioned here. Both of them are still at an early stage. Given that they are at the core of libp2p, I think it is worth being aware of them already.

Happy to answer any questions, either here or via mail. Also, feel free to send any general libp2p questions my way.

<@!498009160982724610>  mentioned a regular Ethereum 2 call. In case you want to discuss the two proposals there, let me know.


### 2021-08-31

**potuz** 23:35
I have a silly question sorry if it doesn't belong here. On the topic of trying to enforce peers allowing inbound connections. How about a handshake that goes: HELLO here is my address, you can dial me -- and then the second peer dials directly. Wouldn't this require manually changing clients in addition to closing ports to bypass?

**ajsutton** 23:41
I suspect there's a potential risk of DOS attacks in there but it could potentially be mitigated by attempting the return connection on the ip the original connection came from and things like that.
However, I don't think you really need to have a protocol like that.  If we added a new RPC to retrieve a peers enr (or multiaddr) or maybe just added it to the metadata response, clients could choose to then validate that, possibly as part of prioritising which peers to keep when they reach their limit. If the majority of nodes with open ports implemented that check it would make it extremely hard for peers with closed ports to hold onto enough peers and they'd essentially be forced to open their ports.

**ajsutton** 23:42
The key advantage we have here is that it's the nodes that already have open ports which are both required by nodes that have closed ports and are in the position to check and enforce their peers having open ports.

**ajsutton** 23:43
Personally I'd like to see more nodes have open ports but I'm still a bit wary of making it a hard requirement.  It's very useful to be able to quickly spin up a node without having to mess around with firewall rules etc and we want users to be able to run nodes even if they're moving between different networks a bunch.


### 2021-09-01

**nishant0** 07:07
Also relevant to add would be that not all nodes have the ability to open their ports. With IPV4 addresses being in short supply some ISP/VPS providers do not provide you with a static address and along with that the ability to receive traffic through a public port. Also some users run their node through a VPN, where this might not be an option too. Don't think we can make this a hard requirement without cutting off a non trivial amount of node operators.


### 2021-09-04

**pg4886** 14:55
maybe not relevant to the channel but maybe someone can point me to the right direction: is it possible to quickly validate connectivity on p2p layer ? I'm thinking something like `echo  '\x00\xHELLO_MSG' | nc -u node 30303` that would trig an answer from the node

**pg4886** 14:57
my current case is debugging a k8s loadbalancer but that would super useful in many situation


### 2021-09-05

**agemanning** 11:41
Some nodes support discovery on UDP. Discovery starts its handshake with a specific packet and provides a response to establish a handshake. 
Nodes also support libp2p on TCP where we negotiate the encryption with multistream select. I've not done it before but I think you could nc a request for protocols. would have to look up the multistream select specs.

**Deleted User** 14:00
<@!720696269978337280> would https://github.com/mxinden/libp2p-lookup be of any help?


### 2021-09-10

**pg4886** 07:38
<@!498009160982724610> <@456226577798135808> thanks for your answers ! libp2p-lookup look like a super nice tool, i'll look on it. In the mean time i fixed my immediate issue, but the case will probably pop again in other situation so i have now more food for thought  )


### 2021-09-21

**arnetheduck** 08:26
one longer-term option is to also support QUIC - that gives some options for hole punching and the like that can make life easier to establish direct connection


### 2021-09-22

**ghosts_in_the_code** 15:23
Noob here, after sharding, is there any info on how p2p layer will work to defend against an attack? More specifically how will nodes discover and signal to nodes on different subnets that they need to now coordinate.

**pietjepuk** 21:40
What changes from the current situation with sharding? Won't there just be a lot more subnets than there are now?


### 2021-09-23

**ghosts_in_the_code** 03:36
Not sure. I figured nodes from all subnets will have to coordinate if they want to defend against a 51% attack.

**ghosts_in_the_code** 03:37
Cause accepting minority fork needs to be done socially, not in-protocol.

**ghosts_in_the_code** 03:37
(if I understand correct)


### 2021-10-06

**luigylemon** 13:20
<@799468076080955403> https://shsr2001.github.io/beacondigest/notebooks/2021/07/19/measuring_decentralization.html the fact 8 entities can disrupt the liveness of the network is worrying. Would you however rank this metric as more worrying as the dependency on cloud VPS providers? Like say Amazon or  Google. Is there ever been a study on this?

**luigylemon** 13:20
Btw great article. <:PogChampPepe:818904458335354970>


### 2021-10-19

**nashatyrev** 14:35
On merge event we hit the issue when Teku was regularly disconnecting Lodestar due to exceeding block request rate limit. 
In chat with <@!688748669268132001> we found out that there are no any limits settled in the spec and each client limits inbound/outbound requests (or does not limit at all) according to its internal options.

From my perspective it makes sense adding ReqResp rate limiting rules to the networking spec.

**nashatyrev** 14:41
However instead of hardcoding rate limits I would suggest to add a ReqResp error code `RateLimitExceeded` which would allow more flexible traffic limiting. I.e. a serving node could dynamically limit the traffic according to it's current load while a requesting node may dynamically adopt its request rate without a risk of being disconnected and downscored

**nashatyrev** 14:44
That approach could also be helpful for small networks when a number of peers low, but they could serve requests at higher rates. E.g. due to Teku conservative rate limits a test net with just 2 nodes syncs very slowly

**nashatyrev** 14:56
There are possible options of how `RateLimitExceeded` could work:
- either per ReqResp message type or globally across all types. I would prefer the first option here since e.g. ping/metadata messages are expected to be less frequent than e.g. block requests
- error message may contain a cool down time period after which messages could be sent again (I've seen a couple of stock exchange trading protocols which utilize this option)
- If `RateLimitExceeded` errors are ignored by the requesting side (e.g. > `N` errors were sent during some time frame) then the peer could be disconnected and downscored

**nashatyrev** 15:05
A different possible option for rate limiting is the maximum number of concurrent requests. 
E.g. if this number is `1`  then requester must not send a new request until receives response to the previous one (I believe this is how RLPx works)


### 2021-10-20

**arnetheduck** 07:13
the simple solution here is that the server withholds the response until the client is within the quota - this avoids the need for complex error handling, decreases chatter, avoids roundtrip timing issues and is trivial to implement - the rate limiting happens "naturally" at the pace that the server is willing to serve and the client can judge how good a server is by the only metric that mattters: how many valid blocks is this server giving me, per second

**nashatyrev** 10:02
Right, this looks like the latter option I suggested (with parallelism of max `1`). And it looks more simple and natural to me as well.
However that may work weird for ping/metadata requests. I.e. if a node assumes max rate for ping as 1 request per 10 seconds, what should it do when receiving an extra ping request? From the other side should we rate limit ping/metadata requests at all?

**arnetheduck** 10:58
well, one thing to keep in mind is that ping requests are pretty useless from a utility point of view - they basically announce that you have nothing important to say - re parallelism, there's a case to allow multiple parallel requests up to some limit, but again, this "naturally" solves itself if you limit processing to one at a time per node - this allows clients to pipeline requests and avoid roundtrip latency, but by serving them one by one according to a budget, if they send too many, some will simply time out - and if you have too many requests timing out, you eventually disconnect (regardless if they're pings or block requests)

**arnetheduck** 11:00
from a performance point of view, you might make 1-2 block requests in parallel - one in-flight and one queued - beyond that, you don't have much to gain as a client - if you're doing more, you're _likely_ buggy or spammy

**arnetheduck** 11:01
the beauty of this solution is that you don't need to add anything to the spec, and you don't have to worry about compatibility over time with different versions of clients

**nashatyrev** 11:10
Totally agree except I believe it should still be added to the spec for all clients to be in line with this rate limiting scheme. 
Currently spec doesn't prevent you from sending as many parallel requests as you like. 
I'm also tending to limit max parallel requests (to `2`) on per message type basis.


### 2021-10-21

**nashatyrev** 09:47
<@!449019668296892420> just created a spec PR: https://github.com/ethereum/consensus-specs/pull/2690

**jlokier** 14:11
From a performance and throughput optimisation point of view for things such as downloading blocks, I think it's mistake to (a) limit parallel request depth to 2, and (b) have the server process only one request at a time.  Both of these limits pessimize throughput in some circumstances.

**jlokier** 14:13
For (a) I believe the number 2 is based on the assumption that it's enough to prevent gaps in processing and data flow. But when the network bandwidth-delay product is high compared with the server's processing time, there will be gaps in the data flow with 2 in flight requests that would be closed with 3 in flight requests (and 4, 5, etc depending on the product). That means throughput will be higher with more than 2 requests in flight, even from a server that processes only 1 request at a time.

**jlokier** 14:16
For (b), the simplest case for processing more than one request in parallel, if you have them, is probably local database access. Local storage is like a mini network with its own round trip time. For maximum throughput the storage system needs multiple requests in flight, and one of the ways to ensure that is by servicing multiple requests in parallel when you have them,

**jlokier** 14:39
RLPx allows concurrent requests, and this is the reason some RLPx sub-protocols have a `requestId` field, because responses can be sent in a different order than corresponding requests.  Even sub-protocol versions without `requestId` (`eth/65` and below) allow out of order responses, but the client must do a bit more work to figure out how to handle those replies, if it chooses to send multiple requests in flight.

Example from https://eips.ethereum.org/EIPS/eip-2481
> Let’s consider a client making many simultaneous requests for `GetBlockHeaders` to one of its peers. By nature it can not be guaranteed that the expected responses arrive in the same order as they were sent.

**nashatyrev** 14:50
<@!807285075736789062> that totally makes sense! Constant `2` was kind of starting point. Actually there is no much difference between `2` and e.g. `64` requests for a slow server to put into its queue. May be you could copy your ideas to the PR above?


### 2021-10-29

**dapplion** 13:24
Reviewing our peer discovery strategy to join the required subnets, I'm incentivized to stay connect only to nodes already subscribed to many (or all) subnets at once. This tend to be big nodes supporting many validators, while smaller nodes that may be only subscribed at 2 subnets at once should be dropped eventually. What strategy do other teams use to prioritize peers in order to propagate attestations in time?


### 2021-10-30

**dapplion** 17:55
Any discv5 wizards out there?


### 2021-10-31

**pawandhananjay** 19:17
Lighthouse doesn't directly distinguish between peers that are connected to one vs many subnets. 
While doing discovery, we ask discv5 to return some number of nodes that are in the required subnet(s) and then dial all of them.
We enforce that we do not disconnect from these subnet peers from our end (because of bad scoring) until after the attestation duty has passed.
As long as the peers that are subscribed to fewer subnets maintain a healthy score after the duty has passed, we don't kick them. 
We also cache recently seen enrs so that we can directly dial them without doing another discovery search.


### 2021-11-01

**dapplion** 14:47
Tho connecting to peers that announce specific subnets in their ENR that doesn't mean you'll have peers on that libp2p topic or that would get any mesh peers on that topic. Do you track those metrics when prioritizing which peers to disconnect vs keep?


### 2021-11-09

**nashatyrev** 09:53
That topic may become even more interesting in the light of upcoming Merge. 

On the beacon mainnet my peer (without validators) had about 47 of 50 connected peers with subnet subscriptions, meaning that the current beacon main net is mostly validator nodes (47 of 50 was just a single snapshot and is not pretending to be a statistics)
After the merge the proportion of validator and non-validator nodes would most likely significantly change in favor of non-validator nodes. (should we expect just 20% or 5% of all nodes would be validating?)

Would validating nodes become eagerer for other validating nodes to be connected to? (because it would probably be harder to find and connect to nodes with subnets)
Would it significantly change network topology? (e.g. would it naturally form validator and non-validator subnets weakly connected?)
Does it probably make sense to obligate non-validator nodes to persist on at least 1 subnet?

**potuz** 10:19
How can you force a non-validating node to do anything?

**potuz** 10:19
I suppose if all clients don't take peers that aren't subscribed that would naturally lead to that situation

**nashatyrev** 10:36
Yep, sounds like a solution


### 2021-11-17

**bd_0** 00:30
Is there an estimate on the number of consensus messages a validator needs to verify for each slot, or any stats around this? I know this is very dependent on the validator's duty for that slot, and also there is uncertainty of the frequency and quantity for some of the messages such as voluntary exists, attesters slashings and proposer slashings. 

In general is it safe to assume that when the "uncertain" messages are excluded, each validator would:
- as a block proposer the validator will need to verify up to 128 attestation messages (aggregated)
- as an attester the validator will need to verify up to 1 message (for the block received from the proposer for that slot, if received within the 1/3 of the slot time)
- an aggregator will need to verify up to 128 attestations

All of them will need to produce one consensus message per slot (`Aggregation` or `SignedBlockData`)? 
For context: I am trying to do a feasibility study and analysis on using zk proofs for the consensus messages (i.e making the validator messaging private), and trying to determine how much additional latency each validator would incur based on the input and output messages

**nishant0** 11:38
For purposes of having an easy estimate we can only focus on 4 topics:
-> beacon_block topic
-> aggregate topic
-> attestation_subnet topic
-> sync aggregate topic


If we look at mainnet today with approximately 250,000 active validators then we can deduce the following figures:

`Committee_Count_Per_Slot` = 61
`Aggregators_Per_Slot` = 7808
`Validators_Per_Subnet` = 122
`Sync_Aggregators_Per_Slot` = 64

Since our `aggregate` is a global topic, every validator will have to verify them. However with close to 8000 aggregates floating around per slot, only a subset of them are able to be propagated and verified by each node on the network.  If we factor this at 10%, then roughly 800 aggregates are processed per node in a slot. 

If a validator is part of a subnet, then it will have to verify all the messages in a subnet. 

*block* topic -> Each block has 2 signatures to verify which is the proposer signature and randao signature. 

*aggregate* topic -> Since each aggregate has 3 signatures to be verified in them, we can estimate the total amount of signatures to be verified at 2400.

*attestation* subnet -> with 122 validators per subnet, you would be verifying 122 signatures.   

*sync_aggregate* topic -> with 4 sync subnets and each having 16 target aggregators you would have 64
aggregates per slot.  Therefore in total the average validator would have to verify 192 (64 *3) signatures per slot. 

In total, the average validator would be verifying 2716 signatures per slot. Of course all clients employ a lot of batching and optimizations so that we do not actually have to verify this total in every slot. But this would be an estimate of the load that the average validator goes through per slot. For any proposer/attester to produce a consensus message(attestation,aggregate,block) performing the above amount of signature verification would be the prerequisite.

**nishant0** 11:38
If you are looking at the extra 'cost' per validator, then you can solely focus on the attestation subnet topic.

**bd_0** 17:08
Thanks a lot <@!476250636548308992> , very helpful info. I have underestimated the amount of messages by a bit, but this totally makes sense. Also regarding the signatures and the messages distinctions, it looks like the numbers above are for the signatures inside a message. My idea is to have the whole message packed into a zkProof, so the additional cost would be for the whole message, not for the concrete data inside. If I am solely looking for the average number of incoming messages, then I think the following numbers would make more sense:

block topic -> 1 message

aggregate topic -> ~ 800 messages

attestation subnet -> 122 messages

sync_aggregate topic -> ~ 64 messages

In total, ~987 messages would need to be verified before producing a consensus message. Also I assume those are the lower boundary numbers, as at some circumstances multiple messages can be received (i.e multiple block proposals, etc).
Regarding optimisations during verification I assume those computations can be parallelised to some extent, but will research this further and how each client is handling this. 

Please let me know if my logic regarding "received messages" makes sense


### 2021-11-18

**nishant0** 01:29
Since you are wrapping the whole message, then it makes sense to only focus on the message rather than the amount of signatures. 
> Also I assume those are the lower boundary numbers, as at some circumstances multiple messages can be received (i.e multiple block proposals, etc).
Multiple block proposals can only happen if there are either some deep forks happening or a malicious proposer ends up proposing 2 blocks in a slot, so it is pretty unlikely to happen.
 
However the main factor that influences the expected message rate would be the current active validator count as that affects number of committees, number of validators per subnet, etc. So if you have the validator count growing, this will lead to the message rates in the aggregate and attestation subnet topic also growing. 

> Regarding optimisations during verification I assume those computations can be parallelised to some extent, but will research this further and how each client is handling this. 
Yeap, all clients as far as I am aware do batched signature verification. This allows multiple messages  to be verified with a single final exponentiation .
https://ethresear.ch/t/fast-verification-of-multiple-bls-signatures/5407

**bd_0** 12:40
makes sense, thanks again


### 2021-11-24

**bd_0** 13:25
hey <@!476250636548308992> after rereading this multiple times, I think there is something wrong with the calculation. Isn't the number of aggregate messages per slot = committe_count_per_slot * num_aggregators_per_committee (16)? If this is the case the number of aggregate messages per slot according the above numbers would be: 61 * 16 = 976. I think this `8000 aggregates floating around per slot` refers to `8000 attestations/unaggregated floating around per slot`, but assuming a beacon node serving a single validator (which is an aggregator) they need to be subscribed to a single `beacon_attestation_{subnet_id}` topic, and for this topic they would receive only the attestations for the committee (128 messages). So is it safe to say that a beacon node serving a single validator (which is an aggregator) would need to validate roughly:
- 128 messages from the `beacon_attestation_{subnet_id}` topic
- 976 messages from the `beacon_aggregate_and_proof` topic  (assuming all the messages from the network are received, or is it safe to assume that around ~10% would be received here?)

**bd_0** 13:25
please let me know if my reasoning is incorrect here

**nishant0** 22:44
You are right here, i added in the total unaggregated count by mistake. 976 should be the right number, and makes a lot more sense.

**nishant0** 22:46
Nodes usually do not process all the aggregates they receive, but since you intend to wrap the message it is fine to use 976 for your calculation


### 2021-11-25

**bd_0** 00:21
Thank you

**bd_0** 00:28
Does anyone know if there is a data available for the network stats of a beacon node (or any "monitoring" stats at all)? For example data such as messages received, messages propagated, beacon node <-> validator client networking stats, validator "idle time" (the amount of seconds when the validator is not producing attestations/creating blocks, etc)? Of course those should be averages, as I assume the variance between different beacon-nodes could be huge, or maybe a curated data set with those stats? 
I haven't found anything yet (besides validator data from beaconcha.in and beaconscan), and I assume the best way would be to run a beacon node and find it out myself which I look forward to do as a last resort. I think having such public data (or averages dataset) would be generally helpful for various types of research.

**nishant0** 01:44
I am not aware of any open platform that can provide you those details. Unfortunately for the granularity you are looking for it might be best to run a node


### 2021-11-27

**lightclient** 06:03
Just came across this paper https://cnitarot.github.io/papers/eth_fc2021.pdf

**lightclient** 06:04
"Under the Hood of the Ethereum Gossip Protocol"


### 2021-11-29

**ohgodagirl** 06:21
Thanks for sharing. 👍


### 2021-12-14

**pcaversaccio** 12:21
question: how is Ethereum networking, ENS etc. prone to bitsquatting (https://en.wikipedia.org/wiki/Bitsquatting) ? Any materials outthere?


### 2022-01-25

**paralin** 00:16
Hi all, released a libp2p-based (go) library & daemon for modular p2p comms, w/ flexible protobuf+yaml config. Supports transports, links, pubsub (NATS), quic-over-websocket, libp2p & drpc, crypto, simulations: https://github.com/aperturerobotics/bifrost (Go) - Feel free to reach out w/ any questions!


### 2022-05-13

**xinbenlv** 14:59
Hi <#646778960830660623>  , I'd like to request for comment for a [EIP-5081](https://eips.ethereum.org/EIPS/eip-5081) to add Expiration to transaction payload, [discussion](https://ethereum-magicians.org/t/eip-5081-expirable-transaction/9208) particular for you to provide feedback on the risk and solution of vulnerability of denial of service attack

**lightclient** 15:57
<@474796222738202636> probably not the right channel, guess <#688075293562503241> is best

**xinbenlv** 17:18
I see. let me post over there. Thank you <@543900561460822016>


### 2022-08-06

**dcposch** 22:15
<@543900561460822016> , Danny and I are organizing a conference focused on attack-resistant peer to peer protocols. Join us for the first ever KademliaCon on Friday, Sep 2, at Stanford.

We have some amazing talks and workshops planned. Details: https://kademlia.notion.site/KademliaCon-Agenda-17ee1f62907742ccb064267c1ad032e3

**dcposch** 22:16
If you have any ideas that'd make a good last-minute addition, please DM. Otherwise, if you're interested in coming, apply here: https://forms.gle/Y995BiguAf96BcyBA


### 2022-08-16

**paulmillr** 23:14
Does anybody care about TOR issue besides me? https://twitter.com/paulmillr/status/1559663942124945408

**.paulharris** 23:18
it's possible that people care, just focusing on a different solution... is there a reason a solution would have to specifically use TOR? Generally statements like 'does anyone care about xxx except me', i see it as clickbait more than anything else...

**paulmillr** 23:21
<@680234424037670912> Of course, if a solution would be able to resolve issues without TOR, it would be great solution. I’ve mentioned TOR because it’s what other networks utilize. For the title: I monitor the news, EIPs, repositories, ethresearch, etc — lots of talk on data availability sampling, sharding, rollups, pbs, etc. No discussions on a censorship-resistant/anonymous routing. This issue is a huge deal.

**paulmillr** 23:24
Wanna know who owns the validators? Just listen to consensus gossip for some time and identify server owners (servers were most likely KYC-ed). Wanna know who sent some tx from some node? Just listen to execution gossip. That can be dangerous. It is actively utilized by blockchain analysis companies.

**.paulharris** 23:32
my 2c...
In context of framing, I don't see much changing until post merge, but relays etc are on the list for things, which would improve, if not completely solve anonymity...  Censorship is obviously always a huge topic, and particularly present at the moment, so we're not ignoring it, but also fair to say that there's a lot going on right now, it may not be the most present issue to solve...
I think its healthy to ensure we don't lose track of things like this, but equally important that we have priorities etc, as ultimately we don't have unlimited resources...

**.paulharris** 23:34
keeping in mind that releases for mainnet merge are iminent, within a couple of days

**paulmillr** 23:36
Merge is #1 today — no issues here. I’m talking about “the next couple upgrades” timeline, not imminent. This is a thing that could take 3-9 months across all client teams, at least.

People developing software for validators for Raspberry PI — awesome. Where would you host it? At your home? What if you live in a country which actively surveils validators? I know countries that monitor and confiscate mining equipment.

**.paulharris** 23:44
its a good time to have the conversation, but I honestly can't predict where it falls in priorities currently in terms of a full scale TOR type concept - keeping in mind that similar solutions for some p2p led to everyone that runs a client being a target, it's a topic I don't think i'd go far into without legal advice to be honest...
All i can say is we're anti-censorship as a stance, and it's something I'd expect that we continue to see steps towards in some way...

**paulmillr** 23:47
Everyone who runs ETH node/validator would also be a target — with, or without new routing. It’s just a matter of time and location.


### 2022-08-17

**parithosh** 10:21
I'm not super deep in the p2p world, but is there some reason why an ethereum node cannot run over tor?

The part that breaks would be UDP, but UDP is just used for discovery (atleast in discv5). But you can turn off discovery and set up the node with static peers. Everything else should happen over TCP anyway. You'd probably need to proactively set some flags as to what address to advertise, etc - but that's possible already. 

The other mitigating factor is that a validator process can connect to multiple beacon nodes, if one is down it will fallback to the other. So you could setup 2-3 beacon nodes and be sure that your information gets across despite of ddos attacks on 1-2 of them. You can set bn's to be on remote vps's or add a VPN on top and you'd probably achieve a decent amount of privacy - of course not perfect.

**sky.cactus** 10:28
I would tentatively argue that configuring a client in a way like you described above is non-trivial right now.  One could certainly imagine what you described being part of a roadmap toward better node privacy, but I think at the moment anything that requires one to be an expert in operating distributed systems and configuring complex network topologies doesn't count as "a feature of Ethereum".

**parithosh** 10:37
Yea of course, but I also don't see us advertising extreme validator privacy as a feature - but it is possible if required. 

re. OPs point about de-anonymizing transactions (in the twitter thread) by tracking which node proposes. That' doesn't really apply. Ethereum nodes gossip transactions, so its hard to pin down the origin node of the tx to begin with, a node proposing a block with a tx tells me nothing about the origin of it. 

The issue of anonymity is knowing where a node is running and being able to DDoS it or $5 dollar wrench attack. That's partially mitigated by using multiple beacon nodes, having one beacon node for attestations and one with moving IPs for proposals, VPN or potentially even a beacon node with Tor. I will concede that it's non-trivial to set these up, It will probably not be a dappnode package default.

**sky.cactus** 10:38
> I also don't see us advertising extreme validator privacy as a feature
Why not?

**sky.cactus** 10:39
I believe the attack vector that allows associating an IP with a transaction is via a partial eclipse attack, which isn't particularly difficult for a motivated attacker (like a government).

**parithosh** 10:39
because we can't advertise what we don't have, by default it is possible to link IPs to validator public keys if you listen to gossip long enough and deploy a wide enough network of listeners

**sky.cactus** 10:39
All you need to do is simulate ~10,000 nodes and you will end up with an incredibly high fidelity view of the network.  Actual number of nodes you need backing that is *much* smaller.

**parithosh** 10:40
Fair enough, but that is just as possible today as it will be post merge

**parithosh** 10:40
we aren't adding a new attack vector

**sky.cactus** 10:40
Agreed.  I think <@943912959057461258>'s argument is that node operator privacy isn't anywhere on the current roadmap, and they believe it should be.

**parithosh** 10:42
I'd argue it is part of the roadmap, with:
- https://ethresear.ch/t/whisk-a-practical-shuffle-based-ssle-protocol-for-ethereum/11763
- https://twitter.com/vitalikbuterin/status/1510878404626763779?lang=en

**sky.cactus** 10:42
I think the recent events are lighting some fires under people to adjust the roadmap because the events increase the probability that we may see a significant amount of government censorship of Ethereum in the near future.

**sky.cactus** 10:43
IIUC, some form of secret leader election definitely helps protect block builders from DoS attacks against them at the time of block building, but it doesn't provide any kind of privacy guarantees?

**sky.cactus** 10:44
If the concern is that your local government will come at you with a wrench if they find out that you are building Ethereum blocks or submitting Ethereum transactions, SLE doesn't protect you.

**parithosh** 10:44
Ah true, it provides some guarantees against proactive attacks but not against privacy itself.

**parithosh** 10:45
Yea, agreed. I guess at the point the saviour would need to be some sort of in protocol mixing, or distributed validator tech.

**parithosh** 10:47
Having a validator split amongst various hosts in different locations, potentially across entities will be a simple-ish way to achieve privacy and resilience.

**sky.cactus** 10:48
Or better support for participating in the network over something like Tor or I2P.

**sky.cactus** 10:49
That way we can shove the "how do you privately access Ethereum from inside a censored country" problem off onto other protocols who are focusing on this specific problem.

**parithosh** 10:49
Which is possible, but not a "by default" option. That doesn't seem like something the protocol would address anyway, but the implementation or perhaps a wrapper around a client/setup tool.

**sky.cactus** 10:49
It *may* involve network protocol tweaks.  For example, a mechanism for discovery that doesn't depend on UDP.

**sky.cactus** 10:49
But there may be other ways that clients can enable this sort of setup that don't require core protocol changes.

**sky.cactus** 10:50
I think getting smart people thinking seriously about this problem and trying to come up with technical solutions is the "ask" here, rather than any specific solution.

**sky.cactus** 10:50
Like we have smart people solving the secret leader election problem, the specific implementation isn't as critical as just having smart people prioritizing it over other things.

**jgm** 11:52
A sort of tor-lite could be implemented by having known entities (EF, client teams, DeFi teams _etc._) run 'broadcast nodes' that can receive (for example) signed blocks from any server over HTTP(s) and broadcast them on P2P.  Then beacon nodes can select a subset at random each time it needs to send something and obtain a decent level of invisibility in terms of node<->validator mapping.

**sky.cactus** 11:59
Wouldn't this only provide privacy if *all* of the nodes you select protect your privacy?

**sky.cactus** 11:59
Any one of them could identify and report you.

**sky.cactus** 11:59
Oh, I think what you are describing is a solution to the DoS of block proposers problem, which is different from privacy against wrench attacks by local governments.

**jgm** 12:05
Somewhat; it does protect against DoS, but as you say if you select nodes that are privacy-preserving then you have a better chance of being entirely private.  And any tor-like network is always going to have the issue of a government entity (or whomever) flooding the network with intermediate and exit nodes to capture a good view of the network regardless of the supposed privacy.

**paulmillr** 12:20
Appreciate keeping the discussion up, Micah.

**sky.cactus** 12:21
Yeah, partial eclipse attacks are certainly a problem with Tor like designs.  However, I would argue that Tor (and similar) gives significantly more protection than without, and you can boost this a *lot* by having a single trusted public Tor node in your route.

**sky.cactus** 12:21
With Tor (IIUC) only one node in your route needs to be honest, the rest can be malicious and your privacy will be preserved.

**asn_d6** 20:22
if your entry *and* exit is malicious, you are hosed

**asn_d6** 20:23
(even if your middle is honest)

**sky.cactus** 20:23
Hmm, even if you have an honest participant in the middle?

**asn_d6** 20:23
yeah

**sky.cactus** 20:23
How is that?

**asn_d6** 20:23
because they can do end-to-end correlation attacks

**sky.cactus** 20:23
Because they can correlate?

**sky.cactus** 20:23
Ah, sure.  Unless your middle is unreliably slow.  😄

**asn_d6** 20:24
statistics go a long way

**sky.cactus** 20:24
Sure, that is why you want unreliably slow.  😄

**sky.cactus** 20:24
So each packet takes a random amount of time, some take minutes and some take milliseconds.

**sky.cactus** 20:24
I'm pretty sure I have been connected to Tor nodes like this before.  😬

**sky.cactus** 20:24
I guess they were protecting me?

**asn_d6** 20:25
~~entry can also delay packets; and make sure that nothing will get to the other end in milliseconds~~

**asn_d6** 20:25
ah no that doesn't work lol

**asn_d6** 20:27
i don't know much about ethereum's networking stack, but i know that bitcoin supports tor onion services as inbound addresses for full nodes

**asn_d6** 20:27
i also know that ethereum's ENRs do not support onion services


### 2022-08-18

**nishant0** 01:16
The main issue with running via TOR would be latency concerns for a validator. The extra hops might make it difficult to propagate attestations in time. But currently ENRs don't have support for onion services. I know that there have been a few attempts at building Tor tranasports for go-libp2p, but I am not sure how many are actually used in practice. Ex: https://github.com/berty/go-libp2p-tor-transport

**paulmillr** 01:20
How do you feel about a beacon chain relay functionality?

**nishant0** 01:26
How would the relay function in your mind ? Currently we have support for relays in prysm via libp2p: 
https://github.com/libp2p/go-libp2p-circuit . But I assume if you want privacy you would also need to appropriately mask discovery, as these are 2 separate layers

**paulmillr** 01:36
No idea…

**nishant0** 01:40
Thinking about this a bit more, you would need to be able to relay all udp + tcp traffic. The latter could be achieved via libp2p's relay. I am not sure if other clients support the circuit relay. Since all consensus gossip is via tcp it would help with keeping identities of validator's private. But  a udp relay doesn't have any current support but wouldn't be too hard to build

**nishant0** 01:47
The bigger thing would be who runs the relays here, as the relay operator basically has the option to intercept all traffic and can correlate validator identities

**asn_d6** 10:35
Yeah latency concerns are real. I suspect that if each node has long-living connections to other nodes for the purposes of sending attestations/blocks, the Tor latency wouldn't be that bad. Some tor circuits are bad, but others are really good. So as long as at least some good circuits are used, then things should be alright (famous last words).

**asn_d6** 10:36
There is also the question of what's the actual goal here. Are you trying to protect the identity of all P2P nodes for ever? If yes, everything will have to go over tor. Including gossips, etc. I don't think that will work in terms of latency (think aggregation, etc.).

**asn_d6** 10:39
Building a robust anonymity network inside eth's p2p layer is gonna be a pretty huge task (you will basically have to do implement tor all over again).  Alternatively you might care about less robust anonymity like in polkadot's sassafras (https://ethresear.ch/t/whisk-a-practical-shuffle-based-ssle-protocol-for-ethereum/11763#sassafras-25) in which case this might work, but there will still be significant additional networking complexity.

**asn_d6** 10:41
And of course, an anonymity network inside eth p2p layer is not gonna hide the identity of nodes. It's just gonna hide the originator of actions.

**asn_d6** 10:42
I think there are many potential goals for network privacy in the context of eth: "Hide identity of all p2p nodes", "Hide identity of  proposers", "Hide identity of all validators", "Hide identity of at-risk validators". Each of these goals can have different solutions, and some are easier to achieve than others.

**nishant0** 11:15
I think we should be aiming for more privacy at the networking layer, currently there is no mitigation for correlation attacks on validators. This probably is of a greater urgency after the events of the past few weeks. Hiding the identity of all p2p nodes participating in ethereum might be too much work, but we should be trying to achieve much stronger privacy guarantees for validators as there is none currently.

**asn_d6** 11:30
there is also this fwiw https://ethresear.ch/t/ethereum-consensus-layer-validator-anonymity-using-dandelion-and-rln-conclusion/12698

**nishant0** 11:43
Its an interesting approach, but it appears the latency considerations make it infeasible. From the post, the 1 -2 extra hops has marginal benefits for privacy. To be effective it would need  more hops and that would have a noticeable negative effect on validator income and general network stability


### 2022-09-01

**0xmerp** 15:06
To publish via Tor why not do it where the validator sends a message as a one-off packet to other nodes, and propagate from there.

**arnetheduck** 15:44
> The main issue with running via TOR
there's another issue: spam - currently, the gossip network is protected because we verify signatures - we can verify signatures because the messages are clear-text - without signature verification, we need a replacement mechanism (one such mechanism is RLN)


### 2022-09-07

**m.kalinin** 10:19
was the conference recorded?

**lightclient** 17:35
the talks were recorded, we'll release them once we receive them from the stanford events team


### 2022-09-11

**sambacha** 14:46
wdyt about wireguard?

**sambacha** 14:47
yes RLN

**nishant0** 15:16
Not sure i understand, how would wireguard help ?


### 2022-09-12

**rjected** 14:56
I forget whether or not new blocks and headers will still be served over devp2p (eth) post merge. Will they? If not is there a geth PR I can look at?


### 2022-09-13

**sambacha** 00:55
Privacy

**sambacha** 01:02
Not networking obfuscation

**sambacha** 01:06
What good is networking obfuscation if the underlying network (BGP, DNS etc) is still censorable and ruggable

**sambacha** 14:58
https://www.pch.net/resources/Papers/Multistakeholder-Imposition-of-Internet-Sanctions.pdf

**sambacha** 14:59
They rank attack vectors by most effective for sanctions enforcement


### 2022-09-18

**pk910** 00:54
Heya,
Has anyone tried setting up any EL+CL combo in a multi gateway network?
My internet connection at home is very unstable. I'm actually using 2 uplinks (Cable + DSL), so at least one of both is workíng all the time..
I'm using a OpenWRT router with some custom scripts that does the automatic failover in caser one of the connections goes down.

Now I'm thinking about running my validators from home, but I don't really want it to stick with one of the uplinks.
It would be great to use both gateways concurrently, so it doesn't loose full connection in case one of the primary uplink goes down.
I can do that for outgoing connections via a firewall rule that 'guides' each connection to one of the uplinks.
But I don't know if that's possible for incoming connections somehow?
I'd need to tell the clients that I'd like to advertise 2 external IP's to connect to..
Any Ideas? 🤔

**parithosh** 07:15
So if i get this right:
- You already have a script that does failover
- You want your EL/CL to advertise their IP based on which uplink is active? 

Shouldn't this happen automatically once you port forward on your router?

**pk910** 21:09
Not exactly.
I have a failover script, but that script only switches from one link to the other (and backwards), it does not use both links concurrently. 
So if the active link dies, all connected peers to my CL/EL are dead too. 
It will then reconnect them via the second link after failover, but there is still a gap that could cause a missed attestation/proposal/etc.

I'd like the EL/CL to advertise both external IPs, so I get incoming connections on both links. So in case one of the links dies there are still enough peers connected via the second link.
I think I'll try it with routing outgoing connections only and use only one of the links for incoming connections for now.
Let's see how this works...


### 2022-09-19

**parithosh** 10:58
hmm, i cant think of a direct way to achieve that. I can offer the following ideas:
1. Have 2 ELs and CLs running locally. One on your main IP, the other on your failover. Your validator can connect to both beacon nodes, ensuring its not offline. 
2. Get a VPS and tunnel all traffic for your EL/CL via that VPS using a VPN (i can recommend wireguard). Then advertise the public IP of the VPS, since you have a full tunnel - everyone from the outside world sees you as the VPS IP. Wireguard for e.g has a configurable keepalive, i.e, when your failover happens it'll establish a new route and you should always be online. No changes needed to the setup.
3. Time taken to get new peers shouldn't be too high, just stay offline for a bit 🙂


### 2022-10-07

**funnygiulio** 20:12
why is Message ID so overengineered

**funnygiulio** 20:12
would a message hash just suffice?

**funnygiulio** 20:13
I am thinking of removing the behemoth that Message id is to replace it with keccak, it works either way


### 2022-10-10

**nishant0** 11:25
There are good reasons it is the way it is currently. Also putting it as keccak is guaranteed to have you banned by cl clients along with having significantly higher bandwidth usage.

We need to delineate the message for a specific topic, otherwise a peer could send the same message for a different topic and we would simply 'accept' it as it passed validation for a different topic. You could have junk/invalid messages being propagated around otherwise

**funnygiulio** 12:06
I am using keccak right now and am not getting banned

**funnygiulio** 12:06
So maybe there is an issue with nodes?

**nishant0** 12:07
Are you only using for the light client topics ?

**funnygiulio** 12:07
All of them

**nishant0** 12:07
You are subscribing to all network traffic ?

**funnygiulio** 12:07
Actually i think only beacon_block and lightclient sorry

**funnygiulio** 12:08
But I am quite stable

**funnygiulio** 12:08
And no large bandwidth is being used

**funnygiulio** 12:08
As far as I can see

**nishant0** 12:08
Ok, then that is probably why. Beacon block message frequency is only every 12 seconds, so your penalties would be minor

**funnygiulio** 12:08
U

**funnygiulio** 12:09
Uh

**funnygiulio** 12:09
Interesting

**funnygiulio** 12:09
So we actually spammed with gossip on other topics?

**nishant0** 12:09
Currently we will ban nodes if there is a discrepancy with message ids, not sure on other clients

**nishant0** 12:09
You need to do it purposefully

**nishant0** 12:10
Prysm doesnt support light client topics currently

**funnygiulio** 12:10
With spammed i mean low time interval

**nishant0** 12:10
Those would be attestations

**nishant0** 12:10
Which basically come in much more frequently

**funnygiulio** 12:11
Uh let me try them


### 2022-10-27

**funnygiulio** 23:53
hello frens, I have been encountering a puzzling behaviour in the resp/req domain, so according to spec https://github.com/ethereum/consensus-specs/blob/dev/specs/phase0/p2p-interface.md, each response should be prefixed with length of ssz payload but lightclient_finalty_update is prefixed with 6 bytes (excluding status code)?  also seems to me like this request is implemented only in nimbus so maybe it has something to do with <@&595681804422479873> code?

**funnygiulio** 23:53
it seems weird that the length prefix to be 6 bytes, is there something added to the mix


### 2022-10-28

**agemanning** 00:06
Oh yeah, we've not implemented this yet. But when we do, I imagine there will be no difference in structure to the other rpc req/resp

**mikeneuder** 00:08
https://github.com/ledgerwatch/erigon/issues/5884 has a bit more context.

**funnygiulio** 00:10
i mean it is just weird that it takes six bytes to repressent ~25000 length

**funnygiulio** 00:11
but maybe it has new weird prefix for lightclient stuff?

**agemanning** 00:22
So for all req-resp the encoding-header is just a protobuf varint representing the length of the payload. Its size is dynamic.

**agemanning** 00:22
https://developers.google.com/protocol-buffers/docs/encoding#varints

**agemanning** 00:23
It should really only take up as many bytes as needed to represent the payload length

**mikeneuder** 01:12
huh that is pretty weird. the test message we are looking at has a first byte of `0x4a = 0100 1010`. dropping the MSB and interpretting it as an int just gives 74. whereas the size should be `size = 24896`

**nishant0** 05:21
Are you interpreting the varint correctly ? It seems like there might be a bug in parsing the header.

**nishant0** 05:21
This is what we use in Prysm:
https://github.com/prysmaticlabs/prysm/blob/develop/beacon-chain/p2p/encoder/varint.go#L16

**etan_status** 12:05
since Altair (for the v2 APIs), there is an additional `ForkDigest`-context. See https://github.com/ethereum/consensus-specs/blob/dev/specs/altair/p2p-interface.md#forkdigest-context

**etan_status** 12:06
LC uses the `ForkDigest` prefix as well (I guess it's a varint len + 4 bytes digest)

**etan_status** 12:06
it is used to determine what SSZ object is being transmitted

**etan_status** 12:07
eg if you request v2 block, the prefix tells you whether it is an altair or bellatrix block

**funnygiulio** 12:07
How is it different?

**funnygiulio** 12:07
Like, why do you need that?

**funnygiulio** 12:07
If the others works why not the same here?

**etan_status** 12:07
the v1 one only supports phase0 blocks

**etan_status** 12:08
light client data uses the altair format with the future-proofing (and yes, right now, there is only a single SSZ format for LC data, but it will change in the future0

**etan_status** 12:09
if you perform a v2 block request (for post-phase0), you will also see the same prefix being added

**etan_status** 12:09
on gossip, the forkdigest is part of the individual topic so the prefix doesn't exist

**funnygiulio** 12:58
but lightclient topics are all v1

**funnygiulio** 12:58
so they support only phase0 blocks?

**funnygiulio** 12:58
but still support post-altair sync committee?

**funnygiulio** 12:59
I see that it is what is happening, thank you!

**funnygiulio** 12:59
but really confusing nonetheless lol.

**nishant0** 13:12
v1 doesn't denote phase0/altair or bellatrix support. Its just the protocol version for the particular request

**mikeneuder** 14:06
ok nice. we are getting the correct result for the finality update topic! our first six bytes are 74, 38, 197, 139, 200, 4. the fork digest is 74, 38, 197, 139 so the varint is 200, 4. following the varint procedure, we get a binary number of  `1001001000` in base 10 thats `584`, which is the SSZ size of the finality update object

**etan_status** 16:54
each topic is independently versioned

**etan_status** 16:55
yes. `ForkDigest` context, then varint size (of uncompressed data), then compressed data. Same as for altair/v2 blocks requests

**etan_status** 16:56
the varint size allows you to pre-allocate the buffer that will hold the decompressed data

**mikeneuder** 17:16
right. cmd/lightclient/sentinel/communication/ssz_snappy/stream.go that is what we are doing now. https://github.com/ledgerwatch/erigon/pull/5886/files. thanks <@881905303011086387>!!


### 2022-10-29

**draganrakita** 13:01
Not sure where to ask but in PoS, what happened with ommer/uncles, do they exist?

**funnygiulio** 13:52
No

**funnygiulio** 13:52
Ommers/Uncles is no more

**draganrakita** 16:24
rip


### 2022-11-17

**joey_02** 06:49
Does anyone know if there has been any work done to visualize ethereum's network topology?


### 2022-12-03

**sambacha** 20:45
yes, but not post merge

**joey_02** 22:31
Do you know where I can find more info about how they did it?


### 2022-12-04

**sambacha** 03:52
Forgot the name of the team at consensys that did it


### 2023-01-10

**mempirate** 14:03
We did an article a while back, but it's probably a bit outdated: https://fiber.chainbound.io/blog/ethereum-hotspots

**mempirate** 14:03
From October

**mempirate** 14:11
Also bloxroute has this dashboard: https://www.bdn-explorer.com/


### 2023-01-11

**joey_02** 02:13
Thank you!


### 2023-03-03

**bysnip** 17:34
Hey guys,
Im researching about PIRs and have a few ideas about it. Can someone please identify the flaws of my approach so that I can focus on other things?

**bysnip** 17:35
It's a computational PIR approach with one server.


### 2023-03-31

**.fjl** 09:30
Hi guys

**.fjl** 09:30
The Discovery v5.2 protocol version development cycle starts today

**.fjl** 09:31
At this time we are considering the inclusion of several smaller changes: 

- tweaks to the handshake protocol for improved DoS resistance
- support for NAT hole punching

**.fjl** 09:32
I'm still working on larger protocol changes for topic-based discovery, but I think it's better to start with a smaller upgrade.

**.fjl** 09:33
Specifically because there haven't been any protocol version upgrades on discv5 yet

**.fjl** 09:33
Seems easier and safer to test out the upgrade flow with a smaller set of changes

**.fjl** 09:33
If you guys want, we could also explore adding support for ed25519 node identities in this version. But it's not strictly required...

**.fjl** 09:36
Here is the tracking issue for Discovery v5.2: https://github.com/ethereum/devp2p/issues/226

**pipermerriam** 20:57
<@194432762315407360> what's your appetite like for a protocol-native UTP-like solution for data transfer above the single packet size?

**.fjl** 22:12
I'm working on a proposal for this problem!

**pipermerriam** 23:31
Lovely

**pipermerriam** 23:32
I suspect we'd love to part of the discussion so please let us know as soon as you've got anything we can look over.


### 2023-04-01

**.fjl** 02:54
https://github.com/ethereum/devp2p/issues/229

**.fjl** 02:54
hope you like it 🙂


### 2023-04-15

**funnygiulio** 21:01
how do you do this, is it automatic in Libp2p?

**nishant0** 21:46
Its part of the gossipsub spec, you get penalized for unfulfilled promises

**funnygiulio** 21:57
thanks


### 2023-05-12

**0x0oz** 13:29
where can I find docs for pydevp2p?


### 2023-05-19

**emhane** 11:26
here is an issue to address efficiency cost of DHT virtualisation overlays, which is a problem I have observed being ~~ targeted~~ created from several different angles since the past year: topic advertisement, portal network and DAS https://github.com/orgs/ethereum/projects/33/views/1?pane=issue&itemId=28612774

**emhane** 11:59
for you who don't know, more or less, topics-advertisement is about lookups of the same hashes frequently, portal network is about looking up random hashes and DAS networking also. all are using discv5, but all require different approaches to mitigate a node being DoSed from benevolent nodes as a side effect of the lookup.


### 2023-05-20

**emhane** 09:20
that was a private link! here we go https://github.com/ethereum/trin/issues/750


### 2023-08-16

**pawandhananjay** 18:29
Heyo, just wanted to check if all clients have yamux available in their libp2p implementations. libp2p seems to be pushing their users to move away from mplex https://github.com/libp2p/specs/issues/553
rust-libp2p recently deprecated and removed mplex from their main crate, go-libp2p also seems to have done the same (not sure about this). 
Just wondering if all clients have good support for yamux, should we maybe remove the hard requirement for mplex from the consensus specs and just use yamux instead?

**nishant0** 23:58
This was asked a while back, I think some clients are still implementing/testing yamux. Go-libp2p removed it 1 year ago and we had to add it back since it is a requirement.


### 2023-09-08

**tangenius** 08:31
Hi guys I have been wondering what the purpose of `libp2p_dns` is. I know what DNS is but from what I saw in libp2p it uses ip addresses to communicate with peers. Is that for if you want to support servers behind a reverse proxy or something? Here are the docs which provide me not much clarification: https://docs.rs/libp2p-dns/latest/libp2p_dns/


### 2023-10-25

**dirkjaeckel** 12:57
Where can I find working bootstrap node enr records for Ethereum mainnet to use with a discv5 client? All ENR records I have found this far don't seem to work. Assuming an example like: `enr:/3.127.134.103:9000?udp=9000` should at least allow a tcp connection on port 9000.

**parithosh** 12:59
https://github.com/ethereum/discv4-dns-lists/tree/master/all.mainnet.ethdisco.net or https://github.com/ethereum/go-ethereum/blob/300df874d789eba38fe652d270c8998c8759937c/params/bootnodes.go#L23

**dirkjaeckel** 13:02
Thanks! This seems to be a good starting point.

**parithosh** 13:02
You can compile devp2p (a tool that you get after running make all in geth's repo), then you can use that to ping:
```
./devp2p rlpx ping enode://22a8232c3abc76a16ae9d6c3b164f98775fe226f0917b0ca871128a74a8e9630b458460865bab457221f1d448dd9791d24c4e5d88786180ac185df813a68d4de@3.209.45.79:30303
```

**parithosh** 13:02
output: 
```
{Version:5 Name:Geth/v1.12.2-stable-bed84606/linux-amd64/go1.20.7 Caps:[eth/66 eth/67 eth/68 les/2 les/3 les/4 snap/1] ListenPort:0 ID:[34 168 35 44 58 188 118 161 106 233 214 195 177 100 249 135 117 254 34 111 9 23 176 202 135 17 40 167 74 142 150 48 180 88 70 8 101 186 180 87 34 31 29 68 141 217 121 29 36 196 229 216 135 134 24 10 193 133 223 129 58 104 212 222] Rest:[]}
```

**dirkjaeckel** 13:04
The port number 30303 looks like an execution layer nodes address. I am looking for beacon chain nodes.

**popef** 13:05
Yeah they look like EL nodes

**dirkjaeckel** 13:06
Does the first link really list discv5 enr records? The url says discv4 😕

**divma** 13:07
https://github.com/ethereum/go-ethereum/blob/300df874d789eba38fe652d270c8998c8759937c/params/bootnodes.go#L67-L83

**popef** 13:08
Getting from the CL client, like lighthouse, is also a good idea https://github.com/sigp/lighthouse/blob/stable/common/eth2_network_config/built_in_network_configs/mainnet/boot_enr.yaml

**popef** 13:12
Yeah, I think that's correct, but I'm afraid it may not really be used anywhere because go-ethereum is an EL client.

**dirkjaeckel** 13:12
This is what I am looking for! Thanks! Bootnodes by client software Great for debugging 🙂

**parithosh** 13:34
ah sorry about that, i glossed over and passed you the EL info 😅


### 2023-10-26

**nerdynaman** 11:40
Hey, i have created a private ethereum mining setup on pow. Wanted to know if one miner broadcasts a transaction to all miners in peer list then if we do network level traffic analysis in which format are those transactions broadcasted so as we can see them in network capture


### 2023-10-27

**namngrg** 16:38
<@199561711278227457> can you help us with this or do you have any views on this?

**parithosh** 16:41
I would look here: https://github.com/ethereum/devp2p


### 2023-11-16

**aiv768** 17:38
Hey guys. I wonder what are major differences between devp2p and libp2p?


### 2023-11-18

**divma** 20:27
where is the work on networking layer happening? I'd love to sneak peak and collaborate in any way but it feels like it's mostly done in private channels?


### 2023-11-23

**popef** 14:26
Most of the non-private ones are in either the ethresearch posts or the consensus-specs repos. Some are in the libp2p's spec repo. If the work is client-specific, they are probably in those clients' repos.

**divma** 14:27
could you link me ot some relevant ethresearch posts if yo have time?

**divma** 14:27
specs ones I'm aware, they don't move too much tho

**popef** 14:33
https://ethresear.ch/t/peerdas-a-simpler-das-approach-using-battle-tested-p2p-components/16541
https://ethresear.ch/t/subnetdas-an-intermediate-das-approach/17169/4
https://ethresear.ch/t/network-shards-concept-idea/17417
https://github.com/libp2p/specs/pull/548
Some are hackmd links, but I guess most are linked somewhere from the sources I mentioned. For example https://hackmd.io/X1DoBHtYTtuGqYg0qK4zJw#4---BBR

**popef** 14:35
https://github.com/ethereum/consensus-specs/pull/3545

**divma** 14:37
really cool, thanks

**divma** 14:37
yeah following this one closely since the start


### 2023-12-08

**rishabhvasudevan** 18:56
Hey guys, I wanted to a prsym archive node, Do you guys know what is the sync time for a consensus archive node. Is it hours, or can it be days? or even more?


### 2023-12-23

**potuz** 01:32
From genesis that will take several days


### 2024-01-07

**galssv.network** 20:35
hey, I've been reading about the ticketing system of the advertisement protocol:
https://github.com/ethereum/devp2p/blob/master/discv5/discv5-theory.md#advertisement-protocol

I am trying to find go code for it but I can't... where is it?


### 2024-01-08

**divma** 14:11
I doubt it was ever really implemented anywhere since it was wip, and it's being deprecated for the next version https://github.com/ethereum/devp2p/pull/227/

**galssv.network** 18:10
hmm so no built in security anymore?

**galssv.network** 18:14
how does ethereum protect the discovery layer then?
I thought we had at least this

**divma** 18:18
there are several security measures in place, so it depends on the security concerns you have

**galssv.network** 18:21
for example the ticketing system made a bit hard to overflow a certain topic with sybils due to waiting times
now what is the sybil protection for topics?

**galssv.network** 18:24
btw why is it deprecated?
I understand that it was far from perfect but it was still something

**divma** 18:25
topics were part of the whole idea, they were not implemented and are not currently in use as far as I know

**divma** 18:26
subnet peer discovery is done via random walk finding enrs that advertise subnets, not via topics

**divma** 18:26
advertise in their enr fields*

**galssv.network** 18:28
thanks

so let's take sybils in general
what is the current protection? just the number of different IPs the attacker must hold?

**divma** 18:32
it doesn't seem to be part of the spec but not just different ips but ips across /24 subnets

**divma** 18:34
the best person for your questions is probably <@194432762315407360>

**.fjl** 18:56
We have some mechanisms in place, but it is mostly implementation details. There are the IP limits and some specific validation rules that should be in all implementations.

**.fjl** 18:57
There is no general solution to the sybil problem

**.fjl** 18:59
The way I see it, we can only attempt to ensure nodes in discovery are reachable and behave according to protocol

**.fjl** 18:59
The discovery protocol is a public database of all existing nodes

**.fjl** 19:00
It should be reasonably hard to enlist totally fake information

**.fjl** 19:01
In order to be shared by other nodes, a node must be reachable on the signed endpoint they are advertising. Our validation rules should guarantee that.

**.fjl** 19:02
If you put in the effort to add sybils into the network, the question would be what you'd even get for that

**galssv.network** 21:58
you can rent lots of cheap vps each for a few dollars apiece and perform some eclipses on the dht I guess

**.fjl** 21:59
but what would that give you then?

**.fjl** 21:59
the way we have the dht set up, it's a source of connectivity but not the only source

**.fjl** 22:01
so yeah, you can cause some trouble, but ultimately your fake nodes will need to serve verifiable chain information

**galssv.network** 22:02
there are other sources? manual peering?

**.fjl** 22:02
if you want to grief a specific validator, you'd need to know their node ID and also perform an attack tailored to the implementation which is used

**galssv.network** 22:02
that's on the pubsub layer, no? or you connect the 2?

**.fjl** 22:03
what I'm trying to say is, attacking the discovery for the purpose of attacking discovery is pointless

**.fjl** 22:03
the discovery protocol is a means to find other nodes to talk to about blockchain information

**galssv.network** 22:04
I mean the network would continue to function, no doubt
it will just cause troubles like you said...

newcomers will have issues

**.fjl** 22:04
regarding the discovery options, I am very confident that larger validator deployments use manual peering for safety reasons

**.fjl** 22:05
they'd always do that

**.fjl** 22:05
there is also the option of using EIP-1459 DNS node lists, which can be set up in a web-of-trust like way

**.fjl** 22:06
anyway, the basic point you made is correct. there is no special mechanism to guard against sybil attacks.

**.fjl** 22:06
if you have good ideas for adding security to the network, please do share them

**.fjl** 22:07
the ticket stuff is a great idea, and we are still pursuing it for the topic index, but it's not active right now

**galssv.network** 22:11
not really
there is the [proof of validator](https://ethresear.ch/t/proof-of-validator-a-simple-anonymous-credential-scheme-for-ethereums-dht/16454) idea that sounds nice
I liked the ticketing idea... sure it wasn't perfect but it was something
glad to see you are still pursuing it

**.fjl** 22:15
yeah I checked the proof of validator

**.fjl** 22:16
it's a cool idea but I think not generally applicable for all nodes

**.fjl** 22:18
another option would be putting a node list on the blockchain, allowing anyone to list their node for a fee

**.fjl** 22:18
this could operate alongside the existing mechanisms

**galssv.network** 22:21
this may open up attack vector if many honest operators would just cheap out on paying the fee and attackers will agree to pay?

**.fjl** 22:25
wasn't really meant to be a fully thought out proposal, but yeah, there are some issues with it

**.fjl** 22:26
a general issue is that nodes usually do not have a lof of intrinsic interest to be discovered

**.fjl** 22:26
so why would they pay for it

**galssv.network** 22:31
> There is no general solution to the sybil problem
It is getting late for me in my TZ
and I don't think I will come up now with a good solution
but if I will have some interesting ideas I will come back here and tag you 🙂

**galssv.network** 22:37
actually kicking out nodes with bad pubsub scores from the dht is not bad I think maybe?

**.fjl** 22:37
yeah this is getting into the implementation details

**galssv.network** 22:38
you're doing this?

**.fjl** 22:38
so it's feasible for an implementation to do this

**.fjl** 22:38
in go-ethereum, which I work on, we don't

**galssv.network** 22:38
aite
I am not even totally sure it is a good idea
sounds good at least I guess

**.fjl** 22:39
I personally think it's pointless because the attacker has infinite attempts

**.fjl** 22:39
the value of a specific node ID is very low

**galssv.network** 22:39
yeah

**.fjl** 22:39
having scores in the system changes this a bit, because the node may have to behave good for a while in order to get a good score

**.fjl** 22:40
but then again it's not hard to game

**.fjl** 22:40
and scoring has other problems as well, which is why we don't really do it in EL networking

**.fjl** 22:40
but I know some of the CLs have it

**galssv.network** 22:41
aite goodnight for real now 🙂


### 2024-03-01

**.fjl** 12:42
hi guys

**.fjl** 12:43
can someone let me know the number of outbound peer connections targeted by beacon chain nodes? like, when does it consider the peer set to be appropriately filled?

**.fjl** 12:43
Also do the beacon chain nodes search for peers for multiple different purposes?

**.fjl** 12:44
I guess they would be looking for peers in the gossipsub topics they are interested in...


### 2024-03-02

**ajsutton** 00:55
It varies wildly - I think there's been defaults for anything between 25 peers to 200.

**ajsutton** 00:55
And yes it also varies depending on which subnets are required at the time and whether they're suitably covered by existing peers or if more need to be found.


### 2024-03-07

**musa133796** 16:53
Hello, I’m currently researching bloXroute’s Blockchain Distribution Network (BDN) (Gateway, relaying...etc.) and its impact on Ethereum’s Validator performance. I’m particularly interested in understanding how it has affected transaction and block propagation speeds, as well as the overall performance of the validator. If anyone has used the bloXroute gateway or has insights into its performance, could you please share your experiences? Thank you!


### 2024-03-31

**potuz** 14:05
<@425572898787426305> What's the strategy for https://hackmd.io/@n0ble/eip7549_onchain_aggregates with regards to aggregation across different committees? will aggregators be required to register to all subnets? cause I suspect that's a departure from current hardware requirement for home stakers


### 2024-04-01

**m.kalinin** 08:04
There is no changes in the aggregation strategy, at least at this moment -- the final aggregator is the proposer who packs network aggregates (the aggregates we know today) into a more tight on chain aggregate. <@363800010518822915> suggested that if a validator is selected to be an aggregator in several subnets it could pack all aggregates into one before dissemination, but this optimisation should be cheap in terms of engineering and computation as the same selection proof is shared across subnets

**potuz** 09:04
Yeah what I was hoping/assuming is that this optimization would be what leads to lower attestation bandwidth, but in fact it won't unless aggregators are all connected to all subnets but that's not a possible requirement to all home stakers. <@687974325072035882> just came up with one approach to actually reduce attestation bandwidth, we should be trying to solve that

**jgm** 10:33
We should be considering allowing validators to roadcast aggregates themselves, staking services are often generating and broadcasting tens or even hundreds of separate attestations per slot, where they could be sending a single aggregated attestation and reducing bandwidth required for everyone.

**funnygiulio** 12:53
Fyi https://ethresear.ch/t/reduced-attestation-format-for-gossiping-attestations/19157 but I just realized that there is probably a better solution which might be simpler to implement

**funnygiulio** 13:14
Perhaps, as an alternative: `AttestationData`s can be gossipped separately from `Attestation`s. attestations and aggregateAndProofs only contains the data root

**funnygiulio** 13:15
I think this would halve attestation's related traffic because you do not repeat attestation data in every single message CC. <@476250636548308992> <@498009160982724610>

**funnygiulio** 13:20
As of my little knowledge of pubsub this should work

**m.kalinin** 13:42
is there any data on the traffic distribution? which topics are more traffic intensive?

**m.kalinin** 13:43
this is problematic without additional primitives like aggregation clusters as it can open up a DoS vector. I'd be in favour of such a change but obviously the end solution will require more engineering

**funnygiulio** 13:44
Attestations are the most intensive, also it is bottleneck for higher blob count and single slot finality

**m.kalinin** 13:45
Sorry, I meant `beacon_aggregates_and_proof` vs `beacon_attestation_subnet_*`

**funnygiulio** 13:45
Subnets

**funnygiulio** 13:45
Aggregates are a compression of subnets

**funnygiulio** 13:46
If you mean single subnet vs aggregate, i **think** single subnet is more traffic intensive

**m.kalinin** 13:49
There is another proposal by <@449019668296892420> to introduce a `SingleAttestation`, https://github.com/ethereum/consensus-specs/pull/3559#discussion_r1537395827 which cuts off the bitfield for a single bit attestation. I don't know for sure but I can imagine that snappy gives quite poor compression rate for the bitfield, even though it is full of zeroes except for 1 byte

**funnygiulio** 13:49
Yeah this is useless

**funnygiulio** 13:49
At least for reducing traffic

**funnygiulio** 13:49
The issue are the crypted fields

**m.kalinin** 13:50
why do you think it is useless?

**funnygiulio** 13:50
Perhaps, i should extend on this

**funnygiulio** 13:50
This is a better idea than what my post explains

**funnygiulio** 13:50
Snappy removes it

**m.kalinin** 13:51
i am not sure tbh

**funnygiulio** 13:51
Also snappy optimizes it with the zeros in the uint64s too

**funnygiulio** 13:51
I think nonetheless that it would give a low rate of improvement

**funnygiulio** 13:52
This is a 50% reduction, EIP7549 would give 5ish% of improvement without snappy. I think it would not be worth it

**m.kalinin** 13:56
https://hackmd.io/@n0ble/eip7549_onchain_aggregates#Compressed-validator-indices

In this doc there are following numbers which are relevant to uint64:
Expected compression rate when you simply remove zero bytes is roughly two times lower than what snappy gives on practice. I didn't make such computations on the bitfield

**funnygiulio** 13:57
Individually snappy wont perform well like any compression algos

**funnygiulio** 13:58
Its many uint64s where compression algos makes sense

**m.kalinin** 13:58
i am curious how many

**funnygiulio** 13:58
10

**funnygiulio** 13:58
Like completely made up but it would make sense

**funnygiulio** 13:59
So I can give you something less made up: if you concatenate 16 attestations. Snappy it. Compression ratio is 50%

**funnygiulio** 13:59
I made this calculations very recently

**m.kalinin** 14:00
in the computation above there was 62.5k validator indexes in an indexed attestation encoded in SSZ

**funnygiulio** 14:01
Oh not sure then, maybe attestation has common repeating roots

**funnygiulio** 14:01
But it is surprising then

**m.kalinin** 14:03
the thing is that if you just threw away 5 bytes of zeroes from each index the size you get will be twice less comparing to what snappy results into

**funnygiulio** 14:04
mh yes

**funnygiulio** 14:04
In the case of attestation however 80% of it is roots

**funnygiulio** 14:05
So would not help much imo

**funnygiulio** 14:05
If you did that on top of something like this, it would make more sense, you would scale significantly the bandwidth

**m.kalinin** 14:08
wouldn't it be a DA issue then? How would slasher work in this case where it may not see attestation data which are the source of slashable offences checks?

**funnygiulio** 14:09
Slashings would still have  the attestation  data, this is only a change to aggregate and proof and attestations, it is a frank raw optimization to the gossip formats of the most trafficked messages

**funnygiulio** 14:09
Ignore my post on ethresearch, look at the alternative i put below

**potuz** 14:17
how do you implement this?

**funnygiulio** 14:20
You create a separate gossip topic that process and divulgate AttestationDatas only and apply gossip rules there. Then, when you receive an attestation you need to match it with a previously seen attestation data (attestation have the data root). This require to keep track of recent attestation data in a bounded cache

**funnygiulio** 14:20
So it adds complexity that is a downside

**potuz** 14:25
Problem here is 
1- Need a DA layer for the signed messages (need to wait for the data part, and you can't through them cause probably they'll arrive earlier than the data)
2- Need some anti-dos mechanism on the data side if you don't have a signature to verify, and if you do have a signature then you have multiple signatures per attestation which is also a problem. 
3- Definitely more complex on a critical time path. The slot has plenty of idle time, but not before 4 seconds, and to even submit these attestations we'd have to be subscribed to different topics and broadcast multiple objects. 

I think the path forward would be indeed to allow for in-client aggregation and somehow avoid the data duplication, but having a DA layer for this does not seem to be a solution

**funnygiulio** 14:28
How would in-client aggregation work?

**funnygiulio** 14:30
1 - can be scheduled for later, 2- i think that we already have checks against malicious attestation datas before signature verification. 3 - attestation_data would be a global topic but yes, definetely more complex


### 2024-04-03

**agemanning** 04:15
I think its a good idea. 

In principle it would save us a lot, as the network layer would de-duplicate most of the data we're seeing on the subnets. 

However, as <@755590043632140352> points out there are complications we'd need to handle.

It introduces a bunch more error modes. For example, validators making attestations with unknown attestation data roots.

Handling this has problems that might degrade the propagation. For example, say you receive an attestation but haven't seen the attestation data. A parallel to this is an attestation that references a block we haven't seen.  In this case we request the unknown block from the peer via an RPC method. We can do this because the gossip propagation rules state to only propagate the attestation if you know the block it targets. Now if we were to do this for attestations, we would need an RPC method to request attestation_data and we would need to add propagation rules that say not to propagate attestions without having seen the data (this could significantly slow attestation propagation). An alternative, could be to just ignore the attestation (we could lose attestations in this case) or propagate regardless (but this could lead to potential DOS vectors by validators sending junk).  I think the best approach here isn't trivial. 

Secondly, as <@755590043632140352> mentions with the attestation data, we typically sign the message to prevent random spam from anyone sending junk on gossipsub. As soon as we add a signature, then the messages are unique and gossipsub cannot de-duplicate them (this is an annoying thing that is currently happening on the aggregate topics). If we add a signature, then we lose the potential bandwidth savings from de-duplicating all the data, because all the data is again unique and we're back to square 1. 

Not adding a signature, opens up a free for all where anyone can publish attestation data. We could use peer-scoring to potentially try to handle DOS vectors here.

**agemanning** 04:15
All in all, i think its a good idea, but we'd need to find elegant solutions to handling the extra race-conditions and error modes imo.

**funnygiulio** 13:45
So I do not think a DDOS vector is feasible with my design for a few reasons:

-  in the current design,, Attestation Data is checked before signatures and it is computationally cheap when compared to signatures verifications
- Pubsub already filters out already seen messages and the attestation data input space is limited: the gossip checks only allow for specific beacon block roots and checkpoints for example
thus, I think that the DDOS vectors are the same as with the current design.

Regarding the added complexity for attestation processing, clients queues attestations/blocks for future execution, what road-blockers are there? Not saying this does not add complexity, definetely it does but it is not a new concept to the specs per say

**funnygiulio** 15:48
Oh btw this format change is only in subnets/aggregates not in blocks/slashings

**funnygiulio** 15:49
It is useless in blocks because attestations have repetead roots and snappy takes care of those

**funnygiulio** 19:24
I should make either a post on ethereum-magicians or an EIP just to put my exact thoughts on paper perhaps with some diagrams

**funnygiulio** 20:06
fwi, i recorded network activity on one of my nodes for 10 mins and made this pie chart showing the traffic distribution
[attachment: Screenshot_2024-04-03_alle_22.05.22.png]

**agemanning** 21:46
I could be misunderstanding something. 

But couldn't anyone come along and make an `AttestationData` that points to any random root/source/target (provided its valid) and send that. 
It costs virtually nothing to send. But that message will then get amplified to every single node on the network. Although the verification checks are small (they could still require db reads for old checkpoints) and if an attacker does this for every single possible valid AttestationData and every single message gets amplified to every node (we also get duplicates in gossipsub) won't this DOS bandwidth and potentially node IOs?

**agemanning** 21:51
`clients queues attestations/blocks for future execution,`

Yes, but this is not the same as queuing for propagation. 

For a message to transfer rapidly across gossipsub we need very fast verification. For most attestations currently we can get them, check if they are good to send to others, then immediately send them. So everyone on the network gets them in a timely manner. 
Currently, this happens 95+% of the time. 

In the new approach if we get an attestation without seeing the attestation_data, we probably shouldn't propagate it onwards unless we know the data exists. So we'd have to wait. If every node is waiting on a lot of attestations, then the propagation could be significantly delayed. 
The root problem here, is that we are coupling two gossipsub topics with the propagation rules and the messages being sent at the same time. To my knowledge, we don't do this anywhere currently.

**funnygiulio** 22:46
<@498009160982724610>  I mean
[attachment: Screenshot_20240404-004612.png]

**funnygiulio** 22:47
I would like to note that anyone can also make up any attestation with different sigs but that does not DDOS the network because we reject those peers

**funnygiulio** 22:48
You can also see the points below for  the "beacon block root" case (which you used as an example) except they would become REJECT

**funnygiulio** 22:48
AttestationData has exponentially faster verification time than bls sig checks as its just a bunch of if statements

**funnygiulio** 22:49
We do this for blob sidecars, it is the same logic and concept

**funnygiulio** 22:50
The attestation data root would be the equivalent of the kzg commitment, to make a direct comparison

**funnygiulio** 22:58
* according to the constraints up there, the input space for attestation data is very limited. E.g: BeaconBlockRoot must be an ancestor of the finalized checkpoint.

 * If I am not mistaken pubsub uses the msg id to filter duplicates otherwise pubsub would be very inefficient.

* The same scenario for the IO DDOS that you describe can happen already on the current design. Same checks applies, same lookup in db. If anything it is better with my design.

* The only nodes who would not see new attestation datas would be new nodes which can underperform imo as they can catch up later

**funnygiulio** 23:00
The checks itself dont change, which is why computational ddos is unlikely, and the input space for attestation datas would still be too limited to just print any attestation data to publish on pubsub without a ban. And btw the exact same can happen now with regular Attestations, it does not happen because (afaik) msg id of the messages would be already advertised and the message skipped

**funnygiulio** 23:12
TL;DR I mean, sure, everyone can produce any message and spam it but gossip rules bans ban actor and pubsub prevents duplicates. as a matter of fact, by that logic then any IGNORE is just a spammable DDOS vector because you do not ban the peer. i can create fake messages of any sort: voluntary exits, blocks, etc... and spam it to oblivion in the same way i can do with attestation datas but this is not because they have a signature (whose verification CAN actually lead to DDOS as it happened in past mainnet incidents) but rather it is because they are open for everyone to query

**funnygiulio** 23:15
Lastly, I agree, it is extra complexity and maybe you can argue it is not like sidecars. but by getting to the bones of it, i **think** that DDOS-wise the garantees are the same (if not slightly better)

**funnygiulio** 23:17
even if the finalized checkpoint is many blocks behind and you get flodded with unseen attestation datas, the end result would be better bandwidth anyway in all likelihood

**funnygiulio** 23:40
fyi: https://github.com/libp2p/specs/blob/master/pubsub/gossipsub/gossipsub-v1.0.md#iwant. the message id is what gets amplified not the message itself


### 2024-04-04

**nishant0** 05:44
In the proposal using simply the first 8 bytes is insecure as finding a collision is pretty trivial. The total hashrate of the bitcoin network is 600 exahashes / second. So you can technically find 32 collisions for any given root in a second. Also you would have 2 epochs to find and generate a bogus root which is plenty of time for many collisions. Increasing it to 16 bytes would mitigate it for now

**nishant0** 05:45
the message is what we propagate not the message id to our mesh peers

**nishant0** 05:46
Message id is only relevant when we emit random gossip to all our peers every heartbeat

**nishant0** 05:55
I think gossiping attestation data separately is tricky and introduces wierd race conditions. Its already been discussed above, but how we would queue it would be pretty different from our pending queues. Also this would definitely interfere with aggregation, we do not have big window to produce aggregates so you could see more inefficient aggregates being produced. 

Decoupling attestation data from an attestation would necessitate us signing it otherwise anyone in the network can produce such a message and put bogus data in

**funnygiulio** 06:53
Ah okay, but to be clear, this does not change underlying gurantees as that can happen in any topic regardless

**funnygiulio** 06:57
It does add complexity, yes, but 4 secs is a probably relatively big window for the network. Why do you think it will potentially make aggregates less efficient if underlying bandwidth is reduced? It should be the opposite, the fact they are on separate topics, means that some attestations will be delayed slightly but definetely not seeing that exceeding 4 secs overall

**funnygiulio** 06:59
Most of them wont be delayed, quite the opposite. It is just the complexity of needing to keep a queue in memory to be a road blocker. Also note, that as I said before, i would agree if you were talking about new nodes, but i think they wont matter much

**funnygiulio** 07:15
If the delay is one second then fine, It is a stupid idea but 100-300 msec? That is not very significant especially as you have a 2x optimization down the line

**funnygiulio** 07:51
ignore the initial proposal, just the second one


### 2024-04-11

**nishant0** 09:07
It is definitely not a big window, we already have a lot of attestations floating about in the network along with a lot of blocks being propagated at the 4s boundary. It doesn't give us a lot of time to aggregate all these attestations. Now if you further decouple this, verifying attestations require now both the block + attestation data instead of just the block now. You tradeoff bandwidth for increased latency in propagating attestations across the network


### 2024-06-30

**oniblend** 11:18
for eth teams to join https://github.com/enterprises/valhalla-vision


### 2024-07-06

**umairnazir0650** 21:17
As a new researcher in blockchain. while exploring i got very little information regarding error code. As execution and consensus clients use UDP and TCP for peer discovery and further information exchange. there must be errors that encounter while maintaining peer to peer network. 

there is a long list of error codes when it comes to TCP/IP . Is there any specific known error coded specific to blockchain peer to peer network that are not currently addressed? Moreover is there any tool like wireshark etc that can help identifying errors at network level. plz let me know is there any existing research on this?


### 2024-07-19

**merklefruit** 13:45
Hi all, I have a question on blob propagation in relation with PBS. Is mev-boost-relay partially responsible for propagating the sidecars, or is the proposer able to do so by itself entirely if they wanted?

**potuz** 17:20
It depends if the relay is also playing timing games and delaying the reply to the proposer to protect from unbundling, then good luck propagating the sidecars in time


### 2024-07-22

**merklefruit** 07:36
Haha right, that's a good point 🙂


### 2024-12-13

**nishant0** 04:28
<@498009160982724610> For lighthouse have you guys seen any improvements with `IDONTWANT` since devcon ? We are not seeing any improvement, so trying to get more data today to validate some suspicions

**nishant0** 10:10
From observing outgoing IDONTWANT messages and incoming duplicates it unfortunately appears that by the time we broadcast these control messages the blobs are already inflight from all our other mesh peers

**nishant0** 10:10
Would explain why there has been 0 improvement in bandwidth usage

**parithosh** 11:23
Wasnt there some datapoints to indicate that nodes in the edges did see a benefit? (e.g Australia) or did I hallucinate that/confuse it with some other change?

**nishant0** 12:13
Yeah, theoretically if you have one link which is much faster than the rest then it would be beneficial. But it does look like we are trying to optimize for a race. My nodes had peers which broadcasted all their messages at around the same time

**agemanning** 20:53
Last I looked, it was too difficult to tell, becuase only 50% of our peers had updated to support it. We dont have a metric to tell us which of these ones are in our mesh or not. Its highly dependent on which peers in your mesh support it. 
I'll have another look through next week and report back. 
We might implement the ability to cancel sends (at least queued ones) as see if that actually ever happens. Like we have queued messages to send, then get an IDONTWANT. Not sure how prevalent that is, but might be worth checking.

**nishant0** 22:54
We dont have a metric either we just started logging each time we broadcasted IDONTWANTs and each time we received a duplicate. 

If the duplicate was received from a peer who supported v1.2 then we would log it. 

Canceled sends seem like something that might help and worth trying. Should at least allow us to drop queued messages


### 2024-12-17

**popef** 15:24
I'm gonna request a last call for https://github.com/ethereum/consensus-specs/pull/3874 in the next ACDC? any objection?


### 2025-01-08

**jameshe5018** 19:53
<@194432762315407360> I'm working on upgrading the goethereum dependency for Prysm, as part of this we are using discv5 and have a few tests using the listeners created by discv5.
There seems to be a table that gets initialized when the listener is created in a separate go thread but i haven't found a way to figure out how to know when the table is done initializing.
this results in out test looking like
```
    bootListener, err := s.createListener(ipAddr, pkey)
    require.NoError(t, err)
    defer bootListener.Close()
    
    time.Sleep(5 * time.Second)
```
because we don't know when the table is done. is there a way to check for this or would you be accepting any feature request to get something added so I can check against it 😅

**.fjl** 20:02
yeah I know about this

**.fjl** 20:02
we have an internal helper for it, `isInitDone()`

**.fjl** 20:02
but it's not a great solution either way

**jameshe5018** 21:04
is it worth opening a tracking issue for it? or would you rather not as you're aware of it

**.fjl** 21:24
It would be interesting for me to learn why you need it initialized in the test

**.fjl** 21:25
then we can find a solution for it

**.fjl** 21:25
can you point me to the test code

**jameshe5018** 21:32
yup it's part of this PR https://github.com/prysmaticlabs/prysm/pull/14351/files/098254b9a2474911f55f17790b650e09708c60cd#diff-5124e907c6c4fe07080cdae4337613daae261108cd951458bf1125e4508ff89dR51

**jameshe5018** 21:42
thanks


### 2025-01-09

**.fjl** 08:34
following up in dm

**kevaundray** 11:11
Network simulations


### 2025-01-27

**peronosphora** 16:47
Hello all! I am a network architect with over 15 years of experience, specialising in peering, network performance and latency reduction, and infrastructure in general. I was wondering if there is something I might help with. Sorry if this is a wrong place to post this…


### 2025-01-29

**grapebaba** 08:03
For the integration portal in geth, I think there needs to be a consensus on this discv5 issue https://github.com/ethereum/go-ethereum/issues/30581. <@194432762315407360> <@240180844130598912> <@510413979080720385> <@403636673914863626> for current nim and rust impls, i think we need change the spec.

**kolbyml** 09:39
<@822475622956662814> well I would make a PR to update the discv5 spec to match the behavior `nim-eth/eth/p2p/discoveryv5` and `sigp/discv5` uses

**grapebaba** 09:55
That would be great


### 2025-03-10

**justindrake** 10:43
Beam call #3, dedicated to p2p networking, will happen Fri  Apr 4 at 2pm UTC. Please DM me or one of the coordinators (<@836720546842148864> <@741988705656635394> <@1010280066028142662>) for a calendar invite 🙂


### 2025-03-12

**yiannisbot** 08:36
The ProbeLab team is now monitoring discv5 DHT keyspace density to proactively identify potential Sybil and Eclipse attacks on the network. The relevant plots are published at: https://probelab.io/ethereum/keydensity/. Feedback very welcome!

cc: <@194432762315407360>

**.fjl** 08:39
Looks good!


### 2025-03-31

**yiannisbot** 16:30
We've just added new metrics on https://probelab.io ! Apart from the discv5 weekly reports (https://probelab.io/ethereum/discv5/2025-12/), the Gossipsub Block Arrival times (https://probelab.io/ethereum/block_arrival/2025-13/) and the discv5 Keyspace Density (https://probelab.io/ethereum/keydensity/) we now show _daily_ results on a variety of Gossipsub-specific metrics:

- Bandwidth Usage: https://probelab.io/ethereum/gossipsub/bandwidth/2025-13-07/
- Number of Control RPCs: https://probelab.io/ethereum/gossipsub/control_rpcs/2025-13-07/
- Average number of Msg Duplicates: https://probelab.io/ethereum/gossipsub/duplicates/2025-13-07/

Feedback more than welcome.


### 2025-04-04

**ladidan** 12:59
starting in ~1 hour: beam call #3 - p2p networking
Curious to join? Please DM for a calendar invite 🙂

**cskiraly** 13:25
My DM did not seem to go through. Can you send me an invite? Thanks


### 2025-04-10

**potuz** 10:35
<@964433541813375036> I want to go ahead and benchmark with shadow our RNLC POC. I'm pretty sure <@425567222635954178> will be excited about it. Do I need to have a huge machine to do so? Does the EF have one available for a few hours for me to play?

**potuz** 10:36
I don't think it's worth for me to implement the Reed Solomon case without knowing the order of magnitude of the RNLC impact

**nashatyrev** 10:41
BTW just finished RS vs RLNC simulation writeup: https://github.com/Nashatyrev/potuz-pubsub/blob/main/src/main/notebook/Writeup.ipynb


### 2025-04-15

**popef** 14:34
> Do I need to have a huge machine to do so? 
Yes, I have one with 200GB of RAM I used for simulating gossipsubv2. Would you like to access the machine or would like me to simulate your poc first to see how much memory the sim (with empty blocks and no blobs) takes?

**popef** 14:51
I think your branch is here https://github.com/OffchainLabs/prysm/pull/14813
I'm not sure how to build the binaries from source.  The prysm doc only tells me how to run it using bazel, https://www.offchainlabs.com/prysm/docs/install/install-with-bazel/#run-a-beacon-node but I need a real binary like the one here https://github.com/OffchainLabs/prysm/releases/download/v5.3.2/beacon-chain-v5.3.2-linux-amd64

**potuz** 15:24
Ah perfect, yeah I'm preparing binaries right now for a devnet at the same time so that I bench against develop, will ping you in a bit

**popef** 15:46
So it's not easy for someone to build the binaries  themselves?

**potuz** 16:18
with bazel is very simple

**potuz** 16:50
ah <@964433541813375036> you'll need my binaries anyway, I'm building special ones that delay the block broadcast so that I can actually meassure how long transfer takes

**potuz** 16:50
that's not in that branch

**potuz** 19:51
These are the images:

gcr.io/prylabs-dev/prysm/validator:HEAD-11fd5cb
gcr.io/prylabs-dev/prysm/beacon-chain:HEAD-11fd5cb

 you will need --delay-block-broadcast=2s
      - --use-rlnc
   
In the beacon (the former is so that you know that block production is not being counted as part of broadcasting) 

And in the vc
      - --use-rlnc

The vanilla non RNLC version is without the use-rlnc flags


### 2025-05-09

**yiannisbot** 14:52
ProbeLab has deployed a tool to monitor uptime of Ethereum's discv4 & discv5 bootstrapper nodes:
https://probelab.io/ethereum/bootstrappers/discv4/
https://probelab.io/ethereum/bootstrappers/discv5/

The tool can be used to monitor the uptime of any node (doesn't have to be a bootstrapper) based on their libp2p multiaddress or ENR. Ping me if there's interest for other nodes to be added to the list 👍


### 2025-05-19

**gottfriedherold** 19:16
Hi, we (Dankrad Feist, Gottfried Herold, Mark Simkin, Benedikt Wagner) recently worked on networking solutions for data availability sampling and put out a preprint on https://arxiv.org/abs/2504.13757 for a distributed data structure that works with very low honesty assumptions (and that actually has security proof).
See e.g. https://ethresear.ch/t/robust-distributed-arrays-probably-secure-networking-for-das/22328
I will give a talk about our construction next Monday, 26th May, 13:30 -- 14:30 CEST in our cryptography seminar about the construction. Maybe some people here are interested.
Pinging <@194432762315407360> in particular, as we had some discussions about this in the past.


### 2025-05-25

**raulvk** 09:48
Hi! is there a link to watch the seminar live?

**.fjl** 11:38
I'm also interested to listen

**gottfriedherold** 20:11
Hi, the seminar link is
https://ethereumfoundation.zoom.us/j/7545616144


### 2025-05-27

**raulvk** 13:10
<@761645159095599144> <@486501030046203915> can i get a link to the recording, pls?

**barnabemonnot** 13:10
I think it was <@862973562243252234> 's zoom room

**asn_d6** 13:26
Sharing recording from yesterday's talk: 
https://ethereumfoundation.zoom.us/rec/share/hTYfTHVQ1KcDW262V_rIxnRESrYhxE6KPmmsaVOsRIWkBIWlbF0R8qqvIjuzwdlw.fE_1uO0QmTm0XV_1?startTime=1748259338000
Passcode: $eL*mc=0


### 2025-06-05

**cortze** 08:02
<@654267572107083777> do you know by any chance if Nimbus cancels ongoing msg transmissions when it receives an IDONTWANT for the same MSG_ID? 
If so, is this also applied to the ongoing replies of incoming IWANT messages for the same ID?


### 2025-06-06

**peronosphora** 13:08
<@862973562243252234> thanks for the tip about the call and providing the link, I just noticed your post here. Regarding the networking part (questions and feedback) what would be the best way to provide it to you? Here in this thread or how?

**tersec** 13:22
interesting, don't know offhand

**tersec** 13:23
Nimbus and `nim-libp2p` are separate projects, in general, obviously we work closely together but I might not know that level of detail about `nim-libp2p` implementation strategy

**asn_d6** 17:42
I think this is a great place to provide feedback. The original authors will also be able to see it.


### 2025-06-16

**grapebaba** 06:55
Since we are working on zig-libp2p for ethereum, a quick question about multiplex. From this artical https://blog.libp2p.io/libp2p-and-ethereum/#how-ethereum-beacon-nodes-use-libp2p-%F0%9F%94%8D yamux is optional. However is it up to date? Have all clients transited to yamux already? We wanna only to implement yamux.

**pawandhananjay** 08:24
not all clients have yamux support. See https://github.com/ethereum/consensus-specs/pull/3866

**grapebaba** 09:22
Got it.

**cortze** 09:54
there is a big push towards deprecating mplex anyways, maybe it is time to migrate all the teams to yamux until QUIC is adopted?

**grapebaba** 09:58
https://github.com/OffchainLabs/prysm/pull/13786 it seems the PR need be updated


### 2025-06-17

**grapebaba** 08:15
follow up question, does it mean on the mainnet nimbus and teku have been still using mplex?

**tersec** 08:18
this was rejected as an option when it was proposed last week in the interop

**tersec** 08:19
Can't speak for Teku, but for Nimbus yes

**grapebaba** 08:22
got it


### 2025-06-21

**raulvk** 21:18
Yes for both. We’re prioritizing upgrading all clients to QUIC and deprecating mplex. zig-libp2p should do the same


### 2025-06-25

**pcaversaccio** 10:55
I have been looking into Dandelion++ lately and I'm getting more and more convinced that we should ship this mid-term for Ethereum. But before I go deeper into this rabbit hole, I wanted to understand from you core devs what would be potential bottlenecks and challenges or if there is even an improvement over Dandelion++ you guys have thought about? Any feedback would be appreciated.


### 2025-06-26

**parithosh** 13:02
<@106441459183423488> or `@raul`(he's OOO) would be the ones who might have thought about it

**marcopolo__** 18:51
Latency is the biggest concern with these class of approaches. Where do you think you’d want to apply this to? Is the increased latency tradeoff okay? 

Also keep in mind new DoS vectors as potential issues.

**pcaversaccio** 18:54
"Where do you think you’d want to apply this to?" for transactions, at the p2p level - I personally don't see any issues with the increased latency if I get more privacy in return

**marcopolo__** 18:57
Yeah, increased latency is fine for transactions for certain use cases. Are the transactions encrypted between hops in the initial distribution phase?

**marcopolo__** 18:58
In other words, Can relays see the transaction?

**pcaversaccio** 19:02
I would like to combine this with mixnets like nym to have it onion-encrypted through the mixnet

**marcopolo__** 19:04
Then the potential issue is DoS vectors, as relays now use resources (bandwidth) for opaque values. 

Does this have to live in the core EL clients? Could this be a sidecar that does the mixnet/relay and “disperses” the final value by sending it to its local EL client.

**pcaversaccio** 19:06
> Does this have to live in the core EL clients? Could this be a sidecar that does the mixnet/relay and “disperses” the final value by sending it to its local EL client.
That's where I need feedback from you guys - trying to understand the complexity around this as simplicity is still the endgoal always

**marcopolo__** 19:07
My opinion, make this a sidecar. It can always be merged into core later.

**pcaversaccio** 19:09
one concern is that the sidecar must not become a single point of failure

**pcaversaccio** 19:09
(just a quick thought now)

**marcopolo__** 19:09
Not sure I follow. How is different than the non-sidecar approach?

**pcaversaccio** 19:12
I mean if the sidecar goes down and you design the EL to tolerate sidecar failure it's fine; but endgoal should be privacy be default and only "obfuscated" txs should be allowed to propagate

**pcaversaccio** 19:13
or in other words: we don't allow any leaks

**marcopolo__** 19:20
Some use cases might want lower latency txs than what this can provide.

**marcopolo__** 19:20
Agree if the intent is to obfuscate, it should not leak. that should happen by design.

**cskiraly** 19:23
I see in the Dandelion++ paper they are speaking of dandalion epochs "in the order of 10 minutes". That clearly does not fit all of our use cases, and goes against our efforts to reduce inclusion times and finality.

**pcaversaccio** 19:31
"when its internal clock reaches some threshold" - the question is if we can tweak this in a smart way for our use cases

**cskiraly** 19:44
I admit I'm not too familiar with Dandelion++, but I see some signs that makes me suspicios.
- The paper I'm seeing cites only very few works, while the literature on PETs is wast and goes way back in time.
- It also admittedly changes many fundamental parts of Dandelion, because of "simplifying assumptions made in Dandelion ... can lead to serious deanonymization attacks". What makes then Dandelion a good basis at all?
- While the abstract appeared in Sigmetrics, which is a good sign, I don't see a full paper going through peer review, which is not a good sign in anonymity research.

And, then, there are papers like this: https://arxiv.org/abs/2201.11860
 I did not go through this second one, but it states "we model Dandelion, Dandelion++ and Lightning Network. We study different configurations and demonstrate that none of them offers acceptable anonymity to their users"

Before going down that rabbit hole, I would take a critical look at what's the right basis to use.

**cskiraly** 19:54
Correction, now I've found the full paper. It already seems much more serious 🙂

**cskiraly** 20:04
As for combining with onion encryption: one problem I see is that onion encryption requires source routing on the overlay (source routing means the source decides the whole path, there are no routing decision along the path, as e.g. in Tor). I might be wrong, but I don't think that combines well with the forwarding policies in Dendalion++.

**pcaversaccio** 21:07
This is interesting: https://github.com/vacp2p/research/issues/119

They looked into Dandelion++ for Waku

**pcaversaccio** 21:09
(Monero uses Dandelion++ since 5 years, so need to look into their implementation a bit)

**marcopolo__** 21:09
Note that all my comments apply to any anonymity protocol. I'm personally not familiar with Dandelion++ specifically, but the points should apply to any protocol we choose.

**marcopolo__** 21:10
I can imagine a combination dandelion shuffle and source routing, where at the end of the shuffle you add one more source routing hop that enables onion encryption.


### 2025-06-27

**cskiraly** 06:23
Technically that could work, but I'm not sure what it achieves. Some onion routing solutions already apply some level of delay, traffic shaping, and traffic flow confidentiality to  mask the traffic pattern.

**cskiraly** 06:26
The Vac team of IFT (who also does Waku) has several past and ongoing works related to anonymity and privacy in Ethereum. If you are interested in the topic, worth contacting them.


### 2025-08-04

**agemanning** 03:50
Not sure where best to post this, but I'm doing an experiment and go, js and java (Prysm, Teku and Lodestar) are violating the prune backoffs in gossipsub. I'm assuming each client is using a > 30 second prune back-off. 
Here are some initial statics I've got for versions that are doing this:
```
CLIENT BREAKDOWN
----------------------------------------

Prysm:
  Total violations: 58 (43.9%)
  GRAFT after messages: 29
  Prune backoff violations: 29
  Top versions: Prysm/91b44360fcd74bad41f38b79bb3b05094408a2d0(28), Prysm/eafef8c7c803f5a63755a9a63377c3bd6459aa41(14), Prysm/b4a66a09933007af2ff25a8970daaaf810896038(6)
  OS info: unknown(58)

Teku:
  Total violations: 44 (33.3%)
  GRAFT after messages: 22
  Prune backoff violations: 22
  Top versions: Teku/v25.5.0(26), Teku/v25.6.0(14), Teku/v25.4.1(2)
  OS info: linux-x86_64(44)

Lodestar:
  Total violations: 30 (22.7%)
  GRAFT after messages: 15
  Prune backoff violations: 15
  Top versions: Lodestar/v1.32.0(14), Lodestar/v1.29.0(6), Lodestar/v1.31.0(6)
```


### 2025-08-12

**potuz** 00:09
<@390327547038007297> <@602753420033785856> may have data on this, otherwise we can set up an experiment for this, actually I do think that it has to be sublinear, specially in the context of that thread that we'd expect every single attestation to be the same https://ethresear.ch/t/lmd-ghost-with-256-validators-and-a-fast-following-finality-gadget/22856/12?u=potuz


### 2025-08-13

**robertosaltini9500** 06:54
That would be interesting.
There is also currently a parallel effort to benchmark the perofrmance of post quantum signature aggregation.

**potuz** 09:49
Yeah I imagined that's where you came from


### 2025-08-27

**raulvk** 00:14
<@106441459183423488> ^^

**agemanning** 00:22
Thanks for the ping. We sorted it out for go. I think there's some async ordering issues with js and maybe teku. But i've figured out a decent workaround


### 2025-12-10

**arnetheduck** 16:13
I saw https://github.com/libp2p/specs/blob/marco/partial-messages/pubsub/gossipsub/partial-messages.md just now which made me curious  - this does not at all look like something that libp2p needs to concern itself - ie it looks very "application-specific" and looks like it could ostensibly be solved in the ethereum spec instead - is there some relevant background to read? cc <@106441459183423488> <@857052906495017000>

**marcopolo__** 16:15
https://ethresear.ch/t/gossipsubs-partial-messages-extension-and-cell-level-dissemination/23017

**marcopolo__** 16:18
linked in the post, but here's the consensus specs draft PR: https://github.com/ethereum/consensus-specs/pull/4558. I'll write an EIP soon as well.


### 2025-12-22

**leobago** 12:18
Sharing this here: https://ethresear.ch/t/eip-8077-nonce-gap-simulation-report/23687


### 2025-12-25

**ryg9705** 16:20
I have implemented a minimal libp2p library in Elixir and have an Elixir client that is passing all the spec tests up to Fulu. When I initialize my discv5 discovery with the mainnet bootnode ENRs and start to maintain a peerstore. I connect to 150 peers but from the Status messages almost everyone is on fork_digest ad532ceb but given the Fulu Fork Version and Genesis Validator Root of mainnet shouldn't the majority of peers advertise 82fae541? Hence, I'm dropping them and not syncing. Anyone has an idea what I might be missing.

**leobago** 19:42
`ad532ceb` => Electra fork digest
`82fae541` => Fulu fork digest (Before BPOs)
`cb0d1acc` => Fulu BPO1 fork digest
After Fulu, you need to apply a XOR mask with the hash of the BPO parameters in order to get the fork digest. You can find more details here: https://ethereum.github.io/consensus-specs/specs/fulu/beacon-chain/#modified-compute_fork_digest

**ryg9705** 20:09
<@478543974156730369> Thanks. Is this covered in a test vector that I must have missed? I have a wrapper around the Python generator and for all forks and presets I generate everything, but under minimal/fulu/networking there are only vectors for get_custody_groups, compute_columns_for_custody_groups. Under the general preset for fulu it generated some kzg test vectors.

**leobago** 20:20
Sorry, not really sure about the coverage of the test vectors. 
I think someone from the PandaOps team should be help you.


### 2026-06-03

**wemeetagain** 16:32
If anyone's interested in revisiting the QUIC discussion, I've opened https://github.com/ethereum/consensus-specs/pull/5330 to make QUIC the primary and required transport, retaining TCP as a recommended fallback.


### 2026-06-05

**nashatyrev** 08:06
From this perspective I would probably discuss deprecation of mplex in favor of yamux. My point is that yamux is a way more complex than mplex, provides not that many benefits (if any at all in our use case). Assuming this I would prefer to keep fallback protocol simple and battle tested, i.e. TCP + Noise + Mplex

**sukunrt** 11:08
nodes MUST support both QUIC and TCP till all clients have QUIC support, right?


### 2026-06-09

**wemeetagain** 07:17
This is a good point. This originally came up bc <@518625292747669516> messaged me that Lighthouse was soon to [disable mplex by default](https://github.com/sigp/lighthouse/pull/9365) in an upcoming release. And so discussion about which transports the protocol mandates is back on the table. I tend to agree with you that keeping a simple and battle-tested fallback is beneficial, but you'd need to convince Lighthouse folks of that. Imo the most important item is just to elevate QUIC in the specs. My PR intentionally states that the fallback SHOULD be there, not MUST. And with all of the p2p discussions, the desire is to use QUIC more directly in the future, so I see heavier reliance on QUIC enshrined now being a good stepping stone in that direction.

**wemeetagain** 07:18
I think all clients support QUIC now, but we should inventory all clients to ensure this is already the case.

**tersec** 07:44
Nimbus doesn't quite yet, but will soon. The support needs to be turned on by default


### 2026-06-18

**__flcl** 11:42
Want to experiment a bit with transport / app level protocol testing by making a framework that would allow to spawn a node or more and send packets that would test specific cases, execution spec tests like but for networking. The idea of allowing adding lots of tests in easy way by different parties seems very nice. Wdyt guys? There are for sure some test suites for quic and other protocols. But I don't know a common solution to check all protocols we use/need apart from a several of tests in geth devp2p tool. I'd aim 10k of them or so. It might speedup ethp2p development by different clients in part of simpler/faster testing

**__flcl** 12:09
Hmm it actually may even become a benchmarking solution too

**cskiraly** 12:16
Hive is spawning a node (or more) and sends packets to test specific cases. I'm not saying it is the only and ideal solution, there is clearly space for more test tooling, but what you have in mind more specifically?
<@106441459183423488> also buil test frameworks, focusing on the test cases on the libp2p part. I've built large scale DHT tests. We have Kurtosis, and we have Shadow based solutions. Which way you want to develop your solution?


### 2026-06-19

**marcopolo__** 01:23
I think we do a lot of what you're describing as part of https://github.com/libp2p/test-plans.

We have transport interop tests, hole punching tests, and gossipsub interop tests (with various gossipsub scenarios). The underlying tools you use depend on what exactly you're doing. Shadow works really well for interoping protocols like gossipsub for example.

**marcopolo__** 01:26
Take a look at how the gossipsub interop works: https://github.com/libp2p/test-plans/tree/master/gossipsub-interop (and add dotnet-libp2p to that 🙂

New test cases can be implemented by writing a new script with the specified instructions. Implementations implement a simple interpreter for each instruction. The lets new tests be developed without needing any implementation changes.

**__flcl** 10:53
<@857052906495017000>  <@106441459183423488>  I want to be able to test such details in quic like handshake parameters, certificate details, packet reordering(so some of it can be counted as testing options agreed on by the certian network participants, others confirm protocol implementation is not buggy in general);  multiplexing limits and backpressure counting that may be also about yamux/qmux over tcp; pubkey exchange; more discovery packets testing; what happens if node cannot restore context from rlnc or gets gossip too lately. Share vulnerabilities fndings as tests. More like very isolated detail tests against (partial) reference implementation, but not limited to that. Current libp2p tests are more like interop + way less detailed that what I mean. Yeah I used those tests while writing .net libp2p, I'd say execution specs format would help me more.

**__flcl** 10:59
Thanks! Added an issue about gossipsub-interop. Btw benchmarking interop revealed so much more than transport-interop

**marcopolo__** 15:14
Is your goal for any implementation to reuse the tests itself or for only a single reference implementation to have these tests?

If it is for any implementation you probably want to look at Shadow. You'll need some small changes to shadow (for example if you wanted specific packet reordering setups), but you should be able to setup what you want.

> Current libp2p tests are more like interop + way less detailed that what I mean

I think the gossipsub interop tester is closer to what you're looking for. But it is focused on gossipsub.

**marcopolo__** 15:21
generally agree with you <@277500722655002624> , these tests would be great

**__flcl** 15:42
Wanted to use reference implementation just to send packets to test as many implementations that may be used in the network as possible. Shadow seems to be cool, let me try to use it, ty again!

**marcopolo__** 15:57
np, reach out if you have any questions. I've thought about this a bit 🙂


### 2026-06-21

**.fjl** 08:40
For devp2p, we have a test framework like this. The tests are defined in go-ethereum/cmd/devp2p/internal/ethtest, and they are also executed on hive against all clients. I think something similar is needed for CL testing, also discussed this recently with Sukun


### 2026-06-22

**jellydnes** 14:26
Hi all,
I'm curious what people are using for long-running bootnode clients to help peer private networks. 
I noticed ethapndaops has [bootnodoor](https://github.com/ethpandaops/bootnodoor) however it doesn't look like a release has been cut in half a year, is this actively recommended?
Geth used to package a bootnode implementation in client:go-alltools, but that seemed to be dropped around version 1.14.
Are their any other tools teams are using for strictly bootnodes?


### 2026-06-25

**mysticryuujin** 15:03
I was just looking at this `reth p2p bootnode` is probably your best bet for a lightweight bootnode on the EL side, lighthouse has a bootnode option as well on the CL side

**.fjl** 17:44
You can also use the `devp2p` tool from go-ethereum

**.fjl** 17:44
It has an official replacement for the `bootnode` tool


### 2026-07-02

**sukunrt** 09:00
I just made this PR that allows republishing(forwarding) attestations which were ignored when they were received. They were ignored because the node didn't have the corresponding block.
https://github.com/libp2p/go-libp2p-pubsub/pull/719

Do other CLs forward the attestations when the block is received?

**tersec** 09:10
Nimbus doesn't. This is a major change

**tersec** 09:10
"allows republishing", i.e. "allows consuming significantly more resources". Is it attestation-specific?

**tersec** 09:11
and this also disables a certain aspect of DoS-protection on the network

**sukunrt** 09:24
The motivation is attestations.
Do you process them when you receive the block?

**sukunrt** 09:25
Like? I assume you'll limit the number of entries that are enqueued for later processing.
The other alternative then is for attestors to just attest at 4s mark. How would they know if the peers have the block?

**tersec** 09:27
ah, I see what you mean

**tersec** 09:27
IGNORE turning into post-hoc ACCEPT

**tersec** 09:27
ok, it's safety-neutral, but no, Nimbus doesn't do this


### 2026-07-03

**danielknopik** 14:09
> Do other CLs forward the attestations when the block is received?
Yes, LH does this, by not reporting a validation result to libp2p until the block has been received


### 2026-07-13

**potuz** 11:23
We were badly affected by this 🙁

**tersec** 11:24
spec says optional


### 2026-07-15

**wolovim** 18:54
https://forkcast.org/calls/p2p/004


### 2026-07-29

**wolovim** 20:29
https://forkcast.org/calls/p2p/005


### 2026-07-30

**jochembrouwer** 15:57
Hi <@194432762315407360> <@687974325072035882> https://github.com/ethereum/EIPs/pull/12033 is blocked by a comment, we need to clarify, I opened a draft PR to add that clarification, could you please check and approve my changes? https://github.com/ethereum/EIPs/pull/12045

It adds the clarification below the three bullet points (see pic)

**jochembrouwer** 15:57
[attachment: image.png]

**jochembrouwer** 16:02
It removes the comment `<!-- Needs exact formula -->` which blocks us currently to move it from Draft->Review per https://github.com/ethereum/EIPs/pull/12033

**jochembrouwer** 18:43
Ugh I posted this in CL-networking, oh well


### 2026-08-07

**barnabasbusa** 09:37
https://github.com/libp2p/go-libp2p/pull/3259 <@477396362917576713> I noticed that we can't safely bump our dependencies past this version due to the super strict timeout of 5s. Have you tested this against teku client for example? I noticed that teku usually takes about 5-7s to identify

**barnabasbusa** 09:40
https://github.com/ethpandaops/ethcore/pull/143#issuecomment-5214997770


### 2026-08-12

**wolovim** 18:22
https://forkcast.org/calls/p2p/006


### 2026-08-17

**sukunrt** 14:11
fix here: https://github.com/ethpandaops/ethcore/pull/148
You're blocking on the connection handler which blocks a lot of internal things in go-libp2p connection handling. The handler is for quick bookkeeping tasks. I've added a semaphore to do the processing. It breaks lighthouse now, but for other reasons.

**sukunrt** 14:12
gh is down so I can't edit the description and mention the lighthouse breakage.


### 2026-08-26

**wolovim** 18:17
https://forkcast.org/calls/p2p/007


### 2026-09-03

**cskiraly** 12:36
Hey, I have done a prototype implementation (just prototype, nothing settled, in prysm) of EIP-8371, and did a bunch of simulations. See it here:
https://ethresear.ch/t/rowdas-eip-8371-distributed-blob-reconstruction-measured/25897

