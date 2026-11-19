# #produceBlockV4WithBid_-_VC-side_bid_selection

Eth R&D Discord, category: Consensus Layer. Source: github.com/ethereum/eth-rnd-archive.


### 2026-10-05

**serenita_io** 15:05
Hey all, thanks for chiming in today.

TLDR:
Multi-node validator clients (Vero/Vouch) could select their own bid (direct/p2p) and supply their bid to connected beacon nodes for inclusion during a block proposal. This helps manage and monitor multi-node client-diverse setups.

Implementation:

- This is an endpoint that validator clients _do not_ need to implement.
- On the beacon node side, it is expected to be a relatively small change (see existing POC PRs for Lodestar/Lighthouse).
- The VC-supplied bid is included on a best-effort basis and the beacon node may replace it at will (circuit breaker, incompatible head, ...)
- A POC has been running for a few weeks already on plataberget with no issues despite minor network turbulence

Regarding the technical concerns raised on today's call:

1) The `payload_attributes` SSE event is not reliable for picking the parent block at proposal time (proposer head)

To be able to request bids from builders, the VC subscribes to the beacon node's `payload_attributes` events. The values emitted during the emission of the SSE event (ahead of the proposal slot) may not be the same that would be picked at the time of proposal.

While theoretically possible, it would not be easy to fix this without significant complexity. However, since beacon nodes are free to override the supplied bid if they don't consider it valid for any reason, I don't view this as a dealbreaker myself -> if the supplied bid builds on top of the wrong branch, don't use it.

2) The `produce-block` Beacon API call is made later into slot

True, and that will mean node operators supplying their own bids will need to account for this. They shouldn't push timing games to the very limit as that risks a reorg, much like today.

**serenita_io** 15:07
3) Increased implementation complexity of block production endpoint(s)

Yes, this adds a bit of code. I must stress it is not much though.

4) Network isolation of validator clients

cc <@884836500037066862>  sorry, I saw your messsage on zoom a bit late so didn't manage to reply there.

VC-side bid selection is completely optional. VCs do not need to implement it, and those that do should make this behavior optional. There is no reason to use this endpoint in a simple VC <-> beacon node setup.

___

In terms of timelines, it would be nice if we could get *some* client coverage by Hoodi, and if no issues are discovered with this approach, full client coverage by mainnet.

