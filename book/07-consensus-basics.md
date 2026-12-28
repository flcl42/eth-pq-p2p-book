# Chapter 7. Consensus basics for network engineers

> **In one paragraph.** The network chapters of this book keep saying "the vote must arrive before the deadline" and
> "the chain keeps going when a third of the validators is offline". Those sentences come from consensus theory, not
> from networking. This chapter gives the few ideas of that theory that the rest of the book needs: safety and
> liveness, the three network models, why quorums of two thirds tolerate fewer than one third faulty, what
> longest-chain and quorum-based protocols do when half the network disappears, the availability-finality dilemma,
> accountable safety, weak subjectivity, and why a huge validator set creates the aggregation problem. It closes
> Part I. Part III (Chapters 14-16) then applies these ideas to Gasper.

**You need:** Chapter 1 (The map), Chapter 2 (signatures), Chapter 5 (gossip and its delays). **You will meet again:**
Chapter 14 (Gasper I), Chapter 15 (Gasper II), Chapter 16 (The slot as a schedule), Chapter 21 (Attestations on the
wire), Chapter 29 (Lean consensus), Chapter 31 (Roads to post-quantum finality).

## 7.1 The problem: one history, many machines

Alice sends Bob 10 ETH. Bob sells her a car and wants to know one thing: when can he hand over the keys? Bob runs the
home node in Lisbon. His node has seen a block that contains Alice's payment. But Bob's node is one of about 9,000
nodes, run by strangers, and none of them is in charge. Bob needs to know that every other node sees the same
payment, and that nobody will later show the world a different history in which Alice's 10 ETH went somewhere else.

Mallory would like exactly that. Mallory controls some validators. If Mallory could make Bob's node accept one block
and make other nodes accept a conflicting block, Mallory could pay Bob and spend the same coins again elsewhere. This
is a **double spend**: two conflicting transactions that each look valid to someone.

So the question of this chapter is:

> How do machines that do not trust each other, and that talk only over an unreliable network, agree on one ordered
> history - and what exactly can each of them be sure of, and when?

Computer science calls this problem **consensus**: a set of machines must agree on one value, or on one growing
sequence of values, although some machines fail and some lie. A blockchain is a solution to a special case called
**state machine replication**: every node keeps a copy of the same state (balances, contracts), and all copies apply
the same transactions in the same order. If the order is the same everywhere, the state is the same everywhere. The
chain of blocks is the agreed order.

Three words describe the participants.

- A **validator** is a participant that has the right to propose blocks and to vote. On Ethereum the right comes from
  a deposit of stake (Chapter 14). On 18 November 2026 mainnet had 786,795 active validators.
- An **honest** validator follows the protocol exactly. A **crash fault** is a validator that stops: it is offline, its
  disk is full, its client crashed. A **Byzantine fault** is a validator that does anything at all: it lies, sends
  different messages to different peers, or waits for the worst moment to act. Mallory is a Byzantine fault.
- The **adversary** is the combined power that controls all faulty validators and, to a limit that we define in
  Section 7.3, the delays of the network.


Ethereum adds one difficulty that classical consensus papers usually leave out: the validator set is huge,
anyone can join, and at any moment a part of the set is asleep (Sections 7.5 and 7.9).

## 7.2 Safety and liveness

### 7.2.1 Two promises

A consensus protocol makes two promises.

**Safety** means that nothing bad happens: no two honest nodes ever accept conflicting histories. If Bob's node treats
a block as decided, no honest node will ever treat a conflicting block as decided.

**Liveness** means that something good eventually happens: new transactions keep entering the history. If Alice
sends a valid transaction with a fair fee, it is included and decided after some time.


> **Example.** *A safety failure.* At slot N the proposer is Mallory. Mallory signs two different blocks for slot N:
> block X contains Alice's payment to Bob, block Y contains a payment of the same coins from Alice's account to an
> address of Mallory's. Mallory sends X to Bob's node and Y to Carol's node at the same moment. Suppose the protocol
> lets each node decide as soon as it sees a block. Then Bob's node decides X and Carol's node decides Y. Both nodes
> are honest, and both are now wrong about what the other believes. Bob hands over the car; Mallory's address spends
> the coins. When the two nodes later exchange blocks, one of them must throw away a history it had called decided.

> **Example.** *A liveness failure.* Now the protocol is stricter: a node decides a block only when three of the four
> validators Alice, Bob, Carol and Mallory have signed it. Carol's validator goes offline for maintenance, and
> Mallory refuses to sign anything. Only two signatures can ever be collected. No block is decided. Alice's payment
> waits, and so does everyone else's. Nothing wrong has been decided, but nothing at all is decided either.

The two examples show the basic tension. It is easy to have one property alone. A protocol that never decides
anything is perfectly safe. A protocol that decides the first block it sees is perfectly live. The whole difficulty
of consensus is to have both, while some validators are faulty and the network is slow.

> **Common mistake.** "A liveness failure is only an outage, so it is the worse of the two." The opposite is usually
> true. After a liveness failure nothing is lost: Alice resends her transaction later. After a safety failure,
> something that Bob was told is permanent turns out not to be, and Bob, exchanges and bridges have already acted on
> it. So classical designs lose liveness before safety. Section 7.6 shows why Ethereum keeps both, in two layers.

### 7.2.2 Confirmation, finality and reorgs

Two more words describe what Bob's node can say about a block.

A block is **confirmed** under some rule when the node has enough evidence, under stated assumptions about the
network and the adversary, that the block will stay in the chain. Under proof-of-work the rule is "wait for some
blocks on top"; the confidence grows with each block but never reaches certainty. This is **probabilistic
confirmation**.

A block is **final** when the protocol guarantees that no honest node will ever accept a history without it, as long
as the stated fault bound holds. Under proof-of-stake Ethereum, Ben Edgington describes finality as the point
"before which they will never revert blocks"; the entire chain up to that point "is then immutable" (EF blog,
May 2026).

The opposite of staying in the chain is a **reorganisation** (**reorg**): a node switches from one branch to another,
and the blocks of the old branch leave its view. Short accidental reorgs happen when a block is late; deliberate
ones are an attack. Edgington notes that "somewhere between 63 and 95 of the most recent blocks are unfinalised" in
normal operation; this tail is the part that can be reorged.

So Bob's answer has two parts. After a few seconds, his node can say "very likely". After about 13 minutes,
when the block is final, it can say "certain, unless one third of all stake is willing to be destroyed". Section 7.7
explains the second sentence. Section 7.6 explains why Ethereum gives both answers instead of one.

## 7.3 Network models: what the protocol may assume about delay

### 7.3.1 The problem: silence has two meanings

Bob's node waits for Carol's vote. The vote does not come. Is Carol offline, or is her vote still travelling? Bob's
node cannot tell. A message that has not arrived yet looks exactly like a message that will never arrive. Every
consensus protocol must therefore say what it assumes about message delay. Distributed-systems theory has three
standard answers, called **network models**. In each model an adversary controls the delays, within a limit.

**Synchronous model.** There is a known bound **Δ** (delta). Every message from an honest node reaches every honest
node within Δ. The adversary may delay a message, but by at most Δ. A protocol in this model may reason: "I waited Δ
and did not hear from Carol, so Carol did not send."

**Asynchronous model.** There is no bound. Every message arrives eventually, but the adversary may delay it by any
finite amount. A protocol in this model can never conclude anything from silence.

