# Chapter 5. Spreading messages: flooding, gossip, trees, coding

> **In one paragraph.** A new block, vote or transaction appears at one node and must reach thousands of others within
> seconds, through peers that nobody controls. This chapter is the theory of that task, called broadcast. It builds,
> step by step, the triangle that every dissemination design sits on: duplicate bytes, latency and robustness. We go
> from flooding to epidemic gossip, to trees, to a mesh with a lazy repair path, to announce-and-request, and finally
> to erasure and network coding, with a simulator's tables as evidence at each step. Afterwards you can place any
> Ethereum mechanism (gossipsub, the transaction pool, PeerDAS, ethp2p) on the triangle and explain what it gives up.

**You need:** Chapter 1 (the map) and Chapter 4 (overlays and peers). **You will meet again:** Chapters 10 and 11
(announce-and-fetch on the execution layer), 16 (the slot as a time budget), 19 and 20 (gossipsub in full), 21
(subnets), 23 (PeerDAS), 32 and 33 (ethp2p and coded broadcast), 34 (Waggle, a pubsub for objects made of pieces),
35 (SEACAST: push a little, pull the rest), 36 (post-quantum votes on gossipsub) and 37 (all these designs side
by side).

## 5.1 The broadcast problem

At t = 0 s of slot N, Alice's node publishes a block. About 8,000 consensus-layer nodes (8,115 on 17 November 2026) must receive it, check it, and
let their validators vote on it before t = 4 s. Alice's node knows about 100 of those nodes, its peers. It does not
know the others, and it cannot trust any of them.

The simplest idea is that Alice sends the block herself to everybody. Chapter 1 already broke this idea with
arithmetic: a block of 79 KiB sent to 8,115 nodes is about 656 MB, and on a home uplink of 20 Mbit/s (2.5 MB/s) the
upload alone takes about 260 seconds. A slot has 12. Alice also has no list of the 8,000 addresses, and a list would
tell every attacker where the next proposer lives.

So the block must be **relayed**: a node that receives it passes it to some of its own peers, who do the same. Each
transfer from one node to the next is a **hop**. The task "deliver one message from one source to every node of an
overlay, by relaying" is called **broadcast** (also *dissemination*). Chapter 4 explained how a node finds its peers;
this chapter takes the peer graph, the overlay, as given and asks how a message should travel over it.

Any relay rule can be judged by three measures. We will use them for the rest of the book.

- **Latency.** How long until a share of the nodes holds the message: t50 (half of the nodes), t99, and t100 (the
  last node). For consensus, the tail matters as much as the median: a validator that gets the block at t = 4.5 s
  votes for the wrong head.
- **Duplicates.** How many bytes a node receives that it cannot use, because it already holds the message. We
  measure them in copies per node, or as **amplification**: total bytes uploaded by all nodes divided by
  (number of nodes × message size). An amplification of 1 means every node received exactly one copy. An
  amplification of 10 means the network moved ten times the useful data.
- **Robustness.** Whether the message still reaches every honest node when some nodes crash, are slow, or are run by
  Mallory and drop what they receive.

These three goals pull against each other. Extra copies cost bandwidth, but they are also what protects the message
against a relay that fails. Fewer copies save bandwidth, but each saved copy is a path that is no longer there when a
relay goes silent. And waiting before you send (to check whether a peer already has the message) saves copies, but it
costs time. We call this the **duplicates-latency-robustness triangle**.

```mermaid
flowchart TD
    L(["low latency"]):::shown
    F["<b>flooding</b><br/>fast, many copies"]
    M["<b>mesh +<br/>lazy repair</b>"]
    T["<b>trees</b><br/>fast, few copies,<br/>fragile"]
    R(["robust<br/>(many paths)"]):::shown
    D(["few duplicates"]):::shown
    A["<b>announce-and-request</b><br/>one copy, slow"]
    L --- F --- R
    L ~~~ M
    L --- T --- D
    R --- A
    D --- A
    classDef shown stroke-width:4px
```

The three goals are the corners of the triangle (rounded boxes with a thick border): low latency at the top, robust
and few duplicates at the bottom. Each design is joined to the two corners it reaches; the hybrid, mesh + lazy
repair, sits in the middle. Coding moves a design toward the centre for large messages: redundancy becomes useful
pieces instead of duplicate copies.

No design sits at all three corners at once. Each section of this chapter adds one design and places it on the
triangle.

> **Try it.** The experiment `experiments/gossip-sim/` is a discrete-event simulator of one message spreading through
> 10,000 nodes (2,000 in its `--quick` runs). Each node has about 100 random peers. Nodes sit in four regions with
> one-way delays of 10-30 ms inside a region, 40-80 ms between neighbouring regions and 120-200 ms otherwise. Half of
> the nodes are home nodes (20 Mbit/s up, 100 Mbit/s down) and half are data-centre nodes (1 Gbit/s both ways). The
> publisher is a random home node. Each node has one upload link that sends one transmission at a time, so a node that
> must send ten copies sends them one after the other. It compares seven strategies for messages of 1 kB to 2 MB.
> Run `python gossip_sim.py compare --quick --seeds 5` from that folder. **Every number from this simulator in this
> chapter is the output of a model, not a measurement of Ethereum.** The model has no packet loss, no congestion
> control, free control messages, a fixed mesh, no peer scoring, and one message at a time; its README lists every
> simplification.

## 5.2 Flooding: the fastest and the most wasteful

The first design that works is **flooding**: when a node receives a message for the first time, it validates it and
sends it to every peer except the one it came from. A node remembers the identifiers of recent messages in a
**seen-cache**, so it never forwards the same message twice and the flood stops.

```mermaid
flowchart LR
    A(["Alice"]) --> P["all ~100 peers"]
    P -- "each of them" --> Q["all ~100 of<br/>ITS peers"]
    Q --> E["..."]
```

Every link carries the message at least once, often in both directions.

Flooding has two strong properties. First, it is as fast as the overlay allows: the message travels along every path
at once, so the first copy to reach a node came along the shortest path. The gossipsub v1.0 specification, in its
description of libp2p's first pub/sub protocol, floodsub, says so: flooding "minimizes latency; messages are
delivered across minimum latency paths". Second, it is robust. If Mallory controls some of Bob's peers and they drop the message, any single honest
peer of Bob's is enough.

The cost is the duplicates. A node with 100 peers receives the message from every peer that got it before the node
could tell them it already has it. In the limit, every link carries one copy, so each node receives about as many
copies as it has peers and uses one. The same description states the problem: "The outbound degree of the
network is unbounded ... the amplification factor is only bounded by the sum of degrees of all nodes in the overlay".

The simulator shows both sides.

Table 5.1 - Flooding versus the best-case alternative, model output (N = 2,000, about 100 peers, 50 % home nodes,
5 seeds; `compare --quick`)

| Message | flood t100 (s) | flood duplicates per node (copies) | flood amplification | announce-pull amplification |
|---|---|---|---|---|
| 1 kB | 0.236 | 96.20 | 97.20 | 1.00 |
| 100 kB | 0.505 | 95.70 | 96.70 | 1.00 |
| 1 MB | 1.961 | 96.57 | 97.57 | 1.21 |
| 2 MB | 3.479 | 96.66 | 97.66 | 1.25 |

The last column is a strategy that sends almost exactly one copy per node (Section 5.7); it shows what the ideal
costs. Flooding moves about 97 times the useful data, whatever the size.

For a 1 kB attestation, 97 copies are about 97 kB per node: wasteful, but affordable. For a 2 MB message the picture
changes. One 2 MB copy holds a 20 Mbit/s home uplink for 2,000,000 × 8 / 20,000,000 = 0.8 s. A home node that floods
to 99 peers is busy for about 99 × 0.8 ≈ 79 s. The simulator agrees: with only home nodes, flooding a 2 MB message
takes 82.9 s to reach the last node (Table 5.5 below). Flooding is fast only while bandwidth is free.

> **History.** Flooding is not only a textbook case. Bitcoin relays blocks and transactions by flooding over a small
> number of connections per node (8 outbound, up to 125 inbound for public nodes, as the Erlay and gossipsub papers
> describe it in 2019-2020). In the 2020 gossipsub evaluation by Protocol Labs, an emulated Bitcoin-style flood with
> 133 connections produced 1.8 million duplicate messages in one attack scenario (the "cold boot" attack) where
> gossipsub produced 153,000.
> Section 5.11 returns to why Bitcoin can afford this and Ethereum cannot.

Flooding sits at two corners of the triangle: fastest and most robust. The rest of the chapter is a search for ways to
remove most of its copies while keeping as much of its speed and robustness as possible.

## 5.3 Epidemic theory: push, pull and the long tail

The first systematic study of relaying came from replicated databases, not blockchains. In 1987 Demers and colleagues
at Xerox PARC analysed how an update spreads among database copies when each copy talks to random others. They used
the language of epidemics: a node that holds the update is **infected**, one that does not is **susceptible**. Their
results still explain the shape of every Ethereum protocol.

There are three ways for two nodes to exchange an update:

- **Push**: the node that holds the update sends it to a random peer.
- **Pull**: a node asks a random peer "what do you have that I lack?" and fetches it.
- **Push-pull**: both, in one exchange.

Demers et al. call periodic full comparison between random pairs **anti-entropy**, and pushing a new update only while
it still seems new **rumour mongering**.

**How many rounds?** Starting from one infected node, both push and pull infect everybody "in expected time
proportional to the log of the population size". For push, the paper gives log₂(n) + ln(n) + O(1) rounds. For our
reference network of 10,000 nodes that is log₂(10,000) + ln(10,000) ≈ 13.3 + 9.2 = 22.5 rounds when each node pushes
to one random peer per round. Pushing to more peers per round shortens this: if each holder reaches f new nodes per
hop, then after h hops about fʰ nodes hold the message, so h ≈ log(n) / log(f).

