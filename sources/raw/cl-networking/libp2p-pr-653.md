# PR #653: Gossipsub v2.0 spec: Lower or zero duplicates by lazy mesh propagation

- URL: https://github.com/libp2p/specs/pull/653
- Author: haxxpop
- State: OPEN (draft)
- Created: 2024-12-14T14:53:13Z
- Merged: -
- Closed: -
- Updated: 2026-08-27T15:28:22Z
- Files: pubsub/gossipsub/gossipsub-v2.0.md

## Body

This PR supersedes https://github.com/libp2p/specs/pull/652 

This extension allows lazy propagation to mesh peers to reduce the number of duplicates (which can reach zero) in the network trading off with more latency.

Instead of sending the messages to mesh peers right away, it tosses a coin to decide whether to send it lazily or eagerly.

If it decides to send eagerly, it just forwards the message right away.

If it decides to send lazily, it sends IANNOUNCE instead and waits for INEED before sending the actual messages.

Notice that if the probability is configured to be 1, it guarantees that each node will receive exactly one copy of messages, which means no duplicates.

---

Authored by: @ppopth, @nisdas, @chirag-parmar

I made this PR as a draft first just to gain some visibility. We need to do simulations and further analysis to compare it with Gossipsub v1.2

Our next step would be to implement it in go-libp2p-pubsub and do simulations

## Comments

### vyzo (2024-12-14T21:59:35Z)

In general I like the direction of where this is going.

However, it begs the question: Do we need the new control messages? We _could_ do it by reusing IHAVE/IWANT.

### ufarooqstatus (2024-12-16T08:42:06Z)

IMO, we may need to consider a few issues related to the duplicate-count problem in GossipSub:
1) Typically, a peer is unaware that it is already receiving a message and may generate MANY IWANT requests (GossipSub v1.1 allows that). 
2) The same applies to IDONTWANT messages. A peer already receiving a message can only send IDONTWANTs once it finishes downloading that message. During this window (usually several hundred milliseconds), other mesh peers start relaying to that peer.  

The same can happen to INEED messages. A peer is already downloading a message, and it sends another INEED request.

### haxxpop (2024-12-16T10:01:15Z)

> The same can happen to INEED messages. A peer is already downloading a message, and it sends another INEED request.

I would like to note that this can happen only when `D_announce` < `D` (allowing some eager forwarding).

If `D_announce = D` (every forwarding is lazy), if I'm already downloading a message and I'm about to send another INEED, it means that I'm about to send INEED because the timeout occurs for the peer sending me the message, so that peer is deemed misbehaving.

### haxxpop (2024-12-16T10:04:32Z)

> Do we need the new control messages? We _could_ do it by reusing IHAVE/IWANT.

We have thought about that and we thought that
1. the logic of IANNOUNCE/INEED is very different from IHAVE/IWANT. (potential penalty for not sending the message after receiving INEED)
2. IANNOUNCE/INEED is supposed to contain only 1 msg id rather than a list
3. It's easier to distinguish between the two.

### ufarooqstatus (2024-12-16T10:17:05Z)

> If `D_announce = D` (every forwarding is lazy), if I'm already downloading a message and I'm about to send another INEED, it means that I'm about to send INEED because the timeout occurs for the peer sending me the message, so that peer is deemed misbehaving.

It depends on the message size and situation:
Early receivers will get around 'D' INEED and many IWANT requests. 
If a peer tries to respond to all these requests for a large message, it might miss the 400ms deadline. Perhaps the deadline can be inferred from the message size.


### nisdas (2024-12-16T10:34:29Z)

@ufarooqstatus 
> The same can happen to INEED messages. A peer is already downloading a message, and it sends another INEED request.

We would queue the multiple announcements we receive and only send `INEED` messages one peer at a time. In the event the first peer was unable to send us the full message within the `timeout` , we would then send the `INEED` to the next peer who sent us the announcement and so on. 

> After the router sends INEED, it will time out if it doesn't receive the message back in time, as indicated by timeout. If the timeout happens, the router will pop acache[msgid] send INEED to the next peer. If it still times out, keep going with next peers until the cache runs out of peers.

### haxxpop (2024-12-16T11:53:20Z)

> it might miss the 400ms deadline. Perhaps the deadline can be inferred from the message size.

Yeah, you have to configure the timeout carefully.

### ufarooqstatus (2024-12-16T14:18:28Z)

> We would queue the multiple announcements we receive and only send `INEED` messages one peer at a time. In the event the first peer was unable to send us the full message within the `timeout` , we would then send the `INEED` to the next peer who sent us the announcement and so on.

Yes, the peer responding to 'INEEDs+IWANTs' can get overwhelmed, and may require much higher time for responding to these requests (depending on the message size).

### vyzo (2024-12-16T16:07:31Z)

