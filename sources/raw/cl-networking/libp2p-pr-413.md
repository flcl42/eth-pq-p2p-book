# PR #413: Gossipsub extension for Epidemic Meshes (v1.2.0)

- URL: https://github.com/libp2p/specs/pull/413
- Author: AgeManning
- State: OPEN (draft)
- Created: 2022-05-17T05:25:27Z
- Merged: -
- Closed: -
- Updated: 2023-07-26T04:30:34Z
- Files: pubsub/gossipsub/gossipsub-v1.2.md

## Body

This is a minimal extension aiming to minimize duplicates and latency on the mesh networks in gossipsub v1.1.0.

This is a working draft at the moment. Simulations and implementations will be added as we go. 

All feedback welcome.

## Comments

### cskiraly (2022-05-17T08:16:13Z)

Hey, nice idea with CHOKE/UNCHOKE! Duplicates are a real pain and will become more of so with larger degrees and/or larger messages.

Let me use this thread to say that I was playing with two different ideas to reduce duplicates. Let me know if you think they make sense and can be somehow be combined with yours.

- The first one is to be able to set up a filter in your peers. This depends in message ID structure, but with a simple example you could set up some peers to send only ID == 0 mod 2, while others to send only ID ==1 mod 2. 
This would be a rather lightweight, and allow fine-grained control. Similarly to CHOKE, IHAVEs could be turned on, maybe with a flag. I think this can be defined as a relatively simple extension of your mechanism. 

- The second is a much bigger change. It is based on the observation that most of the duplicates are generated towards the end of the diffusion graph of a single message (note that each message has its own diffusion graph). The main idea is to reduce the duplicates in this last phase of diffusion. Unfortunately, to do this the sender node would have to know somehow that it is in the last phase of diffusion. The idea, in short, is to introduce hop count and when hop count is above a certain threshold, do probabilistic forwarding. Unfortunately hop count goes against some of the privacy guarantees, so this idea obviously needs some more work :-)

### vyzo (2022-05-17T08:22:19Z)

It should be added that this is based on a sync session we had with Andrian, so it is not coming out of the blue.

### Menduist (2022-05-17T08:48:35Z)

Hi, nice addition! A few remarks:

If it's backward compatible, why advertise another Protocol Id? I don't think it's super necessary to know wether a peer handles the choking or not, so we could just send it optimistically, no?

I'm not super convinced about the unchoking mechanism, if we have to rely on IHAVEs it might already be "too late". Maybe we could do something similar to bittorrent, with period based choking, or optimistic unchoking?

Regarding simulation, it seems easy enough to try this algorithm on real networks, by "virtually choking" a peer, and compute the bandwidth gain / latency loss. It would also help us tune the unchoking mechanism

Last word regarding the spec format, this is starting to get a bit messy imo: there is gossipsub 1.1 which references gossipsub 1.0, which references pubsub. To have the full spec, I will soon need to open 4 spec. Versionning is also suprising, if it's backward compatible, why call it 2.0.0? It's also not consistent with v1.1
If we go the 2.0.0 route, I would rather make this spec "standalone", ie not relying on gossipsub 1.0 and 1.1
Otherwise, this spec could be a simple "addendum" to the 1.0 spec, but we should find a better way to version thoses

### vyzo (2022-05-17T09:04:22Z)

we need the protocol id change to signify feature support.

### vyzo (2022-05-17T09:04:50Z)

Pethaps it could be called v1.2.0 however.

### AgeManning (2022-05-17T23:52:59Z)

Hey all. Thanks for the responses. 

Sorry wasn't expecting it to get much attention. This is based on a call with @vyzo and this PR was mainly just a format to share a draft of the ideas @vyzo and I discussed that could be easily commented on.

The format, structure and versioning etc, we can change, I dont imagine the PR as described here will resemble the final result. 

I'm indifferent about the versioning, but agree the 2.0.0 that I suggested isn't consistent. 

> The first one is to be able to set up a filter in your peers. This depends in message ID structure, but with a simple example you could set up some peers to send only ID == 0 mod 2, while others to send only ID ==1 mod 2.
This would be a rather lightweight, and allow fine-grained control. Similarly to CHOKE, IHAVEs could be turned on, maybe with a flag. I think this can be defined as a relatively simple extension of your mechanism.

If I understand this, the application chooses (maybe dynamically) which messages nodes propagate on the mesh? It sounds like depending on the message you're segregating the mesh overlay into smaller overlays? I don't directly see the benefit to this vs just making the mesh size smaller? I may have misunderstood however. 

