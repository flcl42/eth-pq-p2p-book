# Gossipsub and SEACAST over a full post-quantum slot

:::warning
**Draft.** The results are preliminary. They still need more runs for statistical relevance, more cross-checks, and the consolidation and publication of the simulation source code.
:::

*Gossipsub and SEACAST simulations · runs of 2026-12-04 and 2026-12-05 · 1,000 nodes · 3 seeds*

*5 December 2026*

These simulations run a full Ethereum slot of the post-quantum specifications and carry every kind of its messages (the votes, the aggregates, the block, the payload, the data columns and the payload-timeliness votes) in three ways:

- **Gossipsub:** every kind on gossipsub, with Prysm-derived settings (Table 3a).
- **Gossipsub with SEACAST's node rules** ("improved gossipsub" for short): every kind still travels whole on gossipsub, but each node applies SEACAST's rules for its links and its control messages.
- **SEACAST:** every kind on SEACAST, cut into chunks with a code, pushed to a few peers and pulled by the rest.

The network, and the sizes and times of most of the slot's messages, come from Anton Nashatyrev's simulations of a post-quantum slot; the rest of the slot follows the post-quantum branch of the consensus specifications (§1.1, §1.2). The runs use Wavetank, our simulator, built on Marco Munizaga's simnet and simlibp2p (§1.1).

## TL;DR

We simulated four post-quantum slots in a row on 1,000 nodes in five bandwidth tiers, at three seeds, with every kind of the slot's messages: the votes, the aggregates, the block, the payload, the data columns and the payload-timeliness votes. The votes are those of 2 of the 16 vote subnets, 3,906 of the slot's 31,250, and the 16 aggregate committees reuse them.

- **SEACAST delivers everything in time.** Every kind reached every tier by its deadline, in every slot of every seed, including the two slowest home tiers (100/50 and 50/25 Mbps, down/up).
- **Gossipsub falls behind on slow links.** From the second slot on, a slot's traffic runs into the next one at the slow home tiers. By the fourth slot plain gossipsub delivers 4–8 % of the votes and 8–17 % of the payloads in time at 100/50, and at 50/25 under 5 % of the blocks and none of the payloads. With SEACAST's node rules gossipsub delivers everything at 100/50 but 95 % of the votes in slots 3 and 4 at one seed; at 50/25 it falls behind from slot 2.
- **SEACAST is fastest where links are slow.** At 50/25 the block reaches 99 % of the nodes in about 0.3 s with SEACAST, against 4 to 6 s with either gossipsub arm. On the well-connected nodes, gossipsub with SEACAST's node rules delivers the votes and the columns as fast as SEACAST or up to 0.1 s sooner, but SEACAST still delivers the block, the payload and the aggregates sooner.
- **SEACAST needs far less bandwidth.** A home node receives a third or less of what it receives under gossipsub, and about half or less of what it receives under gossipsub with SEACAST's node rules.
- **Changing the protocol for only some message types already helps.** With only the votes, the aggregates and the payload on SEACAST, every kind still arrives in time at the slow tiers; moving the rest as well brings the block 1.4 to 3 times sooner from the second slot on.
- **SEACAST holds when the pools and the VPS lose bandwidth.** With their links cut to 200/100 Mbps, SEACAST still delivered every kind to 97 % or more of its members in time, in every slot, while from the second slot on both gossipsub arms delivered under 1 % of the payloads in time in all but one slot (§2.7).

:::info
**What is SEACAST, and where it comes from**

SEACAST (Segmented, Encoded, Availability-sampled broadCAST) is a broadcast protocol for Ethereum's peer-to-peer network, and a step toward solving some of its shortcomings. It builds on the research behind our [*Informed Diffusion*](https://ethresear.ch/t/informed-diffusion-making-home-builders-publish-fast/26151) and [FullDAS](https://ethresear.ch/t/fulldas-towards-massive-scalability-with-32mb-blocks-and-beyond/19529) posts, and on peer-to-peer research by many others, as well as our own earlier work on low-latency streaming, such as push-pull, chunk and peer scheduling, and rate control.

SEACAST combines many networking techniques in one framework whose parameters are set for each traffic type and by each node. Most of the techniques are known from the literature, and some are new. Its early targets were large messages, broadcast to every node or sampled. It turned out to be useful for small messages as well, as this report shows, although for large volumes of small messages other techniques make sense too. Its main mechanisms:

- **Chunks, forwarded as they arrive.** A publisher cuts a message into chunks, and a node forwards each chunk as soon as it arrives, before it holds the whole message.
- **A code, where the message type needs one.** The publisher can add parity chunks with an erasure code, so a node needs enough chunks to rebuild the message, not particular ones. Each message type sets its own code, how many data and parity chunks, or no code at all. In these runs it is Reed–Solomon with as many parity chunks as data chunks, and a message of a single chunk, such as a vote, has none (§1.2).
- **Push to a few, pull by the rest.** A node pushes each chunk to a few peers only and announces what it holds to the others; a peer that lacks a chunk asks one of them for it. The choice between push and announce is handled as a dynamic trade-off, which depends on the traffic and on the state of the diffusion.
- **Rate control.** A node keeps in flight only what its uplink can send in a short time, so its own queue stays short.
- **Samples as well as whole messages.** A node can want only a part of an object, such as the cells it samples, and receive only that part. In this report the data columns are sampled through topics, as in PeerDAS today: a node joins 8, 16 or all 128 column topics and takes each of its columns whole (§1.1).

