# libp2p/specs PR #732 "waggle: initial version" - all comments

Fetched 2026-11-27 via gh api. Head 9328b68f8375c54dbe197e1814014a9c916ca5a4.

## Issue comments

### Nashatyrev (2026-08-26T11:12:03Z)

To build some intuition for the proposal, could we walk through the degenerate case of an object consisting of a single piece?

As I read it, after the initial publication fanout, a peer does not forward the piece to another peer until it has metadata indicating that peer is missing it. Instead, it first disseminates its current object metadata in a FloodSub-like manner to progressively establish those views. Once such metadata exists, the piece can be selectively pushed to peers known to be missing it.
Is that the intended model?

### richard-ramos (2026-11-05T18:29:04Z)

> @Nashatyrev:
> To build some intuition for the proposal, could we walk through the degenerate case of an object consisting of a single piece?
> As I read it, after the initial publication fanout, a peer does not forward the piece to another peer until it has metadata indicating that peer is missing it. Instead, it first disseminates its current object metadata in a FloodSub-like manner to progressively establish those views. Once such metadata exists, the piece can be selectively pushed to peers known to be missing it. Is that the intended model?

I have also a related question about receiving metadata for an unknown object. In my implementation, i pass this to the application which can publish some app specific metadata indicating that it has no pieces of the object, and without that step, the exchange may not progress.

It would be useful to describe the expected sequence. Is it something like this?: *A* advertises an object, *B* responds with metadata indicating that it has no pieces for that object, and *A* sends the missing pieces? To be more specific, what steps are required by the protocol and which are the responsability of the application using waggle?

## Reviews

### dknopik COMMENTED (2026-08-06T15:36:51Z) commit f2cb3d2 id 4875242817



### jxs COMMENTED (2026-08-06T21:58:29Z) commit f2cb3d2 id 4878414399



### jxs COMMENTED (2026-08-06T22:01:38Z) commit f2cb3d2 id 4878426968



### jxs COMMENTED (2026-08-06T22:03:23Z) commit f2cb3d2 id 4878433664



### jxs COMMENTED (2026-08-06T22:05:21Z) commit f2cb3d2 id 4878441294



### dknopik COMMENTED (2026-08-07T11:11:50Z) commit 9328b68 id 4882328425



### cortze COMMENTED (2026-08-11T11:58:16Z) commit 9328b68 id 4905943005



### sukunrt COMMENTED (2026-09-18T12:38:51Z) commit 9328b68 id 5247848092



### richard-ramos COMMENTED (2026-11-05T18:20:25Z) commit 9328b68 id 5789844812



### richard-ramos COMMENTED (2026-11-05T18:38:36Z) commit f2cb3d2 id 5790093535



### richard-ramos COMMENTED (2026-11-05T18:52:42Z) commit f2cb3d2 id 5790301736



### richard-ramos COMMENTED (2026-11-05T19:46:56Z) commit 9328b68 id 5790815411



### gmelodie COMMENTED (2026-11-05T22:25:04Z) commit 9328b68 id 5792802127

Overall I think you could use more enumerations and itemizes to make the text clearer, there are a couple places where it feels like itemizes/enumerations were just collapsed into a paragraph.

### dknopik COMMENTED (2026-11-11T06:54:23Z) commit 9328b68 id 5854932945



### dknopik COMMENTED (2026-11-11T07:01:14Z) commit 9328b68 id 5855006361



### dknopik COMMENTED (2026-11-11T07:03:33Z) commit 9328b68 id 5855033132



### dknopik COMMENTED (2026-11-11T07:13:21Z) commit 9328b68 id 5855115543



### dknopik COMMENTED (2026-11-11T07:13:55Z) commit 9328b68 id 5855120306



### jxs COMMENTED (2026-11-11T18:42:41Z) commit 9328b68 id 5863594938



### gmelodie COMMENTED (2026-11-16T13:01:36Z) commit 9328b68 id 5920375727



### gmelodie COMMENTED (2026-11-16T13:04:10Z) commit 9328b68 id 5920408880



### gmelodie COMMENTED (2026-11-16T13:10:13Z) commit 9328b68 id 5920488883



### jxs COMMENTED (2026-11-17T16:35:23Z) commit 9328b68 id 5942518020



### jxs COMMENTED (2026-11-17T16:35:59Z) commit 9328b68 id 5942528964



### gmelodie COMMENTED (2026-11-17T18:56:44Z) commit 9328b68 id 5944681353



### vladimir-ea COMMENTED (2026-11-25T11:25:50Z) commit 9328b68 id 6056753238



