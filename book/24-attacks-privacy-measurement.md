# Chapter 24. Attacks, privacy and measurement

> **In one paragraph.** Chapters 17 to 23 described the consensus-layer network as its designers meant it to work,
> and Part II did the same for the execution layer. This chapter looks at both networks from two other seats: the
> attacker's and the measurer's. We sort attacks by what the attacker wants (isolate a node, silence or delay one
> kind of message, exhaust a node's resources, learn who a validator or a transaction sender is) and, for each goal,
> ask how the attack works, what it costs, what defence shipped and what is still open. Then we ask how anybody knows
> how big the network is, where its nodes are and how fast a block travels. After this chapter you can judge a new
> proposal by its attack surface and read a measurement study critically. Part V then adds a quantum attacker.

**You need:** Chapter 4 (Sybil and eclipse attacks on discovery), Chapter 9 (RLPx), Chapter 11 (the transaction
pool), Chapter 16 (the slot as a schedule), Chapter 17 (libp2p), Chapter 19 (the gossipsub mesh), Chapter 21
(attestation subnets and the backbone).  **You will meet again:** Chapter 20 (peer scoring in full), Chapter 25 (the
quantum threat), Chapter 32 (ethp2p and its privacy layer), Chapters 35 and 36 (two simulation studies), Chapter 38
(node identity after elliptic curves), Chapter 43 (open problems).

## 24.1 Mallory's budget

Every earlier chapter had one sentence of the form "Mallory could do X, so the protocol does Y". This chapter
collects those sentences and asks a harder question: what does Mallory get for her money?

Start from the four constraints of the book. Membership is permissionless, so anybody can run as many nodes as she
likes. Home nodes matter, so the protocol cannot assume that honest nodes have more bandwidth than attackers. Many
clients must implement every rule, so defences must be simple to specify. And adversaries have money, so every
message type is an attack surface. Put together: Ethereum's networks assume that some peers are hostile, and that
the hostile peers cannot be recognised by who they are, only by what they do.

What Mallory can buy is easy to list:

- **Identities.** A node ID is the hash of a freely generated key. Millions cost minutes of CPU time (Chapter 4).
- **IP addresses.** Each costs money, and addresses in different /24 subnets cost more. Many defences count IP
  addresses because they are the scarce resource.
- **Machines and bandwidth.** A rented server in a data centre has more upload than the home node in Lisbon.
- **Patience.** Several attacks below take days or months of preparation.

What Mallory cannot buy, as long as elliptic curves hold, is a valid signature from a key she does not own. A forged
block, a forged vote or a forged node record fails validation. So almost every network attack is about *where*
messages go and *when* they arrive, not about their content. In December 2026 the developers stopped relying on this
condition in one place: section 24.4.6 shows what a single forged signature could do there.

A defence is good when it makes the attack cost at least as much as the damage. A consensus-client developer put the
principle in one sentence in 2019: "you want the cost for a potential attacker to be at least as high as that on the
node". Keep this rule in mind; we will apply it to every attack.

Mallory has four goals. Table 24.1 places them on the two networks.

Table 24.1 - Attacker goals and where they apply

| Goal | Execution layer (devp2p) | Consensus layer (libp2p) | Section |
|---|---|---|---|
| Isolate a node (eclipse) | discv4/discv5 table, DNS lists, connection slots | discv5 table, gossip mesh, peer slots | 24.2 |
| Silence or delay one message type | withhold transactions or blob cells | drop or delay blocks, votes, columns in the mesh | 24.3 |
| Exhaust a node's resources | transaction pool, `eth` requests | gossip validation, request/response | 24.4 |
| Learn who someone is | transaction sender | validator behind a node | 24.5, 24.6 |

The goals combine. The most dangerous attack on Ethereum's consensus is a chain of three: *learn* which node runs
the proposer of slot N, then *exhaust* that node during slot N, so that its block is late or missing. Repeat for slot
N + 1, N + 2, and so on. We will meet this chain several times.

## 24.2 Goal 1: isolate a node

### 24.2.1 What an eclipse buys

An **eclipse attack** gives the victim only peers that the attacker controls. Chapter 4 explained how this is done
through the discovery table. Here we ask what it is worth, layer by layer.

An eclipsed execution node sees only the transactions and blocks that Mallory chooses to forward. It cannot be fed a
false chain: since the Merge, the head comes from the consensus layer, and blocks carry the proposer's signature. But
Mallory can hide transactions from it, or show it transactions that never reach anybody else. Against a builder, this
distorts which transactions it can include.

An eclipsed beacon node is worth more if it runs validators. Mallory can delay the blocks that the victim sees, so the
victim's attestations vote for an old head and lose rewards. She can drop the victim's own messages, so its votes and
its block never reach the rest of the network. In data availability, she can serve the victim only some of the data
it needs. The sparse blobpool discussion of 2026 names this case directly: an attacker can "act normally to eclipse a
node then not serve more than 50 percent of a blob to block" data availability (a comment on Ethereum Magicians,
2026-01-13).

An eclipse does not break safety on its own: an isolated node cannot be made to accept an invalid block. It breaks
liveness for that node and, through it, rewards and the timeliness of the chain.

### 24.2.2 The discovery table: three attacks, three costs

Chapter 4 told the three attacks in detail. Table 24.2 lists what each cost and what changed afterwards.

Table 24.2 - Eclipse attacks on Ethereum's discovery, cost and repair

| Attack (year) | Target | Attacker resources | Result | Repair |
|---|---|---|---|---|
| Marcus, Heilman, Goldberg (2018) | geth before 1.8.0 | 2 hosts, 1 IP each; 272 crafted IDs in under 15 min on a laptop | all connections of a restarted victim | geth 1.8.0 (Feb 2018): inbound cap, 2 per /24 per bucket and 10 per /24 per table, seeding changes |
| Henningsen et al., "False Friends" (2019) | geth 1.8.x | 2 IPs in distinct /24 subnets; 5×10⁶ pre-computed IDs in 2.5 min | 45 of 50 restarted victims within 24 h; one long-running victim fully eclipsed after 4.8 days, two more left with one honest peer after 4.9 and 9.5 days | geth 1.9.0 (Jul 2019): 25 to 50 peers, uniform random node selection, 30 s inbound throttle per IP |
| Shi et al. (2026) | post-Merge execution nodes | 28 IPs over 100 days to poison the DNS list; slot hijacking on other nodes | end-to-end eclipse on restart; slot hijacking raised outgoing redirection success from 45 % to 95 % | later geth defences that cite this line of work: induced churn (2025), CHAMP (geth 1.17.5) |

Read the third column from top to bottom. The price went from two IP addresses to twenty-eight, and the preparation
from minutes to months. That is real progress. But the price is still far below the value of isolating a validator
with large stake, and it is measured in IP addresses, not in anything tied to stake or to identity. Chapter 4's
design decision explains why: the defences rest on the scarcity of IPv4 addresses.

### 24.2.3 Lookups that lie

The IP limits of Table 24.2 cap how many *table entries* Mallory can hold. They do not stop a peer from lying in a
lookup answer. When the victim asks "who is close to this target?", an attacker node can answer with attacker nodes
only, and the victim then asks those, and so on. Chapter 4's simulation showed the gap: with table limits but no
lookup protection, a sizeable share of lookups returned only attacker candidates.

The discv5 specification names two defences. The first is a rule about what a node may relay: "When responding to
FINDNODE, implementations must avoid relaying any nodes whose liveness has not been verified." The second is optional:
**disjoint-path lookups**, the S/Kademlia idea of running several lookups that share no intermediate node, so that one
clean path suffices. The specification allows them; the sources do not show any client that enables them by default.
Clients add their own care. Lighthouse picks a random distance and does not "return the query early until all nodes
close to a random distance have been contacted" (a Lighthouse developer, 2021). A Teku developer said in the same
year that, as far as he remembered, about 10 % of its outbound connections are "entirely randomly selected".

A discovery developer explained in 2024 why discovery itself gets limited protection: "attacking the discovery for
the purpose of attacking discovery is pointless". Discovery is only a source of dial candidates. The real defences
sit one level higher, where connections are made.

### 24.2.4 Connection slots

A node accepts a fixed number of peers. Geth's default since 1.9.0 is 50, with one third dialled by the node itself:
50 / 3 ≈ 16 outbound and 34 inbound. Every eclipse attack ends in this table of slots.

Outbound slots are the precious ones, because the victim chooses whom to dial. Inbound slots are cheap for Mallory to
fill: she only has to connect first. The 2018 attack worked because geth then had no separate limit on inbound
connections, so attacker connections could take every slot after a restart.

The 2026 attack added a new idea. Mallory does not only fill the victim's inbound slots; she fills the free inbound
slots of *other* honest nodes. When the victim dials them, they are full, and only Mallory's nodes accept. Shi et al.
found that "over 80% of public nodes do not leave sufficient idle capacity".

Geth's answer acts on the slot table, not on discovery. **Induced churn** (PR #31476, 2025) drops a random peer from
time to time when a pool of slots is full; a 2026 analysis of the sparse blobpool describes it as one random drop
every 3-7 minutes. So no peer set freezes, and an attacker who once held a slot must win it again. Churn alone would
also throw out good peers, so **CHAMP** (shipped in geth 1.17.5, described by its author in September 2026) protects
the most useful peers. It measures usefulness in independent dimensions anchored in the chain, for example which peer
first delivered transactions that were later included or finalised, and it leaves at least 70 % of each pool to churn.
An attacker who wants protected slots must deliver useful transactions first, which costs real work.

On the consensus layer, peer management is client policy: each client has its own peer target (from 25 to 200 across
clients in 2024) and its own rules for pruning. The specification says nothing about slot ratios.

### 24.2.5 DNS lists: a trusted crawler

A new execution node that has no database starts from hard-coded bootnodes or from a signed DNS list (EIP-1459,
Chapter 8). The DNS list is produced by a crawler run by the list operator. EIP-1459 itself warns that the operator
"could easily eclipse bootstrapping nodes by only publishing node records that it controls". Shi et al. showed that
the operator does not even have to be dishonest: they fed the operator's crawler with their own nodes and got them
into the official list, with 28 IP addresses over 100 days.