**Partially synchronous model.** There is a bound Δ, but it holds only after an unknown moment called the **global
stabilisation time (GST)**. Before GST the network behaves asynchronously; after GST it behaves synchronously. In the
words of the Decentralized Thoughts explainer by Ittai Abraham, a message sent at time x "must be delivered by time
Δ + max(x, GST)", and "no protocol can explicitly detect that GST has occurred".

Table 7.1 - The three network models

| Model | What is assumed about delay | What the protocol may conclude from silence | Typical use |
|---|---|---|---|
| Synchronous | every message within a known Δ | "the sender did not send" | longest-chain protocols, dynamically available protocols |
| Partially synchronous | within Δ, but only after an unknown GST | nothing before GST; the protocol must stay safe anyway | classical BFT protocols (PBFT, Tendermint, HotStuff), finality gadgets |
| Asynchronous | eventually, no bound | nothing, ever | theory; randomised protocols |

Partial synchrony is the model that matches a real network best. The Internet is fast most of the time, and then a
cable is cut, a cloud region fails, or an attacker floods a link. A protocol designed for partial synchrony promises:
**safety at all times, liveness after the network calms down**.

Asynchrony is too pessimistic for a deterministic protocol. The result of Fischer, Lynch and Paterson (1985), called
**FLP**, shows that no deterministic protocol can always reach agreement in the asynchronous model if even one node
may crash. This is why every practical protocol has a timeout or a clock somewhere.

### 7.3.2 Δ is a protocol parameter, and choosing it is a bet

Why not assume synchrony with a generous Δ? The explainer quoted above answers: a large Δ, "say 10 minutes", leads
to "very long timeouts"; a small Δ "may not always match the real world", and then protocols whose safety depends on
it "may suffer safety violations". So Δ is not a fact about the network. It is a number that the designer writes
into the specification: a bet that messages will arrive within this time, almost always. If the bet is too careful,
the chain is slow. If it is too bold, honest messages arrive late and count as absent. What must Δ cover on the
reference network?

> **Example.** *How long does a block take to reach everybody?* The reference network has about 10,000 nodes, and
> its gossip mesh has degree 8 (Chapter 5). A node that receives a message forwards it to its other 7 mesh peers. In
> the best case the number of nodes reached grows by a factor of 7 per hop: 7, 49, 343, 2,401, 16,807. So about 5
> hops reach 10,000 nodes. Each hop costs a one-way latency of 50-100 ms, or 150-200 ms between continents. It also
> costs the time to send the message. Take a block of 100 kB. The home node in Lisbon sends it to 7 peers over its
> 20 Mbit/s upload: 7 × 100 kB = 700 kB = 5.6 Mbit, so 5.6 / 20 = 0.28 s. The data-centre node in Frankfurt, with
> 1 Gbit/s, needs 5.6 ms. A path of 5 hops through data-centre nodes on one continent costs about 5 × 100 ms =
> 0.5 s. A bad path of 5 hops that crosses continents and passes home nodes costs about 5 × (200 ms + 280 ms) =
> 2.4 s, before any validation time. These are illustrative numbers from the reference network, not measurements;
> Chapter 16 gives measured propagation.

The point that matters for the whole book: **Δ must cover the slow tail, not the typical case**, because the
protocol treats a late vote like a missing vote.

### 7.3.3 The slot is a synchrony assumption

Ethereum divides time into **slots** of 12 seconds (`SLOT_DURATION_MS = 12000`, Chapter 14). In each slot one
validator proposes a block and a committee votes on the head of the chain. The consensus specification fixes the
deadlines as fractions of the slot in basis points: before the Gloas fork, votes (attestations) are due at
`ATTESTATION_DUE_BPS = 3333`, about 4 s, and aggregates at `AGGREGATE_DUE_BPS = 6667`, about 8 s.

Read this as a network engineer. The rule "vote at 4 s for the best block you have seen" assumes that an honest
proposer's block, sent at t = 0 s, reaches and is checked by every honest validator before t = 4 s. That is a
synchronous assumption with Δ of a few seconds, written as a constant. Vitalik Buterin's 2025 analysis counts
today's slot in units of δ (his symbol for the delay bound) and reads δ as about 4 s. Figure 7.1 shows the slot as
a sequence of delay bounds.

Figure 7.1 - Slot N as a chain of delay bounds (pre-Gloas deadlines)

```mermaid
%%{init: {"gantt": {"fontSize": 14, "sectionFontSize": 14, "barHeight": 24, "leftPadding": 110}}}%%
gantt
    dateFormat x
    axisFormat %s s
    tickInterval 4second
    section Proposer
    sends the block                    :milestone, 0, 0
    block must arrive (Δ1)             :0, 4000
    section Committee
    every member votes for its head    :milestone, 4000, 4000
    votes must arrive (Δ2)             :4000, 8000
    section Aggregators
    send the aggregates                :milestone, 8000, 8000
    aggregates must arrive (Δ3)        :8000, 12000
    section Next proposer
    collects the aggregates            :8000, 12000
    needs the aggregates               :crit, milestone, 12000, 12000
```

Read the picture from left to right, from t = 0 s to t = 12 s. Each diamond is a moment when a validator acts; the
last one, at t = 12 s, is the deadline of the slot. Each bar is a time span: the time that a message has to arrive, or
the time in which the next proposer collects the aggregates. The proposer sends the block at t = 0 s. At t = 4 s every
committee member votes for the head it sees. At t = 8 s the aggregators send aggregates, and the next proposer
collects them; it needs them at t = 12 s.

Each interval is a bet that one kind of message spreads in time. What happens when a bet is lost? Suppose Alice is
the proposer of slot N and her block reaches Bob's validator at t = 4.5 s. Bob's validator has already voted at
t = 4 s for the block of slot N - 1, because it saw nothing newer. If many validators are in Bob's position, Alice's
block gets few votes and the next proposer may build on slot N - 1 instead: Alice's block is reorged out. Nothing
final is reverted, and no honest validator is punished. The cost is a lost block.

This gives a way to read every timing proposal in this book. Shorter slots (Chapter 16) bet on a smaller Δ.
Larger post-quantum signatures (Chapters 26-28) make each message take longer to spread, so they make the same bet
riskier. The lean consensus specification (Chapter 29) bets on 4-second slots with intervals of 800 ms, and its
devnets measured aggregation times of 3 to 4 seconds (Chapter 31): the bet was not met.

> **Design decision: a fixed slot clock as the delay bound**
>
> - **The question.** How should validators know when to stop waiting and act? Decided for the beacon chain in the
>   Gasper design (2017-2020), with the slot length revisited in 2025-2026.
> - **The options.** (a) A fixed clock: slots of a set length with deadlines inside them, so the protocol assumes a Δ.
>   (b) A classical BFT style: move to the next step as soon as a quorum of votes is collected, and use a timeout only
>   when something goes wrong. (c) A fixed clock, but with a much longer or much shorter slot.
> - **The choice and the reason.** Option (a), with 12-second slots. A fixed clock lets the chain keep growing when
>   many validators are silent (Section 7.5), because nobody waits for a quorum before the next block, and it makes
>   every validator's work predictable. The price: the chain never moves faster than the clock.
> - **If we had chosen differently.** With (b) the chain would advance at network speed when everyone is online, but
>   stop whenever a quorum is missing (Section 7.5). With a 6-second slot (EIP-7782) the 4-second vote window would
>   shrink to about 2 seconds, and the slow path of Section 7.3.2 (2.4 s) would miss it. With a 20-second slot late
>   blocks would be rare, but every transaction would wait longer.
> - **Status.** Mainnet since 1 December 2020 with 12-second slots (today written `SLOT_DURATION_MS = 12000`). The Gloas
>   fork, the consensus half of Glamsterdam, moves the vote deadline to 25 % of the slot (`ATTESTATION_DUE_BPS_GLOAS =
>   2500`, 3 s). It is Scheduled: it runs on the test networks Sepolia (since 6 October 2026) and Hoodi (since
>   15 December 2026), and it starts on mainnet on 26 January 2027. Quick slots (EIP-8198, 10 s) are declined for
>   Hegotá, the fork after Glamsterdam. Their champion asked for this on 12 November 2026, to put the resources into
>   the post-quantum work (according to the published call summary). Chapter 16 treats all of this.

