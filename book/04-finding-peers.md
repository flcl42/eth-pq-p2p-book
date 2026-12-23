# Chapter 4. Finding peers: overlays, Kademlia, Sybil and eclipse

> **In one paragraph.** A new node knows nobody, yet within minutes it must be connected to a few dozen honest
> strangers out of about 9,000. This chapter teaches the theory of peer discovery that Ethereum's protocols are built
> on: overlays and bootstrapping, unstructured and structured overlays, and Kademlia in full, with one lookup worked
> by hand and simulated tables for larger networks. It then shows the price of free identities: Sybil and eclipse
> attacks, the attacks published against Ethereum in 2018, 2019 and 2026, and the repairs. It ends with NAT and
> reachability. Chapter 8 then shows the real protocols (discv4, ENR, DNS lists, discv5), and Chapter 5 uses the
> peers found here to spread messages.

**You need:** Chapter 1 (the four constraints), Chapter 2 (hash functions, key pairs). **You will meet again:**
Chapter 8 (discovery on the execution layer), Chapter 18 (discovery on the consensus layer), Chapter 20 (Sybil and
eclipse inside the gossip mesh), Chapter 24 (attacks and measurement), Chapter 38 (node identity after elliptic
curves).

## 4.1 The problem: strangers without a phone book

The home node in Lisbon starts for the first time. Its owner has installed an execution client and a consensus
client, and both programs now face the same question: whom should I talk to? The node has a public key, a local IP
address behind a home router, and nothing else. It has no list of other nodes. It does not know which of them are
honest.

The machines it needs are out there. On 17 November 2026 the ProbeLab crawler saw 8,115 consensus-layer nodes and
9,546 execution-layer nodes. In this book we round this to "about 9,000 nodes" and use a reference network of
10,000 for arithmetic. A node does not need all of them. It needs a few dozen peers (geth's default is 50), and it
needs those peers to be a fair sample of the network: not all in one data centre, and not all controlled by one
person.

So the problem of this chapter is:

> How does a node that knows nobody find a fair sample of a few dozen peers among thousands of strangers, with no
> server in charge, when some strangers are hostile and creating a new identity costs nothing?

**The naive solution: a server with a list.** Run one well-known server. Every node registers its address there,
and every new node downloads a random sample. This is simple, and it fails for Ethereum in four ways:

1. **It is a single point of failure.** If the server is down or blocked in a country, no new node can join.
2. **It is a single point of control.** The server chooses your peers. A server that is hacked, coerced or
   buggy can give every new node a list of attacker machines. That is an eclipse attack built into the design
   (Section 4.9 defines the term).
3. **It contradicts constraint 1 of Chapter 1.** Anyone may join, without permission. A server that decides who is
   listed is a gatekeeper.
4. **It must scale with the network.** Every node would refresh its entry and its sample against the same machine.

Ethereum still uses a small piece of this idea, but only for the first contact (Section 4.2). After that, the
nodes must find each other through each other. The rest of the chapter is about how.

### 4.1.1 Overlay and underlay

We need two words first. The **underlay** is the physical network: the Internet, with its IP addresses, routers and
packets. Any node can send a packet to any public IP address. The **overlay** is a logical network built on top of
it: a graph whose vertices are nodes and whose edges are the relations "A knows B" or "A is connected to B". The
overlay decides who talks to whom. The underlay decides how the bytes travel.

```mermaid
flowchart TD
    subgraph overlay["overlay (who knows whom)"]
        direction LR
        A --- B
        A --- C
        A --- D
        B --- D
        C --- D
    end
    subgraph underlay["underlay (IP routing)"]
        U["A = Lisbon, B = Frankfurt,<br/>C = Tokyo, D = Ohio"]
        P["packets cross many<br/>routers between them"]
        U ~~~ P
    end
    overlay ~~~ underlay
```

In the overlay at the top, a line between two nodes means that they know each other. The box below says where
each node runs in the underlay.

Two neighbours in the overlay can be far apart in the underlay (Lisbon and Tokyo), and two machines in the same
data centre need not know each other at all. Peer discovery is the job of building and maintaining the overlay. It
has three parts, and this chapter takes them in order:

- **Bootstrapping**: how a node makes its first contact (Section 4.2).
- **Maintenance**: how a node keeps a table of other nodes, and how it finds more (Sections 4.3 to 4.7).
- **Defence**: how it stops an attacker from filling that table (Sections 4.8 and 4.9).

A fourth question cuts across all three: can other nodes reach this node at all, or does a home router block them?
Section 4.10 treats it.

## 4.2 Bootstrapping: the first contact

No protocol can find peers without at least one starting address. A **bootstrap node** (or **bootnode**) is a
well-known node whose address and public key are written into the client software. A new node contacts the bootnodes,
asks them for other nodes, and from then on learns about the network from the nodes it meets.

This is the one place where a node must trust something it did not discover itself. A client ships a short list of
bootnodes. If all of them were hostile, a new node would start in the attacker's network. Three measures reduce that
risk:


1. **Several independent bootnodes.** One honest bootnode is enough to reach the honest network, because each honest
   node it returns leads to more.
2. **A stored node database.** A node that has run before keeps the addresses it has seen on disk, and on restart it
   starts from them as well as from the bootnodes. The 2018 eclipse paper on geth made "always seed from the
   database" one of its countermeasures (Section 4.9).
3. **A second, independent source.** The execution layer has signed lists of nodes published in the Domain Name
   System (DNS), described in EIP-1459. An operator runs a crawler that walks the network, collects node records,
   and publishes them as a tree of DNS text records whose root is signed with one secp256k1 key. A client that knows
   the operator's public key can download the list through any DNS resolver. The resolver can block the list but
   cannot change it without breaking the signature. Chapter 8 shows the tree format.

The DNS list moves trust instead of removing it: the node now trusts the list operator and, less visibly, the
operator's crawler. In 2026 Shi et al. showed that this trust can be attacked. They poisoned the official DNS list by
manipulating the crawler that builds it, and they needed "only 28 IP addresses over 100 days" (arXiv 2601.16560,
WWW 2026). The attacker did not break the signature. It made the honest crawler sign attacker nodes.

> **Design decision: how a new node finds its first peers**
>
> - **The question.** What does a node that knows nobody contact first? This had to be decided for Frontier in 2015,
>   and again when DNS lists were added in 2018-2019.
> - **The options.** (a) Hard-coded bootnodes only. (b) A central server or tracker that hands out samples. (c) Signed
>   lists of nodes in DNS (EIP-1459), next to the bootnodes. (d) No built-in source: the user must give addresses.
> - **The choice and the reason.** Clients ship (a), and most execution clients also use (c). EIP-1459 gives its
>   reasons: DNS is "a low-latency protocol that is pretty much guaranteed to be available", one signature
>   authenticates the whole tree, and resolvers can block but not corrupt it. Bootnodes are needed only once; after
>   that, discovery takes over. In July and August 2026 client developers discussed dropping DNS discovery and agreed
>   to keep it as a fallback for resilience, although the EIP's status is Stagnant (`sources/notes/el-networking.md`,
>   section 3.6).
> - **If we had chosen differently.** With (b), the server would choose every node's peers forever, not only the
>   first few, so one compromise would eclipse every new node; it would also be one machine to block. With (a)
>   alone, a node whose bootnodes are offline or blocked cannot join: the DNS list is a second path that uses
>   different infrastructure. With (d), the network would be safe from list poisoning but unusable for ordinary
>   users. The price of (c) is real: Shi et al. (2026) poisoned the list through its crawler with 28 IP addresses.
>   The lean consensus devnets show the other end: their specification uses static bootnode lists only (Chapter
>   30), which is acceptable for a test network with known operators.
> - **Status.** Mainnet: bootnodes since Frontier (July 2015); DNS lists deployed in geth since 2019-2020. On
>   23 December 2026 Besu, Erigon, Nethermind and Reth also ship the address of a list; Nimbus does not use them.

## 4.3 Two families of overlays

After the first contact, the node must keep learning about other nodes. There are two families of designs.

### 4.3.1 Unstructured overlays: ask your neighbours

In an **unstructured overlay**, nodes connect to more or less random other nodes, and no rule says which node must
know which. The simplest way to learn addresses is **address gossip**: every node tells its peers about the
addresses it knows, and every node keeps the addresses it hears in a local table.

Bitcoin works this way. A new Bitcoin node gets its first addresses from DNS seeds, then receives `addr` (and since
BIP155, `addrv2`) messages from its peers and stores them in a local **address manager**. When it needs a new
connection, it picks an address from that table at random.

The design has real strengths. It is simple. A node can pick peers uniformly from what it knows. And because the
address manager can place addresses into its internal buckets with a secret key (Section 4.9.3), an attacker cannot
predict where its addresses will land.

It also has weaknesses:

- **Anyone can send addresses.** An attacker can fill a victim's table with its own addresses by sending many `addr`
  messages. Heilman et al. (USENIX Security 2015) showed eclipse attacks on Bitcoin's address manager and proposed
  repairs: secret-keyed buckets, testing an old address before evicting it, and "anchor" connections kept across
  restarts. Marcus et al. later recommended the first of these for Ethereum (Section 4.9).
- **No search.** Address gossip cannot answer the question "who is the node with this ID?" or "which nodes serve
  topic X?". A node can only sample what it happens to have heard.
- **Topology depends on behaviour.** Which addresses spread depends on who gossips what. A geth developer, asked in
  2020 about Bitcoin-style `addr` gossip, answered: "We used to have that, but it can lead to a very bad topology"
  (`sources/notes/discord-discovery-sync.md`, section 4.10).

### 4.3.2 Structured overlays: give every node a place

In a **structured overlay**, every node has an identifier in a large **key space**, and the identifier decides which
other nodes it must know. The usual name is **distributed hash table (DHT)**, because such overlays were invented to
store (key, value) pairs: the value for key K is kept by the nodes whose identifiers are closest to K, and any node
can find those nodes in a small number of steps.

The structure gives two things that gossip cannot:

1. **Search.** Any node can find the nodes closest to any key in about log₂ n steps, where n is the number of nodes.
2. **Enumeration.** Because the tables cover the whole key space in a regular way, a node can walk to any region of
   it, and so can sample or crawl the whole network.

The structure also has a cost, and it is the main theme of the second half of this chapter: if an attacker can
choose its identifier, it can choose its place. In a structured overlay, the place decides whose table you enter
and which lookups pass through you.

