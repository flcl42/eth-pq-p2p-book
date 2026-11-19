# [GossipSub 1.2] IDONTWANT control message

URL: https://github.com/libp2p/specs/pull/548
State: closed
Author: Nashatyrev
Created: 2023-05-30T06:51:06Z
Closed: 2024-05-15T15:25:18Z
PR merged: 2024-05-15T15:25:18Z

## Body

This PR introduces a new GossipSub version `1.2`

Co-authored with @Menduist 

## New messages 

The new `IDONTWANT` control message is added which notifies mesh peers to suspend sending back the full publish message based on its `messageId`

## Simulation results 

Various simulations demonstrated ~30% traffic reduction and ~3-5% message delivery latency reduction

- @Menduist results involving the full TCP stack(the feature is named `choke` there) : https://hackmd.io/X1DoBHtYTtuGqYg0qK4zJw#4---BBR
- @Nashatyrev results (short cutting TCP stack): https://docs.google.com/spreadsheets/d/15tbZHBbWZmsDIY_xm9swNe9A2pcQ-gp4yE42iGDCJB4/edit#gid=1815594575

## Related work

Relates to #413

## Comments

### vyzo 2023-05-30T07:42:34Z

That seems very reasonable; I like `IDONTWANT` more for the name.

@AgeManning any thoughts?

### vyzo 2023-05-30T07:51:41Z

Actually, this might make some sense to implement with `IHAVE`, assuming we keep track of peer IHAVEs and avoid sending those messages to the peer.

However, this will conflate with heartbeat generated IHAVEs.
So overall, i think it is better to implement with an `IDONTWANT` message.

We can also effect some positive scoring on this action (if it pertains to messages we have seen or see shortly after)

Another consideration: if we sending the message to the peer already, would that be useful?
It is kind  of implicit.

PS:
@Nashatyrev do you want to join our episub group in telegram?

### vyzo 2023-05-30T08:44:11Z

Thinking a bit more about this, I am not entirely convinved we need any of this.

We can simply start keep tracking messages we have received from  a mesh peer recently; if they have send us a message, we should supress it. Otherwise we just send the message and the IDONTWANT is implicit/redundant.

### Menduist 2023-05-30T08:48:23Z

@vyzo the DONTSEND becomes useful when the messages get big enough that it actually takes time to transmit them

ie, a 0.5mb message over a 25mbps line will take 160ms to be sent to 8 peers, so sending a small DONTSEND before sending the full message gives us 160 ms more to avoid duplicates
Also, when more sophisticated relaying technique are used (for instance, sending to one peer after the other), this becomes even more useful

### vyzo 2023-05-30T08:50:33Z

Ok, fair enough.
We should still do the supress thing however, for interacting with older peers.

### Nashatyrev 2023-05-30T09:08:31Z

> Actually, this might make some sense to implement with `IHAVE`, assuming we keep track of peer IHAVEs and avoid sending those messages to the peer.
> 
> However, this will conflate with heartbeat generated IHAVEs. So overall, i think it is better to implement with an `IDONTWANT` message.

Yes, we discussed that option, and came to agreement that those messages have slightly different semantics which might make the difference under some conditions. For example a peer may send `IDONTWANT` prior to message validation which would be different from `IHAVE` as the message may appear to be invalid finally. 

>  I like IDONTWANT more for the name.

Yes I'm voting for `IDONTWANT` too 👍 

> Another consideration: if we sending the message to the peer already, would that be useful?

Yes, the basic strategy would be to broadcast corresponding `IDONTWANT` prior to broadcasting the message 



### vyzo 2023-05-30T13:53:54Z

@Menduist @mkalinin note the existence of the episub working group in telegram; our little Lair is open, reach out to me in Telegram if you want to join.

### arnetheduck 2023-06-01T09:06:36Z

> Ok, fair enough. 

for context, here are two scenarios we're addressing with this upgrade, for large messages in particular:

* https://github.com/status-im/nim-libp2p/issues/850
* https://github.com/status-im/nim-libp2p/issues/859

### haxxpop 2023-06-26T17:37:59Z

@vyzo Can I also join the episub group? FYI, I am the network person of the EF research and have been working with @Nashatyrev, @Menduist, and others.

### vyzo 2023-06-26T18:39:16Z

Of course! Reach out on telegram to add you.

### vyzo 2023-07-14T18:37:08Z

Let's target this to #560

### Nashatyrev 2023-09-07T12:22:00Z

Guys, what do you think about merging this proposal? 

### vyzo 2023-09-07T12:36:32Z

I think we are pretty much good here, but we should put some more structure to base pr first.

I'll try to get to that this weekend.

### arnetheduck 2023-11-17T14:24:00Z

Ping :) This message is interesting for the upcoming ethereum hard fork.

### djrtwo 2023-12-14T14:25:43Z

Looks good to me!

### AgeManning 2024-04-15T01:13:15Z

Hey all. 

We are very interested in testing this. What are our thoughts on merging this. We can do a future PR to handle scoring, or leave it up to implementors to handle their own dos prevention strategies. 

We want to start testing on live networks using the 1.2 protocol id. My concern is that if we do this, without this PR being merged and someone decides to change the protobuf, we will have then polluted the protocol-id space with an incompatible version. 

We will go with a `-beta` in the meantime, however it would be good to merge down to get some consensus. 

### arnetheduck 2024-05-01T06:22:14Z

fwiw, nimbus/nim-libp2p has implemented this as an extension to 1.1: https://github.com/vacp2p/nim-libp2p/blob/2b5319622c997ce1c80bc62c863e30f3349ee0d7/libp2p/protocols/pubsub/gossipsub/behavior.nim#L266 - it would indeed be nice to get this merged and properly give it a version number

### vyzo 2024-08-16T15:17:40Z

The go implementation in https://github.com/libp2p/go-libp2p-pubsub/pull/553 has merged.
