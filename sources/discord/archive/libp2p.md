# #libp2p

Eth R&D Discord, category: Channel Graveyard. Source: github.com/ethereum/eth-rnd-archive.


### 2019-07-17

**agemanning** 07:52
Hey all! This PR discusses some potential ways forward about how we can standardize our libp2p stack for an initial libp2p testnet: https://github.com/ethereum/eth2.0-specs/pull/1281

There are some decisions being made and I'm conerned there is not enough involvement from all teams. If you have any spare time, could you have a look over this and share your opinion on this. Even if you hate it and prefer to go a different path, this way we can iterate :).


### 2019-07-26

**m.kalinin** 06:40
What does everybody think about forward compatibility of eth2 network stack? Do we need to support it or not? I've put my opinion and possible solution based on discovery v5 in this comment https://github.com/ethereum/eth2.0-specs/pull/1281#issuecomment-515030592? 

Would be great to know what other teams think about it. Maybe there are other approaches to updates in live p2p networks that I am not aware of.


### 2019-08-02

**m.kalinin** 17:02
Do I understand correctly that "Interop" sections in updated network spec are related to a multiclient test network that we're aiming to have in October?

**ralexstokes** 17:20
It’s what I’m targeting for initial libp2p interop in September to get ready for longer standing testnets in October

**arnetheduck** 19:28
+1  https://github.com/ethereum/eth2.0-specs/pull/1328 as sep interop target


### 2019-08-06

**agemanning** 02:51
+1


### 2019-08-31

**wemeetagain** 15:42
for the `BeaconBlocks` response, which using ssz-encoding returns a vector of blocks, how is the length of the vector determined? or how are others doing it? The spec says to only return blocks if they exist for the requested slots, so the length of the vector in the response isn't able to be determined solely from the request.

**nishant0** 15:45
<@534934855113506836> for blocks that dont exist, we return a ssz null object in its place

**wemeetagain** 15:49
so the response is a vector of Union[null, BeaconBlock] ? or is that a zeroed out BeaconBlock?

**nishant0** 15:51
It would be the first case, the size of the vector doesnt change from the request

**wemeetagain** 15:52
ok, thanks

**djrtwo** 15:58
Its not a union type. Its is just missing. The type is an SSZ List rather than Vector. The max length of the list is `SSZ_MAX_LIST_SIZE`

See the "encoding strategies" in the spec (sorry no link. On mobile)

**wemeetagain** 16:00
ok, I'll put in a pr to change/remove this line `*Note*: Parameters defined as `[]VariableName` are SSZ-encoded containerless vectors.`

**djrtwo** 16:01
<@498009160982724610> <@449019668296892420> i think we need to define interop values for some if the network configuration constants before next week (`REQ_RESP_MAX_SIZE`, `SSZ_MAX_LIST_SIZE`, etc). Will take a look when back on computer

**djrtwo** 16:02
That looks like it is in error. The beaconblocks request is a List. The recentbeaconblocks is a known length so could be a vector but also could for consistency just be a list. There isnt really a major gain in specifying as vector here

**djrtwo** 16:03
So yeah, PR would be great


### 2019-09-01

**agemanning** 08:14
I think we should also remove the 1 to 1 mapping. If a block is not known it should not return it in the list. It shouldn't be SSZ null as that makes us encode all non-null blocks with extra bytes. It's also easy to figure out which blocks are missing if any.

**arnetheduck** 11:29
I'm happy to remove 1:1

**arnetheduck** 11:29
re constants, we can just use some random value like 1 or 10 mb or whatever

**arnetheduck** 11:31
one thing to think about: what's the correct behavior of a response that doesn't fit: truncate to fit as many responses as possible or error request (ie imagine loading the whole history of 4 months woth of blocks).. responding "as much as possible" makes some sense because the client making the request doesn't know how large the blocks are and thus cannot determine how many blocks to request

**agemanning** 11:32
Yeah, potentially we give an error response. I think batch requests should only ask for a max number of blocks which can never go over the max size to prevent this

**arnetheduck** 11:34
yeah, it's just a bit risky: for the vast majority of cases it'll work, but then when someone spams the network with a max_size block, everything breaks down - or in the "normal" case we have to be very conservative

**arnetheduck** 11:35
the problem here becomes to differentiate "I don't have the block" from "I have the block ,but won't give it to you now"

**agemanning** 11:35
True. So I guess a standard error response so that we can re-request less blocks in that case