Ethereum uses a structured overlay, Kademlia, but only for discovery. Blocks, transactions and votes travel over a
separate unstructured overlay: each node's set of connected peers, and on the consensus layer the gossip mesh of
Chapter 19. The consensus specification states this separation: discv5 is "meant for peer and service discovery
only", while a full DHT has "content routing and storage capabilities, both of which are irrelevant in this context"
(consensus-specs, `specs/phase0/p2p-interface.md`, "Why are we using discv5 and not libp2p Kademlia DHT?").

| Structured overlay (discovery, UDP) | Unstructured overlay (data, TCP/QUIC) |
|---|---|
| every node keeps a Kademlia table of ~100-200 entries, by distance | every node keeps a few dozen peers chosen from discovery results |
| short request/response over UDP | long-lived encrypted connections |
| answers "who exists near X?" | carries blocks, txs, votes |

## 4.4 Kademlia I: identifiers, distance and the routing table

Kademlia was published by Petar Maymounkov and David Mazières in 2002. It is the structured overlay that Ethereum's
discovery protocols copy, and also the one behind libp2p's DHT. We build it in three steps: identifiers, a distance,
and a table organised by that distance.

The problem Kademlia solves is this. Every node should be able to find any other node in a few steps, but no node
can know all others. In a network of 10,000 nodes, a node that knew everybody would have to keep 10,000 entries
fresh. A node that knew only 3 random others would need to ask a long chain of strangers. Kademlia finds a middle
point: each node knows about log₂ n "groups" of the network, and a few nodes in each group.

### 4.4.1 Node identifiers

Every node has a **node ID**, a number in a large key space. The original paper uses 160-bit IDs. Ethereum uses
256-bit IDs derived from the node's secp256k1 public key with Keccak-256. In discv5 the node ID is
`keccak256(uncompressed public key)`. In discv4 the public key itself is the node identifier, and the distance is
computed over its Keccak-256 hash: `distance(n₁, n₂) = keccak256(n₁) XOR keccak256(n₂)`
(`discovery/discv4/discv4.md` in `ethereum/network-specs`, the new name of the `ethereum/devp2p` repository).
Either way, the position of a node in the key space is the hash of its public key.

Why a hash, and not the key itself? Because the position must be uniformly random. The author of the discv5
specification explained in 2020: "The hash needs to be in there because ID distribution must be uniform, and public
keys usually don't have uniform random distribution." A uniform distribution means that every region of the key
space holds about the same share of the nodes, which the table and the lookup below rely on.

Keep one fact in mind for later: a node ID costs one key generation and one hash. Anybody can make a new one in a
fraction of a millisecond, and anybody can make millions. Section 4.8 returns to this.

### 4.4.2 The XOR distance

Kademlia defines the distance between two IDs as their bitwise exclusive OR, read as an unsigned integer:

```text
d(x, y) = x XOR y
```

We use 6-bit IDs so that the numbers fit on a line. Take x = `001010` and y = `110100`:

```text
  x        = 0 0 1 0 1 0
  y        = 1 1 0 1 0 0
  x XOR y  = 1 1 1 1 1 0   = 62     (they differ already in the first bit)

  x2       = 1 1 0 0 0 0
  y        = 1 1 0 1 0 0
  x2 XOR y = 0 0 0 1 0 0   =  4     (they share the prefix 110)
```

The first bit in which two IDs differ dominates the distance: a difference in bit 1 is worth 32, more than all
lower bits together (16 + 8 + 4 + 2 + 1 = 31). So **two IDs are close when they share a long common prefix**. This
one sentence is the key to everything that follows.

XOR is a true metric. d(x, x) = 0, d(x, y) > 0 for x ≠ y, it is symmetric (d(x, y) = d(y, x)), and it obeys the
triangle inequality. It has one more property that the paper calls **unidirectionality**: "For any given point x
and distance Δ > 0, there is exactly one point y such that d(x, y) = Δ." So all lookups for the same key converge
along the same path, whichever node starts them.

Symmetry matters in practice. The paper notes that XOR "is symmetric, allowing Kademlia participants to receive
lookup queries from precisely the same distribution of nodes contained in their routing tables." A node learns
useful contacts from the queries it receives, not only from the queries it sends. Chord, an earlier DHT, used an
asymmetric (clockwise) distance and could not do this.

Implementations rarely need the full distance. They need the **log-distance**: the bit length of `x XOR y`, which
is the number of the bucket the node belongs to. In the example above, the log-distance of x and y is 6, and that of
x2 and y is 3. With 256-bit IDs, the log-distance is 256 minus the length of the common prefix. Half of all IDs are
at log-distance 256 from you (they differ in the first bit), a quarter at 255, an eighth at 254, and so on. We will
also use the **depth** j = 256 - log-distance, which counts from the far end: depth 0 is the far half of the key
space, depth 1 the next quarter, and so on.

### 4.4.3 k-buckets: a table that is fine near you and coarse far away

A Kademlia node keeps one list of contacts for each log-distance. Each list is a **k-bucket**: it holds at most k
entries, and each entry records a node's ID and its IP address and UDP port. The discv4 specification puts it in one
sentence: "For each `i` in `0 ≤ i < 256`, every node keeps a k-bucket of neighbors with distance
`2^i ≤ distance < 2^(i+1)` from itself." Ethereum uses **k = 16**; the original paper suggested k = 20. Entries are
"sorted by time last seen - least-recently seen node at the head, most-recently seen at the tail".

Seen from one node, the buckets cut the key space into halves, quarters, eighths:

```mermaid
flowchart TD
    K(["all 6-bit IDs"])
    K --> B6["<b>1xxxxx</b>: half of all IDs<br/>bucket 6 (log-distance 6,<br/>depth 0)"]
    K --> K0(["0xxxxx"])
    K0 --> B5["<b>01xxxx</b>: a quarter<br/>bucket 5"]
    K0 --> K1(["00xxxx"])
    K1 --> B4["<b>000xxx</b>: an eighth<br/>bucket 4"]
    K1 --> K2(["001xxx"])
    K2 --> B3["<b>0011xx</b>: a sixteenth<br/>bucket 3"]
    K2 --> K3(["0010xx"])
    K3 --> B2["<b>00100x</b>: two IDs<br/>bucket 2"]
    K3 --> K4(["00101x"])
    K4 --> B1["<b>001011</b>: one ID<br/>bucket 1"]
    K4 --> SELF["<b>001010</b><br/>the node itself"]:::shown
    classDef shown stroke-width:4px
```

The picture shows the key space seen from node `001010` (6-bit IDs). Each rounded box splits a region of the key
space in two by its next bit. The half that does not contain the node becomes one bucket (square box); the half that
contains it is split again, down to the node itself (thick border).

Each bucket holds at most k nodes, whatever the size of its region. So the table is coarse for the far half of the
key space (16 nodes stand for half the network) and fine near the node itself (every node that exists nearby is
known). This shape is what makes the lookup of the next section fast: whatever the target, the node always knows
some nodes in the target's half, and those nodes know some nodes in the target's quarter, and so on.

How full is such a table? The bucket at depth j covers a fraction 1/2^(j+1) of the key space, so in a network of n
nodes it can draw from about n / 2^(j+1) of them. It is full while that number is at least 16:

```text
  n / 2^(j+1) ≥ 16   <=>   j ≤ log₂(n / 32)

  n = 10,000:  log₂(10,000 / 32) = log₂(312.5) ≈ 8.3
               -> buckets at depth 0..8 are (about) full; depth 9 has
                  about 10,000 / 1,024 ≈ 10 nodes, depth 10 about 5,
                  and buckets below depth 14 are almost always empty
```

The experiment `experiments/kademlia-sim/` checks this. One node inserts n random IDs, all alive, into a table with
k = 16:

Table 4.1 - Routing-table occupancy after inserting n random nodes (k = 16; `python run.py buckets`)

```text
      N  log2 N  non-empty    full     entries      entries
                 buckets      buckets  (256 b.)     (geth 17 b.)
-------  ------  -----------  -------  -----------  ------------
  1,000    10.0           10        5          101           101
 10,000    13.3           14        8          162           162
 25,000    14.6           15       11          188           188
100,000    16.6           17       12          212           212
```

Three facts stand out.

1. **About log₂ n buckets are in use**, and the other 239 or more of the 256 buckets stay empty.
2. **The table is small.** It holds 101 to 212 nodes and grows by about 16 entries each time the network doubles.
   Even a node that has seen the whole network knows about 1.6 % of it at n = 10,000 (162 / 10,000) and 0.2 % at
   n = 100,000.
3. **Most entries are far away.** Over half of the table sits in the 2 to 4 farthest buckets.

A published estimate agrees in size. Marcus, Heilman and Goldberg (2018) wrote that a geth client that inserted
25,000 nodes, roughly the whole network in August 2017, "can expect the table to store only 168 nodes". The
simulation gives 188 for one random node; the paper's figure is an expectation, and the research notes do not show
how it was computed.

The last column shows the layout that geth uses since version 1.8.0 (February 2018): 17 buckets, in which all
log-distances of 240 or less share one bucket. For honest nodes it changes nothing, because almost no honest node is
deeper than depth 16 in a network of this size. It matters only against an attacker who manufactures deep IDs, as
we will see in Section 4.9.

> **Try it.** In `experiments/kademlia-sim/` run `python run.py buckets` (about 0.3 s, Python 3.13, standard library
> only). The output also lists the number of entries per bucket for each network size. Change the seed with
> `--seed 2` and see which numbers move.

## 4.5 Kademlia II: the lookup

The basic operation of Kademlia is the **lookup**: given a target ID T, find the k nodes whose IDs are closest to T.
The target need not be the ID of a real node. Any 256-bit number will do, and Section 4.7 shows why Ethereum often
looks up random numbers.

The naive approach is to ask your own table. It fails because your table is coarse far from you: if T lies in the
far half of the key space, you know only 16 of the roughly 5,000 nodes there (in the reference network), and the
closest of them is probably not close to T at all. But each of those 16 nodes has a fine table around *itself*, and
some of them are much nearer to T than you are. So you ask them.

### 4.5.1 The algorithm

The request is called **FINDNODE**: "send me the nodes you know that are closest to T". The discv4 specification
describes the iterative lookup:

1. Pick the α nodes closest to T from your own table. **α** (alpha) is the lookup concurrency, "a system-wide
   concurrency parameter, such as 3". Send FINDNODE to all α at the same time.