> The second is a much bigger change. It is based on the observation that most of the duplicates are generated towards the end of the diffusion graph of a single message (note that each message has its own diffusion graph). The main idea is to reduce the duplicates in this last phase of diffusion. Unfortunately, to do this the sender node would have to know somehow that it is in the last phase of diffusion. The idea, in short, is to introduce hop count and when hop count is above a certain threshold, do probabilistic forwarding. Unfortunately hop count goes against some of the privacy guarantees, so this idea obviously needs some more work :-)

Interesting idea. As you've pointed out the privacy issues in this model would not work for my particular use-case but it may work for others.

> I'm not super convinced about the unchoking mechanism, if we have to rely on IHAVEs it might already be "too late". Maybe we could do something similar to bittorrent, with period based choking, or optimistic unchoking?

Good point. I'm also unsure how this will behave if we choke too aggressively. Ideally I was trying to hit a set of parameters that make it not so network dependent, such that standard default values could benefit most networks. There's a number of levers we can use to adjust the speed of unchoking based on gossip still however. For example, we could have very fast heartbeats (lots of gossip), and maybe have a different time scale at which we decide on unchoking based on the gossip. I put the thresholds in there as a placeholder for simulations, but potentially lowering those could also behave like optimistic unchoking. Also happy to put explicit optimistic unchoking in if we think its required.

I was hoping simulations could give us more insights on things lacking with this proposal. 



### cskiraly (2022-05-18T15:02:42Z)

> > The first one is to be able to set up a filter in your peers. This depends in message ID structure, but with a simple example you could set up some peers to send only ID == 0 mod 2, while others to send only ID ==1 mod 2.
> > This would be a rather lightweight, and allow fine-grained control. Similarly to CHOKE, IHAVEs could be turned on, maybe with a flag. I think this can be defined as a relatively simple extension of your mechanism.
> 
> If I understand this, the application chooses (maybe dynamically) which messages nodes propagate on the mesh? It sounds like depending on the message you're segregating the mesh overlay into smaller overlays? I don't directly see the benefit to this vs just making the mesh size smaller? I may have misunderstood however.

OK, I think I wasn't clear on the idea. This would be just a local downlink filter, valid for only that specific link. Therefore, it is not splitting the mesh, just "specializes" some links to a subset of the traffic. You could have a mesh link on which you send all and asked to receive only id==1 mod 2, and another link where you were asked to send only id=0 mod 3. You might be right that you can look at this as having 6 different meshes (mod 6 in the above example), but I think you are amortizing large part of the maintenance cost while you can achieve some dynamic behaviour that allows going for larger D.

This could be useful because it provides a more fine-grained control than pure choking/unchoking. It could also fight one of the main reasons for duplicates and thus choking: propagation latency due to bottlenecks and thus queues. I hope it is clear now. The filter is just the protocol primitive, how it is regulated would indeed need lots of work.
 
> 
> > The second is a much bigger change. It is based on the observation that most of the duplicates are generated towards the end of the diffusion graph of a single message (note that each message has its own diffusion graph). The main idea is to reduce the duplicates in this last phase of diffusion. Unfortunately, to do this the sender node would have to know somehow that it is in the last phase of diffusion. The idea, in short, is to introduce hop count and when hop count is above a certain threshold, do probabilistic forwarding. Unfortunately hop count goes against some of the privacy guarantees, so this idea obviously needs some more work :-)
> 
> Interesting idea. As you've pointed out the privacy issues in this model would not work for my particular use-case but it may work for others.

On this I've actually started simulations some time ago using the code from @vyzo. My changes are very rudimentary, but adds the hopcount and timestamps https://github.com/cskiraly/gerbil-simsub/commits/hopcount
This is indeed for other uses that are not that privacy sensitive. However, the hopcount is still useful in simulations to understand the diffusion graph of messages better.


### vyzo (2022-08-02T09:22:45Z)

So there has been some progress in the self-appointed Episub Working Group (if you are maintaining a gossipsub implementation and you are interested in implementing episub, you are welcome to join us).