## 7.4 Why one third

### 7.4.1 The problem: a vote count that two sides can both win

Return to the liveness example of Section 7.2: four validators, Alice, Bob, Carol and Mallory, each with the same
stake. A block is decided when enough of them sign it. The number of signatures needed is called the **quorum**. How
large must it be?

Try half first: a block is decided when 2 of the 4 validators sign it. Mallory proposes two conflicting blocks X
and Y at slot N and signs both. Alice signs X, because X reached her first. Carol signs Y. Now X has two signatures
(Alice, Mallory) and Y has two (Carol, Mallory). Alice's node decides X, Carol's node decides Y. Safety is broken,
and only one validator lied. The cause is precise: **the two quorums overlap only in Mallory**. If every shared
member can be Byzantine, the overlap proves nothing.

A **simple majority**, more than half, does not repair this for larger sets. With 100 validators and a quorum of 51,
two quorums share at least 51 + 51 - 100 = 2 validators. If Mallory controls those 2, she again decides two blocks.

### 7.4.2 The quorum intersection argument

Here is the whole argument. Let n be the number of validators (or the total stake), f the most that can be
Byzantine, and q the size of a quorum. Two requirements fix q.

1. **Liveness.** The honest validators alone must be able to form a quorum, because the f faulty ones may stay
   silent. So q ≤ n - f.
2. **Safety.** Any two quorums must share at least one honest validator. An honest validator never signs two
   conflicting blocks, so then two conflicting blocks cannot both reach a quorum. Two quorums of size q, taken from n
   validators, share at least 2q - n members. At most f of these can be Byzantine. So we need 2q - n ≥ f + 1.

Put the largest allowed quorum, q = n - f, into the second line: 2(n - f) - n ≥ f + 1, so n - 2f ≥ f + 1, so
**n ≥ 3f + 1**. In words: the faulty part must be **fewer than one third**, and the quorum is more than two thirds.

> **Example.** *n = 4, f = 1.* The quorum is q = 3. Mallory signs X and Y again. Each block needs two honest
> signatures besides Mallory's. There are only three honest validators, so one of them, say Bob, would have to sign
> both. Bob refuses. At most one block is decided: safety holds. If Mallory stays silent, Alice, Bob and Carol still
> form a quorum of 3: liveness holds.

> **Example.** *n = 3, f = 1.* Alice, Bob and Mallory. Liveness needs q ≤ 2. Two quorums of 2 overlap in 2 × 2 - 3 =
> 1 validator, and that one may be Mallory. Mallory signs X with Alice and Y with Bob. Both are decided. Three
> validators cannot tolerate one liar.

The same count works with stake instead of heads. Two sets that each hold more than two thirds of the stake share
more than one third of it; the slides of the Cambridge finality workshop (October 2026) write this as
"2/3 + 2/3 - 1 = 1/3". Ben Edgington wrote in May 2026 that one third of all staked ether was "almost 13 million
ETH". Section 7.7 turns this overlap into a punishment.

> **Common mistake.** "One third is a choice; Ethereum could pick one half." The bound n ≥ 3f + 1 is not an Ethereum
> parameter. Dwork, Lynch and Stockmeyer proved in 1988 that Byzantine agreement is impossible in the partially
> synchronous model when f ≥ n/3. The proof splits the validators into three groups and delays messages between two
> of them, so that the honest groups cannot tell a slow group from a lying one: the silence problem of Section 7.3
> again. Edgington calls the rule "a well-known result in distributed systems design and not unique to Ethereum".

### 7.4.3 Other thresholds: one half and one fifth

**One half.** Longest-chain protocols and dynamically available protocols (Section 7.5) work in the synchronous
model. There, silence carries information, and a protocol can tolerate a Byzantine part of **fewer than one half**,
counted among the validators that are online. The honest majority produces and supports blocks faster than the
minority, so its chain wins. The price is the synchrony assumption: when Δ is broken, the guarantee is gone.

**One fifth.** Classical BFT protocols need two voting rounds to finalise: the first shows that two thirds *saw* a
block, the second that two thirds *know that two thirds saw it*. Yann Vonlanthen's note "All You Need to Know About
One-Round Finality" (2026) explains how recent protocols finalise in one round. The bound comes from Martin and
Alvisi (2006): a block may be finalised after n - p votes as long as n ≥ 3f + 2p + 1, where p is the number of
votes that may be missing. If n ≥ 5f + 1, so **fewer than one fifth** faulty, one round is always enough.

> **Example.** *Where the one-fifth bound comes from, with numbers.* Take n = 100 equal validators. With f = 33 the
> formula n ≥ 3f + 2p + 1 gives 100 ≥ 99 + 2p + 1, so p = 0: one round is enough only if all 100 votes arrive. With
> f = 30, 100 ≥ 91 + 2p gives p = 4: one round is enough when 96 votes arrive. With f = 19, 100 ≥ 58 + 2p gives
> p = 21: 79 votes are enough, and the honest validators alone supply 81, so one round always works (5 × 19 + 1 =
> 96 ≤ 100). Vonlanthen notes that Ethereum "already consistently captures more than 95% of attestations", so a
> middle point such as f = 30 % with a fast path at 95 % is realistic.

Table 7.2 - The thresholds of this book

| Bound on faulty share | Model | What it buys | Where in this book |
|---|---|---|---|
| fewer than 1/2 of awake stake | synchronous | a chain that keeps growing whoever is online | the available chain: Chapters 14, 29, 31 |
| fewer than 1/3 of all stake | partially synchronous | finality with two voting rounds | Casper FFG and its successors: Chapters 15, 31 |
| fewer than 1/5 of all stake | partially synchronous | finality in one voting round | one-round finality research: Chapter 31 |

> **Design decision: a two-thirds quorum for finality**
>
> - **The question.** How much stake must sign before a block is final? Decided in the Casper FFG design (2017) and
>   kept in every successor design up to 2026.
> - **The options.** (a) A simple majority. (b) Two thirds. (c) A higher threshold, such as 80 %, which some
>   one-round finality designs consider.
> - **The choice and the reason.** Option (b). It gives the best possible fault tolerance in the partially
>   synchronous model, fewer than one third faulty for both safety and liveness, and two conflicting decisions need
>   an overlap of one third that can be punished (Section 7.7).
> - **If we had chosen differently.** With (a), two quorums could overlap only in the attacker, so a small
>   equivocating group could finalise two histories (Section 7.4.1). With (c) and q = 80 %, safety needs 2q - n = 60 %
>   > f, so it survives fewer than 60 % faulty, but liveness needs q ≤ n - f, so more than 20 % of the stake offline
>   stops finality. Option (c) is better in one way: with f < 20 % it allows finality in one round. Vonlanthen's note
>   mentions raising the threshold to 80-83 % for this reason; no specification does so as of November 2026.
> - **Status.** Mainnet since 1 December 2020 (Casper FFG). The decoupled-consensus drafts of 2026 keep two thirds.