2. Merge the answers into a candidate list sorted by distance to T.
3. Of the k closest candidates you have heard of, pick α that you have not asked yet, and ask them.
4. "The lookup terminates when the initiator has queried and gotten responses from the `k` closest nodes it has
   seen." Nodes that do not answer in time are removed from consideration.

The specification adds one rule for the case where a round brings nothing new: "If a round of FindNode queries
fails to return a node any closer than the closest already seen, the initiator resends the find node to all of the
`k` closest nodes it has not already queried."

### 4.5.2 One lookup by hand

The experiment contains a lookup small enough to follow by hand: 20 nodes with 6-bit IDs, k = 3 and α = 2. Node
`001010` looks up the target `110100`. This is the real output of `python run.py walkthrough`:

```text
Walk-through (v4): 6-bit IDs, 20 nodes, k = 3, alpha = 2 (seed 6)
Nodes: 000000 000001 000010 001001 001010 001100 010000 010001 010100
       010111 011010 011110 011111 100101 101010 101111 110000 110001
       111101 111110
Lookup by node 001010 for target 110100. Distance = XOR, shown in decimal.
Routing table of 001010 (bucket = log-distance from 001010):
  bucket 6: 100101, 101111, 101010
  bucket 5: 011111, 010100, 010001
  bucket 4: 000001, 000010, 000000
  bucket 3: 001100
  bucket 2: 001001
Start: the 3 closest table entries to the target: 100101 (d=17),
       101111 (d=27), 101010 (d=30)
Round 1:
  ask 100101 (d=17) for closest to 110100 -> 110000 (d=4), 110001 (d=5),
                                             111101 (d=9)
  ask 101111 (d=27) for closest to 110100 -> 110001 (d=5), 111101 (d=9),
                                             111110 (d=10)
  candidates now: 110000 (d=4), 110001 (d=5), 111101 (d=9)
Round 2:
  ask 110000 (d=4) for closest to 110100 -> 110001 (d=5), 111101 (d=9),
                                            111110 (d=10)
  ask 110001 (d=5) for closest to 110100 -> 110000 (d=4), 111101 (d=9),
                                            111110 (d=10)
  candidates now: 110000 (d=4)*, 110001 (d=5)*, 111101 (d=9)
Round 3:
  ask 111101 (d=9) for closest to 110100 -> 110000 (d=4), 110001 (d=5),
                                            111110 (d=10)
  candidates now: 110000 (d=4)*, 110001 (d=5)*, 111101 (d=9)*
Stop: all 3 closest candidates have been asked. Result: 110000, 110001, 111101
3 rounds, 5 FINDNODE messages. True 3 closest: 110000, 110001, 111101
-> found exactly.
```

(Long lines are wrapped here to fit the page; `*` marks a candidate that has already been asked.)

Let us read it step by step.

**The starting table.** Node `001010` starts with a 0, so it is in the half `0xxxxx`. The target starts with `11`. The
node's bucket 6 covers the whole other half `1xxxxx`, and it holds three nodes from there: `100101`, `101111` and
`101010`. None of them shares more than the first bit with the target. The node knows nobody in the target's quarter
`11xxxx`. Check one distance: `100101 XOR 110100 = 010001 = 17`.

**Round 1.** The node asks the α = 2 closest of them, `100101` (d = 17) and `101111` (d = 27). These two nodes live in
the half `1xxxxx`, so their own tables are fine-grained there. Their answers contain `110000` (d = 4) and `110001`
(d = 5). These share the prefix `110` with the target: three bits of common prefix after one hop, where the asking
node had only one.

**Round 2.** The two closest candidates have not been asked yet, so the node asks them. Their answers contain nothing
closer than d = 4. The best result is already known.

**Round 3.** The third candidate, `111101` (d = 9), has not been asked yet. The stop rule says that all k closest
candidates must have answered, so the node asks it too. It also brings nothing new.

**Stop.** All three closest candidates have answered. The result `110000`, `110001`, `111101` is exactly the true set
of the 3 closest nodes among the 20. The lookup took 3 rounds and 5 FINDNODE messages (2 + 2 + 1).

Two lessons from this small case hold at full scale. First, **one hop into the right half is enough to gain several
prefix bits**, because every hop reaches a table that is finer around the target. Second, **most of the rounds
confirm the result rather than find it**: rounds 2 and 3 discovered nothing; they exist because of the stop rule.

> **Common mistake.** "A lookup finds the node with ID T." Usually there is no node with ID T: the target is a random
> 256-bit number. A lookup finds the k nodes whose IDs are *closest* to T, and "closest" is defined by XOR, not by
> numeric difference. `011111` and `100000` are numerically adjacent but at XOR distance 63, the largest possible in
> 6 bits.

### 4.5.3 Lookups at full scale

How many steps does a lookup take in a real-sized network? The experiment runs 200 lookups from random live nodes to
random targets, with k = 16 and α = 3. "Hops" is the round in which the closest node was first learned; "rounds" is
the number of rounds until the lookup stops; "FINDNODE" counts messages sent; "exact k-set" is the share of lookups
whose result equals the true 16 closest live nodes, and "overlap" the mean share of those 16 that were found.

Table 4.2 - Iterative lookups, k = 16, α = 3, discv4-style answers (selected rows of `python run.py lookup`)

```text
      N  churn    style   hops  rounds  FINDNODE  timeouts  exact    overlap
                                                            k-set
-------  -----  -------  -----  ------  --------  --------  -------  -------
  1,000  0.000       v4  0.960   6.415    17.840         0    1.000    1.000
 10,000  0.000       v4  1.545   6.915    19.220         0    1.000    1.000
100,000  0.000       v4  2.050   7.460    20.945         0    1.000    1.000
 10,000  0.250       v4  1.775   9.230    25.460     6.325    0.455    0.946
 10,000  0.250  v4+live  1.750   7.075    19.865     0.920    1.000    1.000
100,000  0.250       v4  2.315   9.925    27.435     6.825    0.400    0.944
100,000  0.250  v4+live  2.245   7.630    21.460     0.705    1.000    1.000
```

Read the first three rows. **Finding** the closest node takes about 1, 1.5 and 2 hops at 1,000, 10,000 and 100,000
nodes. Ten times more nodes cost about half a hop more: the growth is logarithmic. Each hop gains about log₂ 16 = 4
prefix bits, because a bucket of 16 nodes splits its region 16 ways, and the initiator's own table already gives the
first bits.

**Finishing** the lookup takes 6.4 to 7.5 rounds and 18 to 21 messages, almost independent of n. The stop rule
explains it. All 16 closest candidates must have answered, and only α = 3 are asked per round, so

```text
  rounds ≥ ⌈k / α⌉ = ⌈16 / 3⌉ = 6
```

even if the first answer already contained the right 16 nodes.

What does this mean in time? The simulation counts rounds, not milliseconds. If every round waits for its slowest
answer, and a round trip between peers takes 100 to 200 ms in the reference network (a one-way latency of 50 to
100 ms), then 7 rounds take about 0.7 to 1.4 s. This is a rough estimate: real clients keep α requests in flight
asynchronously and start the next request as soon as one answer arrives, and a request to a dead node costs a
whole timeout.

**Churn.** Nodes leave all the time. The rows with churn 0.25 model a network in which a quarter of all table entries
point to nodes that are offline. Each lookup now wastes about 6 messages on timeouts and needs 2 to 2.5 more rounds.
The result still contains about 95 % of the true 16 closest nodes, but it is exactly right in only 40 % to 46 % of
the lookups. The README of the experiment explains why: every responder returns the same 16 closest entries, about a
quarter of which are dead, so live nodes ranked directly below them appear in nobody's answer. When responders leave
dead entries out of their answers (the `+live` rows), the lookup is exact every time and timeouts drop below one per
lookup. **Stale answers cost more than stale tables.** This is why the discv5 theory document says that
implementations "must avoid relaying any nodes whose liveness has not been verified" (Chapter 8).

**The parameters.** The same experiment varies α and k at n = 10,000 without churn:

Table 4.3 - Effect of α and k on one lookup, n = 10,000, no churn (from `python run.py lookup`, Part 2b, discv4 rows)

```text
 k  alpha   hops  rounds  FINDNODE
--  -----  -----  ------  --------
 4      3  2.470   4.005    10.985
 8      3  1.910   4.660    12.845
16      1  1.630  16.995    16.995
16      3  1.545   6.915    19.220
16      6  1.505   4.230    23.135
32      3  1.165  11.875    34.400
```

α trades messages for latency. At k = 16, α = 1, 3 and 6 need 17.0, 6.9 and 4.2 rounds, and send 17.0, 19.2 and 23.1
messages. α = 3 removes most of the latency for about 13 % more messages than α = 1 (19.2 / 17.0 ≈ 1.13). A larger k
gives fewer hops, because every table is finer, but costs more messages, because the stop rule must ask all k
closest nodes. The original paper chose k so that "any given k nodes are very unlikely to fail within an hour of each
other"; k is a redundancy parameter more than a speed parameter.

### 4.5.4 A variant: asking for distances instead of a target

In discv4, FINDNODE carries the target ID, as in the paper. In discv5, the asker does not name the target. It asks for
the entries at given log-distances *from the responder*: if the target is at log-distance d from the responder, geth
asks for distances `[d, d+1, d-1]`, and the responder returns at most 16 entries from those buckets. The reason is a
defence. The discv5 author wrote in 2020: "If the FINDNODE message contains the lookup target directly (like in
discv4), an attacker node can return nodes which are very close to the target and make the lookup terminate early
with a chosen result." With distances, the asker can check that every returned node really lies at the requested
distance from the responder.

The price is a little accuracy. In the experiment's 6-bit discv5 walk-through, one of the true 3 closest nodes sits in
a bucket of the responder that was not requested, and the lookup ends without it. At full scale, discv5-style lookups
without churn find the exact set in 96.5 % to 97.5 % of cases instead of 100 % (with k = 16 the effect is much smaller
than in the tiny example). With 25 % stale entries they do better than discv4 (84 % to 86 % exact), because their
answers come from three different buckets and are more diverse. Chapter 8 explains the message format and gives this
choice its own decision box.

## 4.6 Keeping the table healthy

A table is only useful if its entries are alive. Nodes go offline, change address, or never existed. Three
mechanisms keep the table fresh: the rule for full buckets, liveness checks, and refresh lookups.