### jxs COMMENTED (2026-11-25T13:31:47Z) commit 9328b68 id 6058528999



### vladimir-ea COMMENTED (2026-11-25T14:03:50Z) commit 9328b68 id 6059044815



### jxs COMMENTED (2026-11-25T14:11:40Z) commit 9328b68 id 6059184339



### vladimir-ea COMMENTED (2026-11-25T17:25:39Z) commit 9328b68 id 6062030157



## Review comments (chronological)

### #3729279851 dknopik (2026-08-06T13:43:34Z) line 59 commit f2cb3d2 reply_to None review 4875242817

```
+To publish a piece, a node selects a random subset of its connected peers and transmits it to them. Upon receiving a previously unknown piece, a peer updates its local object view and begins propagating the piece through its own connected peers.
```

I think this should be "subset of peers subscribed to the piece's topic". I'd also not explicitly require that this subset is random, the application should choose the subset. Of course, the application may choose that subset randomly.

### #3729300726 dknopik (2026-08-06T13:46:19Z) line 63 commit f2cb3d2 reply_to None review 4875242817

```
+To discover additional dissemination opportunities, a peer also selects a random subset of connected peers for which it has no current metadata view and advertises its current object metadata to them. These exchanges allow peers to progressively discover missing pieces and establish additional synchronization relationships throughout the network.
```

again, subset of subscribed peers.

Also, I am unsure if this should be codified here. At the very least, there should be a MAY somewhere in here IMO.

### #3729326810 dknopik (2026-08-06T13:49:43Z) line 77 commit f2cb3d2 reply_to None review 4875242817

```
+The lifetime of cached object and piece state SHOULD be configurable by implementations and tunable by applications according to their resource constraints and dissemination requirements.
```

There should not be a waggle maintained object cache. Waggle can not by itself utilize such a cache, as all fields are opaque, so the caching should just be responsibility of the application,

### #3730180023 dknopik (2026-08-06T15:36:47Z) line 101 commit f2cb3d2 reply_to None review 4875242817

```
+}
```

As `TopicSubscription` is only sent exactly once, I'd omit this message definition

### #3732098597 jxs (2026-08-06T21:58:29Z) line 101 commit f2cb3d2 reply_to 3730180023 review 4878414399

```
+}
```

thanks Daniel, meanwhile updated the protobuf schema according to what we spoke

### #3732110808 jxs (2026-08-06T22:01:38Z) line 77 commit f2cb3d2 reply_to 3729326810 review 4878426968

```
+The lifetime of cached object and piece state SHOULD be configurable by implementations and tunable by applications according to their resource constraints and dissemination requirements.
```

the fields being opaque doesn't mean you can't store them as bytes as we do with partial messages cache, which compares and validate against new received pieces

### #3732117449 jxs (2026-08-06T22:03:23Z) line 59 commit f2cb3d2 reply_to 3729279851 review 4878433664

```
+To publish a piece, a node selects a random subset of its connected peers and transmits it to them. Upon receiving a previously unknown piece, a peer updates its local object view and begins propagating the piece through its own connected peers.
```

that's a great insight, agree and updated, thanks Daniel

### #3732124760 jxs (2026-08-06T22:05:21Z) line 63 commit f2cb3d2 reply_to 3729300726 review 4878441294

```
+To discover additional dissemination opportunities, a peer also selects a random subset of connected peers for which it has no current metadata view and advertises its current object metadata to them. These exchanges allow peers to progressively discover missing pieces and establish additional synchronization relationships throughout the network.
```

updated to remove the random reference. Why MAY? this is part of the dissemination, the protocol should guarantee that applications are able to in the limit flood the network so that a full dissemination is achieved.
If applications set the gossip factor to 0 this step is skipped 

### #3735341237 dknopik (2026-08-07T11:11:50Z) line 77 commit f2cb3d2 reply_to 3729326810 review 4882328425

```
+The lifetime of cached object and piece state SHOULD be configurable by implementations and tunable by applications according to their resource constraints and dissemination requirements.
```

such a general purpose cache might be very inefficient, depending on the object being disseminated. I'd just let the application manage it.

In the end, maybe this boils down to being an API question: Either a highly configurable and modifiable cache that lives in the waggle implementation, or letting this be the responsibility of the application. I lean towards the latter.


### #3757716026 cortze (2026-08-11T11:58:16Z) line 77 commit f2cb3d2 reply_to 3729326810 review 4905943005

```
+The lifetime of cached object and piece state SHOULD be configurable by implementations and tunable by applications according to their resource constraints and dissemination requirements.
```