Another thing we could consider is the size of the messages; maybe small messages should always be eagerly forwarded and large messages could be just announced.

### nisdas (2024-12-17T04:34:18Z)

> Yes, the peer responding to 'INEEDs+IWANTs' can get overwhelmed, and may require much higher time for responding to these requests (depending on the message size).

Responding to `INEED` would be bounded by your degree, so we would only be providing data to our mesh peers that is actually useful for them. Currently we eagerly forward them anyway, so in the worst case where you have your mesh responding with the highest amount of `INEED` messages (`D`) , which is the status quo right for every message forwarded as of gossipsub v1.2 .  

### AgeManning (2025-03-20T07:35:31Z)

Hi all. 
I've been chatting with various parties. In the interest of moving forward, I wanted to compile some reservations I've had about this PR and context as to why I've proposed an intermediate step (#664)

As an overview, I like the idea of reducing the eagerly sent messages in the mesh. I'm in favor of anything that improves the gossipsub protocol. However it is hard to tell what improves the protocol and what doesn't. Simulations often fall short of real world networks (we saw this with the recent IDONTWANT addition).

Here are some small reservations I have about this specific PR:

- **Extra Control Messages** - I think we can achieve the same result without the extra control messages. I think we can use the IHAVE/IWANT system. In which case, I dont see the need for a major version bump, this could be minor version bump as ultimately the only thing we would be changing is just a probablistic parameter that sends the message or sends an IHAVE when forwarding.
- **Gossipsub 1.1 Scoring** - I think we change gossipsub 1.1 scoring. The first message delivery factor and the mesh_deliveries parameter expects timely messages sent by mesh peers. I think these won't work as expected for peers that send IANNOUNCE messages rather than the message itself. 

The main concern I have around this PR is the actual benefits we will see. This PR adds `d_announce` which if set to 0, gives us current gossipsub, and when set to `d_high` (The current PR says at most `D`, but I think it should say at most `d_high`.) gives us maximal bandwidth saving, but large latency (adds 1 RTT to every message hop). 

In terms of latency, adding a RTT should be strictly worse than just sending the message. As this PR says
> which reduces the number of duplicates lower or to zero trading off with more latency

I've seen simulations where this works in a congested network. When the network is not congested, this strategy is strictly worse (for message latency). As @nisdas  points out (https://ethresear.ch/t/doubling-the-blob-count-with-gossipsub-v2-0/21893/6):
> We re-ran simulations with much lower message sizes. The first 3 charts show the message arrival times with a size of 1kb. As it can be seen here D_announce=0 has significantly lower latency vs D_announce=8. It takes roughly a fourth of the time to reach the whole network compared to D_announce=8 . It does show in the absence of congestion, only pushing is strictly better.

It probably should be made clear that this PR and the `d_announce` parameter works favorably in congested networks, but potentially negatively (at least in terms of latency) in non congested networks.

More specific to Ethereum (where the motivation of this PR originates), there are some topics where we do want to trade latency for bandwidth, which this PR was specifically tested for (the PeerDAS topics). But there are others were we probably don't, i.e the block topic. If we set `d_announce` to something non-zero that favours a congested network, it may increase the block latency on the block topic, which (depending on timing) may not be congested.

I don't want to be the person who brings up issues and delays progress on innovative research (i.e this PR). So to solve the reservations I've listed here, I've proposed an intermediate step in (#664). 

I think it can help by:
- Decoupling this proposal from applying to all topics - This would allow us to use it for PeerDAS topic, without effecting the block topic (for example). 
- If it works for congested networks but performs worse for non-congested topics - It can be applied in those situations specifically.
- We can revert/remove/change the design parameters of this more easily if it doesn't work as we expect on real world networks (as was the case for IDONTWANT)




### vladimir-ea (2026-08-27T15:27:42Z)

> We re-ran simulations with much lower message sizes. The first 3 charts show the message arrival times with a size of 1kb. As it can be seen here D_announce=0 has significantly lower latency vs D_announce=8. It takes roughly a fourth of the time to reach the whole network compared to D_announce=8 . It does show in the absence of congestion, only pushing is strictly better.

surely there is never any point sending `IANNOUNCE` for a message less than MTU size (such as a single attestation)? 


## Reviews




---

## Spec text at PR head: spec-653-pubsub_gossipsub_gossipsub-v2.0.md

````
# gossipsub v2.0: Lower or zero duplicates by lazy mesh propagation

| Lifecycle Stage | Maturity       | Status | Latest Revision |
|-----------------|----------------|--------|-----------------|
| 1A              | Working Draft  | Active | r0, 2024-12-13  |

Authors: [@ppopth], [@nisdas], [@chirag-parmar]

[@ppopth]: https://github.com/ppopth
[@nisdas]: https://github.com/nisdas
[@chirag-parmar]: https://github.com/chirag-parmar