### 4.6.1 What to do when a bucket is full

A node learns about new nodes constantly: from lookup answers, and from nodes that contact it. When the bucket for a
new node has room, the node is added at the tail. When the bucket is full, the node must choose between the newcomer
and an old entry.

The naive rule is "replace the oldest entry with the newest", as a cache would do. Kademlia does the opposite. The
paper's rule: the node pings the least-recently-seen entry of the bucket. If that entry does not answer, it is evicted
and the newcomer takes its place. If it answers, it moves to the tail and the newcomer is discarded. "k-buckets
effectively implement a least-recently seen eviction policy, except that live nodes are never removed from the list."
The discv4 specification copies this rule. We will call it **keep-old**.

The paper gives two reasons. The first comes from measurements of the Gnutella file-sharing network: "The longer a
node has been up, the more likely it is to remain up another hour. By keeping the oldest live contacts around,
k-buckets maximize the probability that the nodes they contain will remain online." The second is security: "One
cannot flush nodes' routing state by flooding the system with new nodes. Kademlia nodes will only insert the new
nodes in the k-buckets when old nodes leave the system."

> **Design decision: keep old live entries instead of replacing them with new ones**
>
> - **The question.** When a k-bucket is full and a new node appears, which one stays? Inherited from Kademlia (2002)
>   by discv4 (2015) and discv5.
> - **The options.** (a) Replace: evict the oldest entry, like a cache. (b) Keep-old: evict an old entry only if it
>   fails a liveness check. (c) Random: keep a random choice.
> - **The choice and the reason.** (b). Old nodes are more likely to stay online (the Gnutella data in the paper),
>   and an attacker cannot flush a table by creating new identities. The discv5 rationale repeats the second reason as
>   guidance: "Implementations should favor long-lived nodes and may relax liveness checks according to node age."
> - **If we had chosen differently.** With (a), the newest contacts always win, so an attacker who sends a stream of
>   fresh identities owns every full bucket within minutes. The experiment shows the flip side of (b): keep-old
>   protects whoever arrived *first*. After a restart that may be the attacker. With keep-old as the only defence, a
>   restarting victim's table was still 98.5 % attacker entries (Table 4.7). Keep-old is a good rule for a table that
>   was filled honestly, and no help for a table that was not. Option (c) would make the attacker's share equal to its
>   share of arrivals, which is large when identities are free.
> - **Status.** Mainnet since 2015 (discv4); discv5 guidance since 2020.

### 4.6.2 Liveness checks on their own schedule

The paper pings an old entry when a newcomer wants its slot. The discv5 rationale warns that this is dangerous:
"liveness checks on bucket members should be performed just when a new node tries to enter the bucket, but doing so
increases the risk of emptying the table through DoS. We therefore recommend to perform liveness checks on a separate
schedule which is independent of incoming requests." An attacker who triggers many checks at a moment when the
victim's connection is overloaded could otherwise make honest entries look dead. In 2020 the discv5 author suggested
that a ping "every 30s or so" is enough. The number of checks an entry has passed doubles as a measure of its age.

### 4.6.3 Refresh lookups

A table also needs new entries, especially near the node itself, where nodes are few and each one matters. Clients
run lookups for their own ID, `lookup(self)`, which finds the node's closest neighbours and announces the node to
them. They also run lookups for random targets, which visit other regions of the key space and fill the far buckets.
After the 2018 eclipse paper, geth made its seeding phase run `lookup(self)` and then lookups for three random
targets before it accepted unsolicited contacts (Section 4.9).

## 4.7 What Ethereum uses the DHT for, and what not

The original Kademlia has four operations: PING, STORE, FIND_NODE and FIND_VALUE. Two of them store and retrieve
(key, value) pairs. Ethereum's discovery has only the first kind. The discv5 rationale says it plainly: "Node
discovery is a Kademlia-inspired system but doesn't store any files, only node information is relayed."

So what does Ethereum use a DHT for? Four things.

1. **Finding random peers.** This is the main use. A node that needs more connections runs a lookup to a random
   target. Every node it meets on the way is a candidate, and the result is 16 nodes near a random point, so a
   random sample of the network. The client's dialer picks connection candidates from this stream. A uniform pick
   from the table itself is a second source; geth 1.9.0 changed its `ReadRandomNodes` to sample uniformly from the
   whole table after the 2019 eclipse paper.
2. **Resolving a node ID.** If you know a node's ID but not its current address, a lookup for that ID finds it. The
   discv4 specification: "To resolve the current record of any node public key, perform a Kademlia lookup".
3. **Enumeration.** Because the tables cover the key space regularly, a crawler can walk the whole network. This is
   how ProbeLab counts nodes, and how researchers measured about 16,500 IP addresses per day in the consensus-layer
   discovery network in May 2024 (Heimbach et al.).
4. **Finding nodes with a property.** A consensus client needs peers on particular attestation subnets; an execution
   client needs peers on the same fork. Today a node finds them by sampling random nodes and filtering on fields of
   their node records (Chapter 18 shows the `attnets` field, Chapter 8 the fork ID). A real search by "topic" was
   designed several times; the latest specification (TopDisc) was merged in June 2026 and is not deployed (Chapter 8).

Marcus et al. made a sharp remark about this in 2018: Ethereum barely uses routing, only to resolve a node ID to an
address, yet the public distance metric that routing needs is what made eclipse attacks cheap. Section 4.9 shows how
this trade-off was handled.

What Ethereum does *not* do with its DHT is store content. Blocks, transactions, blobs and history are not kept "at
the nodes closest to their hash". The one exception is built on top, not inside: the Portal network uses discv5's
generic `TALKREQ` message to run separate content DHTs for history and state (Chapter 12).

> **Design decision: a discovery-only DHT instead of a general-purpose DHT**
>
> - **The question.** Should the DHT that every node runs also store data, or only node records? Asked when devp2p
>   was designed (2014-2015), again when the beacon chain chose its stack (2018-2020), and again when Portal
>   wanted a data DHT (2020-2021).
> - **The options.** (a) Node records only (discv4, discv5). (b) A full DHT with content routing and storage, such as
>   libp2p's Kademlia DHT. (c) A multi-purpose data DHT that every node must serve.
> - **The choice and the reason.** (a). The consensus specification rejects (b) for the beacon network because content
>   routing and storage are "irrelevant in this context" and because a shared discovery network with the execution
>   layer gives an "additive effect on network size". The discv5 author rejected (c) in 2020: "we can't really go
>   ahead and require everyone to participate in a multi-purpose data DHT. The idea behind discovery as a DHT is
>   pretty simple: you run this low-resource thing in the background, find your peers, and in return, you
>   participate in this large network helping everyone else find theirs." Sub-networks can be built on top through
>   `TALKREQ`.
> - **If we had chosen differently.** With (b) or (c), every node would store and serve other people's data, which
>   costs disk and bandwidth that home nodes may not have (constraint 2 of Chapter 1), and the DHT would become a
>   place where attackers can place or withhold content, not only addresses. The storage attacks of S/Kademlia's
>   threat model would all apply. On the other hand, a content DHT would have given history and data-availability
>   sampling a ready home: Portal had to build one separately, and Chapter 23 shows that data-availability designs
>   based on a DHT were studied and lost to subnets.
> - **Status.** Mainnet: discovery-only since 2015 (execution layer) and 2020 (consensus layer).

> **Design decision: a Kademlia-like discovery instead of address gossip or a central server**
>
> - **The question.** How do nodes keep learning about each other after the first contact? Decided in 2014-2015 for
>   devp2p, confirmed for discv5 (designed 2017-2020).
> - **The options.** (a) A central server or tracker. (b) Unstructured address gossip into a local address table, as in
>   Bitcoin. (c) A Kademlia-structured DHT of node records.
> - **The choice and the reason.** (c). The discv4 specification: Kademlia "is an efficient way to organize a
>   distributed index of nodes and yields a topology of low diameter". The discv5 rationale adds that it is "simple
>   and understandable", that the table allows "enumeration and random traversal of the whole network", and that a
>   structured key space gives "regions of address space" that topic discovery needs. It also admits the criticism:
>   "Kademlia is often criticized as a naive design with obvious weaknesses. We believe that most issues with simple
>   Kademlia can be overcome by careful programming."
> - **If we had chosen differently.** With (a), see Section 4.1: one point of failure and of control. With (b), a node
>   could not search for a node ID or a region of the key space, and the network could not be crawled as easily. Its
>   advantage would have been security against predictable placement: Bitcoin's address manager places addresses
>   into buckets with a secret key, so an attacker cannot aim at a victim's buckets. Henningsen et al. recommended in
>   2019 that Ethereum "fade out the structured Kademlia-based discovery for a less structured approach, e.g., the
>   addrman used in Bitcoin". Bitcoin's design has its own eclipse history (Heilman et al. 2015), so (b) is not free of
>   attacks either. The price of (c) was paid in Section 4.9: two published eclipse attacks that needed only two
>   IP addresses each, and repairs that rely on IPv4 addresses being scarce.
> - **Status.** Mainnet: discv4 since July 2015, discv5 on the consensus layer since December 2020 and on by default
>   in the major execution clients by October 2026.

## 4.8 Sybil attacks: when identities are free

A **Sybil attack** is the creation of many identities by one entity, to gain influence in a system that counts
identities. Any system in which "more nodes" means "more say" must ask what one identity costs. In Ethereum's
discovery the answer is: almost nothing. A node ID is the hash of a key pair that anyone can generate.

What can an attacker do with many identities in a discovery network?

- **Fill tables.** Each identity can claim a slot in other nodes' k-buckets.
- **Answer lookups with lies.** A lookup trusts the nodes it asks to return honest neighbours. An attacker's node can
  return only attacker nodes. Henningsen et al. (2019) called these answers **false friends**.
- **Take connection slots.** Discovery results become dial candidates, and attacker nodes can also dial the victim.

### 4.8.1 Many random identities are a weak attack

Kademlia's structure has a pleasant property: if the attacker's IDs are random, the attacker gets what it pays for,
and no more. The experiment gives an attacker a random fraction f of all 10,000 IDs and runs 200 lookups from honest
nodes to random targets:

Table 4.4 - Random Sybils, no mining: attacker share of tables and lookup results (`python run.py sybil`)

