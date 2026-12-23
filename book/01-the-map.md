# Chapter 1. The map: two networks, one chain

> **In one paragraph.** Ethereum has no central server. About 9,000 computers, run by strangers, must agree on one
> chain of blocks, and they must do it again every 12 seconds. This chapter shows the whole machine at low resolution:
> what a node is, why it speaks on two different peer-to-peer networks, what kinds of messages travel and how large they
> are, and what happens during one slot. It names the four constraints that explain most design decisions in this
> book, and it shows which parts a quantum computer would break. Every later chapter enlarges one area of this map.

**You need:** nothing. **You will meet again:** everything; each section points to the chapters that explain it in full.

## 1.1 A message with a deadline

Picture a small computer in a flat in Lisbon. It is connected to a home router, on a line with 100 Mbit/s download
and 20 Mbit/s upload. It runs an Ethereum node, and its owner has staked 32 ETH, so the node is also a validator.
We call it **the home node**, and we will return to it throughout the book.

Every 12 seconds, somewhere in the world, one validator is chosen to propose a block. The home node must receive that
block, check it, decide whether it agrees, sign a short vote, and send the vote out. It has about four seconds for
all of this. On 18 November 2026 there were 786,795 active validators. Each of them votes once in every period of 32
slots, so in each slot about 24,600 votes are produced (786,795 / 32). These votes must reach the validator that
proposes the next block before that block is built. (The number falls as owners merge or withdraw validators: on 23
December 2026 it was 679,424. All worked examples of this book keep the count of 18 November.)

Now look at what the home node does not have. It has no list of the other validators' addresses. It has no server
to ask for the newest block. It does not know which of the machines it talks to are honest. Some of them may be
controlled by one person who wants to isolate it, slow it down, or feed it false data. And it cannot upload much: at
20 Mbit/s it can send about 2.5 megabytes per second.

So the problem of this book is easy to state and hard to solve:

> How do thousands of computers that do not trust each other find each other, pass every new block and every vote to
> everybody within a few seconds, and do so on home internet connections, with no machine in charge?

The answer is a **peer-to-peer network**: a network in which every participant is both a client and a server, and
messages reach everybody by being passed from neighbour to neighbour. Ethereum has two of them. To see why, we first
look inside one node.

## 1.2 What a node is

A **node** is one participant's set of programs that follows the chain. Since September 2022 a full Ethereum node is
made of two programs, and a validator adds a third.

```mermaid
flowchart TD
    CLN(["the consensus-layer<br/>network (libp2p)"])
    CC["<b>consensus client</b><br/>follows the beacon chain,<br/>decides which chain wins"]
    VC["<b>validator client</b><br/>holds the keys,<br/>signs duties"]
    EC["<b>execution client</b><br/>executes transactions,<br/>keeps accounts and state"]
    ELN(["the execution-layer<br/>network (devp2p)"])
    CLN ~~~ CC
    CC -- "blocks, votes,<br/>blob data" --> CLN
    CC <--> VC
    CC --- |"Engine API<br/>(local, authenticated)"| EC
    EC -- "transactions,<br/>state for sync" --> ELN
```

The rounded boxes are the two networks; the square boxes are the three programs of one node. Only the consensus
client and the execution client connect to a network, each to its own.

The **execution client** runs transactions. It keeps the **state**: every account balance and every contract's
storage. It also keeps the **transaction pool**, the set of transactions that users have sent but that are not yet in
a block. Geth, Nethermind, Besu, Erigon and Reth are execution clients. Together they form the **execution layer
(EL)**.

The **consensus client** decides which chain of blocks is the valid one. It follows the **beacon chain**, the chain
of consensus blocks that started on 1 December 2020. It tracks the validators, their votes and their rewards.
Lighthouse, Prysm, Teku, Nimbus, Lodestar and Grandine are consensus clients. Together they form the **consensus layer
(CL)**.

The **validator client** holds the validator's signing keys. It asks the consensus client what its duties are and
signs blocks and votes. It does not speak to the network itself.

The two main programs talk to each other through the **Engine API**. This is a set of local remote procedure calls
that the consensus client sends to the execution client: "execute this block and tell me if it is valid", "this is
now the head of the chain", "build me a block". The Engine API is not a network protocol between nodes. It connects
two programs of one operator, normally on the same machine, and both sides prove who they are with a shared secret.
Chapter 13 (The Merge and the Engine API) explains it.

Each of the two main programs has its own connections to the outside world. This is the first surprising fact about
Ethereum networking, and it deserves a section.

## 1.3 Two networks

An Ethereum node takes part in two separate peer-to-peer networks at the same time. They use different software
libraries, different handshakes, different message encodings and different sets of peers. They were designed five
years apart by different people, and they solve the same problems in different ways.