> **Design decision: keep DNS node lists after the 2026 poisoning**
>
> - **The question.** After a published attack used the DNS list as an entry point, should clients keep using it?
>   Discussed by execution-client developers in July and August 2026.
> - **The options.** (a) Drop DNS discovery and start only from bootnodes and the DHT. (b) Keep it as one source of
>   initial peers next to the DHT. (c) Harden the crawler (more vantage points, stricter admission) and keep it.
> - **The choice and the reason.** (b), with work on (c) left open. Developers argued that the list adds resilience
>   when the DHT is unhealthy; one said, "I would argue the DNS is part of our resilience". Geth consumes the lists at
>   ethdisco.net and Besu uses DNS discovery; Nimbus does not, even though EIP-1459 is marked Stagnant.
> - **If we had chosen differently.** Under (a), a new node would depend on a handful of bootnodes and on a DHT that
>   Table 24.2 shows is itself attackable; a DHT outage or a bootnode failure would leave new nodes with no fallback.
>   Under (b) without hardening, the list stays a single trusted crawler: whoever fools it reaches every node that
>   starts from it, which is exactly the population (fresh installs, restarted nodes) that eclipse attacks prefer.
> - **Status.** Mainnet (geth, Besu); the 2026 decision keeps it as a fallback. No hardening is specified as of
>   November 2026.

### 24.2.6 The gossip mesh

A beacon node that has honest peers can still be isolated inside one gossipsub topic. Mallory's nodes connect,
behave well for a while, get grafted into the victim's mesh, and then stop forwarding. Gossipsub v1.1 was designed
against exactly this. Its defences, which Chapter 20 explains in full, are, in short:

- **outbound mesh quotas**: a node keeps at least `D_out` mesh peers that it dialled itself, so "a coordinated inbound
  attack can never fully take over the mesh";
- **flood publishing**: a node sends its own messages to all peers above a score threshold, not only to its mesh;
- **peer scoring**: each peer gets a local score from its behaviour (time in mesh, first deliveries, delivery rate,
  invalid messages, IP colocation, broken promises), and low-scoring peers are pruned and ignored;
- **opportunistic grafting**: if the median score of the mesh is low, the node grafts better peers.

The 2020 evaluation by Protocol Labs (Vyzovitis et al.) attacked 1,000 honest nodes with 4,000 Sybils, which held a
20:1 ratio of connections. Under a network-wide eclipse attempt on a warm network, gossipsub v1.1 delivered every
message with a 99th percentile of 141 ms; the Sybils held only "between 2 and 4 connections on average" of the honest
meshes. Under the hardest case, the **cold boot**, no score history exists: in the test the Sybils even connected
first and formed their own meshes, and the honest nodes joined two minutes later. v1.1 still delivered 100 % of
messages, with some delayed by up to 1.2 s; plain gossipsub v1.0 lost 4 % and delayed others by up to 17 s. In the
**covert flash attack**, Sybils behave well for two minutes to build score and then strike together; v1.1 recovered
with a 99th percentile of 197 ms.

These are laboratory numbers. The paper also says that Sybils sharing IP addresses (the IP colocation factor) and
spam attacks were tested, but it does not present the results; it calls them "less sophisticated attacks that
GossipSub can handle comfortably". On mainnet, the defence depends on parameters
that each client tunes for itself (section 24.4.4), which is not what was tested.

### 24.2.7 What is still open

- Discovery's Sybil resistance still rests on the price of IPv4 /24 subnets. IPv6 makes addresses nearly free; the
  discv5 rationale expects subnet-based limits to "remain effective", but that depends on how attackers obtain
  prefixes.
- Lookups can still lie. Disjoint paths are allowed but not used by default.
- DNS lists trust one crawler per list.
- Cold boot is the weak moment of every scoring scheme. A node that restarts has no history about anybody.
- About half of the nodes that discovery shows cannot accept inbound connections (Chapter 4). An outbound-only node
  has only the peers it dials, so the quality of its discovery results is the quality of its peer set.

## 24.3 Goal 2: silence or delay one message type

### 24.3.1 Censorship inside a topic

Mallory does not need to isolate a node completely. It is enough that one publisher's messages, or one kind of
message, do not arrive in time. The gossipsub evaluation calls this a **censorship attack**: Sybils "appear to behave
properly" for all other traffic, so they build a good score, while they drop the messages of one target.

Three mechanisms make this hard. First, the target does not depend on its mesh for its own messages: flood
publishing sends them to every connected peer above the publish threshold, so Mallory must hold *all* of the
target's peers, not only its mesh peers. Second, the lazy gossip path gives every message a second chance through
peers outside the mesh. With the adaptive gossip factor of 0.25, a given non-mesh peer is told about a message in a
gossip round with probability of at least 1/4, so it misses all three gossip rounds of the message cache with
probability at most

```text
(3/4)^3 = 27/64 ≈ 0.42
```

One peer may miss it; dozens of honest non-mesh peers almost certainly will not all miss it. Third, the delivery
counters of peer scoring (Chapter 20) notice a mesh peer that delivers fewer messages than its neighbours in a topic.
Selective dropping of one publisher among thousands is too small for that counter to see, which is why the first two
mechanisms carry the main load.

### 24.3.2 Delay by the rules: early votes that are ignored