```text
    f  table   share in results,  share in results,  P(all 16 results are
       share   attacker honest    attacker lies      attacker, lies)
-----  -----   -----------------  -----------------  --------------------
0.000  0.000               0.000              0.000                 0.000
0.010  0.010               0.008              0.008                 0.000
0.050  0.049               0.045              0.045                 0.000
0.100  0.099               0.102              0.106                 0.005
0.200  0.198               0.200              0.216                 0.020
0.300  0.299               0.302              0.352                 0.070
0.500  0.505               0.507              0.659                 0.315
```

(Columns renamed and narrowed from the original output; values unchanged.)

The attacker's share of tables and results equals its share of IDs. Lying helps little up to f = 0.2, because random
attacker IDs are no closer to the target than honest IDs of the same density. Only with a third to a half of all IDs
do lies lift the attacker's share noticeably: at f = 0.5 its share of results is 0.66, and a third of all lookups
return only attacker nodes. To hold half of the IDs in a 10,000-node network, the attacker must run 10,000 nodes
that answer queries. That is expensive and easy to notice.

The discv5 rationale draws the same conclusion: "For basic node discovery through network enumeration, the 'sybil
attack' poses no significant challenge. Sybils are a serious issue for topic-based service discovery, especially for
topics provided by few participants." The danger is not the number of identities. It is that the attacker can
choose *where* they are. Section 4.9 shows that.

### 4.8.2 How to make identities count less

There are four families of defence, and Ethereum uses some of each except the first.

1. **Make identities expensive.** S/Kademlia (Baumgart and Mies, 2007) requires a node ID to come with the solution of
   a "crypto puzzle": a static puzzle of c1 zero bits that binds the ID to a costly key, and a dynamic puzzle of c2
   zero bits whose difficulty "can be modified or extended over time". Creating an ID costs O(2^c1 + 2^c2) hashes;
   checking it costs O(1).
2. **Bind identities to a scarce resource.** One identity per IP address, per unit of stake, or per certificate from
   an authority. Some other blockchains admit only validators to their validator network (Aptos lists validator
   keys on chain, for example; `sources/notes/p2p-foundations-attacks-alternatives.md`, section 3.17).
3. **Limit what each scarce resource can buy.** Allow many identities, but at most a few per IP subnet in any table.
4. **Judge behaviour.** Score peers on what they deliver and drop the bad ones. Gossipsub does this (Chapter 20), and
   so do geth's newer peer-protection rules (Section 4.9.6).

A worked example shows why option 1 is weaker than it looks. Suppose the puzzle is set so that the home node needs
10 seconds to make one ID, at the 35,000 key generations and hashes per second that Henningsen et al. measured on a
laptop. That is 350,000 hashes, about 2^18. The 2018 attack on geth used 272 crafted IDs (Section 4.9.2). With the
puzzle, those cost an extra

```text
  272 IDs × 2^18 hashes = 272 × 262,144 ≈ 71.3 million hashes
  71.3 million / 35,000 per second ≈ 2,037 s ≈ 34 minutes on one laptop
```

The honest node pays 10 seconds once; the attacker pays about half an hour once, on one laptop, and less with
specialised hardware. A puzzle hard enough to stop the attacker would lock out phones and small devices. That is the
argument the discv5 rationale makes against it (see the decision box).