The **execution-layer network** is the older one. It started with Ethereum itself in July 2015. Its family of
protocols is called **devp2p**. On this network, execution clients exchange transactions that wait for inclusion, and
they serve old blocks and state to nodes that are catching up.

The **consensus-layer network** started with the beacon chain in December 2020. It is built on **libp2p**, a
networking library that was created for another project (IPFS) and adapted to Ethereum's needs. On this network,
consensus clients exchange new blocks, votes and blob data.

Both networks must solve the same four tasks. Table 1.1 shows how each one does it. Do not try to remember the names
now. The point is the shape: four tasks, two complete sets of answers.

Table 1.1 - The four tasks of a peer-to-peer network and Ethereum's two sets of answers (mainnet, November 2026)

| Task | Execution layer (devp2p) | Consensus layer (libp2p) | Chapters |
|---|---|---|---|
| Find peers (**discovery**) | discv4 and discv5 over UDP, lists published in DNS | discv5 over UDP | 4, 8, 18 |
| Open a secure connection (**transport**) | RLPx over TCP, its own encrypted handshake | TCP with the Noise handshake, or QUIC with TLS 1.3 | 6, 9, 17 |
| Spread new data to everybody (**dissemination**) | the `eth` protocol: announce transaction hashes, peers fetch what they lack | gossipsub: a publish/subscribe mesh with topics | 5, 10, 11, 19-21 |
| Fetch old data on request (**sync**) | `eth` and `snap` request messages | request/response protocols | 12, 22 |
| Encode messages | RLP, compressed with Snappy | SSZ, compressed with Snappy | 3 |

Why two networks? Because of history. Until September 2022 Ethereum was secured by proof-of-work, and there was only
the execution layer. Miners produced blocks, and blocks travelled on devp2p. The beacon chain was built separately and
ran in parallel for almost two years. Its designers chose libp2p in 2018-2019 (Chapter 17 explains why). On 15
September 2022 the two were joined in an event called **the Merge**: the beacon chain took over the job of deciding
which blocks are valid, and the old execution clients became the engines that execute them. Block propagation moved
to the consensus-layer network. The transaction pool and state sync stayed where they were.

> **Design decision: two networks instead of one**
>
> - **The question.** At the Merge (2022), how should the running proof-of-work network of execution clients be
>   connected to the beacon chain, which had its own network since 2020?
> - **The options.** (a) One integrated client and one network that carries everything. (b) Keep both networks and
>   both client families, and connect each pair locally through a new interface. (c) Carry consensus messages on
>   devp2p as new `eth` protocol messages and retire the libp2p network.
> - **The choice and the reason.** Option (b). The Merge specification (EIP-3675) removed block gossip from the
>   execution network and changed nothing else there. Execution clients held years of optimised, tested code and all
>   user-facing interfaces; changing as little as possible in them made the most dangerous upgrade in Ethereum's
>   history smaller. The beacon network was already running on mainnet.
> - **If we had chosen differently.** A single network would have meant rewriting the networking of one client family
>   before the Merge, and a delay of unknown length. In exchange, a node today would have one discovery system
>   instead of two, one set of peers instead of two, one handshake to keep secure, and one place to defend. The cost
>   of option (b) is paid every day: blob data is announced on one network and voted on in the other, so it must cross
>   the Engine API (Chapter 23), and every post-quantum change must be made twice (Chapter 38). The wish to unify
>   has returned: the roadmap sketch known as the strawmap (version of 14 December 2026) lists "p2p unification"
>   for the fork it calls L*, around the middle of 2029 (Chapter 32).
> - **Status.** Mainnet since the Merge, 15 September 2022.

One consequence is worth saying early. The two networks are not two views of one set of machines. A crawler run by
the research group ProbeLab counted 8,115 consensus-layer nodes and 9,546 execution-layer nodes on 17 November 2026.
The home node has perhaps 50 execution-layer peers and 100 consensus-layer peers, and they are in general different
machines.

## 1.4 What travels

Table 1.2 lists the main kinds of messages. Sizes and rates are for mainnet in November 2026. Each row is the
subject of at least one chapter.

Table 1.2 - What travels on Ethereum's two networks (mainnet, November 2026)

| What | Network | Typical size | How often | How it spreads | Chapter |
|---|---|---|---|---|---|
| Transaction | EL | a few hundred bytes | about 300 per block (314 sender nonce changes per block on average in an October 2026 sample) | pushed to a few peers, announced by hash to the rest | 11 |
| Blob transaction | EL | 128 KiB per blob, up to 6 blobs | up to 21 blobs per block | announced only; peers fetch | 11, 23 |
| Beacon block | CL | about 80 KiB compressed (mostly the execution payload: 79 KiB average, October 2026) | one per slot (12 s) | gossip on one topic | 16, 19 |
| Data column sidecar | CL | about 2 KiB per blob in the block | 128 columns per block | gossip on 128 subnets | 23 |
| Attestation (one vote) | CL | 240 bytes | about 24,600 per slot | gossip on 64 subnets | 21 |
| Aggregate (many votes in one) | CL | a few hundred bytes | up to about 1,000 per slot | gossip on one topic | 21 |
| Old blocks, state, columns | both | megabytes per request | when a node syncs | request and response | 12, 22 |
| Node records | both | at most 300 bytes | continuously | discovery queries | 8, 18 |