From the application's perspective, I think you can always set a TTL or a timestamp deadline for each of the message types or topics.

If this is configurable per topic, I don't see the problem of the cache being directly at waggle.

### #4046781848 sukunrt (2026-09-18T12:38:51Z) line 50 commit 9328b68 reply_to None review 5247848092

```
+Topics define independent dissemination scopes within the network. To subscribe to a topic, a peer opens a new dedicated outbound stream with its connected peers and MUST include the topic it wishes to participate in. Each topic is carried on its own dedicated stream. A peer subscribing to multiple topics opens a separate stream for each topic.
```

How about an outbound stream for each side of the connection. 

Say peers A and B want to subscribe to topic X, peer A will open a outbound waggle stream for topic X and peer B will open an outbound waggle stream for topic X. The first stream would be read only for peer B and the second one would be read only for peer A. This would avoid simultaneous connect problems. 

### #4484288262 richard-ramos (2026-11-05T18:20:25Z) line 50 commit 9328b68 reply_to 4046781848 review 5789844812

```
+Topics define independent dissemination scopes within the network. To subscribe to a topic, a peer opens a new dedicated outbound stream with its connected peers and MUST include the topic it wishes to participate in. Each topic is carried on its own dedicated stream. A peer subscribing to multiple topics opens a separate stream for each topic.
```

While implementing the spec, ended up doing it like this: subscriber opens a stream and sends `TopicSubscription`. The remote peer then sends `ObjectPieces` back on that stream, so mutual exchange required a subscription in each direction...

Could we make the intended direction explicit in the spec? Probably would also help to clarify how duplicate subscriptions should be handled, and whether the subscription state belongs to a peer or a connection, and what state is cleared when a stream closes or the peer reconnects.

### #4484483752 richard-ramos (2026-11-05T18:38:36Z) line 63 commit f2cb3d2 reply_to 3729300726 review 5790093535

```
+To discover additional dissemination opportunities, a peer also selects a random subset of connected peers for which it has no current metadata view and advertises its current object metadata to them. These exchanges allow peers to progressively discover missing pieces and establish additional synchronization relationships throughout the network.
```

wrt full dissemination: if no new pieces are published and no further messages arrive, what causes dissemination to continue for peers that are still missing pieces?

i.e., a peer might subscribe after the initial publication, or a transmission may fail... in my nim implementation, i allow the application to republish unchanged state to retry. looking at the rust implementation, it seems that new subscriptions don't trigger dissemination of cached objects, and republishing unchanged state doesn't trigger another send either.

so how are late subscribers or failed transmissions supposed to be handled? does waggle retry on its own, or is the application expected to trigger retries?

### #4484640511 richard-ramos (2026-11-05T18:52:42Z) line 77 commit f2cb3d2 reply_to 3729326810 review 5790301736

```
+The lifetime of cached object and piece state SHOULD be configurable by implementations and tunable by applications according to their resource constraints and dissemination requirements.
```

i think who owns the cache can be an implementation choice, but what is not clear to me is what happens when a peer removes from the cache pieces it previously advertised? Does this mean that the peer will no longer participate in the dissemination for that object?

### #4485035615 richard-ramos (2026-11-05T19:28:06Z) line 91 commit 9328b68 reply_to None review 5790815411

```
+## Wire Format
```

It's probably a good idea to add something like this (similar to KadDHT):

```
All RPC messages sent over a stream are prefixed with the message length in bytes, encoded as an unsigned variable length integer as defined by the [multiformats unsigned-varint spec](https://github.com/multiformats/unsigned-varint).
```

And maybe specify  the message sequence
- `TopicSubscription` is the first message.
- `ObjectPieces` travels back to the stream opener.
- The subscriber sends no further messages after the subscription.
- Mutual delivery requires a separate subscription stream in each direction. (?)

### #4485046418 richard-ramos (2026-11-05T19:29:09Z) line 91 commit 9328b68 reply_to 4485035615 review 5790815411

```
+## Wire Format
```

Perhaps it also makes sense to indicate what should the receiver do with malformed messages or missing fields (i.e. reset the stream)

### #4485081146 richard-ramos (2026-11-05T19:32:25Z) line 61 commit 9328b68 reply_to None review 5790815411

```
+The receiving peer uses the metadata it maintains about remote peers to identify peers that are known to be missing the received piece. The peer then transmits the piece to those peers, allowing dissemination to leverage existing knowledge of incomplete views. In addition, the peer advertises its updated metadata to peers that maintain a view of its state, allowing them to track the newly available piece.
```

