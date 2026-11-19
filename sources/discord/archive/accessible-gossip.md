# #accessible-gossip

Eth R&D Discord, category: Channel Graveyard. Source: github.com/ethereum/eth-rnd-archive.


### 2021-02-04

**pipermerriam** 16:44
Some problem areas that need to be explored:

1. How can we do transaction gossip without local state (probably with proofs for account nonce and balance)
2. How can we distribute updated trie data (this is the data ingress problem)
3. How can we distribute proofs for garbage collectable trie data (exclusion proofs?)
4. What does gossip look like if we do it over a DHT vs LibP2P

For transaction gossip: If we do gossip over LibP2P is there a network topology that is in some way optimal so that transactions cluster around the statefull nodes at the center and flow in from the edges where nodes are less stateful...  Ideally the lightest nodes on the network shouldn't be required to store and process the full pool of transactions because they probably can't... is there a way for us to signal this with something like a radius metric so that nodes could tighten their radius.... causing them to receive fewer transactions... but also pushing them further out to the edge of the network where their transactions might take longer to reach the miners at the center....

**ryanleeschneider** 23:56
RE: tx gossip. What if instead of gossiping txs through the network a node that has some txs it wants mined somehow signals that it has txs available, and the miners would then reach out and grab the txs in response to the signal?  Speaking in very hand-wavy terms since I'm not that familiar with the concepts, but what if each "batch" of txs I want mined was content addressable and something like IPFS pubsub was used to distribute those batch addresses; miners would subscribe to the stream of available tx content addresses then request the actual batch content when they need more txs.  In this case a batch could be a single tx or multiple txs (e.g. a relayer with good connectivity might somehow have an incentive to take multiple single txs and repackage them as a larger batch for the miners to consume).


### 2021-02-05

**sky.cactus** 01:39
For the first, this hurts anonymity because now transactions are fairly strongly linked to an origin.

**pipermerriam** 01:43
In effect, this is how transaction gossip already works.  A node publishes a list list hashes that they have available.  The receiving node requests the transactions they are interested in from the published hashes.

**pipermerriam** 01:44
The thing that's missing from the current system is something to avoid flooding light nodes with too many transactions.

**ryanleeschneider** 15:58
good point

**ryanleeschneider** 16:01
right but for the tx to actually propagate it has to be replicated to the mempool of all the intermediaries since they need the tx body to reply w/ if their peer is interested in any particular hash.

**ryanleeschneider** 16:03
I'd argue that _most_ nodes want to avoid this flooding, not just light nodes.  Unless you're a miner or doing analysis of the mempool do you really want to have the whole mempool in your node, or are you just offering those mempool resources as a public good because thats what the protocol currently requires?

**pipermerriam** 16:13
Exactly the hard problem hiding inside of this

**pipermerriam** 16:50
The ideal solution we should look for is one that allows the light nodes to still contribute to transaction gossip in some meaningful way.  Something where nodes can specify their *limits* for gossip and only the nodes with an intrinsic interest in holding the full mempool do so.  Assuming there is such an architecture, it allows the altruistic contributions of a large number of nodes to spread out the responsibility of managing the gossip of the whole pool, significantly lowers the very heavy burden that regular full nodes carry, and still facilitates miners and others interested in the full pool to do their job.

**pipermerriam** 16:58
An idealized homogeneous pool needs:

- DOS mitigation
- Amplification mitigation
- Proofs against nonce and balance for stateless validation
- Some mechanism to deal with proofs becoming invalid and to update them so that stateless nodes can invalidate the corresponding transactions.
- The ability for individual nodes to constrain their responsibilities so that low resource devices can contribute.

But alternativesly, a solution that allows light nodes to "inject" transactions into the main pool by some sort of benevolent bridging could also work fine and is probably simpler.  Such a network doesn't need to care as much about gossip and updating proofs

**pipermerriam** 16:59
It would be more about ensuring that a transaction flows towards the exit nodes that bridge into the main gossip network.

**sky.cactus** 16:59
:laying-awake-in-bed-thought: full nodes pass proofs back light clients when the light client gossips a bad transaction to the full node.  This would allow the light client to recognize when it is being fed bad transactions from another peer and (if it keeps happening) drop a bad peer.

**pipermerriam** 17:00
I like that

**sky.cactus** 17:00
Something something, help light clients become aware when they are being bad so they can correct the root cause on their end.


### 2021-02-08

**pipermerriam** 16:23
<@!203220829473996800> you mentioned that you abandoned carousel and DHT approaches for some things.  I'm curious if you could provide a synopsis of why you dropped those avenues of research.

**pipermerriam** 16:27
The carousel approach is particularly interesting to me and I'd like to avoid duplicating effort if there's a fundamental flaw that I'm not aware of.

**protolambda** 17:28
Not entirely dropped, it's still similar to a carousel. Just with some twists, and Eth2 shards focused. Will share more publicly if it passes review, I don't want to create noise with failing ideas.


### 2021-02-09

**pipermerriam** 00:43
I'm working on some simulations for an idea that uses the xor metric to define distance between a node in the network and a transaction.  That radius can then be used by an individual node as a control flow mechanism.  The radius can also be used to help establish the network topology with nodes individually prioritizing connections that give them full coverage of the address space.  I think it also works out that nodes end up prioritizing connections to nodes that have a similar (or greater) radius.  A node's radius *should* also be externally measurable allowing the network to self police against nodes that publish a fraudulent radius.