## 7.5 Two families of protocols, and the day half the network disappears

### 7.5.1 Longest-chain protocols

The first family grows a chain and lets the chain decide. In a **longest-chain protocol** a block producer appends a
block to the tip of the chain it sees, and every node follows a **fork-choice rule**: a rule that picks one branch
when several exist. Bitcoin's rule picks the branch with the most work. Nobody votes, and nothing is ever final.
Confirmation is probabilistic: a block buried under more blocks is harder to replace.

Such a protocol keeps going whoever is online. If half of the producers stop, blocks come more slowly, but they
come; there is no quorum to wait for. In the **sleepy model** (2016), validators may be **awake** (taking part) or
**asleep** (offline), and this can change at any time. A protocol is **dynamically available** if it stays safe and
live as long as a majority of the *currently awake* stake is honest. Luca Zanolini's ethresear.ch post "Why Ethereum
Needs a Dynamically Available Protocol" (March 2026) puts it in one sentence: "Not a majority of all registered
validators --- a majority of the awake ones."

The price is the synchrony assumption. Longest-chain protocols, in Zanolini's words, "offer only probabilistic
confirmation --- and must assume synchrony to do so".

### 7.5.2 Quorum-based BFT protocols

The second family votes. In a **Byzantine fault tolerant (BFT) protocol** such as PBFT, Tendermint or HotStuff, a
leader proposes a block, the validators vote in one or two rounds, and a block with a two-thirds quorum is final at
once. The member list is fixed and known. These protocols are designed for partial synchrony: they are safe whatever
the network does, and live once the network behaves. Section 7.4 showed why they tolerate fewer than one third
faulty.

Their weakness is the mirror image of the longest chain. Zanolini again: such protocols "assume a fixed set of
validators that are reliably awake. Under that model, safety is provable, but liveness typically fails if too many
validators go offline (often around ≥ 1/3)." A validator that is asleep counts against the fault budget exactly like
Mallory.

### 7.5.3 The test: half the network disappears

Put both families through the same test. The reference network spans Europe and America, with half of the stake on
each side. At slot N a cable failure and a routing error cut the Atlantic links. Alice and Bob are in Lisbon;
Carol is in New York. For one hour, no message crosses.

Figure 7.2 - The same partition, two kinds of protocol

```mermaid
flowchart TD
    subgraph LC["Longest chain: both sides keep growing"]
        direction LR
        N1["... slot N"] --> E1["N+1e<br/>Europe"] --> E2["N+2e<br/>Europe"] --> E3["..."]
        N1 --> A1["N+1a<br/>America"] --> A2["N+2a<br/>America"] --> A3["..."]
    end
    subgraph BFT["BFT: both sides stop"]
        direction LR
        N2["... slot N"] -.-> E4["Europe:<br/>no 2/3 quorum"]
        N2 -.-> A4["America:<br/>no 2/3 quorum"]
    end
    LC ~~~ BFT
```

Europe holds 50 % of the stake (Alice and Bob); America holds the other 50 % (Carol). With the longest chain, the
chain forks after slot N: both sides keep growing, and after the cut heals, one branch wins and the other side's
blocks are reorged out. With BFT, both sides stop at slot N (the dashed arrows lead to no block), and nothing
conflicting is ever decided.

**The longest-chain protocol** keeps going on both sides. Alice's payment to Bob sits in the European branch. When
the cable returns, the fork-choice rule picks one branch. If it picks the American one, Bob's confirmation
disappears in a reorg of an hour of blocks. Liveness held. Safety did not.

**The BFT protocol** stops on both sides, because neither side holds two thirds of the stake. Bob's node shows no new
blocks for an hour. When the cable returns, the protocol continues from slot N. Safety held. Liveness did not.

Now change the test. The cable is fine, but a client bug makes half of the validators crash. Bob's node sees exactly
what it saw before: the validators in America are silent. **A protocol cannot tell these two situations apart.**
Zanolini states it precisely: "a protocol cannot distinguish between low
participation and a network partition". A protocol that keeps going when half the validators sleep will also keep
going when half the validators are cut off - and then two halves build two histories.


> **History.** In May 2023, a bug that affected the Prysm and Teku consensus clients disrupted finality on mainnet:
> finality stopped for a while. The chain did not. Lighthouse, Nimbus and Lodestar were unaffected, and Zanolini
> reports that even then "over 90% of slots received a proposed block". In
> February 2024, Solana, a chain that recovers from such events by a coordinated restart, "stopped producing blocks
> for five hours", and applications on it could not act at all (both from Zanolini's post, March 2026).

Real participation can fall far. Zanolini cites a study in which real outages "pushed participation down to around
33%". A BFT protocol that needs two thirds would have produced nothing at that level.

## 7.6 The availability-finality dilemma and the two-layer answer

### 7.6.1 The dilemma

Can one protocol do both: keep growing when validators sleep, and never revert a decision when the network splits?
In 2020 Joachim Neu, Ertem Nusret Tas and David Tse answered no. Their paper "Ebb-and-Flow Protocols: A Resolution
of the Availability-Finality Dilemma" calls this the **availability-finality dilemma**. Its abstract states it, as a
consequence of the CAP theorem, in one sentence: "no blockchain can be live under dynamic participation and safe under
temporary network partitions".

The test of Section 7.5.3 is the proof idea. During the partition, each half must either keep going, because it
might be the only awake half, or stop, because it might be one side of a split. It cannot know which. Keeping going
breaks safety under a partition; stopping breaks liveness under low participation.

> **Analogy.** Network engineers know the CAP theorem for replicated databases: during a partition, a system must
> choose between consistency and availability. The paper's abstract opens with the CAP theorem, and Zanolini calls
> the dilemma "a blockchain-specific form of the CAP theorem". The analogy stops in one place: CAP has a fixed set of
> replicas, while the dilemma is about validators that come and go (dynamic participation).

### 7.6.2 The two-layer answer: ebb-and-flow

The same paper gives the way out. Do not build one ledger with both properties. Build two ledgers, one inside the
other:

- an **available chain** (also called the available ledger) that is dynamically available. It always grows, follows
  a fork-choice rule, and is safe when the network is synchronous;
- a **finality gadget**: a separate voting protocol in the BFT style that marks a prefix of the available chain as
  **finalised**. The finalised prefix is safe under partial synchrony, so it never reverts, but it stops growing when
  fewer than two thirds take part.

In the paper's words, the finalised ledger "falls behind the full ledger when the network partitions but catches up
when the network heals". The authors call protocols of this kind **ebb-and-flow protocols**, after the tide. Their
construction is modular: nodes run "an off-the-shelf dynamically available protocol, take snapshots of the growing
available ledger, and input them into a separate off-the-shelf BFT protocol to finalize a prefix".

Figure 7.3 - Ebb and flow: the finalised prefix trails the available chain

