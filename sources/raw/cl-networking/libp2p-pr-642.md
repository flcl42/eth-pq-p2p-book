# PR #642: [GossipSub 1.2] Allow sending IDONTWANTs when publishing

- URL: https://github.com/libp2p/specs/pull/642
- Author: jxs
- State: OPEN
- Created: 2024-11-13T04:57:08Z
- Merged: -
- Closed: -
- Updated: 2025-06-09T06:39:21Z
- Files: pubsub/gossipsub/gossipsub-v1.2.md

## Body

With the introduction of  [`getBlobsV1`](https://github.com/ethereum/execution-apis/blob/4140e528360fea53c34a766d86a000c6c039100e/src/engine/cancun.md#engine_getblobsv1) for the Cancun upgrade in the Ethereum network, nodes may publish blobs (messages) retrieved from the Execution Layer without receiving them through Gossipsub. In such cases, a node already has the blobs and can conserve download bandwidth by sending out IDONTWANT messages to peers for the blobs it publishes. This prevents the node from receiving the same blobs again through gossip.
This PR aims to clarify the behavior at the specification level.
See more [here](https://github.com/sigp/lighthouse/pull/6513)

Thanks!

## Comments

### jxs (2024-11-13T12:46:13Z)

Hi Vyzo, on our case it's implemented [and merged](https://github.com/sigp/lighthouse/pull/6513/files) soon to be released, on other implementations I don't know. 
CC @ppopth @nisdas @Nashatyrev @stefanbratanov @arnetheduck 

### vyzo (2024-11-13T14:13:02Z)

ok, lets wait a little for the other implementations to catch up and we merge it

### Nashatyrev (2024-11-14T05:18:16Z)

Implemented in JVM-libp2p here: https://github.com/libp2p/jvm-libp2p/pull/386

### nisdas (2024-11-19T03:18:12Z)

@ppopth can confirm, but we should already be doing this in the go-implementation when publishing

### haxxpop (2024-11-26T11:35:44Z)

> @ppopth can confirm, but we should already be doing this in the go-implementation when publishing

No, go-libp2p-pubsub is not doing this now. It has to be implemented.

### MarcoPolo (2025-06-09T06:38:50Z)

go-libp2p is doing this now: https://github.com/libp2p/go-libp2p-pubsub/pull/612


## Reviews

### vyzo COMMENTED (2024-11-13T10:05:33Z)

That sounds reasonable, whats the implementation status?