> **Example.** In a gossip mesh of degree 8, a node receives the message from one peer and forwards it to the other
> 7. If no two forwards ever hit the same node, the number of new holders per hop would be 8, 56, 392, 2,744 and
> 19,208, so five hops would cover 10,000 nodes. In a real random graph, forwards overlap, and the last nodes are
> reached later. Chapter 1 cited a ProbeLab model of a mesh with 8 links per node and 9,000 nodes that needs seven
> steps; a simulation in the RLNC proposal of 2025 (ethresear.ch post 21370) needed 6 hops for D = 8 and 7 for D = 6
> to reach 99 % of the nodes. Logarithmic growth is why a few hops are enough for any network size Ethereum will see.

**Why the tail differs.** The interesting result is about the end of the epidemic, when almost everybody already has
the update. Let pᵢ be the probability that a node is still susceptible after round i.

- With **pull**, a susceptible node asks one random node. It stays susceptible only if that node is also
  susceptible: pᵢ₊₁ = pᵢ². The paper says this "converges very rapidly to 0 when pᵢ is small".
- With **push**, a susceptible node stays susceptible if none of the infected nodes happen to pick it. The paper
  gives pᵢ₊₁ = pᵢ (1 − 1/n)^(n(1 − pᵢ)), which is about pᵢ × e⁻¹ when pᵢ is small: "much less rapidly".

> **Example.** Suppose 1 % of the nodes still miss the update (p = 0.01). With pull, one round leaves
> 0.01² = 0.0001 (one node in 10,000), and the next round 0.00000001. With push, each round only divides by
> e ≈ 2.72: from 0.01 to 0.0037 to 0.0014, and you need ln(10,000) ≈ 9.2 rounds to go from one node in 100 to one in a
> million. Pull finishes the tail in two rounds.

The reason is simple once seen. When almost everybody has the update, a pusher mostly hits nodes that already have
it: the push is wasted, and it is a duplicate. A puller always asks on behalf of a node that needs the update, and
almost every answer contains it. So Demers et al. conclude that, as a backup for some other distribution mechanism,
"either pull or push-pull is greatly preferable to push".

Rumour mongering shows the same trade-off in a formula. For push, the share of nodes that never hear the rumour (the
residue s) and the traffic m (messages sent per node) obey s = e⁻ᵐ. To leave one node in a million uninformed, every
node must send about m = ln(1,000,000) ≈ 13.8 messages, almost all of them to nodes that already know.

**Fanout and reliability.** A later line of work measured the same trade-off for gossip over random partial views of
the network. The authors of HyParView (2007) report that with the Cyclon membership protocol a node needs a **fanout**
(the number of peers it forwards to) of 5 for reliability "above 99%" and 6 for values "near 99,9%". In a 10,000-node
run, a fanout of 6 sent "potentially 20.000 extra messages" compared to a fanout of 4, and "More than 99% of these
20.000 extra messages are redundant". The last fraction of reliability is bought almost entirely with duplicates.

The lesson every modern design follows: **push for the bulk, pull for the tail.** Push is fast while most nodes still
lack the message. Pull is cheap when most nodes already have it. In Ethereum:

| Mechanism | Epidemic type |
|---|---|
| gossipsub mesh forwarding (Chapter 19) | eager push |
| gossipsub IHAVE/IWANT (Chapter 19) | lazy push of identifiers, then pull |
| `BeaconBlocksByRoot` request (Chapter 22) | pull |
| `NewPooledTransactionHashes` then `GetPooledTransactions` (Chapter 11) | announce, then pull |

Two proposals of 2026 for large objects make the same split for each piece. The Waggle version of EIP-8411 pushes each
payload chunk to 2 peers and lets the others request it (Chapter 34, Section 34.4.4). SEACAST pushes each chunk to a
few peers, announces it to the rest and lets a node ask one peer at a time (Chapter 35, Section 35.5).

> **Common mistake.** "Gossip is random, so it is unreliable." Randomness is what makes gossip reliable: there is no
> single path to cut. What gossip cannot give is a hard guarantee for one message within a fixed time; it gives a
> probability that falls exponentially with fanout and rounds. Protocols that need certainty (a block that must be
> present to follow the chain) add a pull path for the remaining tail.

## 5.4 Trees: one copy per node, and one weak point per branch

If duplicates are the problem, the obvious repair is to remove every redundant link. Keep only a **spanning tree**:
a set of links that connects all nodes without any cycle. Alice is the root. Each node receives the message once,
from its parent, and forwards it to its children.

```mermaid
flowchart TD
    A(["Alice (root)"])
    A --> C1["C1"]
    A --> CM["..."]
    A --> C10["C10"]
    C1 --> G1["10 children"]
    CM --> GM["10 children<br/>each"]
    C10 --> G10["10 children"]
    G1 --> X1["..."]
    GM --> XM["..."]
    G10 --> X10["..."]
```

Alice has 10 children, C1 to C10, and each of them has 10 children in turn, down to depth 4. With depth 4 and
fanout 10, the tree holds 1 + 10 + 100 + 1,000 + 10,000 nodes.

A tree is optimal on two measures. Amplification is exactly 1: every node receives one copy. And latency is the depth
of the tree times the time per hop. With fanout 10, four levels below the root reach 10,000 nodes.

The tree fails on the third measure. **Every inner node is a single point of failure for everything below it.** In the
tree above, one silent child of Alice cuts off 1,111 nodes, about a ninth of the network. And Mallory does not need to
be at the top.

> **Example.** Let 20 % of the nodes be silent: they receive but forward nothing. A leaf at depth 4 receives the
> message only if its three ancestors at depths 1, 2 and 3 all forward it. If silent nodes are placed at random, the
> chance is 0.8 × 0.8 × 0.8 = 0.512. About half of the leaves, and so about half of the network, miss the message. In
> the same situation the simulator's mesh still reached 100 % of honest nodes (Table 5.3 below).

The Plumtree paper (2007) states the trade-off in its first sentences: "Tree-based approaches have a small message
complexity in steady-state but are very fragile in the presence of faults. Gossip, or epidemic, protocols have a
higher message complexity but also offer much higher resilience."

There is a second problem: **someone must build the tree**, and every node must agree on it. That requires a known
list of members. In a permissionless network the list is unknown, it changes all the time, and an attacker can join
many times with cheap identities (the Sybil attack of Chapter 4) to place nodes high in the tree.

**How Solana makes a tree work.** Solana's block broadcast, **Turbine**, is a tree, and it shows what it takes to
make a tree robust. The leader cuts each slot's data into **shreds** of at most 1,232 bytes (one UDP packet payload).
Shreds are grouped in sets of 32 data and 32 coding shreds, a Reed-Solomon code (Section 5.10) in which any 32 of the
64 are enough. Each set is authenticated by a Merkle root that the leader signs. For every shred, all validators are
put in a new order by a shuffle that is weighted by stake and seeded from the leader, slot and shred index. The leader
sends the shred to the first node of that order. That node sends it to a first layer of up to 200 nodes
(`DATA_PLANE_FANOUT = 200`), each of which sends it to up to 200 more, with at most 4 hops
(`MAX_NUM_TURBINE_HOPS = 4`; values from the agave source code, fetched 2026-11-18).

Turbine repairs both weaknesses of the tree. Against a bad inner node, it uses a different tree for each shred, so a
silent node loses a few shreds of every block instead of whole branches, and the code means that a node needs only half
of the shreds. Anza's documentation gives the effect of the code: at 15 % packet loss, a 16:16 scheme delivers the
block with probability about 0.42 and a 32:32 scheme about 0.99. Against the membership problem, it uses the stake
table: the shuffle is "biased towards higher staked nodes, allowing heavier votes to come back to the leader first".

That repair is exactly what Ethereum's constraints forbid. A stake-weighted tree needs every node to know which
network address belongs to which stake. Ethereum keeps that link hidden on purpose: a validator whose address is known
can be attacked with denial of service in the slot where it proposes, and even today's attestation subnets leak
enough to locate more than 15 % of validators with four listening nodes in three days (Heimbach et al., 2024; Chapter
24). Most Ethereum nodes are not validators at all, and the network gives no node a better position because of its
stake. Section 5.11 makes this comparison in full.

> **Status.** Turbine: Solana mainnet (constants as of 2026-11-18). Solana's newer design, Alpenglow, replaces the
> multi-layer tree with "a single layer of relay nodes" called Rotor; reports of its mainnet activation conflict
> (research notes, November 2026). Pure trees: not used for broadcast anywhere in Ethereum.

## 5.5 The hybrid: a mesh plus a lazy repair path

Flooding is robust but wasteful; a tree is economical but fragile. The hybrid designs take a little of each: push the
full message along a few links, and use the other links to send only short notices that let a node repair a gap.

### 5.5.1 Plumtree: an eager tree inside a lazy overlay

**Plumtree** ("epidemic broadcast trees", Leitão, Pereira and Rodrigues, 2007) runs on a gossip overlay in which each
node has a few neighbours. Each node splits its links into two kinds:

- **eager** links, on which it pushes the full message at once. Together they form a tree.
- **lazy** links, on which it sends only the message identifier, a little later.

If a node receives a full message it already has, it tells the sender to move that link to the lazy set (a PRUNE). If
a node hears an identifier on a lazy link but the full message does not arrive within a timeout, it asks for it and
moves that link to the eager set (a GRAFT). The traffic itself builds and repairs the tree. The paper measures
redundancy (Relative Message Redundancy, RMR) and hop count (Last Delivery Hop, LDH) and claims recovery "from
failures as large as 80% of total nodes".

In 2018 a libp2p draft called **episub** proposed Plumtree for libp2p, with HyParView for membership, "optimized for
single source multicast and scenarios with a few fixed sources broadcasting to a large number of clients". It was
never deployed in Ethereum. But gossipsub kept its control-message names: GRAFT, PRUNE, IHAVE, IWANT. Plumtree's split
into eager and lazy links returns in SEACAST, which cites it for its rule "announce instead of push" (Chapter 35,
Sections 35.5.1 and 35.9.4).