```mermaid
flowchart TD
    subgraph S1["normal network"]
        direction LR
        F1["finalised"]:::shown --> V1["available,<br/>not yet final"] --> H1(["head"])
    end
    subgraph S2["partition or more than 1/3 asleep"]
        direction LR
        F2["finalised"]:::shown -- "finality stops here;<br/>the chain does not" --> V2["available"]
        V2 --> V3["available<br/>keeps growing"] --> H2(["head"])
    end
    subgraph S3["network heals, 2/3 vote again"]
        direction LR
        F3["finalised"]:::shown --> F4["finalised<br/>catches up"]:::shown --> V4["available"]
        V4 --> H3(["head"])
    end
    S1 ~~~ S2 ~~~ S3
    classDef shown stroke-width:4px
```

Each row is the chain at one moment, from the oldest block on the left to the head on the right; the thick border
marks the finalised part. In a normal network the gap between the finalised part and the head is about 63-95 blocks
on Ethereum today. During a partition the available part grows and the finalised part does not. When the network
heals, the finalised part catches up.

Run the partition test again on this design. During the hour, both sides grow their available chains, and neither
side finalises anything. When the cable returns, one available branch wins and the other is reorged. But everything
finalised before slot N is untouched, because no side could form a two-thirds quorum for anything conflicting. If
Bob waited for finality before handing over the car, he has lost nothing.

This is the meaning of **dynamic availability plus finality**: users choose. Most transactions use the
available chain and accept a small risk of a reorg. High-value transfers, bridges and exchanges wait for finality.
Zanolini's post states the consequence for every future design: "any protocol that aims to never halt *and* to
provide irreversible finality must have a dynamically available component".

What if more than one third stays asleep for good? Finality would then stop forever. Ethereum's answer is the
**inactivity leak**: while finality is missing, validators that do not vote slowly lose stake, until the voting ones
hold two thirds again. Chapter 15 gives the arithmetic (about 21 days when half the stake is offline) and the price:
in a partition that lasts weeks, both sides could finalise their own branch.

> **Design decision: dynamic availability plus finality instead of a pure BFT chain that halts**
>
> - **The question.** When many validators are silent, should the chain stop to protect safety, or continue and
>   protect liveness? Decided in the Casper and Gasper research of 2017-2020; restated as a strict requirement for
>   all successor designs in 2026.
> - **The options.** (a) A pure BFT chain: no block without a two-thirds quorum, as in Tendermint-style chains.
>   (b) A pure longest-chain or GHOST chain without finality, as under proof-of-work. (c) Two layers: a dynamically
>   available chain and a finality gadget that trails it.
> - **The choice and the reason.** Option (c). The dilemma (Neu, Tas and Tse, 2020) shows that a chain that must
>   never stop *and* must offer irreversible finality needs two layers, and a chain run by hundreds of thousands of
>   validators, many at home, will regularly see large parts of the set offline. Zanolini (March 2026) adds that a
>   halted chain freezes the applications built on it, and that chains which halt rely on "a small group of
>   stakeholders" who "get on a call to coordinate" a restart: "not compatible with Ethereum's design philosophy".
> - **If we had chosen differently.** With (a), Ethereum would have stopped in the May 2023 incident, when over 90 %
>   of slots still had a block, and at the 33 % participation that real outages have reached. It would have gained
>   finality in seconds instead of about 13 minutes, and a simpler protocol. With (b), Bob would never get a final
>   answer, and no attack could be punished, because nobody signs anything that can be shown to be wrong (7.7).
> - **Status.** Mainnet since 1 December 2020 (Gasper: LMD-GHOST plus Casper FFG, Chapters 14-15). Neu, Tas and Tse
>   also found an attack on Gasper, so LMD-GHOST "cannot be *proven* dynamically available" (Zanolini). The
>   post-quantum design that is Scheduled, PQ Orbit in the Izar fork, keeps both layers of Gasper and changes who
>   votes (Section 31.6). Decoupled consensus would keep two layers and replace the available chain. It is a research
>   line, Specified in draft branches (its post-quantum version is PQ-DC) and not scheduled (Section 31.5).
>   Chapter 15 treats the finality gadget in full.

## 7.7 Accountable safety and slashing

### 7.7.1 The problem: what if more than one third is faulty?

Section 7.4 promised safety only while fewer than one third is faulty. Nobody can check that promise from outside.
Bob's question becomes: if the bound is broken, what then?

> **Example.** Mallory controls 40 % of the stake. The honest 60 % is split by a network delay that Mallory
> arranges: Alice's side holds 30 %, Carol's side 30 %, and for a while neither side sees the other's votes. Mallory's
> validators vote to finalise checkpoint X together with Alice's side: 40 % + 30 % = 70 %, more than two thirds. At
> the same time they vote for a conflicting checkpoint Y together with Carol's side: again 70 %. Two conflicting
> checkpoints are final. Safety is broken.

The quorum count still helps. The two quorums overlap in 70 % + 70 % - 100 % = 40 % of the stake, and every
validator in the overlap signed two conflicting votes. The signatures are on the network, and anyone can collect
two such votes from one validator and show them to the protocol.

This is **accountable safety**: if two conflicting blocks are ever finalised, at least one third of the stake can be
*proven*, from signed messages alone, to have broken a protocol rule. The Casper FFG paper (2017)
introduced the property for Ethereum, and the Gasper paper proves it for today's protocol. The proof is the
quorum overlap of Section 7.4, plus the rule that an honest validator never signs two conflicting votes.

### 7.7.2 Slashing turns evidence into a cost

Proof is useful only if it costs the guilty something. **Slashing** is the protocol's punishment for a provable
violation: part or all of the validator's stake is destroyed, and the validator is removed. Casper FFG has two
**slashing conditions**, the double vote and the surround vote (Chapter 15 gives both and the penalties). On the
network, two signed votes from one validator travel as one `AttesterSlashing` object on the global gossip topic
`attester_slashing`, and a proposer puts it into a block.

From epoch 501,248 (7 January 2027, 06:27:35 UTC) until the Izar fork, slashing for votes is switched off: a block with
an `AttesterSlashing` is invalid (EIP-8560, Scheduled). The reason is the quantum threat. The proof is checked against
one aggregate of many public keys, so one recovered secret key could slash up to 131,072 honest validators. In that time
conflicting votes can still be proven, but the protocol does not punish them. Chapter 15 gives the rule and its price.

So the guarantee that Bob gets from finality is not "two thirds are honest". It is: **reverting a final block costs
at least one third of all stake**. Ben Edgington's figure for that third was "almost 13 million ETH" (May 2026).

A partner property makes slashing fair. **Plausible liveness** says that honest validators can always continue to
vote without breaking a slashing rule. An honest validator is never forced to choose between stopping and being
slashed.

> **Common mistake.** "Accountable safety means attacks are impossible." It means attacks are expensive and
> attributable. It also has limits. It needs the guilty stake to be still deposited when the evidence appears, which
> is why Section 7.8 is needed. And it assumes that a signature proves who signed, which is why Section 7.10 matters.