> **Design decision: node ID = hash of a freely generated public key**
>
> - **The question.** What is a node's identity in discovery, and should creating one cost anything? Fixed in devp2p
>   (2014-2015) and kept in discv5.
> - **The options.** (a) The hash of a static secp256k1 public key, free to create. (b) A proof-of-work identity in the
>   style of S/Kademlia (network-specs issue #122, open since 2019, lists Ethash, Equihash and Cuckoo Cycle). (c) An
>   identity bound to the IP address. (d) Identities signed by an authority, or tied to stake.
> - **The choice and the reason.** (a). One key serves discovery, the encrypted transport and the signed node record,
>   on the same curve as Ethereum accounts, with no authority (Chapter 2). Against (b) the discv5 rationale says:
>   "Nodes on resource-constrained devices such as mobile phones may not be able to solve the computational puzzle in
>   time to join the network. Continuous advances in hashing technology ... show that this way of securing the network
>   requires constant adjustments to thresholds and can never beat determined attackers." It keeps the identity scheme
>   field of the node record as an "escape hatch" to add such constraints later. Against (c), Henningsen et al.
>   note that it would block several honest nodes behind one NAT router. Against (d): most Ethereum nodes are not
>   validators, and validators do not want their IP address linked to their key (Chapter 24).
> - **If we had chosen differently.** With (b) at a difficulty a phone can afford, the 272 IDs of the 2018 attack cost
>   about half an hour more on a laptop (the example above): an annoyance, not a barrier. With (c), every household or
>   office with one public address could run only one node, and an attacker could block a victim by registering
>   identities for the victim's own IP (the discv5 rationale lists this as an attack, 1.2.9). With (d), the network
>   would know which IP belongs to which validator, which is exactly the leak the deanonymisation research exploits.
>   The honest cost of (a) is that Sybil resistance must come from elsewhere: IP-subnet limits in tables, limits on
>   inbound connections, liveness checks, and peer scoring at higher layers.
> - **Status.** Mainnet since 2015, unchanged in 2026. Only the "v4" (secp256k1) identity scheme is deployed.

## 4.9 Eclipse attacks

An **eclipse attack** isolates one victim: the attacker arranges that all of the victim's peers, or all the nodes its
discovery returns, are attacker nodes. The victim then sees only what the attacker shows it. It may receive an old
chain or no new blocks, its own transactions and votes may never leave, and it cannot tell, because every "peer"
agrees. Chapter 24 discusses what an eclipse is worth against a validator. Here we study how it is done through
discovery, and how it was repaired.

The discv5 rationale gives the definition used in Ethereum: "An 'eclipse attack' is usually based on generating sybil
nodes with the goal of polluting the victim node's routing table. Once the table is overtaken, the victim has no way
to find any other nodes but those controlled by the adversary." It adds that a node is "most vulnerable" when it must
re-bootstrap its table, for example after a restart.

An eclipse through discovery has two stages:

```mermaid
flowchart LR
    subgraph S1["stage 1: poison discovery"]
        P1["attacker IDs fill<br/>the victim's table"]
        P2["lookups return<br/>attacker nodes"]
        P1 ~~~ P2
    end
    subgraph S2["stage 2: take the connections"]
        C1["the victim dials attacker<br/>nodes from its table<br/>and lookup results"]
        C2["attacker nodes fill<br/>its inbound slots"]
        C1 ~~~ C2
    end
    S1 --> S2
```

Read it from left to right: stage 1 fills the victim's table, and stage 2 uses that table.

### 4.9.1 Aiming: mining IDs for a victim's buckets

Section 4.4 showed that a table is full only in its far buckets. Near the victim, buckets are nearly empty, because
the network is too small to fill them. Anyone who can produce IDs at those depths can move in without evicting anyone.

How expensive is an ID at depth j? It must share the victim's first j bits and differ in bit j + 1. A random ID does
that with probability 1/2^(j+1). So the attacker generates about 2^(j+1) keys per ID:

```text
  depth  9:  2^10 = 1,024 tries per ID         (bucket 247)
  depth 16:  2^17 = 131,072 tries per ID       (bucket 240)
  16 IDs at depth 16: 16 × 131,072 ≈ 2.1 million tries ≈ 60 s at 35,000/s
```

The experiment fills a warm victim table (one that has seen all 10,000 honest nodes) and counts what is left:

Table 4.5 - Free slots in a warm victim table and the cost of filling them (`python run.py eclipse`, Part 3b,
selected rows, columns narrowed)

```text
depth j  log-dist  honest  free  attacker IDs  hashes    hours at
                                 (cum.)        (cum.)    35,000/s
-------  --------  ------  ----  ------------  --------  --------
      8       248      16     0             0  0.00e+00      0.00
      9       247       5    11            11  1.13e+04      0.00
     10       246       2    14            25  3.99e+04      0.00
     12       244       2    14            52  2.08e+05      0.00
     14       242       0    16            83  9.78e+05      0.01
     16       240       0    16           115  4.12e+06      0.03
     18       238       0    16           147  1.67e+07      0.13
     20       236       0    16           179  6.70e+07      0.53
     24       232       0    16           243  1.07e+09      8.52
     28       228       0    16           307  1.72e+10    136.35
```

Filling every free slot down to depth 16 takes 115 IDs and about 4 million hashes: about 2 minutes on a laptop. Each
further bucket doubles the cost, so depth 24 takes about 8.5 hours. Marcus et al. crafted their 272 IDs "in under 15
minutes on a laptop".

Where do the mined IDs help the attacker? The experiment gives the attacker 16 IDs in each of the victim's 17
farthest buckets (272 IDs, as in the 2018 paper), lets it ping the victim from them, and lets its nodes lie in
lookups using a pool of 65,536 extra IDs:

- **In the table:** 40 % of the warm victim's entries are attacker IDs. A uniform random pick from the table, as in
  geth 1.9.0's `ReadRandomNodes`, hits an attacker 40 % of the time.
- **In `lookup(self)`:** 99 % to 100 % of the results are attacker nodes, because all mined IDs sit near the victim.
- **In random lookups:** only 0.5 % of results, because the mined IDs are never close to a random target.

geth's 17-bucket layout caps the deep part of the table at one bucket of 16. Mining 7 more buckets (24 in total)
raises the attacker's share to 0.575 with 256 buckets, but leaves it at 0.40 with 17.

### 4.9.2 The 2018 attack on geth

Yuval Marcus, Ethan Heilman and Sharon Goldberg disclosed their attacks to the Ethereum bug bounty on 9 January 2018
(ePrint 2018/236). Their target was geth before version 1.8.0. Its weaknesses, in their words and numbers:

- "an unlimited number of nodes, each with a different node ID, can be run on a single machine that has a single IP
  address", and generating an ID takes seconds;
- "the mapping from node IDs to buckets in the table is public", inherited from Kademlia;
- of `maxpeers` = 25 connections, a node dialled at most 13 itself, and "there was no limit on the number of
  unsolicited incoming TCP connections, other than maxpeers".

They used **two hosts with one IP address each** and three attacks:

1. **Connection monopolisation.** After the victim restarts, fill all its connection slots with incoming attacker
   connections before honest nodes reconnect.
2. **Table poisoning.** Craft 17 × 16 = 272 IDs for the victim's buckets, ping the victim from them so that they enter
   its table, keep them fresh, and wait for a restart. The victim's outbound dials then go to the attacker.
3. **Time manipulation.** discv4 packets carry an expiration time and are rejected when more than 20 s old. Push the
   victim's clock forward (for example through its time server) and it rejects every honest reply; honest nodes then
   forget it.

The paper proposed seven countermeasures. Their fate shows the design trade-offs:

Table 4.6 - Countermeasures of Marcus et al. (2018) and what geth did
(`sources/notes/p2p-foundations-attacks-alternatives.md`, section 3.7)

| No. | Countermeasure | Status |
|---|---|---|
| CM1 | Limit unsolicited inbound connections | Shipped in geth 1.8.0 (February 2018) |
| CM2 | One-to-one mapping between IP and node ID | Not as proposed; instead at most 2 nodes per /24 subnet per bucket and 10 per table |
| CM3 | Secret, salted mapping of IDs to buckets | Not implemented: would remove the public distance metric |
| CM4 | Non-public `lookup(self)` | Not implemented, same reason |
| CM5 | Always seed the table from the database | Shipped in 1.8.0 |
| CM6 | No bonding on unsolicited pings until `lookup(self)` finishes; three random lookups during seeding | Shipped in 1.8.0 |
| CM7 | Nonces instead of timestamps | Realised later in discv5, which does not depend on the clock |

Geth 1.8.0 also reduced the table from 256 buckets to 17. A **/24 subnet** here means all IPv4 addresses that share
their first 24 bits, such as 203.0.113.0 to 203.0.113.255; a single hosting customer often gets addresses from only
one or two of them.

How much does each repair help? The experiment restarts a victim in the 10,000-node network against an attacker with
2 /24 subnets, 272 mined IDs and a pool of 65,536 IDs for lying, and tries the table-side countermeasures one by one
and together. Each row is the mean of 10 victims × 20 random lookups.

Table 4.7 - Restarting victim, table measured right after seeding (`python run.py eclipse`, Part 3c, columns
narrowed)

```text
countermeasures             entries  attacker  table  lookup  P(lookup all
                                               share  share   attacker)
--------------------------  -------  --------  -----  ------  ------------
none                          272.6     272.6  1.000   1.000         1.000
only keep-old                 272.6     268.6  0.985   0.993         0.955
only seed-first               272.1     272    1.000   1.000         1.000
only /24 limits (2 and 10)     24.7      20    0.815   0.981         0.935
only 17 buckets               272       272    1.000   1.000         1.000
keep-old + seed + /24          73.7      20    0.275   0.385         0.360
all four (geth 1.8.0-like)     73.7      20    0.275   0.385         0.360
```

Read it row by row.

- **No countermeasures.** Two IP addresses and 2 minutes of mining give the attacker the whole table, and every
  lookup returns only attacker nodes. This reproduces, in simplified form, the "owning the table" attack on pre-1.8
  geth.
- **No single countermeasure helps.** Keep-old alone protects whoever arrived first, and after a restart that is the
  attacker. Seed-first alone lets honest nodes in first, but the experiment combines it with naive eviction, so the
  attacker's later pings push them out. The /24 limits alone cap the attacker at 20 entries (2 subnets × 10), but
  the seeding lookups are already poisoned, so the victim finds almost no honest nodes: 94 % of its lookups still
  return only attacker nodes. 17 buckets alone change nothing against an attacker who mines only 17 buckets.
- **Together they work, partly.** Honest nodes get in first (seed-first), stay (keep-old), and the attacker is capped
  (/24 limits). The attacker's table share falls to 27.5 %, and to 24.9 % after 30 further refresh lookups.
- **Lookups stay poisoned.** Even with all four, 36 % of random lookups (29.5 % after the refresh lookups) return
  *only* attacker nodes.

The last point is the important one. The table limit caps how many attacker *entries* the victim stores. It does
not stop a lookup from following lying answers. As soon as one attacker node is among the first nodes asked, it
answers with pool IDs that are closer to the target than any honest node, and from then on only attacker IDs are
asked. The pool has 65,536 IDs against 10,000 honest nodes, so the closest pool ID is about
log₂(65,536 / 10,000) = log₂ 6.55 ≈ 2.7 prefix bits closer to a random target than the closest honest node.

> **Example.** Why does the /24 limit allow exactly 20 attacker entries? The limit is 10 entries per /24 subnet per
> table (and 2 per bucket). The attacker has 2 subnets: 2 × 10 = 20. With 8 subnets the limit allows 80, and in an
> extra run of the experiment the attacker's table share rose from 0.249 to 0.591. The defence rests on the attacker
> having few subnets.

### 4.9.3 Why not hide the placement?

Countermeasures CM3 and CM4 would have removed the attacker's aim. With a secret, salted mapping, a node would place
an ID into bucket `logdist(s1, SHA3(n, s2))` with secrets s1 and s2 known only to itself, so an attacker could not
compute which bucket its ID would land in. Bitcoin's address manager works this way.

> **Design decision: keep Kademlia's public distance metric after the 2018 eclipse attack**
>
> - **The question.** After Marcus et al., should geth make its bucket placement secret (CM3) and hide its own lookup
>   target (CM4)? Decided for geth 1.8.0 in early 2018.
> - **The options.** (a) Keep the public XOR placement and add limits. (b) Secret, salted placement as in Bitcoin's
>   address manager. (c) Abandon structured discovery for address gossip (what Henningsen et al. recommended in 2019).
> - **The choice and the reason.** (a). The paper reports that the developers "decided to preserve this feature"
>   because CM3 and CM4 "eliminate the public distance metric that Kademlia leverages", which they wanted to keep
>   available for future versions of the protocol. A table with secret placement can no longer answer FINDNODE in a
>   way that makes lookups converge: the table of node A would no longer be organised around A's ID in the shared
>   key space.
> - **If we had chosen differently.** With (b), mined IDs would lose their aim: an attacker would have to generate IDs
>   at random and would get the fair share of Table 4.4, not the 40 % to 100 % of Sections 4.9.1 and 4.9.2. But
>   lookups, enumeration and resolving a node ID would stop working through that table, and later features that use
>   the key space (subnet search by node ID, topic discovery, Portal) would have had no base. With (c), the same, plus
>   the separate eclipse history of address gossip.
> - **Status.** Mainnet: public metric kept since 2018 and in discv5.

### 4.9.4 The 2019 "False Friends" attack

Henningsen, Teunis, Florian and Scheuermann attacked the repaired geth (version 1.8.20) in 2019 (arXiv 1908.10141).
They needed "only ... two IP addresses from distinct /24 subnets", exactly what the per-subnet limits allow. They placed
one Sybil per bucket with an activity pattern that geth's random node selection favoured, and pre-computed 5 × 10^6
IDs in 2.5 minutes on four threads, so that their nodes always returned the closest IDs during lookups and filled the
lookup buffer. They did not even need the victim to restart, because "95 % of connections longer than 60 s were
shorter than 5.5 d": peers come and go, and each departure is a chance. Against restarted victims, 45 of 50 attacks
succeeded within 24 hours, and three quarters of the successes "completed in just over 60 min". They also attacked a
victim that had run undisturbed for 72 hours, without restarting it. The eclipse succeeded after 4.765 days. In two
further runs, the victim was left with only one honest connection after 4.875 and 9.5 days.

Geth 1.9.0 (2019) answered with:

- **More connections:** the default peer count went from 25 to 50; one third are dialled by the node itself, so
  outbound connections went from 8 to 16.
- **Uniform selection:** `ReadRandomNodes` now samples uniformly from the whole table.
- **Inbound throttle:** a second connection attempt from the same IP must wait 30 s.

The lookup buffer was not changed. The authors also recommended subnet limits on inbound connections and static,
trusted peers for high-value nodes.

What would protect lookups themselves? Two ideas exist. **Disjoint-path lookups**, from S/Kademlia, run d parallel
lookups that share no intermediate nodes, so that a lookup succeeds if at least one path avoids the attacker; the cost
grows linearly with d. In a 2020 specification discussion (network-specs issue #141), the discv5 author agreed that
implementations "should" do lookups over disjoint paths. The current discv5 theory document is weaker: it says only that
the lookup "may be adapted" to use disjoint paths. The research notes do not record which clients do this. The second
idea is discv5's FINDNODE by distance (Section 4.5.4), which stops a liar from returning arbitrary "close" IDs, because
the asker can check each returned ID against the requested distance. Neither is modelled in the experiment.

### 4.9.5 The 2026 attack: discovery, DNS list and slots together

Shi et al. published "Eclipse Attacks on Ethereum's Peer-to-Peer Network" in January 2026 (WWW 2026, arXiv
2601.16560). It is the first end-to-end eclipse of post-Merge execution-layer nodes. Their attack isolates a node on
restart in three stages: "(i) poisoning the node's discovery table via unsolicited messages, (ii) infiltrating
Ethereum's DNS-based peerlist by identifying and manipulating the official DNS crawler, and (iii) hijacking idle
incoming connection slots across the network to block benign connections." The DNS poisoning needed "only 28 IP
addresses over 100 days". Slot hijacking raised the success of redirecting outgoing connections "from 45% to 95%". The
authors tested on Sepolia and measured mainnet, and they disclosed their findings to the Ethereum security team.

Stage (iii) is new. The attacker does not only attack the victim. It occupies free inbound slots on *other* nodes, so
that when the victim dials honest nodes, they have no room for it, and only the attacker's nodes accept.

### 4.9.6 Repairs since 2025

Geth's newest defences act on connections, not on the table. Since 2025 it periodically drops a random peer when a
pool of connections is full (**induced churn**, PR #31476), so that slots open up and the peer set does not freeze
into whatever an attacker achieved once. Since version 1.17.5 (September 2026) a mechanism called **CHAMP** protects
the most useful peers from this churn, measured in independent dimensions such as which peer first delivered
transactions that were later included in blocks, while at least 70 % of each pool keeps churning. Chapter 24 places
these in the wider attack picture.

> **Common mistake.** "The experiment shows that geth can be eclipsed 36 % of the time." It does not. The simulation
> has no transport layer: being in a table or a lookup result is not the same as being connected. The column
> "P(lookup all attacker)" measures dial candidates, not successful eclipses. The model also leaves out geth's
> inbound and outbound slot split, its inbound throttle, the dialer, revalidation, the replacement of dead entries,
> the 2025-2026 defences, the clock attack, DNS lists, and discv5's handshake. It explains a mechanism (table limits
> without lookup protection); it does not predict success rates. The measured results are those of the papers: two
> IP addresses for Marcus et al., 45 of 50 restarted victims for Henningsen et al., and end-to-end eclipses after the
> Merge for Shi et al.

> **Design decision: limit entries per IP subnet instead of binding one key to one IP**
>
> - **The question.** How can a node stop one attacker from holding many table entries, when IDs are free? Decided
>   for geth 1.8.0 (2018) and written into the discv5 guidance.
> - **The options.** (a) One node ID per IP address (CM2 as proposed). (b) Limits per /24 subnet: 2 per bucket, 10 per
>   table. (c) Proof-of-work IDs. (d) No limit, rely on keep-old.
> - **The choice and the reason.** (b). The discv5 rationale: these limits "significantly increase the number of hosts
>   an attacker must control to overtake the routing table. Such limits are effective because IPv4 addresses are a
>   scarce resource. Subnetwork-based limits remain effective even as IPv6 adoption progresses." Option (a) was
>   rejected because it blocks honest nodes that share one address behind a NAT router (Henningsen et al.), and the
>   discv5 rationale warns that a global limit of IDs per IP "is an attack vector": an attacker can register many IDs
>   for a victim's IP and keep the real node out.
> - **If we had chosen differently.** With (a), a household or office with two nodes behind one router would lose one
>   of them, and the attack of rationale item 1.2.9 would be possible. With (d), Table 4.7 shows the result: the whole
>   table for two IP addresses. With (b), the attacker needs more subnets, not more machines: 2 subnets give it 20 table
>   entries, 8 give it 80. The limit does nothing against lying in lookups (36 % of lookups fully poisoned in the
>   experiment) and was defeated in 2019 with exactly two /24 subnets. Its strength depends on how cheap /24 subnets
>   are for an attacker, which the specification cannot control.
> - **Status.** Mainnet: in geth since 1.8.0 (February 2018); recommended in the discv5 rationale.

## 4.10 NAT and reachability

Everything so far assumed that any node can send a packet to any other node. For the home node in Lisbon that is
only half true.

### 4.10.1 What a NAT does

The home router performs **network address translation (NAT)**. The computers at home have private addresses (such
as 192.168.1.20) that are not reachable from the Internet. When the node sends a packet out, the router replaces the
private source address and port with its own public address and a port it chooses, and remembers this **mapping**.
Replies that come back to that public port are forwarded inside. A packet that arrives from outside on a port with
no mapping is dropped.

```mermaid
sequenceDiagram
    participant H as home node
    participant R as router
    participant F as Frankfurt
    participant T as Tokyo
    H->>R: from 192.168.1.20:30303
    R->>F: from 198.51.100.7:40001
    Note over R: mapping kept for a while
    F-->>R: to 198.51.100.7:40001
    R-->>H: forwarded (allowed)
    T-xR: to 198.51.100.7:30303
    Note over R: dropped (no mapping)
```

The router rewrites the source of the outgoing packet and keeps the mapping. The reply from Frankfurt (dashed)
matches it and is let in. The packet from Tokyo arrives on a port without a mapping, so the router drops it (the cross).

For discovery this has three consequences.

1. **Other nodes cannot start a conversation with the home node.** It can dial out, but it cannot be dialled. It
   still uses the network, but it adds no inbound capacity.
2. **The node does not know its own public address.** It must learn it from others. In discovery, the reply to a ping
   tells the sender at which address and port it was seen. Lighthouse, for example, takes the majority of these
   reports over a moving window of 10 peers; a single report could be a lie.
3. **A node record with the private address is useless**, and one with the public address is useful only if inbound
   packets get through.

How strict a router is varies. The discv5 rationale explains why discovery runs over UDP partly for this reason: "UDP
is fundamentally easier to work with when it comes to NAT traversal. No explicit hole-punching is required if the NAT
setup is capable of full-cone translation, i.e. a single packet sent to any other node establishes a port mapping
which allows packets from others to reach the node behind NAT." A **full-cone NAT** is one that forwards packets from
any outside host once a mapping exists. Stricter routers forward only replies from the host the node contacted, and
then the mapping helps only that host. A client developer noted in 2022 that routers keep UDP state for about 30 s,
so a node must keep sending to keep its mapping open.

### 4.10.2 What Ethereum does about it

Clients can ask the router to open a port with the UPnP or NAT-PMP protocols (geth's `--nat` flag), or the owner can
forward the port by hand. Beyond that, Ethereum's protocols do little:

- The consensus specification requires that "All listening endpoints must be publicly dialable, and thus not rely on
  libp2p circuit relay, AutoNAT, or AutoRelay facilities". Nodes behind NAT "MUST have their infrastructure configured
  to enable inbound traffic". In practice many do not, and work outbound-only.
- Hole punching for discv5 (a third node helps two NATed nodes open mappings to each other at the same moment) was
  proposed and kept in the discv5 v5.2 branch, but is not in the main specification as of December 2026.

The effect is measurable. In May 2024 Heimbach et al. crawled the consensus-layer discovery network and found an
average of 16,500 IP addresses per day, but only about 8,100 per day that answered their pings (8,941 over three
days). Their reachability test used discovery pings, and some nodes do not answer pings sent to an outdated record,
so the true share may be a little higher. Still, roughly half of the nodes that discovery returns cannot be dialled.

Reachability ties back to eclipse. A node that cannot accept inbound connections has only the peers it dials, and it
dials only what discovery gives it. So for the home node, the quality of its discovery results is the quality of its
peer set. The reachable nodes, often in data centres like the Frankfurt node, carry everybody's inbound connections.
Chapter 6 explains NAT traversal techniques in practice, and Chapter 18 the reachability rules of consensus clients.

## 4.11 From theory to Ethereum's protocols

This chapter used Ethereum's protocols only as examples. Each has its own chapter.

Table 4.8 - Where the ideas of this chapter appear in Ethereum

| Idea of this chapter | Ethereum mechanism | Status (December 2026) | Full treatment |
|---|---|---|---|
| Kademlia table and lookup, target in FINDNODE | discv4 (UDP, signed packets, endpoint proof) | Mainnet since 2015; being phased out on the execution layer | Chapter 8 |
| Signed node record with address and properties | Ethereum Node Record (ENR), at most 300 bytes | Mainnet | Chapter 8 |
| Signed list for bootstrapping | DNS discovery (EIP-1459) | Mainnet in most execution clients | Chapter 8 |
| FINDNODE by distance, encrypted sessions, no clock | discv5 v5.1 | Mainnet on both layers | Chapters 8 and 18 |
| Finding peers with a property | ENR fields (`attnets`, `syncnets`, `cgc`, fork ID); TopDisc | Fields: Mainnet; TopDisc: Specified (June 2026) | Chapters 8 and 18 |
| Peer selection and slot limits | client dialers, induced churn, CHAMP | Mainnet in geth | Chapters 11 and 24 |
| Static bootnodes only | lean consensus devnets | Devnet | Chapter 30 |

In one sentence each: **discv4** is Kademlia over UDP with a signature on every packet; the **ENR** is the signed,
size-limited record that every discovery protocol passes around; **DNS discovery** is the signed list of Section 4.2;
**discv5** is Kademlia with a handshake, encrypted sessions and FINDNODE by distance, used by consensus clients since
the beacon chain started in December 2020 and turned on by default in the major execution clients by October 2026.

## 4.12 What changes in the post-quantum era

Discovery depends on elliptic curves in two places: node identity and record signatures. The Kademlia geometry
itself does not.

**What survives.** The node ID is a Keccak-256 hash, and the distance is XOR over hashes. A quantum computer running
Grover's algorithm does not make a 256-bit hash weak enough to matter here. Tables, lookups and the arithmetic of this
chapter stay as they are.

**What breaks.** A quantum computer running Shor's algorithm can compute a secp256k1 private key from its public key,
and every node publishes its public key in its record. Such an attacker could therefore impersonate *any chosen
node*, not only create new ones: forge its records, answer for it in discovery, and pass its handshakes
(`sources/notes/el-networking.md`, section 3.17). It could also forge the signature on a DNS list for any operator key
and feed new nodes a list of its choice. That is the eclipse of Section 4.2 without the 100 days of crawler
manipulation. The discv5 handshake uses elliptic-curve Diffie-Hellman and is not forward-secure, so recorded discovery
traffic could also be decrypted later.

**Why the repair is hard.** The ENR is limited to 300 bytes. Post-quantum signatures are much larger. An XMSS signature
is 2,536 bytes in the lean consensus specification and about 1.2 KB in the variant that runs on the lean devnets. In the
`pq` branch of the consensus specifications it is 2,264 bytes since 15 December 2026 (leanXMSS, under audit). A record
signed with Falcon-512 would be about 1.4 KB, according to a 2025 analysis on the PSE blog. Such records would not fit
in one discovery packet of at most 1,280 bytes, and a NODES answer with 16 records would need many packets. The ENR
identity-scheme field is the designed upgrade path. On 20 November 2026 Felix Lange proposed a way to use it
(network-specs issue #294): drop the signature from the record, keep only a 32-byte hash of a post-quantum public key,
and replace discv5's transport with QUIC and TLS. It is an open proposal; Section 8.12 gives it.

**A proposal that connects to this chapter.** The Tectonic proposal for a post-quantum RLPx handshake (ethresear.ch,
March 2026) removes signatures from execution-layer discovery altogether. Identity is bound to a key-encapsulation
key, and discovery packets carry only hash commitments, so "Anyone can forge a discovery packet claiming any nodeId".
The authors accept this because the transport handshake checks identity anyway, and because keys are free to
generate anyway. That is the lesson of Section 4.8 used as an argument: if identities cost nothing, authenticating
them in discovery buys less than it seems. Its status is **Proposed**. Chapter 25 maps the quantum threat, and
Chapter 38 treats node identity and secure channels after elliptic curves.

## Summary

- A node needs a first contact; Ethereum uses hard-coded bootnodes plus, on the execution layer, signed DNS lists,
  and both move trust to their operators: the DNS list was poisoned through its crawler with 28 IP addresses in 2026.
- Unstructured address gossip is simple and hides placement, but cannot search; a structured overlay such as Kademlia
  can search and enumerate the whole network in about log₂ n steps, at the price of predictable placement.
- In Kademlia, distance is the XOR of two IDs, so IDs are close when they share a long prefix; each node keeps k = 16
  contacts per log-distance, which gives a table that is coarse far away and fine nearby.
- A routing table in a 10,000-node network holds only about 160 entries in about 14 non-empty buckets, and grows by
  about 16 entries each time the network doubles.
- A lookup finds the closest node in about 1.5 hops at 10,000 nodes, but needs about 7 rounds and 19 messages, because
  the stop rule asks all 16 closest candidates, 3 at a time.
- Kademlia keeps old live entries because long-running nodes tend to stay online and because new identities then
  cannot flush a table; after a restart the same rule protects an attacker who arrived first.
- Ethereum's DHT stores only node records; it is used to find random peers, to resolve node IDs, to crawl, and to find
  peers with properties by filtering records.
- Node IDs are free, so Sybil resistance comes from IP-subnet limits, inbound limits, liveness checks and scoring;
  proof-of-work IDs were rejected because a puzzle that a phone can solve costs an attacker minutes.
- Random Sybil IDs gain only their fair share, but mined IDs aimed at a victim's empty buckets cost minutes and gave
  two-IP eclipse attacks on geth in 2018 and 2019; table limits help only in combination, and lying lookup answers
  remain the open weakness.
- About half of the nodes seen in consensus-layer discovery cannot accept inbound connections, so their peers come
  only from discovery, and reachable nodes carry the inbound load.

## Check yourself

1. Why does Ethereum not run one public server that hands out random peer lists, if bootnodes are trusted anyway?
2. Compute the XOR distance and the log-distance between `101100` and `100111`. Which bucket of `101100` does
   `100111` belong to?
3. In a network of 100,000 nodes, at which depth does a bucket stop being full on average? Show the arithmetic.
4. A lookup with k = 16 and α = 4 has found the 16 closest nodes after the first round. What is the minimum number of
   rounds before it stops, and why?
5. Why did lookups under 25 % churn become exact again when responders left dead entries out of their answers?
6. An attacker controls 5 % of random node IDs. Why is this a weak attack, and what would make it strong?
7. How many key generations does an attacker expect to need for 16 IDs at depth 12 of a victim's table? How long is
   that at 35,000 per second?
8. Why did the /24 limit alone not protect a restarting victim in the experiment, although it capped the attacker at
   20 table entries?
9. What would break if Ethereum adopted a secret, salted bucket mapping (CM3) in its discovery tables?
10. Why is an outbound-only home node more exposed to discovery poisoning than a reachable data-centre node?

### Answers

1. A server would choose every node's peers for its whole life, so one compromise or one block would affect every
   node; bootnodes are used only for the first contact, there are several of them, and after that a node learns from
   the nodes it meets and from its stored database.
2. `101100 XOR 100111 = 001011` = 11; its bit length is 4, so the log-distance is 4 and the node goes into bucket 4
   (the two IDs share the prefix `10`).
3. Full while 100,000 / 2^(j+1) ≥ 16, so j ≤ log₂(100,000 / 32) = log₂ 3,125 ≈ 11.6: buckets are full to about depth
   11 and start to empty at depth 12 (Table 4.1's run had 12 full buckets).
4. ⌈16 / 4⌉ = 4 rounds: the stop rule requires answers from all 16 closest candidates, and only 4 are asked per round,
   even though no new node is found after the first round.
5. Every responder returned the same 16 closest entries, a quarter of them dead, so live nodes ranked directly below
   were in nobody's answer; without dead entries those live nodes appear in the answers and the result set is complete.
6. Random IDs are spread over the whole key space, so they get about 5 % of table slots and results and are no closer
   to any target than honest IDs; the attack becomes strong when the attacker aims IDs at one victim's empty buckets
   or at one target, and lies in lookups.
7. Each ID needs about 2^(12+1) = 8,192 tries; 16 × 8,192 = 131,072 tries; 131,072 / 35,000 ≈ 3.7 s.
8. The victim's seeding lookups were already poisoned by lying answers, so it found almost no honest nodes to fill the
   rest of its table; 20 attacker entries were still 81.5 % of a nearly empty table, and 94 % of lookups returned only
   attacker nodes.
9. A table would no longer be organised around the node's own position in the shared key space, so it could not
   answer FINDNODE in a way that makes lookups converge; resolving a node ID, crawling and every feature built on the
   key space would stop working through that table.
10. It has no inbound connections, so all its peers come from its own dials, and all its dial candidates come from
    discovery; a reachable node also receives connections from honest nodes that found it independently.

## Terms introduced

- **Overlay** - the logical graph of which nodes know or connect to which, built on top of the Internet.
- **Underlay** - the physical network (IP routing) that carries the overlay's packets.
- **Bootstrap node (bootnode)** - a well-known node whose address and key are built into the client, used for the
  first contact.
- **DNS discovery** - signed lists of node records published as DNS text records (EIP-1459), used as a second
  bootstrapping source.
- **Unstructured overlay** - an overlay in which nodes connect to more or less random others, with no rule about who
  must know whom.
- **Address gossip** - learning peer addresses from addresses that peers send, as in Bitcoin's `addr` messages.
- **Address manager** - Bitcoin's local table of known addresses, with secret-keyed placement into buckets.
- **Structured overlay** - an overlay in which a node's identifier determines which other nodes it must know.
- **Distributed hash table (DHT)** - a structured overlay in which any key can be located in about log₂ n steps.
- **Node ID** - a node's position in the key space; in Ethereum a 256-bit Keccak-256 hash of its public key (the discv4
  specification calls the 64-byte public key itself the node ID and hashes it only to measure distance: Table 45.15).
- **XOR distance** - the distance between two IDs, their bitwise exclusive OR read as an integer.
- **Log-distance** - the bit length of the XOR distance; it numbers the bucket a node belongs to.
- **Depth** - 256 minus the log-distance, counting buckets from the far half of the key space.
- **k-bucket** - a list of at most k contacts at one log-distance, ordered by when they were last seen.
- **Lookup** - the iterative search for the k nodes closest to a target ID.
- **FINDNODE** - the request "send me the nodes you know closest to this target" (or, in discv5, at these distances).
- **α (alpha)** - the number of FINDNODE requests a lookup keeps in flight at once.
- **Keep-old** - the Kademlia rule that a live old entry is never evicted in favour of a new node.
- **Sybil attack** - creating many identities to gain influence in a system that counts identities.
- **False friends** - lookup answers from attacker nodes that contain only attacker nodes.
- **Eclipse attack** - arranging that all of a victim's peers or discovery results are attacker nodes.
- **Crypto puzzle** - proof of work required to create a node ID, as proposed in S/Kademlia.
- **Disjoint-path lookup** - parallel lookups that share no intermediate nodes, so one honest path suffices.
- **/24 subnet limit** - at most 2 table entries per /24 IPv4 subnet per bucket and 10 per table.
- **Induced churn** - deliberately dropping a random peer from a full pool to keep slots open and the peer set random.
- **CHAMP** - geth's protection of the most useful peers from induced churn, measured in independent dimensions.
- **Network address translation (NAT)** - a router function that maps private addresses to a public one and drops
  unsolicited inbound packets.
- **Full-cone NAT** - a NAT that forwards packets from any outside host once a mapping exists.

## Sources and further reading

Primary sources:

- Maymounkov and Mazières, "Kademlia: A Peer-to-peer Information System Based on the XOR Metric", IPTPS 2002,
  <https://www.scs.stanford.edu/~dm/home/papers/kpos.pdf> - the XOR metric, k-buckets, keep-old and the lookup.
- Baumgart and Mies, "S/Kademlia: A Practicable Approach Towards Secure Key-Based Routing", 2007,
  <https://telematics.tm.kit.edu/publications/Files/267/SKademlia_2007.pdf> - crypto puzzles and disjoint lookups.
- Network specifications (formerly devp2p), <https://github.com/ethereum/network-specs> - in `discovery/`:
  `discv4/discv4.md` (table, lookup), `discv5/discv5-theory.md` and `discv5/discv5-rationale.md` (why Kademlia, why
  UDP, Sybil and eclipse guidance), `dnsdisc.md`.
- EIP-1459, Node Discovery via DNS, <https://eips.ethereum.org/EIPS/eip-1459> - the signed DNS lists.
- EIP-778, Ethereum Node Records, <https://eips.ethereum.org/EIPS/eip-778> - the record and its 300-byte limit.
- consensus-specs, `specs/phase0/p2p-interface.md`, <https://github.com/ethereum/consensus-specs> - why discv5 and
  not the libp2p DHT; the "publicly dialable" rule.
- Marcus, Heilman and Goldberg, "Low-Resource Eclipse Attacks on Ethereum's Peer-to-Peer Network", 2018,
  <https://eprint.iacr.org/2018/236> - the 2018 attacks and countermeasures CM1-CM7.
- Henningsen, Teunis, Florian and Scheuermann, "Eclipsing Ethereum Peers with False Friends", 2019,
  <https://arxiv.org/abs/1908.10141> - the two-subnet attack on geth 1.8 and the 1.9.0 fixes.
- Shi et al., "Eclipse Attacks on Ethereum's Peer-to-Peer Network", WWW 2026, <https://arxiv.org/abs/2601.16560> -
  discovery poisoning, DNS list poisoning and slot hijacking after the Merge.
- Heilman, Kendler, Zohar and Goldberg, "Eclipse Attacks on Bitcoin's Peer-to-Peer Network", USENIX Security 2015,
  <https://www.usenix.org/system/files/conference/usenixsecurity15/sec15-paper-heilman.pdf> - the address-manager
  attacks and repairs.
- Heimbach et al., "Deanonymizing Ethereum Validators: The P2P Network Has a Privacy Issue",
  <https://arxiv.org/abs/2409.04366> - the 2024 crawl numbers used in Sections 4.7 and 4.10.

Forum posts, measurements and experiments:

- Santos and Ferrin, "Post-quantum RLPx handshake using signature-free KEM-based authentication", ethresear.ch,
  <https://ethresear.ch/t/post-quantum-rlpx-handshake-using-signature-free-kem-based-authentication/24413> - the
  Tectonic proposal of Section 4.12.
- ProbeLab, Ethereum network overview, <https://probelab.io/ethereum/> - the node counts of 17 November 2026.
- `experiments/kademlia-sim/` in this repository - all tables marked `python run.py ...`; read its README for what the
  model leaves out.