Some words in this table need a first definition.

A **slot** is a period of 12 seconds in which one validator may propose one block. An **epoch** is 32 slots, or 6.4
minutes.

An **attestation** is a validator's signed vote. It says which block the validator sees as the head of the chain and
which checkpoints it supports for finality. Every active validator attests exactly once per epoch. The 240 bytes are
the size of the `SingleAttestation` object: 16 bytes of indices, 128 bytes of vote data and a 96-byte signature.

An **aggregate** is one attestation that stands for many. The signature scheme of the consensus layer, called BLS,
has a special property: many signatures on the same message can be added together into one signature of the same
size, 96 bytes. A list of bits says who signed. This property is the reason why 790,000 validators can vote at all.
Chapter 2 introduces it and Chapter 21 shows the whole pipeline. Keep it in mind: it is the first thing that the
post-quantum transition takes away.

A **blob** is a 128 KiB package of data that a transaction can carry for the use of layer-2 systems. Nodes do not
execute blobs; they only guarantee that the data was published. Since the Fulu upgrade (December 2025), a node no
longer downloads all blob data. Each blob is extended with an error-correcting code and cut into 128 pieces. Piece
number *i* of every blob in a block forms **column** *i*, and each node downloads only a few columns. This scheme is
called PeerDAS. Chapter 23 explains it.

**Gossip** is the way new data spreads: a node that receives a new valid message passes it on to a few of its peers,
who do the same. A **topic** is a named channel for one kind of message; a node receives only the topics to which it
subscribes. A **subnet** is one of several parallel topics that split a large stream of messages, so that no node
has to carry all of it.

Three observations about Table 1.2 will return many times.

**First: the messages differ by a factor of a million in number and by a factor of a thousand in size.** One block of
80 KiB per slot. About 24,600 votes of 240 bytes per slot. Megabytes of blob columns. No single dissemination method
is good for all of them. A large message makes duplicates expensive. A flood of small messages makes per-message
overhead expensive. This is why the table has subnets in some rows and not in others, and why Chapter 5 treats
dissemination as a triangle of duplicates, latency and robustness.

**Second: the votes dominate.** In one slot the unaggregated attestations add up to about 24,600 × 240 bytes ≈ 5.9
MB across the whole network. That is 70 times the block they vote on. The network never sends all of them to
everybody: subnets split them into 64 streams, and aggregation compresses each stream before it is spread globally.
Without aggregation, this design does not work.

**Third: the two networks carry different risks.** The execution-layer network carries data that anyone may create
for free: transactions. Its main problem is spam and denial of service. The consensus-layer network carries data
that only validators may create, and every message must be on time. Its main problem is the deadline.

## 1.5 One slot, end to end

We now follow slot N on today's mainnet. Times are offsets from the start of the slot. Alice is the validator chosen
to propose. Bob runs the home node in Lisbon and is one of the validators assigned to attest in slot N.

```mermaid
sequenceDiagram
    participant A as Alice
    participant P as peers
    participant B as Bob
    participant G as aggregators
    participant N as next proposer
    Note over A: t = 0 s: gets a block,<br/>signs it
    A->>P: block, on the topic<br/>for beacon blocks
    Note over P: every node checks the<br/>proposer's signature,<br/>then forwards the block
    P->>B: block, at t ~ 2 s
    Note over B: Engine API: the execution<br/>client answers "valid"
    P->>B: columns of blob data,<br/>on their subnets
    Note over B: t = 4 s: attestation deadline
    B->>G: attestation, on his<br/>subnet (one of 64)
    Note over B,G: about 24,600 validators do the same
    Note over G: t = 8 s: aggregation<br/>deadline: add up the<br/>signatures
    G->>N: aggregate, on one<br/>global topic
    Note over N: t = 12 s: slot N+1 begins:<br/>best aggregates for<br/>slot N into the new block
    Note over A,N: about 13 minutes later: the block of slot N is final
```