when should we consider a remote peer to have a piece? currently in my nim implementation, i update the estimated remote state when a message enters the send queue to avoid duplicate sends, but that doesn't mean the peer actually received or accepted it.

Also, how should failed transmissions or rejected pieces be handled?

### #4485148252 richard-ramos (2026-11-05T19:38:33Z) line 73 commit f2cb3d2 reply_to None review 5790815411

```
+Applications are responsible for defining the representation and interpretation of piece metadata, including how pieces are tracked and how objects are reconstructed.
```

is the application also responsible for validating and storing received pieces before they can be disseminated to other peers? (i guess for the storage it would depend whether the app provides a cache or if it is part of waggle implementation itself)

### #4486621017 gmelodie (2026-11-05T22:04:51Z) line 38 commit 9328b68 reply_to None review 5792802127

```
+The libp2p pubsub protocols have been evolving to meet the demands of their users. However, an increasingly common pattern across many applications remains poorly supported: the dissemination of incrementally reconstructed objects. Whether a large payload is deliberately split into smaller pieces for transmission or different nodes initially possess different pieces of the same application-defined object, each node begins with only partial information, and the goal is for all nodes to exchange pieces until they converge on the complete content.
```

nit (?): do we really need this part? I think I personally would trim it completely or maybe at least 
```suggestion
Whether a large payload is deliberately split into smaller pieces for transmission or different nodes initially possess different pieces of the same application-defined object, each node begins with only partial information, and the goal is for all nodes to exchange pieces until they converge on the complete content.
```

### #4486661104 gmelodie (2026-11-05T22:09:19Z) line 42 commit 9328b68 reply_to None review 5792802127

```
+This complexity is compounded by years of accumulated legacy. Extensions must coexist with features that are either application-specific or of limited practical use, while core mechanisms such as scoring tightly couple application-level trust decisions with the network layer. More recent efforts to address limitations, such as head-of-line blocking through topic streams, further increase the amount of protocol machinery that new extensions must accommodate.
```

nit again: I would remove this
```suggestion
```

### #4486668359 gmelodie (2026-11-05T22:10:09Z) line 44 commit 9328b68 reply_to None review 5792802127

```
+Rather than continuing to layer functionality onto a protocol whose abstractions are fundamentally message-centric, we argue that a broad class of dissemination problems is better served by a model that treats partial views as first-class objects. Instead of assuming that peers exchange complete messages, this model views communication as the progressive exchange of constituent pieces that allow nodes to converge on an application-defined object. These pieces need not correspond to literal fragments of the original object; they may represent independently transferable information that contributes to reconstruction. In file distribution, these pieces may be chunks of the original file or erasure-coded shards generated to improve dissemination efficiency; in attestation propagation, they are validator attestations that collectively form the attestation set for a slot. By treating partial views as first-class objects, routing, scheduling, validation, and flow control can operate directly on incremental reconstruction and exchange of metadata, instead of emulating it through complete-message semantics. This approach is necessarily incompatible with Gossipsub's message-centric model, but supports a broader class of peer-to-peer dissemination problems.
```

nit: less "opinion"
```suggestion
Instead of assuming that peers exchange complete messages, this model views communication as the progressive exchange of constituent pieces that allow nodes to converge on an application-defined object. These pieces need not correspond to literal fragments of the original object; they may represent independently transferable information that contributes to reconstruction. In file distribution, these pieces may be chunks of the original file or erasure-coded shards generated to improve dissemination efficiency; in attestation propagation, they are validator attestations that collectively form the attestation set for a slot. By treating partial views as first-class objects, routing, scheduling, validation, and flow control can operate directly on incremental reconstruction and exchange of metadata, instead of emulating it through complete-message semantics. This approach is incompatible with Gossipsub's message-centric model, but supports a broader class of peer-to-peer dissemination problems.
```

### #4486702148 gmelodie (2026-11-05T22:14:06Z) line 50 commit 9328b68 reply_to None review 5792802127

```
+Topics define independent dissemination scopes within the network. To subscribe to a topic, a peer opens a new dedicated outbound stream with its connected peers and MUST include the topic it wishes to participate in. Each topic is carried on its own dedicated stream. A peer subscribing to multiple topics opens a separate stream for each topic.
```

question: So the topic here is exactly like gossipsub? if so we could just say that and refer people to a gossipsub spec doc

### #4486730919 gmelodie (2026-11-05T22:17:29Z) line 61 commit 9328b68 reply_to None review 5792802127