![SEACAST (simplified) in one picture](https://raw.githubusercontent.com/cskiraly/eth-networking-studies/seacast-u3/seacast/figures/seacast_diagram.png)

*A simplified schema of SEACAST in one picture, from its announcement: the source pushes each chunk to a few peers; a node forwards or announces a chunk soon after it arrives, pushing it to a few peers and announcing it to the rest; a peer that lacks the chunk asks for it, one peer at a time; and, in the picture, any 4 of the 8 coded chunks rebuild the object.*

What sets it apart:

- **An executable specification.** Its rules are written as Python pseudocode, and the specification's text itself runs in a small simulator. Gossipsub has an executable formal model in ACL2s, written apart from its specification.
- **A Lean 4 transcription.** Its code is also transcribed into Lean 4, function by function, and checked against the Python by replaying the simulator's runs. Some basic properties of models of its rules are proven in Veil.
- **Techniques to handle cases beyond the honest one.** It includes techniques to provide protection against dishonest nodes, and has been tested in earlier work against simple adversaries, such as withholding and lying peers.
- **Tested against network disruption.** It has also been tested in restricted-bandwidth scenarios, and designed to provide elastic adaptation to the available resources.

SEACAST also has node-level rules for a node's links and control messages, such as its rate control and paced gossip. They can run on gossipsub without the rest of SEACAST, and this report's "improved gossipsub" does exactly that. Otherwise, SEACAST can run over Waggle.

Read more: SEACAST's announcement on ethresear.ch, [*SEACAST: fast, lean, sampled broadcast for Ethereum, with an executable spec and a formal model*](https://ethresear.ch/t/seacast-fast-lean-sampled-broadcast-for-ethereum-with-an-executable-spec-and-a-formal-model/26167), and its [living version](https://notes.ethereum.org/@cskiraly/seacast), which is kept current; [*Informed Diffusion: making home builders publish fast*](https://ethresear.ch/t/informed-diffusion-making-home-builders-publish-fast/26151), the post it builds on, and that post's card reference, [*Segmented payload diffusion, card by card*](https://notes.ethereum.org/@cskiraly/segmented-stack-cards), which describes each mechanism on its own: its rule, the problem it answers, what it needs and costs, and where the idea comes from; and its [specification](https://github.com/cskiraly/seacast-spec), pseudocode that runs as written in a small simulator, with a formal model. §3 lists more.
:::

## 1. What ran

### 1.1 The network

The network is the one of our previous writeup, [*Post-quantum votes and aggregates on a five-tier network: gossipsub and SEACAST*](https://claude.ai/artifact/Hwn7yff6SRySbb7W7CKbeT) (§2.1): 1,000 nodes in five tiers with Nashatyrev's bandwidths, go-libp2p over QUIC with gossip set up as Prysm sets it up, and simulated links in virtual time. The links, latencies and queues are modelled, so the speed of the machine that runs the simulation does not enter the results.

The tiers, their nodes and bandwidths, and the column topics a node joins are those of Anton Nashatyrev's simulations (his variant A; §4 gives the references). The regions and latencies, the graph of 100 peers a node, and the members of the two vote subnets are ours.

Wavetank, our simulator, to be published after the weekend, is built on Marco Munizaga's [simnet](https://github.com/marcopolo/simnet/tree/v0.0.7), which simulates each node's links with their rates, latencies and queues (FQ-CoDel), and on his simlibp2p (go-libp2p's [`x/simlibp2p`](https://github.com/libp2p/go-libp2p/tree/v0.48.0/x/simlibp2p)), which runs libp2p hosts over simnet. It runs under Go's `testing/synctest`, whose clock moves on only when every goroutine of the simulation is blocked on another one. On it run go-libp2p over QUIC and our modified go-libp2p-pubsub, which carries both gossipsub arms and Wavetank's SEACAST. Gossip is set up as Prysm sets it up: its message ids, topic names, SSZ-snappy encoding and gossipsub parameters. simlibp2p is used as go-libp2p v0.48.0 ships it. Our copy of simnet differs from his v0.0.7 in these ways:

- CoDel runs both of its rules, the one on the backlog as well as the one on how long a packet waited; v0.0.7 runs only the second. Its target and interval can be set, and its drops are counted by node class.
- Each socket's count of the bytes its downlink handed it can be read: it gives the bytes of §1.4.
- A network can run in partitions, each a simnet in its own synctest bubble, joined by an exchange in windows.
- On the real clock a link may send a few milliseconds of its rate at once, not one packet. Under synctest, as here, it sends one packet at a time, as v0.0.7 does.

**Table 1: the tiers.**

| tier         | nodes | downlink/uplink | publishes besides votes                                                       | vote-subnet members (of each of 2) | column topics (of 128) |
|--------------|-------|-----------------|-------------------------------------------------------------------------------|------------------------------------|------------------------|
| Pools        | 100   | 10 Gbps         | the block, the payload and the columns (one pool a slot), and every aggregate | 100                                | 128                    |
| VPS          | 600   | 500/500 Mbps    | nothing else                                                                  | 75                                 | 16                     |
| 200/100 home | 100   | 200/100 Mbps    | nothing else                                                                  | 6                                  | 8                      |
| 100/50 home  | 100   | 100/50 Mbps     | nothing else                                                                  | 6                                  | 8                      |
| 50/25 home   | 100   | 50/25 Mbps      | nothing else                                                                  | none                               | 8                      |

Any node can publish votes and payload-timeliness votes: each message's publisher is drawn at random.

Every node has 100 peers in a random graph fixed for the run, and sits in one of five regions; a packet takes 8 to 15 ms one way within a region and 30 to 110 ms between regions, each pair of nodes up to 20 % more or less. Every node is in the block's topic, the aggregates' topic and the payload's topic. A pool joins all 128 column topics, a VPS 16 and a home node 8. These are the previous writeup's column topics, unchanged.

### 1.2 The slot and its traffic

The slot follows the post-quantum branch of the consensus specifications (`pq`, commit [`b73c6956b0`](https://github.com/ethereum/consensus-specs/tree/b73c6956b0)), the previous writeup's "spec's scenario". A slot is 12 s. The table gives each kind's messages, timed from the slot's start, and how SEACAST sends them. Both gossipsub arms send every message whole.

The scenario adapts Nashatyrev's workload of a post-quantum slot. From his come the sizes of the block's body, the payload, the columns, the votes and the aggregates, the release times of the payload, the columns and the votes, and the deadlines, which follow Gloas and his model. From the `pq` branch come the payload as one message (his is 64 messages of 16 KiB), a merged proof in the block, of the aggregates' size (his 260 KiB), the four aggregators a committee that send at staggered times, and the 512 payload-timeliness votes at 9 s. The slot carries the votes of 2 of the 16 vote subnets, 3,906 of the 31,250, and the 16 aggregate committees reuse those votes.

**Table 2: the slot's messages.**

| kind                     | messages a slot                                   | size                                                | released   | deadline | how SEACAST sends a message                              |
|--------------------------|---------------------------------------------------|-----------------------------------------------------|------------|----------|----------------------------------------------------------|
| block                    | 1                                                 | 274,432 B (8,192 B and a merged proof of 266,240 B) | 0 s        | 3 s      | 17 chunks and 17 parity chunks (any 17 of 34 rebuild it) |
| payload                  | 1                                                 | 1,048,576 B                                         | 1 s        | 6 s      | 64 chunks of 16 KiB and 64 parity chunks                 |
| data columns             | 128, each on its own topic                        | 43,008 B                                            | 1 s        | 6 s      | 3 chunks and 3 parity chunks                             |
| votes                    | 1,953 in each of 2 subnets                        | 2,548 B                                             | 3 s        | 5 s      | whole, as one chunk                                      |
| aggregates               | 16 to 64 (four staggered aggregators a committee) | 266,240 B                                           | 7.2 to 9 s | 12 s     | 17 chunks and 17 parity chunks                           |
| payload-timeliness votes | 512                                               | 2,454 B                                             | 9 s        | 12 s     | whole, as one chunk                                      |

The 12 s deadline of the aggregates is ours: the spec leaves the earliest proposer until 24 s to receive and merge them.

Each kind's shape comes from its size and a chunk unit of 16,384 B, with as many parity chunks as data chunks (a Reed-Solomon code). A message of one chunk gets no parity chunk, since its one parity chunk would be a second copy of the message.

The columns use a simple encoding here. Each column holds one 2,048-byte cell from each of 21 blobs, already extended by PeerDAS, and SEACAST carries it as one message of 3 chunks with 3 parity chunks of its own. A more advanced encoding, in which each cell is checked on its own as it arrives and a blob's row can be rebuilt from any half of its cells, is described in our note [*PQ-PeerDAS over SEACAST*](https://notes.ethereum.org/@cskiraly/pq-das-over-seacast). SEACAST also supports real cell-level sampling, similar to [FullDAS](https://ethresear.ch/t/fulldas-towards-massive-scalability-with-32mb-blocks-and-beyond/19529), in which a node receives only the cells it samples; this report samples through column topics instead (§1.1).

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

One pool a slot publishes the block, the payload and the columns. The votes come from all 1,000 nodes, drawn at random. The aggregators are drawn from the pools: aggregator p (0 to 3) collects votes until 4.8 + 0.6p s and sends at 7.2 + 0.6p s, unless an aggregate it already holds covers every vote it collected. Under SEACAST every slot of every seed sent 16 aggregates, one a committee: each later aggregator already held an aggregate that covered every vote it had collected. Under the gossipsub arms later aggregators sent as well in a few slots, up to 35 aggregates in one. No signature or proof is made or checked, coding takes no time, and only the votes' validation costs time (32 µs a vote on four workers a node).

### 1.3 The three arms

**Table 3: the arms.**

|                                     | gossipsub (`cg`)                                     | gossipsub with SEACAST's node rules (`cn`) | SEACAST (`all`)                                                                             |
|-------------------------------------|------------------------------------------------------|--------------------------------------------|---------------------------------------------------------------------------------------------|
| how a message travels               | whole, pushed to the mesh and announced by IHAVE     | whole, as in gossipsub                     | in chunks with a code (Table 2), pushed to a few peers, announced to the rest and asked for |
| SEACAST's node-level rules          | no                                                   | yes                                        | yes                                                                                         |
| SEACAST's forwarding and pull rules | no                                                   | on no topic (`SMSG_PHASE_ALL=0`)           | on every kind                                                                               |
| kinds on SEACAST (`SMSG_SEG_KINDS`) | none                                                 | none                                       | all six                                                                                     |
| test binary (md5)                   | `a4fad386` at seed 1024, `0ad4ada1` at 2048 and 3072 | the same                                   | `a4fad386`                                                                                  |

SEACAST's node-level rules are the window of bytes in flight, paced gossip, the HAVE bitmaps and the heartbeat limits. Its offer table and parked IHAVEs belong to its pull rule, which in improved gossipsub acts on no topic, so every message id is pushed and asked for as stock gossipsub does: from every announcer.

Gossipsub runs with Prysm's parameters, except an outbound queue of 1,000 gossipsub `RPC` frames a peer (Prysm's is 600). Table 3a gives the settings.

**Table 3a: gossipsub's settings.**

| setting | value |
|---|---|
| mesh degree `D`, its low and high marks | 8, 6 and 12 (Prysm's) |
| peers that get gossip outside the mesh (`Dlazy`) | 6 (go-libp2p-pubsub's default) |
| message cache: history and gossip windows | 6 and 3 heartbeats (Prysm's) |
| heartbeat | 700 ms (Prysm's) |
| flood publishing | off; a node outside a vote subnet publishes into it through fanout |
| outbound queue a peer | 1,000 `RPC` frames (Prysm's is 600) |
| heartbeat limits on IHAVE and IDONTWANT entries | gossipsub 10 and 1,000 (go-libp2p-pubsub's defaults), improved gossipsub 13,836 and 13,836, SEACAST 22,572 and 22,572 |

SEACAST's limits on IHAVE and IDONTWANT entries and on offers held per peer scale with a slot's chunk ids, at three and four times their number. Its kinds share a node's window first come, first served (FIFO): the window grants its slots to the waiting peers in the order they began to wait, whatever kind they send next, so no kind goes ahead of another. Rules that let one kind go first, such as votes first, were tried on a Prysm devnet with slow uplinks, in [*Gossip priorities in Prysm on constrained uplinks*](https://claude.ai/artifact/EVWuARFBgFZTgXRaMY56P1) (slides); this report runs none of them.

SEACAST ran on test binary md5 `a4fad386` at all three seeds. The gossipsub arms ran on it at seed 1024. At seeds 2048 and 3072 they ran on md5 `0ad4ada1`, which adds the instrument of §2.5. Its only other change that this test runs is in the fork's `doSendRPC`, which now writes a flag only when its value changes. Before the two binaries' runs were read together, two runs at seed 2048 were repeated on `0ad4ada1` and compared with their `a4fad386` runs:

- SEACAST: no p50 and no p90 of a kind, tier and slot moved by more than 14 %; six p99s moved by 17–27 %.
- SEACAST on three kinds (§2.6): slot 2's block moved by 24–44 % at p50 at every tier and up to 50 % at p99. That arm sends the block over gossipsub, as the gossipsub arms send every kind.

The gossipsub arms were not rerun on both binaries. Their shares in time agree across the three seeds, which ran on both (Tables 6 and 7).

### 1.4 What is measured

A delivery is a (message, member) pair, the publisher excluded; a member of a message is a node subscribed to its topic. A message cut into chunks is delivered when the member holds enough distinct chunks to rebuild it. "In time" counts the deliveries made by the message's deadline, over a tier's pairs. A delay is the 99th percentile (p99) over a tier's pairs, from the message's release, the undelivered counted as later than any delivery. A p99 is "missed" when more than 1 % of the tier's pairs were still undelivered at the slot's end. For the aggregates, the share in time counts the votes a node holds through the aggregates it received. The bytes are what a node's downlink hands its socket in a slot, that is, the bytes it receives, for the tier's median node.

Each run simulates four slots back to back, so a slot that ends behind shows in the next. The first slot starts cold. A seed fixes the regions, the graph, the topics' members and the publishers.

### 1.5 The runs

**Table 4: the runs.**

| arm                | seed | binary     | machine                  | wall time | peak memory |
|--------------------|------|------------|--------------------------|-----------|-------------|
| gossipsub          | 1024 | `a4fad386` | protocol-autoresearch-01 | 43:06     | 77.79 GiB   |
| gossipsub          | 2048 | `0ad4ada1` | protocol-autoresearch-04 | 1:12:37   | 77.99 GiB   |
| gossipsub          | 3072 | `0ad4ada1` | protocol-autoresearch-01 | 43:42     | 79.22 GiB   |
| improved gossipsub | 1024 | `a4fad386` | protocol-autoresearch-01 | 1:10:37   | 140.52 GiB  |
| improved gossipsub | 2048 | `0ad4ada1` | protocol-autoresearch-01 | 1:06:51   | 135.99 GiB  |
| improved gossipsub | 3072 | `0ad4ada1` | protocol-autoresearch-02 | 1:05:05   | 135.29 GiB  |
| SEACAST            | 1024 | `a4fad386` | protocol-autoresearch-03 | 51:22     | 159.88 GiB  |
| SEACAST            | 2048 | `a4fad386` | protocol-autoresearch-01 | 42:32     | 159.69 GiB  |
| SEACAST            | 3072 | `a4fad386` | protocol-autoresearch-03 | 54:21     | 157.20 GiB  |

Every run passed its known answers: rc 0, PASS, Wavetank's own checks and the binary's md5. The wall times differ with the machines' load (04 was busy with other work); the load does not change the simulated links. Reruns of a cell can still differ by a few points in the saturated arms (Figure 3's reruns, §2.5).

## 2. Results

### 2.1 In time

SEACAST delivered every kind in time at the 100/50 and 50/25 tiers, in every slot of every seed. Both gossipsub arms fall short there, and the shortfall grows from slot to slot. Table 5 gives the least share over 3 seeds × 4 slots, and Tables 6 and 7 give the two tiers slot by slot.

**Table 5: share in time, the least over 3 seeds × 4 slots.**

| kind (deadline)                 | tier   | gossipsub | improved gossipsub | SEACAST |
|---------------------------------|--------|-----------|--------------------|---------|
| block (3 s)                     | 100/50 | 85 %      | 100 %              | 100 %   |
| block (3 s)                     | 50/25  | 1 %       | 19 %               | 100 %   |
| payload (6 s)                   | 100/50 | 8 %       | 100 %              | 100 %   |
| payload (6 s)                   | 50/25  | 0 %       | 0 %                | 100 %   |
| data columns (6 s)              | 100/50 | 98.8 %    | 100 %              | 100 %   |
| data columns (6 s)              | 50/25  | 77.4 %    | 91.8 %             | 100 %   |
| votes (5 s)                     | 100/50 | 4.4 %     | 95.2 %             | 100 %   |
| votes in the aggregates (12 s)  | 100/50 | 6 %       | 100 %              | 100 %   |
| votes in the aggregates (12 s)  | 50/25  | 0.1 %     | 25.8 %             | 100 %   |
| payload-timeliness votes (12 s) | 100/50 | 52.3 %    | 100 %              | 100 %   |
| payload-timeliness votes (12 s) | 50/25  | 1.6 %     | 35.3 %             | 100 %   |

The 50/25 tier holds no vote-subnet members, so it has no row for the votes. The 100/50 tier has twelve vote members, six in each subnet, so its share of the votes rests on twelve nodes a run.

**Table 6: the 100/50 tier, share in time by slot (least to most over 3 seeds).**

| kind (deadline)                 | arm                | slot 1      | slot 2      | slot 3      | slot 4      |
|---------------------------------|--------------------|-------------|-------------|-------------|-------------|
| block (3 s)                     | gossipsub          | 100 %       | 99–100 %    | 92–96 %     | 85–91 %     |
|                                 | improved gossipsub | 100 %       | 100 %       | 100 %       | 100 %       |
|                                 | SEACAST            | 100 %       | 100 %       | 100 %       | 100 %       |
| payload (6 s)                   | gossipsub          | 100 %       | 49–64 %     | 17–26 %     | 8–17 %      |
|                                 | improved gossipsub | 100 %       | 100 %       | 100 %       | 100 %       |
|                                 | SEACAST            | 100 %       | 100 %       | 100 %       | 100 %       |
| data columns (6 s)              | gossipsub          | 100 %       | 100 %       | 99.6–99.9 % | 98.8–99.5 % |
|                                 | improved gossipsub | 100 %       | 100 %       | 100 %       | 100 %       |
|                                 | SEACAST            | 100 %       | 100 %       | 100 %       | 100 %       |
| votes (5 s)                     | gossipsub          | 72.1–82.9 % | 17.1–20.0 % | 8.5–10.4 %  | 4.4–7.8 %   |
|                                 | improved gossipsub | 100 %       | 100 %       | 96.8–100 %  | 95.2–100 %  |
|                                 | SEACAST            | 100 %       | 100 %       | 100 %       | 100 %       |
| votes in the aggregates (12 s)  | gossipsub          | 87.9–92.9 % | 47.6–52.6 % | 13.6–19.0 % | 6.0–10.2 %  |
|                                 | improved gossipsub | 100 %       | 100 %       | 100 %       | 100 %       |
|                                 | SEACAST            | 100 %       | 100 %       | 100 %       | 100 %       |
| payload-timeliness votes (12 s) | gossipsub          | 83.7–85.3 % | 67.4–71.3 % | 59.3–60.4 % | 52.3–59.4 % |
|                                 | improved gossipsub | 100 %       | 100 %       | 100 %       | 100 %       |
|                                 | SEACAST            | 100 %       | 100 %       | 100 %       | 100 %       |

**Table 7: the 50/25 tier, share in time by slot (least to most over 3 seeds).**

| kind (deadline)                 | arm                | slot 1      | slot 2      | slot 3      | slot 4      |
|---------------------------------|--------------------|-------------|-------------|-------------|-------------|
| block (3 s)                     | gossipsub          | 100 %       | 6–12 %      | 1–5 %       | 1–4 %       |
|                                 | improved gossipsub | 100 %       | 67–72 %     | 39–48 %     | 19–25 %     |
|                                 | SEACAST            | 100 %       | 100 %       | 100 %       | 100 %       |
| payload (6 s)                   | gossipsub          | 60–80 %     | 0 %         | 0 %         | 0 %         |
|                                 | improved gossipsub | 100 %       | 0 %         | 0 %         | 0 %         |
|                                 | SEACAST            | 100 %       | 100 %       | 100 %       | 100 %       |
| data columns (6 s)              | gossipsub          | 100 %       | 90.4–92.6 % | 77.4–80.6 % | 80.3–83.3 % |
|                                 | improved gossipsub | 100 %       | 99.6–99.8 % | 96.9–98.1 % | 91.8–93.0 % |
|                                 | SEACAST            | 100 %       | 100 %       | 100 %       | 100 %       |
| votes in the aggregates (12 s)  | gossipsub          | 26.4–33.6 % | 0.6–0.8 %   | 0.1–0.8 %   | 0.9–1.7 %   |
|                                 | improved gossipsub | 99.3–99.8 % | 57.5–62.8 % | 39.7–41.5 % | 25.8–26.8 % |
|                                 | SEACAST            | 100 %       | 100 %       | 100 %       | 100 %       |
| payload-timeliness votes (12 s) | gossipsub          | 40.6–44.2 % | 6.3–7.9 %   | 1.6–1.8 %   | 3.1–4.8 %   |
|                                 | improved gossipsub | 94.9–96.8 % | 74.9–80.7 % | 59.7–62.1 % | 35.3–36.9 % |
|                                 | SEACAST            | 100 %       | 100 %       | 100 %       | 100 %       |

Slot 1 starts cold, and improved gossipsub delivers nearly everything in it. Improved gossipsub holds the 100/50 tier, but for a few votes at one seed. At 50/25 it slows the fall but does not stop it. Plain gossipsub falls at both tiers. From slot 2 its 50/25 tier gets at most 12 % of the block, the payload, the payload-timeliness votes and the votes in the aggregates in time, and 77–93 % of the columns.

### 2.2 Delay

Figure 1 shows the p99 delay of each kind at each tier in slots 2–4, for the three arms, and Table 8 gives the medians.

![Six panels, one per kind, each showing the p99 delay by tier on a log scale for gossipsub, improved gossipsub and SEACAST. SEACAST stays between about 0.2 and 1.7 seconds at every tier. Both gossipsub arms rise steeply at the 100/50 and 50/25 tiers, where many of their values sit in a grey band at the top that marks more than 1 % of deliveries missed by the slot's end. At the pools and the VPS the three arms are close.](https://raw.githubusercontent.com/cskiraly/eth-networking-studies/c4c4c615a3a857815c3134d13c1406bad5a22bcf/fullslot/figures/fig1-p99.png)

**Figure 1: the p99 delay from release, by tier, in slots 2–4, on a log scale.** Each bar runs from the least to the most of nine values (3 seeds × 3 slots); the marker is their median. A value in the grey band is missed: more than 1 % of the tier's pairs were undelivered at the slot's end. A bar that reaches the band has no time scale beyond its edge.

**Table 8: p99 delay from release (ms) in slots 2–4, the median over 3 seeds × 3 slots.** "missed (n of 9)" means the median and n of the nine values are missed.

| kind                     | arm                | Pools | VPS | 200/100               | 100/50          | 50/25                 |
|--------------------------|--------------------|-------|-----|-----------------------|-----------------|-----------------------|
| Block                    | gossipsub          | 361   | 364 | 495                   | 3,515           | 6,311                 |
|                          | improved gossipsub | 370   | 418 | 410                   | 903             | 4,221                 |
|                          | SEACAST            | 241   | 251 | 245                   | 265             | 306                   |
| Payload                  | gossipsub          | 754   | 736 | 1,110                 | 7,046           | missed (9 of 9)       |
|                          | improved gossipsub | 868   | 778 | 879                   | 1,695           | missed (9 of 9)       |
|                          | SEACAST            | 389   | 340 | 374                   | 588             | 993                   |
| Data columns             | gossipsub          | 199   | 197 | 231                   | 3,597           | missed (7 of 9)       |
|                          | improved gossipsub | 192   | 197 | 215                   | 407             | 7,309 (3 of 9 missed) |
|                          | SEACAST            | 215   | 213 | 217                   | 239             | 434                   |
| Payload-timeliness votes | gossipsub          | 415   | 420 | 1,953                 | missed (9 of 9) | missed (9 of 9)       |
|                          | improved gossipsub | 229   | 232 | 460                   | 1,644           | missed (9 of 9)       |
|                          | SEACAST            | 258   | 267 | 351                   | 513             | 968                   |
| Votes                    | gossipsub          | 297   | 956 | 1,455                 | missed (9 of 9) | no members            |
|                          | improved gossipsub | 260   | 586 | 605                   | 1,484           | no members            |
|                          | SEACAST            | 340   | 685 | 709                   | 1,068           | no members            |
| Aggregates               | gossipsub          | 505   | 542 | 2,839 (3 of 9 missed) | missed (9 of 9) | missed (9 of 9)       |
|                          | improved gossipsub | 504   | 553 | 952                   | 1,970           | missed (9 of 9)       |
|                          | SEACAST            | 394   | 423 | 615                   | 889             | 1,639                 |

The medians fall into three groups:

- **The block, the payload and the aggregates** arrive sooner with SEACAST at every tier. The gap grows as the tiers get slower: the block takes 241 ms at the pools and 306 ms at 50/25 with SEACAST, against 361 ms and 6,311 ms with gossipsub.
- **At the two slow tiers** both gossipsub arms fall far behind. At 50/25 both miss several kinds' p99 in every slot, and gossipsub misses several at 100/50 too.
- **At the pools and the VPS**, improved gossipsub is level with SEACAST or sooner for the votes, the columns and the payload-timeliness votes, sooner by under 0.1 s. Plain gossipsub is sooner for some of them and later for others.

SEACAST's largest p99 in slots 2–4, over every kind, tier, slot and seed, is 1,691 ms: the aggregates at 50/25 in slot 4 at seed 2048.

### 2.3 Bandwidth

Figure 2 shows the bytes the tier's median node receives in a slot, and how many fewer SEACAST's receives than each gossipsub arm's. Each saving pairs a slot of a seed with the same slot at the same seed.

![Left: megabytes received a slot by the median node of each tier for gossipsub, improved gossipsub and SEACAST. SEACAST is lowest at every tier, about 20 MB at the home tiers. Gossipsub reaches the dashed 'link full' line at 100/50 (150 MB) and at 50/25 (75 MB), and improved gossipsub reaches it at 50/25. Right: SEACAST's saving in percent against each gossipsub arm, from about 30-50 % at the pools to about 50-87 % at the home tiers.](https://raw.githubusercontent.com/cskiraly/eth-networking-studies/c4c4c615a3a857815c3134d13c1406bad5a22bcf/fullslot/figures/fig2-bytes.png)

**Figure 2: the bytes the tier's median node receives in a slot (left) and SEACAST's saving against each gossipsub arm (right).** Each bar runs from the least to the most of twelve values (3 seeds × 4 slots); the marker is their median. "link full" marks the downlink's whole capacity over a 12-s slot.

**Table 9: bytes received a slot (MB, the tier's median node), least to most over 3 seeds × 4 slots, and SEACAST's saving at the same seed and slot.**

| tier    | gossipsub   | improved gossipsub | SEACAST   | fewer than gossipsub | fewer than improved gossipsub |
|---------|-------------|--------------------|-----------|----------------------|-------------------------------|
| Pools   | 131.2–170.6 | 115.0–145.1        | 64.7–98.3 | 33.4–50.7 %          | 30.1–44.5 %                   |
| VPS     | 51.5–79.1   | 44.5–47.2          | 18.0–27.8 | 46.7–66.5 %          | 39.0–59.9 %                   |
| 200/100 | 67.5–157.6  | 49.9–57.3          | 17.1–24.2 | 72.0–85.1 %          | 55.4–65.9 %                   |
| 100/50  | 74.8–150.0  | 60.9–82.7          | 19.2–22.1 | 74.3–86.9 %          | 68.3–75.9 %                   |
| 50/25   | 67.2–75.0   | 41.6–75.0          | 18.6–21.4 | 68.2–75.2 %          | 48.6–75.2 %                   |

From slot 2, gossipsub's median node at 100/50 and 50/25, and improved gossipsub's at 50/25, receive at the downlink's full rate for the whole slot. Where a gossipsub arm fills its link, its count is set by the link, not by what the arm would send, and the saving is measured against that capped count.

### 2.4 Memory

SEACAST takes 1.98–2.06 times gossipsub's memory in the simulation, and 14–17 % more than improved gossipsub's, at the same seeds (Table 10). This is Wavetank's memory for 1,000 nodes, not a node's. Note that our implementation is not yet optimized for memory, and the increase may also be due to the lower latencies overall. This is yet to be analyzed.

**Table 10: peak memory of a run (GiB, GNU time).**

| seed | gossipsub | improved gossipsub | SEACAST |
|------|-----------|--------------------|---------|
| 1024 | 77.79     | 140.52             | 159.88  |
| 2048 | 77.99     | 135.99             | 159.69  |
| 3072 | 79.22     | 135.29             | 157.20  |

### 2.5 Traffic over time in the slot

The runs at seeds 2048 and 3072 on `0ad4ada1` carry an instrument that counts each node's traffic in bins of 50 ms from the slot's start, by kind of message and by type of control message. Figure 3 uses the three arms at seed 2048, rerun with a counter on each node's link: gossipsub, improved gossipsub and SEACAST. It shows, for a node of the 100/50 and 50/25 tiers, the data it sent and received, by kind, the control messages it sent and received, and every byte its link carried, over the four slots: what it sent above the line, and what it received below it.

![Six panels: three arms (gossipsub, improved gossipsub, SEACAST) by two tiers (100/50 and 50/25). Each shows the Mbps a node sent, stacked by kind above a zero line, and received, stacked by kind below it, over four 12-second slots, with a dotted line for control messages and a solid line for the bytes the link carried on each side. Under both gossipsub arms the downlink runs at or near its rate for most of the time after the aggregates' release, the sent stack rises to nearly five times the uplink, and the received stack can lag the link's line and spike above it. Under SEACAST each kind is a short spike after its release, sent and received alike, the stacks follow the link line, and the link is idle between spikes.](https://raw.githubusercontent.com/cskiraly/eth-networking-studies/c4c4c615a3a857815c3134d13c1406bad5a22bcf/fullslot/figures/fig3-traffic.png)

**Figure 3: the data a node sent (above the line) and received (below it), by kind, its control messages, and the bytes its link carried, in Mbps averaged over 500 ms; seed 2048, slots 1–4.** A node's rate is the tier's mean: the bytes of the tier's 100 nodes in a bin, divided by 100 and by the bin's length. The thin vertical lines mark the slots' starts, and the dashed lines the tier's uplink (above) and downlink (below). The three panels of a tier share one scale. The stacks count a message when the node queues it and when its last byte arrives; the solid line counts bytes as the link carries them.

The instrument counts a received message's bytes when its last byte has arrived, so a whole message on gossipsub appears in the bin where its last byte arrived. A 500 ms average can then exceed the link's rate, and a slow message appears late, or not at all while it is still arriving. It counts a sent message or chunk when the node puts it in its queue for a peer, not when the link carries it, and a chunk cancelled from the queue later still counts. The solid line counts every byte, headers included, as the node's link carries it. Under improved gossipsub, for example, the 100/50 node queued nearly five times its uplink's rate when the aggregates go out. SEACAST's chunks of about 16 KiB arrive soon after they start, so its stacks sit close to the link's line.

- **Both gossipsub arms:** from slot 2 a slot's data has not finished arriving when the next slot starts. At each slot's end, the 50/25 tier's median node still held up to 84 MB of part-received messages under gossipsub, and up to 14 MB under improved gossipsub. In both, the aggregates and the payload-timeliness votes of one slot overlap the next slot's block and payload.
- **SEACAST:** each kind arrives in a burst after its release, and the link is idle between bursts. At every slot's end the 50/25 tier's median node held no part-received message.
- **Copies:** under improved gossipsub, much of the 50/25 node's full link carries copies. In slot 2, the 50/25 tier's median node received 19.6 times the aggregates' bytes it completed under improved gossipsub, and 2.2 times under SEACAST (parity chunks included), and the other kinds 4 to 14 times against 2 to 5 times. Plain gossipsub's ratios are not comparable: they divide by the bytes of this slot's messages the node received in full, and its node received few of them in full while bytes of earlier slots' messages still arrived. The runs don't separate where improved gossipsub's copies come from: pushes from the mesh, or answers to requests.
- **Control messages:** they stay under 12 Mbps for the mean node of these two tiers in a 500 ms average, in any arm. Under SEACAST, where every kind's chunks are announced and asked for, that node receives about 2 MB of control messages a slot, against under 1 MB under the gossipsub arms. SEACAST's control messages are not yet optimized, for example by coalescing them or by an encoding suited to each kind of traffic.

Figure 4 sums the same runs up over the four slots, for every tier: the MB a node sent and received each second, by kind and for its control messages, and what its link carried. In every arm the node queued more than its link carried: a message or chunk counts as sent when it is queued, even if it is cancelled from the queue later or is still there at the end. In proportion, the gap is largest under SEACAST at the pools and the VPS, and under the gossipsub arms at the 50/25 tier. On the received side gossipsub stands apart. Under gossipsub the link received 16–71 % more than arrived whole at the three slowest tiers, most of the rest in messages cut short or still arriving when the run ended. Under improved gossipsub and SEACAST it received 4–10 % more at every tier.

![Five panels, one per tier (pools, VPS, 200/100, 100/50, 50/25), each with one bar for each of the three arms (gossipsub, improved gossipsub, SEACAST): the MB/s a node sent, stacked by kind above a zero line, and received, stacked by kind below it, with a mark across each bar for the bytes the link carried. In every arm the sent bars rise above the link's mark: under SEACAST most at the pools and the VPS, under the gossipsub arms most at the 50/25 tier. Under gossipsub the received bars stay well inside the link's mark at the slower tiers, most at the 50/25 tier; under improved gossipsub and SEACAST they are close to it. Under SEACAST the bars are the smallest at every tier.](https://raw.githubusercontent.com/cskiraly/eth-networking-studies/c4c4c615a3a857815c3134d13c1406bad5a22bcf/fullslot/figures/fig4-volume.png)

**Figure 4: a node's traffic over the four slots of seed 2048, in MB/s: what it sent (above the line) and received (below it), by kind and for its control messages, and the bytes its link carried (the mark across each bar).** A node is the tier's mean node. The bars date bytes as Figure 3 does: a message or chunk queued and never sent counts as sent, and the bytes of a message still arriving at the end count only on the link. Each tier has its own scale.

### 2.6 SEACAST on three kinds

This section adds a fourth arm. It carries only the votes, the aggregates and the payload on SEACAST, and sends the block, the columns and the payload-timeliness votes whole on gossipsub, under SEACAST's node-level rules. So it shows what changing the protocol for only some message types gains, between gossipsub with SEACAST's node rules and SEACAST on every kind. It ran on SEACAST's binary (`a4fad386`), with these settings changed:

**Table 11: SEACAST on three kinds against SEACAST.**

| setting                                   | SEACAST on three kinds          | SEACAST                                                              |
|-------------------------------------------|---------------------------------|----------------------------------------------------------------------|
| kinds on SEACAST (`SMSG_SEG_KINDS`)       | votes, aggregates, payload      | votes, aggregates, payload, block, columns, payload-timeliness votes |
| shapes (`SMSG_SEG_SHAPES`)                | aggregates 17+17, payload 64+64 | also block 17+17, columns 3+3, payload-timeliness votes 1+0          |
| control-message limits (IHAVE, IDONTWANT) | 20,553                          | 22,572                                                               |
| offers held per peer                      | 27,404                          | 30,096                                                               |
| sharing among SEACAST's kinds             | FIFO                            | FIFO                                                                 |

Like SEACAST, it delivered every kind in time at 100/50 and 50/25, in every slot of every seed, and sent 16 aggregates in every slot. Figure 5 compares each case's p99: the three-kind arm's divided by SEACAST's, for every tier, slot and seed. Above 1× the case is sooner with SEACAST.

![For each kind, one mark per tier, slot and seed showing the three-kind arm's p99 divided by SEACAST's p99 on a log scale. All block marks are above 1; payload, columns and payload-timeliness votes are above 1 at the slow tiers; votes and aggregates cluster around 1.](https://raw.githubusercontent.com/cskiraly/eth-networking-studies/c4c4c615a3a857815c3134d13c1406bad5a22bcf/fullslot/figures/fig5-speedup.png)

**Figure 5: the three-kind arm's p99 ÷ SEACAST's p99, for every tier, slot and seed.** Hollow marks are slot 1.

- **The block** is sooner with SEACAST in all 60 cases. In slots 2–4 it is 1.4–3× sooner, most at the 50/25 tier, and in slot 1 up to 5× sooner.
- **The payload, the columns and the payload-timeliness votes** gain at the slow tiers. At 100/50 and 50/25 they are sooner or level in 71 of 72 cases, by up to 1.6×. At the pools, the VPS and 200/100 they are mixed, within 0.2 s either way, and the payload-timeliness votes are later at the pools and the VPS.
- **The votes and the aggregates** were on SEACAST in both arms, and they move both ways. Both stay within 0.25 s either way.

**Table 12: bytes received a slot (MB, the tier's median node), least to most over 3 seeds × 4 slots.**

| tier    | SEACAST on three kinds | SEACAST   | fewer bytes |
|---------|------------------------|-----------|-------------|
| Pools   | 92.7–112.4             | 64.7–98.3 | 10.6–30.2 % |
| VPS     | 24.5–32.7              | 18.0–27.8 | 14.2–28.0 % |
| 200/100 | 24.1–29.7              | 17.1–24.2 | 16.5–30.8 % |
| 100/50  | 27.3–29.1              | 19.2–22.1 | 23.5–30.9 % |
| 50/25   | 29.2–30.3              | 18.6–21.4 | 28.2–37.5 % |

The slowest tier saves the most: its median node receives about 19 MB a slot instead of about 30 MB. In the simulation, SEACAST takes 26–34 % more memory than the three-kind arm.

### 2.7 Less bandwidth at the pools and the VPS

In the runs above the pools have 10 Gbps links and the VPS 500/500 Mbps. Two more sets of runs lower them and leave the three home tiers as they are:

- **The pools at 500/500 Mbps,** the VPS's links. Three arms, three seeds.
- **The pools and the VPS at 200/100 Mbps,** the links of the 200/100 home tier, so that 800 of the 1,000 nodes have a 100 Mbps uplink. Three arms, three seeds.

Everything else is as in §1: the network, the slot, the arms and their settings; the gossipsub arms ran on `a4fad386` at every seed. Table 13 gives each kind's share of its members that had it by its deadline, over all tiers together (Tables 5–7 give single tiers), the least over 3 seeds × 4 slots. An aggregate counts once for each member, so a slot in which more aggregators release their own has more to deliver.

**Table 13: share of all members in time, the least over 3 seeds × 4 slots.**

| kind (deadline) | arm | pools at 10 Gbps | pools at 500/500 | pools and VPS at 200/100 |
|---|---|---|---|---|
| block (3 s) | gossipsub | 88.7 % | 89.2 % | 0.3 % |
| | improved gossipsub | 91.9 % | 92.0 % | 6.9 % |
| | SEACAST | 100 % | 100 % | 99.8 % |
| payload (6 s) | gossipsub | 80.8 % | 80.2 % | 0 % |
| | improved gossipsub | 90.0 % | 90.0 % | 0.1 % |
| | SEACAST | 100 % | 100 % | 99.4 % |
| data columns (6 s) | gossipsub | 99.3 % | 99.3 % | 78.6 % |
| | improved gossipsub | 99.7 % | 99.7 % | 94.0 % |
| | SEACAST | 100 % | 100 % | 99.99 % |
| votes (5 s) | gossipsub | 96.8 % | 96.8 % | 3.3 % |
| | improved gossipsub | 99.8 % | 99.99 % | 30.9 % |
| | SEACAST | 100 % | 100 % | 99.5 % |
| aggregates (12 s) | gossipsub | 77.0 % | 76.7 % | 0.05 % |
| | improved gossipsub | 92.6 % | 84.2 % | 12.1 % |
| | SEACAST | 100 % | 100 % | 97.4 % |
| payload-timeliness votes (12 s) | gossipsub | 85.5 % | 85.8 % | 57.7 % |
| | improved gossipsub | 93.5 % | 93.7 % | 91.7 % |
| | SEACAST | 100 % | 100 % | 99.2 % |

**The pools at 500/500.** The least shares hardly move: each is within 1 point of the 10 Gbps runs, except improved gossipsub's aggregates, where more aggregators released their own (19 messages in one slot instead of 16). SEACAST still delivers every kind to every member in time. What changes is the delay. In slot 1 the payload reaches the median member about 0.1 s later with SEACAST, and 0.4–0.7 s later with the two gossipsub arms. The pools, which dropped nothing on their own links at 10 Gbps, now drop some under every arm.

**The pools and the VPS at 200/100.** In slot 1 both gossipsub arms still deliver the block and the columns to every member at all three seeds, but not the payload: gossipsub's reaches almost none of its members in time and improved gossipsub's at most two thirds. From slot 2 on the block falls behind too, most under gossipsub, and the payload stays under 5 % under both. The votes fall from about 75 % in slot 1 to 3 % in slot 4 under gossipsub, and from 92 % to 31 % under improved gossipsub. SEACAST keeps the block, the payload, the columns and the votes at 99.4 % or more and every kind at 97.4 % or more, in every slot. In slot 1 the payload reaches the median member in 1.1–1.4 s with SEACAST, about 5 s with improved gossipsub, and 9.5–10 s or not within the slot with gossipsub. An aggregator skips its release only when it already holds an aggregate that covers its votes (§1.2): under gossipsub all 64 possible aggregates went out in each slot, under improved gossipsub 59 to 64, and under SEACAST 31 to 46.

With `FAST_UPLINK` at 500 Mbps no node at 200/100 counts as fast, so every relay pushes each chunk to at most `R` = 2 peers and the rest is asked for: SEACAST's median pool pushes about a fifth of what it pushes with the pools at 500/500, and sends four to five times as many bytes in answers to asks. A run with `FAST_UPLINK` lowered to 100 Mbps at seed 1024, so that the 799 relays with a 100 Mbps uplink push to `R_FAST` = 6 peers, was not better overall: the block reached the median member sooner in slot 1, the payload slightly later, and the pools' uplinks dropped more.

## 3. Conclusion

SEACAST delivered every kind of the slot's messages to every tier in time, in every slot of every seed. SEACAST's node rules alone let gossipsub keep up at 100/50, where it then delivers everything but 95 % of the votes in slots 3 and 4 at one seed; at 50/25 it still falls behind from the second slot on. Moving only the votes, the aggregates and the payload to SEACAST is enough for every kind to arrive in time at the slow tiers. SEACAST on every kind gives the largest gains: at 50/25 the block reaches 99 % of the nodes in about 0.3 s, against 4 to 6 s with either gossipsub arm; from the second slot on the block arrives 1.4 to 3 times sooner than with SEACAST on three kinds; and a home node receives a third or less of what it receives under gossipsub.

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
- Marco Munizaga, [simnet](https://github.com/marcopolo/simnet), v0.0.7.
- Marco Munizaga, simlibp2p, in go-libp2p v0.48.0 ([`x/simlibp2p`](https://github.com/libp2p/go-libp2p/tree/v0.48.0/x/simlibp2p), added in libp2p/go-libp2p#3262).

## 5. Acknowledgements

Thanks to Anton Nashatyrev, whose simulations of a post-quantum slot gave this report its network and most of its messages, to Marco Munizaga, whose simnet and simlibp2p Wavetank is built on, and to Sukun Tarachandani, whose go-waggle (https://github.com/sukunrt/go-waggle) is the Waggle implementation that SEACAST can run over.