### 5.5.2 Gossipsub: a random mesh of bounded degree

Ethereum's consensus layer uses **gossipsub**, the libp2p protocol that Chapter 19 explains message by message. Here
we need only its shape. Gossipsub does not build a tree. For each topic, every node keeps a **mesh**: a small set of
peers, chosen at random, with which it exchanges full messages. The mesh has a target degree D with lower and upper
bounds; Ethereum sets D = 8, `D_low` = 6 and `D_high` = 12 (phase0 `p2p-interface.md`). The rest of the node's peers
are reached by the lazy path.

```mermaid
sequenceDiagram
    participant M as mesh (D = 8)<br/>M1 M2 ... M8
    participant B as Bob
    participant P as everyone else<br/>P9 ... P100
    B->>M: full message,<br/>pushed at once
    loop every heartbeat (0.7 s)
        B->>P: IHAVE [ids], to D_lazy = 6 of them
    end
    P-->>B: IWANT [id], from a peer that<br/>lacks the message
    B->>P: the full message
```

Bob has about 100 peers: the 8 mesh peers on the left and everyone else on the right. He pushes the full message to
his mesh peers at once. His other peers only hear the identifiers in IHAVE, and a peer that lacks the message pulls
it with IWANT.

The mesh path is eager push: fast for the bulk. The IHAVE/IWANT path is a lazy announcement followed by a pull: cheap
for the tail. This is the Demers lesson turned into a protocol. Unlike Plumtree, the mesh keeps several eager paths into
every node, so one silent mesh peer delays nothing. The price is duplicates: a node receives a full copy from each mesh
peer that forwards before it learns that the node already has it. That is at most one fewer than its actual mesh degree,
which lies between `D_low` and `D_high`; Chapter 19 (Table 19.3) compares the modelled and measured numbers. A draft of
December 2026, Gossipsub-PushPull, moves the border between the two paths: a node pushes to only two mesh peers and
announces to the rest at once (Chapter 20, Section 20.7.7).

The simulator lets us measure the step from flooding to the mesh.

Table 5.2 - Flooding, gossipsub mesh and announce-and-pull, model output (N = 2,000, 5 seeds; `compare --quick`)

| Message | Strategy | t50 (s) | t99 (s) | t100 (s) | duplicates per node | amplification |
|---|---|---|---|---|---|---|
| 1 kB | flood | 0.080 | 0.206 | 0.236 | 96.20 | 97.20 |
| 1 kB | mesh | 0.126 | 0.269 | 0.310 | 7.66 | 8.66 |
| 1 kB | announce-pull | 0.328 | 0.706 | 0.839 | 0.00 | 1.00 |
| 100 kB | flood | 0.301 | 0.457 | 0.505 | 95.70 | 96.70 |
| 100 kB | mesh | 0.455 | 0.641 | 0.761 | 7.84 | 8.84 |
| 100 kB | announce-pull | 0.642 | 1.010 | 1.150 | 0.00 | 1.00 |

For small messages the mesh gives up about 70 ms at the last node (0.31 s against 0.24 s at 1 kB) and saves 91 % of
the bytes (amplification 8.7 against 97). The amplification is close to the mean mesh degree. In this model peers
accept grafts up to `D_high` = 12, so the mean degree is about 10, and a node does not send back to the peer it
received from.

**Robustness.** The next run silences 20 % of the nodes: they receive everything and send nothing, not even control
messages.

Table 5.3 - 20 % silent nodes, model output (N = 2,000, 3 seeds; `faulty --quick`). Without faults (README Table 1,
5 seeds) the 2 MB mesh has t100 5.451 s and 8.63 duplicates per node.

| Message | Strategy | t50 (s) | t100 (s) | reach (% of honest) | duplicates per node |
|---|---|---|---|---|---|
| 100 kB | flood | 0.306 | 0.518 | 100.0 | 76.27 |
| 100 kB | mesh | 0.471 | 0.830 | 100.0 | 5.91 |
| 2 MB | flood | 2.610 | 3.719 | 100.0 | 77.12 |
| 2 MB | mesh | 2.450 | 7.089 | 100.0 | 6.65 |
| 2 MB | mesh + IDONTWANT | 2.442 | 4.697 | 100.0 | 2.33 |

Every honest node still receives the message. With 8-12 mesh peers out of about 100, no honest node lost all its
paths. The cost is in the tail: the 2 MB mesh needs 7.09 s instead of 5.45 s for the last node. The README explains
why: an honest node whose mesh peers are mostly silent waits for the lazy path, which runs on 0.7 s heartbeats and adds
a pull round trip. Compare the tree of Section 5.4, where the same 20 % cut off about half of the network.

**Choosing D.** The mesh degree is the knob that moves gossipsub along the triangle. The 2020 evaluation of gossipsub
v1.1 by Vyzovitis et al. measured it on a testbed of 1,000 honest nodes: D = 4, 8, 16 and 32 gave a p99 latency of
175, 139, 117 and 113 ms and 100k, 227k, 480k and 995k duplicates. Going from 8 to 16 roughly doubles the duplicates
and gains 22 ms at p99; going on to 32 doubles them again and gains only 4 ms. The simulator shows the same, and adds
the effect of message size.

Table 5.4 - Mesh degree, model output (mesh only, N = 2,000, 3 seeds; `sweep-d --quick`; `D_low` = D − 2,
`D_high` = 1.5 D)

| Message | D | t50 (s) | t99 (s) | t100 (s) | amplification |
|---|---|---|---|---|---|
| 100 kB | 4 | 0.570 | 0.797 | 0.886 | 4.36 |
| 100 kB | 8 | 0.438 | 0.622 | 0.751 | 8.85 |
| 100 kB | 12 | 0.414 | 0.581 | 0.640 | 13.51 |
| 2 MB | 4 | 1.854 | 3.208 | 5.139 | 4.97 |
| 2 MB | 8 | 2.239 | 2.578 | 5.581 | 9.65 |
| 2 MB | 12 | 2.688 | 3.016 | 3.655 | 14.49 |

For 100 kB, a larger D is faster at every percentile: each hop reaches more nodes and a 100 kB copy is cheap. For
2 MB the median moves the other way, 1.85 s at D = 4 and 2.69 s at D = 12, because every extra mesh peer adds 0.8 s to
a home node's upload queue. A small D, in turn, leaves the tail to the slow lazy path (t99 3.2 s at D = 4). One
topic-wide D cannot be right for both sizes; D = 8 is a compromise. Chapter 19 gives Ethereum's reasons for 8 in full.

### 5.5.3 IDONTWANT: telling the mesh to stop

The duplicates of a mesh come from a race: Bob's mesh peers send him a message that they received at about the same
time as he did. Gossipsub v1.2 adds one control message to shorten the race. When a node receives the first copy of a
message, it "immediately broadcasts" `IDONTWANT` with the message identifier to all its mesh peers, possibly before it
has validated the message. A peer that has received `IDONTWANT` must not send that message to that node. The
specification recommends it for large messages only. The simulator applies it above 1,000 bytes and lets a peer drop
a send that is still waiting in its queue.

The effect in the simulator (README Table 1, N = 2,000, 5 seeds): at 1 kB nothing changes, because the message is not
above the threshold. At 100 kB duplicates fall from 7.84 to 4.21 copies per node. At 2 MB they fall from 8.63 to 3.29
(−62 %), and the last node is reached after 3.20 s instead of 5.45 s, because the useful copies no longer wait behind
useless ones in the upload queue. The median does not move: the first copy a node receives is never the one that
`IDONTWANT` cancels. `IDONTWANT` cannot stop a transfer that has already started, so about three copies of waste
remain.

> **Status (December 2026).** Gossipsub v1.1 is mandatory on the consensus layer since beacon chain genesis
> (2020-12-01, protocol ID `/meshsub/1.1.0`). Gossipsub v1.2 (`/meshsub/1.2.0`, `IDONTWANT`) is implemented by all
> five consensus-layer libp2p stacks and negotiated between peers that support it, but the consensus specification
> does not mandate it. Chapter 20 covers v1.2, partial messages and the later extensions.

## 5.6 Message size: when bandwidth, not distance, sets the time

So far a hop cost about one link delay. That is true for a 1 kB attestation. For a large message, a relay must first
receive the whole message, validate it, and then upload it to each of its mesh peers, one after the other. The time
until the last of those peers has its copy is roughly

```text
  link delay + validation + copies × (message size / upload bandwidth)
```

The last term is the reason why duplicates are not only a bandwidth problem. On a home uplink, each useless copy
delays every useful copy queued behind it. This way of relaying, where a node must hold the whole message before it
sends any of it, is called **store-and-forward**.

> **Example.** Bob's home node holds a 2 MB message and has 10 mesh peers. One copy takes 0.8 s to upload at
> 20 Mbit/s, so the tenth peer starts receiving 7.2 s after the first and has its copy after 8 s. If most of those
> peers already had the message from someone else, most of those 8 s went into duplicates. The Frankfurt data-centre
> node uploads the same copy in 2,000,000 × 8 / 1,000,000,000 = 0.016 s, so ten copies cost it 0.16 s.

The simulator's central experiment varies only the share of home nodes.

Table 5.5 - 2 MB message, share of home nodes, model output (N = 2,000, 3 seeds; `sweep-home --quick`; flood row
from the all-home `compare --home-share 1.0` run)