Rough experiment is to simulate this kind of network and verify that bad actors can be detected, that transactions get efficiently gossiped, and to generate actualy graphs of the emergent network topology under different approaches for managing peer connections.


### 2021-02-11

**pipermerriam** 23:16
@carver I realized that we need to look at how exploitable the DOS vectors become when most of the actors only have a partial view of the pool. A malicious actor can send N transactions with the same nonce resulting in N transactions that each map randomly onto the key space. Light nodes will gossip them freely, only discarding some  them when the node's radius is large enough to see multiple of them. As they make there way from the edge of the network towards the middle where radius values get larger, more and more will be discarded as the duplicates get detected.

**pipermerriam** 23:17
It seems like the most impacted nodes would be the lightest edge nodes which doesn't seem to bad at first glance


### 2021-02-12

**pipermerriam** 00:11
Here's my WIP document describing the approach I'm investigating: https://notes.ethereum.org/YtI7e-R5RSK13cklq8j3Ug?view

**pipermerriam** 01:27
Anyone with some graphviz-foo able to get this rendered into something sane?  I've had `dot -Tsvg -o graph.svg graph.dot` running in a terminal using 100% CPU for about 15 minutes....  It's a pretty huge graph with 1024 nodes, each with between 15-40 edges to the other nodes on the graph.
[attachment: graph.dot]

**pipermerriam** 01:40
ok, it's just big and nasty to render.... 😬


### 2021-02-17

**pipermerriam** 17:17
Curious if anyone wants to make a case for libp2p or devp2p?

**pipermerriam** 17:21
Libp2p embraces eth2 ecosystem at the first of increased friction for adoption by existing eth1 clients. Devp2p seems to invert this, embracing ease of adoption by eth1 clients and making it more  difficult for eth2 infra to integrate


### 2021-02-18

**sky.cactus** 02:12
I'm a fan of forward looking for new development (libp2p).


### 2021-02-21

**treyzania** 22:09
architecturally how different is devp2p from libp2p?

**treyzania** 22:10
oh oops didn't realize the last message here was 4 days ago

**pipermerriam** 22:13
<@!129305432891195393> My familiarity with libp2p constructs isn't really adequate to make a detailed comparison.  Based on what I do know they both serve the basic purpose just fine, but libp2p is more broadly used and supported and maybe has more "features" above and beyond multiplexing message streams between different protocols.


### 2021-02-28

**vorot93** 16:03
I would say it is much more modular. For example, RLP is hardwired in devp2p, and there is no way we move away without remaking the entire protocol.

**vorot93** 16:04
Long term I think we will lay devp2p to rest, especially since both eth2 and substrate/polkadot are libp2p-based


### 2021-03-02

**arnetheduck** 13:15
the main ones that stand out are better security in the p2p connection (noise vs insecure devp2p encryption scheme), some sense of transport independence (can use both tcp / quic / etc) and the default gossipsub implementation also does some smart mesh maintenance to better manage bandwidth consumption


### 2021-03-09

**jason.carver** 01:57
Ah, transport independence seems important. I think we were assuming libp2p would force us into TCP. <@!364458974906548225> in doing benchmarks of uTP vs libp2p, it seems like we'd want to compare libp2p on quic

**pipermerriam** 02:10
I've heard "transport agnostic" as a selling point of libp2p but it's not clear to me how that plays out in reality. It's the bridging between two nodes with incompatible transports something that "just works"?

**pipermerriam** 19:04
Looking at this implementation of DiscV5 (over libp2p?) https://github.com/ChainSafe/discv5/blob/671a9ac8ec59ba9ad6dcce566036ce4758fe50a7/src/transport/udp.ts

Still trying to figure out what it is actually doing or whether it's actually compatible with the core protocol or just an implementation of it on top of libp2p (but not actually compatible with the core protocol).

**pipermerriam** 21:54
Some answers to those questions: https://github.com/ChainSafe/discv5/issues/8


### 2021-03-19

**pipermerriam** 00:25
We've currently settled on uTP as the protocol that we'll be focusing on.  We can always fall back to libp2p if it turns out to be insufficient, but the simplicity of everything going over a single UDP socket and protocol was compelling.

**pipermerriam** 00:26
So for any of these things where we need to transmit data that exceeds the UDP packet size, it'll use a shared uTP based sub-protocol over DiscV5.


### 2021-04-03

**levi.korg** 17:33
I’m attempting to understand what liabilities uTP may have relative to NAT traversal and firewalls. It appears to be well understood by and solved within the torrent file sharing community, so I’m hunting for and reviewing their implementation strategies this weekend.

This, albeit dated, is also quite helpful: https://tools.ietf.org/html/rfc5128


### 2021-05-28

**pipermerriam** 14:38
I propose merging <#796057759858425866> <#688086042959806497> <#806927594092101642> into a single channel #portal-network by renaming <#796057759858425866>.  Speak up if you object.  i'll do this sometime next week if there are no strong objections.

**trent_vanepps** 15:56
makes sense! channels seem to be growing a lot lately

**trent_vanepps** 15:56
the <#836712869872795658> channel is pretty light as well


### 2021-06-01

**pipermerriam** 14:30
I am unlikely to be on the call today. Got sick with strep over the weekend and still recovering. Existing zoom Call should work without me.