Time runs from top to bottom. The arrows are the messages that travel through the consensus-layer network, from
peer to peer; the notes say what happens inside a node and when. At t = 0 s, Alice's consensus client asks her
execution client (or an outside block builder) for the block, and she publishes it on the gossip topic for beacon
blocks. At about t = 2 s, Bob's consensus client gives the execution part of the block to his execution client
through the Engine API; the execution client runs the transactions and answers "valid". At t = 4 s, Bob's validator
signs an attestation for Alice's block. At t = 8 s, in each committee a few validators, the aggregators, add up the
signatures they collected. Final means that the block can no longer be replaced unless validators with one third of
all stake are willing to lose their deposits.

Each step hides a chapter or more. Here are the questions that the steps raise, and where they are answered.

*How does Alice's block reach about 8,000 consensus-layer nodes in two seconds, when Alice knows only about 100 of
them?* She sends it to about eight peers, and they send it to eight more. A model by ProbeLab of a mesh with 8 links per
node and 9,000 nodes finds that a message reaches everybody in seven such steps. In measurements from 2025, the median
node first saw a block about 1.8 seconds after the start of the slot. Most of that time is not travel: proposers wait
before they publish, because waiting earns them more (Chapter 16). Chapters 19 and 20 explain the mesh, which is called
gossipsub.

*What if Alice's block is late?* Then Bob does not see it before t = 4 s, votes for the previous block, and Alice's
block may be thrown out of the chain. The four-second deadline is therefore the real size limit for blocks, and
every proposal that makes blocks bigger or slots shorter is an argument about these four seconds. Chapter 16 treats
the slot as a time budget.

*Why are there 64 subnets, and who are the aggregators?* Chapter 21.

*What does "final" mean, and why 13 minutes?* Because every validator votes once per epoch, and finality needs
votes from two thirds of all stake, twice. Chapters 14 and 15 explain the consensus protocol, which is called
**Gasper**.

*How did Bob's node know Alice's peers, or any peers?* Discovery: Chapters 4, 8 and 18.

*Where was the transaction pool in all this?* On the other network. Users sent their transactions to execution
clients, which passed them around until a block builder picked them up. Chapter 11.

> **Status (23 December 2026).** The schedule above is the one on mainnet since the Fulu upgrade. The next upgrade,
> Glamsterdam, moves the deadlines: attestations at 3 s, aggregates at 6 s, and the execution part of the block is
> published separately by a builder, due at 6 s. Glamsterdam runs on the test networks Sepolia (since 6 October 2026)
> and Hoodi (since 15 December 2026). On mainnet it starts on 26 January 2027. Chapter 16 has the details.

## 1.6 Four constraints that explain most decisions

When you read a specification, many choices look arbitrary. Why 64 subnets? Why does a node record have a size limit
of 300 bytes? Why is the handshake so complicated? Almost always, the reason is one of four constraints. They are
commitments that the Ethereum community has made about what kind of network this should be. We name them here and
use the names in every later chapter.

**Constraint 1: anyone may join.** A node needs no permission and no identity. Creating a thousand node identities
costs nothing, because an identity is only a key pair. So the network must assume that an attacker controls many
identities. This is called a **Sybil attack**. Every protocol in this book that selects peers, counts answers or
trusts a majority of neighbours had to be designed against it. A related attack, the **eclipse attack**, surrounds
one victim with the attacker's nodes so that the victim sees only what the attacker shows it (Chapters 4 and 24).

**Constraint 2: home nodes must be able to keep up.** Ethereum wants validators that run on ordinary hardware and
ordinary internet lines, like Bob's. EIP-7870 writes this down as numbers: a full node should work with 50 Mbit/s
download and 15 Mbit/s upload, an attesting validator with 50 and 25. A ProbeLab measurement of November 2024 put
the median upload of nodes outside data centres at about 20 Mbit/s. Every design is tested against this line. Many
home nodes also sit behind a router that blocks incoming connections, so reachability is a design problem too.

**Constraint 3: many independent clients.** Ethereum is implemented by more than ten client teams in at least six
programming languages. No single implementation is the reference. A protocol must therefore be simple enough to
specify exactly and to implement many times. Clever designs that only one team could build correctly lose to plain
designs that everybody can.

**Constraint 4: adversaries with money.** There is real value at stake, so attackers will pay. Every message type is
a way to attack: to waste the receivers' bandwidth or processing time, to split their view, or to gain a second of
advantage. A node must be able to judge each message cheaply before it spends resources on it or forwards it.