The [simsub](https://github.com/vyzo/gerbil-simsub) simulator now supports preliminary episub, with a number of choking strategies. I have run a number of simulations, with the results here: https://gist.github.com/vyzo/77251c89950ef0d9ac422cfce8e5a09e

Note that the simulation are 100 node ones, because my computer is too slow for larger ones and begins to lag; feel free to run your own sims and post results.
The gist is however, that the thing generally works -- we can get very significant reduction in bandwidth as far as data messages are concerned.

### vyzo (2022-08-03T20:10:31Z)

An update: I have added a virtual time scheduler to simsub in https://github.com/vyzo/gerbil-simsub/pull/7, which should allow it to scale simulations to large number of nodes bound only by available memory.
I should have some more results tomorrow.

### vyzo (2022-08-05T04:30:34Z)

Here are the result from 250 and 500 node runs:
- 250 nodes: https://gist.github.com/vyzo/68d4435295aff39b8df07f2f25a53fb0
- 500 nodes: https://gist.github.com/vyzo/e5d41faa2333f15f528526616380deca

Update:
- 1k nodes: https://gist.github.com/vyzo/25a53ec19c6b1d3b5e1064ece60b755c

### vyzo (2023-07-14T18:37:52Z)

We should target this to #560

### AgeManning (2023-07-26T04:30:33Z)

Yep. I have been following these changes. Although I have a working rust version of this, it seems we should hold off until the other changes are added first which have better modelling done on them at the moment. 


## Reviews




---

## Spec text at PR head: spec-413-pubsub_gossipsub_gossipsub-v1.2.md

````
# Episub - Gossipsub Extension


# Overview

This document aims to provide a minimal extension to the [gossipsub
v1.1](https://github.com/libp2p/specs/blob/master/pubsub/gossipsub/gossipsub-v1.1.md)
protocol, that supersedes the previous
[episub](https://github.com/libp2p/specs/blob/master/pubsub/gossipsub/episub.md)
proposal.

The proposed extensions are backwards-compatible and aim to enhance the
efficiency (minimize amplification/duplicates and decrease message latency) of
the gossip mesh networks by dynamically adjusting the messages sent by mesh
peers based on a local view of message duplication and latency. 

In more specific terms, two new control messages are introduced, `CHOKE` and
`UNCHOKE`. When a Gossipsub router is receiving many duplicates on a particular
mesh, it can send a `CHOKE` message to it's mesh peers that are sending
duplicates slower than its fellow mesh peers. Upon receiving a `CHOKE` message,
a peer is informed to no longer propagate mesh messages to the sender of the
`CHOKE` message, rather lazily (in every heartbeat) send it's gossip. 

A Gossipsub router may notice that it is receiving messages via gossip from
it's `CHOKE`'d peers faster than it receives them via the mesh. In this case it
may send an `UNCHOKE` message to the peer to inform the peer to resume
propagating messages in the mesh. The router may also notice that it is
receiving messages from gossip from peers not in the mesh faster than it
receives messages from it's mesh peers. It may then add these peers into the
mesh. 

The modifications outlined above intend to optimize the Gossipsub mesh to
receive minimal duplicates from peers with the lowest latency.

# Specification

## Protocol Id

Nodes that support this Gossipsub extension should additionally advertise the
version number `1.2.0`. Gossipsub nodes can advertise their own protocol-id
prefix, by default this is `meshsub` giving the default protocol id:
- `/meshsub/1.2.0`

## Parameters

This section lists the configuration parameters that control the behaviour of the mesh optimisation.


| Parameter | Description  | Reasonable Default |
| -------- | -------- | -------- |
| `D_non_choke`     | The minimum number of peers in a mesh that must remain unchoked. | `D_lo` |
| `choke_heartbeat_interval` | The number of heartbeats before assessing and applying `CHOKE`/`UNCHOKE` control messages and adding peers to the mesh. | 20 |
| `choke_churn` | The maximum number of peers that can be `CHOKE`'d or `UNCHOKE`'d in any `choke_heartbeat_interval`. | 2 |
|` unchoke_churn` | Determines how aggressively we unchoke peers. The number of peers per `choke_heartbeat_interval` that can be unchoked on an individual mesh. | 2 |
| `mesh_addition_churn` | How aggressively we add peers from into the mesh. The number of peers per `choke_heartbeat_interval` that can be added to an individual mesh. | 1 |

## Implementation Notes

The actual strategy for choking/unchoking peers is left to each implementation
and potentially application user. Although the strategies for choking/unchoking
can be generic, a few useful strategies are listed in the appendix for implementers.

## The CHOKE Message

Every `choke_heartbeat_interval` the router applies its choking strategy to a
set of collected metrics of recent messages, in order to decide if any of its
mesh peers should be choked. The router should send no more
than `choke_churn` `CHOKE` messages to peers per mesh topic. The router should
also ensure that `D_non_choke` peers remain unchoked in each mesh topic.

Upon receiving a `CHOKE` message, the router MUST no longer forward messages to
the peer that sent the `CHOKE` message, while it is still in the mesh. Instead
it MUST always send an IHAVE message (provided there are messages to send and
it does not hit the IHAVE message limit) in the next gossipsub heartbeat to the
peer.

A peer MUST NOT send a `CHOKE` message to another peer that is not currently
grafted into it's mesh.

A peer MUST NOT send a `CHOKE` message to another peer that is already choked
on a given mesh topic.

#### Pruning

If a mesh peer sends a `PRUNE`, the local router should consider itself also
unchoked by this peer. If that peer was choked by the local router, as it is no
longer in the mesh, it should also be considered unchoked. 

Therefore, when pruning a choked peer from the mesh, an `UNCHOKE` message is
not required to be sent.

#### Publishing

Messages that are published to mesh peers MUST only be published to non-choked
peers. If flood-publishing, messages can be sent to non-mesh peers, which are
unchoked by definition.

## The UNCHOKE Message 

Every `choke_heartbeat_interval` the router applies its unchoking strategy to a
set of collected metrics of recent messages, in order to decide whether to
unchoke any of it's choked peers. The router should send no more
than `unchoke_churn` `UNCHOKE` messages to peers per mesh topic. 

Upon receiving an `UNCHOKE` message, the router MUST resume forwarding messages to
the peer that sent the `UNCHOKE` message and resume the normal lazy stochastic
gossiping operation in each heartbeat.

A peer MUST NOT send an `UNCHOKE` message to any peer that is not currently
grafted into it's mesh.

A peer MUST NOT send an `UNCHOKE` message to a peer that is already unchoked on
a given mesh topic.

## Mesh Addition

Every `choke_heartbeat_interval` the local router may use a strategy to decide
if it wishes to add peers into its meshes. Peers may be added to fill up to
`mesh_n_high` but should be limited to at most `mesh_addition_churn` per
`choke_heartbeat_interval`. 


## Scoring for Episub

Peers have an incentive to be choked by their mesh neighbours. Being choked
means less bandwidth the node is required to send to support the mesh network.
Malicious nodes may then intentionally attempt to game various choking
strategies in order to get choked by the router.

Choked peers are inherently less valuable mesh peers than unchoked peers. As
such, a slight scoring penalty should be added to each choked-peer which grows
the longer they are choked. This will disfavour them when a mesh gets pruned.
As Episub introduces mesh additions, peer pruning should be more common.

The exact scoring penalty is currently left as a TODO.

## Protobuf Extension

The protobuf messages are identical to those specified in the [gossipsub v1.0.0
specification](https://github.com/libp2p/specs/blob/master/pubsub/gossipsub/gossipsub-v1.0.md)
with the following  control message modifications:

```protobuf
message RPC {
 // ... see definition in the gossipsub specification
}

message ControlMessage {
    repeated ControlIHave ihave = 1;
    repeated ControlIWant iwant = 2;
    repeated ControlGraft graft = 3;
    repeated ControlPrune prune = 4;
    repeated ControlChoke choke = 5;
    repeated ControlUnChoke unchoke = 6;
}

message ControlChoke {
    optional string topicID = 1;
}

message ControlUnChoke {
    optional string topicID = 1;
}
```

# Appendix

### Optional Choking Strategies

#### Latency Cutoff

A mesh peer can get choked if it sends duplicates that arrive beyond a cut-off
latency. A threshold may be added such that if more than this duplicate
threshold (as a percentage) is sent over the latency threshold the peer is
eligible to be choked.

#### Percentile Latency

Duplicate messages can be collected over a topic and ordered by the latency
received. Peers can be choked if they send over a threshold amount of
duplicates that lie in a specific percentile.

#### Order of Arrival

Messages can be grouped based on the order that they arrive. If a peers average
order of messages is greater than a specified number, that peer is eligible to
be choked.

### Optional UnChoking Strategies

#### IHAVE Message Percentage

If a choked peer has a sent an IHAVE message prior to mesh message for more
than a specified percent of the total mesh messages received, that peer is
eligible to be unchoked.

### Optional Mesh Addition Strategies

Similar to the unchoking strategy mentioned above, a router may wish to add
peers that are frequently and consistently sending IHAVE messages prior to
receiving the referenced message on the mesh.
````