Some delays need no attacker at all, and an attacker can exploit them. A vote published by fanout can reach peers
that have not yet seen the block it votes for. Those peers cannot validate it, so they return IGNORE, and gossipsub
does not forward an ignored message. When the block arrives a moment later, nobody re-sends the vote. In 2026 a
libp2p developer described the effect: fanout peers "won't forward the attestation to the mesh again". Clients
diverge: Lighthouse holds back its verdict until the block arrives, Nimbus does not, and go-libp2p now re-validates a
local re-publish (go-libp2p-pubsub #719).

Measurement showed the cost. ethPandaOps found on 5 February 2026 that aggregates arrive in two waves: a main peak at
8-9 s and a second peak at 14-16 s, which held about 28 % of observations. Of those late observations, 95.2 % carried
the same message ID as an earlier one. The hypothesis of the study: Prysm nodes queue aggregates whose block they lack
and re-publish them when the block arrives; Prysm accounted for about 51 % of the late relays.

For Mallory, the lesson is simple. A proposer who releases a block late, deliberately or because it was attacked,
does not delay only the block. It pushes votes and aggregates for that block into the IGNORE path, and some of them
arrive a slot late. Timing games (Chapter 16) are the friendly version of this: the proposer delays its own block to
earn more, and everybody downstream pays in time.

### 24.3.3 Withholding data

Data availability adds a new way to silence: send *part* of the data. The sparse blobpool of eth/72 (EIP-8070,
Chapter 11) lets most nodes fetch only the cells of their custody columns. A node becomes a *provider* (fetches the
full blob) with probability 0.15 and otherwise a *sampler*, which waits for at least two providers to announce
before it fetches its cells. EIP-8070 lists the attacks it considered: "DoS by partial disclosure, selective
withholding, eclipse, free riders".

One defence is **sampling noise**: a sampler that asks a provider adds `C_extra` = 1 random column to its request. A
fake provider that stores only the columns the victim will predictably ask for is caught when the random column is
missing. A commenter doubted that this is enough: peers can first eclipse a node and then serve less than half of a
blob. A 2026 analysis by a geth developer described a cheaper **blobpool poisoning**: k attacker peers announce full
availability of a blob transaction A0 only to the victim. A0 enters the victim's pool but never spreads, so later
transactions of the same sender (A1, A2) become gapped everywhere else. The candidate repairs are local heuristics:
score peers by whether their announced transactions get included, cap the share of the pool held by accounts whose
lowest-nonce transaction is partial, and fetch random partial blobs in full to check them. None is specified as of
November 2026; EIP-8070 explicitly dropped normative peer scoring as "brittle".

### 24.3.4 Silencing one sender at one moment

The strongest form of silencing is not a network trick at all. If Mallory knows which IP address hosts the proposer
of slot N, she can flood that address during the few seconds in which the proposer must publish. Filling a home
node's 20 Mbit/s uplink, or its downlink, does not need a large botnet. The block arrives late or never; the slot is
empty or reorged. The defence against this attack is not in gossip but in privacy: Mallory must not know the
address. Sections 24.5 and 24.6 examine how well that holds.

### 24.3.5 When the builder is the censor

All attacks above stop a message on its way. A builder can also leave a transaction out of the block although every
node has it in its pool. No gossip rule helps, because the network did its work. The proposed answer is **FOCIL**
(EIP-7805, Chapter 16): a small committee broadcasts lists of transactions that it sees in the pool, and attesters do
not vote for a block that ignores the lists without a valid reason. FOCIL is specified, but no fork includes it: it was
the consensus-layer headliner of Hegotá until its champions withdrew it on 3 December 2026, and it is now declined for
that fork (EIP-8081).

## 24.4 Goal 3: exhaust a node's resources

### 24.4.1 Amplification: the enemy of relays

A relay network multiplies every message. In a mesh of degree 8, one message sent to one node can be sent on by that
node to 7 more, and so on, until every node has spent bandwidth and CPU on it. If the message is invalid and nodes
forward it before checking, Mallory pays for one message and the network pays for thousands of copies. This is
**amplification**, and it is the main reason for the rule of Chapter 19: validate before forwarding.

Validation has its own cost. The question for each message type becomes: is checking a message much cheaper than
creating one? Where it is not, Mallory can exhaust a node by sending messages that are expensive to reject.

> **Example.** In 2021 a Lodestar developer measured 14-16 ms to validate one aggregate on the Prater testnet. Take
> 14 ms. One CPU core can then check about 1 / 0.014 ≈ 71 aggregates per second. An aggregate is about 493 bytes, so
> a peer that sends 71 invalid aggregates per second uses 71 × 493 ≈ 35,000 bytes per second, about 0.28 Mbit/s, and
> keeps one core of the victim fully busy. The attacker spends 0.28 Mbit/s of a data-centre link; the victim spends a
> whole core. The trade is acceptable only because an invalid aggregate gets a REJECT, a REJECT lowers the sender's
> score, and a low score ends the connection quickly. Without the penalty, the arithmetic would favour Mallory.

### 24.4.2 Guards by message type

Each message type has its own guard. Table 24.3 collects them for both layers.

Table 24.3 - Denial-of-service guards by message type

| Message | The attack it stops | Guard | Source |
|---|---|---|---|
| `beacon_block` | any validator signs a block for a slot that is not its own | `proposer_index` must be the expected proposer; signature checked before forwarding; unsynced nodes must not forward blocks they cannot verify | phase0 p2p-interface; a spec author in 2020: otherwise "a size N-1 DoS vector at each slot" |
| any gossip message | decompression bomb | the Snappy header gives the uncompressed size, checked against `MAX_PAYLOAD_SIZE` (10 MiB) before inflating | p2p-interface rationale |
| `beacon_attestation_{subnet_id}` | old votes that force loading old states | slot window with `MAXIMUM_GOSSIP_CLOCK_DISPARITY`; old votes are not validated because they need old states, "a higher resource burden and could serve as a DoS vector" | p2p-interface rationale |
| `beacon_aggregate_and_proof` | anybody floods the global topic with valid-looking aggregates | selection proof; first valid aggregate per aggregator and target epoch only | rationale: otherwise "the global channel can trivially be spammed" |
| `attester_slashing` | the same evidence sent again and again; from Glamsterdam also forged evidence | at least one listed validator must be new to the topic; from Glamsterdam until Izar every message is IGNOREd, and a block with an attester slashing is REJECTed | phase0 p2p-interface; EIP-8560 (section 24.4.6) |
| request/response | request floods | at most `MAX_CONCURRENT_REQUESTS` = 2 per protocol ID; the responder withholds chunks until the requester is within quota | phase0 p2p-interface |
| `BeaconBlocksByRoot` | random lookups that miss every cache and hit the disk | at most `MAX_REQUEST_BLOCKS_DENEB` = 128 roots per request; for blocks older than the serving window the peer may answer `ResourceUnavailable` | phase0 and deneb p2p-interface |
| discv5 packets | amplification; random node IDs that force hashing | discv5.1 (deployed before beacon chain genesis): the handshake needs the destination node ID; sessions are tied to IP and port | discv5 specification; networking call of 2020-09-09 |
| `eth` transactions | pool flooding by one sender | geth: `AccountSlots` = 16, `GlobalSlots` = 4,096 + 1,024, `PriceBump` = 10 %, maximum size 128 KB, no relay of nonce-gapped transactions | geth `legacypool` |
| `eth` announcements | announcement floods | geth fetcher: at most 4,096 announced hashes tracked per peer (`maxTxAnnounces`) | geth `tx_fetcher.go` |
| blob transactions | cheap replacement of 128 KiB blobs | announce only, never broadcast; geth: 100 % price bump, originally no nonce gaps for blob transactions | EIP-4844; geth `blobpool` |
| RLPx messages | huge messages, decompression bombs | 16 MiB message limit (2^24 bytes; the `eth` specification writes "16.7 MiB"); uncompressed size checked from the Snappy header; `eth` "practical limits ... typically 10 MiB"; peers that exceed them are disconnected | `ethereum/network-specs` (formerly devp2p), `rlpx.md` and `eth.md` |

Two patterns stand out. On the consensus layer, almost every guard ties a message to a validator and a slot, so the
number of valid messages is bounded by the validator set and the clock. On the execution layer, transactions have no
such bound: anybody can create accounts. So the guards there are economic (a minimum fee bump for replacement) and
local (per-sender and global caps).

### 24.4.3 What IGNORE costs Mallory

A message that fails validation for a benign reason, for example because it is a duplicate or too early, gets
IGNORE, not REJECT, and IGNORE carries no penalty. Can Mallory spam with ignorable messages for free? A consensus
developer answered this in 2021: "you need to spend an equal amount of sending bandwidth as the amount of 'damage'
you can cause - there's no amplification factor to exploit (per IGNORE)". An ignored message is not forwarded, so
the damage stays on one link, and the cost ratio is about 1 to 1. That meets the rule of section 24.1.

### 24.4.4 Peer scoring in practice

Gossipsub v1.1's peer score has seven components, P1 to P7, and Chapter 20 explains each. What matters here is how
it is used. The consensus specification has said since 2020 that scoring parameters are "currently under
investigation and will be specified and released to mainnet when they are ready". They never were. Clients started
from a shared script that derived topic weights from expected message rates, and then, in a Lighthouse developer's
words of 2021, "each client will tweak and modify their parameters". In 2026 a new client team asked how to set them
and was told that peer scoring "is mostly up to implementation ... kind of self-regulating".

The result is a network where each client defends itself by its own rules, and where protocol hygiene differs. In
August 2025 a Lighthouse developer posted initial counts of gossipsub rule violations: 58 by Prysm peers, 44 by Teku
peers and 30 by Lodestar peers. Half of each count (29, 22 and 15) were GRAFTs inside the prune back-off window,
assuming a back-off of more than 30 seconds. None of this broke the network, but it shows that a defence which
is not specified is also not tested across clients.

The execution layer took the opposite starting point. A geth developer wrote in 2019: "there is no peer scoring in
geth ... disconnect the peer for any protocol breach ... any reputation system can be gamed in some way". Seven years
later geth's CHAMP is a form of scoring after all, but a local one, anchored in chain events that an attacker cannot
fake cheaply.

> **History.** Before beacon chain genesis, the Ethereum Foundation ran public **attack nets**. The first launched on
> 20 July 2020: small networks per client, for example one of 4 nodes and 128 validators, with bounties such as
> $5,000 for stopping finality for 16 consecutive epochs. Participants crashed discovery in one client and took down
> a Prysm attack net; one tester praised geth-derived discovery code for its "strong timeouts, and strict buffer
> controls". Later the attack nets were retired "in favor of the more general bug bounty program and private,
> responsible disclosure of issues". The validator deanonymisation result of section 24.5 reached the developers
> through that bug bounty program.

### 24.4.5 Incidents

The sources record fewer pure network attacks on mainnet than one might expect, and more overload from honest
traffic. Three examples:

- **The discv5 spam of May 2020.** Before genesis, a consensus developer's test node on port 9000 drew so much
  discovery traffic that one client crashed. He suspected his many past node identities on the same address. A discv5
  author replied: "If people have implemented discv5 right, there shouldn't be a way you can draw so much traffic
  because your node identities from the past would just be kicked out of other nodes' tables soon after they
  disappear." He also noted that the logged packets did not look like discv5 at all, so the cause stayed unclear.
  Separately, the consensus-layer networking call of 2020-09-09 confirmed the move to discv5.1 before mainnet, because
  v5.0 allowed amplification.
- **Non-finality in May 2023.** This account rests only on two chat remarks; the sources collected for this book
  contain no post-mortem, no duration and no root cause. On 12 May 2023 a participant in the developer chat asked
  about "the two finality issues from today and yesterday", which places two periods without finality on 11 and 12
  May. In December 2023 a consensus researcher referred to "the most recent non-finality accident", during which a
  timing assumption "was probably violated by nodes struggling with attestation processing". So the remarks point to
  attestation processing load, and neither mentions an attacker. Reported, not confirmed in a primary source.
- **Home-staker blob blocks in September 2024.** A home validator with 60 peers published a block with blobs about
  1.1 s into the slot. Some nodes saw the block within 300 ms and one at about 1.8 s, but the blobs did not get out
  in time: one Teku node "gave up at about 5.8 seconds into the slot", and the block was reorged. A Teku developer
  found no node that received all blobs on time, which pointed at the uplink of the home node. The repair discussed
  in the same thread, and shipped later, was the `getBlobs` path (Chapter 23): peers take the blobs from their own
  execution-layer pool instead of from the proposer.

The pattern matters for defence design. An attacker who wants to exhaust nodes can copy what honest overload already
does: create work that every node must finish before a deadline.

> **Design decision: no stake-weighted peering**
>
> - **The question.** Should a node give network capacity to peers in proportion to their stake, as a defence against
>   Sybils and spam? Implicit in the design of both networks; argued again whenever another chain adopts it.
> - **The options.** (a) Local, behavioural defences only: IP limits, validation, peer scores (Ethereum). (b) Stake-
>   weighted quality of service, where a peer's share of a leader's inbound capacity follows its stake (Solana after
>   its 2022 outages: "a node with 0.5% stake will have the right to transmit at least 0.5% of the packets to the
>   leader", as reported by the Solana Foundation). (c) A mesh whose members are the validator set, with keys known
>   in advance (Aptos, which "should scale up to a few hundred validators"; Polkadot's grid). (d) Stake-weighted
>   relay trees (Solana's Turbine, Monad's RaptorCast).
> - **The choice and the reason.** (a). Most Ethereum nodes are not validators; about 790,000 validator keys cannot
>   form a membership mesh; and, above all, stake-weighted networking needs to know which node holds which stake.
>   That is exactly the link between validators and IP addresses that Ethereum tries to keep secret (section 24.5).
>   Scoring needs no identity.
> - **If we had chosen differently.** Under (b) or (d), spam resistance on the leader path would be strong: a Sybil
>   without stake would get nothing. But every node would have to prove its stake on the network layer, so every
>   validating node would announce itself; with Ethereum's public proposer schedule, an attacker would then have a
>   list of addresses to flood, slot by slot. Network capacity would also follow stake, which favours large
>   operators. Under (c), validators would need direct connections to hundreds of thousands of keys. The honest case
>   for (b): Ethereum's Sybil cost is bounded by IP diversity, which section 24.2 showed costs tens of addresses, not
>   stake.
> - **Status.** Mainnet design since 2015 (execution layer) and 2020 (consensus layer). The only stake-derived gate on
>   the network is in message validation, for example the aggregator selection proof.

### 24.4.6 Evidence that becomes a weapon: forged slashings

One message on the network can destroy stake. An `AttesterSlashing` proves that validators signed two conflicting
votes. It holds two lists of validators, each with one aggregate BLS signature, and every validator that appears in
both lists is slashed. Anybody can send it on the `attester_slashing` topic, and a block can contain one.

Look at how a node checks the signature. It adds the public keys of all listed validators and verifies against the
sum. The sum is itself a public key, and somewhere a private key belongs to it, although nobody has ever computed it.
Now give Mallory a quantum computer that is slow and expensive and recovers *one* private key. She does not attack the
key of one validator. She writes a list, adds up the public keys, and recovers the private key of the sum. Then she
signs two conflicting votes in the name of the whole list. EIP-8560 states the point: "The effort needed to forge such
a proof does not grow with the number of validators it slashes."

> **Example.** One key, one third of the stake. A list can hold up to 64 committees × 2,048 validators = 131,072
> validators. At mainnet epoch 496,200 the 7,464 largest validators held one third of the stake (EIP-8560). A list of
> these validators is far below the limit, so a single recovered key is enough to slash them all (our conclusion from
> the two numbers). Slashed validators stop counting for justification at once, but their stake still counts in the
> total. If more than one third is slashed, the chain stops finalising.

EIP-8560 removes the weapon by refusing the evidence. From the Glamsterdam fork until the Izar fork a node `REJECT`s a
block that contains an attester slashing, and it `IGNORE`s the `attester_slashing` topic. IGNORE is right here because
an honest slashing detector that does not know the rule may still send evidence.

Section 15.3.3 has the decision box, with the options that were rejected and the price: until Izar the protocol does
not punish conflicting votes by itself. For the network one more condition matters. A node with the rule rejects a
block that a node without the rule accepts. So the rule is safe only if nodes with a majority of the stake enforce it,
and the client releases for Glamsterdam switch it on by default.

EIP-8560 lists what it does not solve. If keys become *cheap* to recover, proposer slashings are enough: slashings for
those 7,464 validators fit into 467 blocks, at 16 per block, which is a little more than an hour and a half. And other
places where one aggregate key stands for many validators remain, "such as sync committee signatures" (Chapter 22,
section 22.11).

## 24.5 Goal 4a: learn who a validator is

### 24.5.1 Why the address of a validator is valuable

Everything about a validator is public except one thing. Its index, its public key, its balance and its duties are
in the beacon state. Since Fulu (mainnet since 3 December 2025), EIP-7917 even stores the proposers of the current and
the next epoch in the state, 64 indices in `proposer_lookahead`, so the schedule is known up to two epochs, about
12.8 minutes, ahead (Chapter 14). The one secret is which machine runs the validator.

That secret is what protects the chain of section 24.1 (learn, then exhaust, then repeat). Heimbach et al. name two
concrete risks once the secret is gone: a targeted denial-of-service attack on the next proposer, so that the
following proposer can take its transactions and the MEV they carry, and a liveness attack that cuts off proposer
after proposer. For a home validator, a found address is also a found home.

### 24.5.2 Early leaks: subscriptions and timing

The problem is old. In June 2020, before genesis, a post titled "Packetology: Validator Privacy" (ethresear.ch 7547)
showed that validator IDs could be mapped to the IP addresses of beacon nodes. At that time each validator chose a
random long-lived subnet and advertised it in its node record, so a node's record told everybody how many validators
it ran, at least as a lower bound. A block-explorer developer commented that it was "very easy to identify validating
nodes by their attestation subnetwork subscriptions".

Gossipsub itself was configured not to help. Ethereum uses `StrictNoSign`: messages carry no `from`, `seqno` or
`signature` field, because these fields "expose origin of sender" (Chapter 19). And in 2023 the backbone rule changed
from per validator to per node (Chapter 21), partly "improving validator privacy". The fix for one leak created the
next one.

### 24.5.3 The 2024 result: the backbone as a fingerprint

Heimbach, Vonlanthen, Villacis, Kiffer and Wattenhofer published "Deanonymizing Ethereum Validators: The P2P Network
Has a Privacy Issue" in September 2024 (arXiv 2409.04366; USENIX Security 2025). Their observation is short. In the
words of the paper: "when a peer p sends an attestation created by validator v that falls outside their broadcasting
responsibility, we can infer that the attestation was produced by p itself."

Follow it step by step. Bob's beacon node has node ID b. By the rule of Chapter 21, b decides two adjacent backbone
subnets, say 12 and 13. Bob's node relays every attestation on subnets 12 and 13, from anybody. Bob also runs one
validator. In slot N his validator is in a committee that votes on subnet 40.

```mermaid
sequenceDiagram
    participant B as Bob's node<br/>(backbone: 12, 13)
    participant M as Mallory's listener<br/>(subscribed to all 64)
    B->>M: subnet 12: relays others' votes
    Note right of M: expected
    B->>M: subnet 13: relays others' votes
    Note right of M: expected
    B->>M: subnet 40: Bob's own vote (fanout)
    Note right of M: suspicious:<br/>b does not serve 40
```

Each arrow is a message that Mallory's listener receives from Bob's node; the note next to it is what she concludes.

Bob's node is not subscribed to subnet 40, so it publishes the vote through fanout to a few peers that are
subscribed. Mallory's listener subscribes to every subnet, so it is a candidate for Bob's fanout. When it receives a
vote on subnet 40 from Bob's node, there is only one good explanation: the vote was made on Bob's machine. One such
message could be chance. Repeated over many epochs, the same validator index appears again and again from the same
peer, always on subnets outside that peer's backbone.

> **Example.** How fast does the evidence pile up? A validator attests once per epoch, on the subnet of its committee
> for that slot, which is in effect random among the 64. The chance that the subnet is one of Bob's 2 backbone
> subnets is 2/64, so 62/64 ≈ 97 % of Bob's own votes leave his node on a subnet that his node does not serve. A day
> has 24 × 60 / 6.4 = 225 epochs, so in one day Bob's validator sends about 225 × 62/64 ≈ 218 votes that each point
> at his node. Mallory does not need to see all of them. The paper's first condition (C1) accepts a peer as host of
> validator v if the share of v's votes that arrive from it outside its backbone exceeds 0.9 × (64 − n)/64, where n
> is the number of subnets the peer serves; for n = 2 that is 0.9 × 62/64 ≈ 0.87. Condition C2 excludes peers that
> serve all 64 subnets, where the method has no signal. Further conditions demand, for example, that Mallory receives
> "at least every tenth attestation we expect for the validator v from the peer".

The measurement was cheap. Four listener nodes, three on AWS (us-east-1, eu-central-1, ap-northeast-2) and one bare-
metal server in Zurich, ran a modified Prysm client from 7 to 10 May 2024 and collected about 700 GB of compressed
data. They connected to 11,219 distinct peers, 4,372 of them for more than 32 epochs. The results, checked against
public labels of staking entities:

- "we locate more than 15% of Ethereum validators";
- one peer hosted "over 19,000 validators", and some operators ran validators of several staking pools on one
  machine;
- by peers, 46.79 % of the located nodes were in Europe, 38.05 % in North America and 9.95 % in Asia, and "around half
  of the peers we deanonymize are hosted through cloud providers, whereas the other half run through residential ISPs,
  i.e., home stakers";
- by validators, "around 90% of the validators are run through cloud providers", and 70.90 % were in Europe;
- 27 % of the located peers hosted a single validator, and "50% of nodes hosting validators host less than four".

The listener had to be a good citizen to work. As the paper notes, a node receives propagated attestations from its
peers only if they give it a good score, so the listener had to take part in attestation propagation itself. The
measurement tool and the attack tool are the same program: a well-behaved node that keeps careful notes. The authors
reported the result through the Ethereum Foundation's bug bounty program and received a bounty.

> **Common mistake.** "Validators hide behind many peers, so one listener sees nothing." The attack does not need to
> see a validator's votes first-hand from every peer. It needs one listener among the few fanout peers of the
> validator's node, now and then, over days. With about 11,000 peers contacted by four listeners, that happens often.

### 24.5.4 Timing alone also leaks

The backbone rule is one leak; timing is another. The authors of SPREAD (section 24.7) explain why gossip randomness
does not hide a sender: "a validator's immediate peers ... consistently receive and propagate its messages noticeably
earlier than others". With a few tens of listener nodes, one of them soon becomes a direct peer of the validator's
node, and the first-seen timestamp points at the sender. In their simulation of gossipsub with the default mesh size,
an attacker who controls 5 % of the nodes guesses the right sender "in over 35% of cases, rising to 54% at 20%".
Fixing the backbone rule alone would leave this leak.

### 24.5.5 Defences that operators can use today

The paper and the developer discussions list defences that need no protocol change:

- **Subscribe to all 64 subnets.** The method "fails at deanonymizing nodes subscribed to 64 subnets". The cost is
  the naive design 1 of Chapter 21: about 29.2 MB of votes per slot and about 19.5 Mbit/s inbound, counting 4 copies
  per vote (the low end of Table 19.3; the range goes up to 7-8 copies), and about 24,600 signature checks per slot.
  That is affordable in a data centre and too much for the home node.
- **Fewer validators after consolidation.** Since Pectra a validator may hold up to 2,048 ETH, so a large operator
  needs fewer keys, sends fewer votes and leaks less per ETH staked; it can also afford more subscriptions.
- **Several nodes per validator client**, or separate nodes for votes and for blocks. Tools such as Vouch spread one
  validator client over several beacon nodes. The leak then points at a node that does not propose.
- **Sentry nodes and private peering.** Other systems use this pattern: in CometBFT, a validator "should not accept
  incoming connections" and sits behind sentries that "do not report the validator node's address". In Ethereum the
  pattern is possible through static peers, but it is not a protocol feature.
- **Distributed validators (DVT)**, where one validator key is split over several machines.

None of these removes the leak; each moves it to a machine that is cheaper to lose or harder to attack.

### 24.5.6 Proposer privacy and the secret leader election that was not shipped

The deanonymisation paper concludes that secret leader election "might thus be the most promising approach". The
idea attacks the problem from the other side: if nobody knows in advance *which validator* proposes slot N, then
knowing which machine runs which validator stops being useful for the attack chain.

**Single secret leader election (SSLE)** means: exactly one validator is chosen for each slot, only that validator
knows it in advance, and it can prove it when it publishes. The concrete proposal was **Whisk** (ethresear.ch 11763,
January 2022; EIP-7441, created 2023-09-01, authors George Kadianakis, Justin Drake and dapplion). Its mechanism, as
EIP-7441 summarises it:

1. Each validator registers a **tracker** `(rG, krG)` and a unique commitment `kG`, where k is a secret only the
   validator knows. G is a point on the BLS12-381 curve.
2. At the start of a shuffling phase, RANDAO picks a list of candidate trackers.
3. During the phase, each block proposer shuffles a subset of the candidates with private randomness and re-randomises
   them, and proves in zero knowledge (with the Curdleproofs argument) that it shuffled correctly. After enough
   shuffles nobody can tell which tracker belongs to whom.
4. RANDAO then picks an ordered list of proposer trackers from the shuffled candidates.
5. The validator recognises its own tracker, because only it knows k, and proves ownership with an opening proof in
   its block.

The anonymity set is the candidates that were not selected. EIP-7441 puts it at 8,192 validators and translates it
into nodes with a stated assumption: if "20% of the nodes run 80% of the validators", the set corresponds to about
2,108 nodes on average.

Whisk was specified as a consensus-specs feature (PR #3342, discussed in May 2023), benchmarked (an implementer
measured 15 ms for a 256-element multi-exponentiation in the target group on a 15-30 W laptop CPU in July 2024), and
then left. The EIP is marked Stagnant. The feature specification was renamed from `whisk` to `eip7441` in February
2025 and maintained for another year. On 6 March 2026 consensus-specs PR #4977 removed it. Its author, a
specification maintainer, gave two reasons: EIP-7441 "is stagnant and is unlikely to be included in an upgrade anytime
soon", and its Curdleproofs dependency had become a maintenance burden; "if we need this in the future, it should be
fairly simple to add it back". The `_features` directory of the clone of 17 November 2026 has no Whisk folder. In
May 2026 the Discord channel for SSLE "hasn't been used in ~21 months" and was proposed for archiving. No fork
meeting voted Whisk down; it was removed because nobody pushed it into a fork.

> **Design decision: a public proposer schedule instead of a secret leader election**
>
> - **The question.** Should the protocol hide who proposes each slot until the block appears? Open since before
>   genesis; Whisk was the concrete proposal from 2022 until its specification was removed in March 2026.
> - **The options.** (a) Public schedule (status quo; since Fulu even two epochs ahead). (b) Whisk: cryptographic
>   SSLE with shuffled trackers. (c) Secret *non-single* leader election, where several validators may produce a
>   block and the fork choice picks one. (d) SSLE that relies on a network anonymity layer, such as Polkadot's
>   SASSAFRAS, which submits tickets through one-hop proxies. (e) Network anonymity alone (section 24.7).
> - **The choice and the reason.** (a), by default rather than by a recorded vote. EIP-7441 itself names the costs of
>   (b): significant though constant data and computation, a dependence on RANDAO that keeps its biasing problems,
>   builders that "will not know the next proposer validator index" for a pre-registered fee recipient, and block
>   explorers that can no longer attribute missed slots. It rejected (c) because it "complicates the fork-choice and
>   opens it up to potential MEV time-buying attacks". It rejected (e) because Dandelion-style protocols increase
>   privacy "but not sufficiently for Ethereum's use case", and (d) because SASSAFRAS relies on a network anonymity
>   layer and its trade-offs "do not fit Ethereum's overall threat model better than Whisk". Meanwhile other forks took
>   priority, and Fulu's EIP-7917 moved in the opposite direction, because protocols that need to contact the next
>   proposer benefit from knowing it early (Chapter 14).
> - **If we had chosen differently.** With (b), Mallory's chain of section 24.1 would lose its first link for
>   proposals: she could still locate validators by their votes, but not know which one proposes at slot N. Every
>   block would carry shuffle proofs and an opening proof, and the state would carry a tracker and a commitment per
>   validator. Whisk is also built on elliptic curves, so it would have to be replaced again for the post-quantum era
>   (section 24.9). With (a), a validator that is located is exposed for every proposal it will make.
> - **Status.** Whisk: **Abandoned** - EIP-7441 Stagnant; feature specification removed from consensus-specs on
>   2026-03-06 (PR #4977) because no upgrade was likely to include it; the last research work in the sources is the
>   benchmark of July 2024. Public proposer lookahead: mainnet since Fulu (3 December 2025).

## 24.6 Goal 4b: learn who sent a transaction

### 24.6.1 The first-spy estimator

On the execution layer the secret is the link between a transaction and the IP address of the wallet or node that
first sent it. Alice's home node in Lisbon receives her transfer from her wallet and is the first node to relay it.
Under the rules of Chapter 11, geth sends a new transaction in full to about √n of its peers and announces its hash
to the rest. A node with 50 peers sends it in full to ⌈√50⌉ = 8 peers.

Mallory runs many well-connected listener nodes and records, for each transaction, which peer first told her about
it. This is the **first-spy estimator**. If one of Mallory's nodes is a direct peer of Alice's node, it will often
hear Alice's transaction first, and directly from Alice's IP address. The same timing argument as in section 24.5.4
applies. Bitcoin's developers state the threat in BIP324: a "global passive attacker eavesdropping on all Bitcoin P2P
connections can trivially identify the source and timing of a transaction".

Two details make Ethereum's case specific:

- **Paths are stable per sender.** Since 2024 (geth PR #29034) the √n peers are chosen by a keyed hash of the sender
  address, so all transactions of one account leave a node by the same paths. The reason was not privacy: random
  choices gave peers "a sequence of nonce-gapped transactions" that stalled propagation. The sources do not analyse
  the privacy effect; a reader should expect that stable paths make repeated observations easier to correlate.
- **Encryption does not help against a peer.** RLPx encrypts each link (Chapter 9), but a listener that is a peer sees
  the plaintext anyway. Against an observer on the wire, RLPx is weaker than it looks: its specification calls the
  frame encryption "broken" because both directions reuse one keystream, so "If an attacker knows one plaintext,
  they can decrypt unknown plaintexts".

### 24.6.2 What users do instead

The protocol offers no origin privacy, so users who need it leave the public pool. In the window of the 2026
ethPandaOps block-size study, 95 % of blocks came through MEV-Boost. Builders accept transactions through their own
endpoints, and such private orderflow never touches the gossip network. That hides the sender's IP address from the
network but hands it, together with the transaction before inclusion, to the builder. The trust moves; it does not
disappear.

The blob pool adds its own leaks. A sampler's cell requests show which columns it lacks, and EIP-8408 notes that
"transaction-specific masks reveal more information about a requester's missing data", so routine sampling should
use shared masks. A builder that switches to eager mode (fetch everything) shortly before building is "not
recommended", because the change in behaviour "reveals the builder and invites DoS" (EIP-8070).

### 24.6.3 Dandelion for transactions

The research answer to the first-spy estimator, first developed for Bitcoin, is the **Dandelion** family
(Dandelion and Dandelion++): a message starts with a random-walk phase, in which each node passes it to one random
peer, and switches to normal gossip only at a random point. The first spy then sees the node where the walk ended,
not the sender. On 25 June 2025 a security researcher proposed in the developers' networking channel to ship
Dandelion++ for Ethereum, and libp2p and client developers answered the next day. A libp2p developer said "Latency is
the biggest concern" and suggested to "make this a sidecar"; another noted that Dandelion++ re-randomises its stem
routes in epochs "in the order of 10 minutes", which does not fit Ethereum's rhythm. Nothing was specified.

## 24.7 Why little anonymity shipped

### 24.7.1 Three proposals for validators

Three families of network anonymity were proposed for validators. Each failed the same test.

**Dandelion++ with rate-limiting nullifiers (2022).** A team at the Privacy and Scaling Explorations group (PSE)
designed a private pre-network into which only validators can send, with Dandelion++ routing and **RLN**
(rate-limiting nullifiers, a zero-knowledge way to limit how many messages an anonymous sender may publish) against
spam. Their conclusion (ethresear.ch 12698): "because of latency constraints we've come to a conclusion that this
proposal is infeasible for the Ethereum consensus layer (at least not for any strong anonymity guarantees)".
Dandelion++ plus RLN would "add multiple seconds of delay", while "anonymity solutions that add one more second of
latency are likely irrelevant". The team recommended solving the problem at its root, with Whisk.

**Tor (2022).** One proposal used Tor to protect the next epoch's proposers (ethresear.ch 14134). In the developer
chat, a client developer pointed to Tor's "latency concerns for a validator" and to the fact that node records
"don't have support for onion services"; a researcher warned that an anonymity network inside Ethereum's network
would mean you "basically have to do implement tor all over again". Bitcoin's BIP324 adds an argument against Tor
and I2P as the main transport: a separate address space "with a very low cost per address making eclipse attacks
cheaper", which undoes the IP-scarcity defences of section 24.2.

**Mixnets.** A mixnet delays, batches and re-encrypts messages at each hop so that timing cannot link input to output.
It gives the strongest guarantees and has the largest delay, which puts it furthest from a 4-second attestation
deadline. The sources contain mixnet designs for other systems but no concrete proposal for Ethereum's validators.

### 24.7.2 The deeper conflict: anonymity against spam protection

Latency is the visible problem. The less visible one is that Ethereum's gossip is protected because every node can
check every message. A consensus-client developer said it in 2022: "the gossip network is protected because we
verify signatures - we can verify signatures because the messages are clear-text - without signature verification,
we need a replacement mechanism (one such mechanism is RLN)". An anonymity layer that hides who sent a message is
fine; one that hides *what* is sent breaks validation, and with it the guards of Table 24.3 and the peer scores that
punish invalid messages.

So there is a triangle: anonymity, latency and spam resistance. Dandelion and Tor buy anonymity with latency. RLN
buys spam resistance for anonymous senders with proof cost and complexity. Gossipsub as deployed buys latency and spam
resistance and leaks the sender.

### 24.7.3 SPREAD: a cheaper point on the triangle

The newest attempt accepts weaker anonymity in return for little or no extra delay. **SPREAD** (Cardoso, Franco,
Rodrigues; libp2p specification draft r0 of 2026-02-13; ethresear.ch 25343) extends gossipsub with two mechanisms. A
message first makes a short random walk *inside a cluster of nearby nodes*, where hops are cheap, to hide its origin.
Then it spreads between clusters along geographically directed hops, which avoids slow long-distance detours. Nodes
estimate their positions with virtual coordinates that approximate latency.

The authors measured the production go-libp2p code in a packet-level simulator with real round-trip times, with all
three protocols tuned to the same expected fanout of 6:

Table 24.4 - Sender deanonymisation accuracy and latency in the SPREAD evaluation (simulation, 2026)

| Protocol | Accuracy, 5 % curious nodes | Accuracy, 20 % curious nodes | Deliveries under 100 ms |
|---|---|---|---|
| gossipsub | over 35 % | 54 % | 40 % |
| SPREAD | low 20s % | about 45 % | 50 % |
| Dandelion++ | below 10 % | about 20 % | 10 % |

SPREAD lowers the mean stretch (delivery time divided by direct latency) by about 23 % against gossipsub and about
67 % against Dandelion++. Read the table honestly: SPREAD is faster than gossipsub and somewhat more private, but an
attacker with a fifth of the nodes still finds the sender almost half of the time. The specification says so itself:
"the goal is therefore to raise the bar against deanonymization rather than to prevent it entirely". It requires
`StrictNoSign`, which Ethereum already uses. SPREAD was presented at the P2P call of 15 July 2026 and merged into the
libp2p specifications as an experimental extension on 9 October 2026 (PR #726). No consensus specification uses it.

> **Design decision: no network-level anonymity in the base protocol**
>
> - **The question.** Should Ethereum's networks hide who sends a message, as a property of the protocol rather than
>   of the operator's setup? Raised before genesis (2020) and repeatedly since.
> - **The options.** (a) No anonymity layer; avoid explicit origin fields (`StrictNoSign`) and leave the rest to
>   operators. (b) Dandelion-style stem routing, with RLN for spam. (c) Tor or I2P as transport. (d) A mixnet. (e) A
>   low-latency obfuscation inside gossip (SPREAD). (f) Solve proposer privacy in consensus instead (Whisk).
> - **The choice and the reason.** (a). The consensus layer runs on deadlines of a few seconds, and every studied
>   anonymity layer either adds seconds (b, c, d) or gives weak guarantees (e). Anonymity layers that hide content
>   also break validation-based spam defences. Client teams also objected to the size of the work and to address
>   formats (node records cannot carry onion addresses). The PSE study of 2022 concluded that network changes bring
>   "only marginal" benefit for "huge" complexity.
> - **If we had chosen differently.** With (b), each vote would gain the multi-second delay the PSE study estimated;
>   against a 4 s attestation deadline that means missed votes, which costs validators more than the attacks it
>   prevents. With (c), the eclipse defences of section 24.2 would weaken, because onion addresses are nearly free.
>   With (e), measured in simulation, accuracy would drop from 54 % to about 45 % for an attacker with 20 % of nodes,
>   at no latency cost: a real but modest gain. With (a), the 2024 study located over 15 % of validators with four
>   machines.
> - **Status.** Mainnet design (no anonymity layer). SPREAD: experimental libp2p extension since 2026-10-09, not in
>   any Ethereum specification. The ethp2p effort lists privacy as one of its layers (Chapter 32).

## 24.8 How the networks are measured

### 24.8.1 Nobody sees the whole network

Every number in this book about "the network" (9,000 nodes, 98 % of blocks before 4 s, three duplicates of a vote)
was measured by somebody standing at some place in the network. There is no central server to ask. Each instrument
sees one slice, and each slice has a shape that comes from the instrument. A reader who knows the instrument can tell
what a number means and what it hides.

Three instruments dominate: **crawlers**, which walk the discovery network; **sentries**, which join the network as
ordinary peers and log what arrives; and **public datasets** from other sources, such as the beacon state and relay
logs. A fourth, the **testbed**, measures software rather than the live network.

### 24.8.2 Crawlers

A **crawler** asks discovery for nodes, then asks each found node for its neighbours, until no new nodes appear. On
the consensus layer it walks discv5; on the execution layer discv4 and discv5. ProbeLab's crawler, Nebula, "walks the
discv5 DHT of Ethereum mainnet several times a day". The page of 18 November 2026 states the counting rule: "A node
counts if the crawler can reach it during a crawl, and each IP address and port counts once. Nodes that still announce
an older fork are included."

What a crawler sees:

- the node record of each node: fork digest, backbone subnets in `attnets`, custody group count, ports;
- for nodes it can connect to, the client name and version from the libp2p `identify` protocol;
- the IP address, which a geolocation database maps to a country, a city, an autonomous system and a cloud-or-not
  label (ProbeLab uses ipregistry.co).

What a crawler cannot see:

- **nodes behind NAT** that accept no inbound connections. In May 2024 Heimbach et al. saw on average 16,500 IP
  addresses per day in discovery but only about 8,100 per day that answered (Chapter 4);
- **nodes that refuse it.** A Teku developer noted in 2020 that Teku drops new peers at the handshake when it is full,
  so such nodes never show up "in node crawling stats";
- **validators.** A crawl counts machines, not keys. It cannot say how many validators a node runs;
- **traffic.** A crawl says nothing about bandwidth or latency;
- **honesty.** Client names come from the node itself and can be anything.

A crawl counts nodes; it does not test one node closely. ProbeLab announced **Sonar** for that purpose on 19 November
2026 (ethresear.ch 26268). It is a public tool in beta, not a protocol. You give it an ENR, a peer ID or an enode. It
looks the node up over discv5 and dials every address the node advertises (IPv4 and IPv6, TCP and QUIC separately). It
runs libp2p identify or the devp2p hello. For a consensus node it also exchanges `Status` and `MetaData` and compares
`attnets`, `syncnets` and the custody group count with the ENR. It reads the node's discv5 routing table and reports
how many crawled nodes know it, and it checks the beacon API and metrics ports. Sonar has a single vantage point.

> **Common mistake.** "One tracker says X nodes, another says Y, so one is wrong." ProbeLab's page warns: "Other
> trackers report different numbers because they count differently. Some count execution layer nodes, some count
> every node seen over a day or a week instead of in one crawl, and some include nodes that did not answer." A count
> of reachable nodes at one moment, a count of all node IDs seen in a week, and a count of IP addresses are three
> different quantities. The 2024 paper found 28,998 node IDs, 20,240 IP addresses and 8,941 reachable IP addresses
> over the same three days.

### 24.8.3 Sentries and listeners

A **sentry** (in the measurement sense: a node that only records, not the CometBFT proxy of section 24.5.5) runs a
normal client with extra logging and keeps many peers. ethPandaOps runs **Xatu**, a set of sentries whose data feed
the propagation studies of Chapter 16; the June 2024 study by ProbeLab used Ethereum Foundation sentries in Finland,
the United States and Australia. ProbeLab's **Hermes** is a gossipsub tracing node that logs every control message.

What sentries see: when each message reached them, from which peer, how many copies, and which control messages
(IHAVE, IWANT, GRAFT, PRUNE) were exchanged. From Hermes traces on Holesky in 2024, ProbeLab found that sent IHAVE
messages used 23.4 % of the node's total bandwidth, received IHAVE messages 42 % of its inbound bandwidth, and
duplicate messages about 31 % of its inbound bandwidth (7.3 % of the total). The post's other 42 % figure, for
duplicates received and generated together as a share of total bandwidth, is an estimate (Chapter 20). The authors note
that their Hermes configuration does not represent a standard node.

What sentries cannot see:

- **when a message was published.** Studies use the first sighting by any sentry as a proxy; ethPandaOps defines
  dispersion from "the earliest sighting by any Xatu sentry". A late first sighting can mean a late release or a slow
  path;
- **a typical node.** Sentries sit in data centres with many peers. A home node in Lisbon with 50 peers receives later
  and fewer copies;
- **the inside of other nodes**, for example which messages they ignored.

Sentries must also obey the rules they measure. Since gossipsub v1.1, a node that only listens and never forwards
gets a low score; a client developer said in 2021 that peer scoring "would kick them out and blacklist them", and
the author of a passive inspector said the v1.1 rules "made such possibility useless". In a 2024 Holesky trace about
80 % of Hermes's peers dropped the connection within a few seconds (partly, the authors note, because of connection
spikes near the end of the trace). So a sentry relays like any node. That is why the
deanonymisation listener of section 24.5 and a measurement sentry are the same kind of program: each is a
well-behaved node that writes everything down.

### 24.8.4 Public datasets and testbeds

Some numbers come from outside the peer-to-peer network:

- **The beacon state**, through any beacon node's API, gives exact validator counts and duties: 786,795 active
  validators on 18 November 2026.
- **Relay data.** MEV-Boost relays publish bids and delivered payloads. The timing-games study of 2023 used almost
  185,000 slots and over 150 million bids from one relay (Chapter 16).
- **Entity labels** (deposit addresses, fee recipients, public lists) let researchers check whether a located node
  really belongs to a staking pool, as Heimbach et al. did.
- **Testbeds** measure software under controlled attack: Testground (the gossipsub v1.1 evaluation on more than 5,000
  virtual machines), the Shadow simulator (used for the fast payload broadcast study), simnet (SPREAD), Kurtosis
  devnets (partial messages). They can create attacks that nobody may run on mainnet, but they show the protocol, not
  the network.
- **Two simulation studies of November 2026** stand behind later chapters. SEACAST's research harness runs the Prysm
  client and a modified go-libp2p-pubsub over 500 simulated nodes on a virtual clock, with a cross-check under Shadow
  (Chapter 35, Sections 35.2 and 35.10). The dc-networking study runs 2,048 rust-libp2p gossipsub nodes in a patched
  Shadow, with packet loss, churn and client-specific scoring, to test post-quantum votes (Chapter 36, Section 36.3).
  One of its patches fixed a Shadow bug that applied a host's download limit to its uploads, so older Shadow results
  for home uplinks need that check. The dc-networking study simulates no attackers.

### 24.8.5 The main numbers

Table 24.5 collects the numbers this chapter and its neighbours rely on, each with its instrument and date.

Table 24.5 - Measured properties of Ethereum's networks

| Quantity | Value | Instrument | Date |
|---|---|---|---|
| Reachable consensus-layer nodes | 8,115 (8,141 one day later) | ProbeLab Nebula crawl of discv5 | 2026-11-17 (-18) |
| Same, yearly averages | 8,431 (range 7,923-9,465) in 2025; 8,109 (7,725-8,580) in 2026 to 18 November | ProbeLab | 2025-2026 |
| Reachable execution-layer nodes | 9,546 (9,552 one day later) | ProbeLab crawl | 2026-11-17 (-18) |
| Consensus-layer IPs seen vs reachable | 16,500 vs about 8,100 per day | crawl by Heimbach et al. | May 2024 |
| Most common client / country | Lighthouse (consensus), Geth (execution); United States for both | ProbeLab | November 2026 |
| Located validator nodes by region | Europe 46.79 %, North America 38.05 %, Asia 9.95 %; United States 33.03 %; about half in clouds | Heimbach et al. | May 2024 |
| Located validators in clouds | about 90 % | Heimbach et al. | May 2024 |
| Active validators | 786,795; 679,424 five weeks later | beacon API | 2026-11-18; 2026-12-23 |
| Available bandwidth, slot seconds 1-4 | mean 18-23 Mbit/s; 60 % of EU/US nodes above 20 Mbit/s, 20 % in Australia | ProbeLab | December 2024 |
| Gossip overhead | sent IHAVE 23.4 % of total bandwidth; received IHAVE 42 % and duplicates about 31 % of inbound | Hermes, Holesky | 2024 |
| Duplicates per block | mean 3 before IDONTWANT, 2 after; tail from 34-40 to 6-8 | Hermes, Sydney | May 2025 |
| Gossipsub diameter | 7 hops | ProbeLab model | January 2025 |
| Block arrival before 4 s | 98 % | Xatu sentries (FI, US, AU) | June 2024 |
| Block arrival | p50 1.9 s, p99.9 3.8 s, 99.94 % within 4 s | ethPandaOps | 2026-02-05 |
| Block dispersion after first sighting | median 104-348 ms, p99 427-1,248 ms (9-238 KB) | ethPandaOps, 50,318 blocks | 2026-04-25 to 05-02 |
| Execution vs consensus bandwidth | execution about 4-5× consensus, driven by the blob pool | devnet measurement cited in EIP-8070 | Fusaka devnet 5 |
| Reorgs in the first slot of an epoch, Hoodi test network | about 3.6 % after the Glamsterdam fork, 1.1 % before | first look, reported in the chat of ACDT #108 | December 2026 |

Four remarks on reading this table. First, the node counts are counts of reachable machines; the number of
machines that run Ethereum is larger, perhaps about twice as large if the 2024 ratio of seen to reachable still
holds, but no source measures that today. Second, client and country shares are published on dashboards as charts;
the sources of this book contain only the leading entries, so we do not quote percentages. Third, the geography of
validators (Europe, clouds) and of nodes (more North America, half residential) differ, because a few cloud machines
run many validators each (one located peer hosted over 19,000). Fourth, the Hoodi numbers were given in a call six days
after that fork (15 December 2026), before a written report. Most of the change seemed to come from one client, the
cause was still open, and the rate of missed blocks had not changed. Hoodi is a test network, so its rate is a reason
to look closer and not a forecast for mainnet.

## 24.9 What changes in the post-quantum era

A quantum attacker (Chapter 25) adds two capabilities to Mallory's budget of section 24.1: she can derive any node's
private key from its public node ID, and she can decrypt recorded sessions. Chapter 38 works out the consequences for
each handshake. For the four goals of this chapter, the result is uneven:

- **Isolate.** This goal gains the most. With forged identities Mallory can impersonate *specific* nodes: the
  bootnodes hard-coded in clients, the signer of a DNS list, or the trusted peers of a validator. Chapter 38 (Table
  38.1) ranks impersonation as the more damaging threat for the network for exactly this reason. Today a DNS list
  can be poisoned only by fooling its crawler (section 24.2.5), as long as nobody can forge its secp256k1 signature.
  On 3 December 2026 Justin Drake of the Ethereum Foundation wrote that secp256k1 "can no longer be considered
  unconditionally safe"; no attack is published (Section 25.9.3). With a quantum computer, Mallory could sign a false
  list herself.
- **Silence and exhaust.** Post-quantum messages are larger. A leanXMSS signature has 2,264 bytes (the scheme is under
  audit, so the size is not final), against 96 bytes for BLS: about 24 times as much (2,264 / 96 ≈ 23.6). The
  paragraphs below follow what the first post-quantum fork, Izar, makes of this.
- **Learn who a validator is.** The attacker gains nothing here from the quantum computer. The 2024 deanonymisation
  used timing and subscriptions, not cryptography, and a decrypted recording adds metadata that a peer already sees in
  plaintext. But Izar changes the subnets, and with them the leak; see below.
- **Hide the proposer.** Whisk is built on BLS12-381 points and an elliptic-curve shuffle argument, so it would not
  survive a quantum computer. Any future secret leader election must be designed again on post-quantum primitives.
  The same holds for mixnets: Sphinx-style packets use Diffie-Hellman for per-hop keys and would need KEM-based
  variants.

Izar carries **PQ Orbit** (EIP-8558), Scheduled on 22 December 2026 without a date: 256 validators vote per slot, all
votes travel on one subnet that every node follows, and the block contains the signatures one by one (Chapter 31,
section 31.6). The next three paragraphs are our reading of what this means for Mallory, not text from the
specification.

**Checking stays cheap, and the counts are bounded.** Checking a leanXMSS signature takes 126 calls of the Keccak
permutation (Chapter 26). A node checks 256 votes per slot and at most 1,024 vote signatures in a block. No SSZ type
limits the number of signatures, so the gossip rules of `beacon_block` count them before any signature is checked and
`REJECT` a block with too many. There are no aggregate proofs to check. The designs that aggregate, which no fork
includes, have them: a few hundred kilobytes each and about 8 ms per check on a fast laptop (leanVM, 22 December 2026;
Chapter 27). There the cost ratio of section 24.4.1 would move towards Mallory.

**The block becomes the weak point.** A normal block carries 256 × 2,264 B ≈ 0.58 MB of signatures. A home proposer
that sends it to 8 mesh peers over 20 Mbit/s needs 8 copies × 0.58 MB × 8 bit / 20 Mbit/s ≈ 1.9 s for these bytes
alone. After missed slots the votes wait, and a block can carry four slots' worth, 2.32 MB, which takes about 7.4 s.
So an attacker who silences three proposers in a row makes the fourth block harder to deliver as well.

**The backbone fingerprint disappears, the timing leak stays.** With one subnet that every node serves, no vote is ever
outside a node's backbone, so the method of section 24.5.3 has no signal; it is the case that condition C2 excludes
today. The timing leak of section 24.5.4 remains. It is strongest for the core, the 7,168 validators that vote in every
epoch: their 225 votes per day give a listener as many samples as today. A validator outside the core votes only when
it is drawn into the orbit of 1,024. If 200,000 validators wait outside the core, that happens about once in 195 epochs
(200,000 / 1,024), a little more than one vote per day.

## 24.10 Back to the opening problem

We asked what Mallory gets for her money. The answer depends on her goal.

To isolate a node she needs tens of IP addresses and weeks of patience; the defences shipped since 2018 raised the
price but tie it to IPv4 scarcity, not to stake or identity. To silence or exhaust a node she meets the strongest
defences: validation before forwarding, guards bound to validators and slots, flood publishing, and peer scores,
though the scores are tuned by each client and specified by none. To learn who a validator is, four rented machines
and three days were enough in 2024, and no protocol fix has shipped since; the secret leader election that would have
made the knowledge less useful was never scheduled and its specification was removed in 2026. Network anonymity keeps
failing on the same triangle of anonymity, latency and spam resistance.

The measurer's view showed the limits of all such statements: each number comes from an instrument with a blind
spot, and the instrument that measures is often the instrument that attacks.

One new problem appears at the edge of this chapter. Several defences and leaks depend on keys that rest on elliptic
curves: node identities, the signer of a DNS list, BLS signatures checked by every guard, the shuffle of Whisk. Part V
asks what happens when those keys break, starting with Chapter 25.

## Summary

- Ethereum's networks assume hostile peers that cannot be recognised by identity, only by behaviour, because node
  IDs are free and membership is open.
- Eclipse attacks on discovery went from two IP addresses (2018) to two /24 subnets (2019) to 28 IP addresses over 100
  days plus slot hijacking (2026); geth's repairs moved from table limits to connection management with induced
  churn and CHAMP.
- Gossipsub v1.1 resisted network-wide eclipse, cold boot and covert flash attacks in a 2020 testbed with 4,000
  Sybils, but its scoring parameters are tuned per client and were never specified.
- Denial-of-service guards on the consensus layer bind messages to validators and slots; on the execution layer they
  are economic and local, because anybody can create accounts.
- An IGNORE costs the attacker as much bandwidth as it costs the victim, while an expensive invalid message is
  acceptable only because REJECT lowers the sender's score quickly.
- Attester slashings are checked against one aggregate key, so one recovered key could slash a third of the stake;
  EIP-8560 makes nodes refuse them from Glamsterdam (26 January 2027) until Izar, and in that time conflicting votes
  carry no automatic penalty.
- The per-node backbone rule lets a listener recognise a node's own votes on subnets outside its backbone; four
  nodes over three days located more than 15 % of validators in May 2024.
- Whisk, the single secret leader election, was specified and benchmarked, then left Stagnant and removed from the
  consensus specifications in March 2026; since Fulu the proposer schedule is public two epochs ahead.
- Transaction origin is exposed to first-spy listeners; users who need privacy send to builders instead, which moves
  trust rather than removing it.
- Dandelion++, Tor and mixnets add seconds of delay or weaken eclipse defences; SPREAD trades a modest gain in
  anonymity for no extra latency and is an experimental libp2p extension only.
- Crawlers count reachable machines, sentries see arrival times at their own position, and neither sees validators,
  NATed nodes or publication times directly.
- PQ Orbit, Scheduled for Izar, puts all votes on one subnet that every node serves. That removes the backbone
  fingerprint but not the timing leak, and it makes the block the largest thing a home proposer must send in time.

## Check yourself

1. Mallory controls 28 IP addresses and wants to eclipse a restarting execution node. Which defences of Table 24.2
   does she have to beat, and which one is new since 2025?
2. Why does a lookup that returns only attacker nodes still not guarantee an eclipse in geth?
3. Compute how many votes per day point at Bob's node if Bob runs one validator and his node serves 4 subnets instead
   of 2. What does condition C1 become?
4. An attacker sends aggregates that each take 14 ms to reject. Compute the CPU cost for the victim per Mbit/s of
   attack traffic, and name the mechanism that keeps this attack short.
5. Why is IGNORE without penalty not a free spam channel?
6. Why would stake-weighted peering make validator deanonymisation worse?
7. Whisk's anonymity set is 8,192 validators. Why does EIP-7441 translate it into about 2,108 nodes, and why does the
   node count matter more?
8. A study reports that "the median block reaches all sentries 300 ms after the first sighting". What two things can
   this number not tell you?
9. Why does an anonymity layer that encrypts gossip content end to end conflict with Ethereum's spam defences?
10. Which of the four attacker goals gains most from a quantum computer, and why?
11. Mallory can recover exactly one BLS private key. Why does she choose the sum of many public keys and not the key of
    the largest validator, and why does EIP-8560 leave proposer slashings active?

### Answers

1. The /24 table limits, the inbound cap and same-IP throttle of 2018-2019, and the DNS list's crawler; new is
   induced churn (2025) with CHAMP protection (2026), which reopens slots she may have taken.
2. A lookup only yields dial candidates. The node must still connect, and its outbound slots, inbound limits and
   churn decide who becomes a peer.
3. 225 × (64 − 4)/64 ≈ 211 votes per day. C1 needs a share above 0.9 × 60/64 ≈ 0.84.
4. 1 Mbit/s is 125,000 bytes/s, or about 254 aggregates of 493 bytes, which need 254 × 14 ms ≈ 3.6 core-seconds per
   second: more than three cores. REJECT lowers the peer's score, and the peer is pruned and disconnected.
5. An ignored message is not forwarded, so the damage stays on one link and equals the attacker's own bandwidth;
   there is no amplification.
6. Every validating node would have to prove its stake on the network layer, which publishes the mapping from
   validators to addresses; with a public proposer schedule, that is a list of targets per slot.
7. Many validators share a node; an attacker floods machines, not keys. Under the assumption that 20 % of nodes run
   80 % of validators, 8,192 keys sit on about 2,108 machines.
8. When the block was published (first sighting is a proxy), and how a typical home node with fewer peers fares
   (sentries are well connected data-centre nodes).
9. Nodes validate before forwarding and penalise invalid messages; if they cannot read the content, they cannot
   validate, so invalid messages would be amplified unless a replacement such as RLN is added.
10. Isolation: forged identities let Mallory impersonate bootnodes, DNS list signers and trusted peers. Learning who
    a validator is barely changes, because it rests on timing.
11. An attester slashing is verified against the sum of the listed keys, so the private key of one sum slashes up to
    131,072 validators, while a validator's own key slashes only that validator. A proposer slashing always uses the
    key of one validator, so it has no such leverage, and it is still needed against proposers that publish two blocks.

## Terms introduced

- **Amplification** - the multiplication of one message into many copies by relays, which makes forwarding before
  validation dangerous.
- **Attack net** - a public test network run before beacon chain genesis on which participants could attack clients
  for bounties.
- **Blobpool poisoning** - an attack in which attacker peers announce a blob transaction only to the victim, so it
  enters the victim's pool but never spreads and the sender's later transactions become gapped elsewhere.
- **Censorship attack** - an attack in which Sybil peers behave well for all traffic except the messages of one
  target, which they drop.
- **CHAMP** - geth's protection of its most useful peers from induced churn, measured by chain-anchored criteria such
  as first delivery of later-included transactions.
- **Cold boot** - the attack scenario in which Sybils and honest nodes join a new network together (or the Sybils
  first), so no peer score history exists.
- **Covert flash attack** - an attack in which Sybils behave well long enough to gain score and then attack together.
- **Crawler** - a program that walks the discovery network to find and count reachable nodes and read their records.
- **Disjoint-path lookup** - a lookup run along several paths that share no intermediate node, so that one honest path
  suffices.
- **Eclipse attack** - an attack that gives a victim only attacker-controlled peers.
- **First-spy estimator** - guessing the origin of a message as the peer that first delivered it to one of the
  attacker's listener nodes.
- **Induced churn** - deliberately dropping a random peer from time to time when connection slots are full, so that
  no peer set freezes.
- **Rate-limiting nullifier (RLN)** - a zero-knowledge construction that limits how many messages an anonymous sender
  may publish per period.
- **Sampling noise** - an extra random column (`C_extra` = 1) that a blobpool sampler requests from a provider to
  catch providers that store only predictable columns.
- **Sentry (measurement)** - a well-connected node that runs a normal client with extra logging to record message
  arrival times.
- **Single secret leader election (SSLE)** - a leader election in which exactly one validator is chosen per slot and
  only that validator knows it until it proves it.
- **SPREAD** - an experimental gossipsub extension that hides a message's origin with a random walk inside a cluster
  of nearby nodes, then spreads it along geographically directed hops.
- **Tracker** - in Whisk, a re-randomisable pair `(rG, krG)` that identifies a validator's proposer slot only to the
  holder of the secret k.
- **Whisk** - the shuffle-based SSLE proposal for Ethereum (EIP-7441), specified and benchmarked, never scheduled,
  and removed from the consensus specifications in March 2026.

## Sources and further reading

Primary sources and papers:

- Heimbach, Vonlanthen, Villacis, Kiffer, Wattenhofer, "Deanonymizing Ethereum Validators: The P2P Network Has a
  Privacy Issue", https://arxiv.org/abs/2409.04366 (v2, 2025-02-01); USENIX Security 2025,
  https://www.usenix.org/conference/usenixsecurity25/presentation/heimbach - the backbone leak, method, numbers,
  mitigations. Excerpt: `sources/raw/p2p-foundations/attack_deanon_validators_2024.md`.
- Vyzovitis et al., "GossipSub: Attack-Resilient Message Propagation in the Filecoin and ETH2.0 Networks",
  https://arxiv.org/abs/2007.02754 (2020) - attack classes and the testbed results of section 24.2.6.
- Marcus, Heilman, Goldberg, "Low-Resource Eclipse Attacks on Ethereum's Peer-to-Peer Network",
  https://eprint.iacr.org/2018/236 - the 2018 eclipse attacks.
- Henningsen et al., "Eclipsing Ethereum Peers with False Friends", https://arxiv.org/abs/1908.10141 (2019).
- Shi et al., "Eclipse Attacks on Ethereum's Peer-to-Peer Network" (WWW 2026), https://arxiv.org/abs/2601.16560 -
  DNS list poisoning and slot hijacking.
- EIP-7441, "Upgrade block proposer election to Whisk" (Stagnant), `sources/_clones/EIPs/EIPS/eip-7441.md`;
  discussion at https://ethereum-magicians.org/t/eip-7441-upgrade-block-proposer-election-to-whisk-ssle/15316 -
  mechanism, anonymity set, rejected alternatives. Removal of the feature specification: consensus-specs PR #4977,
  https://github.com/ethereum/consensus-specs/pull/4977 (merged 2026-03-06).
- EIP-8070, sparse blobpool, https://eips.ethereum.org/EIPS/eip-8070 - withholding attacks and sampling noise.
- EIP-8560, "Temporarily Disable Attester Slashings", https://eips.ethereum.org/EIPS/eip-8560; discussion at
  https://ethereum-magicians.org/t/eip-8560-temporarily-disable-attester-slashings/30800 - the forged slashing, the
  options and the numbers of section 24.4.6.
- EIP-8558, PQ Orbit, https://eips.ethereum.org/EIPS/eip-8558, and consensus-specs `specs/izar/p2p-interface.md` - one
  vote subnet and the signature counts of section 24.9.
- SPREAD specification (libp2p, r0 2026-02-13), `sources/raw/cl-networking/libp2p-gossipsub-spread.md` - design and
  evaluation of Table 24.4.
- consensus-specs `specs/phase0/p2p-interface.md`, https://github.com/ethereum/consensus-specs - validation rules and
  the rationale quoted in Table 24.3.
- Schwarz-Schilling et al., "Time is Money: Strategic Timing Games in PoS Protocols", https://arxiv.org/abs/2305.09032
  - relay data as a measurement source.

Forum posts, measurements and other material:

- G. Kadianakis, "Whisk: A practical shuffle-based SSLE protocol for Ethereum", https://ethresear.ch/t/11763 (2022).
- "How I learned to stop worrying about the DoS and love the chain", https://ethereum-magicians.org/t/9941 (2022) -
  validator privacy and DoS.
- "Packetology: Validator Privacy", https://ethresear.ch/t/7547 (2020) - the first public validator-to-IP mapping.
- PSE, "Ethereum consensus layer validator anonymity using Dandelion++ and RLN - conclusion",
  https://ethresear.ch/t/12698 (2022) - why Dandelion++ was judged infeasible.
- "A Tor-based Validator Anonymity Approach (incl. comparison to Dandelion)", https://ethresear.ch/t/14134 (2022).
- "Privacy Problems in the P2P Network and What They Tell Us", https://ethresear.ch/t/20463 (2024) - authors' summary
  of the deanonymisation paper.
- "SPREAD: Extending GossipSub with Efficient Anonymous Dissemination", https://ethresear.ch/t/25343 (2026).
- C. Kiraly, "CHAMP: Hardening the Mempool with Chain-Anchored Multi-Dimensional Peer Protection",
  https://ethresear.ch/t/26074 (2026).
- ProbeLab, Ethereum dashboards, https://probelab.io/ethereum/ and https://probelab.io/ethereum/topology/consensus/
  (read 2026-11-18) - node counts and the counting rule.
- ProbeLab, "Gossipsub Message Propagation Latency", https://ethresear.ch/t/19982; "Ethereum Node Message Propagation
  Bandwidth Consumption", https://ethresear.ch/t/19952; "Bandwidth Availability in Ethereum",
  https://ethresear.ch/t/21138; "Gossipsub Network Diameter Estimate", https://ethresear.ch/t/21561; "Impact of
  IDONTWANT in the number of duplicates", https://ethresear.ch/t/22652.
- ProbeLab (srene), "Probing Ethereum nodes using Sonar", https://ethresear.ch/t/26268 (19 November 2026) - the
  one-node probe of section 24.8.2.
- ethPandaOps, "Bimodal Aggregate Attestations",
  https://investigations.ethpandaops.io/2026-02/bimodal-aggregate-attestations/ (2026) - the IGNORE delay of section
  24.3.2.
- Ethereum Foundation, public attack nets, https://github.com/ethresearch/public-attacknets (2020).
- Discord transcripts: `sources/discord/archive/networking.md` (privacy, Tor, scoring), `attacknets.md`,
  `single-secret-leader-election.md`, `allcoredevs/2023.md` and `consensus-dev/2023.md` (May 2023 non-finality),
  `allcoredevs/2024.md` (September 2024 blob reorg), `discv5-focus.md` (May 2020 discovery spam).