> **Design decision: many clients instead of one reference implementation**
>
> - **The question.** Who implements the protocol: one team that publishes the software, or several teams that
>   implement a written specification?
> - **The options.** (a) One reference implementation that defines correct behaviour, as in Bitcoin, where almost
>   all nodes run Bitcoin Core. (b) A specification and many independent clients.
> - **The choice and the reason.** Option (b), from the first days of Ethereum, and written into the consensus
>   design: if a client with a bug is used by more than one third of validators, the chain stops finalising; if it
>   is used by more than two thirds, a wrong chain can become final. With several clients of moderate share, one
>   bug stops only a part of the network.
> - **If we had chosen differently.** With one implementation, protocol changes would be faster and the protocols
>   could be more complex and more tightly tuned; some other chains show this. But one bug would stop or corrupt the
>   whole network at once. The price of option (b) is paid in networking more than anywhere else. A consensus client
>   developer remarked in 2025 that peer-to-peer networking "is the biggest hurdle for a new implementation". This is
>   one reason why the consensus layer took an existing library, libp2p, instead of designing its own stack (Chapter
>   17), and it is a central question for any new stack (Chapter 32).
> - **Status.** Practice on mainnet since 2015.

> **Design decision: every node relays, no node is special**
>
> - **The question.** Who carries a new block from the proposer to everybody else?
> - **The options.** (a) The proposer sends the block directly to every node. (b) Validators form a known structure,
>   for example a tree ordered by stake, and pass the block down. (c) Every node forwards new messages to a few
>   randomly chosen peers, and nobody needs to know who the validators are.
> - **The choice and the reason.** Option (c). It works without permission and without a map of validators, it
>   does not reveal which internet address belongs to which validator, and it does not depend on any single node.
> - **If we had chosen differently.** Option (a) fails on arithmetic. A block of 79 KiB sent to 8,115 nodes is
>   79 × 1,024 × 8,115 ≈ 656 MB. On Bob's line of 20 Mbit/s (2.5 MB/s) that takes about 260 seconds, in a slot of
>   12. Option (b) is fast: chains that use it reach block times well under a second. But it requires that
>   validators publish their addresses, which makes each proposer a known target for denial-of-service attacks, and
>   it gives large stakers a better network position than small ones. Ethereum has so far refused both. The cost of
>   option (c) is the subject of Part IV: several hops instead of one or two, duplicate copies of every message,
>   and no simple way to give urgent messages priority.
> - **Status.** Mainnet since 2015 on the execution layer and since 2020 on the consensus layer. Chapter 5 compares
>   the options in full.

## 1.7 Three eras and a calendar

It helps to see the history as three eras, because each one left its protocols in the node that runs today.

**The proof-of-work era, 2015-2022.** One layer, one network: devp2p. Blocks, transactions and sync all used the
`eth` protocol. The designers were a small team, working fast, before most of today's secure-transport standards
existed. Part II of this book covers this network and what it has become.

**The beacon chain era, 2020 to today.** The consensus layer arrives with its own network, takes over block
production at the Merge, and grows new duties: blobs in 2024, data-availability sampling in 2025, and in the next
upgrade a separate role for block builders. Parts III and IV cover the consensus protocol and its network.

**The post-quantum era, in design now.** In 2025 and 2026 the Ethereum research community began to redesign the
consensus layer for a world in which today's signatures can be forged. Part V covers this work. It is unfinished,
and that is why it is the main focus of the book: these are the decisions that are still open.

The consensus layer and the execution layer are upgraded together in **forks**: scheduled changes of the protocol
rules that all nodes apply at the same moment. Each fork has two names, one per layer, and a combined nickname.
Table 1.3 lists the forks that matter for networking.

Table 1.3 - Fork calendar (status on 23 December 2026)

| Fork (CL name / EL name) | Mainnet date | What it changed for the network | Status |
|---|---|---|---|
| Frontier (EL only) | 30 July 2015 | devp2p: discovery, RLPx, the `eth` protocol | Mainnet |
| Phase 0 (beacon chain genesis) | 1 December 2020 | libp2p, gossipsub, attestation subnets | Mainnet |
| Bellatrix / Paris (the Merge) | 15 September 2022 (Bellatrix activated on the CL on 6 September) | blocks move to the CL network; Engine API | Mainnet |
| Deneb / Cancun (Dencun) | 13 March 2024 | blobs, carried as sidecars next to blocks | Mainnet |
| Electra / Prague (Pectra) | 7 May 2025 | smaller attestations, larger validators | Mainnet |
| Fulu / Osaka (Fusaka) | 3 December 2025 | PeerDAS: blob data in 128 columns, sampling | Mainnet |
| Gloas / Amsterdam (Glamsterdam) | 26 January 2027, 14:40 UTC | builders as a protocol role, new slot deadlines, block access lists, a gas limit of 200 million | Scheduled with a date; on the test networks Sepolia and Hoodi |
| Heze / Bogotá (Hegotá) | no date; early 2027 is the aim | accounts and transactions with post-quantum signatures (EIP-8141); a registry of post-quantum validator keys (EIP-8483) | Scheduled; specified; on developer networks |
| Izar (EL name not chosen) | no date; the first half of 2027 is discussed | validators sign with a hash-based signature; PQ Orbit limits the voters to 8,192 per epoch; no sync committees | Scheduled on 22 December 2026; consensus specification merged the same day |
| J*, K*, L* | later | proposals: aggregation of votes by proofs, decoupled consensus, shorter slots, a unified network stack | Proposed |

