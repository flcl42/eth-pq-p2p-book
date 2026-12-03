URL: https://github.com/libp2p/specs/pull/732 (review comments created after 2026-11-24, via gh api repos/libp2p/specs/pulls/732/comments)
Fetched: 2026-12-02

### 4694187548 vladimir-ea 2026-11-25T11:25:50Z pubsub/waggle.md:104 reply-to null
why is this type defined? should it not be up to the application layer to determine the format of messages on the topic? for example, I might not want to use protobuf because I do not want the extra decode step.  Or perhaps the stream is fixed length packets and I don't need to prefix id etc .

### 4695626463 jxs 2026-11-25T13:31:47Z pubsub/waggle.md:104 reply-to 4694187548
Hi Vlad,
if you are referring to the `ObjectPieces` protobuf,
>why is this type defined? should it not be up to the application layer to determine the format of messages on the topic?

It is up to the application layer to determine the format of the metadata and the pieces, that's why they are `byte` fields. How does that limit the application?

> I might not want to use protobuf because I do not want the extra decode step.

The goal is to disseminate messages that carry object identification, pieces, and metadata together. Since the message is structured, decode is always needed unless you use protocols like capnproto which avoid it at the cost of a larger wire size format, which costs more bandwidth. Protobuf was chosen based on its history with libp2p protocols and availability across multiple different languages.   

>fixed length packets and I don't need to prefix id etc

Object IDs are application-defined and variable-length. With fixed-length packets, you would either pad each packet with redundant bytes to accommodate the largest possible ID, truncate IDs that exceed the packet size, or split IDs across multiple packets

More broadly, disseminating pieces across the network requires a minimal contract: the protocol needs to distinguish object identification, piece data, and metadata to route and reconstruct correctly. Delegating everything to the application means the application must re-encode this contract in every implementation. What limitations do you specifically see with the current structure?

### 4696039349 vladimir-ea 2026-11-25T14:03:50Z pubsub/waggle.md:104 reply-to 4694187548
If these things are application defined, why define a message format at all? it could be left up to the application? or is it that the different components `objectID`, `piecesMetadata` and `pieces` are used by waggle itself? for example, maybe the application doesn't need object id or metadata for a particular topic

### 4696140534 jxs 2026-11-25T14:11:40Z pubsub/waggle.md:104 reply-to 4694187548
Yes, these components are used by Waggle itself. The protocol needs `objectID` to track which object a piece belongs to, `piecesMetadata` to determine which peers are missing which pieces for targeted forwarding, and pieces as the data being disseminated.
The structure is what enables the protocol's core behavior, without it, peers cannot know what to forward or when reconstruction is complete.  without an `objectID`, peers cannot aggregate pieces; without metadata, they cannot know whom to forward to. These fields are not optional from the protocol's perspective.

### 4698445022 vladimir-ea 2026-11-25T17:25:39Z pubsub/waggle.md:104 reply-to 4694187548
ok thanks - is that core protocol defined somewhere else?

### 4733929404 cskiraly 2026-11-30T00:31:25Z pubsub/waggle.md:50 reply-to 4046781848
The implementations now split on this:
- The subscriber opens the stream, writes `TopicSubscription` and then only reads it; the other end writes `ObjectPieces` on it. sigp/waggle (`master`, and #2), go-waggle, nim-libp2p's implementation (as described above) and bomanaps/js-libp2p `feat/waggle` do this.
- Each side opens its own stream for the topic and writes `TopicSubscription` and then its own `ObjectPieces` on it, as proposed in the first comment of this thread. gattaca-com/pq-silver's `seacast-waggle` branch does this, and it reads `ObjectPieces` on the streams it opens as well as on the peer's.

So a node of the first group writes on a stream pq-silver reads, but pq-silver writes on a stream that node only sends on. Could the draft say which end writes `ObjectPieces`? And if each side opens a stream, what does it mean for the subscription when the end that didn't open a stream resets it, and can the other stream stay open?


