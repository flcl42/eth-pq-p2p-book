# Wildcomb and #12671: two schedules for EIP-8411's payload over Waggle

*Updated on 3 December 2026: "How much of this is tuning" now compares three settings of a second implementation on both networks, and says how that implementation's builder differs from our revision. The summary and "Next" follow it.*

**TL;DR.** When a node pushes a chunk to a peer before the peer asks, it saves a round trip, and it wastes a copy whenever the peer already has that chunk. Both proposals for carrying EIP-8411's payload over Waggle push and pull, in different measures. They differ in how long and how widely nodes push, in what nodes tell each other, and in whether a node needs every chunk or any half of them. We simulated both with real libp2p stacks. Wildcomb gets a 1 MiB payload to half the nodes about a third sooner than the schedule of #12671, on every network we tried, from 512 to 3,713 nodes. It gets the payload to 99 % of the nodes 0.3 to 0.65 s sooner. In the implementation we measured, it pays for this with upload: each node sends 1.3 to 1.6 times as many bytes. That price is a matter of tuning. In a second implementation, Wildcomb nodes that never push still beat #12671 on both networks we tried it on: 0.3 to 0.6 s sooner at the median node, with 26 to 43 % fewer bytes.

## Two schedules on one transport

EIP-8411 has the builder cut the execution payload into chunks. The builder commits to the chunks in its bid, so each node can check every chunk as soon as it arrives, against an inclusion proof, and forward it. Daniel Knopik's update of the EIP, [#12671](https://github.com/ethereum/EIPs/pull/12671), carries the chunks over Waggle instead of gossipsub. Waggle is a libp2p publish-subscribe protocol for objects that peers rebuild from pieces. Both proposals compared here work this way. They differ in the schedule: who sends which chunk to whom, and when.

**The schedule of #12671:**
- The payload is cut into 64 chunks, and a node needs all 64.
- When a chunk becomes valid at a node, the node pushes it to two peers that track the payload and don't have the chunk yet. A node stops pushing 250 ms after its first chunk, and after that it only answers requests. The builder's pushes have no time limit.
- A node announces every change in the chunks it holds to every peer, coalescing changes over at most 50 ms.
- From 100 ms after it starts tracking the payload, a node requests the chunks it lacks from peers that announced them, one request at a time per peer.