The names J* to L* are placeholders. They come from the **strawmap**, a draft roadmap that members of the Ethereum
Foundation published and update a few times per year. It is a discussion tool, not a commitment, and this book
treats it that way: as the best public picture of intentions, with dates that are likely to move. The strawmap of
2 November 2026 still expected the post-quantum votes in 2028 or 2029. The version of 14 December puts them into the
fork "I*", late in 2027. That fork got the name Izar, and the developers now aim at an earlier date (Section 25.10.2).

## 1.8 What a quantum computer breaks

A large quantum computer could run **Shor's algorithm**, which finds the private key that belongs to a public key
for every scheme built on elliptic curves or on factoring. No such computer exists today. Estimates of when one
might exist have moved closer in recent years, and nobody can rule out the early 2030s. Chapter 25 gives the
evidence. Table 1.4 shows what the node of Section 1.2 would lose.

Table 1.4 - Ethereum mechanisms and their exposure to a quantum computer

| Mechanism | Cryptography used today | What an attacker with a quantum computer can do | Chapter |
|---|---|---|---|
| User accounts and transactions | ECDSA signatures on the curve secp256k1 | sign transactions for any account whose public key is known | 39 |
| Validator votes and blocks | BLS signatures on the curve BLS12-381 | sign votes and blocks for any validator | 26-31 |
| Aggregation of votes | adding BLS signatures together | the same; and the replacement schemes cannot be added | 27, 28 |
| Commitments to blob data | KZG commitments (pairings) | prove false statements about blob data | 40 |
| Node identity, node records | secp256k1 keys and signatures | pretend to be any node | 38 |
| Encrypted connections | key agreement on elliptic curves | decrypt recorded traffic; take over handshakes | 38 |
| Hashes, symmetric encryption | Keccak-256, SHA-256, AES, ChaCha20 | only a moderate speed-up; 256-bit versions stay safe | 25 |

Two rows of this table are different from the others.

The last row is the good news. Hash functions survive. This is why the replacement signatures that Ethereum is
choosing are **hash-based signatures**: their security rests only on a hash function.

The third row is the hard news, and it is the reason this book exists. A hash-based signature is 2,264 bytes in the
consensus specification branch since 15 December 2026, against 96 bytes for BLS: about 24 times larger (2,264 / 96 ≈
23.6). The signature scheme is under audit, so this size is not final (Chapter 26). And hash-based signatures cannot
be added together. Redo the arithmetic of Section 1.4 with 2,264 bytes: the signatures of 24,600 votes alone become
24,600 × 2,264 = 55,694,400 bytes, about 56 MB per slot (about 59 MB with the rest of each message, Chapter 31), and
no simple operation compresses them. The planned replacement for aggregation is a cryptographic proof that says "I
have seen valid signatures from all these validators". Such a proof takes seconds of heavy computation to produce and
is a few hundred kilobytes in size.

So the post-quantum transition is not a change of one function behind an interface. It changes the sizes, the
number of messages, the time budget and the roles in the network. It reopens decisions that were settled: how many
validators vote in each slot, whether votes for the chain head and votes for finality should be the same message,
how long a slot can be, and whether gossipsub is still the right tool.

There are three designs for a post-quantum consensus layer. **PQ-Gasper** keeps the structure of today's protocol and
replaces the addition of signatures by proofs. **PQ-DC** also separates the two kinds of votes (the name stands for
"decoupled consensus"). **PQ Orbit** avoids aggregation. In each epoch only 8,192 validators vote: about 7,000 seats go
to the largest validators, and about 1,000 are drawn by lot from the others. That is 256 votes per slot, and their
signatures, 256 × 2,264 = 579,584 bytes, travel in the block as they are. On 22 December 2026 the developers chose PQ
Orbit for the fork Izar, because it does not have to wait for a proof system. The price is that less stake stands behind
finality. It is meant as an interim step until aggregation is ready. Chapter 31 explains and compares the three.

That is the map of Part V. To read it with judgement, you need Parts I to IV first: you cannot evaluate a
replacement for a design whose reasons you do not know.

## 1.9 How this book is organised

**Part I, Foundations (Chapters 2-7)**, gives the tools: the cryptography a network engineer needs, the encodings,
the theory of finding peers and of spreading messages, secure transports, and the basics of consensus.

**Part II, The execution-layer network (Chapters 8-13)**, follows devp2p from discovery to the Engine API.

**Part III, Consensus: what the network carries (Chapters 14-16)**, explains Gasper and treats the slot as a
schedule of deadlines.