```
+The receiving peer uses the metadata it maintains about remote peers to identify peers that are known to be missing the received piece. The peer then transmits the piece to those peers, allowing dissemination to leverage existing knowledge of incomplete views. In addition, the peer advertises its updated metadata to peers that maintain a view of its state, allowing them to track the newly available piece.
```

Nit maybe this could be an enumerate:

```
To publish a piece, a node:
1. selects a subset of peers
2. sends pieces to them (maybe a bit more detail?)
```

same for receiving

### #4486751291 gmelodie (2026-11-05T22:19:44Z) line 61 commit 9328b68 reply_to 4485081146 review 5792802127

```
+The receiving peer uses the metadata it maintains about remote peers to identify peers that are known to be missing the received piece. The peer then transmits the piece to those peers, allowing dissemination to leverage existing knowledge of incomplete views. In addition, the peer advertises its updated metadata to peers that maintain a view of its state, allowing them to track the newly available piece.
```

This part seems very vague to me i.e. what richard asked plus:
- upon receiving a piece, are you required to send to all your connected peers?
- how does peer choose/find peers to connect to?
- how is the "updated metadata" defined exactly?
- how does this model of discovery guarantee that, given a peer in one side of the network looking for a piece, and another on the other side with the piece, that the peer will find the piece? does it guarantee it? if not, is that ok for this spec? 

### #4486773754 gmelodie (2026-11-05T22:22:20Z) line 77 commit 9328b68 reply_to None review 5792802127

```
+The lifetime of cached object and piece state SHOULD be configurable by implementations and tunable by applications according to their resource constraints and dissemination requirements.
```

I don't think this should be spec'd? I mean, it's not really required for the protocol to work, so seems like it should be an implementation orientation at best

### #4486783770 gmelodie (2026-11-05T22:23:29Z) line 81 commit 9328b68 reply_to None review 5792802127

```
+Peer discovery is outside the scope of this protocol. The protocol assumes that peers have an existing set of connected peers with which they can exchange subscriptions, metadata, and object pieces.
```