> **Design decision: finality signed by the whole validator set, so that safety is accountable**
>
> - **The question.** Which validators must sign for finality? Decided with Casper FFG (2017) and Gasper (2020);
>   debated again in 2023-2026 because of the signature load.
> - **The options.** (a) A small random committee per slot, as many other proof-of-stake chains use. (b) The whole
>   validator set, spread over an epoch. (c) A capped or rotating subset that still holds a large amount of stake.
> - **The choice and the reason.** Option (b). Vitalik Buterin explained why (a) is not enough in "Sticking to 8192
>   signatures per slot post-SSF" (ethresear.ch, end of 2023): a committee "does not provide accountability". If a
>   majority of the stake runs attack software, only the few validators that happen to be in the committee sign
>   anything, so "the penalty that they incur for such an attack is tiny". With (b), every attacking validator signs
>   and can be slashed.
> - **If we had chosen differently.** With (a) and a committee of about 1,000, a finality reversion would expose only
>   the committee members' stake. With (c) the cost of an attack would fall but stay large: Buterin put the cost
>   under (b) at "around 9 million ETH" at the time and argued that "1-2 million ETH should be totally sufficient".
>   Commenters disagreed, citing state-level attackers. Option (c) would have been better for the network: fewer
>   messages, simpler aggregation, and room for post-quantum signatures.
> - **Status.** Mainnet since 1 December 2020. For the Izar fork the choice changes to option (c): PQ Orbit (EIP-8558,
>   Scheduled on 22 December 2026, no date) lets a core of at most 7,168 validators with the largest balances decide
>   finality, because the whole post-quantum signatures of everybody do not fit into the blocks. One third of the
>   voting stake then falls from about 14 to about 9 million ETH in the middle scenario of its authors (ACDC #194,
>   00:31:41). Section 31.6 describes the design.

## 7.8 Weak subjectivity in one page

Slashing has a time limit. A validator can exit and, after a delay, withdraw its stake. From then on it has nothing
to lose.

> **Example.** One year after a large group of validators exited and withdrew, Mallory buys their old signing keys
> cheaply; the keys are worthless to their owners now. Together the keys controlled more than two thirds of the stake
> as it was a year ago. Mallory uses them to sign an alternative history that branches off at that time, with every
> vote and every finality step in order. Nobody can slash these keys, because their stake is gone. This is a
> **long-range attack**.

A node that has followed the chain all along ignores Mallory's history: it never reverts a finalised block. The
danger is for a node that joins now, or returns after a long time offline. Bob sets up a second node in Lisbon. It
receives two complete, internally valid histories, each with two-thirds signatures on every checkpoint. Counting
signatures cannot decide between them. Proof-of-work did not have this problem, because work cannot be produced
retroactively at low cost; old signing keys can.

The consequence is called **weak subjectivity**. A node that is new, or has been offline longer than the **weak
subjectivity period**, must obtain a recent finalised checkpoint from a source it trusts outside the peer-to-peer
network: a friend's node, a block explorer, several checkpoint-sync providers. Starting from that checkpoint, it can
verify everything else itself. The trust is small, rare and checkable, which is what "weak" means.

How long is the period? The specification computes it from the total active stake, from the stake that may enter and
leave per epoch, and from a tolerated loss of safety margin (`SAFETY_DECAY = 10`, in per cent). Today's rule
(`specs/electra/weak-subjectivity.md`) gives about 3,532 epochs for any total stake above 8.4 million ETH: 3,532 ×
6.4 min ≈ 22,605 min, about 15.7 days. A node offline for less than that can rejoin from its own last finalised
checkpoint. Glamsterdam lets stake leave and merge faster (EIP-8061), so the period becomes shorter from 26 January
2027: 1,566 epochs for 33,554,432 ETH, about 7 days (`specs/gloas/weak-subjectivity.md`). Weak subjectivity has been
part of the beacon chain's security model since its launch (mainnet since 1 December 2020).

For a network engineer, this explains why consensus clients start from a checkpoint, not from genesis, and why the
peer-to-peer network is not trusted to supply it. Chapter 15 gives the computation, Chapter 22 checkpoint sync.

## 7.9 Proof-of-stake with a very large validator set: the origin of the aggregation problem

### 7.9.1 The problem: whose vote counts?

Every protocol of this chapter counts votes. Classical BFT protocols count the votes of a few dozen or a few hundred
known machines. The network of such a chain can be simple. The Aptos documentation, for example, says that its
validators connect "directly to all other validators in order to maintain a full-mesh network", and that this
"should scale up to a few hundred validators".

Ethereum chose differently. Anyone with 32 ETH (`MIN_ACTIVATION_BALANCE`) can run a validator, and each validator
votes. Buterin's post of 2023 states the purpose: Ethereum "tries to support a very high number of validators" so
that "even regular individuals" can stake "without requiring everyone to give up their agency and cede control to
one of a small number of staking pools". He counted 895,000 validator objects at the time, and estimated that they
belonged to "tens of thousands" of individuals and entities.

### 7.9.2 The arithmetic of many votes

Count what this costs the network today. There are 786,795 active validators (18 November 2026), and each votes once
per epoch of 32 slots.

```text
votes per slot      = 786,795 / 32          ≈ 24,600
bytes per slot      = 24,600 × 240 bytes    ≈ 5.9 MB   (attestation: 240 B)
signatures alone    = 24,600 × 96 bytes     ≈ 2.4 MB   (BLS signature: 96 B)
```

No proposer can put 24,600 separate signatures into every block, and no home node should have to forward 5.9 MB of
votes in 4 seconds. The repair is **aggregation**: combining many signatures into one short object that can be
checked at once. BLS signatures (Chapter 2) can be added together: any number of signatures on the same message
become one signature of 96 bytes. Committees vote on separate subnets, aggregators combine the votes, and the next
proposer receives about a thousand aggregates instead of 24,600 votes (Chapter 21).

Aggregation has a cost in time. Buterin's 2025 post gives the rule `aggregation_time ≈ log_C(validator_count)`
network rounds, where C is how many signatures one subnet can carry at once, "in the hundreds or low thousands".

> **Example.** With C = 1,000 and the design assumption of one million validators, log₁₀₀₀(1,000,000) = 2: two
> aggregation rounds, each costing about one Δ, before the votes reach the proposer. Zanolini concludes that a slot
> with the whole set on the critical path needs "between 3Δ and 4Δ", while about 256 sampled validators "fit within
> a single subnet broadcast" and need no aggregation round at all.

So the size of the validator set is a network parameter. It decides how many messages cross the network per slot,
how many aggregation rounds a slot must contain, and, through Δ, how short the slot can be. If every validator
voted in every slot, as single-slot finality designs proposed, the count would be 786,795 votes per slot.

> **Design decision: proof-of-stake with a very large validator set and a low minimum stake**
>
> - **The question.** How many validators should vote, and how much stake should one validator need? Decided for the
>   beacon chain launch (2020); reopened in 2023-2026.
> - **The options.** (a) A small set of a few hundred validators with large stakes, as in classical BFT chains.
>   (b) A large set with a low minimum (32 ETH), every validator voting once per epoch. (c) A capped set: Buterin's
>   2023 example was a minimum of 4,096 ETH and at most 4,096 validators, with small stakers joining pools.
>   (d) Keep (b) but shrink the count: let operators merge validators (EIP-7251) or rotate who votes (Orbit, 2024).
> - **The choice and the reason.** Option (b), for decentralisation and accountability: individuals can stake
>   directly, and an attack exposes the stake of everyone who signs (Section 7.7). BLS aggregation made the message
>   load affordable.
> - **If we had chosen differently.** With (a) every validator could send its vote directly to every other, finality
>   in seconds would be easy, and post-quantum signatures would be a small problem; but staking would be closed to
>   most individuals. With (c) a slot would carry at most 4,096 votes instead of about 24,600, and Buterin argued it
>   would make even "boring long-existing signature schemes like Winternitz viable"; the price is a divide between
>   large and small stakers. The cost of (b) fills much of this book: subnets and aggregators (Chapter 21), about
>   13 minutes to finality (Chapter 15), and the post-quantum aggregation problem (Chapters 27, 28, 31).
> - **Status.** Mainnet since 1 December 2020. Since the Electra fork (7 May 2025) a validator may hold up to
>   2,048 ETH (`MAX_EFFECTIVE_BALANCE_ELECTRA`, EIP-7251), and operators merge validators step by step (Chapter 14).
>   The Izar fork (Scheduled, no date) raises the maximum to 8,192 ETH (EIP-8561) and adds a cap and a rotation: at
>   most 8,192 validators vote per epoch, 7,168 fixed large ones and 1,024 drawn from the others (PQ Orbit).