See the [lifecycle document][lifecycle-spec] for context about the maturity level and spec status.

[lifecycle-spec]: https://github.com/libp2p/specs/blob/master/00-framework-01-spec-lifecycle.md

---

## Overview

This document specifies extensions to [gossipsub v1.2](gossipsub-v1.2.md) intended to allow lazy propagation to mesh peers to reduce the number of duplicates (which can reach zero) in the network trading off with more latency.

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

- [Background](#background)
  - [Problem With Previous Versions](#problem-with-previous-versions)
- [Enter Gossipsub v2.0](#enter-gossipsub-v20)
- [Protocol extensions](#protocol-extensions)
  - [Parameters](#parameters)
  - [Router State](#router-state)
  - [Control Messages](#control-messages)
    - [IANNOUNCE](#iannounce)
    - [INEED](#ineed)
  - [Message Processing](#message-processing)
  - [Message Publishing](#message-publishing)
  - [Protobuf](#protobuf)
- [Future Improvements](#future-improvements)

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Background

Before diving into the motivations for gossipsub v2.0, we can look at gossipsub as of v1.2 to understand how it works.

Gossipsub is a pubsub protocol over lib2p which is based on randomized topic meshes. The general message propagation strategy is to broadcast any message to a subset of its peers. This subset is referred to as the 'mesh'. By controlling the outbound degree of each peer you are also able to control the amplification factor in the network.

By selecting a high enough degree you can achieve a robust network with minimum latency. This allows messages to be dispersed resiliently across a network in a short amount of time.

The mesh that is selected is random and is constantly maintained via gossip control messages to ensure that the quality of peers stays consistent and doesn't deteriorate. Gossip Metadata is emitted during every heartbeat to allow peers who might have missed certain messages due to downstream message loss to be able to recover and retrieve them.

Each peer has a memory of all seen messages in the network over a period of time. This allows nodes to drop duplicates and prevents them from being further disseminated. Also having memory of messages which were propagated allows peers to make scoring decisions on their mesh peers. This allows them to prune lousy peers from the mesh and graft new ones in.

### Problem With Previous Versions

As demonstrated above gossipsub has some very desirable characteristics as a pubsub protocol. However, while you have a resilient network with minimal latency (assuming a high enough degree), Gossipsub as of its current design brings about a high level of amplification.

The tradeoff of the current design is if a network requires messages to be propagated with minimal latency it requires a large amount of amplification. This is problematic in networks which need to propagate large messages, as the amplification done is significant. If many of these large messages start being propagated in a network it would affect the general decentralization and scalability of the network.

For networks such as those Gossipsub v1.2 introduced a new control message called `IDONTWANT`. This control message allows a peer to tell its mesh peers not to propagate a message matching a particular message ID. The main goal of this is to prevent duplicates from being sent and reduce amplification in the network as a whole.

While this does help in reducing duplicates it ultimately relies on remote peers being able to act on the control message in time. If they do not, the message still ends up being forwarded wasting bandwidth on both the sender and the receiver. So how can we improve on this?

## Enter Gossipsub v2.0

Gossipsub v2.0 is an extension to gossipsub v1.2 which reduces the number of duplicates lower or to zero trading off with more latency.

In this extension, instead of sending the messages right away to mesh peers, you send `IANNOUNCE` to them instead and see if they are interested in the message or not. If they are, they can send `INEED`.

After sending `INEED` to mesh peers, if there is no response after some timeout, you send `INEED` to another peer that sent you `IANNOUNCE` earliest. If you still get no response, keep going on.

By doing this, you are guaranteed that you will receive only one copy of messages. However you may need to send the message more than once to your mesh peers which is bound by the degree. Unless you are the publisher or very close to the publisher, you are expected to send only one copy anyway.

The benefits of doing this are numerous, a few of having zero duplicates are listed below:
- In congested networks which have peers with lower bandwidth, reducing the number of duplicates to zero actually improves latency as only one copy of the message passes through each peer.
- The mesh degree can be increased greatly without affecting decentralization. The main reason the degree is bounded was to make sure that bandwidth requirements are maintainable. Since we now have zero duplicates via each link, you can have a message propagated with even less latency (fewer hops are required with a higher degree).

## Protocol extensions

### Parameters

The extensions that make up gossipsub v2.0 introduce several new application configurable parameters. This section summarizes all the new parameters along with a brief description.

The following parameters apply globally:

| Parameter    | Purpose                                                                                    | Reasonable Default |
|--------------|--------------------------------------------------------------------------------------------|--------------------|
| `timeout`    | Timeout for `INEED` messages                                                               | 400 milliseconds   |
| `D_announce` | Desired number of times a message is sent lazily to the mesh. Must be at most equal to `D` | 4                  |


### Router State

We keep an announce cache (or `acache`), which is a collection of queues indexed by messaged IDs. Items in the queues are peer IDs of mesh peers ordered by who sent `IANNOUNCE` with such message id earliest. The purpose of these queues is to know who to send `INEED` first.

### Control Messages

This extension has two new control messages: `IANNOUNCE` and `INEED`.

For details on how gossipsub routers respond to the new control messages, see [Message Processing](#message-processing).

#### IANNOUNCE

The `IANNOUNCE` message is sometimes sent to mesh peers, when the local router receives a new message. It provides the remote peer with a single message id of the message that was recently seen by the local router.

#### INEED

The `INEED` message requests the full content of a single message whose id was announced by a remote peer in an `IANNOUNCE` message.

### Message Processing

Upon receiving a message, the router will first process and validate the message payload as usual.

If the received message has a different message id to the one announced this would be a malicious action by the peer. In future versions of gossipsub v2.x, the peer is penalized and pruned from the mesh or banned completely.

If the message has not been previously seen, it clears `acache[msgid]` to prevent sending any more `INEED`. We recommend to clear it before the validation so that we can prevent sending more `INEED` early.

If the message is valid and has not been previously seen, for each mesh peer to which the router wants to forward the message, it will toss a coin to decide whether to forward the message eagerly or lazily. The probability of forwarding lazily is determined by `D_announce/D`.

- If the router decides to forward the message eagerly, it will just forward the full message to that mesh peer.
- If the router decides to forward the message lazily, it will send `IANNOUNCE` with the message id attached instead to tell them that it just receives a new message. If they want the full content of the message, they should send `INEED` back.

After processing the message payload, the router will process the new control messages as follows:

- Upon receiving `IANNOUNCE`, the router checks the [`seen` cache][seen-cache] to see if it has been seen or not. If not, it adds the sending peer to `acache[msgid]`, where `msgid` is the one attached to `IANNOUNCE`. If `acache[msgid]` was previously empty, the router pops `acache[msgid]` and sends `INEED` to that peer immediately.

  After the router sends `INEED`, it will time out if it doesn't receive the message back in time, as indicated by `timeout`. If the timeout happens, the router will pop `acache[msgid]` and send `INEED` to the next peer. If it still times out, keep going with next peers until the cache runs out of peers.

  Notice that timeouts can delay receiving the message. It's worth noting that timeouts are rare, since the peer just sent the router `IANNOUNCE` so it means the network condition is already good and the peer should be able to send the actual message without problems.

  In gossipsub v2.1, we plan to penalize peers that don't send the message in time.

  Since handling `IANNOUNCE` can delay receiving messages, the router must handle only `IANNOUNCE` sent from trustworthy peers, i.e. mesh peers and [explicit peers][explicit-peering].

- Upon receiving `INEED` after sending `IANNOUNCE`, the router must send the full content back without an option to decline. Otherwise it will be deemed misbehaving.

Apart from forwarding received messages, the router can of course publish messages on its own behalf. This is very similar to forwarding received messages. It also has to toss a coin to decide whether to send the message eagerly or lazily.

[explicit-peering]: ../gossipsub/gossipsub-v1.1.md#explicit-peering-agreements
[seen-cache]: ../gossipsub/gossipsub-v1.0.md#message-cache

### Message Publishing

For message publishing, as long as `D_announce` is less than `D`, full messages are published to our mesh peers. There is no advantage to lazy mesh
propagation as none of the peers have seen the message before. In the event `D_announce` is equivalent to `D` we disable publishing the full message as 
the message originator is trivially identifiable if message propagation is completely announcement based. 

In case of flood publishing, it's possible that the publisher is gonna send the message to peers other than mesh peers and [explicit peers][explicit-peering]. In which case, the publisher must send the message eagerly without tossing a coin.

In case of publishing using fanout peers, just send the message eagerly.

### Protobuf

The protobuf messages are identical to those specified in the [gossipsub v1.2.0 specification](https://github.com/libp2p/specs/blob/master/pubsub/gossipsub/gossipsub-v1.2.md) with the following control message modifications:

```protobuf
message RPC {
    // ... see definition in the gossipsub specification
}

message ControlMessage {
    // messages from v1.2
    repeated ControlIAnnounce iannounce = 6;
    repeated ControlINeed ineed = 7;
}

message ControlIAnnounce {
    optional string topicID = 1;
    optional bytes messageID = 2;
}

message ControlINeed {
    optional bytes messageID = 2;
}
```

## Future Improvements

- Penalize peers that don't send the message in time, after sending `INEED`.
- Let publishers just send the full content of messages to mesh peers, rather than `IANNOUNCE`, because no one has really seen the message before. This saves one RTT, but it will kill anonymity so we are not sure yet to do it.
````