**djrtwo** 12:54
Isnt the 1:1 mapping for BeaconBlocks already removed <@498009160982724610>? I think this is just a distinction on the ssz type (list or vector) and it should be list

**agemanning** 13:05
I was referring to this: 
```
The response is a list of BeaconBlock with the same length as the request. Blocks are returned in order of the request and any missing/unknown blocks are left empty (SSZ null BeaconBlock)
```
In the `RecentBeaconBlocks` request. Currently, we dont rely heavily on this request, but the spec currently would indicate a union type, when it may be more efficient to just have a list of beacon blocks, with unknown blocks removed.

**agemanning** 13:09
We are currently only using `RecentBeaconBlocks` with a single hash lookup (if we don't know a parent), so we are not really looking up a list of hashes. It's more just about the encoding.

**djrtwo** 13:12
Ah, but is "an ssz null beaconblock" an empty beaconblock or is it `null`

**agemanning** 13:12
I would have assumed `null` to reduce size transmitted. But I think we should clarify

**djrtwo** 13:14
Right

**agemanning** 13:14
I think I added this... but at the time I didn't consider that a union type would require more bytes for non-null objects

**djrtwo** 13:16
The rationale for keeping a 1:1 mapping on this operation was to be able to do fast or parallel verification and usage of specific blocks that were returned. Otherwise, you have to sequentially walk through the list and hash verify each to know what blockroot it belongs to

**agemanning** 13:17
Yep makes sense. The only use I could find for this was to lookup parents. But if I see a block I don't know, I can only lookup it's parent, so I find myself only using a single hash for this request.

**agemanning** 13:18
So is your preference for a null block, or a null ssz?

**djrtwo** 13:20
I wasnt thinking of the union type when we wrote it but thats exactly what this is for.. right?

**agemanning** 13:21
Yeah, sounds right to me.

**agemanning** 13:21
The downside is adding a small amount of data for every non-null object returned

**djrtwo** 13:22
> I think I added this... but at the time I didn't consider that a union type would require more bytes for non-null objects

4 bytes for the type index, right?

**agemanning** 13:23
I think so, yeah

**djrtwo** 13:23
Hmm

**djrtwo** 13:25
> The only use I could find for this was to lookup parents. But if I see a block I don't know, I can only lookup it's parent, so I find myself only using a single hash for this request.

A bit confused by whar you mean here

**djrtwo** 13:27
Ah, i see

**agemanning** 13:27
Actually don't worry, I was thinking in the context of a client starting up from scratch.

**agemanning** 13:28
`RecentBeaconBlocks` could be used for starting from Weak Subjectivity period... then for downloading blocks backwards to genesis from the current finalized state

**agemanning** 13:29
In that case we would know the hashes we want to download.... in the normal client running and syncing... if we know hash, we typically know the block. In the case we get a block from the network that we don't know of or its parent, we use `RecentBeaconBlocks` with a single hash lookup.

**agemanning** 13:30
My statement was that ignoring a client trying to sync backwards,  I didn't see a use case of asking for more than 1 hash

**djrtwo** 13:35
Right.. I feel like I'm forgetting an intended usecase here. The syncing backward with this method would require knowing all the block hashes and isnt intended

I suppose if you saw 3 attestations on network with blocks you didnt know, you could batch but that seems unlikely

**djrtwo** 13:36
<@449019668296892420> you have the original rationale in your head?

**agemanning** 13:38
Yeop, for syncing backwards can't we collect the hashes using the state's historitcal roots recursively to collect the block hashes, then we can use `RecentBeaconBlocks` to request them?

**djrtwo** 13:45
If you happen to have fully synced the state but dont have prev blocks and your peer will serve them to you via has, then yeah you are right. Wasnt the originally discussed intended use. 

Note that the direct hash lookup method via RecentBeaconBlocks is only MUST since latest finalzied whereas the sequential lookup via BeaconBlocks is MUST since weak subjectivity. This was to reduce the unordered db hit requirement for historic blocks

**agemanning** 13:46
Yep cool. Thanks.

**djrtwo** 13:48
So the only motivating factor for recentbeaconblocks being multiple is to have seen multiple hashes on the wire that you didnt know about and batch requesting to find them

**djrtwo** 13:48
Unless <@449019668296892420> can enlighten us

**arnetheduck** 13:49
<@291925846556540928> original motivation was it was because the old requests gave the block body without header, so it would be hard to construct block root from response

**arnetheduck** 13:52
syncing more than one hash won't happen too often, agree..  essentially, we keep a table of all orphan block roots and have a request manager to try to fetch them from reasonable sources, so theoretically it could know of more than one and batch the request.. but as far as I'm concerned we could also change the request to be single-block - that allows for more simple error handling/reporting because you no longer have to aggregate errors

**arnetheduck** 13:54
when discussing it last, we were wavering back and forth between nil blocks or not, and kept nil for no particular reason except that the old, body-only request (that had a good reason) did it this way


### 2019-09-04

**m.kalinin** 14:44
Processing `RecentBeaconBlocks` as it's spec'd atm may open a DoS vector. One may send a set of random hashes and according to the spec node has to do database lookup for each of those hashes. In a vast majority of cases random `null` lookups bypasses all caches and eventually hits disk, even bloom filters won't help much in there. A node might want to stop querying database after first non-existent entry and respond back with blocks retrieved before null-entry occurred.

**m.kalinin** 15:01
Also, depending on the implementation, random `null` queries may flood cache with non-existent entries.

**djrtwo** 17:22
That is why it says "Clients MUST support requesting blocks since the latest finalized epoch." rather than since the weak subjectivity period. This allows to manage a hot cache for the request domain and easily respond with null in the case of a miss


### 2019-09-05

**m.kalinin** 08:00
Oh, with this condition it looks better.


### 2019-10-23

**trent_vanepps** 19:12
Hey all, just wanted to give a quick update > Whiteblock has been heads down redesigning our methodology, topology, and test client for our gossipsub testing efforts in collaboration with Adam Hanna from the Protocol Labs side.

The specific utilities and details of these tests are provided within this repository: https://github.com/whiteblock/gossipsub-testing

Please join us here for discussion: https://community.whiteblock.io/t/gossipsub-tests/17


### 2019-10-24

**wemeetagain** 16:25
re: gossipsub testing, there's also an effort starting up by Protocol labs and Chainsafe to build a gossipsub visualizer

**wemeetagain** 16:26
basically PL is going to be adding some tracing infra to go-libp2p-gossipsub and we'll use that to visualize the network, mesh changes, message propagation, etc thru a web console

**wemeetagain** 16:26
I think there will be some nice synergies w the whiteblock work

**trent_vanepps** 18:37
awesome. looking forward to see what comes of it. what does the timeline look like?

**wemeetagain** 18:54
we're starting to prototype the web console in parallel with the PL starting an initial tracing implementation. there are no hard commitments, but from murmorings, it seems like an embryonic tool should be available in ~1 month


### 2019-10-25

**arnetheduck** 07:40
is this based on the matrix tool that was previewed at some point?

**wemeetagain** 14:34
Not sure if we will use that matrix tool as a base, but I think the result will be similar


### 2019-10-29

**nic619** 07:01
Hi all. I had a question regarding `BeaconBlocksByRoot` request. I have two use cases for this request in mind:
(1) requesting parent block by root(`block.parent_root`) for a orphan block received over gossip and
(2) requesting attested block by root(`attestation.data.beacon_block_root`) for an attestation received over gossip

If these two use cases make sense, my question is that these two kind of roots are of type `SigningRoot` however in `BeaconBlocksByRoot` we request roots by type `HashTreeRoot`.
Maybe I'm not aware of it but is there a way to convert root from one type to another?

**arnetheduck** 07:16
<@416196008687697920> right - the intent was that it should request by signing root, but this is not clear in the text - I'll make a patch

**nic619** 07:33
Got it. Thanks!

**arnetheduck** 07:49
https://github.com/ethereum/eth2.0-specs/pull/1457


### 2019-11-26

**trent_vanepps** 15:37
just wanted to bring this to people's attention, Whiteblock is moving forward with "random topology generator that utilizes the Barabsi-Albert fully connected model" for Gossipsub benchmarking

<@203220829473996800> 

https://community.whiteblock.io/t/gossipsub-tests/17/29


### 2020-04-04

**babarali7238** 14:27
<@420951281910284289>


### 2020-06-22

**agemanning** 05:46
Hey all. Is anyone using gossipsub 1.1 in testnets? Wondering about how it performs and/or scoring settings. In particular, I'm wondering about how a peer that is syncing gets scored. 
A syncing peer shouldn't propagate any attestations and/or blocks because it cannot verify them. It will then look like a censoring peer and I think gossipsub will negative score such a peer. I guess potentially we need to be careful with when to subscribe to channels and/or adjust the scoring parameters. Anyone had a look into this yet?

**arnetheduck** 05:53
that's an interesting observation - we're juggling this for the purpose of our own nbc-level peer scoring as well

**arnetheduck** 05:55
we're considering something like delayed scoring, but it's a bit awkward - ie when queueing up orphans, if they fail to apply when the parent comes around we can score the peer accordingly

**arnetheduck** 05:57
not subscribing while syncing is a bit awkward as well - ideally one would subscribe as a listening-only peer and not forward blocks in this period, because from a distributed synchronization point-of-view, subscribe-then-sync plugs all the race conditions that otherwise happen

**nishant0** 10:21
yeah its a bit tricky there, a syncing peer could easily be penalised due to a low `Mesh Message Delivery Rate` , and eventually removed from the mesh. There would probably need to be a way to signal to other peers
in the mesh that you are 'syncing' , so that the new peer is not booted out before it can get fully synced.


### 2020-06-25

**0x1dea** 11:47
<@!498009160982724610> good point , but I actually wonder in general if all those new gossip 1.1 parameters (many of them!)  have been discussed in the eth2 perspective yet... 
Specially given that the spec explicitly asks for it:

> Because many parameters are inter-related and may be application-specific, reasonable defaults are not shown here

**0x1dea** 11:47
or if that is up to the clients to optimize... (might use some genetic algo/annealing/ML)


### 2020-08-06

**cortze** 20:43
Hi all, does someone tried to run the gossipsub-hardening tools provided by libp2p? 
https://github.com/libp2p/gossipsub-hardening/blob/master/README-shared-environment.md
I have few doubts regarding the installation of testground


### 2020-09-14

**arnetheduck** 10:17
confirmed a bug in Nimbus that would cause it to send messages with empty seqno/peerid (ie 0 bytes, as opposed to not sending the field at all) - not for messages that originated with nimbus but rather when retransmitting gossip from others whose peerid/seqno was not set

**arnetheduck** 10:18
we'll be doing a fix shortly


### 2021-07-01

**ghosts_in_the_code** 08:08
Will sharding incentivise centralisation p2p layer? i.e. all validators and all nodes connect with a "leader peer" who has good DOS protection, good latency etc. And eventually disconnect all other connections. This saves everyone's data serving costs by a lot.

**ghosts_in_the_code** 08:08
It might happen even before sharding due to MEV and spam ... but esp curious about once sharding happens

**ghosts_in_the_code** 08:09
so far ethereum is assuming cost of serving data to other nodes is zero, there's no compensation for it. will this assumption break when there's terabytes of data to serve?


### 2021-07-26

**robocopsgonemad3303** 20:47
is there a more authoritative or more detailed version of the devp2p spec than this?

**robocopsgonemad3303** 20:48
https://github.com/ethereum/devp2p/blob/master/discv4.md#ping-packet-0x01

**robocopsgonemad3303** 20:48
asking because we are getting reports of clients not sending complete PING messages, and I am implementing handling them.

**robocopsgonemad3303** 20:49
I've allowed for PING messages to omit the `from` endpoint, despite the spec not indicating they are optional

**robocopsgonemad3303** 20:50
now i'm about to add support for a from endpoint with no host address, but only the UDP port to use, and I'm wondering if it is wise to support that when the spec does not indicate that it should be allowed

**sky.cactus** 21:47
<@194432762315407360> would be the best person to ask, bet I think that page is the best.

**.fjl** 21:48
The 'from' endpoint is not always known to clients, so it's OK to not send it properly.

**.fjl** 21:48
This field is legacy and you can't really do anything with it

**.fjl** 21:49
When responding, you need to send back to the envelope address instead (the ip/port you got the UDP packet from)

**.fjl** 21:50
I'm happy to add this in the spec text. The spec that was linked is the canonical one.


### 2021-07-27

**robocopsgonemad3303** 14:18
That'd be great, thank you.

**robocopsgonemad3303** 14:39
The data type of the ENR sequence could be clarified. I believe it is a 64bit scalar, but I had to dig a bit to determine that.


### 2021-08-18

**djrtwo** 22:09
We're moving <#682024484689149955>  and <#595701087499976854> into the graveyard as part of a larger server cleanup. Please utilize <#646778960830660623> for these