**Part IV, The consensus-layer network (Chapters 17-24)**, covers libp2p, gossipsub, attestation aggregation,
sync, blob data and attacks.

**Part V, The post-quantum era (Chapters 25-41)**, is the main focus: the threat, hash-based signatures,
proof-based aggregation, the redesigned vote pipeline, lean consensus, the roads to post-quantum finality, the
new network stack ethp2p, the other new broadcast designs (Waggle and SEACAST), the simulations of post-quantum
votes and proofs on the network, the choice between the broadcast designs, and what changes for handshakes,
transactions and blob data.

**Part VI, Synthesis (Chapters 42-44)**, collects every design decision of the book in one catalogue, lists the open
problems, and guides you through the experiments in the `experiments/` folder.

**Part VII, Deep dives (Chapters 45-46)**, opens a black box of the main text in full depth. Chapter 45 rebuilds the two
hash functions of this map, Keccak-256 and SHA-256, from their definitions: every step, every constant, worked
examples, the attacks and the costs. Chapter 46 does the same for discovery: discv5 from the packet to the lookup,
and topic discovery (TopDisc), the extension that lets a node find peers that offer one service.

Each chapter states the problem first, shows the simplest solution and why it fails, and then explains the real
design. Boxes titled "Design decision" record what was chosen, what the alternatives were, and what would have
happened with a different choice. You have already read three of them.

## Summary

- An Ethereum node is two programs with two separate peer-to-peer networks: an execution client on devp2p and a
  consensus client on libp2p, joined locally by the Engine API.
- The split is historical. The Merge of 2022 changed as little as possible in the execution clients, and the price is
  that every networking problem is solved twice.
- Every network must solve four tasks: find peers, open secure connections, spread new data, and serve old data.
- The messages differ enormously: one block of about 80 KiB per slot, about 24,600 votes of 240 bytes per slot, and
  megabytes of blob columns. No single dissemination method fits all of them.
- A slot is a schedule of deadlines: the block must arrive before the votes are due at 4 seconds, and the votes
  must be aggregated before the next block.
- Four constraints explain most design decisions: anyone may join, home nodes must keep up, many independent clients
  must interoperate, and attackers have money.
- BLS aggregation is what lets about 790,000 validators vote every epoch. A quantum computer breaks BLS, and the
  hash-based replacement is about 24 times larger (2,264 against 96 bytes, December 2026) and cannot be aggregated by
  addition.
- The post-quantum transition therefore changes the network design, not only the cryptography. The first step is
  chosen since 22 December 2026 (PQ Orbit: few voters, no aggregation). How Ethereum returns to a vote of every
  validator in every epoch is still open.

## Check yourself

1. Your node has 100 consensus-layer peers and 50 execution-layer peers. A colleague says: "So you are connected to
   150 Ethereum nodes." What is imprecise about this?
2. Compute how many attestations per slot there would be with 1,000,000 active validators, and the total size of the
   unaggregated attestations of one slot at 240 bytes each.
3. A proposer publishes a block 3.5 seconds into the slot. Describe what is likely to happen and why.
4. Why can the proposer not send the block directly to all nodes? Give the arithmetic for a 200 KiB block and a
   25 Mbit/s upload line.
5. Which of the four constraints explains each of these facts? (a) A node checks the signature on a block before
   forwarding it. (b) A protocol idea is rejected because "only one team could implement it correctly". (c)
   Discovery limits how many nodes from one IP range it accepts.
6. Name two things in Table 1.4 that a quantum computer does not break, and say why this matters for the choice of
   new signatures.
7. Why is the loss of signature aggregation a networking problem and not only a cryptography problem?

### Answers

1. The two sets of peers belong to two separate networks with separate discovery and separate connections. They are
   in general different machines, and a peer on one network cannot serve the protocols of the other. Also, a peer
   is a connection, not a count of all nodes one can reach.
2. 1,000,000 / 32 = 31,250 attestations per slot. 31,250 × 240 bytes = 7,500,000 bytes, about 7.5 MB per slot.
3. Most nodes receive the block after the 4-second attestation deadline, because spreading takes time. Their
   validators have already voted for the previous block as head. The late block gets few votes, and the next
   proposer may build on its parent instead, which removes the late block from the chain.
4. 200 KiB × 8,115 consensus-layer nodes = 1,623,000 KiB ≈ 1.66 GB ≈ 13.3 Gbit. At 25 Mbit/s this takes about 530
   seconds, and the
   slot has 12. Besides, the proposer does not know the addresses of all nodes.
5. (a) Adversaries with money: a node must not spend its peers' resources on invalid data. (b) Many independent
   clients. (c) Anyone may join: identities are free, so the network limits what one operator can do by something
   that is harder to obtain, such as addresses in many IP ranges.
6. Hash functions and symmetric encryption with 256-bit keys. Signatures can be built from hash functions alone,
   so hash-based signatures stay secure.
