# Gossipsub and SEACAST over a full post-quantum slot

:::warning
**Draft.** The results are preliminary. They still need more runs for statistical relevance, more cross-checks, and the consolidation of the simulation source code.
:::

*Gossipsub and SEACAST simulations · 1,000 nodes · 3 seeds*

*5 December 2026 · Updated 23 December 2026 ([revision history](#6-Revision-history))*

These simulations run a full Ethereum slot under PQ-Gasper and carry the votes, the aggregates, the block, the payload, the data columns and the payload-timeliness votes in five ways.

- **Gossipsub:** every kind on gossipsub, with Prysm-derived settings (Table 3a).
- **Gossipsub-Plus** is the gossipsub variant we propose as a stopgap. A node asks one announcer at a time and spreads out its announcements, at most 16 `IHAVE` messages per heartbeat.
- **EIP-8529 at its recommended values:** the aggregates on sukunrt's go-waggle woof package, which implements EIP-8529, and every other kind on gossipsub.
- **SEACAST:** every kind on SEACAST, cut into chunks with a code, pushed to a few peers and pulled by the rest.
- **Whole-message SEACAST:** SEACAST's rules on whole messages, with no chunks and no code.

We call our gossipsub variant Gossipsub-Plus, as in [*Efficient networking for a post-quantum slot*](https://ethresear.ch/t/efficient-networking-for-a-post-quantum-slot/26514). The figures use the earlier name, *paced disciplined gossipsub*, for Gossipsub-Plus. In the original five-arm comparison Gossipsub-Plus drops late votes, aggregates and payload-timeliness votes at 12 s. **The post's main comparison uses Gossipsub-Plus without that drop.** Table 7a gives both runs side by side.

The network, and the sizes and times of most of the slot's messages, come from Anton Nashatyrev's simulations of a post-quantum slot; the rest of the slot follows the post-quantum branch of the consensus specifications (§1.1, §1.2). The runs use Wavetank, our simulator, built on Marco Munizaga's simnet and simlibp2p (§1.1).

## TL;DR

We simulated four PQ-Gasper slots in a row on 1,000 nodes in five bandwidth tiers, at three seeds, with every kind of the slot's messages: the votes, the aggregates, the block, the payload, the data columns and the payload-timeliness votes. The votes are those of 2 of the 16 vote subnets, 3,906 of the slot's 31,248, and the 16 aggregate committees reuse them.

- **SEACAST delivers everything in time.** Every kind reached every tier by its deadline, in every slot of every seed, including the two slowest home tiers (100/50 and 50/25 Mbps, down/up).
- **How long a node keeps sending matters.** With the 12 s drop, whole-message SEACAST delivers at least 99.7 % of every kind in time at both slow tiers, and Gossipsub-Plus at least 94.7 %. Without the drop, Gossipsub-Plus still delivers the block to 98–100 % of the 50/25 nodes by 3 s. From slot 2 on only 9–59 % receive the 1 MiB payload by 6 s (§2.1).
- **Gossipsub falls behind on slow links.** From the second slot on, a slot's traffic runs into the next one at the slow home tiers. By the fourth slot plain gossipsub delivers 4–8 % of the votes and 8–17 % of the payloads in time at 100/50, and at 50/25 under 5 % of the blocks and none of the payloads.
- **EIP-8529 carries the aggregates.** With plain gossipsub carrying the rest, the 50/25 tier holds at least 97.9 % of the votes through the aggregates by 12 s, but no node on that tier receives the payload in time from slot 2 on. With Gossipsub-Plus carrying the rest and no 12 s drop, 93–100 % receive the payload in time (§2.5).
- **SEACAST delivers the block, the payload and the aggregates fastest where links are slow.** At 50/25 the block reaches 99 % of the nodes in about 0.3 s with SEACAST, against 0.8 s with whole-message SEACAST, 1.0 s under Gossipsub-Plus with the drop, 2.8 s without the drop, and 4 to 6 s with gossipsub and EIP-8529. On the well-connected nodes, other arms deliver the votes, the columns and the payload-timeliness votes as fast as SEACAST or up to 0.12 s sooner, but SEACAST still delivers the block, the payload and the aggregates sooner.
- **SEACAST needs the least bandwidth at home.** A home node receives 17.5–24.2 MB a slot under SEACAST, against 20.6–40.4 MB under whole-message SEACAST and 41.8–61.3 MB under Gossipsub-Plus with the drop. Without the drop, the median 50/25 node receives 74.8–75.0 MB a slot from slot 2 on (§2.3). That is a third or less of what it receives under gossipsub.
- **Changing the protocol for only some message types already helps.** With only the votes, the aggregates and the payload on SEACAST, every kind still arrives in time at the slow tiers; moving the rest as well brings the block 1.3 to 2.9 times sooner from the second slot on.
- **SEACAST holds when the staking operators and the VPS lose bandwidth.** With their links cut to 200/100 Mbps, SEACAST still delivered every kind to 96.9 % or more of its members in time, in every slot, while from the second slot on gossipsub delivered under 1 % of the payloads in time in every slot (§2.6).
- **With all 64 aggregates sent, late traffic competes with the next slot's messages.** When all four aggregators of every committee send, 64 aggregates a slot, SEACAST's backlog at 50/25 grows slot by slot, and by slot 4 that tier holds 6–21 % of the votes carried in the aggregates by 12 s. Dropping votes and payload-timeliness votes at 12 s and aggregates at 24 s brings the share back to 90–97 % in slots 2–4. The first proposer who can include the aggregates starts at 24 s. The same rule hurts whole-message SEACAST and Gossipsub-Plus. With those two arms the 50/25 tier held 87–99.9 % of the votes when nodes dropped the aggregates at 12 s. Keeping the aggregates to 24 s cut that share to 2–47 % and left only 0–3 % of the nodes with the payload in time in slots 2 and 3 (§2.7, §2.8).
- **Under SEACAST, the topic's subset rule alone undoes that.** In one run at seed 1024, a node that ignores an aggregate whose votes are all in one it accepted, once it rebuilds it, kept the 50/25 tier at 100 % of the aggregates' votes in every slot. A hold that forwards only the first aggregate of each committee before it is rebuilt did the same with about half the bytes (§2.7).
- **All 16 committees change little.** With every committee's votes, 31,248 a slot, the 50/25 tier, which joins no vote subnet, and the 100/50 tier see about what they saw with 2 in the three shares of §2.9's Table 15, at each of three seeds. Beyond them, EIP-8529's 100/50 tier gets 17–22 points fewer of the payload-timeliness votes in slots 3 and 4. Gossipsub's 100/50 tier loses up to 13 points of its votes in slot 1. In slots 3 and 4, SEACAST's 50/25 tier moves by up to 10 points on the votes held through the aggregates, less than the 19 points by which two runs of one of its 2-subnet cells differ there in slot 3, and by up to 11 points on the payload (§2.9).
- **SEACAST carries the larger payloads too.** At the estimated worst-case sizes of 1.68 and 5.6 MB, SEACAST delivered every kind to every node in time. With EIP-8529 beside Gossipsub-Plus and no drop, the share of 50/25 nodes that received the payload in time from slot 2 on fell to 51–86 % at 1.68 MB and to zero at 5.6 MB (§2.10).
- **PQ-Orbit has no aggregates.** With a 1 MiB payload, Gossipsub-Plus and SEACAST met every deadline in the run without the drop (seed 1024). With a 5.6 MB payload, even with the drop, Gossipsub-Plus reached no 50/25 node in time from slot 2 on. SEACAST met every deadline at both larger sizes (§2.10).

**Cite as.** Csaba Kiraly, "Gossipsub and SEACAST over a full post-quantum slot", notes.ethereum.org, 5 December 2026, updated 23 December 2026. https://notes.ethereum.org/@cskiraly/pq-slot-over-seacast. Data and code: [cskiraly/eth-networking-studies](https://github.com/cskiraly/eth-networking-studies), tags `fullslot-pq-slot-8` and `pq-slot-code`.

<details><summary>BibTeX</summary>

```bibtex
@misc{kiraly2026pqslot,
  author       = {Kiraly, Csaba},
  title        = {Gossipsub and {SEACAST} over a full post-quantum slot},
  howpublished = {notes.ethereum.org},
  year         = {2026},
  month        = dec,
  note         = {5 December 2026, updated 23 December 2026. Data and code: cskiraly/eth-networking-studies, tags fullslot-pq-slot-8 and pq-slot-code},
  url          = {https://notes.ethereum.org/@cskiraly/pq-slot-over-seacast}
}
```

</details>

:::info
**What is SEACAST, and where it comes from**

SEACAST (Segmented, Encoded, Availability-sampled broadCAST) is a broadcast protocol for Ethereum's peer-to-peer network, and a step toward solving some of its shortcomings. It builds on the research behind our [*Informed Diffusion*](https://ethresear.ch/t/informed-diffusion-making-home-builders-publish-fast/26151) and [FullDAS](https://ethresear.ch/t/fulldas-towards-massive-scalability-with-32mb-blocks-and-beyond/19529) posts, and on peer-to-peer research by many others, as well as our own earlier work on low-latency streaming, such as push-pull, chunk and peer scheduling, and rate control.

SEACAST combines many networking techniques in one framework whose parameters are set for each traffic type and by each node. Most of the techniques are known from the literature, and some are new: Plumtree's lazy push, gossipsub v2.0's lazy propagation and Solana's Turbine, which forwards coded chunks, are among its neighbours, and the card reference below gives each mechanism's origin. Its early targets were large messages, broadcast to every node or sampled. It turned out to be useful for small messages as well, as this report shows, although for large volumes of small messages other techniques make sense too. Its main mechanisms:

- **Chunks, forwarded as they arrive.** A publisher cuts a message into chunks, and a node forwards each chunk as soon as it arrives, before it holds the whole message.
- **A code, where the message type needs one.** The publisher can add parity chunks with an erasure code, so a node needs enough chunks to rebuild the message, not particular ones. Each message type sets its own code, how many data and parity chunks, or no code at all. In these runs it is Reed–Solomon with as many parity chunks as data chunks, and a message of a single chunk, such as a vote, has none (§1.2).
- **Push to a few, pull by the rest.** A node pushes each chunk to a few peers only and announces what it holds to the others; a peer that lacks a chunk asks one of them for it. The choice between push and announce is handled as a dynamic trade-off, which depends on the traffic and on the state of the diffusion. In these runs it rests on each node's uplink: a node with a fast uplink pushes to up to 6 peers, any other to up to 2 (§2.6).
- **Rate control.** A node keeps in flight only what its uplink can send in a short time, so its own queue stays short.
- **Samples as well as whole messages.** A node can want only a part of an object, such as the cells it samples, and receive only that part. In this report the data columns are sampled through topics, as in PeerDAS today: a node joins 8, 16 or all 128 column topics and takes each of its columns whole (§1.1).

![SEACAST (simplified) in one picture](https://raw.githubusercontent.com/cskiraly/eth-networking-studies/seacast-u3/seacast/figures/seacast_diagram.png)

*A simplified schema of SEACAST in one picture, from its announcement: the source pushes each chunk to a few peers; a node forwards or announces a chunk soon after it arrives, pushing it to a few peers and announcing it to the rest; a peer that lacks the chunk asks for it, one peer at a time; and, in the picture, any 4 of the 8 coded chunks rebuild the object.*

What sets it apart:

- **An executable specification.** Its rules are written as Python pseudocode, and the specification's text itself runs in a small simulator. Gossipsub has an executable formal model in ACL2s, written apart from its specification.
- **A Lean 4 transcription.** Its code is also transcribed into Lean 4, function by function, and checked against the Python by replaying the simulator's runs. Some basic properties of models of its rules are proven in Veil.
- **Techniques to handle cases beyond the honest one.** It includes techniques to provide protection against dishonest nodes, and has been tested in earlier work against simple adversaries, such as withholding and lying peers.
- **Tested against network disruption.** It has also been tested in restricted-bandwidth scenarios, and designed to provide elastic adaptation to the available resources. In these runs each node's uplink is set from its tier (§1.6).

SEACAST also has node-level rules for a node's links and control messages, such as its rate control and paced gossip. They can run on gossipsub without the rest of SEACAST, as §2.5's hybrid does for the kinds it leaves there. Otherwise, SEACAST can run over Waggle.

Read more: SEACAST's announcement on ethresear.ch, [*SEACAST: fast, lean, sampled broadcast for Ethereum, with an executable spec and a formal model*](https://ethresear.ch/t/seacast-fast-lean-sampled-broadcast-for-ethereum-with-an-executable-spec-and-a-formal-model/26167), and its [living version](https://notes.ethereum.org/@cskiraly/seacast), which is kept current; [*Informed Diffusion: making home builders publish fast*](https://ethresear.ch/t/informed-diffusion-making-home-builders-publish-fast/26151), the post it builds on, and that post's card reference, [*Segmented payload diffusion, card by card*](https://notes.ethereum.org/@cskiraly/segmented-stack-cards), which describes each mechanism on its own: its rule, the problem it answers, what it needs and costs, and where the idea comes from; and its [specification](https://github.com/cskiraly/seacast-spec), pseudocode that runs as written in a small simulator, with a formal model. §4 lists more.
:::

## 1. What ran

### 1.1 The network

The network is the one of our previous writeup, [*Post-quantum votes and aggregates on a five-tier network: gossipsub and SEACAST*](https://claude.ai/artifact/Hwn7yff6SRySbb7W7CKbeT) (§2.1): 1,000 nodes in five tiers with Nashatyrev's bandwidths, go-libp2p over QUIC with gossip set up as Prysm sets it up, and simulated links in virtual time. The links, latencies and queues are modelled, so the speed of the machine that runs the simulation does not enter the results.

The tiers, their nodes and bandwidths, and the column topics a node joins are those of Anton Nashatyrev's simulations (his variant A; §4 gives the references). The regions and latencies, the graph of 100 peers a node, and the members of the two vote subnets are ours.

Wavetank, our simulator, is built on Marco Munizaga's [simnet](https://github.com/marcopolo/simnet/tree/v0.0.7), which simulates each node's links with their rates, latencies and queues (FQ-CoDel), and on his simlibp2p (go-libp2p's [`x/simlibp2p`](https://github.com/libp2p/go-libp2p/tree/v0.48.0/x/simlibp2p)), which runs libp2p hosts over simnet. It runs under Go's `testing/synctest`, whose clock moves on only when every goroutine in the simulation's bubble is durably blocked. On it run go-libp2p over QUIC and our modified go-libp2p-pubsub, which carries every arm, SEACAST included, except EIP-8529's aggregates: those travel on sukunrt's go-waggle `woof` package. Gossip is set up as Prysm sets it up: its message ids, topic names, SSZ-snappy encoding and gossipsub parameters. simlibp2p is used as go-libp2p v0.48.0 ships it. The cells of this report ran on Wavetank's research build inside Prysm's test harness. Their code, the modified go-libp2p-pubsub and every arm included, is public at tag [`pq-slot-code`](https://github.com/cskiraly/eth-networking-studies/tree/pq-slot-code). [Wavetank v0.4.0](https://github.com/cskiraly/wavetank-simulator/tree/v0.4.0) reruns part of the comparison in *Efficient networking for a post-quantum slot*, without Gossipsub-Plus; its [scenario notes](https://github.com/cskiraly/wavetank-simulator/blob/v0.4.0/docs/scenarios.md#the-post-quantum-slot) say how closely each protocol matches our runs. Our copy of simnet differs from his v0.0.7 in these ways:

- CoDel runs both of its rules, the one on the backlog as well as the one on how long a packet waited; v0.0.7 runs only the second. Its target and interval can be set, and its drops are counted by node class.
- Each socket's count of the bytes its downlink handed it can be read: it gives the bytes of §1.4.
- A network can run in partitions, each a simnet in its own synctest bubble, joined by an exchange in windows.
- On the real clock a link may send a few milliseconds of its rate at once, not one packet. Under synctest, as here, it sends one packet at a time, as v0.0.7 does.

**Table 1: the tiers.**

| tier              | nodes | downlink/uplink | publishes besides votes                                                                | vote-subnet members (of each of 2) | column topics (of 128) |
|-------------------|-------|-----------------|----------------------------------------------------------------------------------------|------------------------------------|------------------------|
| Staking operators | 100   | 10 Gbps         | the block, the payload and the columns (one operator node a slot), and every aggregate | 100                                | 128                    |
| VPS               | 600   | 500/500 Mbps    | nothing else                                                                           | 75                                 | 16                     |
| 200/100 home      | 100   | 200/100 Mbps    | nothing else                                                                           | 6                                  | 8                      |
| 100/50 home       | 100   | 100/50 Mbps     | nothing else                                                                           | 6                                  | 8                      |
| 50/25 home        | 100   | 50/25 Mbps      | nothing else                                                                           | none                               | 8                      |

The staking operators are 100 nodes in data centres, each on a 10 Gbps link (Nashatyrev's `validator-pools`).

Any node can publish votes and payload-timeliness votes: each message's publisher is drawn at random.

Every node has 100 peers in a random graph fixed for the run, and sits in one of five regions; a packet takes 8 to 15 ms one way within a region and 30 to 110 ms between regions, each pair of nodes up to 20 % more or less. Every node is in the block's topic, the aggregates' topic and the payload's topic. An operator node joins all 128 column topics, a VPS 16 and a home node 8. These are the previous writeup's column topics, unchanged.

### 1.2 The slot and its traffic

Our PQ-Gasper slot follows the post-quantum branch of the consensus specifications (`pq`, commit [`b73c6956b0`](https://github.com/ethereum/consensus-specs/tree/b73c6956b0)), the previous writeup's "spec's scenario". A slot is 12 s. The table gives each kind's messages, timed from the slot's start, and how SEACAST sends them. Every other arm sends every message whole, except EIP-8529, whose aggregates travel in 64 chunks without parity.

The runs use the post-quantum branch's values as pq-devnet-2 targets them: a 2,404-byte signature (a 2,548-byte vote
and a 2,454-byte payload-timeliness vote), a payload timeliness committee of 512, and two attestation subnets per
node; the branch has since moved (at commit [`764c4c7aeb`](https://github.com/ethereum/consensus-specs/commit/764c4c7aeb96c19a9d389eb60f28a308c9501183), 10 December) to 144-bit leanXMSS, a 1,894-byte signature (a 2,038-byte vote and a 1,944-byte
payload-timeliness vote), a payload timeliness committee of 32 and one subnet per node, all of which make the slot lighter than the one
simulated here.

The scenario adapts Nashatyrev's workload of a post-quantum slot. From his come the sizes of the block's body, the payload, the columns, the votes and the aggregates, the release times of the payload, the columns and the votes, and the deadlines, which follow Gloas and his model. From the `pq` branch come the payload as one message (his is 64 messages of 16 KiB), a merged proof in the block, of the aggregates' size (his 260 KiB), the four aggregators a committee that send at staggered times, and the 512 payload-timeliness votes at 9 s. The slot carries the votes of 2 of the 16 vote subnets, 3,906 of the 31,248 (16 subnets of 1,953; Nashatyrev gives 31,250), and the 16 aggregate committees reuse those votes.

**Table 2: the slot's messages.**

| kind                     | messages a slot                                   | size                                                | released   | deadline | how SEACAST sends a message                              |
|--------------------------|---------------------------------------------------|-----------------------------------------------------|------------|----------|----------------------------------------------------------|
| block                    | 1                                                 | 274,432 B (8,192 B and a merged proof of 266,240 B) | 0 s        | 3 s      | 17 chunks and 17 parity chunks (any 17 of 34 rebuild it) |
| payload                  | 1                                                 | 1,048,576 B                                         | 1 s        | 6 s      | 64 chunks of 16 KiB and 64 parity chunks                 |
| data columns             | 128, each on its own topic                        | 43,008 B                                            | 1 s        | 6 s      | 21 chunks of 2,048 B and 21 parity chunks                |
| votes                    | 1,953 in each of 2 subnets                        | 2,548 B                                             | 3 s        | 5 s      | whole, as one chunk                                      |
| aggregates               | 16 to 64 (four staggered aggregators a committee) | 266,240 B                                           | 7.2 to 9 s | 12 s     | 17 chunks and 17 parity chunks                           |
| payload-timeliness votes | 512                                               | 2,454 B                                             | 9 s        | 12 s     | whole, as one chunk                                      |

We measure the votes held through the aggregates at 12 s. The first proposer who can include the aggregates starts at 24 s. We choose separately how long nodes keep sending the aggregates (§2.8).

In this simulation, each kind's shape comes from its size and a chunk unit of 16,384 B, with as many parity chunks as data chunks (a Reed-Solomon code); the columns are cut by cell instead (below). A message of one chunk gets no parity chunk, since its one parity chunk would be a second copy of the message. We are still working out the correct rules for each kind, the chunk unit included.

The columns use a simple encoding here. Each column holds one 2,048-byte cell from each of 21 blobs, already extended by PeerDAS, and SEACAST carries it as one message of 21 chunks, one cell each, with 21 parity chunks of its own. These represent 21 private blobs. Additional blobs, pre-distributed and taken from the mempool, cost marginal extra CL traffic (EL traffic is a separate, important discussion). A more advanced encoding, in which each cell is checked on its own as it arrives and a blob's row can be rebuilt from any half of its cells, is described in our note [*PQ-PeerDAS over SEACAST*](https://notes.ethereum.org/@cskiraly/pq-das-over-seacast). SEACAST also supports real cell-level sampling, similar to [FullDAS](https://ethresear.ch/t/fulldas-towards-massive-scalability-with-32mb-blocks-and-beyond/19529), in which a node receives only the cells it samples; this report samples through column topics instead (§1.1).

SEACAST pushes a message to a few peers, announces it to the rest, and a peer that lacks it asks one announcer for it. Its parameters set how much it pushes. SEACAST's specification names them and suggests values, and each node sets them, within bounds that the specification and the use case set (below):

- A publisher pushes each chunk to `R` peers. If its uplink is at least `STRIPE_UPLINK` it stripes: it chooses those peers among all its peers on the topic, not only its mesh.
- A node that forwards a chunk pushes it to at most `R_FAST` peers if its uplink is at least `FAST_UPLINK`, and at most `R` otherwise, fewer as more of its mesh peers are known to hold the chunk.
- A node keeps in flight at most what its uplink sends in `RTT_REF` + `TARGET`.

The runs use `R` = 2, `R_FAST` = 6, `FAST_UPLINK` = 500 Mbps, `RTT_REF` + `TARGET` = 112 + 20 = 132 ms and `STRIPE_UPLINK` = 0, so every publisher stripes, whatever its uplink. These are our previous writeup's values (its §3). The specification suggests the same values, except 1 Gbps for `STRIPE_UPLINK`. A node forwards chunks as they arrive, before it has rebuilt the message, and it answers requests one chunk at a time.

These parameters are settings, not fixed parts of SEACAST. A node that sets other values than the suggested ones still follows the specification, as long as it stays within the bounds. The specification states some of these bounds, and a use case, such as payload broadcast or proof broadcast, can set its own, which limit what counts as compliant behaviour there. Many of these bounds cannot be enforced: a node's peers see what reaches them, but not, for example, how many peers it pushes to. Within the bounds, each setting is a different trade between delay, bandwidth, privacy and altruism:

- *Delay and bandwidth.* A larger `R` or `R_FAST`, or a lower `FAST_UPLINK`, sends more copies, and delivers sooner until the copies fill the receivers' downlinks; smaller ones, or a higher `FAST_UPLINK`, leave more peers to ask, which sends fewer copies and takes longer. Swept over its parameters, SEACAST gives points of delay against bytes, and the best of them form a Pareto front; the [PPPT post](https://ethresear.ch/t/pppt-fighting-the-gossipsub-overhead-with-push-pull-phase-transition/22118) explains such a front for push and pull on gossipsub.
- *Altruism.* `R_FAST` and `FAST_UPLINK` set how much a well-connected node sends for the others, beyond what its own delivery needs.
- *Privacy.* A publisher that sends its first copies to more of its peers, as striping does, lets more of them see that the message started with it. [*Hiding the source of a segmented payload*](https://notes.ethereum.org/@cskiraly/segmented-source-privacy) measures what a publisher's neighbours learn; a broader writeup on source privacy is in preparation.

The parameters should be adapted to the use case. This report runs one set of them and does not sweep them.

One operator node a slot publishes the block, the payload and the columns. We draw each vote's publisher uniformly from all 1,000 nodes. A node votes on schedule even if the block has yet to arrive. The aggregators are drawn from the staking operators: aggregator p (0 to 3) collects votes until 4.8 + 0.6p s and sends at 7.2 + 0.6p s, unless an aggregate it already holds covers every vote it collected. Under SEACAST every slot of every seed sent 16 aggregates, one a committee: each later aggregator already held an aggregate that covered every vote it had collected. The other arms sent 16 in most slots, and more where the first aggregates arrived late: Gossipsub-Plus 16–18 with the drop and 16–17 without, whole-message SEACAST 16 in 9 of its 12 slots and 18, 20 and 32 in the others, gossipsub 16 in 9 and 24, 24 and 35 in the others, and EIP-8529 23–32 in every slot. Every vote is released at 3 s and every payload-timeliness vote at 9 s, with no spread between them. No signature or proof is made or checked, coding takes no time, and only the votes' validation costs time (32 µs a vote on four workers a node); §1.6 lists what else the runs leave out.

### 1.3 The arms

**Table 3. The five arms in the original comparison.**

| arm | how a message travels | what it adds to gossipsub | unsent messages dropped | test binary (md5) |
|---|---|---|---|---|
| gossipsub (`cg`) | whole, pushed to the mesh and announced by IHAVE; a node asks every announcer | nothing: Prysm's settings (Table 3a) | none | `a4fad386` at seed 1024, `0ad4ada1` at 2048 and 3072 |
| Gossipsub-Plus (`gx`) | whole, as in gossipsub, but a node asks one announcer at a time | disciplined IWANT, from the Informed Diffusion post, and paced gossip | votes, aggregates and payload-timeliness votes at 12 s in the original runs, none in the new runs | `a4fad386` |
| EIP-8529 at its recommended values | the aggregates on sukunrt's go-waggle woof package, every other kind as in gossipsub | EIP-8529's rules for the aggregates | none | `4665c755` |
| SEACAST (`all`) | in chunks with a code (Table 2), pushed to a few peers, announced to the rest and asked for | SEACAST on every kind | none | `a4fad386` |
| whole-message SEACAST | whole, with SEACAST's forwarding and pull rules | SEACAST on every kind, with no chunks and no code (one unit of 2 MiB) | the votes, aggregates and payload-timeliness votes, at 12 s | `c52aade4` |

**The 12 s drop is a separate choice.** At the end of the slot a node stops sending and accepting that slot's votes, aggregates and payload-timeliness votes and removes queued copies. The original five-arm comparisons use the drop for Gossipsub-Plus and whole-message SEACAST. In §2.8 we vary the expiry times. Table 7a adds the runs without the drop. We keep the same delivery cutoffs in both cases.

We also ran disciplined gossipsub without paced gossip, and leave it out here.

SEACAST's node-level rules are the window of bytes in flight, paced gossip, the HAVE bitmaps and the heartbeat limits. §2.5's hybrid applies them to the kinds it leaves on gossipsub. SEACAST's offer table and parked IHAVEs belong to its pull rule, which acts on none of those kinds, so the hybrid pushes and asks for them as stock gossipsub does: from every announcer.

Three differences between the arms matter for reading the results:

- **Asking.** Gossipsub asks every announcer of a message for it. Gossipsub-Plus asks one at a time, as Nashatyrev's simulations do by default.
- **The wire.** The SEACAST arms change it, and so do SEACAST's node-level rules wherever they run, §2.5's hybrid included: their HAVEs and acknowledgements ride IDONTWANT frames, so peers must understand them.
- **Publishing.** SEACAST's publisher stripes: it chooses the peers it pushes to among all its peers on the topic (§1.2). A gossipsub publisher sends to its mesh, or through fanout outside a vote subnet. No arm floods.

Gossipsub runs with Prysm's parameters, its default outbound queue of 1,000 gossipsub `RPC` frames a peer included. Table 3a gives the settings.

**Table 3a: gossipsub's settings.**

| setting | value |
|---|---|
| mesh degree `D`, its low and high marks | 8, 6 and 12 (Prysm's) |
| peers that get gossip outside the mesh (`Dlazy`) | 6 (go-libp2p-pubsub's default) |
| message cache: history and gossip windows | 6 and 3 heartbeats (Prysm's) |
| heartbeat | 700 ms (Prysm's) |
| flood publishing | off; a node outside a vote subnet publishes into it through fanout |
| outbound queue a peer | 1,000 `RPC` frames (Prysm's) |
| IHAVE and IDONTWANT messages accepted from a peer in a heartbeat | gossipsub, Gossipsub-Plus and EIP-8529 10 and 1,000 (go-libp2p-pubsub's defaults), whole-message SEACAST 13,836 and 13,836, SEACAST 36,396 and 36,396 |

SEACAST's limits on IHAVE and IDONTWANT messages and on offers held per peer scale with a slot's chunk ids, at three and four times their number. Its kinds share a node's window first come, first served (FIFO): the window grants its slots to the waiting peers in the order they began to wait, whatever kind they send next, so no kind goes ahead of another. Rules that let one kind go first, such as votes first, were tried on a Prysm devnet with slow uplinks, in [*Gossip priorities in Prysm on constrained uplinks*](https://claude.ai/artifact/EVWuARFBgFZTgXRaMY56P1) (slides); this report runs none of them.

SEACAST ran on test binary md5 `a4fad386` at all three seeds. Gossipsub ran on it at seed 1024. At seeds 2048 and 3072 it ran on md5 `0ad4ada1`, which adds the instrument of §2.4. Its only other change that this test runs is in the fork's `doSendRPC`, which now writes a flag only when its value changes. Before the two binaries' runs were read together, two runs at seed 2048 were repeated on `0ad4ada1` and compared with their `a4fad386` runs:

- SEACAST: no p50 and no p90 of a kind, tier and slot moved by more than 14 %; six p99s moved by 17–27 %.
- SEACAST on three kinds (§2.5): slot 2's block moved by 24–44 % at p50 at every tier and up to 50 % at p99. That arm sends the block over gossipsub, as gossipsub sends every kind.

Gossipsub was not rerun on both binaries. Its shares in time agree across the three seeds, which ran on both (Tables 6 and 7). The three added arms each ran on one binary at all three seeds (Table 3). The cells of §2.7–2.9 ran on later builds: SEACAST's on `c52aade4` at every seed; the other arms' on `a4fad386`, `d11cfe66`, `767a12dc` and `c52aade4` at seed 1024 and `c52aade4` at seeds 2048 and 3072, except Gossipsub-Plus's 16-subnet cells, on `d11cfe66` at every seed; and EIP-8529's on `4665c755`, `8e43df0c`, `dbb72eee` and `96ca7868` (Table 15's footnote ⁴). EIP-8529 beside Gossipsub-Plus (§2.5) ran on `a0f7b6bf`, at every seed, with one control on that binary for each of the two arms it joins: EIP-8529 beside plain gossipsub at seed 2048, and Gossipsub-Plus with all 64 aggregates sent (§2.7) at seed 1024.

### 1.4 What is measured

A delivery is a (message, member) pair, the publisher excluded; a member of a message is a node subscribed to its topic. A message cut into chunks is delivered when the member holds enough distinct chunks to rebuild it. "In time" counts the deliveries made by the message's deadline, over a tier's pairs. A delay is the 99th percentile (p99) over a tier's pairs, from the message's release, the undelivered counted as later than any delivery. A p99 is "missed" when more than 1 % of the tier's pairs were still undelivered at the slot's end. For the aggregates, the share in time counts the votes a node holds through the aggregates it received. The bytes are what a node's downlink hands its socket in a slot, that is, the bytes it receives, for the tier's median node.

Each run simulates four slots back to back, so a slot that ends behind shows in the next. The first slot starts cold. A seed fixes the regions, the graph, the topics' members and the publishers.

### 1.5 The runs

**Table 4. The original five-arm runs, with the 12 s drop for Gossipsub-Plus and whole-message SEACAST.**

| arm                | seed | binary     | wall time |
|--------------------|------|------------|-----------|
| gossipsub          | 1024 | `a4fad386` | 43:06     |
| gossipsub          | 2048 | `0ad4ada1` | 1:12:37   |
| gossipsub          | 3072 | `0ad4ada1` | 43:42     |
| SEACAST            | 1024 | `a4fad386` | 53:09     |
| SEACAST            | 2048 | `a4fad386` | 54:08     |
| SEACAST            | 3072 | `a4fad386` | 14:05     |
| Gossipsub-Plus | 1024 | `a4fad386` | 27:48 |
| Gossipsub-Plus | 2048 | `a4fad386` | 27:14 |
| Gossipsub-Plus | 3072 | `a4fad386` | 27:44 |
| EIP-8529 | 1024 | `4665c755` | 8:48 |
| EIP-8529 | 2048 | `4665c755` | 11:19 |
| EIP-8529 | 3072 | `4665c755` | 13:07 |
| whole-message SEACAST | 1024 | `c52aade4` | 11:52 |
| whole-message SEACAST | 2048 | `c52aade4` | 12:04 |
| whole-message SEACAST | 3072 | `c52aade4` | 12:58 |

The runs without the drop use the same seeds and the same binaries as the corresponding runs with the drop. Gossipsub-Plus ran on `a4fad386`, and EIP-8529 beside Gossipsub-Plus on `a0f7b6bf`. We changed only the expiry setting. EIP-8529 kept its own tracking window for the aggregates in both runs (§2.5).

Every run passed its known answers: rc 0, PASS, Wavetank's own checks and the binary's md5. The wall times differ with the machines, their load and runtime settings; none of these changes the simulated links. Reruns of a cell can still differ in the saturated arms: two runs of SEACAST's all-64 cell at seed 3072 read 44.6 and 25.2 % at the 50/25 tier in slot 3 (§2.7; Table 14, footnote ³), so differences of up to about 20 points between such cells are not readings.

### 1.6 What the runs leave out

- **Checking and coding cost nothing.** No signature or proof is made or checked, coding takes no time, and only the votes' validation costs time in PQ-Gasper. In PQ-Orbit we also charge time for validating payload-timeliness votes. Control messages cost bytes but no processing: in an earlier run with the staking operators and the VPS at 200/100 and the columns in 3 + 3 chunks, SEACAST's nodes received about 45,000–50,000 control messages each a slot on average. Measured apart from these runs, Leopard's Reed–Solomon code over GF(2^8), the code SEACAST is moving to, encodes a 1 MiB object in 64 data chunks in about 1.2 ms and rebuilds it from half its chunks in about 1.8 ms, on one core of a server CPU (AMD EPYC 9254).
- **Chunk checks are not simulated.** Each protocol here lets a node check a chunk on its own before it forwards it: the payload's against the root its builder commits to in the bid (EIP-8411), the aggregates' against the root in the aggregator's signed header (EIP-8529), the block's against a descriptor its proposer commits to under the block's body root, sent with the signed block header and the descriptor's inclusion proof (the block EIP), and a column by its KZG proofs. These runs neither run those checks nor charge their time, and no node sends a polluted chunk. A check on its own can't catch one case: an aggregator that signs a root over an invalid proof, whose chunks nodes forward until one rebuilds the proof and checks it. That isn't simulated either; SEACAST's defences against withholding and lying peers were tested in other runs (next bullet).
- **Every node in these runs is honest and follows the rules,** the aggregators included, which hold back when an aggregate they hold covers their votes. Adversaries ran in other studies. In leansim, 20 % and 40 % of 928 hosts withheld (announced but never answered a request) or lied (announced every chunk too), against the aggregates' proofs (*WOOF protocol variants: performance and adversarial evaluation*, notes.ethereum.org, 3 December 2026). On PQ-Orbit's network of 1,000 nodes, in one slot of the 128 columns and one vote, 50 % or 80 % of the nodes held back every column they hadn't published: they announced truthfully what they held and never sent it. That ran under gossipsub, seacast-go and SEACAST, at 50 % at three to six seeds and at 80 % at three seeds (one for SEACAST) (*pq-orbit's slot off gossipsub: first simulations*, §6, unpublished). This report's own slot has no adversary yet.
- **Each node's uplink is set from its tier.** SEACAST uses it in two ways: as a category, at least 500 Mbps or not, which sets how many peers a node pushes to (6 or 2), and as a rough rate, which caps what it keeps in flight at about one round trip of its uplink (its rate over a fixed 112 ms round trip plus a 20 ms target). Neither needs an exact figure; a deployed node would set an estimate or measure it. The runs set it to the tier's rate, and nothing is measured while they run. The fork also has a window driven by measured queueing delay, which needs no rate; it doesn't run here. How far off an estimate can be before the results change is not tested. A node's link carries only this traffic.
- **In the base case the large messages come from a 10 Gbps operator node.** One operator node a slot publishes the block, the payload and the columns, and every aggregator is an operator node. Other runs published from slower nodes. In this report's slot without the columns, a node of each tier, the 50/25 home tier included, published the block and the payload under SEACAST at three seeds, and every tier had both in time. In PQ-Orbit's slot, a 100/50 builder (50 Mbps up) published the payload and the columns at one seed. In both this report's slot and pq-orbit's, a 50/25 home builder published the 1.68 MB payload at three seeds, under gossipsub, Gossipsub-Plus and SEACAST, and in PQ-Gasper with EIP-8529 beside both gossipsub and Gossipsub-Plus (§2.10). A separate study, of the block's fast path, sent a post-quantum block of 1,945,990 B (the cap at 1,894 B signatures, the signatures as plain chunks of 16 KiB that the proposer pushes to 2 peers each) from a 50/25 home proposer to 1,000 nodes at three seeds, without PQ-Orbit's votes. Every node had it by 3 s when the payload beside it was one message or SEACAST chunks, the last node 18 ms before the cutoff at one seed, and 949–993 of 999 nodes when the payload was 64 gossipsub messages. Four runs of one such cell at 1.23 MB moved the last node by about 0.75 s, so a rerun could leave a home node past 3 s. What isn't run in this report's slot is a slower publisher of the columns, a slower publisher of the block under any arm but SEACAST, and a home builder under whole-message SEACAST.
- **Messages are released together.** The votes all leave at 3 s and the payload-timeliness votes at 9 s. Releases spread over time ran only for the aggregates: here the four aggregators of a committee 0.6 s apart (§1.2), and in the WOOF note's four staggered proofs. Millions of pubsub RPCs a slot are dropped across the network under every arm, at the outbound queue to a peer or otherwise; at seed 2048, 2.1–2.5 million under gossipsub and 2.6–4.3 million under SEACAST. The results count what arrived.
- **Drops and priorities are for further study.** In the original comparison Gossipsub-Plus and whole-message SEACAST drop a slot's unsent votes, aggregates and payload-timeliness votes at 12 s, before any proposer can include an aggregate (§2.8). The EIP-8529 package tracks an aggregate for 36.5 s from the start of the slot. The base case without the drop cannot tell us how many late votes would reach a later proposer. SEACAST's kinds share a node's window first come, first served (§1.3). Which messages a node should keep sending and how the node should share its uplink among kinds remain open questions.
- **Two of the 16 vote subnets.** The slot carries the votes of 2 committees' subnets, and the 16 aggregate committees reuse them (§1.2). §2.9 runs all 16 at three seeds.
- **A payload of 1 MiB.** Every run in §2.1–§2.9 carries a 1,048,576 B payload. §2.10 gives runs at 1.68 and 5.6 MB in this report's slot, and at sizes up to the most a gossip message carries in PQ-Orbit's slot.

## 2. Results

### 2.1 In time

SEACAST delivered every kind in time at the 100/50 and 50/25 tiers, in every slot of every seed. Two arms come close with the 12 s drop. Whole-message SEACAST delivers 99.7 % or more of every kind there, and Gossipsub-Plus 94.7 % or more. Both drop each slot's unsent votes, aggregates and payload-timeliness votes at 12 s. Table 7a shows how much that rule matters for Gossipsub-Plus. EIP-8529 carries the aggregates at both tiers, but its other kinds travel on gossipsub and fall short with it. Gossipsub falls short there, and the shortfall grows from slot to slot. Table 5 gives the least share over 3 seeds × 4 slots, Tables 6 and 7 give the two tiers slot by slot, and Figure 1 shows them.

**Table 5. Share in time, the least over 3 seeds × 4 slots. Gossipsub-Plus and whole-message SEACAST use the 12 s drop.**

| kind (deadline) | tier | gossipsub | Gossipsub-Plus | EIP-8529 | SEACAST | whole-message SEACAST |
|---|---|---|---|---|---|---|
| block (3 s) | 100/50 | 85 % | 100 % | 100 % | 100 % | 100 % |
| block (3 s) | 50/25 | 1 % | 100 % | 4 % | 100 % | 100 % |
| payload (6 s) | 100/50 | 8 % | 100 % | 100 % | 100 % | 100 % |
| payload (6 s) | 50/25 | 0 % | 100 % | 0 % | 100 % | 100 % |
| data columns (6 s) | 100/50 | 98.8 % | 100 % | 100 % | 100 % | 100 % |
| data columns (6 s) | 50/25 | 77.4 % | 100 % | 98.4 % | 100 % | 100 % |
| votes (5 s) | 100/50 | 4.4 % | 94.7 % | 61.9 % | 100 % | 99.8 % |
| votes in the aggregates (12 s) | 100/50 | 6 % | 100 % | 100 % | 100 % | 100 % |
| votes in the aggregates (12 s) | 50/25 | 0.1 % | 98.7 % | 97.9 % | 100 % | 99.7 % |
| payload-timeliness votes (12 s) | 100/50 | 52.3 % | 100 % | 99.9 % | 100 % | 100 % |
| payload-timeliness votes (12 s) | 50/25 | 1.6 % | 98.4 % | 1.8 % | 100 % | 99.8 % |

The 50/25 tier holds no vote-subnet members, so it has no row for the votes. The 100/50 tier has twelve vote members, six in each subnet, so its share of the votes rests on twelve nodes a run.

![Eleven panels, six for the 100/50 tier and five for the 50/25 tier, each showing one kind's share in time in slots 1 to 4 for five arms: gossipsub, paced disciplined gossipsub, EIP-8529, SEACAST and whole-message SEACAST. SEACAST, paced disciplined gossipsub and whole-message SEACAST stay at or near 100 % in every panel and slot. Gossipsub falls from slot 2 on at both tiers, most steeply for the payload at 100/50 and for every kind at 50/25. EIP-8529 keeps the votes in the aggregates near 100 %, but at 50/25 its block falls to 4–48 % and its payload to 0 % from slot 2; at 100/50 its votes reach 62–83 %.](https://raw.githubusercontent.com/cskiraly/eth-networking-studies/5603fbce3edaea356a83fba7ff957ffd6da137c6/fullslot/figures/fig_share_by_slot.png)

**Figure 1: each kind's share in time at the 100/50 and 50/25 tiers, slot by slot (Tables 6 and 7).** Each bar runs from the least to the most of the three seeds; the marker is their median, and a line joins an arm's medians from slot to slot except where both are 100 %. The 50/25 tier has no vote members. Both Gossipsub-Plus and whole-message SEACAST use the 12 s drop.

**Table 6: the 100/50 tier, share in time by slot (least to most over 3 seeds).**

| kind (deadline) | arm | slot 1 | slot 2 | slot 3 | slot 4 |
|---|---|---|---|---|---|
| block (3 s) | gossipsub | 100 % | 99–100 % | 92–96 % | 85–91 % |
|  | Gossipsub-Plus | 100 % | 100 % | 100 % | 100 % |
|  | EIP-8529 | 100 % | 100 % | 100 % | 100 % |
|  | SEACAST | 100 % | 100 % | 100 % | 100 % |
|  | whole-message SEACAST | 100 % | 100 % | 100 % | 100 % |
| payload (6 s) | gossipsub | 100 % | 49–64 % | 17–26 % | 8–17 % |
|  | Gossipsub-Plus | 100 % | 100 % | 100 % | 100 % |
|  | EIP-8529 | 100 % | 100 % | 100 % | 100 % |
|  | SEACAST | 100 % | 100 % | 100 % | 100 % |
|  | whole-message SEACAST | 100 % | 100 % | 100 % | 100 % |
| data columns (6 s) | gossipsub | 100 % | 100 % | 99.6–99.9 % | 98.8–99.5 % |
|  | Gossipsub-Plus | 100 % | 100 % | 100 % | 100 % |
|  | EIP-8529 | 100 % | 100 % | 100 % | 100 % |
|  | SEACAST | 100 % | 100 % | 100 % | 100 % |
|  | whole-message SEACAST | 100 % | 100 % | 100 % | 100 % |
| votes (5 s) | gossipsub | 72.1–82.9 % | 17.1–20 % | 8.5–10.4 % | 4.4–7.8 % |
|  | Gossipsub-Plus | 97.6–99.2 % | 96.6–97.7 % | 94.7–97.7 % | 98.3–99.2 % |
|  | EIP-8529 | 73.3–83.1 % | 61.9–83 % | 62–80.8 % | 66.3–79.6 % |
|  | SEACAST | 100 % | 100 % | 100 % | 100 % |
|  | whole-message SEACAST | 99.8–100 % | 100 % | 100 % | 99.9–100 % |
| votes in the aggregates (12 s) | gossipsub | 87.9–92.9 % | 47.6–52.6 % | 13.6–19 % | 6–10.2 % |
|  | Gossipsub-Plus | 100 % | 100 % | 100 % | 100 % |
|  | EIP-8529 | 100 % | 100 % | 100 % | 100 % |
|  | SEACAST | 100 % | 100 % | 100 % | 100 % |
|  | whole-message SEACAST | 100 % | 100 % | 100 % | 100 % |
| payload-timeliness votes (12 s) | gossipsub | 83.7–85.3 % | 67.4–71.3 % | 59.3–60.4 % | 52.3–59.4 % |
|  | Gossipsub-Plus | 100 % | 100 % | 100 % | 100 % |
|  | EIP-8529 | 100 % | 100 % | 100 % | 99.9–100 % |
|  | SEACAST | 100 % | 100 % | 100 % | 100 % |
|  | whole-message SEACAST | 100 % | 100 % | 100 % | 100 % |

**Table 7: the 50/25 tier, share in time by slot (least to most over 3 seeds).**

| kind (deadline) | arm | slot 1 | slot 2 | slot 3 | slot 4 |
|---|---|---|---|---|---|
| block (3 s) | gossipsub | 100 % | 6–12 % | 1–5 % | 1–4 % |
|  | Gossipsub-Plus | 100 % | 100 % | 100 % | 100 % |
|  | EIP-8529 | 100 % | 30–48 % | 4–24 % | 15–18 % |
|  | SEACAST | 100 % | 100 % | 100 % | 100 % |
|  | whole-message SEACAST | 100 % | 100 % | 100 % | 100 % |
| payload (6 s) | gossipsub | 60–80 % | 0 % | 0 % | 0 % |
|  | Gossipsub-Plus | 100 % | 100 % | 100 % | 100 % |
|  | EIP-8529 | 71–81 % | 0 % | 0 % | 0 % |
|  | SEACAST | 100 % | 100 % | 100 % | 100 % |
|  | whole-message SEACAST | 100 % | 100 % | 100 % | 100 % |
| data columns (6 s) | gossipsub | 100 % | 90.4–92.6 % | 77.4–80.6 % | 80.3–83.3 % |
|  | Gossipsub-Plus | 100 % | 100 % | 100 % | 100 % |
|  | EIP-8529 | 100 % | 99.5–99.9 % | 98.4–99.6 % | 98.5–99.8 % |
|  | SEACAST | 100 % | 100 % | 100 % | 100 % |
|  | whole-message SEACAST | 100 % | 100 % | 100 % | 100 % |
| votes in the aggregates (12 s) | gossipsub | 26.4–33.6 % | 0.6–0.8 % | 0.1–0.8 % | 0.9–1.7 % |
|  | Gossipsub-Plus | 98.7–99.5 % | 99.6–99.8 % | 99.1–99.6 % | 99.3–99.6 % |
|  | EIP-8529 | 97.9–99.9 % | 99.8–99.9 % | 99.8–99.9 % | 99.9–100 % |
|  | SEACAST | 100 % | 100 % | 100 % | 100 % |
|  | whole-message SEACAST | 100 % | 100 % | 100 % | 99.7–100 % |
| payload-timeliness votes (12 s) | gossipsub | 40.6–44.2 % | 6.3–7.9 % | 1.6–1.8 % | 3.1–4.8 % |
|  | Gossipsub-Plus | 99.2–99.5 % | 99.4–99.6 % | 98.4–98.8 % | 98.8–99.5 % |
|  | EIP-8529 | 32.7–40.1 % | 3.7–6.8 % | 1.8–2.6 % | 2.3–2.5 % |
|  | SEACAST | 100 % | 100 % | 100 % | 100 % |
|  | whole-message SEACAST | 99.8–100 % | 100 % | 100 % | 99.9–100 % |

Slot 1 starts cold. Gossipsub falls at both tiers. From slot 2 its 50/25 tier gets at most 12 % of the block, the payload, the payload-timeliness votes and the votes in the aggregates in time, and 77–93 % of the columns. Gossipsub-Plus and whole-message SEACAST keep every kind at 94.7 % or more at both tiers, in every slot. EIP-8529 keeps the votes in the aggregates at 97.9 % or more, while at 50/25 its block falls to 4–48 % from slot 2, its payload to none, and its payload-timeliness votes to under 7 %. Its votes reach 61.9–83.1 % of the 100/50 tier in time, against gossipsub's 4.4–82.9 %.

**What happens without the 12 s drop?** We ran the same PQ-Gasper slot again. The first slot starts with empty queues in both runs. By slot 3, only 9–17 of the 100 nodes at 50/25 received the payload by 6 s under Gossipsub-Plus without the drop. Moving just the aggregates to EIP-8529 brought that count back to 99–100.

**Table 7a. PQ-Gasper at 50/25 with a 1 MiB payload.** Each entry gives the share in time in slots 1 / 2 / 3 / 4, from the least to the most over the three seeds.

| kind and cutoff | Gossipsub-Plus with the drop | Gossipsub-Plus without the drop | EIP-8529 + Gossipsub-Plus without the drop |
|---|---|---|---|
| block (3 s) | 100 % throughout | 100 / 99–100 / 98–100 / 98–99 % | 100 % throughout |
| payload (6 s) | 100 % throughout | 100 / 51–59 / 9–17 / 25–37 % | 100 / 93–100 / 99–100 / 100 % |
| data columns (6 s) | 100 % throughout | 100 / 100 / 100 / 99.9–100 % | 100 % throughout |
| votes in the aggregates (12 s) | 98.7–99.5 / 99.6–99.8 / 99.1–99.6 / 99.3–99.6 % | 99.3–99.9 / 70.8–76.4 / 27.1–32.9 / 44.3–48.5 % | 99.9–100 / 100 / 100 / 100 % |
| payload-timeliness votes (12 s) | 99.2–99.5 / 99.4–99.6 / 98.4–98.8 / 98.8–99.5 % | 99.3–99.9 / 92.3–94.6 / 76.2–80 / 83.8–88.7 % | 89.2–99.1 / 99.9–100 / 99.8–100 / 99.8–100 % |

We round shares to one decimal place. In the last column EIP-8529 carries the aggregates and Gossipsub-Plus carries every other kind. At 100/50 the share of votes received by 5 s was 94.7–99.2 % with the drop, 92.8–98.9 % without the drop and 94.9–99.5 % with EIP-8529 beside Gossipsub-Plus without the drop.

We counted votes up to the slot boundary in these runs. We cannot tell how many late votes a proposer would lose with the drop. We count late votes separately in §2.8, with all 64 aggregates sent.

### 2.2 Delay

Figure 2 shows the p99 delay of each kind at each tier in slots 2–4, for the five arms, and Table 8 gives the medians. Both count each aggregate message a node receives, not the votes in it. A node that ignores an aggregate because one it holds already covers its votes counts that aggregate as undelivered, although it holds the votes. Extra aggregates therefore weigh on an arm's aggregates here, where Tables 5–7, which count the votes, don't see them.

![Six panels, one per kind, each showing the p99 delay by tier on a log scale for five arms: gossipsub, paced disciplined gossipsub, EIP-8529, SEACAST and whole-message SEACAST. SEACAST stays between about 0.2 and 1.7 seconds at every tier. Gossipsub and EIP-8529 rise steeply at the 100/50 and 50/25 tiers, where many of their values sit in a grey band at the top that marks more than 1 % of deliveries missed by the slot's end. Paced disciplined gossipsub and whole-message SEACAST stay below the band for most kinds, but their aggregates' bars reach it at several tiers. At the staking operators and the VPS the arms are close, except whole-message SEACAST's block and payload, which take longer.](https://raw.githubusercontent.com/cskiraly/eth-networking-studies/5603fbce3edaea356a83fba7ff957ffd6da137c6/fullslot/figures/fig1_p99_six_arms.png)

**Figure 2: the p99 delay from release, by tier, in slots 2–4, on a log scale.** Each bar runs from the least to the most of nine values (3 seeds × 3 slots); the marker is their median. A value in the grey band is missed: more than 1 % of the tier's pairs were undelivered at the slot's end. A bar that reaches the band has no time scale beyond its edge. Gossipsub-Plus and whole-message SEACAST drop unsent votes, aggregates and payload-timeliness votes at 12 s, and a dropped message counts as undelivered.

**Table 8: p99 delay from release (ms) in slots 2–4, the median over 3 seeds × 3 slots.** "missed (n of 9)" means the median and n of the nine values are missed.

| kind | arm | Staking operators | VPS | 200/100 | 100/50 | 50/25 |
|---|---|---|---|---|---|---|
| Block | gossipsub | 361 | 364 | 495 | 3,515 | 6,311 |
|  | Gossipsub-Plus | 361 | 379 | 406 | 465 | 1,033 |
|  | EIP-8529 | 357 | 346 | 388 | 680 | 4,575 |
|  | SEACAST | 243 | 243 | 232 | 239 | 326 |
|  | whole-message SEACAST | 634 | 549 | 551 | 584 | 832 |
| Payload | gossipsub | 754 | 736 | 1,110 | 7,046 | missed (9 of 9) |
|  | Gossipsub-Plus | 772 | 785 | 871 | 1,216 | 2,309 |
|  | EIP-8529 | 733 | 734 | 951 | 2,299 | missed (9 of 9) |
|  | SEACAST | 431 | 391 | 412 | 617 | 1,100 |
|  | whole-message SEACAST | 984 | 927 | 847 | 1,081 | 1,618 |
| Data columns | gossipsub | 199 | 197 | 231 | 3,597 | missed (7 of 9) |
|  | Gossipsub-Plus | 190 | 197 | 214 | 275 | 569 |
|  | EIP-8529 | 191 | 194 | 212 | 297 | 4,484 |
|  | SEACAST | 241 | 230 | 236 | 275 | 468 |
|  | whole-message SEACAST | 245 | 251 | 267 | 259 | 441 |
| Payload-timeliness votes | gossipsub | 415 | 420 | 1,953 | missed (9 of 9) | missed (9 of 9) |
|  | Gossipsub-Plus | 230 | 227 | 434 | 1,288 | 2,933 (4 of 9 missed) |
|  | EIP-8529 | 686 | 688 | 696 | 1,327 | missed (9 of 9) |
|  | SEACAST | 271 | 270 | 330 | 490 | 1,007 |
|  | whole-message SEACAST | 282 | 280 | 357 | 519 | 1,691 |
| Votes | gossipsub | 297 | 956 | 1,455 | missed (9 of 9) | no members |
|  | Gossipsub-Plus | 229 | 887 | 1,137 | 2,144 | no members |
|  | EIP-8529 | 254 | 903 | 1,485 | 6,310 (1 of 9 missed) | no members |
|  | SEACAST | 346 | 668 | 681 | 1,133 | no members |
|  | whole-message SEACAST | 343 | 664 | 677 | 1,049 | no members |
| Aggregates | gossipsub | 505 | 542 | 2,839 (3 of 9 missed) | missed (9 of 9) | missed (9 of 9) |
|  | Gossipsub-Plus | 535 (1 of 9 missed) | 562 (1 of 9 missed) | 997 (1 of 9 missed) | 1,803 (1 of 9 missed) | 4,448 (1 of 9 missed) |
|  | EIP-8529 | 1,029 | 1,028 | 1,081 | 1,362 | missed (8 of 9) |
|  | SEACAST | 396 | 427 | 625 | 899 | 1,629 |
|  | whole-message SEACAST | 515 | 512 | 762 | 1,208 | 2,901 (1 of 9 missed) |

The medians in Table 8 fall into three groups. Gossipsub-Plus and whole-message SEACAST use the 12 s drop.

- **The block, the payload and the aggregates** arrive sooner with SEACAST than with any other arm, at every tier. The gap grows as the tiers get slower: the block takes 243 ms at the staking operators and 326 ms at 50/25 with SEACAST, against 361 ms and 6,311 ms with gossipsub. At 50/25 the next soonest are whole-message SEACAST (block 832 ms, payload 1,618 ms, aggregates 2,901 ms) and Gossipsub-Plus (1,033, 2,309 and 4,448 ms).
- **At the two slow tiers** gossipsub and EIP-8529 fall far behind. At 50/25 both miss the payload's and the payload-timeliness votes' p99 in every slot of every seed, and gossipsub misses several kinds at 100/50 too. EIP-8529's aggregates hold to 1,362 ms at 100/50 and are missed at 50/25 in 8 of the 9 values: its nodes there still hold 97.9 % or more of the votes through the aggregates (Table 7), but not every aggregate message. Gossipsub-Plus and whole-message SEACAST keep every kind's median below the band. Gossipsub-Plus misses the payload-timeliness votes' p99 at 50/25 in 4 of the 9 values and the aggregates' in one at every tier; whole-message SEACAST misses the aggregates' in one at 50/25.
- **At the staking operators and the VPS** the arms are close. One of the gossipsub-based arms is sooner than SEACAST for the votes, the columns and the payload-timeliness votes, by up to 0.12 s: Gossipsub-Plus's votes take 229 ms at the staking operators against SEACAST's 346 ms. Whole-message SEACAST, which sends each message in one piece, is the slowest of the five for the block and the payload there: 634 ms and 984 ms at the staking operators.

**Without the drop**, the median of the nine block p99s at 50/25 rose from 1,033 to 2,843 ms under Gossipsub-Plus. The payload's p99 rose from 2,309 to 7,608 ms. The payload has 5 s to travel. With EIP-8529 carrying the aggregates and no drop, the medians were 1,885 ms for the block and 4,302 ms for the payload.

SEACAST's largest p99 in slots 2–4, over every kind, tier, slot and seed, is 1,704 ms: the aggregates at 50/25 in slot 3 at seed 2048.

### 2.3 Bandwidth

Figure 3 shows the bytes the tier's median node receives in a slot, and how many fewer SEACAST's receives than each other arm's. Each saving pairs a slot of a seed with the same slot at the same seed. Figure 3 and Table 9 use the original runs with the 12 s drop for Gossipsub-Plus and whole-message SEACAST.

![Left: megabytes received a slot by the median node of each tier for five arms: gossipsub, paced disciplined gossipsub, EIP-8529, SEACAST and whole-message SEACAST. SEACAST is lowest at every tier but the staking operators, about 20 MB at the home tiers, with whole-message SEACAST next at about 21-40 MB. Gossipsub reaches the dashed 'link full' line at 100/50 (150 MB) and at 50/25 (75 MB), and EIP-8529 reaches it at 50/25. Right: SEACAST's saving in percent against each other arm. Against the three gossipsub-based arms it runs from about 20-47 % at the staking operators to about 33-87 % at the home tiers; against whole-message SEACAST from about -12 to 3 % at the staking operators to 7-49 % at the home tiers.](https://raw.githubusercontent.com/cskiraly/eth-networking-studies/5603fbce3edaea356a83fba7ff957ffd6da137c6/fullslot/figures/fig3_bytes_six_arms.png)

**Figure 3: the bytes the tier's median node receives in a slot (left) and SEACAST's saving against each other arm (right).** Each bar runs from the least to the most of twelve values (3 seeds × 4 slots); the marker is their median. "link full" marks the downlink's whole capacity over a 12-s slot.

**Table 9: bytes received a slot (MB, the tier's median node), least to most over 3 seeds × 4 slots, and SEACAST's saving at the same seed and slot.**

| tier | gossipsub | Gossipsub-Plus | EIP-8529 | SEACAST | whole-message SEACAST |
|---|---|---|---|---|---|
| Staking operators | 131.2–170.6 | 120.3–141.2 | 119.1–136.1 | 70.2–105.5 | 64.1–108.4 |
| VPS | 51.5–79.1 | 43.6–46.5 | 33.1–35.3 | 18.8–28.9 | 22.3–42.9 |
| 200/100 | 67.5–157.6 | 49.2–53.0 | 35.3–37.4 | 17.5–24.2 | 20.6–40.4 |
| 100/50 | 74.8–150.0 | 56.1–61.3 | 44.8–52.6 | 19.3–22.3 | 22.2–36.0 |
| 50/25 | 67.2–75.0 | 41.8–48.4 | 66.8–75.0 | 18.6–21.2 | 29.0–36.6 |
| *SEACAST: fewer, Staking operators* | 28.6–46.5 % | 24.2–41.6 % | 20.3–41.3 % | | −11.6–2.7 % |
| *VPS* | 44.8–65.4 % | 33.9–57.8 % | 12.7–45.5 % | | −2.5–32.9 % |
| *200/100* | 71.2–84.8 % | 53.4–64.4 % | 32.8–53.2 % | | 7.0–40.6 % |
| *100/50* | 74.1–87.1 % | 62.5–67.4 % | 55.1–63.3 % | | 9.0–46.4 % |
| *50/25* | 68.6–75.2 % | 49.5–61.1 % | 68.4–75.2 % | | 30.0–48.9 % |

From slot 2, gossipsub's median node at 100/50 and 50/25 receives at the downlink's full rate for the whole slot. Where an arm fills its link, its count is set by the link, not by what the arm would send, and the saving is measured against that capped count. EIP-8529's median node at 50/25 fills its link too, from slot 2 at every seed. Gossipsub-Plus's and whole-message SEACAST's never fill it at a home tier.

Against Gossipsub-Plus and EIP-8529, SEACAST's median node receives about half to three quarters fewer bytes at the 100/50 and 50/25 tiers (49.5–75.2 %), and a fifth to two fifths fewer at the staking operators (20.3–41.6 %). Against whole-message SEACAST, which carries SEACAST's rules without chunks or a code, it receives 7–49 % fewer at the three home tiers. At the staking operators and the VPS either can receive less: at the staking operators the median of whole-message SEACAST's twelve values is 89.4 MB against SEACAST's 98.9 MB, and whole-message SEACAST's node received up to 10.4 % less in a case; at the VPS SEACAST's saving ranges from −2.5 to 32.9 %.

These counts include every copy. A 50/25 node needs 7,183,360 B of messages a slot (7.2 MB): the block's 274,432 B, the payload's 1,048,576 B, 8 columns of 43,008 B, 16 aggregates of 266,240 B and 512 payload-timeliness votes of 2,454 B; it holds no vote subnet. SEACAST's median node there receives 18.6–21.2 MB, 2.6–3.0 times that.

**Without the drop, Gossipsub-Plus fills the 50/25 downlink from slot 2 on.** The median node received 74.8–75.0 MB a slot in slots 2–4, against 46.7–48.4 MB with the drop. A 50 Mbps downlink carries 75 MB in 12 s. With EIP-8529 carrying the aggregates and no drop, the median node received 59.9–68.2 MB in slot 2 and 49.1–52.2 MB in slots 3 and 4.

### 2.4 Traffic over time in the slot

The runs at seeds 2048 and 3072 on `0ad4ada1` carry an instrument that counts each node's traffic in bins of 50 ms from the slot's start, by kind of message and by type of control message. Figures 4 and 5 use one run of each arm at seed 2048 that also counts the bytes each node's link carries. Figure 4 shows, for a node of the 100/50 and 50/25 tiers, the data it sent and received, by kind, the control messages it sent and received, and every byte its link carried, over the four slots: what it sent above the line, and what it received below it.

![Ten panels: five arms (gossipsub, paced disciplined gossipsub, EIP-8529, SEACAST, whole-message SEACAST) by two tiers (100/50 and 50/25). Each shows the Mbps a node sent, stacked by kind above a zero line, and received, stacked by kind below it, over four 12-second slots, with a dotted line for control messages and a solid line for the bytes the link carried on each side. Under gossipsub the downlink runs at or near its rate for most of the time after the aggregates' release, the sent stack rises to nearly five times the uplink, and the received stack can lag the link's line and spike above it. Under paced disciplined gossipsub the aggregates' release spikes the sent stack as high, the links run full after it, and they fall idle before the next slot. Under EIP-8529 the 50/25 tier's downlink stays near its rate through most of each slot, and its control line rises to near the uplink. Under SEACAST and whole-message SEACAST each kind is a short spike after its release, sent and received alike, the stacks follow the link line, and the link is idle between spikes.](https://raw.githubusercontent.com/cskiraly/eth-networking-studies/5603fbce3edaea356a83fba7ff957ffd6da137c6/fullslot/figures/fig4_traffic_2048.png)

**Figure 4: the data a node sent (above the line) and received (below it), by kind, its control messages, and the bytes its link carried, in Mbps averaged over 500 ms; the five arms, seed 2048, slots 1–4.** A node's rate is the tier's mean: the bytes of the tier's 100 nodes in a bin, divided by 100 and by the bin's length. The thin vertical lines mark the slots' starts, and the dashed lines the tier's uplink (above) and downlink (below). The panels of a tier share one scale. The stacks count a message when the node queues it and when its last byte arrives; the solid line counts bytes as the link carries them. Each arm's run comes from its own build, as its other runs do.

The instrument counts a received message's bytes when its last byte has arrived, so a whole message on gossipsub appears in the bin where its last byte arrived. A 500 ms average can then exceed the link's rate, and a slow message appears late, or not at all while it is still arriving. It counts a sent message or chunk when the node puts it in its queue for a peer, not when the link carries it, and a chunk cancelled from the queue later still counts. The solid line counts every byte, headers included, as the node's link carries it. Under gossipsub, for example, the 100/50 node queued nearly five times its uplink's rate when the aggregates go out. SEACAST's chunks, of at most 16 KiB of data before framing (2 KiB for the columns), arrive soon after they start, so its stacks sit close to the link's line.

- **Gossipsub:** from slot 2 a slot's data has not finished arriving when the next slot starts. At each slot's end, the 50/25 tier's median node still held up to 84 MB of part-received messages. The aggregates and the payload-timeliness votes of one slot overlap the next slot's block and payload.
- **Gossipsub-Plus with the 12 s drop.** the aggregates' release queues as much as under gossipsub, but a slot's data has mostly arrived before the next slot starts. At each slot's end the 50/25 tier's median node still held 4.2–5.5 MB of part-received messages.
- **EIP-8529:** the 50/25 tier's downlink runs near its rate through most of each slot, and at each slot's end its median node still held 32–39 MB of part-received messages.
- **SEACAST:** each kind arrives in a burst after its release, and the link is idle between bursts. At every slot's end the 50/25 tier's median node held no part-received message. Whole-message SEACAST looks the same, with at most 0.5 MB part-received at a slot's end.
- **Control messages:** they stay under 12 Mbps for the mean node of these two tiers in a 500 ms average, in every arm but EIP-8529. There the package's metadata messages reach 23 Mbps sent at the 100/50 tier and 21 Mbps at the 50/25 tier, near the uplink. Under SEACAST, where every kind's chunks are announced and asked for, that node receives about 2 MB of control messages a slot, against under 1 MB under gossipsub. SEACAST's control messages are not yet optimized, for example by coalescing them or by an encoding suited to each kind of traffic.

Figure 5 sums the same runs up over the four slots, for every tier: the MB a node sent and received each second, by kind and for its control messages, and what its link carried. In most arms and tiers the node queued more than its link carried: a message or chunk counts as sent when it is queued, even if it is cancelled from the queue later or is still there at the end. In proportion, the gap is largest under SEACAST at the staking operators and the VPS (1.3 and 1.6 times), and under Gossipsub-Plus and gossipsub at the 50/25 tier (1.7 and 1.4 times). Under EIP-8529 at every tier, and under Gossipsub-Plus at the staking operators, the queue and the link agree within 5 %: the link adds its framing and headers, and little is cancelled. On the received side, under gossipsub the link received 16–71 % more than arrived whole at the three slowest tiers, most of the rest in messages cut short or still arriving when the run ended, and under EIP-8529 23 % more at the 50/25 tier. Otherwise it received 4–11 % more, at every tier and in every arm.

![Five panels, one per tier (staking operators, VPS, 200/100, 100/50, 50/25), each with one bar for each of the five arms (gossipsub, paced disciplined gossipsub, EIP-8529, SEACAST, whole-message SEACAST): the MB/s a node sent, stacked by kind above a zero line, and received, stacked by kind below it, with a mark across each bar for the bytes the link carried. The sent bars mostly rise above the link's mark: under SEACAST most at the staking operators and the VPS, under paced disciplined gossipsub and gossipsub most at the 50/25 tier; under EIP-8529 they meet it. Under gossipsub the received bars stay well inside the link's mark at the slower tiers, most at the 50/25 tier, and under EIP-8529 at the 50/25 tier; under the other arms they are close to it. Under SEACAST and whole-message SEACAST the bars are the smallest at every tier but the staking operators.](https://raw.githubusercontent.com/cskiraly/eth-networking-studies/5603fbce3edaea356a83fba7ff957ffd6da137c6/fullslot/figures/fig5_volume_2048.png)

**Figure 5: a node's traffic over the four slots of seed 2048 under the five arms, in MB/s: what it sent (above the line) and received (below it), by kind and for its control messages, and the bytes its link carried (the mark across each bar).** A node is the tier's mean node. The bars date bytes as Figure 4 does: a message or chunk queued and never sent counts as sent, and the bytes of a message still arriving at the end count only on the link. Each tier has its own scale. Each arm's run comes from its own build, as its other runs do.

### 2.5 SEACAST on three kinds

This section adds a hybrid arm. It carries only the votes, the aggregates and the payload on SEACAST, and sends the block, the columns and the payload-timeliness votes whole on gossipsub, under SEACAST's node-level rules: the window of bytes in flight, paced gossip, the HAVE bitmaps and the heartbeat limits (§1.3). So it shows what changing the protocol for only some message types gains, and what moving the other three kinds to SEACAST as well adds. It ran on SEACAST's binary (`a4fad386`), with these settings changed:

**Table 10: SEACAST on three kinds against SEACAST.**

| setting                                   | SEACAST on three kinds          | SEACAST                                                              |
|-------------------------------------------|---------------------------------|----------------------------------------------------------------------|
| kinds on SEACAST (`SMSG_SEG_KINDS`)       | votes, aggregates, payload      | votes, aggregates, payload, block, columns, payload-timeliness votes |
| shapes (`SMSG_SEG_SHAPES`)                | aggregates 17+17, payload 64+64 | also block 17+17, columns 21+21, payload-timeliness votes 1+0        |
| control-message limits (IHAVE, IDONTWANT) | 20,553                          | 36,396                                                               |
| offers held per peer                      | 27,404                          | 48,528                                                               |
| sharing among SEACAST's kinds             | FIFO                            | FIFO                                                                 |

Like SEACAST, it delivered every kind in time at 100/50 and 50/25, in every slot of every seed, and sent 16 aggregates in every slot. Figure 6 compares each case's p99: the three-kind arm's divided by SEACAST's, for every tier, slot and seed. Above 1× the case is sooner with SEACAST.

![For each kind, one mark per tier, slot and seed showing the three-kind arm's p99 divided by SEACAST's p99 on a log scale. All block marks are above 1; payload, columns and payload-timeliness votes are mostly above 1 at the slow tiers; votes and aggregates cluster around 1.](https://raw.githubusercontent.com/cskiraly/eth-networking-studies/5603fbce3edaea356a83fba7ff957ffd6da137c6/fullslot/figures/fig2_speedup.png)

**Figure 6: the three-kind arm's p99 ÷ SEACAST's p99, for every tier, slot and seed.** Hollow marks are slot 1.

- **The block** is sooner with SEACAST in all 60 cases. In slots 2–4 it is 1.3–2.9× sooner, most at the 50/25 tier (2.06–2.86 there), and in slot 1 up to 4.6× sooner.
- **The payload, the columns and the payload-timeliness votes** gain at the slow tiers. At 100/50 and 50/25 they are sooner or level in 69 of 72 cases, by up to 1.5×. At the staking operators, the VPS and 200/100 they are mixed, within 0.2 s either way, and the payload-timeliness votes are later at the staking operators and the VPS.
- **The votes and the aggregates** were on SEACAST in both arms, and they move both ways. Both stay within 0.25 s either way.

**Table 11: bytes received a slot (MB, the tier's median node), least to most over 3 seeds × 4 slots.**

| tier    | SEACAST on three kinds | SEACAST    | fewer bytes |
|---------|------------------------|------------|-------------|
| Staking operators   | 92.7–112.4             | 70.2–105.5 | 4.0–24.3 %  |
| VPS     | 24.5–32.7              | 18.8–28.9  | 10.5–24.5 % |
| 200/100 | 24.1–29.7              | 17.5–24.2  | 15.5–27.4 % |
| 100/50  | 27.3–29.1              | 19.3–22.3  | 22.8–30.3 % |
| 50/25   | 29.2–30.3              | 18.6–21.2  | 29.2–37.6 % |

The slowest tier saves the most: its median node receives about 19 MB a slot instead of about 30 MB.

- **EIP-8529 beside Gossipsub-Plus with the 12 s drop.** The three-kind arm leaves the other kinds on gossipsub with SEACAST's node-level rules, while the EIP-8529 arm leaves them on plain gossipsub. We also ran EIP-8529 with every other kind on Gossipsub-Plus. Nodes dropped votes and payload-timeliness votes at 12 s. EIP-8529 kept its 36.5 s window for the aggregates. This ran on a later binary (`a0f7b6bf`), on which a control, EIP-8529 beside plain gossipsub at seed 2048, reproduced its main-table run within 15 points. At 50/25 the block, the payload and the columns reached every node in time in every slot, as under Gossipsub-Plus. The payload-timeliness votes reached 97–100 %, and the aggregates' votes 100 %. The block's p99 there was 1.0–1.7 s, against 4.3–5.2 s beside plain gossipsub from slot 2 and 1.0–1.3 s under Gossipsub-Plus alone. From slot 2 its block and payload tails at 50/25 ran up to 1.8 times Gossipsub-Plus's, while its aggregates' ran 0.7–0.8 times. Its aggregators sent 27–32 aggregates a slot, against 16–18 under Gossipsub-Plus. Its 50/25 nodes received 42–45 MB a slot, about what they receive under Gossipsub-Plus (42–48 MB); its 100/50 nodes 33–37 MB, against 56–61.
- **Without the 12 s drop**, the block and columns still reached every 50/25 node in time. At seed 3072 seven nodes missed the payload's deadline in slot 2 and one in slot 3. Every node on that tier received the payload in time at the other two seeds. The tier held at least 99.9 % of the votes through the aggregates by 12 s (Table 7a). The median 50/25 node received 42.5–68.2 MB a slot. The share of payload-timeliness votes in time differed even in slot 1, before the drop could act. At seed 3072 the share was 89.2 % without the drop and 96.9 % with the drop. EIP-8529's package makes random choices that the simulation seed does not fix.

### 2.6 Less bandwidth at the staking operators and the VPS

In the runs above the staking operators have 10 Gbps links and the VPS 500/500 Mbps. Two more sets of runs lower them and leave the three home tiers as they are:

- **The staking operators at 500/500 Mbps,** the VPS's links. All five arms, three seeds.
- **The staking operators and the VPS at 200/100 Mbps,** the links of the 200/100 home tier, so that 800 of the 1,000 nodes have a 100 Mbps uplink. All five arms, three seeds.

Everything else is as in §1: the network, the slot, the arms and their settings. In these two sets gossipsub ran on `a4fad386` at every seed, and Gossipsub-Plus, EIP-8529 and whole-message SEACAST on their builds of §2.1 (Table 4): `a4fad386`, `4665c755` and `c52aade4`. The 10 Gbps column uses the original runs of §2.1. Gossipsub-Plus and whole-message SEACAST use the 12 s drop in all three columns. Table 12 gives each kind's share of its members that had it by its deadline, over all tiers together (Tables 5–7 give single tiers), the least over 3 seeds × 4 slots. An aggregate counts once for each member, so a slot in which more aggregators release their own has more to deliver.

**Table 12: share of all members in time, the least over 3 seeds × 4 slots.**

| kind (deadline) | arm | staking operators at 10 Gbps | staking operators at 500/500 | staking operators and VPS at 200/100 |
|---|---|---|---|---|
| block (3 s) | gossipsub | 88.7 % | 89.2 % | 0.3 % |
| | Gossipsub-Plus | 100 % | 100 % | 100 % |
| | EIP-8529 | 90.4 % | 91.0 % | 89.8 % |
| | SEACAST | 100 % | 100 % | 99.9 % |
| | whole-message SEACAST | 100 % | 100 % | 100 % |
| payload (6 s) | gossipsub | 80.8 % | 80.2 % | 0 % |
| | Gossipsub-Plus | 100 % | 100 % | 0.3 % |
| | EIP-8529 | 90.0 % | 90.0 % | 0 % |
| | SEACAST | 100 % | 100 % | 99.5 % |
| | whole-message SEACAST | 100 % | 100 % | 99.9 % |
| data columns (6 s) | gossipsub | 99.3 % | 99.3 % | 78.6 % |
| | Gossipsub-Plus | 100 % | 100 % | 99.6 % |
| | EIP-8529 | 99.95 % | 99.94 % | 97.9 % |
| | SEACAST | 100 % | 100 % | 99.99 % |
| | whole-message SEACAST | 100 % | 100 % | 100 % |
| votes (5 s) | gossipsub | 96.8 % | 96.8 % | 3.3 % |
| | Gossipsub-Plus | 99.8 % | 99.9 % | 78.1 % |
| | EIP-8529 | 98.8 % | 98.7 % | 46.5 % |
| | SEACAST | 100 % | 100 % | 99.2 % |
| | whole-message SEACAST | 99.9 % | 99.9 % | 90.3 % |
| aggregates (12 s) | gossipsub | 77.0 % | 76.7 % | 0.05 % |
| | Gossipsub-Plus | 88.8 % | 79.9 % | 44.0 % |
| | EIP-8529 | 96.8 % | 97.2 % | 90.0 % |
| | SEACAST | 100 % | 100 % | 96.9 % |
| | whole-message SEACAST | 98.9 % | 97.3 % | 89.0 % |
| payload-timeliness votes (12 s) | gossipsub | 85.5 % | 85.8 % | 57.7 % |
| | Gossipsub-Plus | 99.8 % | 99.9 % | 99.1 % |
| | EIP-8529 | 90.2 % | 90.2 % | 90.2 % |
| | SEACAST | 100 % | 100 % | 99.2 % |
| | whole-message SEACAST | 99.98 % | 99.98 % | 86.3 % |

![Six panels, one per kind, each with three conditions and five arms: gossipsub, paced disciplined gossipsub, EIP-8529, SEACAST and whole-message SEACAST. With the staking operators at 10 Gbps or at 500/500, SEACAST, paced disciplined gossipsub and whole-message SEACAST sit at or near 100 % for every kind except paced disciplined gossipsub's aggregates, whose bar reaches down to 80–89 %; gossipsub delivers 77–100 % and EIP-8529 90–100 %. With the staking operators and the VPS at 200/100, gossipsub's bars stretch toward zero for the block, the payload, the votes and the aggregates. Paced disciplined gossipsub's payload bar runs from 0 to 95 % and its aggregates sit near 45 %. EIP-8529's payload is at 0 % and its votes at 47–76 %. SEACAST stays at 96.9 % or more for every kind, and whole-message SEACAST at 86 % or more.](https://raw.githubusercontent.com/cskiraly/eth-networking-studies/5603fbce3edaea356a83fba7ff957ffd6da137c6/fullslot/figures/fig_less_bandwidth5.png)

**Figure 7: share of all members in time with the staking operators at 10 Gbps, the staking operators at 500/500, and the staking operators and the VPS at 200/100.** Each bar runs from the least to the most of twelve values (3 seeds × 4 slots), and its lower end is Table 12's value; the marker is their median. The home tiers keep their links in all three.

**The staking operators at 500/500.** Most least shares hardly move: gossipsub's, EIP-8529's and SEACAST's are each within 1 point of the 10 Gbps runs, and so are the other two arms' for every kind but the aggregates. Their aggregates' least falls from 88.8 % to 79.9 % under Gossipsub-Plus and from 98.9 % to 97.3 % under whole-message SEACAST. Each least is one slot of one seed, and their medians stay at 99.96 % and 100 %. Gossipsub-Plus's least at 10 Gbps is a single slot too: the next lowest of its twelve values is 94.1 %. SEACAST still delivers every kind to every member in time. What changes is the delay. In slot 1 the payload reaches the median member 0.1–0.2 s later with SEACAST, 0.1–0.4 s later with whole-message SEACAST, 0.4–0.7 s later with gossipsub and EIP-8529, and 0.2–0.8 s later with Gossipsub-Plus. The staking operators, which dropped nothing on their own links at 10 Gbps, now drop some under every arm.

**The staking operators and the VPS at 200/100.** In slot 1 gossipsub still delivers the block and the columns to every member at all three seeds, but its payload reaches almost none of its members in time. From slot 2 on the block falls behind too, to under 3 %, and the payload stays under 1 %. The votes fall from about 75 % in slot 1 to 3 % in slot 4. SEACAST keeps the block, the payload, the columns and the votes at 99.2 % or more and every kind at 96.9 % or more, in every slot. Of the other three arms, whole-message SEACAST keeps the block, the payload and the columns at 99.9 % or more, but its votes fall to 90.3 %, its aggregates to 89.0 % and its payload-timeliness votes to 86.3 %. Gossipsub-Plus keeps the block, the columns and the payload-timeliness votes at 99.1 % or more. Its payload reaches 0.3–94.8 % of its members, 13 % in the median, its votes 78.1–83.3 % and its aggregates 44.0–48.2 %. EIP-8529's payload reaches at most 0.3 % of its members, and its votes 46.5–76.0 %. Its block stays at 89.8 % or more, as at 10 Gbps (90.4 %), and its aggregates at 90.0 % or more (96.8 % at 10 Gbps). In slot 1 the payload reaches the median member in 1.5–1.8 s with SEACAST, and 9.5–10 s or not within the slot with gossipsub. An aggregator skips its release only when it already holds an aggregate that covers its votes (§1.2): under gossipsub all 64 possible aggregates went out in each slot, under SEACAST 30 to 50, under Gossipsub-Plus 63 or 64, under EIP-8529 64, and under whole-message SEACAST 50 to 64.

With `FAST_UPLINK` at 500 Mbps no node at 200/100 counts as fast, so every relay pushes each chunk to at most `R` = 2 peers and the rest is asked for: SEACAST's median operator node pushes a sixth to a fifth of what it pushes with the staking operators at 500/500, and sends four to five and a half times as many bytes in answers to asks. A run with `FAST_UPLINK` lowered to 100 Mbps at seed 1024, so that the 799 relays with a 100 Mbps uplink push to `R_FAST` = 6 peers, was not better overall: the block reached the median member sooner in slot 1 and the aggregates reached more of their members in time, but the votes reached fewer (98.2–98.7 % against 99.4–99.8 %), and the median operator node's uplink dropped three times as much in slot 1.

### 2.7 All 64 aggregates in every slot

In the runs above an aggregator sends only if no aggregate it holds covers the votes it collected (§1.2), so most slots carried 16 aggregates, and EIP-8529's 23–32. To see what the aggregates cost when their vote sets differ, for instance because votes arrive late, we ran each arm once more at each seed with that rule and the topic's subset rule turned off, so that all 4 aggregators of each of the 16 committees send, 64 aggregates a slot. Table 13 gives the share of the votes that reached the slow tiers through the aggregates by the end of the slot. The 48 extra aggregates carry almost no extra votes: by 4.8 s the aggregators together held 99.85 % or more of their subnets' votes in every slot, and every vote in every slot under SEACAST, Gossipsub-Plus and EIP-8529. So the table measures their bytes.

SEACAST's all-64 cell at seed 3072 ran twice, and the two runs read 44.6 and 25.2 % of the aggregates' votes in slot 3 at 50/25: the same cell can move by about 20 points between runs, and the ranges below cover both.

**Table 13: votes held through the aggregates by 12 s, slots 1–4, the least to the most over seeds 1024, 2048 and
3072: as published (§2.1) → with all 64 aggregates sent.**

| tier | arm | as published | all 64 sent |
|---|---|---|---|
| 100/50 | gossipsub | 87.9–92.9 / 47.6–52.6 / 13.6–19 / 6–10.2 % | 83.6–93.9 / 2.4–3.8 / 1.6–1.9 / 3.2–4.4 % |
| | Gossipsub-Plus¹ | 100 / 100 / 100 / 100 % | 100 / 100 / 99.9–100 / 100 % |
| | EIP-8529² | 100 / 100 / 100 / 100 % | 100 / 100 / 100 / 100 % |
| | SEACAST | 100 / 100 / 100 / 100 % | 100 / 100 / 100 / 100 % |
| | whole-message SEACAST¹ | 100 / 100 / 100 / 100 % | 100 / 100 / 100 / 100 % |
| 50/25 | gossipsub | 26.4–33.6 / 0.6–0.8 / 0.1–0.8 / 0.9–1.7 % | 27.9–32.2 / 0.3–0.4 / 0–0.4 / 0.7–1.1 % |
| | Gossipsub-Plus¹ | 98.7–99.5 / 99.6–99.8 / 99.1–99.6 / 99.3–99.6 % | 96.2–97.7 / 87.1–88.2 / 88.8–92 / 94.4–94.9 % |
| | EIP-8529² | 97.9–99.9 / 99.8–99.9 / 99.8–99.9 / 99.9–100 % | 74.2–82.2 / 4.2–12.5 / 0.1 / 0–0.1 % |
| | SEACAST | 100 / 100 / 100 / 100 % | 100 / 76.3–80.4 / 24.4–44.6 / 6.4–20.7 % |
| | whole-message SEACAST¹ | 100 / 100 / 100 / 99.7–100 % | 99.7–99.9 / 99.7–99.8 / 99.6–99.9 / 99.6–99.8 % |

¹ In this test Gossipsub-Plus and whole-message SEACAST drop each slot's unsent votes, aggregates and payload-timeliness votes at 12 s. Slot 1 is the only slot in which no arm has a backlog.

² The aggregates travel on sukunrt's go-waggle woof package at EIP-8529's recommended values, every other kind on
gossipsub. With the package's StopFetching on (EIP-8529's MAY: a node stops fetching an aggregate that one it holds
covers), its all-64 row at 50/25 reads 84.4 / 55.4 / 36.4 / 35.8 % at seed 1024, 85.2 / 54.0 / 27.9 / 35.8 % at seed 2048
and 82.4 / 54.5 / 30.3 / 43.6 % at seed 3072. Those cells ran on newer builds of the arm (md5 `96ca7868`; at seed
2048 `dbb72eee`, which adds a time-in-slot instrument that only counts), whose all-64 cells without StopFetching read
79.5 / 10.8 / 0.1 / 0.0 % at seed 2048 and 77.9 / 7.6 / 0.0 / 0.0 % at seed 3072.

With all 64 aggregates, SEACAST, EIP-8529 and whole-message SEACAST still delivered every aggregate's votes to the 100/50 tier in time, in every slot, and Gossipsub-Plus 99.9 % or more. Gossipsub fell further there.

At 50/25 the extra aggregates fill SEACAST's downlink from the second slot on (69 MB a slot at seed 1024). By slot 4 the aggregates' votes fall to 6–21 %, the payload to 77–93 % and the payload-timeliness votes to 58–72 %, while the block stays at 96 % or more and the columns at 99.2 % or more. EIP-8529's aggregates fall further, to 0.1 % or less from slot 3. Whole-message SEACAST and Gossipsub-Plus hold at 99.6 % and 87.1 % or more, but they start each slot from slot 2 on without the backlog the others carry (footnote ¹). In slot 1, which compares all five on equal terms, SEACAST delivers 100 %, whole-message SEACAST 99.7–99.9 %, Gossipsub-Plus 96.2–97.7 %, EIP-8529 74.2–82.2 % and gossipsub 27.9–32.2 %. What a slot leaves unsent has to go somewhere: §2.8 drops it at each kind's deadline in every arm.

**SEACAST with the rules for covered aggregates back on.** Table 13 turns off the topic's subset rule. To see what such rules do to the 64 aggregates under SEACAST, we ran its all-64 cell at seed 1024 with each of three rules (one run each), against Table 13's cell at that seed:
- **No rule:** the 50/25 tier held 100 / 76.3 / 29.0 / 15.1 % of the aggregates' votes by 12 s in slots 1–4, and the payload by 6 s 100 / 93 / 88 / 90 %. From slot 2 on, its median node received about 69 MB a slot, which fills its downlink.
- **The topic's subset rule, applied when a node rebuilds an aggregate:** the node ignores an aggregate whose votes are all in one it accepted, and drops the chunks of it that it still holds or is sent. This alone brought the votes and the payload to 100 % in every slot. The 50/25 median node received 32.3–32.7 MB a slot.
- **A hold:** a short claim of each aggregate's votes travels ahead of its chunks. Of a committee's aggregates, a node forwards only the first it sees before rebuilding it, holds the others until they are rebuilt, and never forwards one that an aggregate it passed covers. Again 100 % in every slot, at 17.7–18.3 MB a slot.
- **The hold, with the fetch stopped:** a node also stops fetching a held aggregate as soon as one it passed covers it, and asks its peers not to send it (EIP-8529's MAY, applied to SEACAST). It stopped nearly every held aggregate before it was rebuilt, but saved almost nothing more on the wire: 17.1–18.4 MB a slot. At this size the hold's forwarding already keeps a covered aggregate's chunks to its first hops.

Under all three rules the p99 delay of the aggregates' votes at 50/25 stayed between 1.7 and 2.5 s. So under SEACAST the subset rule alone keeps the 64 aggregates from swamping the 50/25 tier, and the hold roughly halves what they cost it on top of that.

### 2.8 Deadlines per kind

In the all-64 runs of §2.7 nothing expires in two of the arms, and EIP-8529's package drops an aggregate only 36.5 s after its slot's start: a vote, an aggregate or a payload-timeliness vote that missed its slot keeps travelling into the next one, and SEACAST's later slots in §2.7 suffer from it (Table 13, 50/25). Gossipsub-Plus and whole-message SEACAST drop all three at 12 s. The spec bounds how long each is of use, but differently for each kind:

- **Payload-timeliness votes** count only for their own slot, and a client drops them when it ends: 12 s.
- **Votes** stay valid on gossip until the end of the next epoch. Past the aggregation cutoff, 6.6 s into the slot, a vote no longer reaches an aggregate. We drop it at 12 s; that choice is ours, not the spec's.
- **Aggregates** of slot N can first be included by the proposer of slot N+2, 24 s after slot N's start, which is also the last chance for the head vote's credit; later proposers can still include them for the source's credit until slot N+5, and for the target's credit after that. We drop them at 24 s; like the votes' 12 s, that choice is ours, and the spec sets no time at which gossip drops them.

We ran the all-64 test of §2.7 again. Nodes dropped votes and payload-timeliness votes at 12 s and aggregates at 24 s, except that EIP-8529 kept its own 36.5 s window for the aggregates. We counted votes held through the aggregates at 12 s and again at 24 s. The first results column in both tables uses each arm's expiry rule from §2.7.

**Table 14: votes held through the aggregates at the 50/25 tier by 12 s, slots 1–4, the least to the most over
seeds 1024, 2048 and 3072. The last column also counts late votes by 24 s in slots 1–3.**

| arm | §2.7 rules, by 12 s | deadlines per kind, by 12 s | deadlines per kind, by 24 s |
|---|---|---|---|
| gossipsub | 27.9–32.2 / 0.3–0.4 / 0–0.4 / 0.7–1.1 % | 30.1–36.1 / 0.2–0.4 / 0–0.5 / 0.6–1 % | 88.4–92.1 / 55.5–60.4 / 75.2–81.9 % |
| Gossipsub-Plus¹ | 96.2–97.7 / 87.1–88.2 / 88.8–92 / 94.4–94.9 % | 97.1–98.1 / 8.8–10.3 / 1.7–3.2 / 45.2–46.4 % | 100 / 98.6–98.9 / 95–97.3 % |
| EIP-8529 at its recommended values⁴ | 74.2–82.2 / 4.2–12.5 / 0.1 / 0–0.1 % | 76.6–82.2 / 13.1–21.1 / 0.6–2.1 / 0–0.4 % | 100 / 100 / 100 % |
| SEACAST | 100 / 76.3–80.4 / 24.4–44.6 / 6.4–20.7 %³ | 100 / 90.2–92.1 / 96.6–97.2 / 91.4–97.3 % | 100 / 100 / 100 % |
| whole-message SEACAST⁵ | 99.7–99.9 / 99.7–99.8 / 99.6–99.9 / 99.6–99.8 % | 99.8–99.9 / 33.4–37 / 43.8–46.9 / 39.1–39.9 % | 100 / 100 / 100 % |

¹ In §2.7 Gossipsub-Plus drops votes, aggregates and payload-timeliness votes at 12 s (Table 13, footnote ¹).

³ At seed 3072, two runs of the same cell, on different numbers of the simulator's partitions, which the protocol doesn't see. They differ because the simulator's order of events at one virtual instant can change between runs; the range covers both and the other two seeds.

⁴ The woof package refuses a deadline for its aggregates, so only the votes and the payload-timeliness votes are
dropped at 12 s. The first column uses Table 13's runs. The runs with deadlines used a newer build of the package's
arm, whose all-64 run with the package's own window and no 12 s drop reads 77.4 / 10.4 / 0.0 / 0.0 % at seed 1024.

⁵ In §2.7 whole-message SEACAST uses the same 12 s drop as Gossipsub-Plus.

**Table 14a. The share of 50/25 nodes that received the payload by 6 s, slots 1–4, from the least to the most over the three seeds.**

| arm | §2.7 rules | deadlines per kind |
|---|---|---|
| gossipsub | 64–75 / 0 / 0 / 0 % | 69–77 / 0 / 0 / 0 % |
| Gossipsub-Plus¹ | 100 / 91–92 / 100 / 100 % | 100 / 0 / 3 / 69–76 % |
| EIP-8529⁴ | 59–80 / 0 / 0 / 0 % | 70–77 / 0 / 0 / 0 % |
| SEACAST | 100 / 92–97 / 75–94 / 77–93 %³ | 100 / 98–100 / 100 / 99–100 % |
| whole-message SEACAST⁵ | 100 / 100 / 100 / 99–100 % | 100 / 0 / 0 / 0 % |

![Ten small line charts in two rows and five columns, one column per arm: gossipsub, paced disciplined gossipsub, EIP-8529, SEACAST and whole-message SEACAST. Each plots percent against slots 1 to 4 at the 50/25 tier: the top row the votes held through the aggregates, the bottom row the payload by its 6-second deadline. Solid lines show each arm's rules in §2.7, dashed lines deadlines per kind read at 12 s, dotted lines the same read at 24 s for slots 1–3. SEACAST's dashed lines stay at 90–100 % while its solid lines fall to about 11 % (aggregates' votes) and 85 % (payload) by slot 4. For paced disciplined gossipsub and whole-message SEACAST the solid lines stay near 100 % but the dashed lines fall: whole-message SEACAST's payload drops to 0 % from slot 2, and paced disciplined gossipsub's to 0 and 3 % in slots 2 and 3. In gossipsub and EIP-8529 the payload falls to 0 % from slot 2 on both lines.](https://raw.githubusercontent.com/cskiraly/eth-networking-studies/5603fbce3edaea356a83fba7ff957ffd6da137c6/fullslot/figures/fig_deadlines.png)

**Figure 8: the 50/25 tier's share in time, with all 64 aggregates sent: the rules of §2.7 and the deadlines per kind (Tables 13, 14 and 14a).** Each line joins the medians of the three seeds, and its shaded range runs from the least to the most. For SEACAST with nothing dropped the range and the median cover four runs, two of them at seed 3072. For Gossipsub-Plus and whole-message SEACAST, the solid lines labelled "nothing dropped" include the 12 s drop of §2.7.

- **The deadlines help SEACAST.** Without them its backlog grows each slot. With them it is bounded at one slot's aggregates, and the 50/25 tier holds 90.2–97.3 % of slots 2–4's aggregates' votes by 12 s, against 6.4–44.6 % in slots 3 and 4 with nothing dropped. The payload at that tier gains as well: 98–100 % by its deadline in slots 2–4, against 75–97 %. By 24 s every node of the tier holds every aggregate of slots 1–3.
- **The same 24 s hurts Gossipsub-Plus and whole-message SEACAST.** Their own rule dropped the aggregates at 12 s; the 24 s deadline keeps each slot's aggregates for another 12 s, and, as we read it, they fill the slow tiers' downlinks while the next slot's messages arrive. The 50/25 tier holds 33.4–46.9 % of slots 2–4's aggregates' votes by 12 s under whole-message SEACAST, and 1.7–10.3 % of slots 2 and 3's under Gossipsub-Plus. The payload, which reached at least 91 % of the tier in time with the 12 s drop, reaches none of the 50/25 tier in slots 2–4 under whole-message SEACAST, and 0 and 3 % in slots 2 and 3 under Gossipsub-Plus. By 24 s the aggregates' votes do arrive (95–100 %), so the extra 12 s moves the loss from the aggregates to whatever comes next.
- **Gossipsub and EIP-8529 change little by 12 s.** Gossipsub's 50/25 tier still holds 1 % or less of slots 2–4's aggregates' votes by 12 s and EIP-8529's 21.1 % or less, and neither gets a payload of slots 2–4 in time. By 24 s EIP-8529's tier holds every vote of slots 1–3, and gossipsub's 55.5–92.1 %.
- **Over eight slots Gossipsub-Plus falls and partly recovers** (one run, seed 1024). Two slots fall, the third partly recovers, then two fall again; the recoveries weaken, to 45.7 % in slot 4 and 37.0 % in slot 7. We read this as a slot that is very late leaving less to carry into the next, so the next one gets through better and leaves more behind. Eight slots don't show whether it settles.

With these deadlines SEACAST delivers the most at 50/25, the aggregates' votes and the payload alike. Whole-message SEACAST and Gossipsub-Plus lead it in §2.7 because their own rule drops the aggregates at 12 s, half the 24 s we give them here. In this all-64 test we did not run SEACAST with the aggregates dropped at 12 s or Gossipsub-Plus without any drop. Table 7a uses the usual rules for sending and ignoring redundant aggregates.

### 2.9 All 16 committees

The runs above carry the votes of 2 of the 16 committees, each on its own subnet: a node in those subnets sees
1,953 votes a slot on each, and the aggregates are built from them. We ran the all-64 cell of §2.7 with all 16
committees, each on its own subnet: 31,248 votes a slot, and every aggregate built from its own committee's votes.
The staking operators join all 16 subnets, each mid-tier and upper-tier subnet takes 6 nodes of the tier, and each VPS joins 2
subnets drawn at random, about 75 VPS a subnet. In the 2-subnet runs the same 75 VPS join both subnets.
The two columns compare cells, not the subnet count alone: besides the VPS' placement, Gossipsub-Plus
and both SEACAST arms raise their caps on offers for the larger vote count, and the SEACAST arms also raise theirs on announcements.
Some arms' 2- and 16-subnet cells ran on different builds (§1.3; Table 15's footnote ⁴) or with a different partition
count in the simulator (§1.1).

**Table 15: by 12 s, slots 1–4, the least to the most over seeds 1024, 2048 and 3072, with all 64 aggregates sent and nothing dropped beyond each arm's own expiry (§2.7; footnote ¹): 2 subnets → 16 subnets.**

| tier, what is held | arm | 2 subnets | 16 subnets |
|---|---|---|---|
| VPS, the votes of its subnets (by 5 s) | every arm | 99–100 % | 99.9–100 % |
| 100/50, the votes of its subnets (by 5 s) | gossipsub | 79.6–85.6 / 5.1–11.5 / 1.5–2.7 / 1.8–3 % | 72.8–78 / 9–9.8 / 1.8–2.5 / 1.7–2.7 % |
| | Gossipsub-Plus¹ | 96–99.5 / 87.3–95.7 / 88.9–92.7 / 91–98.1 % | 95–96.4 / 89.5–90.1 / 87.6–89.9 / 88.4–89.5 % |
| | EIP-8529⁴ | 78.8–82.2 / 43.1–52.9 / 24.9–34 / 12–29.2 % | 74.3–78.1 / 43.1–49.5 / 28.8–34 / 20.3–23.4 % |
| | SEACAST | 100 / 100 / 100 / 100 %³ | 100 / 99.9–100 / 100 / 100 % |
| | whole-message SEACAST¹ | 100 / 100 / 100 / 100 % | 99.9–100 / 100 / 99.9–100 / 99.9–100 % |
| 50/25, votes held through the aggregates | gossipsub | 27.9–32.2 / 0.3–0.4 / 0–0.4 / 0.7–1.1 % | 29.2–36 / 0.2–0.7 / 0.1–0.3 / 0.5–1.3 % |
| | Gossipsub-Plus¹ | 96.2–97.7 / 87.1–88.2 / 88.8–92 / 94.4–94.9 % | 96.7–97.8 / 88.8–91.1 / 88.4–92.4 / 93.3–93.9 % |
| | EIP-8529⁴ | 77.4–79.5 / 7.6–10.8 / 0–0.1 / 0 % | 79.8–81.4 / 6.4–9.4 / 0–0.1 / 0 % |
| | SEACAST | 100 / 76.3–80.4 / 24.4–44.6 / 6.4–20.7 %³ | 100 / 72.4–78.1 / 26.2–38.2 / 11.4–15.2 % |
| | whole-message SEACAST¹ | 99.7–99.9 / 99.7–99.8 / 99.6–99.9 / 99.6–99.8 % | 99.9 / 99.8–99.9 / 99.8–99.9 / 99.8–99.9 % |
| 50/25, the payload (by 6 s) | gossipsub | 64–75 / 0 / 0 / 0 % | 72–74 / 0 / 0 / 0 % |
| | Gossipsub-Plus¹ | 100 / 91–92 / 100 / 100 % | 100 / 95–96 / 100 / 100 % |
| | EIP-8529⁴ | 66–75 / 0 / 0 / 0 % | 71–82 / 0 / 0 / 0 % |
| | SEACAST | 100 / 92–97 / 75–94 / 77–93 %³ | 100 / 92–94 / 77–91 / 87–91 % |
| | whole-message SEACAST¹ | 100 / 100 / 100 / 99–100 % | 100 / 100 / 100 / 100 % |
| VPS, median download in slot 2 (MB) | gossipsub / Gossipsub-Plus / EIP-8529 / SEACAST / whole-message SEACAST | 118–125 / 104–105 / 50 / 71–72³ / 66–69 | 189–190 / 167–169 / 123–124 / 109–110 / 104–105 |

¹ Gossipsub-Plus and whole-message SEACAST drop each slot's unsent votes, aggregates and payload-timeliness votes at 12 s (Table 13's footnote ¹). EIP-8529's package drops an aggregate only 36.5 s after its slot's start (§1.6).

³ At seed 3072, two runs of the same cell (Table 14's footnote ³); the range covers both.

⁴ EIP-8529's 16-subnet cells ran on the newer build of Table 14's footnote ⁴ (md5 `8e43df0c`) at every seed. Its 2-subnet cells ran on that build at seed 1024, and on the builds of Table 13's footnote ² at seeds 2048 (`dbb72eee`) and 3072 (`96ca7868`), with StopFetching off. Its 2-subnet rows at 50/25 therefore differ from EIP-8529's rows in Table 13's "all 64 sent" column and Table 14a's first results column, whose cells ran on `4665c755`. Two runs of the same 2-subnet cell at seed 2048, one on `4665c755` and one on `dbb72eee` that also records a 50 ms timeline, differ by more than any same-seed gap between 2 and 16 subnets in this table's three shares (12.8 points at most): 58.6 against 43.1 % of the 100/50 tier's votes in slot 2.

![Three panels, one per measure: the 100/50 tier's votes by 5 s, the 50/25 tier's aggregates' votes by 12 s and the 50/25 tier's payload by 6 s. Each has slots 1 to 4 on the x axis and five arms side by side in each slot. Each arm has two vertical lines in a slot, 2 subnets on the left with an open marker and 16 subnets on the right with a filled one: the marker is the median over the runs of seeds 1024, 2048 and 3072, and the line runs from the least to the most. For most arms and slots the two overlap or sit within a few points. Gossipsub's 100/50 votes in slot 1 sit lower with 16 subnets. SEACAST's 50/25 lines are long in slot 3 with either subnet count, for the aggregates' votes and for the payload; in slot 4 its 2-subnet lines are long and its 16-subnet lines short, inside them. Whole-message SEACAST and SEACAST sit at or near 100 % at 100/50. Gossipsub and EIP-8529 deliver no payload at 50/25 by 6 s in slots 2 to 4 with either subnet count.](https://raw.githubusercontent.com/cskiraly/eth-networking-studies/5603fbce3edaea356a83fba7ff957ffd6da137c6/fullslot/figures/fig_subnets.png)

**Figure 9: 2 subnets against 16 subnets, slots 1–4, seeds 1024, 2048 and 3072, all 64 aggregates sent and nothing dropped beyond each arm's own expiry (Table 15 and its footnote ¹).** Open markers show 2 subnets, filled markers 16. Each marker is the median over the runs, and its line runs from the least to the most. SEACAST's 2-subnet cell ran twice at seed 3072, so its marker is the mean of the middle two of four runs, two of them at that seed.

- **Eight times the votes change little in Table 15's shares.** The 50/25 tier joins no vote subnet, and the aggregates are as many and as large. At 100/50, 6 nodes join each subnet, so 96 of the tier's 100 nodes carry votes, against 12 with 2 subnets. At each seed, every arm's three shares in Table 15 (the 100/50 tier's votes, and the 50/25 tier's aggregates' votes and payload) stay within 13 points of their 2-subnet values in every slot, and most within 5. The largest gaps are gossipsub's 100/50 tier in slot 1, 2–13 points lower with 16 subnets at every seed, and SEACAST's 50/25 tier in slots 3 and 4, up to 10 points either way on the aggregates' votes and up to 11 on the payload. Gossipsub and EIP-8529 fail at 50/25 in slots 2–4 in both columns: neither delivers the payload there in time. EIP-8529's gaps at seeds 2048 and 3072 also span two builds, and two runs of its same 2-subnet cell on two builds differ by 15.5 points at 100/50 in slot 2 at seed 2048 (footnote ⁴).
- **Beyond Table 15, EIP-8529's 100/50 tier receives less with 16 subnets.** At every seed, that tier holds 79–80 % of the payload-timeliness votes by 12 s in slot 3 and 75–76 % in slot 4, against 96–97 % with 2 subnets, and fewer in slot 2 too. Under each of the other arms, that tier's payload-timeliness votes move by less than 7 points in every slot. EIP-8529's 100/50 tier also holds less of the payload by 6 s in slots 3 and 4 at every seed: 85–90 % and 79–87 %, against 96–98 % and 94–97 %. On that measure gossipsub moves too, by up to 14 points on shares of 0–24 %, and the other three arms deliver all of the payload with either subnet count. At seed 1024 both of EIP-8529's cells ran on one build (footnote ⁴), and its gaps there are at least as large as at the other seeds.
- **SEACAST's 50/25 shares of the aggregates' votes and the payload in slots 3 and 4 lie inside the 2-subnet ranges, whose tops are one run's.** Over the three seeds its tier holds 26.2–38.2 % and 11.4–15.2 % of the aggregates' votes in slots 3 and 4, against 24.4–44.6 % and 6.4–20.7 % with 2 subnets, and 77–91 % and 87–91 % of the payload, against 75–94 % and 77–93 %: each 16-subnet range lies inside the 2-subnet one. The 2-subnet tops all come from the first run at seed 3072, and the cell's repeat reads 19 points lower in slot 3 (25.2 % against 44.6 % of the aggregates' votes). Without that first run, the 16-subnet figures in slot 3 read higher (26.2–38.2 % against 24.4–29.0 %). In slot 2 the tier holds 72.4 % of the aggregates' votes at seed 3072, 5–8 points below that seed's two 2-subnet runs, which differ from each other by 2.8 points in that slot, and about as much as with 2 subnets at the other two seeds. §2.8's deadlines bound SEACAST's backlog at 2 subnets; they were not run at 16.
- **Each VPS now relays votes on 2 subnets.** With 2 subnets, 525 of the 600 VPS join none and the other 75 join both; with 16, every VPS joins 2. At the same seed, the median VPS' download in slot 2 rises by 36–39 MB under SEACAST and whole-message SEACAST, and by 62–74 MB under gossipsub, Gossipsub-Plus and EIP-8529.
- **Where the VPS join matters to the VPS' own result.** With Gossipsub-Plus, when the same 75 VPS join all 16 subnets, those VPS together hold 69–72 % of their subnets' votes by 5 s over slots 1–4, against 100 % when every VPS joins 2 (one run each, seed 1024).

### 2.10 Worst-case payload sizes

Every run above carries a payload of 1,048,576 B (1 MiB) from an operator node. We used two estimates of the worst-case payload size, 1,677,293 B at 60M gas and 5,584,284 B at 200M gas. Both include a large block access list. Adding EIP-8288's 1 MiB proof to the larger payload brings the size to 6,632,860 B. The most one gossip message carries is 10,485,760 B (Prysm's `MAX_PAYLOAD_SIZE`), so a payload of 10,485,756 B with its 4-byte offset.

We ran the two sizes up to 200M gas in PQ-Gasper, with everything else as in §1: the network, the 16 to 64 aggregates of 266 KB, three seeds, and the payload released at 1 s with its deadline at 6 s. Table 16 covers four arms, gossipsub, Gossipsub-Plus, EIP-8529 and SEACAST, each on its build of §2.1. Whole-message SEACAST didn't run. SEACAST cuts the payload into chunks of 16 KiB, so it sends 103 + 103 chunks at 1.68 MB and 341 + 341 at 5.6 MB. Its heartbeat limits and offer table scale with the slot's chunk ids, by §1.3's rule. We ran the two sizes above 5.6 MB only in PQ-Orbit's earlier slot (Table 17).

**Table 16. PQ-Gasper with the 12 s drop for Gossipsub-Plus.** We count the 50/25 nodes that received the payload by 6 s in slots 1–4 over the three seeds. For SEACAST every node received the payload in time, so we give the p50 / p99 delay from release in seconds.

| payload | gossipsub | Gossipsub-Plus with the drop | EIP-8529 + gossipsub | SEACAST |
|---|---|---|---|---|
| 1,677,293 B | 21–36 of 100 in slot 1, none from slot 2 | 99–100 of 100 in every slot | 17–30 of 100 in slot 1, none from slot 2 | 0.80–0.97 / 1.24–1.52 |
| 5,584,284 B | 0–1 of 100 in slot 1, none from slot 2 | 21–30 of 100 in slot 1, 0–2 from slot 2 | none in any slot | 1.64–1.86 / 2.20–2.71 |
| 1,677,293 B from a home builder | no node of any tier, in any slot | at most 2 nodes of any tier, in any slot | no node of any tier, in any slot | 1.05–1.26 / 1.46–1.62 |

- **SEACAST carries both sizes in this slot too.** At both sizes, and with the home builder, every node of every tier had every kind by its deadline, in every slot of every seed. The 50/25 tier's payload p99 grows from 1.24–1.52 s at 1.68 MB to 2.20–2.71 s at 5.6 MB, inside its 5 s window. The 50/25 tier holds 100 % of the aggregates' votes by 12 s at both sizes, as with 1 MiB.
- **Gossipsub and EIP-8529 lose the 50/25 tier's payload.** At 1.68 MB, 21–36 of the tier's 100 nodes have it by 6 s in slot 1 under gossipsub, 17–30 under EIP-8529, and none from slot 2 under either. At 5.6 MB at most 1 does, in any slot. The two arms part at the 100/50 tier. With EIP-8529 carrying the aggregates and gossipsub carrying the rest, all 100 nodes at 100/50 received the 1 MiB payload in time (Table 6). At 1.68 MB the count fell to 90–98 from slot 2 on, against 0–10 under gossipsub alone. At 5.6 MB both reach at most 6 of them from slot 2. EIP-8529 still carries the aggregates: the 50/25 tier holds 98.7 % or more of their votes by 12 s at 1.68 MB, and 99.6 % or more at 5.6 MB.
- **With the 12 s drop, Gossipsub-Plus keeps the 50/25 tier at 1.68 MB.** 99–100 of its 100 nodes had the payload by 6 s in every slot, with a p99 of 3.3–4.3 s from release. The 100/50 tier's votes reached 92.3 % or more by 5 s, and every other kind 98 % or more of each slow tier. At 5.6 MB it loses the slow tiers. From slot 2, 0–2 of the 50/25 tier's nodes and 30–55 of the 100/50 tier's had the payload by 6 s. The 100/50 tier's votes fell to 53–69 % by 5 s, and the 50/25 tier held 30.5–53.6 % of the aggregates' votes by 12 s.
- **A home builder.** The 1.68 MB payload was published by a 50/25 node (25 Mbps up), a new one each slot, while an operator node still published the block and the columns. SEACAST still delivered every kind to every node in time. The 50/25 tier's payload p50 was 1.05–1.26 s and its p99 1.46–1.62 s, against 0.80–0.97 s and 1.24–1.52 s from an operator node. Under gossipsub and EIP-8529 the payload reached no node of any tier by 6 s. Under Gossipsub-Plus with the drop, at most two nodes in the whole network received the payload in time in any slot.

**What happens without the drop?** We repeated the three cases under Gossipsub-Plus, first carrying every kind, then leaving just the aggregates to EIP-8529. Both setups use Table 7a's settings. The payload still travels whole.

**Table 16a. PQ-Gasper without the 12 s drop.** The entries count 50/25 nodes that received the payload by 6 s in slots 1 / 2 / 3 / 4, over the three seeds. We count 100 receivers on that tier with an operator publishing and 99 with a home builder.

| payload and publisher | Gossipsub-Plus | EIP-8529 + Gossipsub-Plus |
|---|---|---|
| 1 MiB, operator (Table 7a) | 100 / 51–59 / 9–17 / 25–37 | 100 / 93–100 / 99–100 / 100 |
| 1.68 MB, operator | 100 / 5–12 / 0–1 / 0–1 | 100 / 60–86 / 51–79 / 56–78 |
| 5.6 MB, operator | 16–25 / 0 / 0 / 0 | 14–23 / 0 / 0 / 0 |
| 1.68 MB, home builder | 0 / 0 / 0 / 0 | 0–14 / 0 / 0 / 0 |

- **Moving the aggregates to EIP-8529 helps the payload at 1.68 MB.** In slots 2–4 the share of 50/25 nodes that received the payload in time rose from 0–12 % to 51–86 %. Every node on that tier held every vote through the aggregates by 12 s with EIP-8529.
- **At 5.6 MB, the votes still get through.** In slots 2–4 EIP-8529 delivered every vote through the aggregates to the 50/25 tier by 12 s. No node on that tier received the payload by 6 s in those slots under either setup.
- **With a home builder**, Gossipsub-Plus alone delivered the payload in time to at most two of the 999 receivers across all tiers in any slot. With EIP-8529 beside Gossipsub-Plus, 703 receivers got the payload in time in the first slot at seed 1024. Across the remaining slots of all three runs only one receiver got the payload in time.

**PQ-Orbit with the earlier block size.** Table 17 gives the earlier PQ-Orbit runs. Tables 16 and 17 both use Gossipsub-Plus with the drop. At 1.68 MB, Gossipsub-Plus reached 96–98 of the 100 nodes at 50/25 in time in every slot in PQ-Orbit and 99–100 in PQ-Gasper. At 5.6 MB, Gossipsub-Plus reached 3–10 nodes in slot 1 in PQ-Orbit and 21–30 in PQ-Gasper. With a home builder, Gossipsub-Plus reached most nodes of the three fastest tiers in slot 4 at one seed in PQ-Orbit. In PQ-Gasper at most two nodes in the whole network received the payload in time in any slot.

The earlier PQ-Orbit slot carries 256 votes, a block of 491,437 B, 128 columns of 44,072 B and 32 payload-timeliness votes. There are no aggregates for EIP-8529 to carry. We use 1,000 nodes in the five tiers of §1.1 and four slots at each of the three seeds.

**Table 17: the 50/25 tier's payload in the earlier PQ-Orbit slot, slots 1–4, seeds 1024, 2048 and 3072: home nodes with it by 6 s under gossipsub and Gossipsub-Plus, and the p50 / p99 from release (s) under SEACAST and seacast-go, which delivered every node (seacast-go's p50 is read only at the two largest sizes).**

| payload | gossipsub | Gossipsub-Plus with the drop | SEACAST | seacast-go |
|---|---|---|---|---|
| 1,677,293 B | 9–10 of 100 in slot 1, none from slot 2 | 96–98 of 100 in every slot | 0.73–0.91 / 1.00–1.37 | – / 0.94–1.26 |
| 5,584,284 B | none in any slot | 3–10 of 100 in slot 1, none from slot 2 | 1.59–1.82 / 2.07–2.95 | – / 1.76–2.29 |
| 6,632,860 B | not run | not run | 1.82–2.04 / 2.57–3.03 | 1.76–2.10 / 2.05–2.42 |
| 10,485,756 B | not run | not run | 2.91–3.21 / 3.75–4.06 | 2.65–3.15 / 3.22–3.78 |
| 1,677,293 B from a home builder | no node of any tier, in any slot | none in slots 1–3; 0, 1 or 19 of 99 in slot 4 | 1.04–1.20 / 1.43–1.74 | – / 1.44–2.85 |

In PQ-Orbit's slot, under gossipsub the home builder's payload reached no node of any tier by 6 s: the builder sent 8 to 12 whole copies at once over 25 Mbps.

- **SEACAST carries every size up to the gossip limit.** At every size, every node of every tier had every kind by its deadline, in every slot of every seed. The 50/25 tier's payload p99 grows from 1.0–1.4 s at 1.68 MB to 3.8–4.1 s at 10,485,756 B, about 1 s inside its 5 s window. Its votes slow too, as they share the home uplink with the payload's chunks: their p99 at 50/25 goes from 0.42–0.47 s to 0.86–1.22 s, still all by 5 s.
- **seacast-go,** SEACAST's implementation in Wavetank, ran the same draws (each pair's digests are equal) at every size and with the home builder. It too delivered the payload to every node by 6 s in every slot. Its 50/25 p99 is close to SEACAST's at 1.68 MB (0.94–1.26 s against 1.00–1.37 s) and lower at 5.6 MB (1.76–2.29 s against 2.07–2.95 s); at 6.6 MB and 10,485,756 B its p50 overlaps SEACAST's and its p99 is 0.3–0.6 s sooner. With the home builder it was slower than SEACAST, still in time: a p99 of 1.44–2.85 s, against 1.43–1.74 s. At 10,485,756 B, 1 to 15 of the 50/25 tier's vote pairs a slot arrived after their 5 s cutoff in slots 1 and 2, all before the slot's end.

**PQ-Orbit with the 587,029 B block.** We also ran the workload used in the post, based on [this version of PQ-Orbit](https://github.com/ethereum/consensus-specs/tree/eda0e51e7f/specs/_features/pq). In these runs the votes grow from 2,038 to 2,408 B, the payload-timeliness votes from 1,944 to 2,314 B and the block from 491,437 to 587,029 B. All 256 votes travel on one subnet that every node joins. The block carries the individual signatures. There are no aggregates.

We first kept the 1 MiB payload. With 21 data chunks per column and no parity chunks, SEACAST still delivered every kind to every node in time. The block's p99 at 50/25 was 0.34–0.43 s, against 0.31–0.44 s with the earlier sizes. Under gossipsub, 7–26 of the 100 nodes at 50/25 received the block by 3 s from slot 2 on, against 27–50 with the earlier sizes. For the comparison below SEACAST sends 21 data and 21 parity chunks per column, as in PQ-Gasper.

**Table 17a. PQ-Orbit with a 1 MiB payload at 50/25.** The first two columns of results count nodes out of 100 in slots 1 / 2 / 3 / 4. The last two give the range over the four slots. All rows cover the three seeds except Gossipsub-Plus without the drop.

| arm | block by 3 s | payload by 6 s | block p99 from release (s) | median node, MB a slot |
|---|---|---|---|---|
| gossipsub | 87–93 / 23–26 / 9–13 / 7–10 | 19–29 / 2–5 / 0 / 0 | 3.85–6.33 | 69.2–75.0 |
| Gossipsub-Plus with the drop | 99–100 / 100 / 100 / 100 | 99–100 / 100 / 100 / 100 | 1.10–2.99 | 23.6–27.3 |
| Gossipsub-Plus without the drop (seed 1024) | 100 throughout | 100 throughout | 1.85–2.40 | 25.1–26.0 |
| SEACAST | 100 throughout | 100 throughout | 0.34–0.44 | 8.2–9.0 |

**Gossipsub-Plus without the drop and SEACAST met every deadline at every tier at seed 1024.** With the drop, one 50/25 node missed the payload's deadline in slot 1 at the same seed. The two runs differ before the drop can act. Of the three runs with the drop, only the run at seed 2048 refused any frames on arrival, 40 in slot 2 and 15 in slot 3.

**Table 17b. PQ-Orbit with the larger payloads, over the three seeds.** We count 50/25 nodes with the payload by 6 s, as in Table 16a. For SEACAST we give the p99 delay at 50/25 from release. In these runs Gossipsub-Plus drops votes and payload-timeliness votes at 12 s.

| payload and publisher | gossipsub | Gossipsub-Plus with the drop | SEACAST p99 (s) |
|---|---|---|---|
| 1.68 MB, operator | 7–12 / 0–1 / 0 / 0 | 91–94 / 91–98 / 94–97 / 93–96 | 1.03–1.52 |
| 5.6 MB, operator | 0 / 0 / 0 / 0 | 1–6 / 0 / 0 / 0 | 2.26–2.96 |
| 1.68 MB, home builder | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 1.37–1.79 |

With the home builder, no node on any tier received the payload by 6 s under gossipsub or Gossipsub-Plus. **SEACAST delivered every kind to every node in time** at both sizes from an operator and at 1.68 MB from a home builder. We did not run Gossipsub-Plus without the drop at the larger sizes in PQ-Orbit.

**The simulator's queues.** For the runs up to the gossip limit we raised the subscription buffer from 1,024 to 4,096 deliveries (a 10 MiB payload is 640 + 640 chunks). A control reproduced the earlier run. In this report's slot, no run at either size logged a full subscription buffer. Simnet's uplink serves a node's connections by fair share, so a publisher that sends whole copies to several peers finishes all of them late; a first-in, first-out uplink would finish the first copies sooner, and these runs don't measure that. Coding and checking cost nothing, as in the rest of this report.

## 3. Conclusion

In the original five-arm comparison, SEACAST delivered every kind of the slot's messages to every tier in time, in every slot of every seed, and with the least bandwidth at every home tier. Two of the other four arms come close: whole-message SEACAST, which sends each message in one piece, and Gossipsub-Plus. Both drop votes, aggregates and payload-timeliness votes at 12 s. In the stress test with all 64 aggregates sent and the aggregates kept to 24 s, their payload at 50/25 reaches 0–3 % of the nodes in time in slots 2 and 3, while SEACAST's reaches 98 % or more (§2.8).

**Without the 12 s drop in PQ-Gasper**, 9–59 % of 50/25 nodes received the 1 MiB payload in time under Gossipsub-Plus from slot 2 on. Moving just the aggregates to EIP-8529 raised that share to 93–100 %. At 1.68 MB the share fell to 51–86 %, and at 5.6 MB to zero.

Moving only the votes, the aggregates and the payload to SEACAST is enough for every kind to arrive in time at the slow tiers (§2.5).

SEACAST on every kind brings the block to 99 % of the 50/25 nodes in about 0.3 s. The block takes 0.8 s with whole-message SEACAST, 1.0 s under Gossipsub-Plus with the drop, 2.8 s without the drop and 4 to 6 s with gossipsub and EIP-8529. From the second slot on, the block arrives 1.3 to 2.9 times sooner than with SEACAST on three kinds. Under SEACAST a home node receives a third or less of the bytes the node receives under gossipsub. When every aggregator sends, ignoring redundant aggregates helped SEACAST (§2.7). The runs with later expiry show how many votes can still arrive after 12 s (§2.8). Which messages to keep sending and which to give priority to remain open questions.

**PQ-Orbit removes the aggregates.** In the run with a 1 MiB payload and no drop, both Gossipsub-Plus and SEACAST met every deadline. Increasing the payload to 5.6 MB left the 50/25 tier without the payload in time from slot 2 on under Gossipsub-Plus even with the drop. SEACAST carried the larger payloads in both designs, including the 1.68 MB payload from a home builder.

## 4. Sources

- [*SEACAST: fast, lean, sampled broadcast for Ethereum, with an executable spec and a formal model*](https://ethresear.ch/t/seacast-fast-lean-sampled-broadcast-for-ethereum-with-an-executable-spec-and-a-formal-model/26167) (2026), SEACAST's announcement on ethresear.ch, and its [living version](https://notes.ethereum.org/@cskiraly/seacast), which is kept current.
- [*Informed Diffusion: making home builders publish fast*](https://ethresear.ch/t/informed-diffusion-making-home-builders-publish-fast/26151) (2026): the post SEACAST builds on.
- [*Segmented payload diffusion, card by card*](https://notes.ethereum.org/@cskiraly/segmented-stack-cards) (2026): the card reference of that post, which describes each mechanism on its own, with its rule, the problem it answers, what it needs and costs, when it matters and where the idea comes from.
- SEACAST's specification, [`cskiraly/seacast-spec`](https://github.com/cskiraly/seacast-spec), version [0.12.0](https://github.com/cskiraly/seacast-spec/tree/v0.12.0): the protocol in pseudocode, which runs as written in a small simulator, with a formal model.
- [*WOOF protocol variants: performance and adversarial evaluation*](https://notes.ethereum.org/@cskiraly/woof-protocol-variants) and [*SEACAST for WOOF: the SW-Pull+2 profile*](https://notes.ethereum.org/@cskiraly/seacast-for-woof-sw-pull2) (2026): SEACAST for broadcasting aggregate proofs.
- [*Wildcomb and #12671: two schedules for EIP-8411's payload over Waggle*](https://notes.ethereum.org/@cskiraly/eip-8411-wildcomb) (2026): Wildcomb, which carries SEACAST's schedule and coding for the execution payload over Waggle.
- Anton Nashatyrev, post-quantum Gasper simulations (2026), `Nashatyrev/jvm-libp2p`, branch `pq-gasper`, commit `e7b69b84`: [*Post-quantum attestations: measurements and first simulation*](https://github.com/Nashatyrev/jvm-libp2p/blob/e7b69b84/pq-gasper.md); [*Post-quantum attestations: gossip mesh degree D = 4 vs 8*](https://github.com/Nashatyrev/jvm-libp2p/blob/e7b69b84/pq-gasper-mesh-degree.md); [*Post-quantum attestations: top-layer caching*](https://github.com/Nashatyrev/jvm-libp2p/blob/e7b69b84/pq-gasper-top-layer-caching.md); [the runner](https://github.com/Nashatyrev/jvm-libp2p/blob/e7b69b84/examples/dc/src/test/kotlin/playground/DcPqAttestationRunnerTest.kt).
- Anton Nashatyrev, [*Decoupled Consensus: Gossip traffic profile for a slot*](https://github.com/Nashatyrev/jvm-libp2p/blob/e7b69b84/dc-slot-traffic-writeup.md) (2026), the same commit.
- Ethereum consensus specifications, the post-quantum branch `pq` at commit [`b73c6956b0`](https://github.com/ethereum/consensus-specs/tree/b73c6956b0) (2026-11-26), its features in `specs/_features/pq/`.
- [*PPPT: Fighting the GossipSub Overhead with Push-Pull Phase Transition*](https://ethresear.ch/t/pppt-fighting-the-gossipsub-overhead-with-push-pull-phase-transition/22118) (2025): the trade between delay and copies of push and pull strategies, each swept over its parameter (its Figure 3).
- Kamil Salakhiev and Daniel Knopik, [*Fast leanVM Proof Broadcast (WOOF)*](https://github.com/ethereum/EIPs/pull/12792), draft EIP-8529 (ethereum/EIPs#12792, open, at commit `d8b7046df4`, 2026-12-04): the proof broadcast that the EIP-8529 arm runs at its recommended values.
- Sukun Tarachandani, [go-waggle](https://github.com/sukunrt/go-waggle), branch `woof` at commit `4172edd5d9`: the `woof` package that carries the EIP-8529 arm's aggregates, built into our own go-waggle checkout (`49bc0b2`).
- Marco Munizaga, [simnet](https://github.com/marcopolo/simnet), v0.0.7.
- Marco Munizaga, simlibp2p, in go-libp2p v0.48.0 ([`x/simlibp2p`](https://github.com/libp2p/go-libp2p/tree/v0.48.0/x/simlibp2p), added in libp2p/go-libp2p#3262).

## 5. Acknowledgements

Thanks to Anton Nashatyrev, whose simulations of a post-quantum slot gave this report its network and most of its messages, to Marco Munizaga, whose simnet and simlibp2p Wavetank is built on, and to Sukun Tarachandani, whose go-waggle (https://github.com/sukunrt/go-waggle) is the Waggle implementation that SEACAST can run over.

## 6. Revision history

*Updated 23 December 2026. We corrected the heartbeat limits stated for Gossipsub-Plus: its runs used gossipsub's defaults. No result changes. The code behind the runs is now public (tag [`pq-slot-code`](https://github.com/cskiraly/eth-networking-studies/tree/pq-slot-code)).*

*Updated 22 December 2026. We ran Gossipsub-Plus without the 12 s drop in PQ-Gasper, on its own and with EIP-8529 carrying the aggregates (§§2.1–2.3, 2.5 and 2.10). We also ran PQ-Orbit with the larger block at the same three payload sizes (§2.10).*

*Updated 21 December 2026: §2.6 and Figure 7 show all five arms, and §2.10 runs the larger payloads in this report's slot. Updated again 16 December 2026: Figures 4 and 5 show all five arms, §2.5 adds EIP-8529 beside paced disciplined gossipsub, and §2.10 adds paced disciplined gossipsub and pq-orbit's newer sizes. Updated 16 December 2026: the section on all 16 committees (§2.9) now has three seeds, and its Figure 9 shows them. A new section gives the payload at its worst-case sizes, in pq-orbit's slot (§2.10); §1.6 now points to the runs of other studies that cover what these leave out; and the arm "improved gossipsub" is removed. Updated 11 December 2026, evening: SEACAST's cells in §2.7–2.9 now carry each data column in 21 + 21 chunks, as in §2.1–2.6, in place of 3 + 3. Updated 11 December 2026: three more arms (paced disciplined gossipsub, EIP-8529 and whole-message SEACAST), and new sections on all 64 aggregates, deadlines per kind and all 16 committees; the memory section is removed. Updated 9 December 2026: SEACAST is now configured to carry each data column as 21 chunks of one cell each, in place of 3.*

:::info
**What changed since the first version (5 December 2026)**

- Three arms were added: Gossipsub-Plus, EIP-8529 at its recommended values, and whole-message SEACAST (§1.3).
- Five sections were added: all 64 aggregates in every slot (§2.7), deadlines for each kind (§2.8), all 16 committees (§2.9), now at three seeds, the payload at its worst-case sizes, in this report's slot up to 5.6 MB and in PQ-Orbit's up to the gossip limit (§2.10), and what the runs leave out (§1.6), which also points to the runs of other studies that cover some of it.
- One arm was removed: gossipsub with SEACAST's node rules ("improved gossipsub"), which the earlier versions carried. §2.5's hybrid still applies SEACAST's node-level rules to the kinds it leaves on gossipsub. The removed arm's runs and logs stay under the data tag.
- Figures 2–5 and 7 and Tables 5–9 and 12 show all five arms, and four figures were added beside the tables: share in time slot by slot (Figure 1), less bandwidth at the staking operators and the VPS (Figure 7), deadlines per kind (Figure 8) and all 16 committees (Figure 9).
:::