| Home nodes | Strategy | t50 (s) | t99 (s) | t100 (s) | amplification |
|---|---|---|---|---|---|
| 0 % | mesh | 0.505 | 0.722 | 0.782 | 9.17 |
| 0 % | mesh + IDONTWANT | 0.499 | 0.698 | 0.752 | 5.54 |
| 50 % | mesh | 2.239 | 2.578 | 5.581 | 9.65 |
| 50 % | mesh + IDONTWANT | 2.233 | 2.558 | 3.178 | 4.27 |
| 80 % | mesh | 3.398 | 8.023 | 9.876 | 10.04 |
| 80 % | mesh + IDONTWANT | 3.382 | 4.943 | 5.345 | 3.29 |
| 100 % | flood | 39.479 | 78.445 | 82.914 | 97.75 |
| 100 % | mesh | 10.131 | 15.397 | 16.987 | 11.15 |
| 100 % | mesh + IDONTWANT | 9.410 | 11.836 | 12.374 | 4.88 |

With only data-centre nodes, duplicates cost almost no time, and the plain mesh reaches everybody in 0.78 s. With only
home nodes, the same mesh needs 17.0 s, and even `IDONTWANT` needs 12.4 s. The overlay and the protocol did not change;
only the upload bandwidth did. **For large messages, the duplicate corner of the triangle is also the latency corner.**
Section 5.10 shows the strategies that break out of it.

How does this relate to the real network? Ethereum blocks today are mostly far below 2 MB. ethPandaOps measured gossip
dispersion on mainnet (2026-04-25 to 2026-05-02, 50,318 blocks): the median time from a block's first sighting to its
arrival at a node was 104 ms for 9 KB blocks and 348 ms for blocks of about 238 KB, with p99 values of 427 ms and
1,248 ms. They fitted the median as about 132 + 0.93 × (size in KB) ms, so the size term is already visible at a few
hundred kilobytes. Blob data, larger blocks and post-quantum signatures (Section 5.12) all push messages to the right
of this line.

> **Common mistake.** "Faster gossip means earlier votes." On mainnet on 2026-02-05, blocks arrived at nodes with a
> median of 1.9 s after the slot start (ethPandaOps), but gossip itself took only a few hundred milliseconds of that;
> the rest was release timing by builders, relays and proposers. A 2023 study estimated the marginal value of delaying
> a proposal at 0.0065 ETH per second. Every millisecond that gossip saves is a millisecond that a rational proposer
> can spend waiting for a better bid, unless the deadlines move too. Chapter 16 treats the slot as this time budget.

## 5.7 Announce and request: one copy, three delays per hop

The mesh still sends copies that nobody needs. A node can avoid every duplicate if it first asks. In
**announce-and-request** (also *announce-and-pull*), a node that holds a new message sends its peers only the
identifier, usually a 32-byte hash. A peer that lacks the message requests it from one announcer, and only then does
the body travel.

```mermaid
sequenceDiagram
    participant C as Carol
    participant B as Bob
    C->>B: ANNOUNCE hash (32 B)
    Note right of B: 1 link delay
    B->>C: REQUEST hash
    Note right of B: 1 link delay
    C-->>B: BODY full message
    Note right of B: 1 link delay + transfer
```

Each arrow costs one link delay; the body also costs the time to transfer it.

Bob receives exactly one body, unless the announcer he chose fails to deliver. But each hop now costs three link
delays instead of one. With a link delay of 50 ms, a push hop costs 50 ms plus the transfer and an announce hop costs
150 ms plus the transfer.

The simulator puts announce-and-pull exactly where the arithmetic predicts (Table 5.2). At 1 kB its amplification is
1.00, the ideal, and it is the slowest strategy: 0.84 s to the last node, 2.7 times the mesh's 0.31 s. For large
messages on slow links the picture changes, because now the transfer dominates and announce-and-pull never wastes an
upload. With only home nodes, a 2 MB message reached everybody in 12.5 s by announce-and-pull against 17.0 s for the
plain mesh (README Table 4). Pull also has its own failure mode. A node that announces and then does not deliver, or
delivers slowly, makes the requester wait for a timeout before it asks the next announcer. In the simulator a longer
timeout (3 s instead of 1 s) lowered the all-home amplification from 2.38 to 1.38 but delayed the last node from 12.5 s
to 12.9 s. The timeout is one more knob on the same triangle.

**The execution layer's rule: push to a few, announce to the rest.** The `eth` protocol (Chapter 10) mixes the two
ideas. Its specification says that full transactions are "typically sent to a small, random fraction of connected
peers. All other peers receive a notification of the transaction hash and can request the complete transaction object
if it is unknown to them". The announcements are `NewPooledTransactionHashes` messages and the requests are
`GetPooledTransactions`; the announce-and-fetch design arrived with eth/65 (EIP-2464, January 2020). Before the Merge,
blocks used the same pattern: a node sent a new block "to a small fraction of connected peers (usually the square root
of the total number of peers)" and announced its hash to all other peers. With 100 peers, the square root is 10 full
copies. The simulator's `sqrt-push` strategy models this rule: about 11 copies per node, with times within seed noise
of the mesh. Chapter 11 explains how today's clients schedule announcements and fetches, and how blobs change the rule.

The square-root rule had a weakness that showed under attack. In the 2020 gossipsub evaluation, with Sybils holding
20 times as many connections as honest nodes, the "ETH1.0 sqrt(N)" scheme needed more than 11 s for full propagation
(p99 8 s) during a network-wide eclipse attempt, while gossipsub v1.1, with its peer scoring, kept p99 at 141 ms.

**Bitcoin's compact blocks.** Bitcoin applies announce-and-request to blocks in a clever way. A new block mostly
contains transactions that the receiver already holds in its own pool. So, with BIP152 (2016), a node sends a
`cmpctblock`: the header plus a 6-byte short identifier for each transaction. The receiver rebuilds the block from its
pool and asks with `getblocktxn` only for the transactions it lacks. In high-bandwidth mode, which a node may ask of at
most three peers, the compact block is pushed without an announcement and takes half a round trip if the pool holds
every transaction, or 1.5 round trips with one `getblocktxn` exchange. BIP152's stated goal was to remove bandwidth
spikes that "can make consumer-grade internet connections temporarily unusable"; lower latency came as a side effect.

> **Design decision: push full objects on the consensus layer, not hashes**
>
> - **The question.** When the beacon chain network was designed (2018-2020), should blocks and attestations be
>   pushed in full through the mesh, or announced by hash and pulled, as the execution layer did for transactions?
> - **The options.** (a) Push full objects to mesh peers (gossipsub). (b) Announce hashes, pull bodies. (c) Push
>   full objects to a few peers and announce to the rest, as the `eth` protocol's square-root rule. (d) Compact
>   blocks that reference the receiver's transaction pool, as BIP152.
> - **The choice and the reason.** Option (a). The consensus specification's rationale says: "Entire objects should
>   be sent to get the greatest propagation speeds. If only hashes are sent, then block and attestation propagation is
>   dependent on recursive requests from each peer. In a hash-only scenario, peers could receive hashes without knowing
>   who to download the actual contents from." Consensus messages have deadlines measured in seconds, and most of
>   them (attestations) are small, where announce-and-pull is slowest.
> - **If we had chosen differently.** With (b), every hop would cost three link delays: in the simulator, 2.7 times
>   the mesh's time at 1 kB, for a saving of about 7.7 kB per node per attestation. With (c), the 2020 evaluation
>   measured the weakness under Sybil attack (p99 8 s against 141 ms). Option (d) would save most of the bytes of
>   each block, but it works only when the receiver's pool already holds the transactions. The research notes argue
>   (as their own reasoning, not a sourced measurement) that this holds less often in Ethereum: 95 % of blocks in an
>   ethPandaOps window of 2026 came through MEV-Boost and can carry private transactions that no public pool has seen.
>   The honest case for the alternatives: for large objects on slow links, (b) wastes far less upload, and in the
>   all-home simulation it beat the plain mesh for 2 MB (12.5 s against 17.0 s to the last node). That is why blobs
>   never travel in full on the execution layer (Chapter 11) and why large consensus objects get `IDONTWANT`,
>   partial messages and coding.
> - **Status.** Mainnet since beacon chain genesis (2020-12-01). The execution layer's announce-and-fetch for
>   transactions: mainnet since eth/65 (2020).

## 5.8 Publish/subscribe and topics

Not every node needs every message. A node that runs no validator in a given committee does not need that committee's
individual votes. Broadcasting everything to everybody wastes the same bandwidth that the mesh tried to save.

**Publish/subscribe** (pub/sub) is the usual answer. Messages are published to a named **topic**, and a node receives
only the topics to which it **subscribes**. In gossipsub, each topic has its own mesh: the peers of Bob that subscribe
to topic T form Bob's mesh for T, and messages on T travel only through those meshes. A node that must publish on a
topic to which it does not subscribe sends to a few subscribers that it knows, called its **fanout** peers for that
topic. The consensus specification explains why the network uses pub/sub at all: the alternative "is to maintain a
fully connected mesh (all peers connected to each other 1:1), which scales poorly (O(n^2))".

Topics give designers a way to split load. Ethereum uses one topic per message type (blocks, aggregates, and so on) and
splits the largest streams into **subnets**: 64 parallel topics for attestations, 128 for data columns. Each node
carries only a few subnets. Chapter 19 lists the topics, Chapter 21 explains the attestation subnets and Chapter 23 the
column subnets. For this chapter one consequence matters: a topic with few subscribers is a small overlay, and small
overlays are easier for Mallory to surround (Chapter 20).

## 5.9 Set reconciliation: when even the announcements cost too much

Announce-and-request removes duplicate bodies but keeps duplicate announcements. In the `eth` and Bitcoin rules, a
hash is announced in at least one direction on every link. For a node with 100 peers, each new transaction costs at
least 100 × 32 = 3,200 bytes of announcements sent or received, often more than the transaction itself. Bitcoin's
Erlay paper (2019) measured that "Half of the total bandwidth needed to operate a Bitcoin node is currently used to just
announce transactions".

**Set reconciliation** attacks this. Two peers each hold a set of recent transaction identifiers, A and B. They want
to learn the difference between the sets with traffic proportional to the size of the difference, not to the size of
the sets. The trick is a **sketch**: a short summary of a set, from which, after combining two sketches, the
differing elements can be decoded.