7. Because the design of the vote pipeline depends on it: subnets, aggregators, the deadlines inside the slot and
   the size of blocks all assume that many signatures compress into 96 bytes almost for free. Without that, the
   number of bytes, the time for aggregation and the hardware of aggregators all change.

## Terms introduced

- **Aggregate** - one attestation that carries the combined signature of many validators and a list of bits showing
  who signed.
- **Attestation** - a validator's signed vote for the head of the chain and for finality checkpoints, cast once per
  epoch.
- **Beacon chain** - the chain of consensus-layer blocks, running since 1 December 2020, that decides which blocks
  are valid.
- **Blob** - a 128 KiB package of data attached to a transaction, published for layer-2 systems and not executed.
- **Column** - the set of pieces with the same index taken from every extended blob of one block; the unit that
  nodes download under PeerDAS.
- **Consensus client** - the program that follows the beacon chain and runs the consensus-layer network.
- **Consensus layer (CL)** - the part of Ethereum that decides the order and validity of blocks.
- **devp2p** - the family of peer-to-peer protocols of the execution layer.
- **Eclipse attack** - isolating a victim node by filling all its connections with nodes of the attacker.
- **Engine API** - the local, authenticated interface through which a consensus client drives its execution client.
- **Epoch** - 32 slots, 6.4 minutes.
- **Execution client** - the program that executes transactions, stores the state and runs the execution-layer
  network.
- **Execution layer (EL)** - the part of Ethereum that executes transactions and holds the state.
- **Fork** - a scheduled change of protocol rules that all nodes apply at the same moment.
- **Gasper** - the consensus protocol of the beacon chain.
- **Gossip** - spreading a message by having each receiver forward it to a few of its peers.
- **Hash-based signature** - a signature scheme whose security depends only on a hash function.
- **Home node** - this book's reference validator: a consumer machine in Lisbon, 100 Mbit/s down, 20 Mbit/s up,
  behind a home router.
- **libp2p** - the modular networking library on which the consensus-layer network is built.
- **Node** - one participant's set of programs that follows the chain.
- **Peer-to-peer network** - a network in which every participant is client and server, and messages are passed from
  neighbour to neighbour.
- **Shor's algorithm** - a quantum algorithm that breaks elliptic-curve and factoring-based cryptography.
- **Slot** - a 12-second period in which one validator may propose one block.
- **State** - all account balances and contract storage at one point of the chain.
- **Strawmap** - a draft roadmap for Ethereum's base layer published by members of the Ethereum Foundation.
- **Subnet** - one of several parallel gossip topics that split a large stream of messages.
- **Sybil attack** - creating many identities to gain influence in a system that counts identities.
- **The Merge** - the upgrade of 15 September 2022 in which the beacon chain took over block production from
  proof-of-work.
- **Topic** - a named gossip channel for one kind of message.
- **Transaction pool** - the set of transactions that a node knows but that are not yet in a block.
- **Validator client** - the program that holds validator keys and signs duties.

## Sources and further reading

- Consensus specifications, <https://github.com/ethereum/consensus-specs> - the definitions of slots, attestations and
  the consensus-layer network (`specs/phase0/p2p-interface.md` and the same file in later fork folders). The constants
  quoted here are in `configs/mainnet.yaml`.
- Networking specifications, <https://github.com/ethereum/network-specs> (until December 2026 the repository was called
  `devp2p`) - discovery, RLPx and the `eth` and `snap` protocols.
- Engine API, <https://github.com/ethereum/execution-apis> - the interface between the two clients (`src/engine/`).
- EIP-3675, "Upgrade consensus to Proof-of-Stake", <https://eips.ethereum.org/EIPS/eip-3675> - what the Merge
  changed on the execution-layer network.
- EIP-7870, "Hardware and Bandwidth Recommendations", <https://eips.ethereum.org/EIPS/eip-7870> - the numbers behind
  the home-node constraint.
- ProbeLab, <https://probelab.io/ethereum/> - weekly measurements of both networks: node counts, clients, latency.
- The strawmap, <https://strawmap.org> - the draft roadmap; read its FAQ first.
- Post-quantum consensus: <https://github.com/ethereum/consensus-specs/tree/master/specs/izar> (Izar with PQ Orbit), and
  the drafts with aggregation,
  <https://github.com/ethereum/consensus-specs/tree/pq/specs/_features/pq> (PQ-Gasper) and
  <https://github.com/ethereum/consensus-specs/tree/pq/specs/_features/eip8453> (PQ-DC; since 29 November 2026 on the
  same `pq` branch; the branch `pq-dc` keeps the version of 17 November 2026).
- The Ethereum Foundation's post-quantum pages, <https://pq.ethereum.org> - roadmap and background.