**Wildcomb**, our proposal for EIP-8411 ([#12674](https://github.com/ethereum/EIPs/pull/12674)), which carries SEACAST's schedule and coding over Waggle:
- The payload is coded: the builder adds as many parity chunks as there are data chunks. A node can rebuild the payload from any half of them. A node that rebuilds the payload holds every chunk, and it serves the chunks it rebuilt but doesn't push them.
- Each node keeps a push relation of about eight peers, drawn at random. A node pushes each new chunk to relation peers until two of them hold it. Every node does this, for as long as the payload spreads.
- A node tells its other relation peers right away when it has a new chunk. At each heartbeat (700 ms) it offers its new chunks to a few peers outside the relation, and it offers them to every peer outside the relation three heartbeats after its last new chunk.
- A node requests the rarest chunks first, from peers that offered them, one request at a time per peer. Once it can rebuild the payload it says so, and its peers stop sending it chunks.

So #12671 pushes in a short burst near the builder, and then spreads the payload by announce, request and answer. Wildcomb keeps pushing along a standing set of links, and any half of the chunks completes a node.

## How we measured

We ran both schedules in ec-sim, a simulator for EIP-8411 by Kamil Salakhiev. It runs the nodes' real rust-libp2p stacks, over QUIC, inside Shadow, which simulates the network. #12671 runs as Lighthouse's implementation of it, in ec-sim's port. Wildcomb runs as seacast-rs, SEACAST's Rust implementation, on a Waggle binding.

We used two networks:
- **512 nodes with a home builder.** A node at home has 25 Mbit/s of upload. One node in twenty sits in a datacenter at 1 Gbit/s. The builder is at home, and each node dials 50 random peers.
- **A realistic map, at 928 and 3,713 nodes.** It stands in for the network of leansim, another of Kamil's simulators. The nodes are spread over 16 countries, and each pair of peers is linked at the one-way latency between their countries (median 61 ms), with 0.1 % packet loss. 18 % of the nodes sit in datacenters at 1 Gbit/s each way, and the rest at home with 50 Mbit/s of upload. The builder, drawn by stake, sits in a datacenter.

Each uplink keeps a fair queue per destination (fq-codel), the default on most Linux systems. The 3,713-node runs are older. They used a first-in first-out uplink, and Wildcomb picked its relation peers in a fixed order rather than at random. On the 928-node network those two settings made Wildcomb's lead 123 ms larger at the first seed and 6 ms larger at the second. Its lead at 3,713 nodes may be overstated by about as much.

> **How to read the numbers.** Time runs from the moment the builder reveals the payload until a node holds all of it. Bytes count everything a node sends for the payload, chunks and control messages alike, divided by the payload's size and averaged over the nodes. QUIC and UDP headers aren't counted. We ran each network with two seeds, which draw the map and the peers, and we show each seed on its own.

## What we found

![Figure 1](https://raw.githubusercontent.com/cskiraly/eth-networking-studies/7a7a3558cb244ea0f76e348ec8d1e508b4f96e1e/eip-8411-schedules/figures/fig1-cdf.png)

*Figure 1. The share of nodes that hold the whole payload, by time after the builder reveals it. Solid and dashed lines are the two seeds of each network.*

Wildcomb is ahead on every network, from the first node to the last. With a home builder, both schedules wait on the builder's 25 Mbit/s uplink, and both curves are steep. #12671's first nodes complete about half a second after Wildcomb's, and the gap grows a little, to about 0.6 s, by the end. On the realistic map the builder is fast. There the first nodes complete about 200 ms apart, and the gap widens to 500 to 620 ms by the time 80 % of the nodes have the payload. Wildcomb's curves rise steeply to about 80 %, and its last fifth of the nodes then takes longer, so the gap narrows to 300 to 450 ms by 99 %.

![Figure 2](https://raw.githubusercontent.com/cskiraly/eth-networking-studies/7a7a3558cb244ea0f76e348ec8d1e508b4f96e1e/eip-8411-schedules/figures/fig2-p50.png)

*Figure 2. When half the nodes hold the payload, per network and seed.*

![Figure 3](https://raw.githubusercontent.com/cskiraly/eth-networking-studies/7a7a3558cb244ea0f76e348ec8d1e508b4f96e1e/eip-8411-schedules/figures/fig3-p99.png)

*Figure 3. When 99 % of the nodes hold the payload.*

At the median node, Wildcomb takes 29 to 39 % less time than #12671 (Figure 2). At the 99th percentile it takes 0.3 to 0.65 s less (Figure 3). Neither schedule slows down much from 928 to 3,713 nodes. The two networks also draw different builders, and the builder moves both schedules more than the network's size does.

![Figure 4](https://raw.githubusercontent.com/cskiraly/eth-networking-studies/7a7a3558cb244ea0f76e348ec8d1e508b4f96e1e/eip-8411-schedules/figures/fig4-bytes.png)

*Figure 4. What each node sends, in payloads.*

The price is upload (Figure 4). Under #12671 a node sends about one and a half to two payloads, and under Wildcomb two to three. Wildcomb's nodes push for as long as the payload spreads, so two peers sometimes push a node the same chunk before either learns that the other did. A node also keeps receiving chunks for a moment after it can rebuild the payload, until its peers hear that it is done. In a second simulator, running the Go implementation, a fifth to a quarter of the chunk bytes a node received arrived after that point.

## How much of this is tuning

The implementation we measured, seacast-rs, departs from our revision's recommendations where that trades bytes for time. Its datacenter nodes push each chunk to six relation peers instead of two. It keeps many requests open to one peer instead of one. It pushes the chunks it rebuilt. It also sends its control messages behind queued chunks, where the revision puts them ahead, which costs time rather than bytes.

A second implementation shows how much room there is. seacast-go is the SEACAST implementation that runs on our devnets. We ran it on both networks, with the fair queue, in three settings:
- **Its own settings**, the ones it runs with on our devnets. Like seacast-rs, it pushes each chunk to two relation peers, or six at 1 Gbit/s.
- **With request rules** from our simulations of proof broadcast. A node keeps at most one request open to each peer. A request stays open until its chunk arrives or 400 ms pass, or 800 ms on a 25 Mbit/s uplink. A node requests no new chunk while the chunks it holds and its open requests reach two more than it needs to rebuild the payload. A peer that hasn't sent a requested chunk within 800 ms isn't asked again for this payload, unless no other peer has offered the chunk. Nodes push as in its own settings.
- **Pulling only**, with the same request rules. No node pushes. The builder offers every chunk to each of its peers. A node tells its relation peers right away when it has a new chunk, and every 300 ms it offers its new chunks to a few other peers.

In all three settings, seacast-go's builder offers its chunks to every peer it is linked to. Our revision recommends that a node offer each new chunk to its relation peers, and to peers outside the relation only through its heartbeat gossip, and seacast-rs does so. Like every scheduling rule of the revision, it is a recommendation, and a node may choose otherwise. The narrower rule means fewer peers learn which node published the payload. No other node depends on it, so the two implementations work together either way, but the numbers below carry the difference. In its own settings and with the request rules, seacast-go's builder offers each chunk to each peer separately: about 11,900 offers with the home builder, 1.06 MB, which take a third of a second of its 25 Mbit/s uplink. Pulling only offers the whole payload to each peer once, in 14 KB. The published version of this section compared the two implementations without knowing this.

**512 nodes, home builder:**

| median node and bytes per node | first seed | second seed |
|---|---:|---:|
| #12671 (Lighthouse) | 1,633 ms, 1.56 payloads | 1,596 ms, 1.55 payloads |
| Wildcomb, seacast-rs | 1,067 ms, 2.03 payloads | 1,002 ms, 1.99 payloads |
| Wildcomb, seacast-go, its own settings | 1,356 ms, 1.53 payloads | 1,361 ms, 1.52 payloads |
| Wildcomb, seacast-go, with request rules | 1,622 ms, 1.46 payloads | 1,926 ms, 1.49 payloads |
| Wildcomb, seacast-go, pulling only | 1,049 ms, 1.15 payloads | 1,099 ms, 1.15 payloads |

**Realistic map, 928 nodes:**

| median node and bytes per node | first seed | second seed |
|---|---:|---:|
| #12671 (Lighthouse) | 1,156 ms, 2.00 payloads | 1,353 ms, 1.89 payloads |
| Wildcomb, seacast-rs | 708 ms, 2.98 payloads | 963 ms, 3.05 payloads |
| Wildcomb, seacast-go, its own settings | 565 ms, 2.13 payloads | 767 ms, 2.07 payloads |
| Wildcomb, seacast-go, with request rules | 559 ms, 1.78 payloads | 699 ms, 1.83 payloads |
| Wildcomb, seacast-go, pulling only | 786 ms, 1.14 payloads | 1,051 ms, 1.14 payloads |

No one setting is best on both networks. On the realistic map, where the builder sits in a datacenter, the request rules keep seacast-go's speed and cut its bytes by an eighth to a sixth, below #12671's. With the home builder they make it as slow as #12671 or slower. Pulling only does the opposite. It costs 221 and 284 ms on the realistic map. With the home builder it is the fastest setting we ran, about as fast as seacast-rs with 42 to 43 % fewer bytes. seacast-go's own settings are faster than seacast-rs on the realistic map and slower with the home builder. A third seed of the three seacast-go settings keeps this order on both networks.

With the home builder, the builder's 25 Mbit/s uplink sets the pace: the nodes with 1 Gbit/s of upload complete no sooner than the rest. In its own settings and with the request rules, the median node completes about when the builder's uplink could have sent its last chunk. Under the request rules the builder sends 31 and 44 % more chunks, because fewer of the chunks it queues are dropped when the peer gets them elsewhere first. Pulling only, the builder sends about as many chunks as in its own settings, each to a peer that asked for it, and the median node completes about 0.2 s before the builder's uplink could have sent the last one. We have not yet measured how much of this comes from the builder's offers.

Pulling only beats #12671 on both networks, in time and in bytes: 0.3 to 0.6 s sooner at the median node, with 26 to 43 % fewer bytes. So the extra upload in Figure 4 comes from how much seacast-rs pushes, and Wildcomb's lead over #12671 doesn't depend on it.

## What the simulation leaves out

- **The payload is 1 MiB in every run.** Real payloads vary in size from block to block.
- **Coding costs CPU time, which Shadow doesn't charge.** On one core of a current server CPU, checking and rebuilding a Wildcomb payload takes about 2.3 ms per node, and checking #12671's chunks about 0.5 ms. That is small next to the gaps above.
- **Every node knows the block from the start.** On a live network the block and the payload race, and a node that sees the block late joins the payload late. Both schedules have rules for that case, and these runs don't exercise them.

## Next

We are running the seacast-go settings above over ten seeds per network. We will rerun seacast-go with its builder offering both ways, to its relation peers only and to every peer, and run Wildcomb exactly as our revision recommends, in both implementations.