- An **Invertible Bloom Lookup Table (IBLT)** stores in each cell a count, a sum of keys and a sum of hashes.
  Subtracting two tables cancels the common elements, and the remaining ones can be "peeled" out. Decoding can fail,
  and the sender must estimate the size of the difference in advance.
- **PinSketch**, implemented in the **minisketch** library, uses an error-correcting code (BCH). Its README states: "A
  sketch of b-bit elements with capacity c can be stored in bc bits", and decoding always succeeds when the difference
  is at most c. With 32-bit short identifiers and an expected difference of 20 transactions, the sketch is
  32 × 20 = 640 bits, which is 80 bytes, whatever the size of the two pools. The README also states that an IBLT
  "takes tens of times the bandwidth" of a minisketch sketch at comparable failure probability.
- A **rateless IBLT** (Yang, Gilad and Alizadeh, 2024) streams cells until decoding succeeds, so no estimate is needed.
  Its authors report 4.4 times lower communication for Ethereum state synchronisation than the production system
  (from the paper's abstract).

**Erlay** (BIP330) combines this with low-fanout flooding: a node floods new transactions only to a few outbound
peers and reconciles its set with each other peer at intervals. The paper reports 40 % less total bandwidth and 84 %
less announcement bandwidth at the connectivity of 2019, and bandwidth that stays almost constant when connectivity
grows. The cost is latency: in simulation, the time to reach all nodes grew from 3.15 s to 5.75 s.

> **Design decision: flood hash announcements instead of reconciling sets (execution layer)**
>
> - **The question.** How should execution-layer nodes tell each other which transactions they have?
> - **The options.** (a) Announce every hash to every peer that may lack it (`NewPooledTransactionHashes`). (b)
>   Erlay-style low-fanout flooding plus periodic reconciliation with minisketch. (c) Rateless IBLT.
> - **The choice and the reason.** Option (a), since eth/65. It is simple to specify and implement in every client,
>   and it is fast: a hash moves one hop per link delay. No Ethereum specification or EIP proposes reconciliation for
>   the transaction pool as of December 2026.
> - **If we had chosen differently.** Bitcoin's numbers show the size of the prize and the price: about 40 % of total
>   node bandwidth saved for about 2.6 s of extra latency (3.15 s to 5.75 s in simulation). In a 12-second slot with
>   builders competing for fresh transactions, 2.6 s is a large share of the budget. Reconciliation is more attractive
>   where latency matters less: blob and column availability exchange, and state synchronisation (the rateless IBLT
>   result). The honest case for (b): it would let nodes keep many more peers, which makes partition and eclipse
>   attacks harder; BIP330 gives exactly that reason.
> - **Status.** (a) Mainnet since eth/65 (2020). Erlay (BIP330) is a Draft in Bitcoin; set reconciliation in Ethereum
>   is research only.

## 5.10 Coding: turning duplicates into useful pieces

Every design so far moves the message as one indivisible object. That has a hard consequence: a node can use the
message only once, so any redundancy that protects it against silent relays arrives as duplicates. And on a slow
uplink, each relay must hold the whole message before it forwards anything (Section 5.6). Coding attacks both problems
at once.

### 5.10.1 Cutting the message into pieces, and the coupon collector

First idea: cut the message into k pieces, called **chunks**, and let different peers send different chunks in
parallel. A relay can forward chunk 1 while it is still receiving chunk 2, so the store-and-forward delay shrinks from
the whole message to one chunk. This is **pipelining**.

> **Example.** A 2 MB message cut into k = 16 chunks gives 125 kB per chunk. On Bob's 20 Mbit/s uplink one chunk takes
> 125,000 × 8 / 20,000,000 = 0.05 s, so Bob starts forwarding after 50 ms instead of 0.8 s.

But plain chunks bring a new duplicate problem. If peers do not coordinate, each arriving chunk is a random one, and
Bob needs all k distinct chunks. This is the **coupon-collector problem**: the last few missing chunks take a long time
to arrive by chance. The expected number of random chunks is k × H_k, where H_k = 1 + 1/2 + ... + 1/k. For k = 16 that
is 16 × 3.38 ≈ 54 chunks for 16 useful ones.

Table 5.6 - Pieces a receiver must collect when pieces arrive at random (exact means, and simulated p95 from 2,000
trials; `experiments/erasure-coding/coupon.py`)

| k | plain chunks, mean | Reed-Solomon n = 2k, mean | Reed-Solomon n = 4k, mean | RLNC over GF(2⁸), mean | RLNC over GF(2), mean |
|---|---|---|---|---|---|
| 16 | 54.1 | 21.7 | 18.2 | 16.0 | 17.6 |
| 128 | 695.4 | 176.9 | 147.1 | 128.0 | 129.6 |
| 128, p95 (simulated) | 977 | 192 | 156 | 128 | 133 |

With plain chunks, collecting 128 chunks costs on average 695 random pieces, 5.4 times the useful data, and the
overhead grows like ln k. The other columns are what coding buys. The experiment's model is pessimistic for plain
chunks: real gossip can de-duplicate with announcements, at the price of control messages and round trips. Its README
warns that none of its results is a measurement of the Ethereum network.

### 5.10.2 Erasure codes: any k of n

An **erasure code** turns k data pieces into n > k coded pieces such that the data can be rebuilt from a subset of
them. Lost pieces are "erased"; the code does not correct pieces that are wrong. The **rate** is k/n. **Reed-Solomon**
codes are the classic family, and they are **maximum distance separable (MDS)**: any k of the n pieces are enough.

The construction fits in a few lines. Read the k data symbols as the values p(0), ..., p(k−1) of the unique polynomial
p of degree less than k through them, and evaluate p at n points. Because the first k values are the data itself, the
code is **systematic**. Any k values determine p by interpolation, and so the data.

> **Example.** The experiment's hand example works modulo 17 with k = 3 and n = 6. The data [5, 11, 2] gives
> p(x) = 5 + 5x + x² (mod 17), and the code word is [5, 11, 2, 12, 7, 4]. Erase the symbols at x = 0, 2 and 4. The
> three survivors at x = 1, 3, 5 give back p(0) = 5 and p(2) = 2 by Lagrange interpolation. With only two survivors,
> all 17 values of the missing data symbol fit some polynomial: below k pieces you learn nothing, at k you learn
> everything.

Table 5.6 shows what "any k of n" does for random arrivals: with a rate-1/2 code (n = 2k), the receiver needs about
1.38 × k random pieces (177 for k = 128) instead of 5.4 × k, because now most arriving pieces are new until k distinct
ones are in. Ethereum already uses exactly this code, for a different purpose. In PeerDAS (Chapter 23) each blob of
4,096 field elements is extended to 8,192 and cut into 128 cells, and any 64 cells rebuild the blob. There the goal is
availability: a node can check, by sampling a few columns, that enough of the data was published for anyone to rebuild
it.

### 5.10.3 Network coding: relays that make new pieces

A Reed-Solomon relay that holds r < k pieces can only repeat those pieces. **Random linear network coding (RLNC)**
removes this limit. A coded chunk is a random linear combination of the k original chunks, sent together with its
**coefficient vector** (the k multipliers used). A receiver that holds k chunks with linearly independent vectors
solves a linear system and gets the data. The key property: a relay can **recode**, sending a fresh random combination
of the chunks it holds, without decoding first. A chunk is **innovative** for a receiver if it raises the rank of what
the receiver holds, that is, if it is not a combination of chunks the receiver already has.

The experiment tests what recoding is worth. A source with k = 16 chunks gives 6 pieces to each of 3 relays and goes
offline; a receiver then pulls from random relays.

Table 5.7 - Relays that cannot decode, k = 16, each holding 6 pieces (1,000 trials; `rlnc.py`)

| Relays | Scheme | P(decode) | mean pulls |
|---|---|---|---|
| 3 | Reed-Solomon n = 2k, relay forwards a stored symbol | 0.295 | 53.3 |
| 3 | RLNC, relay forwards a stored chunk | 1.000 | 35.9 |
| 3 | RLNC, relay recodes a fresh mix | 1.000 | 18.9 |
| 4 | Reed-Solomon n = 2k, relay forwards a stored symbol | 0.963 | 43.8 |
| 4 | RLNC, relay recodes a fresh mix | 1.000 | 16.7 |

Three relays hold 18 pieces, more than 16. With Reed-Solomon the receiver can still decode only 29.5 % of the time,
because the relays' random symbol sets overlap and cover only about 14.8 distinct symbols. With RLNC the 18 vectors
span the whole space, and with recoding almost every pull is useful.

The size of the field matters for the "almost". Over GF(2⁸), k random combinations were decodable 99.6 % of the time
(exact value 0.9961); over GF(2), where arithmetic is plain XOR, only about 29 %, and receivers needed 1.6 extra
chunks on average.

### 5.10.4 Back to the network

The gossip simulator includes two coded strategies modelled on ethp2p's specifications: `rs-chunks` (k = 16 data plus
16 parity chunks, sent over the mesh, with a forward limit, bitmaps of held chunks, and a `COMPLETE` signal once a node
holds k distinct chunks) and `rlnc` (one generation of k = 16, every relay recodes, rank updates to mesh peers). Each
node keeps one chunk in flight per peer. The model performs no real encoding and no chunk authentication.

A bitmap of held pieces is an old idea from BitTorrent, whose peers send a bitfield of the pieces they hold. Two
designs of 2026 build on it. Waggle makes a description of what a peer holds the basic unit of a pubsub protocol
(Chapter 34, Section 34.2.2). SEACAST keeps one bitmap per payload and per peer, and uses it to drop queued pushes and
to send the rarest chunk first (Chapter 35, Section 35.7).

Table 5.8 - Coded strategies against the mesh, model output (N = 2,000; 50 % home nodes from `compare --quick`,
5 seeds; 100 % home from `compare --home-share 1.0`, 3 seeds)