## 7.10 What changes in the post-quantum era

None of the results of this chapter depend on cryptography. The bound of one third, the dilemma, the two layers and
the role of Δ stay exactly the same after the transition. What changes is the cost of meeting them.

- **Aggregation.** The large validator set is affordable only because BLS signatures add up to 96 bytes. BLS rests
  on pairings over elliptic curves, which a quantum computer breaks (Chapter 25). The hash-based replacement in the
  specification of the Izar fork (leanXMSS) is 2,264 bytes per signature (23 December 2026; the scheme is under
  audit). These signatures cannot be added. They can be compressed by proofs, but one proof for a committee takes
  about a second on a good machine (Chapters 26-27). Section 7.9's arithmetic becomes 24,600 × 2,264 bytes =
  55,694,400 bytes, about 56 MB of signatures per slot before aggregation, against 2.4 MB with BLS.
- **Who votes.** The scheduled answer avoids aggregation and lets fewer validators vote. Under PQ Orbit 8,192
  validators vote per epoch, so 256 per slot, which is 256 × 2,264 = 579,584 bytes of signatures per slot. The price
  is the smaller stake behind finality (Section 7.7). Compressed votes of the whole set are the step that may follow;
  no fork is scheduled for it (Chapter 31).
- **Light clients.** The sync committee, 512 validators that sign every head for light clients (Chapter 22),
  disappears in Izar (EIP-8390). Nothing replaces it in that fork so far; one replacement, EIP-8576, is proposed.
- **Δ.** Larger messages take longer to spread, so the same slot is a riskier bet (Section 7.3). Potuz argues that
  post-quantum aggregation makes shorter slots impossible for now. The same pressure is why decoupled consensus would
  move most votes off the critical path (Chapter 31).
- **Accountable safety.** Slashing evidence is a pair of signatures. If an attacker can compute a secret key from a
  public key, a signature no longer proves who signed, and the evidence loses its meaning. This is why slashing for
  votes stops before Izar and returns with it (Section 7.7.2). The same holds for the checkpoints of weak
  subjectivity. The replacement signatures must keep these properties. They also add a duty.
  A leanXMSS key may sign only once with each of its leaves (Chapter 26). So a validator client must keep a safe record
  of the leaves it has used, next to its record against slashing.

## Summary

- Consensus asks machines that do not trust each other to agree on one ordered history; a blockchain is state
  machine replication with a chain as the agreed order.
- Safety means no two honest nodes accept conflicting histories; liveness means new transactions keep being decided.
  Either is easy alone, and the difficulty is to have both with faulty validators and a slow network.
- The network model fixes what silence means: synchrony assumes a known delay bound Δ, partial synchrony assumes it
  only after an unknown GST, and asynchrony assumes no bound at all.
- Δ is a protocol parameter and a bet on the slow tail of the network; Ethereum's 12-second slot with a vote deadline
  at 4 s is such a bet, and a lost bet costs blocks, not finality.
- Two quorums of more than two thirds share more than one third, so a quorum protocol is safe and live while fewer
  than one third is faulty (n ≥ 3f + 1); one-round finality needs fewer than one fifth.
- Longest-chain protocols keep going when half the network disappears and may revert; BFT protocols stop and stay
  safe; no protocol can tell low participation from a partition.
- The availability-finality dilemma proves that no single chain can be both dynamically available and safe under
  partitions, so Ethereum runs an available chain plus a finality gadget that finalises a prefix.
- Accountable safety turns the one-third overlap into evidence, and slashing turns the evidence into a cost of at
  least one third of all stake.
- Weak subjectivity follows because withdrawn stake cannot be slashed: new nodes start from a trusted recent
  checkpoint, within a period of about 15.7 days today and about 7 days from Glamsterdam.
- A huge validator set with a 32 ETH minimum gives decentralisation and accountability, and it is the origin of
  the aggregation problem that post-quantum signatures make much harder. The scheduled answer, PQ Orbit, lets fewer
  validators vote.

## Check yourself

1. A protocol decides a block as soon as a node receives it. Which property does it keep, which does it lose, and
   with which scenario would you show the loss?
2. Compute the smallest quorum that is safe for n = 7 equal validators with f = 2. Is the protocol also live?
3. Why is "Δ = 10 minutes" a safe but bad choice for Ethereum, and "Δ = 100 ms" a fast but bad choice?
4. Half of the validators go offline because of a client bug. What does the available chain do, and what does the
   finality gadget do? What would a pure BFT chain do?
5. Mallory controls 35 % of the stake and finalises two conflicting checkpoints. What is the smallest amount of stake
   that can be slashed, and why?
6. Why does a node that was offline for two months need a trusted checkpoint, while a node offline for two days
   does not?
7. With 786,795 validators, how many votes per slot would single-slot finality need, and how many bytes of
   post-quantum signatures of 2,264 bytes (the size of December 2026) would that be before aggregation?

### Answers

1. It keeps liveness and loses safety. Mallory proposes two blocks for the same slot and sends one to Bob and one to
   Carol; both decide, and they disagree (Section 7.2.1).
2. Safety needs 2q - 7 ≥ 3, so q ≥ 5. Liveness needs q ≤ 7 - 2 = 5. So q = 5 works, and 7 ≥ 3 × 2 + 1 holds.
3. Ten minutes would almost never be violated, but every timeout and slot would be minutes long. One hundred
   milliseconds is below the delay between continents (150-200 ms per hop), so honest votes would often arrive
   "late" and count as missing.
4. The available chain keeps producing blocks with the online half; finality stops, because 50 % is below two
   thirds; the inactivity leak slowly restores a quorum. A pure BFT chain would produce no blocks.
5. Two quorums of more than two thirds overlap in more than one third, and every honest validator signs at most one
   side, so at least one third of the stake signed both sides. All of it belongs to Mallory, so at least 33.3 % of
   the 35 % can be slashed.
6. Two months exceed the weak subjectivity period of about 15.7 days (about 7 days from Glamsterdam): validators that
   exited in that time could sign an alternative history without risk. Two days are within the period, so the node's
   own last finalised checkpoint is still safe.
7. All 786,795 validators would vote in every slot: 786,795 × 2,264 bytes = 1,781,303,880 bytes ≈ 1.78 GB per slot,
   against about 56 MB for 24,600 votes. This is why every-slot voting by the whole set is out of reach.

## Terms introduced

- **Consensus** - the problem of making machines that may fail or lie agree on one value or one ordered history.
- **State machine replication** - keeping identical copies of a state by applying the same operations in the same
  order on every copy.
