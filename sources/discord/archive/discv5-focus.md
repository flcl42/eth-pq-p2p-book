# #discv5-focus

Eth R&D Discord, category: Channel Graveyard. Source: github.com/ethereum/eth-rnd-archive.


### 2020-02-27

**protolambda** 10:28
<@&682029692844638228> Hey all, I opened this private channel to focus on discv5 progress with those most involved. Happy to add anyone who I may have missed, but want to keep it focused on just discv5.

- Teku has been integrating dv5 work (https://github.com/PegaSysEng/discovery) from Harmony and working on simulations (https://github.com/zilm13/discv5)
- Lodestar is looking into implementation in the near future.
- I've added experimental dv5 support to my networking tool (https://github.com/protolambda/rumor)
- Prysm has support for dv5 but not actively using it
- Nimbus has dv5, but can use testing (https://our.status.im/nimbus-status-update-february-so-far/)
- Lighthouse has dv5 in production

It would be great if we can coordinate better, which includes cross-client tests, and help the last few clients with implementation.

**nishant0** 10:50
great thanks for opening this up.

**nishant0** 10:52
On our end we are just working on internal infra to support discv5 , other than that and 
https://github.com/ethereum/eth2.0-specs/blob/dev/specs/phase0/p2p-interface.md#attestation-subnet-bitfield
we are compatible with the spec

**nishant0** 10:54
<@!203220829473996800> can you also add preston to this channel

**protolambda** 11:12
<@!399309815517544451>  Added. Good to hear <@!476250636548308992>

**prestonvanloon** 19:16
thanks for the invite


### 2020-02-28

**protolambda** 02:38
<@!340345049063882753> We recently opened this chat for discv5 questions, sharing progress in interop, and implementation issues. If you're working on discv5 interop, let us know what you need, and we'll try to help.

**ajsutton** 02:39
awesome, thanks for the invite.

**ajsutton** 03:10
So to give an update, the discv5 implementation from Harmony has been poked and prodded a bit to become https://github.com/PegaSysEng/discovery and there's a PR open to integrate that into Teku.  I've also spent some time today investigating the discv5 implementation from Tuweni and have done a quick and dirty integration of it into Teku.  Both are able to do a handshake with Lighthouse running locally properly.  I seem to have done something bad to my local Lighthouse nodes and they aren't connecting to each other anymore, so not sure if discovery is actually working with the integration.

**ajsutton** 03:11
I'm having some trouble getting rumor installed.  On both MacOS and the `golang` docker image `go get -u github.com/protolambda/rumor` fails with:

**ajsutton** 03:11
```rc/github.com/libp2p/go-libp2p-pubsub/gossipsub.go:437:11: log.EventBegin undefined (type *log.ZapEventLogger has no field or method EventBegin)
src/github.com/libp2p/go-libp2p-pubsub/pubsub.go:407:8: log.Warning undefined (type *log.ZapEventLogger has no field or method Warning)
src/github.com/libp2p/go-libp2p-pubsub/pubsub.go:412:8: log.Warning undefined (type *log.ZapEventLogger has no field or method Warning)
src/github.com/libp2p/go-libp2p-pubsub/pubsub.go:426:8: log.Warning undefined (type *log.ZapEventLogger has no field or method Warning)
src/github.com/libp2p/go-libp2p-pubsub/pubsub.go:432:8: log.Warning undefined (type *log.ZapEventLogger has no field or method Warning)
src/github.com/libp2p/go-libp2p-pubsub/pubsub.go:454:8: log.Warning undefined (type *log.ZapEventLogger has no field or method Warning)
src/github.com/libp2p/go-libp2p-pubsub/pubsub.go:454:8: too many errors```

**protolambda** 03:14
I'm using logrus, not zap. That's weird

**ajsutton** 03:15
Yeah, it looks like go-libp2p-pubsub is failing to install and it hasn't even gotten to rumor yet.

**protolambda** 03:17
It should just work, no zap required by rumor, and I doubt pubsub uses it. Try `go get -u ./...` (three dots for full package traversal)

**protolambda** 03:17
After git cloning it

**protolambda** 03:18
On mobile now, will try on laptop in a minute

**ajsutton** 03:20
`go get -u ./...` gave: ```# github.com/libp2p/go-libp2p-kad-dht
../pkg/mod/github.com/libp2p/go-libp2p-kad-dht@v0.5.0/dht.go:157:5: assignment mismatch: 1 variable but kbucket.NewRoutingTable returns 2 values
../pkg/mod/github.com/libp2p/go-libp2p-kad-dht@v0.5.0/dht.go:341:18: dht.routingTable.Update undefined (type *kbucket.RoutingTable has no field or method Update)
../pkg/mod/github.com/libp2p/go-libp2p-kad-dht@v0.5.0/notif.go:111:18: dht.routingTable.Remove undefined (type *kbucket.RoutingTable has no field or method Remove)
```

**protolambda** 03:21
Ok, looks like ipfs logger uses zap in the back

**ajsutton** 03:21
Sounds like I should probably go talk to them.

**protolambda** 03:22
Maybe try fresh without the u flag, think that forced an incompatible update

**ajsutton** 03:27
Trying that now.  Just grabbed the ENR for Lighthouse's testnet from the readme and gave it a try.  Discovering tons of peers which is awesome to see.

**ajsutton** 03:28
No luck with the go get though.  I'll go ask the go-libp2p crowd and see if they know something.

**protolambda** 03:32
Oh, also: git clone and local running might be required, as the rumor go module uses a replace directive to use the go-ethereum fork of <@!194432762315407360> (where the latest dv5 work is, the geth master branch is out of date)

**protolambda** 03:35
managed to reproduce with `-u`, works without. I'll see if I can pin some indirect dependency versions to fix that. Shouldn't happen with minor go-libp2p updates though.

**ajsutton** 03:43
https://github.com/golang/go/issues/34189 looks somewhat relevant.  Apparently the latest version of libp2p is reported wrong.

**protolambda** 03:43
Found the issue, adding `go.sum` so you always have the correct deps

**protolambda** 03:44
I generally like omitting it, to find this kind of stuff in experimental software. `go-libp2p-kbucket` was updated, and just broke in combination with master v0.5 kad-dht. Oh well.

**protolambda** 03:52
Fixed it, install instructions in readme

**ajsutton** 03:55
Yep, that's working now.  Thanks.

**protolambda** 03:57
well, have fun with the REPL, it has a lot of networking commands, so you're bound to break either the REPL or a client if you experiment enough

**protolambda** 04:04
On a slightly related note, <@!194432762315407360> let me know what the status is on the different geth discovery v5 branches. I would love to just use upstream master branch to pull in dv5.

**protolambda** 10:51
<@510413979080720385> <@453997683431178243> <@553610810652622860>

**zahary.** 10:57
I've played with Lighthouse's bootstrap nodes as well, but we have plenty of code changes since then. Will be happy to do another test soon

**zahary.** 10:59
We've migrated our entire bootstrap process to ENR records, so we are now publishing ENR URIs in the testnet metadata files:

https://github.com/eth2-clients/eth2-testnets/blob/master/nimbus/testnet1/bootstrap_nodes.txt

**.fjl** 11:31
Hey, sorry for not replying till now

**.fjl** 11:31
Happy you created this channel

**.fjl** 11:32
Go-ethereum discv5 branch is still fjl/discover-v5-rebase

**.fjl** 11:32
I'm working on getting it into master right now

**ralexstokes** 16:05
Jannik has been leading the charge but we do have a py impl of discv5 in Trinity


### 2020-03-09

**.fjl** 00:44
We just tested a bit and it looks like go-ethereum, lighthouse and trinity implement the same spec and can all talk to each other

**.fjl** 00:46
I tried using the nimbus testnet1 bootnode and it doesn't respond to the handshake correctly, the clients never progress beyond whoareyou in the handshake

**agemanning** 00:52
Wooh!

**protolambda** 01:13
*insert Corona virus joke about handshake problems


### 2020-03-10

**deme1744** 09:59
> I tried using the nimbus testnet1 bootnode and it doesn't respond to the handshake correctly, the clients never progress beyond whoareyou in the handshake
<@!194432762315407360> Yeah, haven't really tested this yet with other implementations, for sure there are  some things to be fixed. I'll look into it.


### 2020-03-12

**protolambda** 07:20
Note to everyone working and testing discv5: <@!194432762315407360> (Felix) has been working on fixes/improvements on the go implementation of discv5 recently. See `p2p-discover-v5-to-master` branch on his geth fork.


### 2020-05-13

**protolambda** 17:21
Does anyone know of 89 byte long UDP message spam, alike to discovery, possibly related to dothereum? My home address is getting spammed on port 9000 with large amounts of these UDP messages. TCP dump shows dothereum  domains for some of them.

**protolambda** 17:21
<@!194432762315407360> <@!498009160982724610> <@!510413979080720385>

**protolambda** 18:35
fyi; conversation is happening in the nimbus discord, libp2p channel. The dothereum is an older domain in use by Afri, and  Discv5 is spamming. Getting messages from 648 nodes, about 1 per 2-3 minutes from each of the nodes.

**protolambda** 18:35
Or it's Kad. Unsure

**.fjl** 19:06
Can you get a hex dump some of these messages?

**protolambda** 19:06
[attachment: weird_traffic.log]

**protolambda** 19:06
Here's the full log

**protolambda** 19:06
With hex data included

**protolambda** 19:07
It was making Nimbus crash when I ran it on that port 9000

**protolambda** 19:07
But running on a different port works, and walling off 9000 for now until the spam is over

**protolambda** 19:22
<@!194432762315407360> Can it be that it's spamming so much, since I've been running so many different clients, each with new network identity key material, on the same address? Thus increasing my load?

**protolambda** 19:23
And if so (assumption here), would it make sense to send only so many messages to each address destination at a time?

**.fjl** 19:53
Your theory sounds interesting

**.fjl** 19:53
The client should not crash though

**.fjl** 20:21
If people have implemented discv5 right, there shouldn't be a way you can draw so much traffic because your node identities from the past would just be kicked out of other nodes' tables soon after they disappear.

**.fjl** 20:27
The packets in the log do not look like discv5 to me because they all have random values at byte index 32. The current discv5 protocol has an RLP size there.


### 2020-05-14

**agemanning** 03:45
There was a bug in our discv5 impl that in a weird edge case could ping dead peers. I've corrected it now. Although I can't decode the dumps proto posted. I'll sort that out tho

**agemanning** 03:46
Thanks to Jonny for catching this


### 2020-05-19

**arnetheduck** 08:32
fwiw, crash is fixed, since - unrelated to discv5


### 2020-05-20

**.fjl** 16:16
Hey folks, I just finished writing up a proposal for a new discv5 packet format.

**.fjl** 16:16
https://github.com/ethereum/devp2p/issues/152

**.fjl** 16:19
This proposal is supposed to address the WHOAREYOU type confusion issue (https://github.com/ethereum/devp2p/issues/131)

**.fjl** 16:20
Please check it out!

**djrtwo** 16:24
Thanks <@!194432762315407360>!

**.fjl** 16:37
I'd be interested to hear what you guys think about the DPI resistance thing.

**.fjl** 16:38
Not sure if it's really worth the added complexity.

**djrtwo** 16:39
cc: <@!498009160982724610> <@!425907307621122049> <@!476250636548308992> <@!449019668296892420> <@!539495253418180618>

**arnetheduck** 17:18
I guess SSZ would not be for discussion, if the packet format is changing already?

**.fjl** 17:32
You can actually parse most of the packet with SSZ now :)

**.fjl** 17:32
I didn't want to change the message content, so that's still RLP.

**.fjl** 17:33
The part that isn't SSZ-compatible is the variable-size part of the handshake

**.fjl** 17:33
We can try to make that compatible if everyone wants it


### 2020-05-21

**agemanning** 00:09
Hey @fjl nice work! 
I'm on board with the packet modifications. It doesn't seem like a huge amount of implementation overhead. 
In regards to dpi resistance, my preference is to have it also. If we are going to change the packet format might as well add it in now. 
I like the idea that discv5 would then be harder till filter at scale. It costs us larger packet sizes and inevitable headaches in debugging, which I can live with if others can also. However was wondering about WHOAREYOU packets. Sender's won't know the dest IDs so can't encrypt. How are these handled to avoid dpi?

**arnetheduck** 06:59
I'm curious - since ssl is becoming the norm, companies that offer DPI will more likely be including session/stateful approaches, for example to do SSL MITM-style decoding where the firewall has a legit certificate but obviously not belonging to the original website (which the avg user might not notice) - in the proposal, what could a stateful adversary like this do? would we notice a mitm-style forwarder?

**arnetheduck** 07:09
also, I'm looking at the quic packet format which has, to a certain extent, a similar structure - if we could coerce the discv5 packets to also validate as quic packets, what would that look like?

**.fjl** 09:17
<@449019668296892420> since all communication is authenticated, MITM should not work.

**.fjl** 09:17
I'll check out the QUIC format

**.fjl** 09:26
Ugh, QUIC is a pretty complicated format actually. They do have nice notation in the spec though

**.fjl** 09:27
[attachment: Screenshot_20200521-112658.png]

**.fjl** 09:30
<@498009160982724610> > However was wondering about WHOAREYOU packets. Sender's won't know the dest IDs so can't encrypt. How are these handled to avoid dpi?

**.fjl** 09:30
Maybe you misread it, but the sender will always know the destination ID for any packet.

**.fjl** 09:32
When a node receives a message packet, the header contains the source ID. This means it can reply with WHOAREYOU with that ID.

**.fjl** 09:33
Oh, hehe, turns out they actually invented this notation just for QUIC


### 2020-05-22

**agemanning** 01:20
Ah yep, definately mis-read this. thanks

**dmitriishmatko** 09:14
<@!194432762315407360> great you have added DPI resistance, it's definitely an improvement!

**nishant0** 11:14
Just read through the issue and it looks great ! <@!194432762315407360> 
Had a question on the DPI resistance, how much overhead due envision there to be in decrypting
the masked header for each packet ? If the overhead isn't too bad, I think it is an acceptable tradeoff
if we do get DPI resistance in return.

**.fjl** 11:14
I still need to measure it

**.fjl** 11:15
I have an implementation of the proposal 1 format in Go and it works

**.fjl** 11:15
Didn't implement proposal 2 yet because I was so unsure if it's even a good idea

**.fjl** 11:16
I'll implement it over the weekend and post some benchmark numbers

**.fjl** 11:16
Let's aim for a final decision on Monday

**.fjl** 11:16
If anyone objects to anything in the proposal, please let me know. This is the time to speak up and change things.

**.fjl** 11:18
Once we're all happy with the format, I'll go ahead and create the spec update PR. Some other minor changes are planned, but they're all tiny compared to the packet format change

**nishant0** 11:20
sounds good, looking forward to the benchmarks for this


### 2020-05-25

**arnetheduck** 13:50
so we've gone over this interally at status and would be interested in exploring the quic angle for a few more days

**arnetheduck** 13:51
it's a good idea in general I think, but perhaps there's      some low-hanging fruit here to sharpen it further

**.fjl** 19:27
Sounds good to me

**.fjl** 19:28
'the QUIC angle' being to use the QUIC format and fitting discovery packet information in there somehow?

**.fjl** 19:28
Sorry, I didn't find the time to write those benchmarks yet. Will have them tomorrow


### 2020-05-26

**arnetheduck** 06:12
yes - we've had significant issues with traffic blockers in the past in the networks we hope to run these things on - our past idea has been to run special bridges that offer a variety of connectivities to the same information, but if there's an opportunity to bake this into the core protocol, it's better

**agemanning** 11:26
hey all, was playing around in an eth2 DHT.. and someone's implementation is sending a NODES response which has 15 associated responses. i.e the total = 15. The maximum number of nodes that should be sent back is 16 and you should be able to do this with 5 or less NODES packets. Just FYI

**.fjl** 11:52
we are actually starting to work on an official test suite now, to detect those kinds of implementation issues earlier

**.fjl** 22:57
benchmark results for the new format proposal are in: https://github.com/ethereum/devp2p/issues/152#issuecomment-634322526

**.fjl** 22:57
looks like the additional AES doesn't make a difference


### 2020-05-28

**.fjl** 13:03
<@!449019668296892420> any news about your QUIC idea?

**djrtwo** 14:55
So who's going to walk through the discv5 protocol to ensure that a multiaddr is sufficient to enter into the protocol with another node?

**agemanning** 14:59
So I think in part the difficulty comes in the following scenario. Consider Node A has an unsigned ENR or multiaddr of node B and tries to connect. 
A -> Random -> B
B -> WhoAreYou -> A
A -> AuthMessage + LocalENR -> B (B has A's ENR, A still only has multi addr and session is established) 
A -> Packets -> B
A still doesn't have an ENR and shouldn't add B to routing table. If ENR seq start at 0. During a PING A needs to say which seq no it has for B, but it has none. If it says 0, B may not reply right. It could guess a number. 
We then have sessions established some of which potentially we dont know ENR's of peers.

**dryajov** 15:03
shouldn't B's ENR be made mandatory then? A -> Packets -> B, (B -> ENR -> A, [B -> Packets -> A]*), else disconnect

**agemanning** 15:05
If A is required to have an ENR to connect to B then we dont (if we want to connect via multiaddr, we would need some way to retrieve the ENR  as you suggest)

**nishant0** 15:13
The wire protocol doesn't forbid using a mulitaddr/enode, although I tried something similar previously but it didnt work. Like you guys have mentioned though it would be odd to have only 2 peers perform a succesful handshake but only 1 peer has the other's ENR

**.fjl** 15:26
I understand the issue now

**.fjl** 15:26
ENR seq 0 is special

**.fjl** 15:27
If you want a node's ENR, just send FINDNODE(0)

**.fjl** 15:28
This is something you can add in your implementation to resolve this issue: if your local reference to the node is an 'unsigned' ENR you created from the multiaddr, just request the remote ENR after handshake and you'll have the real one.

**.fjl** 15:30
In WHOAREYOU, sequence number zero means the same as 'I don't have your ENR'

**agemanning** 15:32
Sure. This seems do-able. In the rust impl sending messages and establishing sessions require the node's ENR. In principle this could be relaxed to ip/port/key. Does go currently require ENR's to send messages?

**.fjl** 15:33
Kind of. The Go abstraction for ENR goes like this:

**.fjl** 15:33
We have a package p2p/enr for the ENR format

**.fjl** 15:34
We have another package, p2p/enode, which has a representation of a 'validated' ENR, enode.Node

**.fjl** 15:35
But we also have other ways of creating enode.Node, i.e. from public key + IP + ports

**.fjl** 15:36
Most code that works with nodes doesn't really care if it came from a signed ENR or not, but the code that does can find out by checking for it.

**.fjl** 15:37
For example, I can insert unsigned nodes into the Kademlia table, I just need to take care to filter them out when responding to discv5 FINDNODE

**agemanning** 15:38
Oh right. What would be the point of an unsigned node in the table?

**.fjl** 15:38
It can happen if you insert it locally, because it was passed on the command line

**agemanning** 15:39
I've built it so the rust type system wont allow it. And there's no such thing as an Unsigned ENR.. only invalid binary junk :p

**agemanning** 15:39
yeah, we reject it straight up

**.fjl** 15:39
Like in the case we discussed, I mean. I'm pretty sure there is no issue with it in go

**agemanning** 15:39
Ok cool. Well. I can at least see a solution here, just takes a bit more engineering

**.fjl** 15:40
Ultimately it depends on what you want for users

**.fjl** 15:40
Afri didn't like working with ENRs because they are super opaque

**agemanning** 15:41
Yeah, I like ENR's but I can see the frustration they can cause

**.fjl** 15:42
I originally considered defining a readable text encoding for ENR, but didn't do it because you can't modify them and still keep them valid, and also because most K/V pairs will just be binary data.

**.fjl** 15:42
That's why I went with the lazy base64 option

**agemanning** 15:43
Yeah. Fair call.

**agemanning** 15:43
I half-implemented ed25519. Its good to hear its on the radar. It would be nice for us if the NodeId matched the PeerId.. i.e we use a multihash. I think we actually just use the pubkey (there's no hashing).

**.fjl** 15:44
Yeah, I'll look into it.

**.fjl** 15:45
I was thinking we could just go with sha256 of the key

**agemanning** 15:45
I think it won't matter. Because we can convert a PeerId to the public key and hence a NodeId whatever the function.

**.fjl** 15:46
The hash needs to be in there because ID distribution must be uniform, and public keys usually don't have uniform random distribution

**agemanning** 15:46
oh yeah, good point

**.fjl** 15:47
But maybe ed25519 keys are, ol' Bernstein might've thought of that

**.fjl** 15:47
Will check next week

**agemanning** 15:48
ahaha 🤞

**agemanning** 15:48
I'm off. Cheers <@!194432762315407360>

**.fjl** 15:50
Have fun :)

**.fjl** 16:31
> Curve25519 is constructed such that it avoids many potential implementation pitfalls.[6] By design, it is immune to timing attacks and it accepts any 32-byte string as a valid public key

**.fjl** 16:31
Looks they did think of that actually


### 2020-05-29

**agemanning** 16:29
<@194432762315407360> in the process of building this, I rediscovered why we needed ENRs for dialing. In the same scenario, A connecting to B with a multiaddr, 
B sends back a WHOAREYOU and A now needs to generate session keys. A therefore needs Bs public key and identity scheme to perform DH.

Multiaddr by default don't have these fields as they're designed for protocols. Got any ideas here?

**.fjl** 16:44
Hmm, OK

**.fjl** 16:44
I didn't think about this

**.fjl** 16:45
I guess it would still work as long as there is only one public key in the multiaddr

**.fjl** 16:47
The idea is that the handshake always uses whatever key is the 'primary' identity public key. That would also be the key you put into the multiaddr.

**.fjl** 16:48
If a node has multiple public keys, there will still be only one 'primary' one because it needs to pick an identity scheme.

**.fjl** 16:48
Does the multiaddr include the Peer ID as well?

**.fjl** 16:49
I don't know much about libp2p's peer identity model. But they wouldn't allow multiple IDs for one node, right?

**dryajov** 16:52
so it depends, if the key is less than 42 bits, then the peerid itself can be encoded as the key in `/p2p/QmXXX`, if anything larger is used, then the digest is the id

**agemanning** 16:52
For rust these are default variants in a multiaddr https://docs.rs/multiaddr/0.3.1/multiaddr/enum.AddrComponent.html

Rust-libp2p doesn't require the peer_id to dial, but other impls do. 

It just so happens that both ed25519 and secp256k1 keys get inlined so for these keys we can infact get the public key with a bit of work

**.fjl** 16:54
OK

**agemanning** 16:54
So I guess implementations could have this as an optional feature for these keys

**.fjl** 16:56
We need the identity public key before connecting. We've always had that. It's a very very important part of all the protocols in eth so far. We wouldn't be able to make the handshake so quick if we didn't have that.

**.fjl** 16:56
Really hope we never have to give that up.

**dryajov** 16:56
> Rust-libp2p doesn't require the peer_id to dial, but other impls do. 
btw we don't, the keys are also exchanged during identify, so dialing without an id should be totally valid

**dryajov** 16:57
err, we nim-libp2p

**agemanning** 16:58
Yeah, so ok, it is possible to still dial discv5 using a multiaddr if the keys get inlined. Works for me, I continue about my business. Thanks guys :)

**dryajov** 16:59
ok, have fun

**dryajov** 17:07
> We need the identity public key before connecting. We've always had that. It's a very very important part of all the protocols in eth so far. We wouldn't be able to make the handshake so quick if we didn't have that.
<@!194432762315407360> btw, like <@!498009160982724610> said, it should be possibly to inline the keys in the multiaddr string, I don't remember if there is a size limit on the peerid itself (my digging suggest there is one, but not 100% sure), but we can always extend multiaddrs to include additional keys/fields if required. Afaik, the concern with long peerid string was possible limits when encoding as url's, but we don't have that limitation.

**.fjl** 17:10
OK

**.fjl** 17:10
Happy to hear that

**pipermerriam** 17:45
<@194432762315407360> i did an experiment recently, extending the discovery v5 protocol to include DHT style key/value storage and retrieval with the expressed goal of storing & retrieving historical chain data (headers /blocks /transactions /receipts). It seemed promising. Curious if you have any strong feelings or thoughts  on the idea.

**.fjl** 19:40
I don't have anything against re-using the protocol for this kind of thing, but we can't  really go ahead and require everyone to participate in a multi-purpose data DHT.

**.fjl** 19:41
The idea behind discovery as a DHT is pretty simple: you run this low-resource thing in the background, find your peers, and in return, you participate in this large network helping everyone else find theirs

**.fjl** 19:42
Discovery is a pretty universal need that all kinds of peer-to-peer systems have, so in theory the network can grow very large and work for all kinds of p2p systems.

**.fjl** 19:43
That's my view at least

**.fjl** 19:43
But what you can always do is re-use the protocol and build specific sub-networks with more message types for specialized things

**.fjl** 19:44
In the stable spec release, due next week, I  will add the TALKREQ/TALKRESP messages.

**.fjl** 19:44
The idea behind those is allowing you to install basic message handlers behind a protocol name, in discovery

**.fjl** 19:45
The request is `TALKREQ [ req-id, protocol, data ]`

**.fjl** 19:46
You could use this mechanism for your data DHT experiment

**.fjl** 19:48
e.g. you could add a handler for your "chaindata" protocol (or whatever you want to call it) and serve the requests this way. If you announce the capability to serve data this way in ENR, it should be pretty easy to build an extra routing table for your data DHT.

**.fjl** 19:48
Does that sound like a good starting point?

**.fjl** 19:52
The TALKREQ thing is a very flexible extension point, I think. The intended use for this is 'agreeing to talk', which is why it's called TALKREQ. But since it's a totally free-form extension point, it could also be used for experiments.

**pipermerriam** 21:01
Yes, this sounds like a more ideal approach than a second network.


### 2020-05-30

**dmitriishmatko** 08:08
<@!364458974906548225> could you share your fork? I'm researching this area too

**pipermerriam** 14:33
<@!425907307621122049> https://github.com/ethereum/alexandria and my write-up: https://ethresear.ch/t/explorations-into-using-dht-skipgraph-for-chain-and-state-data-retrieval/7337

You should ignore the changes to the the actual protocol that I made (no ENR records, probably slightly different handshake protocol).  Those are just me getting a simple working protocol so my nodes could talk to each other.

The important parts would be the messages supporting advertising what content you have, figuring out who has the content you want, and retrieving the content from specific nodes.

The experimental parts are the SkipGraph which allows for *efficient* range queries across the keyspace which when combined with the semantics of how you key content can allow for efficient retrieval of thing likes "all the transactions for a given block", or "all headers in the number range 100-200".

I'm reasonably confident that the network would allow/facilitate the following even without the skip graph stuff:

- distributed storage of the header chain, block bodies, block receipts. Retrieval should be performant enough for full node syncing.
- retrieval (and local verification) of the index data like mapping from `BLOCK_NUMBER -> BLOCK_HASH` and `TXN_HASH -> BLOCK_HASH`  which enable serving the JSON-RPC APIs like `eth_getTransactionByHash` without needing to maintain the full indexes locally.

Worth noting that there is no compulsury storage in my model so it's *opt-in* for nodes to choose what content they wish to make available.


### 2020-05-31

**.fjl** 14:06
Very nice idea to use skipgraph

**.fjl** 14:07
We should investigate it as an alternative for the topic queue stuff as well

**pipermerriam** 15:24
Very cool distributed data  structure indeed. Elegant in simplicity.


### 2020-06-01

**dmitriishmatko** 08:50
<@!364458974906548225> very interesting, will check today

**arnetheduck** 12:27
<@194432762315407360> we started digging around but do not let it hold you up - there's an easy way to make the encrypted packets quic-lookalike by giving the packet an appropriate header which would reduce the IV to 12 bytes (using a short packet header with  0x1d packet type)

**arnetheduck** 12:28
there also exists an option to go for the long header and make every packet look like a handshake - this can have an interesting effect on anyone trying to sniff packets: it would look to the sniffer as if a new connection attempt is being made every time, which probably would ruin the connection table of any such tool, potentially breaking the naive ones


### 2020-06-02

**dmitriishmatko** 08:05
<@!364458974906548225> Great work! I have several questions regarding your write-up:
1. did I understand correctly that in skipgraph all intermediate nodes in search act as relays?
2. Did you tried range queries, how it handles it? How could it work together with hashing of the keys?
3.  Skipgraph paper points on several not solved issues, especially size of handled links by each node. As skipgraph is set of several skiplist, there are some duplication. Given eth1 numbers like 100m accounts, 10m blocks etc, how much data is expected to be stored for these links?

**.fjl** 18:11
<@!449019668296892420> oh, so what we would do is just add some extra data in front of the 'proposal 2' encrypted header?

**arnetheduck** 19:16
yeah, so for proposal 2 we would add a header and shorten the IV - that would let it match naive quic filters but not stateful ones - we'd lose a bit of IV which generally I think is not a big loss

**arnetheduck** 19:17
but the cooler part is really going for the long header and either making every single packet look like a handshake (ie a quic connection attempt) or really use the quic connection handshake to pass the right discv5 params

**arnetheduck** 19:19
I'm just a little bit.. uncertain about that - stuffing connection  tables with quic handshake lookalikes, on balance, might turn out to be a bad idea because you might have equipment that reacts to failed handshakes and shuts it down, creating the opposite effect - it's a bit of a balance


### 2020-06-03

**.fjl** 14:37
I wouldn't do that

**.fjl** 14:37
I mean, let's not try to be extra confusing by making every packet a handshake attempt.

**.fjl** 14:39
So, if you say that we can just replace part of the 'proposal 2' IV with fixed bytes, I'm very happy about that.

**.fjl** 14:39
Because that would mean we don't even need to include it in the spec.

**.fjl** 14:40
Since the first 16 bytes of the proposal 2 format are just random data, it's OK if your client chooses to make them look like a QUIC header 🙂


### 2020-06-05

**dmitriishmatko** 11:55
<@!194432762315407360> btw, why do we need to increase packet size on 16 bytes for iv as a main purpose is blinding? We could use constant iv or 4 bytes iv (in packet) + 00x12 (in function input)

**.fjl** 11:58
If the IV for AES-CTR is re-used for multiple plaintexts on the same key, it becomes trivial to extract the key.

**.fjl** 11:59
I guess we could do it, since the key is not important at all (it's just the node id)

**.fjl** 11:59
but didn't feel like the proper way of doing things

**dmitriishmatko** 12:00
ah, yeah, ok, const could be inspected and be in the firmware of router
but 4 bytes + const looks good

**dmitriishmatko** 12:00
looks a bit strange, agree, but we could save world with those 12 bytes x billions of packets 😆

**.fjl** 12:01
yeah, I understand what you mean

**.fjl** 12:01
sometimes best not to worry about this. we could save the world in the same way by not creating this protocol at all.

**dmitriishmatko** 12:01
🤣


### 2020-06-15

**djrtwo** 19:29
what's the status of enabling multi-addrs for discv5 connections? 
I know <@!498009160982724610> was able to do it in rust. Is there support in other languages yet?

**prestonvanloon** 19:30
representing ENRs as multiaddrs?

**djrtwo** 20:15
being able to make initial connection to node's discv5 via providing a (human readable) multi-addr. Given the pubkey embedded in the multi-addr it is feasible with the discv5 protocol and makes for easier manual management of bootnodes and other things

**djrtwo** 20:16
we discussed this at length in a previous eth2 call and they just implemented it in rust
curious if this is on anyone elses radar

**prestonvanloon** 21:44
oh, i am pretty sure we have this as well


### 2020-06-16

**agemanning** 00:33
It's slightly non trivial. You have to extract the public key from the multiaddr and then try and establish a discv5 handshake with that public key, once a session is established, you then need to request the Enr of peer to use it in your local routing table

**nishant0** 00:44
in theory it should work, but I haven't tested it out yet. Will take a look today or by this week end at the most. Like Age mentioned there are a few edge cases to this to get it to work

**.paulharris** 03:06
the `/v1/network/identity` rest endpoint in teku constructs a multiaddr type format for discovery based on a discussion between <@!476250636548308992>  and <@!340345049063882753> in the apis channel but it wont be actually used anywhere currently

**agemanning** 03:08
Oh yeah. I've assumed we'd use the multiaddr format with the addition of the UDP protocol. I.e /ip4/127.0.0.1/tcp/9000/udp/9000/p2p/...

**.paulharris** 03:09
i could easily get a sample of what i generated if thats helpful

**ajsutton** 03:10
I think the bigger issue for Teku is adding the support for going the other way - from MultiAddr to ENR and making our discovery layer happy with that.  It's doable but will take some time.

**agemanning** 03:11
Yeah. I had to re-write our discv5 to support it. I was motived to do so because I could improve efficieny in the implementation and were having issues with its performance to begin with. So i added this multiaddr support whilst I was there

**.paulharris** 03:16
we've got a `/tcp/9000/p2p/` in the p2p_addresses, and a `/udp/9000/p2p/` in the discovery_addresses, so there's not really anything so far we write that has `/tcp/9000/udp/9000/p2p` or similar

**nishant0** 03:16
maybe we should just combine them ?

**.paulharris** 03:16
the p2p and discovery arrays?

**nishant0** 03:17
yeap

**nishant0** 03:17
is there any reason they are different now ?

**nishant0** 03:17
if we assume all protocols can be represented by a single multiaddress

**.paulharris** 03:18
so if it doesn't support discovery, just drop the udp... that might work i guess, depends if it makes other things harder...

**agemanning** 03:20
Yeah, so I've been trying my best to disallow any kind of `/tcp/X/p2p/X` addresses being used in lighthouse as users tend to try and connect with these multiaddrs. This often runs into confusion because the peers can only connect via libp2p and not discovery and wont find any new peers. So I've always forced people to use ENR's which have both TCP and UDP ports optionally specified. If we are removing ENR's in favour of multiaddrs, my plan is to require the UDP protocol if you are using a multiaddr to specify a bootnode.

**agemanning** 03:21
I think I'll allow just TCP multiaddrs but will display a big warning saying that the peers may connect but will not support disocvery, and that UDP should be added

**nishant0** 03:21
if the multiaddress doesn't have `udp` its safe to assume it doesn't support discovery. With everything being multiaddresses now instead of multiaddress or enr,  it may not be needed to separate the p2p/discovery arrays

**agemanning** 03:22
I agree.. but then clients should output "listening on: multiaddr" where multiaddr contains the UDP

**agemanning** 03:22
most clients should support discovery

**nishant0** 03:22
agreed, that makes sense

**agemanning** 03:22
so that users don't accidently grab just a tcp multiaddr

**nishant0** 03:22
no reason to not support udp now in the multiaddress

**agemanning** 03:23
I've seen some code, where the p2p is expected to be the last field. I guess we don't want to force the ordering of tcp/udp... I might use udp first just because 🙂

**agemanning** 03:23
but not require it

**.paulharris** 03:57
i have to confess i hadn't read any spec and just assumed that `/p2p/key` was the end

**deme1744** 08:15
> we discussed this at length in a previous eth2 call and they just implemented it in rust
> curious if this is on anyone elses radar
<@!291925846556540928> For Nimbus this is tracked as an issue here: https://github.com/status-im/nim-eth/issues/250 . It is not really high on the priority as I see it rather as a nice-to-have as from my understanding  the feature is required mostly for making manual connections to bootstrap nodes  more convenient while testing and such. Not as a consistent way of providing bootstrap node addresses (e.g. in the provided bootstrap files). For those, the ENR format would still be used right? Or are my assumptions wrong?

**nishant0** 08:18
From my understanding the plan is to provide bootstrap node addresses through their multiaddress not enr

**agemanning** 09:40
We plan to continue to support both. So will be indifferent to how people want to provide bootnodes.

**djrtwo** 12:22
<@!510413979080720385> It is to allow a more human readable way to manually connect to nodes. You are correct that it is not critical and that ENR works but is a headache once a human has to come in


### 2020-06-18

**donschoe** 13:12
> 1. Use another format that has the public key info, e.g. Enode, or a multiaddr with extra public key field. No proper ENR can be build from this though.

This is the part I do _not_ understand. If I connect to a node using IP, Port, and PubKey, then I can do a handshake. Can I?

In a subsequent step I could inform that node that I want to have a signed ENR. I can easily verify the ENR signature against the known public key. Can I?

**donschoe** 13:13
> 2. Use a multiaddr with all ENR fields (incl. signature) so the ENR can be fully rebuild.

Please not. 😄

**donschoe** 13:14
> 3. Just use ENR.

IMHO ENR is nothing that should be communicated externally. From the way it's desinged it should be used internally only for discovery.

For everything else, bootnodes, manually connections, first handshakes, we should try to have some straightforward way to do this hasslefree, e.g., enode or multiaddress with pubkey.

**donschoe** 13:18
> It is not really high on the priority as I see it rather as a nice-to-have as from my understanding  the feature is required mostly for making manual connections to bootstrap nodes  more convenient while testing and such. 

I'm mildly opossing this. Experience has shown that nice-to-have will usually not make it in the long run. Just have a look at the ETH1 address format that was only implemented in one client and eventually we still use the raw unchecked addresses in 2020.

I'd encourage to every team to not wave this away. Maybe I'm biased because _making manual connections_ is what I do for a living.


### 2020-07-29

**pipermerriam** 21:12
I'm working on our python implementation.  I'm curious if anyone is currently running public bootnodes for any current or in-progress versions of the protocol.

**djrtwo** 21:14
This is the enr of a lighthouse bootnode for one of the attack nets

`enr:-LK4QHAlBrRpcx9d6JTRA5kVnTNSPwVs-v_QIwBE8wfZxIqPWqqMDGGKpZDXI2lhbbnO66cmGK3eEzot3D_P_MGbcUAhh2F0dG5ldHOIgRebSXZucWmEZXRoMpCA4XabAAAAAP__________gmlkgnY0gmlwhBLDX_-Jc2VjcDI1NmsxoQOnyC60XGPSxv86ncxxezh0khFdgu7E3Cqr4imui_h_6oN0Y3CCIyiDdWRwgiMo`

**djrtwo** 21:16
And some bootnodes for the upcoming medalla testnet

https://github.com/goerli/medalla/blob/master/medalla/bootnodes.txt

**pipermerriam** 23:06
I have a potentially controversial question:  Has there been any discussion of removing RLP from the discovery v5 protocol?  Either for a custom serialization or SSZ or something else?

**pipermerriam** 23:06
<@!194432762315407360> ^


### 2020-07-30

**.fjl** 08:38
yeah, we discussed it

**.fjl** 11:17
I decided that it's fine to stick with RLP because it's very widely available and not the worst format in the world.

**.fjl** 11:17
SSZ is great, and I'm happy eth2 went through the trouble of inventing it.


### 2020-07-31

**pipermerriam** 23:45
I can live with that


### 2020-08-12

**pipermerriam** 22:32
Anyone else have a functional version of the v5.1 spec.  I've got the wire protocol implemented now and will be working over the next week to build up the application infrastructure to run an actual node.

**pipermerriam** 22:32
would love to try and interop with someone if so.


### 2020-08-13

**djrtwo** 04:34
cc <@498009160982724610> <@476250636548308992>

**agemanning** 07:40
Not yet sorry. 
It is in our to-do list however. I wonder if we want 5.1 for eth2 mainnet?

**nishant0** 09:14
I havent really looked into it yet on my end,

**djrtwo** 16:05
is it incompatible with 5.0?

**pipermerriam** 16:06
no, the wire protocol changed, but the overal application logic stays largely the same.  It's not a massive update and it isn't a small update.

**pipermerriam** 16:06
But the protocol is extensible which is really powerful and I think it would be worth it because it opens up options for all kinds of other utilities to be built on top of it.

**pipermerriam** 16:08
https://github.com/ethereum/devp2p/issues/152 has more information on details

**pipermerriam** 16:09
the spec in that document isn't 100% accurate, but the concept holds.  And the wire protocol still has the same behavior as v5, just changes to the 3 different message formats.

**djrtwo** 16:09
at this point, we'd need to consider an upgrade path (e.g. 5.1 falling back to 5.0 if the peer doesn't speak 5.1), right?

**djrtwo** 16:09
at least if we rolled it out on, say, medalla

**pipermerriam** 16:11
one nice bonus in v5.1 is that it allows sharing the port with other protocols running on the same port (differentiation happening at the datagram level)


### 2020-08-14

**arnetheduck** 20:03
can run both 5.0 and 5.1 on the same port?

**pipermerriam** 20:04
In theory yes, but your `5.0` application will need to be robust enough to handle all the datagrams it will receive for the 5.1 protocol which I believe can be done reliably but I haven't gotten to a point where I'm trying that out yet.

**pipermerriam** 20:06
the v5.1 wire format was designed to make the datagram packets resistance to DPI so that they can't easily be filtered out by over-zealous network admins.  The implication here is that v5 packets can be inspected and identified at the networking level


### 2020-08-16

**.fjl** 17:25
Hey guys, just got back from vacation

**.fjl** 17:25
I wouldn't recommend rolling out the 5.1 upgrade in parallel with 5.0

**.fjl** 17:26
We should consider that only if medalla is truly the last testnet before mainnet launches

**.fjl** 17:26
The 5.1 changes are not that big, but they are incompatible

**justindrake** 17:29
> We should consider that only if medalla is truly the last testnet before mainnet launches

Having at least one other testnet in parallel to retest genesis and strive for better client diversity has been discussed. (As a side note, Medalla is currently under a lot strain.)

**.fjl** 17:32
I feel slightly bad for delaying the 5.1 spec so much because we're now at the point where mainnet is very much imminent and we won't have 2 months of cross client testnet run with the final packet encoding

**djrtwo** 17:33
how many days would you estimate it take to upgrade a discv5 lib to 5.1?

**.fjl** 17:33
That said, the protocol semantics are pretty well tested at this point and 5.1 is just a format change

**.fjl** 17:33
It took me about two days to implement in go

**justindrake** 17:33
> mainnet is very much imminent and we won't have 2 months of cross client testnet run with the final packet encoding

This is just my gut feel, but there's probably significantly more than 2 months from today before mainnet.

**.fjl** 17:33
Piper can say how long it took him

**.fjl** 17:34
Oh, cool, I was under the impression that it would launch earlier than that

**.fjl** 17:34
This is good news for me then!

**.fjl** 17:35
Piper has already made test vectors for 5.1, I'll get those integrated ASAP

**justindrake** 17:36
> This is good news for me then!

Yay 🙂 In terms of community expectations the hard deadline is December 31, 2020. We may have to make the most of every day.

**.fjl** 17:36
OK, nice. Again, sorry for the huge delay on the 5.1 spec, but y'all know what's up in the world right now and I just couldn't get it done quicker.

**djrtwo** 17:39
[probably not the best place to discuss dates.]

depending on how medalla falls in the next few days, we may or may not do another large public testnet

As for other items. There are a number of parallel nets to be built and tested for stress testing, practicing genesis, etc <-- on all of those we could test 5.1

And for mainnet, there will be a "genesis delay" of somewhere between 4 and 7 days. If any issues in discovery happened on the early end of that, we could go in and debug before the date.
Probably not optimal to have mainnet not have the same discovery version as a "final" testnet, but I also don't particularly want to do an in flight discovery upgrade if we can avoid it

**.fjl** 17:39
Understood. In other news: the topic index simulation project is going very well. We now have an implementation of most of the protocol in PeerSim, a discrete event simulator written in Java.

**.fjl** 17:41
The existing impl. could not be reused because these kinds of simulators want you to use their API for scheduling events such as message sends and timers.

**.fjl** 17:42
Our baseline result by now is that the DHT is indeed converging, but we had already kind of confirmed that with the eth2 testnets I guess.

**.fjl** 17:45
The team is currently implementing a couple different algorithms for the topic index and then we'll be able to run those and get network-wide event traces from the simulation.

**djrtwo** 17:46
>  DHT is indeed converging
can you define converging here?

**.fjl** 17:46
Someone in the team is also working on a loader for the DHT crawler JSON dump format that we produce using go-ethereum.

**.fjl** 17:47
By converging, I mean that the nodes form a healthy network without islands using the basic, Kademlia-like DHT protocol that we have.

**djrtwo** 17:47
got it

**djrtwo** 17:48
> a couple different algorithms 
are these different from that previously specified?

**.fjl** 17:48
The algo in the spec doesn't really work, which is why we're not using it (in eth2). They had a couple ideas for improving it, they're in the spec issue tracker.

**.fjl** 17:49
We're looking to implement those ideas, basically

**.fjl** 17:51
I'm excited about it, not just for eth2, but also because figuring out decentralized service discovery would be a genuine improvement for 'future internet' purposes.


### 2020-08-17

**pipermerriam** 00:44
Implementing v5.1 took me less than a week.

**djrtwo** 00:44
from scratch or as a mod to 5.0?

**pipermerriam** 00:44
From scratch

**djrtwo** 00:44
thanks

**pipermerriam** 00:45
And that was without a complete spec or any test vectors.


### 2020-08-28

**pipermerriam** 01:03
Alright, I should have bootnodes for people to experiment with early next week.  My v5.1 implementation is now runable from the command line and should be a minimally viable client for the network (in the branch I'm currently working on).

**pipermerriam** 14:00
<@!194432762315407360> where can I read up on the latest for topic discovery?

**.fjl** 14:01
the latest status of the research is still in https://github.com/ethereum/devp2p/issues/136

**.fjl** 14:11
I'm working with the people who commented last there to try out their solution idea (the distance-based topic distribution)

**.fjl** 14:11
we're going to have the next call soon, I can invite you if you want

**.fjl** 14:12
I've also been investigating this paper: https://ieeexplore.ieee.org/document/8647195

**.fjl** 14:13
It's not freely available unfortunately, you will have to acquire it from sci hub or something

**.fjl** 14:14
The paper is very nice, but I'm not sure if the idea there would work for us because it's based on Chord DHT and doesn't seem to be concerned with security at all

**.fjl** 14:16
The main idea in there (for me) was the concept of a KOPSON (key-order preserving structured overlay network)

**.fjl** 14:16
that is one fancy term

**.fjl** 14:17
they use this KOPSON construction to create an overlay network where all nodes are organized in 'key order', the key being the provided service

**.fjl** 14:18
the KOPSON allows for 'range queries', so you can just find the first node providing the thing you want and then walk from there

**.fjl** 14:19
what I'm unclear about is how they would be able to handle any attacks where someone just places a bunch of malicious nodes in the DHT

**.fjl** 14:34
would definitely recommend looking into the paper though, if only for the citations

**.fjl** 14:34
the authors even say they're the first to investigate DHTs for service discovery, and I can confirm that because I've been searching for papers around this topic for years and could never find anything

**pipermerriam** 14:38
K, I've got some reading to do before I think I can effectively ask questions.

**pipermerriam** 17:07
I don't expect it to be stable at this stage, but I've got a bootnode running the discovery v5.1 protocol here:

```
enr:-IS4QAHCaxRnea2ypKUsy-Ldotp6pYtpqUfq0DfGBEeBhuiKDZg2lm12Bjt6KPUAccmPyFA5zkpT-ciVjt6zcxjue8cDgmlkgnY0gmlwhK3mkMaJc2VjcDI1NmsxoQJTqyNYyHmn7ibmkepLZVEuznjQeTGyAyH-xQLyL-6dZ4N1ZHCCdl8
```


### 2020-09-11

**pipermerriam** 14:14
<@!194432762315407360> are there any pending changes to the v5.1 spec that aren't represented in the PR right now?  I'm about to update my wire protocol and I want to be sure I'm looking at a the right information.

**.fjl** 15:23
No, I think it's OK for now

**.fjl** 15:24
I'm still thinking about some things, but nothing major


### 2020-09-14

**djrtwo** 22:58
What's the status on the 5.1 PR? Any expected changes? Expected time frame on merge?

We decided to bump to eth2 to 5.1 asap but want to make sure we have a stable target

**djrtwo** 22:58
cc: <@!194432762315407360>

**.fjl** 23:00
I think there are a couple of minor unresolved points on the PR. I will make a list of those tomorrow and put it in a comment.

**djrtwo** 23:01
thanks


### 2020-09-16

**.fjl** 10:42
The list is here: https://github.com/ethereum/devp2p/pull/157#issuecomment-693302403

**pipermerriam** 15:36
<@!194432762315407360> left my comments/feedback on the issues you listed there


### 2020-09-22

**pipermerriam** 16:38
<@!194432762315407360> this is an implementation detail but our RLP library doesn't like the request id's that you've generated in the test vectors due to them being encoded with extra leading zeros.

**.fjl** 16:41
I see

**.fjl** 16:41
Request IDs aren't numbers, though

**.fjl** 16:42
You can just decode them as byte arrays

**pipermerriam** 16:42
oh, interesting, 👍 I'll change to using bytes

**pipermerriam** 16:45
looking at the spec it doesn't appear the updates to the whoareyou packet have been committed (reducing the signature nonce to 16 bytes and using the 16 random iv bytes).  Is that correct?  I expected to need to make some changes to my implementation but right now it appears to be inline with the spec (though I'm still working my way through things)

**.fjl** 16:59
Yes, some things aren't in yet

**.fjl** 16:59
I've mostly been busy updating my own implementation

**pipermerriam** 18:06
At least me and one other person working towards the latest spec that would benefit from something like a clear list of what changes are not currently represented in the pull request.


### 2020-09-23

**pipermerriam** 23:14
<@!194432762315407360> I just did https://github.com/ethereum/ddht/pull/92 which gets my implementation up to date with the test fixtures you posted here: https://github.com/ethereum/devp2p/pull/157#issuecomment-694171383

It does **not** appear that those fixtures have been updated to include the reduction of `id-nonce` down to 16 bytes and the inclusion of the `iv` in the signed data.  (can you confirm).  Would it be helpful for me to regenerate those fixtures with that update?

Also, the `handshake` fixtures there are using a 64 byte ephemeral public key as opposed to the 33 byte compressed version.  Is that intentional?

**pipermerriam** 23:17
The only change I had to make to my implementation was updating the handshake header packet to include the `aes_gcm_nonce` field which wasn't previously part of the header.  Are there other changes that I should be aware of (other than the `id-nonce/iv` one I already mentioned)

**pipermerriam** 23:18
Another question.  How far are you on your implementation.  Any chance you're at a point where you could spin up a bootnode for us to test our's against?

**pipermerriam** 23:27
There was also a suggestion in the spec to restrict the size of `request_id` which I support but doesn't seem to be represented.  4-bytes seems like plenty.  2-bytes is probably enough since request ids can be recycled and we definitely aren't going to have more than 65535 in-flight requests for a single peer at any given time .  I'm 👍 on making this change.

**agemanning** 23:53
Felix said he updated his version yesterday but still in the process of updating the spec. Its here: https://github.com/fjl/go-ethereum/tree/p2p-discover-v5-new-format

I plan on going through and testing it today. Will let you know if I find any discrepencies

**agemanning** 23:58
Actually, I might wait for the spec to be updated to the latest few changes before going through inteop testing


### 2020-09-30

**.fjl** 18:03
The spec is now updated: https://github.com/ethereum/devp2p/pull/157#issuecomment-701550852

**.fjl** 18:03
I really want to focus on interop now

**pipermerriam** 18:04
<@!194432762315407360> I'm working on getting my implementation up-to-date with latest spec right now.  If you have test vectors or a running bootnode I can probably be at the point of testing agaiinst it by the end of today or sometime tomorrow.

**.fjl** 18:04
OK

**.fjl** 18:05
I will publish new test vectors after putting my kids to bed

**.fjl** 18:51
Actually, I just realized we could maybe put back the WHOAREYOU size reduction trick from v5.0 by moving `src-id` into `authdata` for message/handshake packets and omitting it in WHOAREYOU. That would reduce it by another 32 bytes.

**.fjl** 18:52
It was pretty nasty to implement it this way in go-ethereum, but would be very easy for me to add it back in. The `src-id` is technically not required because `nonce` uniquely identifies the packet that prompted the WHOAREYOU response.

**.fjl** 18:53
Since it's like that in 5.0, all implementations should already know how to match the handshake attempt using just `nonce`.

**.fjl** 19:04
I'm just going to go for it, it will provide us with a lot of headroom for future updates to have it this much smaller.

**.fjl** 20:56
Pushed it.

**.fjl** 20:58
Also pushed the test vectors, they're here: https://github.com/fjl/devp2p/blob/discv5-v1-update/discv5/discv5-wire-test-vectors.md#packet-encodings


### 2020-10-02

**pipermerriam** 21:36
@fjl I am on the last stretch of getting my test suite passing again after updating my implementation. I could probably be ready for interop testing Monday.


### 2020-10-03

**.fjl** 09:49
Very cool!

**.fjl** 09:54
BTW, it would be nice to have a list of all the implementations. Please add yours here: https://github.com/ethereum/devp2p/issues/163

**deme1744** 12:33
I should also be available to do some interop on Monday. Got the test vectors working (decoding step, have to move the random data generations out to test encoding also) and my own nodes can talk. Just need to do a bit of cleanup still as I rushed a bit to be able to try the test vectors before the weekend.


### 2020-10-04

**nishant0** 17:43
<@!194432762315407360> when you have the time ptal at it, this was to fix a bug we were seeing

**nishant0** 17:43
https://github.com/fjl/go-ethereum/pull/7

**nishant0** 17:44
cc <@!425907307621122049>


### 2020-10-05

**deme1744** 09:00
<@194432762315407360> I manage to interop with your current version on `p2p-discover-v5-new-format` branch. Just had to change the reqId in the Nim implementation to be sure to respond with your 4 bytes (I had it encoded as rlp int, not rlp  byte array, did that change from previous version?), and I was initially not sending enough random message data also ( that 48 size limit that you set is 32 node id + 16 bytes aes gcm tag size I guess?).

**deme1744** 09:01
I do still see an issue with pong reply arriving on the go side, seems to show a nil value enr seq number or so. Also the `test` command fails. Should that work already?

**.fjl** 10:09
Yes, it should work

**.fjl** 10:10
<@!510413979080720385> please add some info about your client to the implementations list issue: https://github.com/ethereum/devp2p/issues/163

**.fjl** 10:10
then I can try it out as well

**deme1744** 14:10
Oh right, added the Nim implementation.

**pipermerriam** 14:32
Anyone want to try and interop with my implementation running here: `enr:-IS4QKcAHi77_OQBuGolVX-I1dmQxyuZAsSTh3Z7Jck3LrzbYQ2NXzMEKvpit0cyH2coB55ddVDvKA8p5IUcg7DLQj4DgmlkgnY0gmlwhC1PW26Jc2VjcDI1NmsxoQPNz0D8sSVKyNTZuGRTTnPabutpJ8IUxpAyMqrVosZ14IN1ZHCCdl8`

**.fjl** 14:38
```text
TRACE[10-05|16:38:06.042] >> PING/v5                               id=6b373587f9c2c744 addr=45.79.91.110:30303 nonce=e8c9f4d9c737f70abecbb4b3
DEBUG[10-05|16:38:06.215] Invalid WHOAREYOU/v5                     addr=45.79.91.110:30303 nonce=6fa0bfd1fafd5d99e325e947 err="no matching call"
RPC timeout
```

**pipermerriam** 14:39
I'm not sure how to interpret that output?

**.fjl** 14:40
I tried to ping your node. It answered with WHOAREYOU but the nonce was wrong.

**.fjl** 14:40
My PING had nonce `e8c9f4d9c737f70abecbb4b3`

**.fjl** 14:40
Your WHOAREYOU had nonce `6fa0bfd1fafd5d99e325e947`

**pipermerriam** 14:40
ah, my implementation isn't doing that right.  just a sec

**pipermerriam** 14:41
confirm?  The `aes_gcm_nonce` in the header of the WhoAreYou packet should be the same `aes_gcm_nonce` sent in the initial Message packet that initiated the handshake

**.fjl** 14:41
yes

**pipermerriam** 14:46
kk, updated, mind trying again?

**.fjl** 14:46
```
TRACE[10-05|16:46:28.458] >> PING/v5                               id=6b373587f9c2c744 addr=45.79.91.110:30303 nonce=d7489f20952ca56c7291d656
TRACE[10-05|16:46:28.630] << WHOAREYOU/v5                          id=6b373587f9c2c744 addr=45.79.91.110:30303
TRACE[10-05|16:46:28.630] >> PING/v5                               id=6b373587f9c2c744 addr=45.79.91.110:30303 nonce=000000016eb1796c9580fa60
RPC timeout
```

**.fjl** 14:46
better, but now it doesn't respond to PING

**.fjl** 14:47
check your logs

**pipermerriam** 14:47
yup, taking a look

**pipermerriam** 14:51
Mine didn't like the signature you sent, I have to leave to take my daughter to school, back in ~20-30minutes

**.fjl** 14:51
OK

**.fjl** 14:51
np

**pipermerriam** 14:51
```
Traceback (most recent call last):
  File "/root/ddht/ddht/v5_1/session.py", line 660, in _receive_handshake_completion
    handshake_scheme.validate_id_nonce_signature(
  File "/root/ddht/ddht/v5_1/handshake_schemes.py", line 44, in validate_id_nonce_signature
    cls.identity_scheme.validate_signature(
  File "/root/env/lib/python3.8/site-packages/eth_enr/identity_schemes.py", line 125, in validate_signature
    raise ValidationError(
eth_utils.exceptions.ValidationError: Signature 0x74750234707ce246fc07d3f55cc02c2b38aae6affcda316369b9d9ee4de0b73950aa8a21213cce1c73b4e4cc19600e364faf8ddda6aa7e3936844e162013fd49 is not valid for message
 hash 0xc1ea58d58c444ca2fc79108cc47d5c874d8fbeeca4396dab545c411d2d12c8a9 and public key 0x0277eab4e6e736f3fc667c780e4d24c0924727d0aed2b2f59d8016218106df452c
```

**.fjl** 14:52
<@!364458974906548225> please add your impl to the implementation list issue

**deme1744** 14:52
I just pinged your node too, received whoareyou but no pong.

**pipermerriam** 14:52
I think something is borked in my re-construction of the signed message preimage

**.fjl** 14:52
ok

**.fjl** 14:52
maybe check with the id signature test vector

**deme1744** 15:29
<@!364458974906548225> I just tried ping again but no reply

**pipermerriam** 15:29
Yeah, something is wrong with my signature verification. adding some more logging to try and figure out what

**pipermerriam** 15:29
test vectors pass

**deme1744** 15:31
Can be an issue on my side too of course.

**pipermerriam** 15:36
would it be possible for either of you to hit my implementation again, but to log the preimage or hash that your implementation ends up signing?

**.fjl** 15:37
One sec please

**deme1744** 15:40
Just did that: `D3551225CB9C63E7BA50F282B276EFE43B269C80E8BC3CC5C17D6E907C5E81FF`

**deme1744** 15:40
have to go afk now.

**.fjl** 15:41
```
id signature hash: 8adb749b8bf19994ca3ade27be9b9b5974c691266ff73a31f6b5ebd94784b2f0
id signature: 95986a73e5176ea45d7a781cce444a7a9dfba207414314e5f3b30040a4c7cd8b27e126d904b31fb9e586fda098956abc4616dd4315a461ba3f933a874f66078300
```

**pipermerriam** 15:56
alright, I was inverting the node-id's used for computing the signing hash.  got my node updated

**.fjl** 15:59
very nice

**.fjl** 15:59
it works

**pipermerriam** 16:00
very cool

**pipermerriam** 16:00
I'll be keeping that bootnode up and running for the forseable future

**.fjl** 16:00
so, can we merge the spec PR now?

**djrtwo** 16:06
do the test vectors need to be extended to include some of the scenarios <@!364458974906548225> had incorrect until the interop test?

**pipermerriam** 16:10
It would be an improvement but I don't think it is required.  Fresh implementations won't have as many problems as I did because I was updating from a previous version of the v5.1 spec.  I'll ponder a bit on tests that would have helped me.

**.fjl** 16:14
I think we have a test vector for this specific thing actually

**.fjl** 16:15
I'm planning to add more test data for invalid packets and will also extend the interactive test suite

**.fjl** 16:15
For now, I'm just trying to get the spec done

**deme1744** 16:41
<@!364458974906548225> Just did a ping with my node, got the pong back 🙂

**.fjl** 16:44
<@!510413979080720385> I'm running your client now, test results:

**.fjl** 16:44
```
-- FAIL Ping (3.1ms)
wrong request ID 01 in PONG, want 00000001

-- FAIL TalkRequest (2.8ms)
wrong request ID 01 in TALKRESP, want 00000001

-- FAIL FindnodeZeroDistance (3.6ms)
wrong request ID 01 in NODES, want 00000001
```

**deme1744** 16:58
Yeah, noticed that also. Have to push a fix to encode the id as byte array instead of uint64

**.fjl** 17:01
<@!364458974906548225> I'm trying to run yours but getting

**.fjl** 17:01
```
ERROR: Could not find a version that satisfies the requirement rusty-rlp<0.2,>=0.1.15 (from rlp<3.0.0,>=2.0.0a1->ddht==0.1.0a2) (from versions: none)
```

**.fjl** 17:02
not sure how to fix it

**pipermerriam** 18:11
You installing with pip from source?

**.fjl** 18:34
Yes

**pipermerriam** 18:34
python 3.8?

**.fjl** 18:34
yes

**.fjl** 18:34
```
cd ddht
virtualenv -p python3 venv
. venv/bin/activate
pip install -e .[dev]
```

**pipermerriam** 18:35
try updating pip? `pip install --upgrade pip`  or with the `--pre` flag: `pip install --pre .`

**.fjl** 18:35
I'm trying it

**pipermerriam** 18:39
or potentially with `--no-cache-dir`

**.fjl** 18:43
It didn't work with upgraded pip

**.fjl** 18:43
Now I'm trying to redo it from scratch

**cburgdorf** 18:44
<@194432762315407360> is this a 32 bit Python? rusty-rlp currently doesn't support that.

**.fjl** 18:44
it's a 64bit python

**cburgdorf** 18:44
Which OS?

**.fjl** 18:44
It's Alpine linux

**.fjl** 18:45
but the error is during dependency resolution

**.fjl** 18:45
It sounds like this is just a version problem

**pipermerriam** 18:46
what version of pip?

**cburgdorf** 18:46
No, there's a problem with Alpine Linux builds too unfortunately.

**.fjl** 18:47
OK

**.fjl** 18:47
It really doesn't work even when redoing everything from scratch

**.fjl** 18:47
```  python: ERROR: Could not find a version that satisfies the requirement rusty-rlp<0.2,>=0.1.15 (from rlp<3.0.0,>=2.0.0a1->ddht==0.1.0a2) (from versions: none)
    python: ERROR: No matching distribution found for rusty-rlp<0.2,>=0.1.15 (from rlp<3.0.0,>=2.0.0a1->ddht==0.1.0a2)
```

**.fjl** 18:48
Which platform should I use?

**cburgdorf** 18:48
yes, it can't find a version of `rusty-rlp` that works for you

**pipermerriam** 18:48
Debian/Ubuntu

**.fjl** 18:48
Ubuntu?

**cburgdorf** 18:48
ubuntu will work

**.fjl** 18:48
I will use Ubuntu

**cburgdorf** 18:48
or you pin to an older pyrlp version

**.fjl** 18:48
Is it possible to do that without changing the source?

**cburgdorf** 18:50
I'm not familar with the project but I guess you would have to change it in the `setup.py` file. *Maybe* it also works by just forcefully installing an older pyrlp version in the virtualenv without changing it in the `setup.py` file but I'm not sure about that.

**cburgdorf** 18:50
Btw, the Alpine Linux issue was reported before https://github.com/cburgdorf/rusty-rlp/issues/16

**.fjl** 18:51
It's OK, I'm already doing the build with Ubuntu now

**cburgdorf** 18:51
👍

**.fjl** 19:46
<@!364458974906548225> it works now, but is there an easy way to make it not bootstrap?

**pipermerriam** 19:46
No, but I can add that quickly

**.fjl** 19:47
very nice

**pipermerriam** 19:50
if you pull latest from my branch you can launch with `--no-bootstrap`

**.fjl** 19:50
wow that was SO FAST

**.fjl** 20:48
it took a lot of time, but here come the current test results for ddht

**.fjl** 20:48
```
-- OK Ping (9.2ms)
-- FAIL TalkRequest (305ms)
expected TALKRESP, got error: read udp 192.168.3.21:49457: i/o timeout

-- OK FindnodeZeroDistance (10.9ms)
2/3 tests passed.
```

**.fjl** 20:49
It looks like we have some kind of interop issue with TALKREQ

**.fjl** 20:51
I'll debug it more tomorrow

**pipermerriam** 21:57
I don't have a listener in place for returning empty TALKRESP messages for un-handled TALKREQ, I'll open an issue

**.fjl** 22:06
Thanks!

**pipermerriam** 22:06
do you have some sort of blackbox compliance test suite you're working on?

**.fjl** 22:07
yes!

**.fjl** 22:07
There are only three tests right now, but I will implement a lot more

**.fjl** 22:08
The interesting stuff is yet to come: session handling with multiple IPs, those edge cases w.r.t. handshake processing, FINDNODE handling...

**.fjl** 22:09
The current tests are here: https://github.com/fjl/go-ethereum/blob/p2p-discover-v5-new-format/cmd/devp2p/internal/v5test/discv5tests.go

**.fjl** 22:10
BTW, we also have similar test suites for discv4 and eth

**.fjl** 22:12
We're working on the hive integration for those eth tests right now. We even integrated Trinity into hive for this, it can now run the consensus and sync test suites. Unfortunately there is some issue with it, the test blockchain doesn't get loaded. Will keep you posted about this.

**.fjl** 22:42
Here's my test setup if you're curious or want to try it yourself: https://github.com/fjl/discv5-interop


### 2020-10-06

**atoulme** 06:45
looks like I need to add kotlin to your setup Felix

**.fjl** 08:11
Yes please!

**deme1744** 10:59
If you pull in the latest changes for the Nim implementation, the test command should pass now.

**.fjl** 12:48
<@!510413979080720385> yes, it works!

**.fjl** 12:48
very cool

**.fjl** 12:49
BTW, I noticed the nim implementation has a crazy revalidation schedule

**deme1744** 12:49
Yeah, I should probably lower that 🙂

**.fjl** 12:49
If I just connect two nodes, it sends a lot of pings

**deme1744** 12:49
And it's a bit dumb too, specifically if low amount of nodes

**.fjl** 12:49
It's sufficient to ping every 30s or so

**deme1744** 12:50
Well, I just pick the last one of a random bucket. But if there is only 1 node, well... hence the dumb part 🙂

**pipermerriam** 22:32
I'm going to be running the following two bootnodes for the forseable future for anyone else who wants to interop.  No guarantees about uptime at this point

```
enr:-IS4QNIktXW8LPFA2B5n8jbF6fwScqUnO59gyZyg7CExFPHOO5z7nHBUjqbtbuS7Mk6Z2TL3eZiECpGmYCeGPlJzrLIDgmlkgnY0gmlwhC1PSnGJc2VjcDI1NmsxoQLvfEFi6FaFI7bp7Cw8yfZ17AdDwceRSQH7BxL5VhUNd4N1ZHCCdl8
enr:-IS4QKcAHi77_OQBuGolVX-I1dmQxyuZAsSTh3Z7Jck3LrzbYQ2NXzMEKvpit0cyH2coB55ddVDvKA8p5IUcg7DLQj4DgmlkgnY0gmlwhC1PW26Jc2VjcDI1NmsxoQPNz0D8sSVKyNTZuGRTTnPabutpJ8IUxpAyMqrVosZ14IN1ZHCCdl8
```


### 2020-10-07

**.fjl** 09:48
<@!510413979080720385> there seems to be an issue with nim-eth when whoareyou contains a non-zero sequence number

**.fjl** 09:52
if you have some time, it would be nice to debug this

**deme1744** 09:52
Sure

**.fjl** 09:53
Is there anything I can provide that will make it easier for you?

**deme1744** 09:55
What is the problem exactly? Is it when nim-eth receives a whoareyou message with non 0 seqNum?

**deme1744** 09:55
Or when sending?

**.fjl** 09:56
What happens is:

**.fjl** 09:56
I'm running `dcli`

**.fjl** 09:56
It outputs the local ENR in the first log line

**.fjl** 09:56
This ENR has sequence number one

**.fjl** 09:56
Now I'm sending a PING packet

**.fjl** 09:56
It responds with whoareyou

**.fjl** 09:57
Now, I send the handshake

**.fjl** 09:57
it prints

**.fjl** 09:57
```
TRC 2020-10-07 09:55:27.077+00:00 Not decryptable message packet received, respond with whoareyou topics="discv5" tid=5028 srcId=6668a64023a296c69c5b0fe4a54018661004cc07cb3bc6902805d0183dcbd5e5 address=192.168.3.1:53776
DBG 2020-10-07 09:55:27.078+00:00 Packet handshake error                     topics="discv5" tid=5028 error="discv5: handshake failed"
```

**.fjl** 09:58
But I just realized it might be a problem on my side.

**.fjl** 09:59
Yeah, sorry, it's my fault.

**.fjl** 09:59
Thanks for rubber-ducking help so far!

**.fjl** 09:59
🤣

**.fjl** 09:59
Still wondering though, this error message, is that for all handshake problems?

**.fjl** 10:00
I think what happens is: I'm leaving out the record even though your node doesn't have it

**.fjl** 10:00
Do you have an error message specifically for that, or would that be "handshake failed"

**deme1744** 10:00
Yeah, I will improve logs and error logs soon. It's rather bad right now.

**deme1744** 10:00
Let me see if missing ENR would give that same general one.

**.fjl** 10:01
Yes, that would be my question!

**deme1744** 10:01
Yup. it does.

**deme1744** 10:01
Was on my list of TODOs, I'll do it first so debugging gets easier.

**.fjl** 10:02
OK, thanks a lot then

**.fjl** 10:09
<@!510413979080720385> also

**.fjl** 10:09
```
(32ca7455f7d79078) >> PING/v5
(32ca7455f7d79078) << WHOAREYOU/v5
(32ca7455f7d79078) >> PING/v5
(32ca7455f7d79078) << PONG/v5
remote responded to PING with 9-byte request ID 000000000000000000
-- FAIL PingLargeRequestID (2.4ms)
```

**deme1744** 10:12
Heh,  yeah I knew that was missing on my quick fix of yesterday, but I didn't know you were going to come with more tests that fast ;). 
But I pushed a fix for this an hour ago. Can you update and see if it is resolved?

**.fjl** 10:35
It's fixed in your latest update

**.fjl** 13:44
<@!425567222635954178> thanks for posting info about java discv5 on the implementations list issue!

**.fjl** 13:44
is it possible to actually build the DiscoveryTestServer and then run it without gradle?


### 2020-10-08

**deme1744** 09:20
<@194432762315407360> I just ran your latest test on the Nim implementation. It fails the `PingHandshakeInterrupted` test. I wanted to clarify that this is because I currently don't follow the handshake implementation considerations and a bit reluctant to do so (for now at least), instead I allow only for 1 handshake to be ongoing (per ip + id) and ignore newer packets until handshake timeout. Originally I did this to avoid having to store and reply on these messages in case of an attack, call it poor man's rate limiter I guess. I think 1 downside is that if an attacker manages to spoof your ip you might get blocked from doing any handshake at all.

**.fjl** 09:20
Yeah, I wanted to notify you about this.

**.fjl** 09:21
This is basically the second part of this spec section: https://github.com/ethereum/devp2p/blob/master/discv5/discv5-theory.md#handshake-implementation-considerations

**deme1744** 09:21
yeah, I realized that. I guess best would be to get rate limiting in and follow the considerations

**.fjl** 09:21
We added that because Piper found the other behavior problematic

**deme1744** 09:22
In which way?

**.fjl** 09:22
https://github.com/ethereum/devp2p/pull/157#issuecomment-679481919

**.fjl** 09:23
If we want to change this again, or come up with a more sophisticated solution, we can do that still. I just went with Piper's recommendation because it's the simplest solution.

**.fjl** 09:25
What's important to understand is that there is always potential for some handshakes to fail due to reordering or packet drop. But that's OK, and that's also why we generally don't have retries for any send.

**.fjl** 09:26
I think Pipers solution captures this spirit pretty well. This issue will only really matter for implementations which send multiple messages concurrently. If your implementation only performs a single request/response at a time (per destination), this is very unlikely to happen.

**.fjl** 09:27
Damn, I forgot to update the packet layout images in the spec

**.fjl** 09:27
Doing it now

**deme1744** 09:37
Yeah, agree. Not sure what is best solution right now, have to think about it :-). But I don't think I'd like to support the buffering for case A there, don't want to rebuild TCP here. Don't really agree with that the `WhoAreYouPacket` can be ignored in that case A also, based on which ground? (perhaps some time between previously received whoareyou?) I think in those cases, you will just end up doing a handshake once again.

**.fjl** 09:38
I didn't implement this WHOAREYOU ignoring part

**.fjl** 09:39
But I think it would be possible to implement that because the source of the message packets knows the correct ordering

**.fjl** 09:41
i.e. consider the situation on the initiator side: it sends two message packets (p1, p2) in certain order. It receives WHOAREYOU for one of them (p1) and sends the handshake (p1.1). The other side receives them in order (p1, p2, p1.1). It will generate a new WHOAREYOU for p2. When the initiator receives that, it knows the handshake for p1 didn't work and can redo it.

**.fjl** 09:43
Concurrent messaging + the handshake is very tricky to implement correctly, that's why I didn't do it in my implementation. But I think it's *possible* to implement, the current spec text doesn't prevent it.

**deme1744** 09:52
But in that example, it then doesn't ignore the whoareyou of p2, it could do so however by waiting a bit for the response of p1.1. But I'm not sure if you'd want to do that.
Anyhow, yeah, it is tricky to get it right/optimal.  But in general, the network can deal with this I guess. There might just be some inefficient re-handshaking going on. Anyway, I'll might have a better look at it later, after I get some more important parts  in order 🙂

**.fjl** 09:56
OK

**.fjl** 09:56
Please remove the part that ignores the second message though

**.fjl** 09:58
Regarding interop, we're in a really good place right now. The only implementation we're still missing is rust. They're in the middle of a crypto library transition right now and Age said he'll be done with it tomorrow.

**.fjl** 10:00
We need to make some deployment plans I guess

**.fjl** 10:06
Not sure what's the current cross-client testnet right now

**.fjl** 10:06
Should we try to update it in-flight?

**.fjl** 10:06
proto was in favor of doing it that way

**.fjl** 10:07
I'd personally be happier with a v5.1 launch that coincides with the next testnet, but not sure if that will happen soon or if we're just going to keep upgrading the current ones until mainnet comes

**.fjl** 10:08
I definitely don't want to keep the 5.0 implementation around in go-ethereum unless it's absolutely required.

**.fjl** 10:09
In other languages, maybe there's an easy way to have both versions simultaneously with build system tricks or whatever.

**.fjl** 10:10
From a protocol perspective, it's possible to multiplex both versions on the same socket. Basically just decrypt the header obfuscation and check for protocol-id, if it doesn't match, dispatch the packet to 5.0.


### 2020-10-11

**agemanning** 23:03
Hey. Sorry I'm a bit late to the party. I'm seeing some RLP issues when I run the tests also. One test is Ping Multiple IP. The name sounds like its a ping that responds with multiple IPs?
If anyone becomes free for some interop testing, please let me know 🙂


### 2020-10-12

**atoulme** 21:54
Very late to the party. I think I've been able to discover all Medalla nodes so my stuff mostly works. When is 5.1 rolling out?


### 2020-10-13

**.fjl** 12:58
We need to decide that!

**atoulme** 20:05
ok - is there a backward compatibility to 5.0? Is 5.0 and 5.1 in conflict? Can a client support both at once?

**pipermerriam** 20:28
Not backwards compatible.

**pipermerriam** 20:28
Possible to run both concurrently


### 2020-10-14

**deme1744** 07:10
Yeah, in the Nim implementation you can't run both at the same time right now, it is only possible to select one or the other at compile time (with a flag). I didn't want to do the effort for supporting both at runtime unless it is really needed.  But it is possible of course.

**.fjl** 08:55
So, what's the plan then?

**.fjl** 08:56
I just checked and Zinken testnet was just launched.

**.fjl** 08:56
Maybe we could try to perform the upgrade in flight on that one?

**nishant0** 09:26
We could although Zinken is only planned to last for a few days, and most nodes are already up and peered with most of the network so it might not be the most effective to test it out. We could start introducing it medalla, although would have to be a co-ordinated release by all clients

**.fjl** 09:48
What kinds of nodes are people running on Medalla?

**.fjl** 09:49
And how many?

**.fjl** 09:49
It's a public testnet, I know, but if it's only a hundred nodes with responsive operator, we can do the upgrade in one day

**.fjl** 09:50
If it's many more nodes and people aren't checking them constantly, there will be some disruption.

**nishant0** 09:59
I would estimate roughly about 500 -660 nodes right now, although there are many responsive operators. There are also a subset who arent really checking on them.

**nishant0** 10:00
We could get those running large amount of validators to upgrade first to v5.1

**nishant0** 10:00
*amounts

**nishant0** 10:01
the disruption would be minimal if the impact on finality is muted

**agemanning** 10:13
Yeah, I agree with a coordinated update.

**.fjl** 10:19
OK

**.fjl** 10:19
I will merge my implementation in go-ethereum today

**.fjl** 10:19
i.e. v1.9.23 will have it, and will be incompatible with 5.0

**agemanning** 10:19
Oh cool

**.fjl** 10:20
I think it won't be a problem for prysm because you have it pinned anyway

**.fjl** 10:20
Teku also has it merged already

**agemanning** 10:21
Yeah, I can add it into lighthouse whenever, I'm just waiting till I'm more confident that I'm to spec and interoperable. Your tests gave some fails :(

**nishant0** 10:32
Sounds good to me, upgrading prysm for it will be simple.

**prestonvanloon** 17:54
Has anyone thought about the upgrade path for medalla with discv5? We are exploring whether or not it is possible to switch from discv5 to discv5.1 automatically at runtime at a given timestamp, in prysm. This would probably be the most effective way to coordinate a switchover with minimal collateral damage to the network. What do you all think about that idea?

**agemanning** 23:40
For us switching at runtime would require a bit more engineering. 
I think it semi depends on how implementations are storing enrs in their routing table. If some store non contactable enrs, then current versions will run fine and may still connect to newer versions (via old enrs in the DHT). But these peers would gradually stop finding peers and force an update, imagine. 
New peers I guess will still be segregated and discover new peers, but we may have an overlap in connectivity. 
Unless someone wants to build a bootnode that combines the two dhts


### 2020-10-15

**protolambda** 00:16
If there's high demand for a 5.0-5.1 frankenstein bootnode, I can hack one together

**pipermerriam** 00:17
Same

**prestonvanloon** 00:17
that might tbe the only way to migrate medalla (or other testnets) from discv5 to discv5.1

**prestonvanloon** 00:17
at least it would be the least amount of issues, hopefully

**prestonvanloon** 00:17
😄

**protolambda** 00:19
I've heard mixed demand. If <@!194432762315407360> <@!498009160982724610> think it's good for medalla, I'll get started, or Piper can take this up if he has more time

**pipermerriam** 00:19
Ideal path here IMHO is for v5 to just die and be replaced

**prestonvanloon** 00:20
Agreed, just trying to think about how to do it over several days as users update their clients

**pipermerriam** 00:20
I'm not familiar enough with how v5 is being used in eth2 to be able to have an informed opinion on how best to migrate

**pipermerriam** 00:21
I'll support whatever you all think is the right way forward

**agemanning** 00:24
I agree that we should just kill v5. Medalla is having issues at the moment. I think we do a co-ordinated release, encourage people to update to 5.1. And if someone can build a 5.0 - 5.1 bootnode I think that will help minimize the chaos

**protolambda** 00:25
What does the timing look like for writing this 5-5.1 bootnode? I.e. when do we plan to migrate?

**agemanning** 00:25
I think most of us are relatively good with 5.1. So we could aim for next week?

**prestonvanloon** 00:26
For Prysm, we can target next week if we update master by Friday (weekly release cut off is Friday EOD, release uploaded on the following Monday)

**prestonvanloon** 00:26
we can delay a few days if necessary

**agemanning** 00:27
This works for us.

**agemanning** 00:28
We might do a few quick tests once you have it in prysm to ensure both our bootnodes are compatible 😅

**protolambda** 00:31
And I can think of different ways to implement a frankenstein-bootnode; what do you all think?
- run v5.0 on one port, v5.1 on another (Or is there some new work around to share the port and split traffic?)
- different identities per version
- copy ENRs between tables (or use the same table, I don't think that code changed, although tricky with two different revalidation routines running)

**agemanning** 00:33
Yeah, so I guess it comes down to the implementation. Does the implementation allow you insert non-contactable ENR's into your local routing table? Like if you inject an ENR you found in 5.0, your 5.1 node doesn't try to ping it before adding it? You can just add misc ENRs and send them out on request?

**agemanning** 00:34
My original plan was to inject all past known ENR's of lighthouse nodes into the 5.1 table (this would happen automatically), but we dont advertise them if we can't connect to them ourselves (which will be the case with 5.1)

**protolambda** 00:34
Yea, revalidation of ENRs is tricky. I don't want to implementations fighting over what's valid in the table or not

**agemanning** 00:35
yeah, so you might have to hack away any kind of validation. And just allow misc inserts

**protolambda** 00:35
I'll give it a try then

**agemanning** 00:35
awesome, thanks 🙏

**protolambda** 01:42
Sharing a table between the two won't work nicely if they run different identities, since the table is organized by distance to the identity. So I'm going to run two tables, and whenever something is written, copy it over. Same for deletes, but change revalidation to try both v5 and v51.

**protolambda** 04:03
Finished a proof of concept bootnode, will test tomorrow

**nishant0** 04:03
nice, do you have a public branch for it ?

**protolambda** 04:05
Untested, this is essentially a mini hackathon product; https://github.com/protolambda/discv5-catdog
Have fun with it if you like to toy with it. Will work on testing/stability tomorrow. You can find usage and approach in readme.

**nishant0** 04:10
great, this is good enough to play around with

**nishant0** 04:11
I like that you already have a catdog pic for this lol

**.fjl** 08:03
🤣

**.fjl** 08:03
amazing work Proto!

**protolambda** 14:23
Update:
- Backported the v5.0 fix for Go 1.15
- Nice logging with v5.0 and v5.1 labels
- Some initial testing. It successfully does 5.0 with the prysm zinken bootnode, and then later on it lands in the v5.1 table, and v5.1 logs it as being "revalidated", while in reality it revalidated by trying both v5.0 and v5.1 pings

**protolambda** 15:08
Made some more minor improvements + dockerfile

**protolambda** 15:09
I'll start this on some cloud node, and others can play with it. See if we can discover v5.1 nodes from v5.0, and vice versa

**protolambda** 15:34
```
CATDOG enrs:

v5.0: 
enr:-Ku4QKYN_qSG6WnGMs33F4STy8canm2X7vLaz0MB6bA84YJ-GtT5CeUvkuYvMUX-mwuU3Ju14-2wZj7rjwx7eAthAL4Dh2F0dG5ldHOIAAAAAAAAAACEZXRoMpDaNQiCAAAAA___________gmlkgnY0gmlwhBK4vdCJc2VjcDI1NmsxoQNYtv_PfWUWNRo99-21Y4dXl5Z-XGalHp-bJmDHod4x14N1ZHCCI1o

v5.1: 
enr:-Ku4QJmPsyq4lmDdFebMKXk7vdt8WsLWkArYT2K8eN057oFudm2tITrZJD9sq1x92-bRmXTyAJgb2FD4ior-KHIU3KcDh2F0dG5ldHOIAAAAAAAAAACEZXRoMpDaNQiCAAAAA___________gmlkgnY0gmlwhBK4vdCJc2VjcDI1NmsxoQMWAsR84_ETgq4-14FV2x00ptmI-YU3tdkZV9CUgYPEnIN1ZHCCI1s
```

Bootstrapped it on the prysm zinken bootnode

**protolambda** 15:35
Now someone into v5.1, see if you can find zinken v5.0 enrs by querying the v5.1 endpoint. I'll try later by modding rumor to new discv5 version. But need to log off now

**protolambda** 15:37
Ports of the catdog are 9050 and 9051 respectively, or try https://enr-viewer.com

**pipermerriam** 22:07
Quick question about `FINDNODES` and the distance values.  Valid distances are: 0-255 inclusive (uint8) or 0-256?

**pipermerriam** 22:09
some of this is just from some awkward inconsistencies that I'm noticing in my codebase where in some context we refer to buckets from 1-256 which actually get normalized to 0-255 internally.


### 2020-10-16

**nishant0** 09:03
Alright we have catdog up and running for prysm, so we should be able to bake the bootnodes into our next release and have it v5.1 compatible. ENRs for anyone interested:
```
v5.0:  enr:-Ku4QLglCMIYAgHd51uFUqejD9DWGovHOseHQy7Od1SeZnHnQ3fSpE4_nbfVs8lsy8uF07ae7IgrOOUFU0NFvZp5D4wBh2F0dG5ldHOIAAAAAAAAAACEZXRoMpAYrkzLAAAAAf__________gmlkgnY0gmlwhBLf22SJc2VjcDI1NmsxoQJxCnE6v_x2ekgY_uoE1rtwzvGy40mq9eD66XfHPBWgIIN1ZHCCD6A
v5.1:  enr:-Ku4QOnVSyvzS3VbF87J8MubaRuTyfPi6B67XQg6-5eAV_uILAhn9geTTQmfqDIOcIeAxWHUUajQp6lYniAXPWncp6UBh2F0dG5ldHOIAAAAAAAAAACEZXRoMpAYrkzLAAAAAf__________gmlkgnY0gmlwhBLf22SJc2VjcDI1NmsxoQKekYKqUtwbaJKKCct_srE5-g7tBUm68mj_jpeSb7CCqYN1ZHCCC7g
```
cc <@!203220829473996800>

**protolambda** 09:58
Hmm, trying the v5.1 endpoint of catdog with rumor (using v5.1) and seeing `err=can't sign: unsupported curve `, not sure what's going wrong. Getting a response at least, but no luck getting nodes

**nishant0** 09:59
wierd

**nishant0** 09:59
let me run prysm with v5.1 using a v5.1 bootnode

**protolambda** 10:02
somehow the curve name of the priv key used in rumor is an empty string, and it fails then when signing

**.fjl** 10:03
which library are you using for secp256k1?

**protolambda** 10:14
libp2p crypto, which uses btcsuite: `privk, _ := btcec.PrivKeyFromBytes(btcec.S256(), data)` instead of the `.S256()` in geth

**.fjl** 10:14
yeah

**.fjl** 10:15
the go-ethereum library expects its own `crypto.S256()`, otherwise it won't work

**protolambda** 10:15
Yea, I read that piece of the code, comparing the curve instance

**protolambda** 10:16
But why can't it just use it? It's still the same crypto

**protolambda** 10:16
Making it compatible would be nice

**protolambda** 10:16
Will implement a work-around for now, serializing/deserializing into geth priv key, before handing it to discv5

**protolambda** 10:17
Or maybe I can just overwrite the `.Curve`, feels hacky though

**.fjl** 10:20
I'm not sure how to make it work best. The go-ethereum `crypto.Sign` always uses its own curve implementation anyway. I need this check because I want to add support for ed25519 soon, and it has a different API for signing.

**.fjl** 10:27
hmm, maybe I could add a fallback using `ecdsa.Sign` there

**.fjl** 10:29
but not sure if it will work, and I don't have a good way to test this, it would never be used except in rumor

**protolambda** 10:29
Did the `.Curve` thing so it makes it into the `makeIDSignature` switch statement there. But now seeing `invalid ephemeral pubkey" in catdog logs

**.fjl** 10:30
any more specific message there?

**protolambda** 10:30
Prysm also uses libp2p crypto. Not sure how they deserialize their priv keys, with which type system etc.

**protolambda** 10:31
```
TRACE[10-16|10:26:50.463] [v5.1] << UNKNOWN/v5            id=1f968f4fb49b1d3f addr=80.110.77.85:20072
TRACE[10-16|10:26:50.463] [v5.1] >> WHOAREYOU/v5          id=1f968f4fb49b1d3f addr=80.110.77.85:20072
DEBUG[10-16|10:26:50.665] [v5.1] Bad discv5 packet        id=1f968f4fb49b1d3f addr=80.110.77.85:20072    err="invalid ephemeral pubkey"
```

**protolambda** 10:31
No, this is all I get on the receiving end of the ping

**.fjl** 10:32
BTW libsecp256k1 is much faster, and is used for all the decoding/verification unless they explicitly build with nocgo

**nishant0** 10:32
Yeah we get the same error too

**protolambda** 10:32
Will keep that in mind, thanks. Just concerned about compatibility here though

**nishant0** 10:33
will have to shift it around a bit, shouldn't be too difficult though

**protolambda** 10:34
```
    var priv crypto.PrivKey
    priv, err = crypto.UnmarshalSecp256k1PrivateKey(privKeyBytes)
    if err != nil {
        return nil, fmt.Errorf("cannot parse private key, invalid private key (Secp256k1): %v", err)
    }
    key := (priv).(*crypto.Secp256k1PrivateKey)
    key.Curve = gcrypto.S256()
```
Is my priv key loading code now. Libp2p, but with geth params override, so discv5 is happy. Ugly

**protolambda** 10:35
probably should just use geth directly, then cast that to libp2p crypto, but don't think it matters. It's just that `.Curve` + two big numbers (and yes, it's on curve and everything)

**.fjl** 10:35
Why can't you use `crypto.ToECDSA(privKeyBytes)` instead?

**protolambda** 10:36
Will do that. This was the libp2p way

**.fjl** 10:36
If you keep the private key as bytes, you can just unmarshal it differently for the different uses.

**protolambda** 10:36
That feels worse tbh

**.fjl** 10:37
hmm, maybe style prefs getting in the way there

**.fjl** 10:38
I mean, I could ask the same question: does libp2p accept the keys unmarshaled using our library?

**.fjl** 10:38
probably not!

**.fjl** 10:38
So it's like, each system wants the key treated with its own set of libraries

**.fjl** 10:39
But I agree it's annoying.

**.fjl** 10:39
Everything will get easier with ed25519 because its in the stdlib

**protolambda** 10:41
I mean that there already is a `Curve/X/Y` common ground and types. It's just a matter of recognizing the crypto, whoever provided the params and numbers

**.fjl** 10:41
but you can't recognize it based on the numbers alone, they're only meaningful if you know which curve they're on

**protolambda** 10:41
Anyway, still getting the same ephemeral key error with .ToECDSA, it's not the priv key that's wrong.

**.fjl** 10:41
yes

**.fjl** 10:42
I'm investigating this

**protolambda** 10:42
There's the `Curve.Params().Name`, but that isn't filled properly by every library either.

**.fjl** 10:43
yes

**protolambda** 10:44
Oh I think I got it

**.fjl** 10:45
<@!203220829473996800> do you know which implementation is sending this ping?

**protolambda** 10:45
The ephemeral pubkey again uses some switch statement

**protolambda** 10:45
But other end is not updated yet, still not recognizing the curve params

**protolambda** 10:45
So I need to copy that hack to the other end, and it should work...

**protolambda** 10:47
It's the v5wire `DecodePubkey` which has the same switch logic

**.fjl** 10:48
yes, but that should be fixed as well since your private key now has the right curve instance

**protolambda** 10:48
I hit the first error on the sending side. Need to fix remote catdog instance, which uses libp2p priv key parsing util

**protolambda** 11:14
Catdog is updated and can respond to v5.1 pings now

**protolambda** 11:29
Hmm, debugging catdog now, seeing if table is filled and I can get v5.0 records. It appears like some buckets are completely full, and others completely empty, that's weird


### 2020-10-19

**agemanning** 00:32
Are we still looking at doing releases today to 5.1 for medalla? 
I'm going to update LH medalla bootnodes to 5.1 and run a few test nodes. Will make a release if we are still planning on going ahead. 
LH may still validate ENR's it gets from cat-dog and they may fail validation. But if there is a cat-dog bootnode server up I can add into the LH release for nodes to connect to. So maybe 5.0 nodes will try to connect to the 5.1 peers.

**nishant0** 00:53
We have a 5.1 catdog bootnode up and running but i dont think we will make a release with it just yet

**nishant0** 00:53
Given the lack of finality maybe pushing v5.1 at this time might not be the best

**protolambda** 01:16
<@!476250636548308992> running the latest version? Let me know if there is anything to change

**nishant0** 02:20
Ah no i actually have to still bump it up to latest. Will get to it by today. We will most likely merge v5.1 to master by today/tommorrow and it comes up in next weeks release. So there will still be a some users running v5.1 before next weeks release

**nishant0** 04:13
<@!498009160982724610> I just discussed this with preston again and we might include it in our next release. We just need to get additional bootnodes up and verify running with catdog works for us in its latest release. If its all good we can tag  a new release with v5.1 . Do you have a lighthouse v5.1 bootnode up and running ?

**agemanning** 04:25
No, was just waiting on consensus before updating and merging code down

**agemanning** 04:25
I'll spin one up for some tests

**agemanning** 04:26
Is your next release order of hours or order of days?

**nishant0** 04:26
most likely days(tomorrow or the day after)

**agemanning** 04:34
Ok sounds good


### 2020-10-20

**nishant0** 11:11
For anyone interested we just merged in our v5.1 PR to master and have these two v5.1 bootnodes up and running.

```
enr:-Ku4QHWezvidY_m0dWEwERrNrqjEQWrlIx7b8K4EIxGgTrLmUxHCZPW5-t8PsS8nFxAJ8k8YacKP5zPRk5gbsTSsRTQBh2F0dG5ldHOIAAAAAAAAAACEZXRoMpAYrkzLAAAAAf__________gmlkgnY0gmlwhBLf22SJc2VjcDI1NmsxoQMypP_ODwTuBq2v0oIdjPGCEyu9Hb_jHDbuIX_iNvBRGoN1ZHCCGWQ

enr:-Ku4QOnVSyvzS3VbF87J8MubaRuTyfPi6B67XQg6-5eAV_uILAhn9geTTQmfqDIOcIeAxWHUUajQp6lYniAXPWncp6UBh2F0dG5ldHOIAAAAAAAAAACEZXRoMpAYrkzLAAAAAf__________gmlkgnY0gmlwhBLf22SJc2VjcDI1NmsxoQKekYKqUtwbaJKKCct_srE5-g7tBUm68mj_jpeSb7CCqYN1ZHCCC7g
```

**agemanning** 11:44
Ok thanks. I'll test these out and merge ours to master also (tomorrow). Let me know when you are about to make a release

**nishant0** 12:03
Sounds good, it should be in the next few hours probably morning/afternoon pacific standard time

**agemanning** 12:38
Is the message-id update included also?

**nishant0** 12:46
ah no unfortunately not, Thought we had enough breaking changes for one release lol
We will probably have it done by tomorrow and merged to master. Should be ready by next week's release


### 2020-10-23

**nishant0** 10:46
hey is any other client updated to v5.1 too ?

**agemanning** 11:30
Yeah. Our master branch has it. But having issues with latest libp2p release so have held out on a lh release. 
Our medalla nodes are using discv5.1

**nishant0** 11:31
ah k thanks, are you guys running any v5.1 bootnodes ?

**agemanning** 11:32
Yep. There are two. The original enrs should be able to contact them

**nishant0** 11:35
ah k nice, thanks. When do you estimate lighthouse will be able to resolve the libp2p related issues and tag a new release ?

**deme1744** 13:46
Nimbus has had a PR open for a bit to activate discv5.1 but I was awaiting merge until most clients moved also. I guess we will merge then.
<@!498009160982724610> Which ENRs are those? I can't seem to connect to any from medalla bootnodes with discv5.1. The catdog node of proto finds me a lot of nodes though, haven't checked if these are mostly zinken or medalla or a mix...

**deme1744** 14:35
So they seem to be mostly medalla


### 2020-10-24

**nishant0** 06:04
Ah k thanks, if you are interested in testing out we also have these 2 v5.1 bootnodes up and running. 
```
enr:-Ku4QHWezvidY_m0dWEwERrNrqjEQWrlIx7b8K4EIxGgTrLmUxHCZPW5-t8PsS8nFxAJ8k8YacKP5zPRk5gbsTSsRTQBh2F0dG5ldHOIAAAAAAAAAACEZXRoMpAYrkzLAAAAAf__________gmlkgnY0gmlwhBLf22SJc2VjcDI1NmsxoQMypP_ODwTuBq2v0oIdjPGCEyu9Hb_jHDbuIX_iNvBRGoN1ZHCCGWQ

enr:-Ku4QOnVSyvzS3VbF87J8MubaRuTyfPi6B67XQg6-5eAV_uILAhn9geTTQmfqDIOcIeAxWHUUajQp6lYniAXPWncp6UBh2F0dG5ldHOIAAAAAAAAAACEZXRoMpAYrkzLAAAAAf__________gmlkgnY0gmlwhBLf22SJc2VjcDI1NmsxoQKekYKqUtwbaJKKCct_srE5-g7tBUm68mj_jpeSb7CCqYN1ZHCCC7g
```
Technically each of them are part of 2 separate catdog bootnodes
<@!510413979080720385>

**agemanning** 06:25
These are the two Lighthouse 5.1 bootnodes: 
```
- enr:-LK4QCGFeQXjpQkgOfLHsbTjD65IOtSqV7Qo-Qdqv6SrL8lqFY7INPMMGP5uGKkVDcJkeXimSeNeypaZV3MHkcJgr9QCh2F0dG5ldHOIAAAAAAAAAACEZXRoMpDnp11aAAAAAf__________gmlkgnY0gmlwhA37LMaJc2VjcDI1NmsxoQJ7k0mKtTd_kdEq251flOjD1HKpqgMmIETDoD-Msy_O-4N0Y3CCIyiDdWRwgiMo
# Lighthouse node
- enr:-LK4QCpyWmMLYwC2umMJ_g0c9VY7YOFwZyaR80_tuQNTWOzJbaR82DDhVQYqmE_0gvN6Du5jwnxzIaaNRZQlVXzfIK0Dh2F0dG5ldHOIAAAAAAAAAACEZXRoMpDnp11aAAAAAf__________gmlkgnY0gmlwhCLR2xuJc2VjcDI1NmsxoQOYiWqrQtQksTEtS3qY6idxJE5wkm0t9wKqpzv2gCR21oN0Y3CCIyiDdWRwgiMo
```

**deme1744** 07:37
Those all work for me. These are all supposed to be for the medalla network, right?

**deme1744** 07:38
Any plans for moving Zinken also to discv5.1?

**nishant0** 08:35
Yeap they are all for medalla. Not too sure about zinken, we haven't updated our bootnodes for it, given the short term nature of Zinken.


### 2020-10-28

**atoulme** 06:24
just starting looking into this. How does one know the length of the masked-header?

**atoulme** 06:33
Got it. You read the static header first.


### 2020-10-30

**pipermerriam** 21:04
I you want you can 👀 our implementation here for decoding packets: https://github.com/ethereum/ddht/blob/59dff07bcd6efc40b92c11a30d686c6730108d5c/ddht/v5_1/packets.py#L275-L300

**pipermerriam** 21:20
Also, I'll be running these two bootnodes for the forseable future:

```
enr:-IS4QKcAHi77_OQBuGolVX-I1dmQxyuZAsSTh3Z7Jck3LrzbYQ2NXzMEKvpit0cyH2coB55ddVDvKA8p5IUcg7DLQj4DgmlkgnY0gmlwhC1PW26Jc2VjcDI1NmsxoQPNz0D8sSVKyNTZuGRTTnPabutpJ8IUxpAyMqrVosZ14IN1ZHCCdl8
enr:-IS4QNIktXW8LPFA2B5n8jbF6fwScqUnO59gyZyg7CExFPHOO5z7nHBUjqbtbuS7Mk6Z2TL3eZiECpGmYCeGPlJzrLIDgmlkgnY0gmlwhC1PSnGJc2VjcDI1NmsxoQLvfEFi6FaFI7bp7Cw8yfZ17AdDwceRSQH7BxL5VhUNd4N1ZHCCdl8
```


### 2020-11-10

**atoulme** 17:08
thanks Piper, I'm catching up on this, will take a bit.


### 2020-11-26

**agemanning** 04:58
Hey all. 
An increasing number of users are reporting a strange phenomenon. We find our external ip/port based on the majority of PONG responses we receive. 
We're finding that pong responses are returning alternating ports. i.e A single node is receiving PONG's with portA and portB which is making it difficult to find the external ip/port. 
This indicates that the router is sending outbound packets on two different ports, which is confusing. 

Another theory, would be that an implementation is returning a different port other than the origin of the packet, maybe using the ENR or some other thing? Wondering if anyone else has seen this and/or if there may be anything strange in the PONG port responses in implementations?

**nishant0** 05:10
Do you have their ENRs ?

**nishant0** 05:10
of the peers returning from alternating ports from their outbound packets

**agemanning** 05:19
No, user's haven't been that detailed. I will be investigating soon tho

**nishant0** 05:44
ok thanks, for informing. Will take a look from my end too , to see if we see anything wierd

**nishant0** 05:44
is this a recent development ? was this noticeable in the older testnets

**agemanning** 06:11
Yeah. I've seen it reported a few times before, but wasn't significant enough with the other things we were dealing with. But now there are more reports, so time to look into it

**nishant0** 11:42
I tried looking through our discovery logs and unfortunately couldnt find any inbound packets from remote peers fitting that description


### 2020-11-29

**deme1744** 19:44
I verified this in the Nimbus implementation, but we return the source ip and port of the packet. So nothing is taken from any existing ENR or similar.


### 2020-11-30

**pipermerriam** 01:50
I think this must be mitigated against on the client side since there are legitimate situations where a load balanced connection across different connections could result in different packets coming from different ports and ip addresses. And, a malicious node could just send you junk to try and disrupt the network.

**agemanning** 03:06
Agreed. I'm currently using a majority (over a moving window) of 10 peers. So it seems  a good portion of the peers I contact see one port and the other portion see another. I plan on doing some more investigations today, will report back if I find anything interesting


### 2021-01-29

**deme1744** 13:44
We've had to update the ENRs of the Nimbus mainnet bootstrap nodes as we've had their IP address changed. (see: https://github.com/eth2-clients/eth2-mainnet/pull/4 ). 
Additionally, I was testing the availability of all those mainnet bootstrap nodes and I noticed that message requests to both Lighthouse nodes and to the last three EF nodes time out each attempt. Does anyone else experience the same? Are they down?

**agemanning** 14:20
I'll check the lighthouse nodes...

**.fjl** 15:08
PSA: we will enable discv5 in geth for light client server nodes in the next release

**.fjl** 15:09
i.e. don't worry if your client sees ENRs with "eth" and "les" keys

**protolambda** 15:58
<@510413979080720385> libp2p requests or discv5? I'll check the EF bootnodes. They are just there for discv5 bootstrapping, and don't do libp2p

**deme1744** 15:59
discv5. I've tested by sending discv5 pings and findnode requests

**protolambda** 16:30
<@!510413979080720385> thanks for letting me know, bootnodes are healthy again now. Not sure what went wrong, looks like some of the docker containers froze for some reason, will investigate that.

**deme1744** 16:41
No problem. I can confirm that all 4 EF nodes are reachable again.


### 2021-02-03

**agemanning** 03:19
Sorry for the late reply. The lh nodes are up for me. 
However they won't respond to you if you have set your IP and Port in your ENR to a non-contactable address, i.e 127.0.0.1.

**deme1744** 08:44
Hmm, I just tried again and nothing. We are talking about the same nodes right? these: https://github.com/eth2-clients/eth2-mainnet/blob/master/bootnodes.txt#L16

**deme1744** 08:45
The nimbus implementation only allows 127.0.0.1 if you specifically request that address via cli option. So, yeah, I've tested with my real external IP and also with an ENR without IP, neither worked.

**deme1744** 08:46
I've also just now tested locally with a nimbus <-> lighthouse bootnode. I indeed saw that error when providing my external IP in the ENR (as the LH node notices the IP of my gateway). But once I tested without IP in ENR, or with 127.0.0.1 (so traffic stays local) in my ENR, it works. So nodes do seem to be compatible.

**agemanning** 08:51
Yep, just checked again. That first ENR: `enr:-Jq4QN6_FzIYyfJET9hiLcGUsg_EVOwCQ4bwsBwe0S4ElrfXUXufSYLtQAHU9_LuO9uice7EAaLbDlMK8QEhtyg8Oh4BhGV0aDKQtTA_KgAAAAD__________4JpZIJ2NIJpcIQDGh4giXNlY3AyNTZrMaECSHaY_36GdNjF8-CLfMSg-8lB0wce5VRZ96HkT9tSkVeDdWRwgiMo`
with socket: 3.26.30.32:9000 works for me.

**agemanning** 08:52
If you have rust/cargo installed, i'm checking with:
`cargo install discv5-cli`
`discv5-cli server -e <ENR>` 
It connects to the bootnode and discovers peers.

**deme1744** 09:23
Ok, tried that. Doesn't seem to work either: 
```
2021-02-03 10:22:07,702 INFO  [discv5_cli::server::query_server] Query Completed. Nodes found: 0
2021-02-03 10:22:12,703 INFO  [discv5_cli::server::query_server] Connected Peers: 0
```
I've tried it with a Nimbus and Prysm bootnode, that did work.

**deme1744** 09:23
Strange. Some Geo-block somewhere on the route for me?

**agemanning** 09:26
Hmm that is weird. You used the enr I mentioned above? 
The node should respond to the IP that sent the request. You don't have any special routing setup?

**agemanning** 09:26
Or UDP firewall?

**deme1744** 09:27
Nothing special. Just behind NAT, but forwarded ports. Would be strange if it is setup related as I just used the discv5-cli server to bootstrap from a Nimbus and a Prysm node.

**deme1744** 09:28
And I've tested with providing my IP directly through the ``--enr-address`` option also

**agemanning** 09:28
Maybe shift this to DMs to spare others

**deme1744** 09:29
Yeah


### 2021-02-17

**pipermerriam** 16:45
Can anyone link me to an existing rust implementation of the v5.1 protocol?

**lightclient** 17:01
<@!364458974906548225> this is the discv5 impl i'm aware, not sure if it v5.1 though https://github.com/sigp/discv5


### 2021-02-21

**agemanning** 02:36
<@!363800010518822915> and others. I think prysm has recently shifted to ipv6. In discv5 pong responses we are now seeing ipv6 addresses being returned. These addresses are ipv4 addresses mapped to ipv6, which has caused some headaches. Is this a recent update in prysm <@!363800010518822915> ?

**nishant0** 03:30
Hey, we added in a change to allow discovery for nodes with an ipv6 address. Previously it didnt work very well with a host ipv6 address

**nishant0** 03:32
So lighthouse nodes are sending out ping messages from an ipv6 address ?

**agemanning** 03:50
We are sending out ping messages from an ipv4 address, and seem to be getting pong responses of ipv6 address of the form: ::ffff:203.123.20.31. I.e ipv4 addresses translated to ipv6

**nishant0** 04:00
Hmm, that shouldnt be possible. Let me double check on our end


### 2021-02-22

**deme1744** 11:23
I've noticed the same with our nodes.

**nishant0** 12:04
This will be fixed in the next release, we will stop returning mapped IPV6 addresses for ipv4 nodes. It was an unfortunate side effect of adding in IPV6 support for discovery.


### 2021-02-27

**levi.korg** 16:43
Happy Saturday from Denver! I’m trying to understand the status of they Go implementation of discv5. I’m getting the impression there was a prototype implementation in go-ethereum that’s been removed. 

Specifically, this package seems to have changed course:
https://pkg.go.dev/github.com/ethereum/go-ethereum@v1.9.25/p2p/discv5

Not sure if it was reorganized or simply dropped. Any pointers would be helpful.

**protolambda** 16:55
There are multiple different discovery packages in geth

**protolambda** 16:55
The one you're looking at is indeed a prototype/legacy kind of thing

**protolambda** 16:56
The package you're looking for is `discover`, it has both discv4 and discv5 in it. See https://github.com/ethereum/go-ethereum/tree/master/p2p/discover

**protolambda** 17:03
<@!514629735339261993> if it helps, here's some example code (error handling is up to you):
```go
import (
    geth_log "github.com/ethereum/go-ethereum/log"
    "github.com/ethereum/go-ethereum/p2p/discover"
    "github.com/ethereum/go-ethereum/p2p/enode"
)
func example() {
    localNodeDB, err := enode.OpenDB(dbPath)  // storage (empty path == in-memory db)
    localNode := enode.NewLocalNode(localNodeDB, priv)  // your own ENR contents
    udpAddr := &net.UDPAddr{IP: net.ParseIP("0.0.0.0"), Port: 9000}
    conn, err := net.ListenUDP("udp", udpAddr)
    log := geth_log.New()
    log.SetHandler(geth_log.StdoutHandler)
    cfg := discover.Config{
        PrivateKey:   priv,
        NetRestrict:  nil,
        Bootnodes:    bootnodes,  // list of enodes (parsed ENRs)
        Unhandled:    nil, // Not used in dv5
        Log:          gethLogger,
        ValidSchemes: enode.ValidSchemes,
    }
    udpV5, err := discover.ListenV5(conn, localNode, cfg)
}
```

**levi.korg** 17:04
Very helpful, thank you!

**protolambda** 17:04
Are you building something fun with discv5?

**levi.korg** 17:09
Hopefully — I’m preparing to tackle state gossip within the stateless Ethereum roadmap that Piper has been roadmapping. My current status though is simply trying to catalog and vaguely understand some  of the moving pieces

**levi.korg** 17:10
ie: reading specs, locating implementations, figuring out how to operate them a bit

**protolambda** 17:11
That's going to be challenging. Yea, reading the discv5 specs would be good. Link: https://github.com/ethereum/devp2p/blob/master/discv5/discv5.md

**levi.korg** 17:15
Thanks for that and agreed, lots to learn. I started with that doc this morning and ended up needing to learn what RLP was. Thankfully it’s all making sense, just no idea how deep the rabbit hole goes for me yet.

**ajsutton** 21:02
I don’t think the rabbit hole ever ends but it’s one heck of a good journey. 🙂


### 2021-03-01

**pipermerriam** 17:36
(Shower Thoughts)...

<@!689161464829050960> posting this here because it might be of generic interest as a tool for DiscV5 infrastructure, but I'm thinking about it in the context of the <#796057759858425866> discussions around how to send our proofs via a POKE when they exceed the UDP packet size.

Bittorrent defines the "uTorrent Transport Protocol" here:  https://www.bittorrent.org/beps/bep_0029.html

I've only read through the spec once, but my understanding is that it provides an abstracted "stream" protocol on top of UDP that also has the nice property of built-in congestion control.  After reading the spec it seems well suited for a DiscV5 sub-protocol that could be used by other subprotocols to transfer data that exceeds the UDP packet size.  A rough sketch of how this would work is:

- There is data that needs to be transferred that exceeds the UDP packet size.  A unique connection identifier is generated and sent so that both parties know it.
- A new "stream" is opened on the `discv5-utp` subprotocol, loosely following the spec layed out in BEP29 using the connection identifier
- The stream is used until it is closed...


### 2021-03-02

**protolambda** 09:20
Or try to simplify the protocol, and just do something similar as find-node (uses multiple packets): split up the response in whatever makes sense. One record per packet. Or in Eth2 data availability sampling, we're thinking of putting 1 or a few samples per packet (yay small KZG proofs)


### 2021-03-19

**pipermerriam** 17:24
<@!194432762315407360> I'm curious if you'd be willing to consider adopting uTP into the base discv5 protocol.  We'd likely begin with it as an independent sub-protocol using `TALKREQ` but as I'm starting to write up the spec, it might be a nice addition to the base protocol as a generic tool that all subprotocols can depend on being able to leverage.

**pipermerriam** 17:24
Probably better for me to wait and ask the question once I have a spec I can point you towards (working on that now)

**.fjl** 17:25
I really want to have a protocol like that, but maybe not specifically in discovery

**.fjl** 17:25
This is similar to the relationship of HTTP and WebSocket

**.fjl** 17:27
You need to make an HTTP request to start a ws session, asking the server to 'upgrade to ws'. Then the server says 'ok lets switch' and from that point onwards, you're in a ws session

**.fjl** 17:27
TALKREQ is like that, you can negotiate the session with it

**.fjl** 17:28
But we don't need to define what the session actually does in discovery itself

**pipermerriam** 17:28
What I did in my POC was just use TALKREQ as the transport and everything else was directly pulled from the uTP spec.  Benefit there was that it got the base benefits of discv5 as transport (encryption, resistance to packet inspection)

**pipermerriam** 17:30
And some "other" sub-protocol that wants to use it simply needs to communicate a `connection_id` using whatever mechanism they please, and then listen for that connection to be initiated over the `utp` subprotocol.

**pipermerriam** 17:30
so it seems like we're kind of talking about the same thing?  or are you saying you'd want something like uTP but with a completely different packet format (rather than just embedding it in one of the discv5 message types)

**.fjl** 17:43
I think if we make a UDP-based data protocol, it should be in its own spec. We can reuse some stuff from the discv5 spec, but I doubt there will be much overlap

**pipermerriam** 17:43
so it would re-implement handshake, encryption, resistance to packet inspection, etc?

**.fjl** 17:45
In discv5 packets, the sender ID is always given. This is very nice for discovery because it is expected that you'll talk to a lot of nodes and there will be many handshakes

**.fjl** 17:46
For a data protocol, the expectation is that you handshake once and then send many packets containing the data you want to transfer

**.fjl** 17:46
It's a different kind of communication flow

**.fjl** 17:46
But these things can be mixed

**.fjl** 17:47
If we define a variant of uTP, we can just say that a 'session id' and AES secrets must already exist when the session starts

**.fjl** 17:48
Then we can define a very simple packet layout that just encrypts with AES/GCM and contains the session ID

**pipermerriam** 17:48
We should try to find a time to talk soon because we're leaning heavily towards implementing uTP over TALKREQ for the functionality we're building out for state availability and the other related networks, and I'd like to understand your vision better.

**.fjl** 17:49
To create a session, you'd invoke a TALKREQ handler and do all the negotiation there

**pipermerriam** 17:49
IIUC, your suggesting that rather than having a new message type for uTP transport, we might do a different packet type (but still re-use the session/encryption from the base protocol)

**pipermerriam** 17:50
We have `WhoAreYou/HandshakeResponse/Message` currently, this might add a 4th (`StreamData`).  And maybe with some rules that say `StreamData` is only valid over an existing session and cannot initiate new sessions.


### 2021-05-17

**agemanning** 08:20
<@!340345049063882753> - I'm doing some discv5 testing and grabbed the first two teku mainnet bootnodes from here: https://github.com/eth2-clients/eth2-mainnet/blob/master/bootnodes.txt

The first one has some strange behaviour, in that the first few buckets (256-252) appear to be empty, but there are some nodes in the lower buckets. This might indicate some issue in the code. 
And the second bootnode I think is offline, just FYI

**ajsutton** 08:25
Thanks. Will look into this tomorrow.

**ajsutton** 08:26
Both bootnodes are running but we may have screwed up and changed the ip or something.

**agemanning** 08:27
Yeah cool. The first one I tried seems to be responding, but it only gave me peers on lower distances, which is really odd. Wonder if this happens with you also

**ajsutton** 08:30
I don’t have my laptop with me to check. There’s been some changes to discv5 to support besu I think - I doubt they’d cause issues but does mean I’m not familiar with the latest changes there personally. 
Could have been going wrong for ages though - discovery can be very forgiving of odd behaviour and still find peers

**agemanning** 08:31
Yeah for sure. It would be hard to find if it has existed for a while

**deme1744** 12:55
fyi, I see the same behaviour when testing from the nimbus implementation.


### 2021-05-18

**ajsutton** 05:34
<@!498009160982724610> Confirmed that the second bootnode is online but the ENR in that repo had the wrong node ID.  https://github.com/eth2-clients/eth2-mainnet/pull/5 updates it to the correct one which I'm getting responses from.

And I can confirm I'm getting far fewer responses from our bootnode than I would have expected or that we get from other nodes.  Something is definitely not right.  I have some wild theories but will need a bit more time to dig into it (I got bogged down a bit today with other stuff unfortunately).

Let me know if this is causing you particular issues and needs to be handled urgently.

**agemanning** 06:48
Nah not urgent. Just pointing out strange behaviour which may effect tekus discovery.

**deme1744** 09:15
<@!498009160982724610> The LH bootnodes at https://github.com/eth2-clients/eth2-mainnet/blob/master/bootnodes.txt also didn't get updated (when I compare them with the ones on https://github.com/eth2-clients/eth2-testnets/tree/master/shared/mainnet). There are two PRs lingering now in that repo for bootnode updates :). Is any client actually using that repository?

**arnetheduck** 09:57
we could simply migrate the testnet repo to `eth2-networks` and get rid of the other one - github rename puts http forwards in place


### 2021-05-19

**agemanning** 04:20
Yeah. I've been mainly keeping the eth2-testnets repo up to date.


### 2021-06-26

**pipermerriam** 03:24
<@!194432762315407360> I'm curious if there are any active topics of research with respect to discv5 network topic system or if there's a place where someone could contribute to that part of the network design?

**.fjl** 08:57
yes, there is active research

**.fjl** 08:57
we're doing that in this repo: https://github.com/datahop/p2p-service-discovery

**.fjl** 08:58
the design is almost finished

**.fjl** 08:59
the repo contains a network simulator, built using peersim, that implements the topic system

**.fjl** 09:00
also, there are many reports with simulation outputs

**.fjl** 09:00
we also have some python-based simulations for the topic table

**.fjl** 09:00
at the moment, we are still discussing some last-minute adjustments to the waiting time formula

**.fjl** 09:01
the next major milestone of the research project is actually just writing the paper and submitting it for peer review


### 2021-07-01

**pipermerriam** 17:27
<@!240180844130598912> and <@!436721623014572042> check out the channel history here for some historical discussion on utp over discv5

**austinhx** 20:46
Sorry if this is a dumb question but, in our version of uTP, we essentially want it to accept a discovery protocol which contains UDP packets instead of full UDP packets? 
```nim
type
  DiscoveryProtocol* = ref object
    privKey: PrivateKey
    address: Address
    bootstrapNodes*: seq[Node]
    thisNode*: Node
    kademlia*: KademliaProtocol[DiscoveryProtocol]
    transp: DatagramTransport
```


### 2021-07-02

**pipermerriam** 13:20
Sounds correct, but I'm not 100% sure I understand the context of your question


### 2021-07-16

**deme1744** 21:50
Hi, sorry I noticed this message only now. I don't fully understand your question, but I did notice the code you linked is Nim code. It seems however old discv4 code from what I recognize. If you are looking at discovery code in nim-eth repository, make sure you are starting from the discovery v5 code: https://github.com/status-im/nim-eth/blob/master/doc/discv5.md


### 2021-08-18

**djrtwo** 22:09
We're moving <#682024484689149955>  and <#595701087499976854> into the graveyard as part of a larger server cleanup. Please utilize <#646778960830660623> for these


### 2021-09-03

**jacknelson** 23:10
<@!291925846556540928> you can still type in here