| Message | Home | Strategy | t50 (s) | t99 (s) | t100 (s) | duplicates per node | amplification |
|---|---|---|---|---|---|---|---|
| 1 kB | 50 % | mesh | 0.126 | 0.269 | 0.310 | 7.66 | 8.66 |
| 1 kB | 50 % | rs-chunks | 0.461 | 0.782 | 0.896 | 1.54 | 2.55 |
| 1 kB | 50 % | rlnc | 0.350 | 0.601 | 0.703 | 1.00 | 2.00 |
| 2 MB | 50 % | mesh + IDONTWANT | 2.187 | 2.505 | 3.197 | 3.29 | 4.29 |
| 2 MB | 50 % | rs-chunks | 1.612 | 1.905 | 2.054 | 1.90 | 2.90 |
| 2 MB | 50 % | rlnc | 1.432 | 1.636 | 1.725 | 1.71 | 2.71 |
| 2 MB | 100 % | mesh + IDONTWANT | 9.410 | 11.836 | 12.374 | 3.88 | 4.88 |
| 2 MB | 100 % | rs-chunks | 2.719 | 3.018 | 3.108 | 1.41 | 2.41 |
| 2 MB | 100 % | rlnc | 1.981 | 2.245 | 2.332 | 0.49 | 1.49 |

Four lessons come out of this table and the sweeps in the README.

- **Coding loses for small messages.** At 1 kB the coded strategies take 0.70-0.90 s against 0.31 s for the mesh.
  Sixteen tiny chunks, one in flight per peer, turn the transfer into a series of link delays. There is nothing to
  pipeline in 1 kB.
- **Coding wins for large messages on slow links.** With only home nodes, RLNC reaches every node with a 2 MB
  message in 2.3 s and Reed-Solomon chunks in 3.1 s, against 12.4 s for the mesh with `IDONTWANT` and 17.0 s without.
  The gain comes from pipelining and from spending a slow uplink only on pieces the receivers still lack. With only
  data-centre nodes, the plain mesh was fastest (0.78 s to the last node against 0.87 s for RLNC and 1.11 s for RS):
  coding is a repair for scarce bandwidth, not a general speed-up. In the same way, a data-centre publisher alone
  brought the mesh's median for 2 MB down from 2.24 s to 0.68 s (README, "What to try next").
- **The remaining waste is a stopping problem.** About a third of the wasted bytes at 2 MB (and 60-97 % at 1-100 kB)
  are chunks that arrive after the receiver already holds k useful ones, sent before its `COMPLETE` reached the
  sender. Allowing more chunks in flight per peer speeds small messages up (RLNC t99 at 100 kB from 0.66 s to 0.51 s
  with 4 chunks in flight) but triples the waste (1.0 to 3.1 copies). This is the triangle again, in miniature.
- **Silent nodes are a bandwidth sink.** With 20 % silent nodes, every honest node was still reached, but the
  amplification of RS rose from 2.9 to 4.6 and of RLNC from 2.7 to 3.4, because a silent node never sends `COMPLETE`
  and its neighbours keep feeding it. The README notes that real flow control would probably limit this cost.

The number of chunks is a knob too. In the simulator, k = 16 gave the best 2 MB median for both codes. At 100 kB more
chunks only added round trips (RS t50 0.43 s at k = 8 and 1.69 s at k = 64), while RLNC control messages grow as
k × D (638 per node at k = 64).

How does this compare with the project that inspired the model? ethp2p's own simulation of December 2026 (500 nodes with
about 10 connections each, almost all at 50 Mbit/s, one message of 2 MiB) found gossipsub 5.2 times slower than its
Reed-Solomon scheme at the median; this model, all home nodes, finds 3.7 times. The networks differ, so only the size
of the ratio means anything. Chapter 33 examines ethp2p's numbers and claims, and Chapter 35 (Section 35.10)
compares ethp2p's coded broadcast, SEACAST and gossipsub in one simulator.

### 5.10.5 What coding costs

Coding is not free, and the costs are the reason it is not yet used for Ethereum blocks.

- **Every chunk must be checked before it is forwarded.** Otherwise Mallory can inject garbage that poisons the
  decoding of everybody downstream. Reed-Solomon chunks can be checked against a list of hashes or a Merkle root
  signed by the publisher: Turbine uses a Merkle root signed by the leader, and Monad's RaptorCast signs one Merkle root
  per range of chunks. RLNC is harder, because recoded chunks are new: they appear in no list. Checking them needs
  commitments that survive linear combination. ethp2p's RLNC specification of March 2026 stated that "homomorphic
  commitment schemes (KZG or Pedersen) are required" for production use.
- **Patents and maturity.** The same text said: "RLNC is specified and implemented here for comparative benchmarking
  only. It is patent-encumbered and not a candidate for deployment." In December 2026 the project removed it
  completely (Chapter 33, Section 33.6).
- **CPU and control traffic.** The RLNC proof of concept in ethresear.ch post 21370 (potuz, 2025-01-07) measured
  26 ms extra for the proposer single-threaded (under 2 ms in parallel), 2.6 ms to verify a chunk and 1.4 ms to decode,
  on an Apple M4 Pro. In the simulator RLNC sent 160 control messages per node against 66 for the mesh.
- **A known relay set helps a lot.** Monad's RaptorCast uses a Raptor code (a rateless fountain code) with redundancy
  2.5 (a 2 MB block becomes 1,640 source chunks and about 4,100 encoded chunks) and sends through a two-level tree in
  which the leader gives each validator a share of the chunks proportional to stake. Solana's Turbine and Rotor also
  rely on the stake table. Ethereum would need coding without that.

The RLNC post argued that coding could "theoretically distribute the block consuming 5% of the bandwidth and with 57%
of the number of network hops", by sending one coded chunk of a 10-chunk block to about 40 peers instead of the full
block to 8. These are the author's theoretical figures, not measurements.

> **Design decision: erasure-code blob data, gossip blocks whole**
>
> - **The question.** Where should Ethereum use coding: for the availability of large data, for the speed of block
>   broadcast, or both?
> - **The options.** (a) No coding: gossip every object whole. (b) Reed-Solomon for blob data, so that nodes can
>   sample it and rebuild it from any half, while blocks stay whole objects in gossipsub. (c) Coded broadcast of blocks
>   as well (Reed-Solomon chunks or RLNC through the mesh, as in ethp2p). (d) Turbine- or RaptorCast-style coded
>   relay over a stake-weighted relay set.
> - **The choice and the reason.** Option (b) since Fulu. Blob data is where the bytes are, and coding there buys
>   something that no gossip trick can: a node can be convinced that the data is available without downloading all
>   of it (Chapter 23). Each cell carries a KZG proof, so it can be checked on its own. Blocks stay whole because
>   gossip dispersion of today's blocks takes a few hundred milliseconds (104-348 ms median, ethPandaOps 2026), much
>   less than release timing, and because coded broadcast needs per-chunk authentication that is not yet specified
>   for Ethereum.
> - **If we had chosen differently.** With (a), every node would have to download every blob in full, which ties
>   blob capacity to the weakest home uplink. With (c), the simulator suggests a gain mainly for large messages on slow
>   links (2 MB, all home: 2.3 s for RLNC against 12.4 s for the mesh with `IDONTWANT`) and a loss for small ones; the
>   price is chunk authentication, more control messages, and for RLNC a patent problem. With (d), duplicates and hops
>   would fall most (Turbine: at most 4 hops), but every node would need to know the stake behind each address, which
>   Ethereum refuses (Section 5.11).
> - **Status.** Reed-Solomon columns (PeerDAS): mainnet since Fulu (2025-12-03). Coded block broadcast: proposed
>   (ethresear.ch 21370, 2025; ethp2p, which two lean clients ran as an extra transport in July 2026; Chapter 33). An
>   open draft pull request of November 2026 adds Reed-Solomon coding to the payload chunks of EIP-8411 (Chapter 35,
>   Section 35.13.2).

## 5.11 What other chains do, and why Ethereum's constraints lead elsewhere

We can now place the networks of other systems on the triangle and see which of Ethereum's four constraints (Chapter
1: anyone may join, home nodes, many clients, adversaries with money) each design gives up.

Table 5.9 - Block or vote dissemination in other systems (research notes, November 2026)

| System | Method | Needs a known validator set on the network? | Uses stake in networking? |
|---|---|---|---|
| Bitcoin | flooding over few connections; compact blocks (BIP152); Erlay drafted | no | no |
| Solana (Turbine) | per-shred stake-weighted tree, fanout 200, at most 4 hops, 32 + 32 Reed-Solomon shreds | yes | yes |
| Solana (Rotor, Alpenglow) | erasure-coded pieces through one layer of relays, bandwidth used in proportion to stake | yes | yes |
| Monad (RaptorCast) | Raptor-coded chunks, redundancy 2.5, two hops through validators by stake | yes | yes |
| Aptos | validators connect directly to all other validators (full mesh) | yes | membership only |
| Polkadot (grid) | 2-D grid of validators, 2 hops, plus 8 random peers as a backup | yes | membership only |
| Ethereum consensus layer | gossipsub mesh, D = 8, lazy IHAVE/IWANT, topics and subnets; no stake input | no | no |
| Ethereum execution layer | full transactions to a few peers, hashes to the rest, pull on demand | no | no |

**Bitcoin** can afford flooding because it has no voting deadline of a few seconds, so the duplicates of a flood are
a cost in bytes rather than a missed deadline. Its work has gone into saving bytes (compact blocks, Erlay), and BIP152
names bandwidth spikes, not latency, as its motivation.

**Solana, Monad, Aptos and Polkadot** all assume that the network layer knows the validator set: who the validators
are, where they are, and (except Aptos and Polkadot) how much stake each holds. With that knowledge a designer can
build trees, grids or two-hop relays with few duplicates and few hops, and can give each node a share of the work
proportional to its stake. Aptos's own documentation states the limit of its full mesh: it "should scale up to a few
hundred validators before requiring partial membership views, sophisticated failure detectors, or network overlays".