- **Validator** - a participant with the right to propose blocks and vote, earned on Ethereum by a stake deposit.
- **Crash fault** - a participant that stops working but does not lie.
- **Byzantine fault** - a participant that may behave arbitrarily, including lying on purpose.
- **Double spend** - two conflicting transactions that spend the same coins, each valid to someone.
- **Safety** - the property that no two honest nodes accept conflicting histories.
- **Liveness** - the property that valid transactions are eventually included and decided.
- **Confirmation** - a node's conclusion, under stated assumptions, that a block will stay in the chain.
- **Probabilistic confirmation** - confirmation whose confidence grows with each block on top, never to certainty.
- **Finality** - the guarantee that a block will never be reverted while the protocol's fault bound holds.
- **Reorganisation (reorg)** - a node's switch from one branch to another, which removes the old branch's blocks from
  its view.
- **Network model** - the assumption a protocol makes about message delays (synchronous, partially synchronous,
  asynchronous).
- **Slot** - Ethereum's fixed time unit of 12 seconds, with one block proposal and deadlines for votes inside it.
- **Δ (delay bound)** - the assumed maximum time for a message from one honest node to reach every honest node.
- **Global stabilisation time (GST)** - the unknown moment after which a partially synchronous network respects Δ.
- **FLP result** - the theorem that no deterministic protocol can always reach agreement in the asynchronous model
  if one node may crash.
- **Quorum** - the number of votes (or share of stake) needed to decide; for finality on Ethereum, two thirds of the
  stake.
- **Longest-chain protocol** - a protocol without a voting quorum, in which a fork-choice rule picks the branch.
- **Fork-choice rule** - the rule by which a node picks one branch when the chain has several.
- **Sleepy model** - a model in which honest validators may be awake or asleep, and this can change at any time.
- **Dynamic availability** - the property of staying safe and live as long as a majority of the currently awake
  stake is honest.
- **Byzantine fault tolerant (BFT) protocol** - a voting protocol with a fixed member list that finalises with a
  two-thirds quorum and stops when none forms.
- **Availability-finality dilemma** - the result that no single chain can be both live under dynamic participation
  and safe under network partitions.
- **Available chain** - the always-growing, dynamically available chain of a two-layer protocol.
- **Finality gadget** - a separate voting protocol that marks a prefix of the available chain as final.
- **Ebb-and-flow protocol** - a protocol with an available ledger and a finalised prefix that falls behind during
  partitions and catches up afterwards.
- **Inactivity leak** - the slow loss of stake by non-voting validators during long non-finality, which restores a
  two-thirds quorum.
- **Accountable safety** - the property that conflicting finalisations prove that at least one third of the stake
  broke a rule.
- **Slashing** - the destruction of part or all of a validator's stake, and its removal, for a provable violation.
- **Slashing condition** - a rule about pairs of signed votes whose violation can be proven and is slashed.
- **Plausible liveness** - the property that honest validators can always keep voting without becoming slashable.
- **Long-range attack** - signing an alternative history from far in the past with keys whose stake has been
  withdrawn.
- **Weak subjectivity** - the requirement that new or long-offline nodes start from a recent trusted checkpoint.
- **Weak subjectivity period** - the time within which a node can safely rejoin from its own last finalised
  checkpoint (about 15.7 days today, about 7 days from Glamsterdam).
- **Aggregation** - combining many signatures into one short object that can be verified at once.

## Sources and further reading

- Consensus specifications (commit `b756863`, 25 December 2026), `weak-subjectivity.md` in `specs/phase0`,
  `specs/electra` and `specs/gloas`; `specs/phase0/validator.md` and `p2p-interface.md`; `specs/izar`,
  https://github.com/ethereum/consensus-specs - weak subjectivity periods, slot deadlines, `attester_slashing`.
- EIP-8560, "Temporarily Disable Attester Slashings", https://eips.ethereum.org/EIPS/eip-8560, and EIP-8061, "Increase
  Exit and Consolidation Churn", https://eips.ethereum.org/EIPS/eip-8061 - slashing between Glamsterdam and Izar, and
  the shorter weak subjectivity period.
- EIP-8558 (PQ Orbit), https://eips.ethereum.org/EIPS/eip-8558, and the record of ACDC #194 (22 December 2026),
  https://github.com/ethereum/pm - who votes in Izar and the stake behind finality.
- Neu, Tas, Tse, "Ebb-and-Flow Protocols: A Resolution of the Availability-Finality Dilemma" (2020),
  https://arxiv.org/abs/2009.04987 - the dilemma and the two-layer construction.
- The Casper FFG paper (2017), https://arxiv.org/abs/1710.09437 - accountable
  safety and plausible liveness.
- Buterin et al., "Combining GHOST and Casper" (Gasper, 2020), https://arxiv.org/abs/2003.03052 - the proofs for
  today's protocol.
- The sleepy model (2016), https://eprint.iacr.org/2016/918 - the model behind dynamic availability.
- Martin and Alvisi, the FaB Paxos paper (2006), https://www.cs.cornell.edu/lorenzo/papers/Martin06Fast.pdf -
  the n ≥ 5f + 1 and n ≥ 3f + 2p + 1 bounds.
- Ittai Abraham, "Synchrony, Asynchrony and Partial synchrony" (Decentralized Thoughts, 2019),
  https://decentralizedthoughts.github.io/2019-06-01-2019-5-31-models/ - the three network models and the cost of
  choosing Δ.
- Nayak and Abraham, "Byzantine Agreement is impossible for n ≤ 3f under partial synchrony" (Decentralized Thoughts,
  2019),
  https://decentralizedthoughts.github.io/2019-06-25-on-the-impossibility-of-byzantine-agreement-for-n-equals-3f-in-partial-synchrony/
  - the three-group proof of the one-third bound.
- Ittai Abraham, "The FLP Impossibility" (Decentralized Thoughts, 2019),
  https://decentralizedthoughts.github.io/2019-12-15-asynchrony-uncommitted-lower-bound/ - the asynchronous lower
  bound.
- Decentralized Thoughts, "Ebb-and-flow protocols",
  https://decentralizedthoughts.github.io/2020-11-01-ebb-and-flow-protocols-a-resolution-of-the-availability-finality-dilemma/
  - a readable summary of the dilemma.
- Luca Zanolini, "Why Ethereum Needs a Dynamically Available Protocol" (ethresear.ch, March 2026),
  https://ethresear.ch/t/why-ethereum-needs-a-dynamically-available-protocol/24418 - the case for the available chain,
  real participation drops, the May 2023 and Solana examples.
- Vitalik Buterin, "LMD GHOST with ~256 validators and a fast-following finality gadget" (ethresear.ch, 2025),
  https://ethresear.ch/t/lmd-ghost-with-256-validators-and-a-fast-following-finality-gadget/22856 - the aggregation
  time rule and the δ reading of the slot.
- Vitalik Buterin, "Sticking to 8192 signatures per slot post-SSF" (ethresear.ch, end of 2023),
  https://ethresear.ch/t/sticking-to-8192-signatures-per-slot-post-ssf-how-and-why/17989 - committees and
  accountability, the validator-count trade-off.
- Ben Edgington, "Upgrading Finality 1: Decoupling Consensus" (EF blog, May 2026),
  https://consensus.ethereum.foundation/blog/upgrading-finality-edition-1 - the two finality guarantees, the
  unfinalised tail, the plan.
- Yann Vonlanthen, "All You Need to Know About One-Round Finality" (2026; raw copy
  `sources/raw/consensus-evolution/notes_yann_one_round_finality.md`) - why two rounds, and the one-fifth option.
- ePrint 2023/1211, https://eprint.iacr.org/2023/1211.pdf - the participation data cited by Zanolini (Figure 10).