This clears one of my previous questions, but it feels to me that `piece discovery` is a fairly important part of the protocol (i.e. if i want a file, how to find all of its pieces, what to do if we can't find it, how to reduce cases where we don't find it, how long to look for it, when to tell if it's "enough" effort to find it)

### #4534862488 dknopik (2026-11-11T06:54:23Z) line 77 commit f2cb3d2 reply_to 3729326810 review 5854932945

```
+The lifetime of cached object and piece state SHOULD be configurable by implementations and tunable by applications according to their resource constraints and dissemination requirements.
```

>what happens when a peer removes from the cache pieces it previously advertised?


that is application defined. if the waggle impl owns the cache, it should be sufficiently configurable (e.g. dynamic TTLs, insertion criteria, tombstone entries) to avoid repeated work 

### #4534913631 dknopik (2026-11-11T07:01:14Z) line 63 commit f2cb3d2 reply_to 3729300726 review 5855006361

```
+To discover additional dissemination opportunities, a peer also selects a random subset of connected peers for which it has no current metadata view and advertises its current object metadata to them. These exchanges allow peers to progressively discover missing pieces and establish additional synchronization relationships throughout the network.
```

>what causes dissemination to continue for peers that are still missing pieces? 

that is application defined, but usually a request mechanism (e.g. a request field in the metadata) makes sense.

>does waggle retry on its own

"on its own" is kind of impossible, as waggle will always need some kind of judgement from the application which pieces to push, including the scenarios you described

### #4534934280 dknopik (2026-11-11T07:03:32Z) line 50 commit 9328b68 reply_to 4046781848 review 5855033132

```
+Topics define independent dissemination scopes within the network. To subscribe to a topic, a peer opens a new dedicated outbound stream with its connected peers and MUST include the topic it wishes to participate in. Each topic is carried on its own dedicated stream. A peer subscribing to multiple topics opens a separate stream for each topic.
```

>clarify how duplicate subscriptions should be handled

duplicate streams per connection are closed

>subscription state belongs to a peer or a connection

while waggle should associate a subscription to a connection, the application is of course free to keep state and make decisions on a per peer basis

>what state is cleared when a stream closes or the peer reconnects

that is defined by the application


### #4534998812 dknopik (2026-11-11T07:13:21Z) line 73 commit f2cb3d2 reply_to 4485148252 review 5855115543

```
+Applications are responsible for defining the representation and interpretation of piece metadata, including how pieces are tracked and how objects are reconstructed.
```

pieces should be validated by the application before being passed on in almost all cases, unless you are in some authenticated scenario where you trust a peer

while storing pieces can be done by waggle implementation, I personally dislike it, as certain applications can make programming around that very inelegant

keep in mind that a piece is not required to be a literal byte chunk that is required to be kept at all times of the dissemination. e.g. in some use cases some chunks could be aggregated to form a "larger" chunk, e.g. bls signature aggregation or some other computation. 

### #4535002494 dknopik (2026-11-11T07:13:55Z) line 61 commit 9328b68 reply_to 4485081146 review 5855120306

```
+The receiving peer uses the metadata it maintains about remote peers to identify peers that are known to be missing the received piece. The peer then transmits the piece to those peers, allowing dissemination to leverage existing knowledge of incomplete views. In addition, the peer advertises its updated metadata to peers that maintain a view of its state, allowing them to track the newly available piece.
```

all of this is application defined

### #4541753277 jxs (2026-11-11T18:27:29Z) line 42 commit 9328b68 reply_to 4486661104 review 5863594938

```
+This complexity is compounded by years of accumulated legacy. Extensions must coexist with features that are either application-specific or of limited practical use, while core mechanisms such as scoring tightly couple application-level trust decisions with the network layer. More recent efforts to address limitations, such as head-of-line blocking through topic streams, further increase the amount of protocol machinery that new extensions must accommodate.
```

same as above, why?

### #4541775957 jxs (2026-11-11T18:29:50Z) line 38 commit 9328b68 reply_to 4486621017 review 5863594938

```
+The libp2p pubsub protocols have been evolving to meet the demands of their users. However, an increasingly common pattern across many applications remains poorly supported: the dissemination of incrementally reconstructed objects. Whether a large payload is deliberately split into smaller pieces for transmission or different nodes initially possess different pieces of the same application-defined object, each node begins with only partial information, and the goal is for all nodes to exchange pieces until they converge on the complete content.
```

you are referring to the exact introduction and what started the waggle ideas, your suggest trimming removes the context. Why trim it?

### #4541804006 jxs (2026-11-11T18:32:38Z) line 44 commit 9328b68 reply_to 4486668359 review 5863594938

```
+Rather than continuing to layer functionality onto a protocol whose abstractions are fundamentally message-centric, we argue that a broad class of dissemination problems is better served by a model that treats partial views as first-class objects. Instead of assuming that peers exchange complete messages, this model views communication as the progressive exchange of constituent pieces that allow nodes to converge on an application-defined object. These pieces need not correspond to literal fragments of the original object; they may represent independently transferable information that contributes to reconstruction. In file distribution, these pieces may be chunks of the original file or erasure-coded shards generated to improve dissemination efficiency; in attestation propagation, they are validator attestations that collectively form the attestation set for a slot. By treating partial views as first-class objects, routing, scheduling, validation, and flow control can operate directly on incremental reconstruction and exchange of metadata, instead of emulating it through complete-message semantics. This approach is necessarily incompatible with Gossipsub's message-centric model, but supports a broader class of peer-to-peer dissemination problems.
```

same as above, why? Those are not opinions, are the motivation and rational of waggle coming from years of experience with gossipsub

### #4541837461 jxs (2026-11-11T18:36:06Z) line 81 commit 9328b68 reply_to 4486783770 review 5863594938

```
+Peer discovery is outside the scope of this protocol. The protocol assumes that peers have an existing set of connected peers with which they can exchange subscriptions, metadata, and object pieces.
```

all of those questions while valid and part of p2p contexts, are not part of the waggle scope as it's referred 

### #4541896040 jxs (2026-11-11T18:42:01Z) line 61 commit 9328b68 reply_to 4485081146 review 5863594938

```
+The receiving peer uses the metadata it maintains about remote peers to identify peers that are known to be missing the received piece. The peer then transmits the piece to those peers, allowing dissemination to leverage existing knowledge of incomplete views. In addition, the peer advertises its updated metadata to peers that maintain a view of its state, allowing them to track the newly available piece.
```

>Also, how should failed transmissions or rejected pieces be handled?

Agree with Daniel, this should be application specific, protocol assumes the pieces are successfully transmitted.

> upon receiving a piece, are you required to send to all your connected peers?

upon receiving a piece you update your object and from all the peers subscribed to the topic you know which ones are missing that piece, you can then send that piece to them

>how is the "updated metadata" defined exactly?

should be application specific

>how does this model of discovery guarantee that, given a peer in one side of the network looking for a piece, and another on the other side with the piece, that the peer will find the piece? does it guarantee it? if not, is that ok for this spec?

outside of the scope of the protocol


### #4586036245 gmelodie (2026-11-16T13:01:36Z) line 38 commit 9328b68 reply_to 4486621017 review 5920375727

```
+The libp2p pubsub protocols have been evolving to meet the demands of their users. However, an increasingly common pattern across many applications remains poorly supported: the dissemination of incrementally reconstructed objects. Whether a large payload is deliberately split into smaller pieces for transmission or different nodes initially possess different pieces of the same application-defined object, each node begins with only partial information, and the goal is for all nodes to exchange pieces until they converge on the complete content.
```

Maybe it's just me but I don't think the protocol spec should make a case for itself. The spec itself is the case. I think saying "Doing X is important. Today there is no protocol that does X..." dates the spec, and it achieves the same as saying "This spec does X", which seems more correct to me. Then again, this is a nit

### #4586061692 gmelodie (2026-11-16T13:04:10Z) line 42 commit 9328b68 reply_to 4486661104 review 5920408880

```
+This complexity is compounded by years of accumulated legacy. Extensions must coexist with features that are either application-specific or of limited practical use, while core mechanisms such as scoring tightly couple application-level trust decisions with the network layer. More recent efforts to address limitations, such as head-of-line blocking through topic streams, further increase the amount of protocol machinery that new extensions must accommodate.
```

Instead of saying what other technologies or protocols say and do, just state what this protocol does, e.g.

No:
> Other protocols do W and X and Y. W is bad cuz of A. X is bad cuz of B. Y is bad cuz of C. Our protocol does Z.

Yes:
> This protocol does Z, overcoming A, B and C, and solving D.

### #4586123307 gmelodie (2026-11-16T13:10:13Z) line 44 commit 9328b68 reply_to 4486668359 review 5920488883

```
+Rather than continuing to layer functionality onto a protocol whose abstractions are fundamentally message-centric, we argue that a broad class of dissemination problems is better served by a model that treats partial views as first-class objects. Instead of assuming that peers exchange complete messages, this model views communication as the progressive exchange of constituent pieces that allow nodes to converge on an application-defined object. These pieces need not correspond to literal fragments of the original object; they may represent independently transferable information that contributes to reconstruction. In file distribution, these pieces may be chunks of the original file or erasure-coded shards generated to improve dissemination efficiency; in attestation propagation, they are validator attestations that collectively form the attestation set for a slot. By treating partial views as first-class objects, routing, scheduling, validation, and flow control can operate directly on incremental reconstruction and exchange of metadata, instead of emulating it through complete-message semantics. This approach is necessarily incompatible with Gossipsub's message-centric model, but supports a broader class of peer-to-peer dissemination problems.
```

Take [QUIC's spec](https://www.rfc-editor.org/rfc/rfc9000.html) for instance. What we're arguing here is similar to the "overview" section on that spec. QUIC says things like
 
> QUIC provides the necessary feedback to implement reliable delivery and congestion control.

instead of 

> Previous experience with UDP has shown that stream-oriented connections could benefit from congestion control mechanisms. Therefore, QUIC provides the necessary feedback to implement reliable delivery and congestion control.

For an academic paper, I'd prefer your text overall. But for a spec I like QUIC's approach better. Then again, do have in mind this is all minor imo, and I'm fine with what you judge is best.

### #4602638152 jxs (2026-11-17T16:35:23Z) line 44 commit 9328b68 reply_to 4486668359 review 5942518020

```
+Rather than continuing to layer functionality onto a protocol whose abstractions are fundamentally message-centric, we argue that a broad class of dissemination problems is better served by a model that treats partial views as first-class objects. Instead of assuming that peers exchange complete messages, this model views communication as the progressive exchange of constituent pieces that allow nodes to converge on an application-defined object. These pieces need not correspond to literal fragments of the original object; they may represent independently transferable information that contributes to reconstruction. In file distribution, these pieces may be chunks of the original file or erasure-coded shards generated to improve dissemination efficiency; in attestation propagation, they are validator attestations that collectively form the attestation set for a slot. By treating partial views as first-class objects, routing, scheduling, validation, and flow control can operate directly on incremental reconstruction and exchange of metadata, instead of emulating it through complete-message semantics. This approach is necessarily incompatible with Gossipsub's message-centric model, but supports a broader class of peer-to-peer dissemination problems.
```

this is not an IETF RFC, if you check [gossipsub for example](https://github.com/libp2p/specs/blob/master/pubsub/gossipsub/gossipsub-v1.0.md#in-the-beginning-was-floodsub) you can see this tries to follow similar nomenclature 

### #4602646559 jxs (2026-11-17T16:35:59Z) line 42 commit 9328b68 reply_to 4486661104 review 5942528964

```
+This complexity is compounded by years of accumulated legacy. Extensions must coexist with features that are either application-specific or of limited practical use, while core mechanisms such as scoring tightly couple application-level trust decisions with the network layer. More recent efforts to address limitations, such as head-of-line blocking through topic streams, further increase the amount of protocol machinery that new extensions must accommodate.
```

same as https://github.com/libp2p/specs/pull/732#discussion_r4602638152

### #4604287114 gmelodie (2026-11-17T18:56:44Z) line 44 commit 9328b68 reply_to 4486668359 review 5944681353

```
+Rather than continuing to layer functionality onto a protocol whose abstractions are fundamentally message-centric, we argue that a broad class of dissemination problems is better served by a model that treats partial views as first-class objects. Instead of assuming that peers exchange complete messages, this model views communication as the progressive exchange of constituent pieces that allow nodes to converge on an application-defined object. These pieces need not correspond to literal fragments of the original object; they may represent independently transferable information that contributes to reconstruction. In file distribution, these pieces may be chunks of the original file or erasure-coded shards generated to improve dissemination efficiency; in attestation propagation, they are validator attestations that collectively form the attestation set for a slot. By treating partial views as first-class objects, routing, scheduling, validation, and flow control can operate directly on incremental reconstruction and exchange of metadata, instead of emulating it through complete-message semantics. This approach is necessarily incompatible with Gossipsub's message-centric model, but supports a broader class of peer-to-peer dissemination problems.
```

sure

### #4694187548 vladimir-ea (2026-11-25T11:25:50Z) line 104 commit 9328b68 reply_to None review 6056753238

```
+}
```

why is this type defined? should it not be up to the application layer to determine the format of messages on the topic? for example, I might not want to use protobuf because I do not want the extra decode step.  Or perhaps the stream is fixed length packets and I don't need to prefix id etc .

### #4695626463 jxs (2026-11-25T13:31:47Z) line 104 commit 9328b68 reply_to 4694187548 review 6058528999

```
+}
```

Hi Vlad,
if you are referring to the `ObjectPieces` protobuf,
>why is this type defined? should it not be up to the application layer to determine the format of messages on the topic?

It is up to the application layer to determine the format of the metadata and the pieces, that's why they are `byte` fields. How does that limit the application?

> I might not want to use protobuf because I do not want the extra decode step.

The goal is to disseminate messages that carry object identification, pieces, and metadata together. Since the message is structured, decode is always needed unless you use protocols like capnproto which avoid it at the cost of a larger wire size format, which costs more bandwidth. Protobuf was chosen based on its history with libp2p protocols and availability across multiple different languages.   

>fixed length packets and I don't need to prefix id etc

Object IDs are application-defined and variable-length. With fixed-length packets, you would either pad each packet with redundant bytes to accommodate the largest possible ID, truncate IDs that exceed the packet size, or split IDs across multiple packets

More broadly, disseminating pieces across the network requires a minimal contract: the protocol needs to distinguish object identification, piece data, and metadata to route and reconstruct correctly. Delegating everything to the application means the application must re-encode this contract in every implementation. What limitations do you specifically see with the current structure?

### #4696039349 vladimir-ea (2026-11-25T14:03:50Z) line 104 commit 9328b68 reply_to 4694187548 review 6059044815

```
+}
```

If these things are application defined, why define a message format at all? it could be left up to the application? or is it that the different components `objectID`, `piecesMetadata` and `pieces` are used by waggle itself? for example, maybe the application doesn't need object id or metadata for a particular topic

### #4696140534 jxs (2026-11-25T14:11:40Z) line 104 commit 9328b68 reply_to 4694187548 review 6059184339

```
+}
```

Yes, these components are used by Waggle itself. The protocol needs `objectID` to track which object a piece belongs to, `piecesMetadata` to determine which peers are missing which pieces for targeted forwarding, and pieces as the data being disseminated.
The structure is what enables the protocol's core behavior, without it, peers cannot know what to forward or when reconstruction is complete.  without an `objectID`, peers cannot aggregate pieces; without metadata, they cannot know whom to forward to. These fields are not optional from the protocol's perspective.

### #4698445022 vladimir-ea (2026-11-25T17:25:39Z) line 104 commit 9328b68 reply_to 4694187548 review 6062030157

```
+}
```

ok thanks - is that core protocol defined somewhere else?