Ethereum refuses that knowledge for three reasons. First, the number: about 790,000 active validator keys
(November 2026) cannot form a mesh or a grid, and most of the about 8,000 consensus-layer nodes are not validators at all. Second, privacy:
a validator's address must stay unknown, or its proposal slot becomes a target. Third, equality: stake-weighted
networking gives large stakers a better network position, and so more income, which pushes toward centralisation. So
Ethereum's gossip has no stake input at all; the only stake-derived checks are in message validation (for example, an
aggregator must prove that it was selected, Chapter 21).

> **Design decision: mesh gossip instead of flooding, a tree, or stake-weighted broadcast**
>
> - **The question.** When the beacon chain network was designed (2018-2020), how should blocks and votes reach every
>   node?
> - **The options.** (a) Flooding, as floodsub or Bitcoin. (b) A tree or Plumtree-style eager tree (episub). (c) A
>   stake-weighted, leader-driven tree or relay set, as Solana's Turbine later and Monad's RaptorCast. (d) The `eth`
>   protocol's square-root push plus announcements. (e) A random mesh of bounded degree with lazy repair (gossipsub).
> - **The choice and the reason.** Option (e), gossipsub v1.1 with D = 8, `D_low` 6, `D_high` 12, heartbeat 0.7 s.
>   It needs no identity and no stake table, so it fits a permissionless network of home nodes and hides which node
>   runs which validator. It has many eager paths into every node, so no single relay matters. The specification cites
>   the Protocol Labs evaluation (Vyzovitis et al., 2020) for the heartbeat and calls the degrees "recommended
>   defaults"; the same evaluation used D = 8, 6 and 12 as its default setting and tested it under attack: with Sybils holding 20 times
>   the connections of honest nodes, p99 latency stayed at 141-205 ms with no lost messages.
> - **If we had chosen differently.** (a) In the same evaluation, emulated Bitcoin-style flooding had a p99 of 3 s
>   and 1.8-3.2 million duplicates against 153,000-223,000 for gossipsub; in our simulator, flooding a 2 MB message
>   among home nodes took 82.9 s. (b) A plain tree loses about half the network when 20 % of the nodes are silent
>   (Section 5.4). (c) A stake-weighted tree would be faster and leaner: Turbine needs at most 4 hops, and Solana's
>   Alpenglow reports a simulated median finality of about 150 ms. That is the honest case for (c). But it requires
>   publishing which address holds which stake, it rewards large stakers with better networking, and it does not
>   include the many non-validating nodes on equal terms. (d) Under the evaluation's eclipse attack the square-root
>   scheme reached p99 8 s. The price Ethereum pays for (e) is real: several duplicates per node and message (2 to 7 in
>   single-node measurements, Chapter 19), several
>   store-and-forward hops for large messages, and one degree for all message sizes. `IDONTWANT`, partial messages and
>   coded broadcast are repairs for that price.
> - **Status.** Mainnet on the consensus layer since beacon chain genesis (2020-12-01). Gossipsub v1.2 implemented but
>   not mandated; coded broadcast proposed (Chapters 20 and 33).

## 5.12 What changes in the post-quantum era

The dissemination algorithms of this chapter contain almost no cryptography. Flooding, meshes, announcements, Reed-
Solomon codes and RLNC are arithmetic and graph rules; gossipsub's message identifier on Ethereum is a truncated
SHA-256 hash, which a quantum computer does not break in any practical sense (Chapter 25). What the post-quantum
transition changes is the **size of the messages** and the **authentication of pieces**.

**Sizes move to the right of every table.** Today's BLS signature is 96 bytes. The leanXMSS signature, which
replaces it in the Izar fork, is 2,264 bytes, about 24 times larger (2,264 / 96 ≈ 23.6). The scheme is under audit,
so this size is not final (Chapter 26). Replacing the signature in today's attestation of about
240 bytes (Chapter 1) gives about 240 − 96 + 2,264 = 2,408 bytes per vote, a rough estimate that ignores the other
changes of the new formats. Aggregates become proofs of a few hundred KiB: 252 KiB for 1,300 signatures in the leanVM
benchmark of 22 December 2026. (leanSpec, archived on 29 November 2026 in favour of EthLib, sets a hard bound of 512
KiB.)

The two kinds of message move differently. One vote stays near the 1 kB rows, where the mesh is the right tool: 2,408
bytes leave a 20 Mbit/s uplink in about 1 ms (2,408 × 8 / 20,000,000 = 0.96 ms), and even eight copies need only 8 ms.
What hurts is the number of votes. The 24,600 votes of one slot are 24,600 × 2,408 = 59.2 MB. Sending each of them
once would occupy the same uplink for 23.7 s (59.2 × 8 / 20), almost two slots, so a home node that relays every vote
falls further behind with each slot. There are two ways out. One keeps all the voters: votes stay on subnets and are
aggregated early (Chapter 28). Aggregates move to the 100 kB-1 MB rows, where a single copy costs upload time on home
nodes and where `IDONTWANT`, announcements and coding start to pay. The other way has fewer voters. The Izar fork takes
it first: PQ Orbit has 256 votes per slot, 256 × 2,408 = 616,448 bytes, so every node can carry all of them on one
topic. Then the block grows instead, because it carries the signatures. Chapter 31 computes the load of each design.

**Chunk authentication must be rebuilt.** Hash lists and Merkle roots stay safe, but anything signed with an
elliptic-curve or pairing-based key does not. Turbine's leader signs its Merkle roots with a classical key; the
homomorphic commitments that RLNC needs (KZG or Pedersen) rely on elliptic curves; and
ethp2p's own identity keys are classical. A post-quantum coded broadcast would sign one Merkle root per message with
a hash-based signature (thousands of bytes, but only once per message) or find a post-quantum homomorphic scheme.
Chapter 33 discusses chunk authentication for ethp2p, Chapter 40 data availability after KZG, and Chapter 38 the
secure channels under all of these protocols.

## 5.13 Back to the opening problem

We started with Alice's block and about 8,000 nodes that must have it before t = 4 s. We now have a full map of answers.
Flooding is fastest and most robust but sends about as many copies as each node has peers. Trees send one copy but
break at every inner node, and they need a membership list that Ethereum will not publish. Epidemic theory explains the
hybrid that Ethereum uses: push through a small random mesh for the bulk, pull through lazy announcements for the
tail. Announcing before sending removes duplicates but costs two extra link delays per hop. Coding turns redundancy
into useful pieces and pipelines large messages through slow uplinks, at the price of chunk authentication and
control traffic.

What is not solved is the size problem. A mesh tuned for 1 kB votes pays dearly for megabyte-sized objects on home
uplinks, and the post-quantum era makes many more objects large. The next chapter, Chapter 6 (Transports and secure
channels), goes one layer down, to the connections over which every one of these copies, chunks and announcements
travels.

## Summary

- Broadcast is judged by three measures that pull against each other: latency (including the tail), duplicate bytes
  (amplification) and robustness against silent or malicious relays.
- Flooding is as fast and robust as the overlay allows, but each node receives about one copy per peer: in the
  simulator about 97 copies with 100 peers, and 82.9 s for a 2 MB message among home nodes.
- Epidemic theory shows that push spreads fast while few nodes have a message, and pull finishes the tail far more
  cheaply (pᵢ₊₁ = pᵢ² against about pᵢ/e), so good designs combine push for the bulk and pull for the tail.
- A spanning tree sends one copy per node but every inner node is a single point of failure; with 20 % random silent
  nodes, a depth-4 tree loses about half of the leaves, and a tree needs a known membership list.
- Gossipsub keeps a random mesh of degree D = 8 per topic for eager push and uses IHAVE/IWANT for lazy repair; in the
  simulator it cut amplification from about 97 to about 9 and still reached every honest node with 20 % silent nodes.
- For large messages, upload bandwidth makes duplicates a latency problem: a 2 MB copy holds a 20 Mbit/s uplink for
  0.8 s, so the same mesh took 0.78 s with data-centre nodes and 17.0 s with home nodes; `IDONTWANT` cut duplicates
  by about 62 % at 2 MB.
- Announce-and-request sends one copy per node but costs three link delays per hop; Ethereum's execution layer pushes
  full transactions to a few peers and announces hashes to the rest, while the consensus layer pushes full objects for
  speed.
- Set reconciliation (minisketch, IBLT, Erlay) makes announcement traffic proportional to the difference between
  peers' sets, at the cost of latency; Ethereum has not adopted it.
- Erasure codes (any k of n) and network coding (relays recode) turn redundancy into useful pieces; in the simulator
  they won clearly for 2 MB on slow links and lost for 1 kB, and they require per-chunk authentication.
- Other chains reach fewer hops and duplicates with trees or relays built on a known, stake-weighted validator set;
  Ethereum refuses that for privacy, scale and equality, and the post-quantum era will make its messages larger.

## Check yourself

1. A node has 50 peers instead of 100 and floods. Roughly how many duplicate copies does it receive, and what happens
   to latency?
2. With p = 0.001 of the nodes still missing an update, compute the remaining share after one round of pull and after
   one round of push.
3. A tree has fanout 20 and depth 3 below the root. 10 % of the nodes are silent at random. What share of the leaves
   receives the message?
4. Why does `IDONTWANT` not change the median time in Table 5.5, but shorten the tail?
5. Why does a larger mesh degree make 100 kB messages faster but 2 MB messages slower at the median in Table 5.4?
6. Compute how long a home node needs to upload one 125 kB chunk and one 2 MB message at 20 Mbit/s. What does the
   difference mean for a relay?
7. Three relays hold 6 Reed-Solomon symbols each of a k = 16, n = 32 code. Why can the receiver often not decode,
   although 18 > 16? What changes with RLNC recoding?
8. Why does the consensus specification reject hash-only propagation, and in which case would announce-and-pull
   have been faster than the mesh in the simulator?
9. What must a network know to run Turbine, and which of Ethereum's constraints does that conflict with?
10. A post-quantum attestation with a 2,264-byte leanXMSS signature (December 2026) is about 2.4 kB. Which row
    of Table 5.2 is it closer to, and which repair from this chapter becomes worth its cost first as messages grow?

### Answers

1. About 49 copies at most (one per peer, minus the useful one); amplification roughly halves. Latency changes
   little, because flooding already uses the shortest paths and the hop count grows only with log(N) / log(degree).
2. Pull: 0.001² = 0.000001. Push: about 0.001 / e ≈ 0.00037.
3. A leaf at depth 3 needs its two inner ancestors (depths 1 and 2) to forward: 0.9 × 0.9 = 0.81, so about 81 %.
4. The first copy a node receives is never the one cancelled, so the median arrival does not move. Cancelled
   duplicates leave the upload queues of home nodes, so the last useful copies go out earlier.
5. A 100 kB copy is cheap, so more mesh peers means more nodes reached per hop. A 2 MB copy holds a home uplink for
   0.8 s, so each extra mesh peer adds 0.8 s to the queue before the last useful copy leaves.
6. 125,000 × 8 / 20,000,000 = 0.05 s; 2,000,000 × 8 / 20,000,000 = 0.8 s. A chunking relay can start forwarding after
   50 ms instead of 0.8 s (pipelining).
7. The relays' random symbol sets overlap, so together they hold only about 14.8 distinct symbols on average, fewer
   than 16. RLNC relays send fresh combinations; their 18 vectors almost surely span all 16 dimensions.
8. Hash-only makes each hop depend on a request round trip and on knowing whom to ask; the rationale wants "the
   greatest propagation speeds". Announce-and-pull was faster than the plain mesh for 2 MB with only home nodes
   (12.5 s against 17.0 s to the last node), because it never wastes upload on duplicates.
9. It must know the validator set, each validator's stake and network address, and a shared seed for the per-shred
   shuffle. That conflicts with permissionless, equal-footing nodes and with validator privacy (a known proposer
   address is a denial-of-service target).
10. Still close to the 1 kB row, where the mesh is the right tool and `IDONTWANT` does little. As messages approach
    100 kB and more (aggregate proofs of a few hundred KiB), `IDONTWANT` pays first; for megabyte-sized objects on home
    uplinks, chunking and coding.

## Terms introduced

- **Broadcast (dissemination)** - delivering one message from one source to every node of an overlay by relaying.
- **Relay** - a node that forwards a message it received to some of its peers.
- **Hop** - one transfer of a message from a node to the next.
- **Latency (t50, t99, t100)** - the time until 50 %, 99 % or all of the nodes hold a message.
- **Amplification** - total bytes uploaded divided by (number of nodes × message size); 1 is ideal.
- **Duplicates-latency-robustness triangle** - the trade-off between redundant bytes, speed and fault tolerance that
  every broadcast design makes.
- **Flooding** - forwarding every new message to all peers except the sender.
- **Seen-cache** - a node's memory of recent message identifiers, used to forward each message only once.
- **Push / pull / push-pull** - transfer started by the holder, by the node that lacks the update, or both.
- **Anti-entropy** - periodic comparison between random pairs of nodes to repair any difference.
- **Rumour mongering** - pushing a new update only while it still seems new.
- **Fanout** - the number of peers a node forwards a message to; in gossipsub also the peers used to publish on a topic
  the node does not subscribe to.
- **Spanning tree** - a set of links that connects all nodes without cycles, so each node receives one copy.
- **Turbine** - Solana's broadcast: a stake-weighted tree, new for every shred, carrying Reed-Solomon coded shreds.
- **Shred** - Solana's packet-sized unit of block data.
- **Plumtree** - a broadcast protocol that pushes along an eager tree and repairs it through lazy announcements.
- **Eager / lazy link** - a link that carries the full message at once / only its identifier, later.
- **Mesh** - in gossipsub, the small random set of peers per topic with which a node exchanges full messages.
- **IDONTWANT** - a gossipsub v1.2 control message telling mesh peers not to send a message the node already has.
- **Store-and-forward** - relaying in which a node must hold the whole message before it sends any of it.
- **Announce-and-request (announce-and-pull)** - sending only an identifier first and the body only on request.
- **Compact block** - a Bitcoin block announcement with short transaction identifiers, rebuilt from the receiver's
  pool (BIP152).
- **Publish/subscribe (pub/sub)** - messaging in which messages go to named topics and nodes receive only topics they
  subscribe to.
- **Topic** - a named stream of one kind of message.
- **Subnet** - one of several parallel topics that split a large stream so that no node carries all of it.
- **Set reconciliation** - finding the difference between two peers' sets with traffic proportional to the difference.
- **Sketch** - a short summary of a set from which the difference to another set can be decoded.
- **IBLT (Invertible Bloom Lookup Table)** - a probabilistic sketch whose cells hold counts and sums of keys.
- **Minisketch (PinSketch)** - a BCH-based sketch that always decodes differences up to its capacity.
- **Erlay** - Bitcoin's proposed transaction relay: low-fanout flooding plus periodic set reconciliation (BIP330).
- **Chunk** - one of k pieces into which a message is cut for parallel and pipelined transfer.
- **Pipelining** - forwarding early pieces of a message while later pieces are still arriving.
- **Coupon-collector problem** - the cost of collecting all k distinct pieces when pieces arrive at random, about
  k × H_k.
- **Erasure code** - a code that turns k data pieces into n > k pieces so that the data survives lost pieces.
- **Rate** - k/n, the share of useful data in an erasure-coded set.
- **Reed-Solomon code** - an erasure code based on polynomial evaluation in which any k of n pieces rebuild the data.
- **MDS (maximum distance separable)** - property of a code in which any k of the n pieces are enough.
- **Systematic code** - a code whose first k coded pieces are the data itself.
- **Random linear network coding (RLNC)** - coding in which pieces are random linear combinations and relays recode
  without decoding.
- **Coefficient vector** - the multipliers that describe which combination an RLNC chunk is.
- **Recoding** - an RLNC relay sending a fresh random combination of the chunks it holds.
- **Innovative chunk** - a coded chunk that raises the rank of what the receiver holds.
- **Fountain code (Raptor)** - a rateless code that can produce any number of coded pieces; any slightly more than k
  rebuild the data.

## Sources and further reading

Primary sources:

- consensus-specs, `specs/phase0/p2p-interface.md`, https://github.com/ethereum/consensus-specs - gossipsub
  parameters for Ethereum and the rationale sections "Why are we using a pub/sub algorithm" and "Why are we sending
  entire objects in the pubsub and not just hashes?".
- libp2p specifications, `pubsub/gossipsub/gossipsub-v1.0.md`, `-v1.1.md`, `-v1.2.md`, `episub.md`, and the floodsub
  description, https://github.com/libp2p/specs - mesh, lazy gossip, `IDONTWANT`, the Plumtree draft.
- devp2p, `execution/eth.md`, https://github.com/ethereum/network-specs - transaction exchange and the old block propagation rule
  (square root of peers).
- BIP152, Compact Block Relay, https://github.com/bitcoin/bips/blob/master/bip-0152.mediawiki - short IDs, high- and
  low-bandwidth modes.
- BIP330, transaction announcement reconciliation, https://github.com/bitcoin/bips/blob/master/bip-0330.mediawiki -
  the Erlay building block.
- Demers et al., Epidemic Algorithms for Replicated Database Maintenance (Xerox PARC CSL-89-1),
  http://bitsavers.trailing-edge.com/pdf/xerox/parc/techReports/CSL-89-1_Epidemic_Algorithms_for_Replicated_Database_Maintenance.pdf
  - push, pull and the tail analysis.
- Leitão, Pereira, Rodrigues, Epidemic Broadcast Trees (SRDS 2007),
  http://www.gsd.inesc-id.pt/~ler/docencia/rcs1617/papers/srds07.pdf - Plumtree; read with the HyParView paper for
  fanout and reliability.
- Vyzovitis et al., GossipSub: Attack-Resilient Message Propagation in the Filecoin and ETH2.0 Networks (2020),
  https://arxiv.org/abs/2007.02754 - attack scenarios, degree sensitivity, baselines for flooding and square-root push.
- Naumenko et al., Erlay (2019), https://arxiv.org/abs/1905.10518 - bandwidth and latency of reconciliation.
- minisketch README, https://github.com/bitcoin-core/minisketch - PinSketch capacity and comparison with IBLT.

Forum posts, documentation and measurements:

- potuz, "Faster block/blob propagation in Ethereum", https://ethresear.ch/t/21370 (2025-01-07) - the RLNC proposal,
  its proof-of-concept costs and its gossipsub hop counts.
- ethPandaOps, "Block Size vs. Propagation on Mainnet",
  https://investigations.ethpandaops.io/2026-05/block-size-vs-propagation/ (2026-05-06) - measured gossip dispersion
  by block size.
- Anza documentation, Turbine block propagation, https://docs.anza.xyz/consensus/turbine-block-propagation - the tree
  and the FEC example.
- Anza, "Alpenglow: A new consensus for Solana", https://www.anza.xyz/blog/alpenglow-a-new-consensus-for-solana
  (2025-05-19) - Rotor's single relay layer.
- Monad documentation, RaptorCast, https://docs.monad.xyz/monad-arch/consensus/raptorcast - two-hop Raptor-coded
  broadcast by stake.

Experiments in this repository:

- `experiments/gossip-sim/` - the simulator behind Tables 5.1-5.5 and 5.8; read its "Limits" section before quoting
  any number.
- `experiments/erasure-coding/` - Reed-Solomon by hand, the coupon-collector comparison and RLNC recoding behind
  Tables 5.6 and 5.7.

