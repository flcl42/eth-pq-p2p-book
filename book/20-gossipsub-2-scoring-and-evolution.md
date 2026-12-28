# Chapter 20. Gossipsub II: scoring, attacks and evolution

> **In one paragraph.** Chapter 19 built the gossipsub mesh and left two problems open: every node trusts its mesh
> peers to forward, and every node pays for several duplicate copies of each message. This chapter treats both. It
> first lists the attacks a mesh invites in a permissionless network, then explains the defences of gossipsub v1.1 one
> by one, with the peer score taken apart term by term, and gives an honest account of how scoring works on Ethereum,
> where its parameters were never specified. It then measures IDONTWANT (v1.2), places the later extensions on the
> duplicates-latency-robustness triangle, and ends where gossipsub stops being enough for post-quantum loads: the
> bridge to Chapters 28, 31, 32 and 33.

**You need:** Chapter 5 (Spreading messages), Chapter 19 (Gossipsub I: the mesh). Chapter 4 (Finding peers) helps for
Sybil and eclipse attacks.
**You will meet again:** Chapter 21 (Attestations on the wire), Chapter 23 (Blobs and data availability), Chapter 24
(Attacks, privacy and measurement), Chapter 28 (The attestation pipeline, redesigned), Chapter 30 (Lean networking),
Chapter 31 (Roads to post-quantum finality), Chapters 32-33 (ethp2p), Chapter 34 (Waggle), Chapter 35 (SEACAST),
Chapter 36 (post-quantum votes on the wire), Chapter 37 (Choosing the broadcast layer).

## 20.1 The problem: a mesh that trusts its neighbours

Go back to Bob's node in Frankfurt from Section 19.11. On the topic `beacon_block` it has 10 mesh peers. It forwards
every new block to them and expects them to forward blocks to it. It answers their IWANTs and believes their IHAVEs.
Nothing in gossipsub v1.0 checks whether these peers keep their side of the deal.

Now let Mallory join the network. Mallory has money and no stake. A node identity on the consensus layer is a
secp256k1 key pair, which costs microseconds to generate, and a cloud server costs a few euros per month. So Mallory
can run a thousand nodes. Each of them connects to many honest nodes, subscribes to `beacon_block`, accepts every
GRAFT, and then does one of several unpleasant things: forwards nothing, forwards invalid blocks, announces message IDs
it never delivers, or forwards everything except the blocks of one particular proposer.

The question of this chapter is: **how can a node keep good mesh peers and push out bad ones, when anybody can create
any number of identities and nobody can prove who is honest?**

**Naive answer 1: admit only known participants.** Let only validators, or only nodes that prove a stake, join the
mesh. Several other blockchains do this (Section 20.2.3). On Ethereum it fails at once. Most of the about 8,000
consensus-layer nodes run no validator. Validators do not want their network address linked to their key, because that
address is then a target for denial of service on the slot when they propose (Chapter 24). And about 790,000 validator
keys could not form a mesh in any case.

**Naive answer 2: disconnect a peer at the first protocol violation.** This is the execution layer's rule (Chapter 9)
and it is simple. But many violations are not provable. A peer that forwards nothing is not breaking a rule, it is
only slow, and an honest node that is syncing or overloaded looks exactly the same. A peer that forwards a block one
millisecond after another peer is not cheating either. Some signal is needed that separates "useless or harmful over
time" from "honest but sometimes late".

Gossipsub v1.1 answers with a set of defences around one central idea: every node keeps a **peer score**, a local
number per peer computed from what that peer has actually done, and uses it to decide who stays in its mesh, who
receives gossip and whose messages it ignores. Before we look at the score, we need a precise list of what it must
defend against.

## 20.2 Attacks on a mesh

### 20.2.1 The attack classes

The security evaluation of gossipsub v1.1 by Protocol Labs (Vyzovitis et al., July 2020) defines the attacks that the
design must survive. We use its names; Chapter 4 introduced Sybil and eclipse attacks for discovery, and here they
return one layer higher.

- **Sybil attack.** The attacker creates many identities cheaply. On its own this harms nobody; it is the tool for
  all the attacks below.
- **Eclipse attack.** The attacker tries to occupy all of a victim's mesh slots, so that the victim sees only what the
  attacker passes on. A *single-target* eclipse aims at one node, for example a known proposer. A *network-wide*
  eclipse tries to sit between all honest nodes at once and split the network.
- **Censorship attack.** The Sybils "appear to behave properly" and forward almost everything, but drop the messages
  of one target. Because they forward all other traffic, they build a good reputation while they censor.
- **Cold boot attack.** "Honest and Sybil nodes join concurrently when the network bootstraps", so "there is no score
  built up from a warm, honest-only network". The paper names two cases: the whole network bootstraps under attack
  ("quite unlikely"), or new nodes join a network that is under attack ("likely to occur as the network grows"). The
  book's research notes call the second case an **attack at dawn**; the paper itself does not use that name. A new
  node has no history with anybody.
- **Flash and covert flash attacks.** The Sybils "connect to the network but behave properly for some period of time
  (2 min in our experiment) in order to build up score. Then, they execute a coordinated network-wide eclipse
  attack." A flash attack strikes at once; the covert variant first earns trust.

Beside these attacks on the mesh structure there are **spam attacks** on the protocol's resources: floods of invalid
messages (each one costs the victim a validation), floods of IHAVE announcements for messages that do not exist (each
one tempts the victim to send IWANT and wait), IWANT floods that ask the victim to upload the same cached message again
and again, and GRAFT floods for topics the victim does not even follow.

Table 20.1 - Attacks on a gossipsub mesh and what they need

| Attack | What the attacker needs | What breaks without a defence |
|---|---|---|
| Single-target eclipse | many connections to one victim | the victim misses blocks, or sees them late |
| Network-wide eclipse | Sybils in every honest mesh | messages delayed or lost everywhere |
| Censorship | Sybils in the target's meshes, otherwise honest | one publisher's messages do not spread |
| Cold boot / attack at dawn | presence when meshes form | Sybil-heavy meshes from the start |
| Covert flash | patience: behave well, then strike together | a mesh that trusted its peers collapses at once |
| Invalid message spam | a connection | CPU spent on validation |
| IHAVE / IWANT / GRAFT spam | a connection | bandwidth, memory, waiting time |

### 20.2.2 How bad is it without defences?

The 2020 evaluation ran the attacks on a testbed of more than 5,000 virtual machines: 1,000 honest nodes (100
publishers and 900 relays) against 4,000 Sybils. Each Sybil opened 100 connections, each honest node up to 20, so the
attacker held connections in a ratio of 20 to 1. Success meant delivery of every message within the deadline; the
paper uses 6 s, "the 6 s deadline of Filecoin and ETH2.0 networks". Against plain gossipsub v1.0, the results were:

- In the cold boot attack, gossipsub v1.0 "delivers messages with prohibitively long delay (up to 17 s and p99 at
  10 s) but also fails to propagate 4% of messages".
- In the covert flash attack, plain gossipsub showed "message loss and delivery delays of more than 15 s".

A 12-second slot does not survive either. The rest of this section and Section 20.3 show how v1.1 turns these numbers
into delays of a fraction of a second; Table 20.2 collects the results.

### 20.2.3 Who is the attacker allowed to be?

Every defence depends on an assumption about the attacker. Ethereum's four constraints (Chapter 1) fix that
assumption: membership is permissionless, so Sybil identities are free; nodes run at home, so the defence must not
need special hardware; several client teams must implement it, so it must be specifiable; and attackers have money,
so they can rent machines and addresses. What the attacker cannot get cheaply is a large number of distinct IP
addresses in many networks, and the ability to make honest nodes deliver valid messages that it did not see first.
The defences of v1.1 are built on exactly these two scarce things.

> **Design decision: behavioural scoring instead of identity-based admission**
>
> - **The question.** How should a gossip mesh keep attackers from taking it over, in a network where anyone may join
>   (2019-2020, when gossipsub v1.1 was adopted)?
> - **The options.** (a) No defence beyond validation, as in gossipsub v1.0. (b) Disconnect on any provable protocol
>   breach, as devp2p does. (c) Admission by identity or stake: stake-weighted quality of service (Solana gives a
>   validator with 0.5 % of stake at least 0.5 % of the packets to the leader), a full mesh among known validators
>   (Aptos, which scales to "a few hundred validators"), or a grid over a known validator set (Polkadot). (d) A local
>   score per peer, computed from observed behaviour, that needs no identity at all.
> - **The choice and the reason.** Option (d), gossipsub v1.1, made mandatory in May 2020 (consensus-specs PR #1796).
>   Ethereum's nodes are mostly not validators, validators do not want their IP address linked to their key, and
>   about a million keys cannot form a mesh; "scoring needs no identity" (research notes on the alternatives). Protocol
>   Labs presented v1.1 in a networking call as "peer scoring, grey-listing, back-offs", and an external audit in July
>   2020 also pushed for hardening. The opposite view was voiced too: an execution-layer developer said in December
>   2019 that "any reputation system can be gamed in some way" and that geth simply disconnects on any breach.
> - **If we had chosen differently.** With (a), the 2020 testbed shows message loss and delays of 10-17 s under cold
>   boot and covert flash attacks: missed attestations for the whole network. With (b), silent or slow peers, which
>   break no rule, would stay in the mesh forever. With (c), networking capacity would become a function of stake,
>   which concentrates power, and every node would have to know who the stakers are, which removes validator privacy.
>   Admission would be better in one respect: a stake-gated mesh makes Sybils expensive, while a score makes them
>   only slow to build trust.
> - **Status.** Mainnet since beacon chain genesis (2020-12-01), protocol ID `/meshsub/1.1.0`. The score parameters
>   themselves were never specified (Section 20.5).

## 20.3 The v1.1 defences, one by one

Gossipsub v1.1 is a set of backward-compatible extensions to v1.0. The libp2p specification lists them in this order,
and we follow it. Each defence answers one or two rows of Table 20.1. Several of them use the peer score, which
Section 20.4 explains in detail; for now read "score" as "a number that grows when a peer is useful and falls when it
misbehaves".

### 20.3.1 Explicit peering

Two operators can agree out of band that their nodes peer with each other. An **explicit peer** is a peer to which the
router keeps a connection at all times and forwards every valid message, "outside of the vagaries of the peer scoring
system and other defensive measures". Explicit peers are outside the mesh; a GRAFT from one is "an error" and is
answered with PRUNE. The specification recommends a connectivity check every 5 minutes.

Explicit peering protects a high-value node, such as a large staking operator's node, against eclipse, because no
attacker can push a trusted partner out. It does not scale and it needs trust, so it is a tool for operators, not a
network-wide defence. Ethereum's specification does not mention it.

### 20.3.2 Backoff and peer exchange

Chapter 19 introduced the two fields that v1.1 adds to PRUNE. Here is their purpose.

The **backoff** stops a pruned peer from coming straight back. Both sides record it, and "both the pruning and the
pruned peer will immediately prune a `GRAFT` within the backoff period and extend it". A peer that tries to regraft
too early may receive a behavioural penalty in its score (P₇, Section 20.4). The recommended value is 1 minute, and the
pruned peer should wait the full backoff "plus some slack to account for the offset until the next heartbeat". Without
a backoff, a peer pruned for being useless could GRAFT again at once and keep the victim busy with PRUNE and GRAFT.

**Peer exchange** (PX) lets the pruning peer hand the pruned peer a list of other peers, each with a signed peer
record, so that it can rebuild its mesh. The specification recommends offering more than `D_high` peers. PX was
designed so that a network can bootstrap from a few known nodes without a discovery service. It is also an attack
vector: an attacker that prunes an honest node and offers it a list of Sybils steers it into an eclipse. Two rules
limit this. PX is sent only to, and accepted only from, peers with a non-negative score, and a node accepts PX only
from peers whose score is at least `AcceptPXThreshold`. The specification suggests setting that threshold so high that
only "bootstrappers and other trusted well-connected peers" can reach it.

Ethereum discovers peers with discv5 (Chapter 18), not with PX, so a client loses little by ignoring PX lists from
ordinary peers. The consensus specification says nothing about PX.

### 20.3.3 Outbound mesh quotas

An attacker can open many connections *to* a victim, but it cannot make the victim open connections to it, because
the victim chooses whom to dial. Gossipsub v1.1 uses this asymmetry. It defines `D_out`, the minimum number of mesh
peers on outbound connections, which "must be set below `D_lo` and at most `D/2`":

- When the node prunes an oversized mesh, it keeps at least `D_out` outbound peers.
- When its mesh is at `D_high` or above, it accepts a GRAFT only from an outbound peer.
- When the mesh has at least `D_low` peers but too few outbound ones, the heartbeat grafts outbound peers to fill the
  quota.

The specification states the goal: "a coordinated inbound attack can never fully take over the mesh of a target peer".
With Ethereum's `D` = 8 and `D_low` = 6, the constraints allow `D_out` from 1 to 4; the libp2p example is 2 for a `D`
of 6, and each Ethereum client chooses its own value (Table 19.2). Section 19.11.2 showed the second rule at work:
Grace, at 12 mesh peers, pruned Bob's GRAFT because Bob's connection was inbound on her side.

### 20.3.4 Flood publishing and adaptive gossip

Two defences from Chapter 19 belong to this list. **Flood publishing** sends a node's *own* messages to all peers with
a score at or above `PublishThreshold`, not only to the mesh. The specification says it is "prescribed to counter
eclipse attacks": even if Mallory controls every mesh peer of Alice, Alice's block also goes to her honest non-mesh
peers. Section 19.8 showed the price on a home uplink and how clients limited flood publishing for blocks after 2024.

**Adaptive gossip** sends IHAVE to a fraction `GossipFactor` (0.25) of the peers above `GossipThreshold`, with a
minimum of `D_lazy`, instead of to a fixed `D_lazy` peers. The specification says it is "prescribed to counter sybil
attacks": with about 100 peers, a node announces each message to about 22 of them per heartbeat instead of 6, so a
victim whose mesh is full of Sybils still hears about messages from many honest non-mesh peers. In the 2020
evaluation, a higher factor of 0.4 shortened the latency tail under a cold boot attack from 1.235 s to 920 ms.

### 20.3.5 Spam limits and broken promises

Gossipsub v1.1 adds limits against the spam rows of Table 20.1:

- "`GRAFT` messages for unknown topics are ignored." In v1.0 the router answered each with a PRUNE, so a GRAFT flood
  made it do work.
- IWANT responses are limited "in the number of retransmissions to a certain peer", so that IWANT spam cannot make a
  node upload the same cached message without end.
- IHAVE messages are capped per heartbeat, both in count and in the total number of advertised IDs. Further IHAVEs are
  ignored.
- **Promise tracking.** For each IHAVE that the node answered with IWANT, it "tracks a random message ID within the
  advertised set". If that message does not arrive "(from any peer) within a period of time", the announcer receives
  a behavioural penalty. Such an unkept announcement is called a **broken promise**.

Since December 2026 the specification names the limits, with reasonable defaults: `GossipRetransmission` = 3 answers to
a peer for one message, `MaxIHaveMessages` = 10 IHAVE messages and `MaxIHaveLength` = 5,000 message IDs per peer and
heartbeat. The promise timeout is left to implementations. Promise tracking shows the v1.1
style well. A node cannot prove that a peer lied: the message may have left the peer's cache, or the network may be
slow. But a peer that announces bogus IDs again and again collects penalties quickly, while an honest peer collects
one now and then, and that penalty decays.

### 20.3.6 Score-based mesh management and opportunistic grafting

The score enters the heartbeat of Chapter 19 in four places:

- "Peers with a negative score are pruned from all meshes."
- When the node prunes an oversized mesh, it keeps the `D_score` best-scoring peers and fills the remaining places at
  random, under the `D_out` constraint. The random part keeps the mesh open to newcomers; the score part keeps good
  peers from being pushed out by a wave of fresh GRAFTs.
- When it grafts because the mesh is too small, it ignores peers with a negative score.
- **Opportunistic grafting.** Periodically (recommended: every minute), the node compares the median score of its
  mesh peers with `OpportunisticGraftThreshold`. If the median is below it, the node grafts "(at least) two peers
  with score above the median".

Opportunistic grafting is the repair for cold boot and covert flash attacks. In those attacks the mesh may consist
mostly of Sybils that are not negative enough to be pruned, and when a negative one is pruned, its replacement is
drawn at random "amongst a sybil poisoned pool". The specification describes the danger: the Sybil population "may be
so large that the sticky mesh failure penalties completely decay before any good peers are selected". Opportunistic
grafting instead brings in peers that have proved themselves: "peers which have actually forwarded messages through
gossip recently".

The 2020 evaluation measured its effect. Under a cold boot attack, the mesh recovered "within 90 heartbeats, i.e.,
1.5 m", and the p99 latency was 205 ms with default settings and 269 ms without opportunistic grafting.

## 20.4 The peer score, term by term

### 20.4.1 The shape of the function

Each node computes a score for each connected peer. The score is local: it "is locally computed by each individual
peer based on observed behaviour and is not shared". It is "a weighted mix of parameters, 5 of them per topic and 3 of
them globally applicable":

```text
Score(p) = TopicCap( Σᵢ tᵢ × (w₁P₁ + w₂P₂ + w₃P₃ + w₃bP₃b + w₄P₄)[topic i] )
           + w₅P₅ + w₆P₆ + w₇P₇
```

- `tᵢ` is the **topic weight**: how much behaviour on topic i counts. A topic that is not configured contributes
  nothing.
- `w₁ ... w₇` are weights. Positive weights reward, negative weights punish.
- `TopicCap` is an optional upper limit on the sum of all topic contributions, so that a peer cannot store up an
  unlimited reserve of good behaviour in the topics.

The single score per peer has one important property: "faulty behaviour in one topic percolates to other topics". A
peer that sends invalid aggregates loses standing on the block topic too.

The score also survives disconnection. It is "retained for some period of time when a peer disconnects" (the
parameter `RetainScore`), "so that malicious peers cannot easily reset their score when it drops to negative".

### 20.4.2 The seven parameters

**P₁, time in mesh** (per topic, positive weight). The time since the peer was grafted, divided by
`TimeInMeshQuantum` (which "Must be positive") and capped at `TimeInMeshCap`. Its weight "should be a small positive
value". P₁ gives an existing mesh peer a small advantage over a newcomer, so that the mesh does not reshuffle at every
heartbeat. The cap keeps an attacker from banking trust by staying long.

**P₂, first message deliveries** (per topic, positive). A counter that grows each time the peer delivers a valid
message first, capped at `FirstMessageDeliveriesCap` "at the time of increment". This is the main reward: the peer
that brings new valid messages before anyone else is the peer worth keeping.

**P₃, mesh message delivery rate** (per topic, negative). A counter of first *or near-first* deliveries by a mesh
peer. A near-first delivery arrives while the first copy is still being validated, or within
`MeshMessageDeliveriesWindow` after that; the window "should be small, e.g. 1-5 ms", so that a peer cannot earn credit
"by simply replaying back the messages received by the current router". If the counter is below
`MeshMessageDeliveriesThreshold`, P₃ is the square of the deficit:

```go
// gossipsub-v1.1.md, calculation of P₃
if meshTime > MeshMessageDeliveriesActivation &&
   meshMessageDeliveries < MeshMessageDeliveriesThreshold {
    deficit = MeshMessageDeliveriesThreshold - meshMessageDeliveries
}
p3 := deficit * deficit
```

P₃ is the defence against the silent mesh peer. The activation time gives a newly grafted peer a grace period before
it is judged. The threshold "depends on expected message rate for topic", and this is the root of the tuning problem
of Section 20.5: a threshold that suits a busy attestation subnet is absurd for a topic with one message per slot.

**P₃b, mesh message delivery failures** (per topic, negative). A sticky version of P₃. When a peer is pruned while it
has a delivery deficit, the square of the deficit is added to this counter, which has no cap. Its purpose: "a peer
that was pruned because of underdelivery cannot quickly get re-grafted into the mesh".

**P₄, invalid messages** (per topic, negative). The square of the number of messages from this peer that failed
validation, uncapped. In Ethereum, "failed validation" means that the application returned REJECT (Section 19.7).
IGNORE does not count.

**P₅, application-specific** (global, positive weight, value of any sign). A number the application sets by its own
rules. The weight must be positive, "however score values may be negative", so the application can push a peer down
or "gate peers before an application-specific handshake is completed".

**P₆, IP colocation factor** (global, negative). If more than `IPColocationFactorThreshold` peers share one IP
address, P₆ is the square of the surplus. This uses the scarce resource of Section 20.2.3: Sybil identities are free,
addresses are not.

**P₇, behavioural penalty** (global, negative). The router increases a counter on specific misbehaviour. P₇ is zero
while the counter is at most `BehaviourPenaltyThreshold`; above it, P₇ is the square of the excess. The events are: a
GRAFT during backoff, a broken IHAVE promise and, since v1.3, a violation of a MUST or MUST NOT rule of the v1.3
document or of an extension the peer advertises, as far as the receiver can check it from the messages it receives
(v1.3 says "SHOULD"). The counter decays at `BehaviourPenaltyDecay`.

Five counters (those of P₂, P₃, P₃b, P₄ and P₇) **decay**: every `DecayInterval` each is multiplied by its own decay
factor between 0 and 1, and a value below `DecayToZero` becomes 0. Decay makes the score a memory of *recent*
behaviour. The specification's own example: with a decay interval of 1 s and a factor of 0.97, "a parameter will
decrease by 3% every second". How long does a counter take to halve?

```text
0.97ⁿ = 0.5   ->  n = ln 0.5 / ln 0.97  = -0.6931 / -0.03046 ≈ 22.8 intervals
0.97ⁿ = 0.01  ->  n = ln 0.01 / ln 0.97 = -4.605 / -0.03046  ≈ 151 intervals
```

So with these values a penalty halves in about 23 s and is almost gone after about 2.5 minutes.

Three choices in the function deserve a comment. Most penalties are **squared**: one invalid message costs 1 unit, ten
cost 100. This forgives an honest peer an occasional mistake (a client bug, a race at a fork boundary) and punishes a
flood very fast. The rewards are **capped** and most penalties are not, so trust is slow to earn and quick to lose.
And the score is **local**: there is no reputation on the wire for Mallory to attack, and no node can be blamed
network-wide by a lie.

### 20.4.3 Thresholds: what the score is used for

The score is a number; the thresholds turn it into actions. The specification defines them as a ladder:

```mermaid
flowchart TD
    HI(["higher score"])
    AP["<b>AcceptPXThreshold</b><br/>(>= 0, #quot;attainable<br/>only by<br/>bootstrappers#quot;)"]
    OG["<b>Opportunistic-<br/>GraftThreshold</b><br/>(>= 0, small)"]
    Z["<b>score = 0</b>"]:::shown
    GO["<b>GossipThreshold</b><br/>(#lt; 0)"]
    PU["<b>PublishThreshold</b><br/>(#lt;= GossipThreshold)"]
    GR["<b>GraylistThreshold</b><br/>(#lt; PublishThreshold)"]
    LO(["lower score"])
    HI -- "accept peer exchange<br/>lists from this peer" --- AP
    AP --- OG
    OG --- Z
    Z -- "below 0: pruned from<br/>all meshes, no PX<br/>to or from it" --- GO
    GO -- "below: no IHAVE/IWANT<br/>to it, its gossip<br/>is ignored" --- PU
    PU -- "below: none of our own<br/>(flood-)published<br/>messages" --- GR
    GR -- "below: every RPC<br/>from it is ignored" --- LO
    classDef shown stroke-width:4px
```

Read the ladder from the top (high score) down. Each box is a threshold, and the box with the thick border is the
score 0. The label just above AcceptPXThreshold applies to every score at or above it. Each label that starts with
"below" sits just under its threshold and applies to every score below it, so the effects add up on the way down: a
graylisted peer has also lost its mesh place, its gossip and our published messages. OpportunisticGraftThreshold is
used differently: if the MEDIAN mesh score is below it, the node grafts 2 better peers.

The steps are deliberate. A peer that falls slightly below zero loses its mesh place but still exchanges gossip, so
an honest peer with a bad minute is not cut off. A peer far below zero is **graylisted**: the node ignores all its
RPCs, which makes spam cheap to absorb. The specification gives the order of the thresholds, but no values: its
section "Guidelines for Tuning the Scoring Function" says only "`TBD`".

### 20.4.4 A worked example

The numbers in this example are **chosen for the arithmetic only**. Neither Ethereum nor libp2p specifies values,
and these are not any client's configuration. Take one topic with topic weight t = 0.5, and these weights:
w₂ = +1 (P₂ capped at 100), w₃ = -1 with a delivery threshold of 20, w₃b = -1, w₄ = -50, w₆ = -100 with a colocation
threshold of 3. Thresholds: gossip -4,000, publish -8,000, graylist -16,000.

> **Example.** Bob scores four peers on his aggregate topic at one moment.
>
> *Carol*, an honest relay, has 40 first deliveries (after decay), and her mesh deliveries are above the threshold,
> so P₃ = 0: `0.5 × (1 × 40) = +20`. She stays in the mesh and is among the peers Bob keeps when he prunes.
>
> *Mallory-1* sits in Bob's mesh and forwards nothing. After the activation time her delivery counter is 0, so the
> deficit is 20 and P₃ = 400: `0.5 × (-1 × 400) = -200`. Below 0: the next heartbeat prunes her. At the prune, P₃b
> grows by 400, so she keeps a score of about -200 from P₃b after leaving the mesh. That is still above the gossip
> threshold of -4,000, so she still exchanges IHAVE and IWANT with Bob, as an honest but slow peer would. Bob will
> not graft her again until P₃b has decayed.
>
> *Mallory-2* sends invalid aggregates. With c rejected messages her score is `0.5 × (-50 × c²) = -25 c²`. Three
> rejected messages cost -225: she is pruned, nothing more. She reaches the gossip threshold at c² = 160, after 13
> invalid messages, and the graylist threshold at c² = 640, after 26. From then on Bob ignores her RPCs without
> validating them.
>
> *Mallory-3* is one of 10 Sybils behind one IP address. The surplus over the threshold of 3 is 7, so P₆ = 49 and
> each of the 10 identities carries `-100 × 49 = -4,900` from the first second: below the gossip threshold before it
> has sent a single message.

Two lessons follow. First, a silent Sybil is pushed out of the mesh, but not out of the network: the score is designed
to tolerate peers that are merely useless, because honest peers are sometimes useless too. Second, every number in
the example is a policy choice. If w₄ were -5 instead of -50, Mallory-2 could send 40 invalid messages before losing
gossip. If the delivery threshold were 20 messages but the topic carried only 10 messages per decay period, every
honest mesh peer would look like Mallory-1. Choosing these numbers is the hard part, and Ethereum never chose them
for everyone.

### 20.4.5 What the 2020 evaluation showed

With well-chosen parameters, the defences work against the attacks of Section 20.2. Table 20.2 collects the results
of the Protocol Labs testbed (1,000 honest nodes, 4,000 Sybils, a 20:1 connection ratio). The two baselines emulate
Bitcoin's flooding with 133 connections and the execution layer's old rule of sending full blocks to √(peers).

Table 20.2 - Gossipsub v1.1 under attack (Vyzovitis et al., 2020)

| Scenario | gossipsub v1.1 | Baselines |
|---|---|---|
| Network-wide eclipse, warm network | "totally immune": p99 141 ms, maximum 178 ms, no loss; Sybils held "between 2 and 4 connections on average" in honest meshes | √(peers): over 11 s, p99 8 s; flooding: p99 3 s |
| Cold boot | 100 % delivery, some messages delayed up to 1.2 s; p99 205 ms (269 ms without opportunistic grafting); 153k duplicates | v1.0: up to 17 s, 4 % lost; flooding: 2.4 s and 1.8M duplicates |
| Covert flash | recovers; p99 197 ms | v1.0: loss and delays over 15 s; flooding misses the 6 s deadline with 3.2M duplicates |

The paper's abstract says that v1.1 "stays immune to all considered attacks". Two cautions belong next to that
sentence. The paper presents only some of its attacks in detail; colocated Sybils and spam were tested, but "less
sophisticated" and not reported in detail. And the results hold for the parameters the authors chose for their
testbed. Ethereum's mainnet runs with other parameters, chosen differently by each client.

## 20.5 Scoring on Ethereum in practice

### 20.5.1 Specified as "under investigation"

The phase0 networking specification has said the same thing about scoring since 2020:

> Gossipsub v1.1 introduces a number of additional parameters for peer scoring and other attack mitigations. These
> are currently under investigation and will be specified and released to mainnet when they are ready.

They were never specified. In August 2020 a client developer opened issue #2009 in the consensus specifications,
"Gossipsub v1.1 new parameters", and asked: "Should we standardize on some/all of these values? left to client
discretion?" In October 2020 the Lighthouse team described its approach in that issue. Lighthouse computed its topic
parameters with a script from the number of active validators, "since this influences the number of expected
messages in the network", and hoped that the script "can at some point be used as a standardization of the
parameters". A test network named Toledo was run in November 2020 to try the scoring. In August 2021 a Lighthouse
developer described the outcome: "The gossipsub scoring parameters have been proposed amongst clients, but
ultimately each client will tweak and modify their parameters". Issue #2009 was closed on 2025-04-01 without values
in the specification. When a new client team asked in June 2026, the answer from a Teku developer was that "the peer
scoring is mostly up to implementation ... kind of self-regulating".

So the honest description of Ethereum's peer scoring on 23 December 2026 is: **every client has its own weights,
thresholds and decay factors, and the only cross-client scoring contract is the validation result.** A REJECT feeds
P₄ in every client; an IGNORE feeds nothing. Everything else, from the P₃ threshold of an attestation subnet to the
graylist threshold, differs from client to client.

### 20.5.2 Where tuning hurt

The Discord record of the client teams shows a series of cases where scoring and Ethereum's workload did not fit. They
are worth knowing, because each is a lesson in how a reputation function can punish the honest.

- **Syncing nodes look like censors.** A node that is still syncing cannot validate new blocks or attestations, so
  it forwards nothing. To its mesh peers it is a silent peer with a P₃ deficit. A Lighthouse developer put it in June
  2020: "A syncing peer shouldn't propagate any attestations ... It will then look like a censoring peer." Lighthouse
  chose not to subscribe to gossip topics at start-up and to subscribe "as soon as sync completes" (August 2020).
- **Topics that come and go.** A validator joins an attestation subnet for a few slots and leaves again (Chapter 21).
  A P₃ threshold needs an activation time and an expected message rate, and both are hard to set for a mesh that
  exists for a minute. The per-topic configuration for dynamically joined subnets was an open issue in
  go-libp2p-pubsub in May 2020.
- **Before genesis there are no messages.** A P₃ threshold applied before the beacon chain starts would prune every
  peer. A client developer proposed in October 2020 to disable scoring until genesis.
- **Listen-only tools are banned.** A passive node that only observes (a network inspector or a crawler) forwards
  nothing and is pruned and finally dropped. A Nimbus developer said in 2020 that v1.1 had "made such possibility
  useless" for their passive inspector; another developer noted in 2021 that peer scoring "would kick them out and
  blacklist them". A tool that wants to stay connected must relay like a normal node.
- **Spam with IGNORE is free.** A peer can send messages that are IGNOREd (old, duplicate, for an unknown block)
  without any penalty. A Nimbus developer answered in August 2021 that this is acceptable: "you need to spend an equal
  amount of sending bandwidth as the amount of 'damage' you can cause - there's no amplification factor to exploit
  (per IGNORE)". An ignored message is not forwarded, so it is not multiplied.
- **Honest clients break protocol rules.** In August 2025 a Lighthouse developer counted GRAFTs sent inside the prune
  backoff in one experiment: 58 from Prysm peers, 44 from Teku and 30 from Lodestar. Each such GRAFT may be
  penalised through P₇, and P₇ grows with the square of the excess. A client that scores strictly would push out
  honest peers of other clients; a client that scores leniently gives Mallory the same freedom.
- **Fork boundaries.** Around a fork, honest nodes publish on old and new topics. The Altair specification allows
  peers who publish on post-fork topics before the fork to be "scored negatively", but says that peers who publish on
  pre-fork topics after the fork "MUST NOT be scored negatively". Scoring rules leak into fork procedures.
- **Optimistic nodes and invalid payloads.** A node that follows the chain optimistically (Chapter 22) can relay a
  block whose execution payload later turns out invalid. To avoid splitting optimistic from non-optimistic nodes,
  the Bellatrix specification says that nodes "should never downscore/disconnect nodes due to such invalid
  payloads", accepting "some DoS attacks from invalid execution payloads" limited to "validators who" produce them.
- **New message shapes need new rules.** With partial messages for data columns (Chapter 23), a peer that sent one cell
  received the same first-delivery reward as a peer that sent a whole column. A developer described this for
  go-libp2p-pubsub with Prysm in April 2026: a peer that sends one cell at a time "can eventually score much higher"
  than a full-message peer, and "it's easy for the mesh to be overtaken by partial message peers only". The
  partial-columns specification now says clients "SHOULD limit the rate at which a peer gets the first message delivery
  reward".
- **Values that must agree.** Gossipsub v1.2 limits IDONTWANT messages per heartbeat with `max_idontwant_messages`.
  Its "Reasonable Default" in the specification is literally `???`, and a receiver should downscore a peer that sends
  more "only when `max_idontwant_messages` is agreed across the network. An implementation that disagrees with its
  peers on this value downscores honest peers."

Two additions point the other way, towards more specification. Fulu says that, "due to the deterministic custody
functions, a node knows exactly what a peer should be able to respond to", so a node "may downscore or disconnect" a
peer that does not serve its custody columns. And gossipsub v1.3 asks receivers to penalise, through P₇, a checkable
violation of a MUST rule of the v1.3 document or of an advertised extension. Both are rules whose violation can be
checked, which is the kind of scoring that does not need tuning.

> **Common mistake.** "Peer scoring makes a node ban peers that send bad messages." Scoring mostly decides *mesh
> membership and gossip*, not connections. A peer below zero loses its mesh place but stays connected and still
> exchanges IHAVE/IWANT; only far below zero is it graylisted. Disconnection and banning are separate client policies
> of the peer manager (Chapter 18), which may use the gossipsub score as one input; Lighthouse, for example, has its
> own Goodbye reason code 250, "BadScore".

> **Design decision: leave the scoring parameters to each client**
>
> - **The question.** Should the consensus specification fix the v1.1 score weights, thresholds and decay factors, or
>   leave them to client teams (2020, revisited in 2021 and 2025)?
> - **The options.** (a) Specify all parameters, possibly as functions of the validator count (the Lighthouse script
>   offered this). (b) Specify only the non-score parameters (`D_out`, `D_score`, `GossipFactor`, backoffs) and leave
>   the score free. (c) Leave everything to clients and specify only the validation results that feed P₄.
> - **The choice and the reason.** Option (c), by default rather than by a recorded decision. In 2019 a Nimbus
>   developer argued that scoring "is a client implementation detail that has no network-level implications". The
>   libp2p specification itself offered no tuning guidance ("TBD"), the right values depend on message rates that
>   changed with every fork and with the validator count, and clients wanted freedom to experiment.
> - **If we had chosen differently.** With (a), all clients would punish the same behaviour in the same way, and an
>   honest client's bug, such as GRAFTs inside the backoff, would be detected the same way everywhere; but one wrong
>   constant would then be wrong in every node at once, and a change of message rates (Electra's
>   `SingleAttestation`, Fulu's 128 column topics) would need a coordinated update. With (c), what we have, a node's
>   protection depends on its client's tuning, the published 2020 security results do not directly apply to mainnet,
>   and no one can say exactly what an attacker must do to be pushed out of an Ethereum mesh.
> - **Status.** Mainnet since genesis (2020-12-01); scoring parameters are client-specific as of December 2026.
>   Issue #2009 was closed in 2025 without values.

## 20.6 IDONTWANT: what it saves

### 20.6.1 The problem: duplicates on slow uplinks

The second problem left by Chapter 19 is cost. Table 19.3 collects between 2 and about 7 duplicates of every message per
node (3 to 8 copies in total) from measurements and models. In 2024 ProbeLab estimated that received and sent duplicates
together took about 42 % of a measuring node's bandwidth. Only the received part was measured (7.3 % of the total, 31 %
of inbound; the post's other 42 % is received IHAVE as a share of inbound traffic); the sent part assumes the same ratio
of two duplicate bytes per original byte, and the node kept about 250 peers. For a 240-byte attestation this hardly
matters. For a block, a blob sidecar or a data column it does, and the reason is the home uplink. This chapter uses
about 150 KiB for a block, as Chapter 19 does: an unmeasured remark in consensus-specs PR #5181 for full blocks after
Deneb. The measured mean of the snappy-compressed execution payload alone was about 80 KiB in October 2026 (Chapter 14).
At 20 Mbit/s a 150 KiB copy takes 61 ms (an 80 KiB copy about 33 ms) and a 2 MB copy 0.8 s, and a relay with 10 mesh
peers queues them one after another (Section 19.11). Most of that queue is copies that the receivers already have.

**The obvious repair: ask before you send.** Announce the message ID to mesh peers and send the body only to peers
that ask for it. This removes duplicates almost completely, but Section 19.5 showed its price: three link delays per
hop instead of one. In the simulator, announce-and-pull was 2.7 times slower than the mesh for a 1 kB message.

Gossipsub v1.2 takes a cheaper step that keeps eager push and only tries to stop the copies that are not yet sent.

### 20.6.2 The mechanism

Gossipsub v1.2 (libp2p PR #548 by two Teku and Nimbus developers, opened 2023-05-30, merged 2024-05-15) adds one
control message:

```protobuf
message ControlIDontWant {
    repeated bytes messageIDs = 1;
}
// ControlMessage field 5; protocol ID /meshsub/1.2.0
```

The rules are short:

1. "When the peer receives the first message instance it immediately broadcasts (not queue for later piggybacking)
   `IDONTWANT` with the `messageId` to all its mesh peers." This "could be performed prior to the message validation
   to further increase the effectiveness".
2. Each node keeps a per-peer set `dont_send_message_ids`. "When later relaying the `messageId` message to the mesh
   the peers found in `dont_send_message_ids` MUST be skipped." Old entries are pruned at the heartbeat.
3. The message is optional on both sides, and "sending a message after the corresponding `IDONTWANT` should not be
   penalized".
4. It should be used "for messages of a larger size", because for small messages it adds traffic and CPU load. The
   threshold is left to implementations; go-libp2p sends no IDONTWANT for messages below 1 KB.
5. A node that receives a message it has already requested by IWANT "MAY try to cancel its `IWANT` requests" with an
   IDONTWANT.

An IDONTWANT for one block costs about 20 bytes of message ID plus framing, sent to about 10 mesh peers. A prevented
duplicate saves a whole block, about 150 KiB. The question is only how often the IDONTWANT arrives in time.

### 20.6.3 The race, in numbers

IDONTWANT can stop a copy only if the sender has not *started* to send it. Gossipsub has no way to cancel a transfer
that is already on the wire. Let Bob receive the first copy of a block at time t₁, let d be the one-way delay to a
mesh peer Dave, and let T be the time Dave's uplink needs for one copy. Bob's IDONTWANT reaches Dave at t₁ + d. Dave's
copy to Bob is cancelled only if Dave would start sending after that moment, so only duplicates that would have
arrived later than

```text
t₁ + d   IDONTWANT reaches Dave
     + T   Dave's transfer of one copy
     + d   the copy travels back to Bob
   = t₁ + 2d + T
```

can be prevented. With d = 50 ms, a data-centre sender (T = 1.2 ms for 150 KiB at 1 Gbit/s) produces an unstoppable
duplicate whenever it arrives within about 101 ms of the first copy. ProbeLab's Holesky trace from 2024 found that
half of all duplicate blocks arrived within 73 ms of the first copy. So for blocks, more than half of the duplicates
were already beyond the reach of IDONTWANT.

The picture changes for a slow sender. Heidi, a home node, received the block and queued 9 copies of 61 ms each. If
Bob is seventh in her queue, her copy to him would start about 6 × 61 = 366 ms after her first. Bob's IDONTWANT
arrives within about 50 ms and removes the copy from her queue. **IDONTWANT works where duplicates are expensive in
time: in the queues of slow uplinks and for large messages.** On fast links it fails, but there duplicates cost the
receiver download bytes, not the network seconds.

### 20.6.4 What the simulator shows

The book's simulator `experiments/gossip-sim/` (described in Section 19.12.2) has a strategy `mesh+idontwant`: on the
first arrival of a message larger than 1 kB, a node sends IDONTWANT to its mesh peers, and a peer drops a queued copy
if the IDONTWANT arrived before the copy started. Everything else is the plain mesh.

> **Try it.** From `experiments/gossip-sim/`: `python gossip_sim.py compare --quick --seeds 5` (114 s on a laptop)
> and `python gossip_sim.py faulty --quick --sizes 100kB,2MB` (35 s). The rows below are copied from the README's
> recorded output, with the other strategies and some columns left out and the spacing narrowed to fit the page;
> the values are unchanged. All rows have `reach%` = 100.0.

```text
# compare: N=2000, peers~100, D=8, home=50%, publisher=home, seeds=1..5
 size       strategy  t50 s   +-sd  t99 s  t100 s  dup mean  amplif  ctrl/node
  1kB           mesh  0.126  0.008  0.269   0.310      7.66    8.66         66
  1kB mesh+idontwant  0.126  0.008  0.269   0.310      7.66    8.66         66
100kB           mesh  0.455  0.054  0.641   0.761      7.84    8.84         66
100kB mesh+idontwant  0.455  0.054  0.632   0.714      4.21    5.20         75
  1MB           mesh  1.341  0.276  1.592   2.438      8.44    9.44         66
  1MB mesh+idontwant  1.338  0.276  1.584   1.900      3.23    4.23         75
  2MB           mesh  2.193  0.451  2.528   5.451      8.63    9.63         66
  2MB mesh+idontwant  2.187  0.451  2.505   3.197      3.29    4.29         75

# faulty: 20 % silent nodes, seeds=1..3, times over honest nodes
100kB mesh+idontwant  0.471  0.061  0.683   0.774      3.02    4.82         60
  2MB mesh+idontwant  2.442  0.646  2.830   4.697      2.33    4.28         60
```

Four readings, each with the README's own explanation:

- At 1 kB nothing changes, because the message is not above the 1,000-byte threshold.
- Above it, IDONTWANT removes about half of the waste or more: duplicates fall from 7.8 to 4.2 copies per node at
  100 kB and from 8.6 to 3.3 at 2 MB (-62 %). The cost is about 9 more control messages per node (66 to 75).
- **The median does not move**, "because the first copy is never the one that IDONTWANT cancels". The **tail** does:
  the last node gets a 2 MB message after 3.20 s instead of 5.45 s, because "when the duplicates leave the upload
  queue, the last useful copies go out sooner".
- With 20 % silent nodes the honest nodes still all receive the message, and the 2 MB tail is 4.70 s with IDONTWANT
  against 7.09 s for the plain mesh in the same run (Section 19.12.2).

Keep the README's warnings in mind: these are outputs of a model, not measurements of Ethereum. Control messages are
free and never wait behind data, there is no congestion control and no peer scoring, the mesh is fixed, and only one
message is in flight. Differences under about 0.3 s between tables are seed noise. Chapter 5 shows the same strategy
for networks with 0 to 100 % home nodes: with only data-centre nodes, duplicates cost no time, and IDONTWANT saves bytes
but not seconds.

### 20.6.5 What mainnet showed

The PR that introduced IDONTWANT cited "~30% traffic reduction and ~3-5% message delivery latency reduction" from
simulations. A study by the same team on 0.5 MB messages had found a sobering limit: "even eleminating 100% of
duplicates has a very limited impact on propagation time in this scenario (about ~12%)". Clients shipped v1.2 around
late 2024. Then the measurements came:

- **Adoption.** ProbeLab's crawls found about 1,879 nodes (20-25 %) without IDONTWANT support on 2025-02-24, 1,259 on
  2025-04-02 (952 of them Prysm), and about 5 % (about 400 nodes) on 2025-05-27 (ethresear.ch 21819 and 22652).
- **Duplicates.** After adoption, ProbeLab's node in Sydney (2025-05-27) saw the mean number of duplicate blocks fall
  from 3 to 2, the share of blocks without any duplicate rise from 2 % to 9 %, and the tail fall from 34-40 copies to
  6-8: about 3 copies of a block in total instead of 4. Of the remaining duplicates, 98 % arrived within 1 s and
  79 % within 0.5 s of the first copy. Messages below go-libp2p's 1 KB threshold, such as single attestations, saw no
  change. ProbeLab also counted where the remaining duplicates of blocks and blob sidecars came from. About 70 %
  (44,875 of 63,735) came from peers that had already received the node's IDONTWANT. ProbeLab explained this by
  implementations or versions that do not stop a transmission after an IDONTWANT (with open work in rust-libp2p), and
  by a go-libp2p-pubsub issue: a copy already queued for sending was not removed when the IDONTWANT arrived. About
  29 % (18,540) answered the node's own IWANTs, and about 60 % of those IWANTs left only about 4 ms before the message
  arrived from another peer. So the node's own gossip requests produced a large part of its duplicates.
- **Bandwidth.** Client teams were less pleased. A Prysm developer reported in December 2024 that "by the time we
  broadcast these control messages the blobs are already inflight from all our other mesh peers ... Would explain why
  there has been 0 improvement in bandwidth usage ... it does look like we are trying to optimize for a race." A
  Lighthouse developer answered that it was hard to judge while "only 50% of our peers had updated" and proposed
  cancelling queued sends. In February 2025 another Lighthouse developer summarised: "IDONTWANT doesn't really work
  :/". In a low-latency test network for partial messages, "IDONTWANTs are not effective" (ethresear.ch 23017).

All these results fit the race of Section 20.6.3. The mean fell by a third, mostly by cutting the long tail of late
copies from slow peers; the early duplicates from fast peers remained. A node with fast peers saw no change in its
bandwidth graph. Part of the shortfall was an implementation gap rather than physics: the specification already says
that notified peers "MUST be skipped", and a queued copy that is not yet on the wire can be dropped.

One follow-up is still open. Since Deneb, a node often gets blobs from its own execution-layer mempool through
`engine_getBlobs` and publishes them without having received them by gossip (Chapter 23). Libp2p PR #642 (opened
2024-11-13) would allow IDONTWANT when *publishing* such a message, so that mesh peers do not send it back; the notes
record that Lighthouse and jvm-libp2p already do this.

> **Design decision: IDONTWANT instead of announce-first**
>
> - **The question.** How should gossipsub reduce duplicates of large messages, without a new fork and without
>   slowing small messages (2023-2024)?
> - **The options.** (a) Leave it. (b) Announce-first on the mesh: send an ID, and the body only on request (later the
>   v2.0 draft with `IANNOUNCE`/`INEED`, Section 20.7). (c) Choke slow duplicate senders so that they switch to lazy
>   push (the CHOKE/UNCHOKE draft of 2022, libp2p PR #413). (d) Keep eager push and let receivers say "I already have
>   it" as early as possible: IDONTWANT.
> - **The choice and the reason.** Option (d), libp2p PR #548, merged 2024-05-15. It is optional on both sides, so it
>   needed no coordination; it costs nothing for small messages because it is not used for them; and it never delays
>   a first copy. In September 2024 the All Core Devs summary expected it to "save some bandwidth for a node and give
>   us more room to consider raising the blob parameters, even ahead of PeerDAS".
> - **If we had chosen differently.** Option (b) removes almost all duplicates but adds a round trip per hop: 2.7
>   times slower for 1 kB in our simulator; in a 2025 study of the v2.0 draft, pure push needed "roughly a fourth of
>   the time to reach the whole network" with 1 kB messages, compared with the fully lazy setting. Option (c) needs a
>   policy for which peers to choke, and its 2022 draft never left draft status. Option (d) has its own
>   weakness, now measured: it races queued sends and loses against fast peers, so the bandwidth gain on mainnet was
>   small (mean duplicates 3 to 2, some teams saw none).
> - **Status.** Specified in libp2p (v1.2, working draft r2 of 2026-08-30); implemented in all five consensus-layer
>   libp2p stacks and in use on mainnet since late 2024, negotiated as `/meshsub/1.2.0`; not mandated by any
>   consensus-layer fork as of 23 December 2026.

## 20.7 After IDONTWANT: extensions and proposals

### 20.7.1 A frame for the proposals

Since 2024 the libp2p specification repository has collected about a dozen proposals to improve gossipsub for
Ethereum's large messages. They are easy to confuse. Chapter 5's triangle gives a way to sort them: each proposal
moves gossipsub towards one corner (fewer duplicates, lower latency, or more robustness), and each pays at another.
Before the list, one change of process matters.

**Gossipsub v1.3** (libp2p PR #684, merged 2025-08-15, protocol ID `/meshsub/1.3.0`) adds no new behaviour. It adds a
one-time `ControlExtensions` message, sent in the first RPC on a stream, in which a node lists the extensions it
supports. "Extensions are not negotiated; they describe characteristics of the sending peer." Before v1.3 every change
needed a new protocol version, and a version bundled all its features. With v1.3, each feature can ship, be enabled or
be dropped on its own. Partial messages (field 10), an experimental test extension and SPREAD were the first ones
registered.

Table 20.3 - Gossipsub extensions and proposals after v1.2, as of 28 December 2026

| Proposal | What it does | Corner it moves toward | What it costs | Status |
|---|---|---|---|---|
| IDONTWANT on publish (PR #642) | IDONTWANT for messages a node publishes itself, e.g. blobs from its mempool | fewer duplicates | nothing measurable | Proposed (open PR); already in Lighthouse and jvm-libp2p |
| Partial messages (PR #685) | exchange only the missing parts of a message, with a group ID and a bitmap | fewer duplicates; lower latency when most parts are local | a request round trip when nothing is pushed; scoring rules per application | Specified (merged 2026-02-26); used for columns; on by default in Lighthouse on mainnet since about October 2026 (call summary) |
| Part forwarding (PR #737) | forward individually verifiable parts before the full message is complete | lower latency for large messages | per-part verification | Proposed (open PR, 2026-08-31) |
| Batch publishing | publisher sends first copies of all messages before any second copy | lower latency at the publisher | none on the wire; a local queue policy | implementation-level, not specified |
| Choke (PRs #413, #681) | a receiver tells a slow duplicate sender to switch to lazy push | fewer duplicates | slower delivery if the choking guess is wrong | Proposed (open; deprioritised in 2025) |
| v2.0 lazy mesh (PR #653) | `IANNOUNCE`/`INEED`: some mesh links announce instead of push | fewer duplicates | one round trip per lazy hop | Proposed (draft since 2024-12-14) |
| PREAMBLE / IMRECEIVING (PRs #654, #706, #720) | announce size and ID before the body; tell peers "I am receiving it" | fewer duplicates of large messages | extra control messages | Proposed (open, as "v1.4") |
| Gossipsub-Plus (network-specs PR #345) | a node requests a missing message from one announcer at a time and spreads its announcements | fewer duplicates; lower latency where home downlinks are full | slower delivery to nodes that receive no pushes | Proposed (experimental, opened 2026-12-26); local, no wire change |
| Gossipsub-PushPull (network-specs PR #346) | push to at most two mesh peers, announce at once to the rest | fewer duplicates | a round trip per announced hop; fast nodes get large messages later | Proposed (experimental, opened 2026-12-26); needs v1.2 and a common switch or a new field |
| Topic Streams (PR #729) | one long-lived stream per topic | lower latency for small messages next to large ones; fewer topic bytes | more streams | Proposed (approved by one reviewer 2026-10-21, not merged) |
| Waggle (PR #732) | a new pubsub protocol for objects reconstructed piece by piece: one stream per topic, one message with opaque fields, no mesh and no score | depends on the rules of each binding (Chapter 34) | a new protocol beside gossipsub; each application writes its own rules and scoring | Proposed (opened 2026-08-05, text unchanged since 2026-08-06, open on 2026-11-27); bound by open drafts of EIP-8411 and EIP-8334 (Chapter 34) |
| Routing-loop timestamps (PR #659) | reuse `seqno` as a timestamp, expire messages after about 2 minutes | robustness against lingering messages | Ethereum forbids `seqno` (`StrictNoSign`) | Proposed (draft) |
| Generalised gossipsub (PR #664) | gossipsub split into pluggable strategies | flexibility | a large rewrite | Abandoned (closed 2025-11-26) |
| SPREAD | sender-anonymous dissemination against validator deanonymisation | none: a privacy feature (Chapter 24) | requires `StrictNoSign` | Specified (experimental extension, merged 2026-10-09) |

The rest of this section explains the proposals that shaped the debate of 2025 and 2026, the decision that came out of
it, and the two newest texts, which change how a node requests and forwards.

### 20.7.2 Partial messages: the one that shipped

Chapter 23 explains partial messages in full, because their first use is data columns. In short: a **partial
message** carries one or more **message parts**, "the smallest verifiable part of a message", identified by an
application-chosen **group ID** (for columns, the block root) instead of a content hash. Peers exchange
`partsMetadata`, an application-defined bitmap of the parts they have and want, and a node "SHOULD respond with only
parts the peer doesn't have". A node opts in per topic with two new `SubOpts` fields, `requestsPartial` and
`supportsSendingPartial`; a node that completes a message forwards the full message to peers that did not ask for
parts, so the extension is backward compatible. Partial messages also replace IHAVE/IWANT for peers that requested
them: "a node that supports partial messages SHOULD NOT send an `IHAVE` to a peer that requested partial messages".

On the triangle, partial messages attack duplicates at their root. IDONTWANT tries to stop a whole copy before it is
sent; partial messages send only the bytes the receiver lacks. The motivating numbers are in the specification: when a
node lacks one blob of 32, a column costs 2 KiB instead of 64 KiB, about 500 KiB saved per slot over 8 custody
columns (the specification assumes at least 8 custody columns; a node without validators custodies 4). A two-node
test sent "10x less data", and a Lighthouse node in Australia on Hoodi saw its average bandwidth
fall from 3 to 2 MiB/s (Chapter 23). The cost is a request round trip at the first hop when nothing is pushed, and a
new need for scoring rules that understand parts (Section 20.5.2).

Not everyone agreed that this belongs in gossipsub. A Nimbus developer wrote in December 2025 that "this does not at
all look like something that libp2p needs to concern itself - ie it looks very 'application-specific' and looks like
it could ostensibly be solved in the ethereum spec instead". The extension leaves the encoding of parts and metadata
to the application, which answers part of the objection: gossipsub carries the bitmaps, Ethereum defines them.
Waggle goes one step further. Its only data message carries an object ID, metadata about held pieces and the pieces,
the shape of a partial message, but as a protocol of its own outside gossipsub (Chapter 34, Sections 34.2.4 and
34.7.1).

### 20.7.3 Batch publishing: a local fix for the first hop

Chapter 19 showed that a home publisher's uplink sets the pace of the first hop. When the proposer publishes many
messages at once, as with 128 data columns, the default behaviour "queues a copy immediately to each" selected peer,
message after message. **Batch publishing** (Codex team, ethresear.ch 21713, February 2025) reorders the queue: first
one copy of every message, then the second copies, and so on. Chapter 23 computes that this lets the whole network
hold all columns after about 2.3 s of the proposer's upload, against about 18 s if every column goes to 8 peers in
turn. A Lighthouse developer called it a "useful change without requiring protocol coordination". It moves only the
latency corner, at no cost on the wire, because it changes nothing on the wire. It is not specified, and not every
client has it ("we don't have batch publishing", a Teku developer, 2025). On the peer-to-peer call of 2026-10-07 a
co-author of EIP-8411 argued for "at least the minimum, the segmentation and the batch publishing" for the execution
payload (transcript; Chapter 16). The call's recorded decision was only that Lighthouse would implement EIP-8411
whether or not Hegotá includes it (Hegotá declined it on 10 December 2026); the wording "consensus to proceed with
minimal segmentation and batch publishing" comes from a machine-made summary.

### 20.7.4 Choke and the lazy mesh: trading latency for duplicates

The oldest idea is to stop pushing on some mesh links. Two variants compete.

In **choke** (first drafted by a Lighthouse developer in 2022, PR #413; rewritten as a minimal extension in 2025,
PR #681), the *receiver* decides. A node that receives many duplicates from a mesh peer sends it `Choke`; the choked
peer "SHOULD NOT eager push messages to the the peer that choked it" and sends IHAVE instead, until an `Unchoke` or a
re-graft. Choking is not symmetric. "If there are no choked peers in the mesh, this version of gossipsub behaves
identically to the previous version." The receiver knows best which of its peers deliver late, so it can choke
exactly the peers whose copies are always duplicates. The danger is the same as for any optimisation of the mesh: "If
an attacker could force the whole network to choke honest peers" each hop would become slower (the PR's security
section). The author paused it in July 2025: "I'm prioritizing Partial Messages Extension #685 before Choke
Extensions."

In the **gossipsub v2.0 draft** (PR #653, since December 2024), the *sender* decides. For each message and mesh peer
it "tosses a coin": it either pushes the message or sends `IANNOUNCE` with the ID. A receiver that lacks the message
answers `INEED`, waits up to a `timeout`, then asks the next announcer. The parameter `D_announce` sets how many
mesh links are lazy: 0 gives today's gossipsub, the full degree gives the fewest duplicates. The authors' simulation
(ethresear.ch 21893, March 2025; 1,000 nodes, 80 % at 50 Mbit/s, 1 s timeout) found that with `D_announce` of 7 or 8
the network could deliver 32 blob-sized messages within 4 s instead of 16, and concluded "we can double whatever the
blob count is in Pectra". The same study found no gain for some settings, "because of the round-trip time", and
little gain for messages over 1 MB, because long transfers trigger the `INEED` timeout and cause more duplicates.

A Lighthouse developer stated the objection on the PR in March 2025: "In terms of latency, adding a RTT should be
strictly worse than just sending the message", and "When the network is not congested, this strategy is strictly
worse". The authors' own small-message runs agreed: pure push needed "roughly a fourth of the time to reach the whole
network". Some topics (columns) may want to trade latency for bandwidth, but the block topic does not, and a single
mesh rule cannot serve both.

Our simulator's `announce-pull` strategy is the limit of this idea, with every mesh link lazy. It sends almost exactly
one copy per node (amplification 1.00 at 1 kB and 100 kB, 1.25 at 2 MB) and is the slowest strategy at every size in
the 50 % home setting: t100 0.84 s against 0.31 s for the mesh at 1 kB, 5.72 s against 5.45 s at 2 MB (Section 19.12).
With only home nodes it becomes competitive at 2 MB (t100 12.5 s against 17.0 s for the mesh and 12.4 s with
IDONTWANT), because there bandwidth, not round trips, is the bottleneck. This is the whole debate in two numbers.

### 20.7.5 Preamble, topic streams and the stream problem

Two proposals attack a limit of the wire format rather than of the mesh. Gossipsub sends all RPCs to a peer on one
stream (Section 19.2.2). A receiver learns the message ID only after the whole message has arrived, and a 2 MB block
on that stream delays every small vote queued behind it.

**PREAMBLE and IMRECEIVING** (PR #654, December 2024, continued in #706 and #720 as "v1.4") send a short preamble with
the message ID and size before the body. The receiver then tells its other mesh peers "I am receiving this", so they
hold back their copies. The stated problems with v1.2 are exactly the race of Section 20.6.3: "Peers are unaware of
the msgID during download" and "Mesh members are not aware if a peer is receiving" the message.

**Topic Streams** (PR #729, July 2026) "moves topic scoped application messages to separate long-lived streams". It
names two problems of the single stream: "unnecessary head of line blocking between messages (especially problematic
when a large message in one topic delays small messages in another topic) and topic name overhead on each message".
Chapter 19 counted that overhead: a 47-byte topic string in every copy of a 240-byte attestation. Waggle builds one
stream per topic into its base design (Chapter 34, Section 34.2.3).

Neither proposal changes who receives what, so neither moves the duplicate corner much on its own. Both prepare the
ground for cancellation, the missing feature that ethp2p puts at the centre (Section 20.9.3).

> **Design decision: extensions to gossipsub instead of a gossipsub v2**
>
> - **The question.** How should gossipsub evolve for Ethereum's large and numerous messages: by a new major version
>   that changes how the mesh pushes, or by small optional extensions (2024-2026)?
> - **The options.** (a) Gossipsub v2.0 with lazy mesh links (`IANNOUNCE`/`INEED`). (b) Choke/unchoke. (c)
>   PREAMBLE/IMRECEIVING. (d) A modular rewrite ("Generalised Gossipsub"). (e) A new protocol for pieced objects
>   (Waggle). (f) An extension mechanism (v1.3) and targeted extensions, partial messages first.
> - **The choice and the reason.** Option (f). Lazy push "adds an RTT" per hop and is "strictly worse" when the
>   network is not congested (a Lighthouse developer on PR #653, March 2025). In June 2025 the same developer
>   supported the minimal choke extension because "it seems its difficult for us to agree to large changes to
>   specifications, so I'm in favour of incremental small changes that allow implementors freedom to optimize". Partial
>   messages gave the largest measured gain for data availability and could be deployed "in a backwards compatible
>   way" without a fork.
> - **If we had chosen differently.** With (a), the 2025 simulation suggests twice the blob throughput in a congested
>   network, but blocks and votes would pay a round trip per lazy hop, and a small-message test took about four times
>   as long with all links lazy. With (d) or (e), every client stack would need a large new implementation before any
>   gain. The cost of (f) is fragmentation: by November 2026 more than ten proposals are open, and the protocol that
>   Ethereum mandates is still `/meshsub/1.1.0`.
> - **Status.** v1.3 and partial messages specified in libp2p (merged 2025-08-15 and 2026-02-26) and in the consensus
>   specification for columns (PR #4558, merged 2026-03-25); partial messages on by default on mainnet in Lighthouse
>   since about October 2026 (reported on the peer-to-peer call of 2026-10-21), not yet in all clients; the other
>   proposals are open drafts, and Generalised Gossipsub was closed on 2025-11-26. Option (e) did not go away: by 27
>   November 2026 the Waggle draft had four implementations, and open drafts of EIP-8411 and EIP-8334 bind payload
>   chunks and votes onto it (Chapter 34). EIP-8334 had itself moved from partial messages to Waggle on 29 October 2026.
>   A rewritten Waggle specification was merged into `ethereum/network-specs` on 11 December 2026, with the status
>   experimental.

### 20.7.6 Gossipsub-Plus: ask one announcer at a time

The proposals above change what peers say to each other. **Gossipsub-Plus** (Csaba Kiraly, pull request #345 of
`ethereum/network-specs`, opened on 26 December 2026, status experimental) changes only how one node behaves. It adds
no message, no field and no protocol ID, so a client can ship it without asking anybody. The push along the mesh stays
as it is.

**The problem.** Gossipsub v1.1 does not say how many peers a node should ask for a missing message. go-libp2p asks
every peer that announces it. Suppose Bob, with 50 Mbit/s down, misses a payload of 1 MiB and five peers announce it.
One copy takes 1,048,576 × 8 / 50,000,000 = 0.17 s of his line. Five copies take 0.84 s, and four of them are waste.
rust-libp2p asks one peer (with peer scoring on) and nim-libp2p at most two, but both forget the other announcements.
If the asked peer fails, they must wait until somebody announces the message again.

**The request rule.** Bob stores every announcement of a message that he lacks. The specification calls a stored
announcement an **offer**. He then works through his offers:

1. He sends one `IWANT` to one of the peers that offered the message, and starts a clock: the **request window** `W`.
2. While the clock runs, he asks nobody else for this message, unless the asked peer disconnects.
3. If `W` ends without the message, he asks the next peer from his stored offers. He does not wait for a new `IHAVE`.
4. When a copy arrives, from whomever, he stops asking. After validation he deletes the offers.

He avoids peers to which he has sent an `IDONTWANT` for this message, because those may refuse to answer. Among the
others he prefers peers that he has not asked for it yet. A peer that let a whole window pass without any answer may be
**parked**: Bob asks it last until it answers again. Parking does not touch the score, because a slow honest peer can be
parked too. If several peers are equal, he should not use an order that every node would compute alike, such as the
lowest peer ID. Otherwise the whole network asks the same few peers.

```mermaid
sequenceDiagram
    participant C as Carol
    participant B as Bob (lacks M)
    participant D as Dave
    C->>B: IHAVE(M)
    D->>B: IHAVE(M)
    Note over B: two offers stored
    B->>C: IWANT(M)
    Note over B: window W runs:<br/>no second request
    Note over C: silent
    Note over B: W is over: Carol may be parked,<br/>next stored offer
    B->>D: IWANT(M)
    D->>B: M
    Note over B: M is valid: offers deleted
```

The picture shows the failure case. Carol announced M and did not deliver. Bob loses one window. Then he can ask Dave at
once, because he kept his offer. Without it he would also have to wait for the next announcement.

**How long is the window?** `W` must cover a round trip, the wait in the peer's send queue and the transfer. A home
uplink of 25 Mbit/s needs 336 ms for 1 MiB. If `W` is too short, Bob asks a second peer while the first copy is on its
way. If it is too long, each silent peer costs him more time. The text gives two starting values: 800 ms where
gossipsub fills the home downlinks, as in the slot of PQ Orbit, and 200 ms where the lines have room, as today. A
node may also measure how fast its peers answer and set `W` from that.

**Two rules for announcements.** First, a node spreads its `IHAVE`s over the heartbeat, for example in 16 steps,
instead of sending them all at once. Otherwise all requests come back together and their answers queue on one uplink.
Second, a publisher does not announce its own message at first. In the first moments it is the only node that has the
message, so every request would come to it and compete with its own pushes. It starts to announce when its last push is
written, or when a peer shows by an `IHAVE` or `IDONTWANT` that the message has spread, or after 10 heartbeats at the
latest. For a slow proposer this rule is the most important one. In simulation, with a proposer on a 50/25 Mbit/s
line and a block of PQ Orbit, 41 % of the votes were for its block with plain gossipsub and 98 % with Gossipsub-Plus.
With Gossipsub-Plus but without this rule it was 5 %.

**What it costs.** A node that receives pushes loses little. A node outside every mesh depends on requests, and one
request at a time is slower than five. At today's sizes 99 % of such nodes on 500 Mbit/s had the payload after 1.37 s
instead of 0.82 s. An attacker can use this: Mallory announces early, is asked early, and stays silent. Each such peer
costs Bob one window. Several of them, asked one after another, can carry a message past its deadline.

### 20.7.7 Gossipsub-PushPull: two pushes, then announcements

Gossipsub-Plus removes duplicates that come from requests. The duplicates of the push itself remain, and at today's
sizes they are the larger part. A second specification by the same author, **Gossipsub-PushPull** (pull request #346,
26 December 2026, experimental), builds on the first and reduces them too. It is the lazy mesh of Section 20.7.4 with
two differences: it uses the old messages `IHAVE` and `IWANT`, and it pushes less as the message spreads.

**The rule.** Bob accepts a message M that he did not publish. He looks at his mesh peers once:

1. He counts the **holders**: the mesh peers that have sent him an `IDONTWANT` for M. They have it already.
2. He removes the holders and the peer that delivered M from the list.
3. He pushes M to `max(0, R - holders)` of the rest, chosen at random, with `R` = 2.
4. He announces M to all the others at once, with an `IHAVE`. He does not wait for the heartbeat.

> **Example.** Bob has 8 mesh peers. Carol delivered M, and Dave has sent an `IDONTWANT`. So there is one holder, and 6
> peers are left. Bob pushes M to max(0, 2 - 1) = 1 peer and announces it to 5. Plain gossipsub would push 6 copies. If
> two peers had sent an `IDONTWANT`, he would push none: M has spread, and the rest can ask.

A publisher still pushes to its whole mesh, because nobody else has the message yet. A network can choose the topics and
the sizes for which the rule holds. The rule needs `IDONTWANT`, that is gossipsub v1.2, and it needs peers that treat an
announcement well. A peer that asks five announcers at once would bring the saved copies back. There are two ways to
know this. All nodes switch together, for example at a fork. Or a node says in its first message, the `Extensions`
message of v1.3, that it takes announcements instead of pushes. The field for this does not exist yet.

**A hidden limit.** By default a gossipsub node reads at most 10 `IHAVE` messages per peer and heartbeat
(`MaxIHaveMessages`, a defence of Section 20.3.5). With 256 votes in a slot the limit is reached at once, and a sender
must then push the rest. The specification therefore asks for a limit of 512. In simulation, a home node received 2.9 MB
of votes per slot with the limit of 10 and 0.7 MB with 512.

**Results.** Table 20.4 has the author's simulation of both rules: 1,000 nodes on links from 50/25 Mbit/s to 10 Gbit/s,
all with the same software, `W` = 800 ms, means over six random networks. One node in ten receives no pushes.

Table 20.4 - Gossipsub, Gossipsub-Plus and Gossipsub-PushPull in simulation (network-specs #345 and #346, 26 December
2026; "after" for the payload counts from its release)

| Load and measure | Gossipsub | Plus | Push-pull, block and payload | Push-pull, every message |
|---|---:|---:|---:|---:|
| **PQ Orbit** (block of 587 KB, payload of 1 MiB, 10 Gbit/s proposer) | | | | |
| 99 % of the 50/25 Mbit/s nodes have the block after | 6.55 s | 2.73 s | 3.24 s | 2.42 s |
| 99 % of the 50/25 Mbit/s nodes have the payload after | 10.51 s | 3.65 s | 3.84 s | 2.71 s |
| 99 % of the 500 Mbit/s nodes have the block after | 0.68 s | 0.70 s | 2.02 s | 2.04 s |
| received per slot, median 50/25 Mbit/s node | 74.6 MB | 25.0 MB | 10.5 MB | 4.8 MB |
| **Today's sizes** (50/25 Mbit/s proposer) | | | | |
| 99 % of the nodes have the block after | 0.20 s | 0.20 s | 0.45 s | 0.45 s |
| 99 % of the nodes have the payload after | 0.97 s | 0.78 s | 1.30 s | 1.29 s |
| received per slot, median 50/25 Mbit/s node | 16.6 MB | 13.3 MB | 11.8 MB | 6.6 MB |

Read the table by rows. Where plain gossipsub fills the home downlink, both rules make slow nodes faster *and* save
traffic. Shorter queues are worth more than the lost round trips. Fast nodes never had a queue, so they only see the
round trips: with push-pull 99 % of them have the block after 2.04 s instead of 0.70 s. At today's sizes nobody has a
queue, and push-pull saves half of the traffic but delays the block by a quarter of a second. This is the objection of
Section 20.7.4 in numbers: on a line with room, an extra round trip is pure loss.

There is a second price. If a home node proposes the block of PQ Orbit, the block reaches the well-connected voters
later: 99 % of the 10 Gbit/s nodes had it after 3.26 s instead of 2.10 s. Votes are due at 3 s, and a voter without the
block votes for an older one. By 5 s the home nodes had 93.7 % of the votes of the slot for this block, against 98.6 %
with Gossipsub-Plus.

The best mixture in these runs lets each node choose for itself. Slow nodes say that they take announcements, fast
nodes do not. When half of the network forwarded by the rule, the median 50/25 Mbit/s node received 13.2 MB instead of
25.0 MB, 99 % of these nodes had the block after 1.91 s instead of 2.74 s, and the fast nodes lost at most 0.1 s. Nodes
in between (200/100 Mbit/s) saved traffic and lost some time.

**What to keep in mind.** One author wrote the rules, the simulated router and the runs. The only misbehaviour that he
tested is silence: with one node in ten announcing and never answering, the block needed 2.78 s instead of 2.42 s under
push-pull. No peer tried to be asked first, and no run used peer scores. That matters for P₃ (Section 20.4.2), which
expects deliveries from mesh peers: under push-pull they deliver less. A false `IDONTWANT` gets a new effect too,
because two of them stop Bob's pushes. The other peers still get his announcement.

> **Design decision: how a gossipsub node forwards a large message**
>
> - **The question.** Should a node keep pushing every message to its whole mesh when messages grow to a megabyte?
>   Opened for Ethereum by network-specs #345 and #346, December 2026.
> - **The options.** (a) Push to the whole mesh and request from every announcer, as go-libp2p does today. (b)
>   Gossipsub-Plus: the same push, one request at a time. (c) Gossipsub-PushPull: push to two peers, minus the known
>   holders, and announce to the rest. (d) The lazy mesh of the v2.0 draft: a random choice per peer, with two new
>   control messages.
> - **The choice and the reason.** Not decided. The proposals form a ladder. (b) needs no agreement between clients. In
>   the author's runs it alone brings the block of PQ Orbit from a fast proposer to 99 % of the slow home nodes within 3
>   s. (c) saves far more traffic, but it needs a common switch or a new field, and it slows down fast nodes. It pushes
>   a little instead of nothing because the first hops decide the speed, and it stops pushing when `IDONTWANT`s show
>   that the message has spread. With `R` = 1 a silent peer hurts more; with `R` = 4 the block came 0.55 s sooner, for
>   7.9 MB instead of 4.7 MB per slot.
> - **If we had chosen differently.** If clients keep (a), the runs say that most votes miss the block of a home
>   proposer under PQ Orbit. With (d), pushes and announcements would be mixed at random, whether the message has just
>   started or almost finished.
> - **Status.** (b) and (c): Proposed, open pull requests with the status experimental and no review yet. A go-libp2p
>   branch implements (b). No consensus specification asks for either.

## 20.8 What measurements say

Gossipsub on Ethereum is one of the most measured peer-to-peer protocols in production. Table 20.5 puts the main
numbers of Chapter 19 and this chapter side by side.

Table 20.5 - Measured behaviour of gossipsub on Ethereum

| What | Number | Source and date |
|---|---|---|
| Duplicates per block, before IDONTWANT | 54 % of blocks with exactly 3; 1-2 % with none; tail 34-40 | ProbeLab, Holesky, 2024 (ethresear.ch 19921) |
| Duplicates per block, after IDONTWANT | mean 2 instead of 3; 9 % with none; tail 6-8 | ProbeLab, mainnet, 2025-05-27 (ethresear.ch 22652) |
| Duplicates with lazy path and IDONTWANT off | median 7 per block | independent Prysm and Geth node, December 2024 |
| Share of a node's total bandwidth | duplicates about 42 % (estimate: 7.3 % received, measured, plus sent duplicates assumed); IHAVE sent 23.4 %, IHAVE received 10 % | ProbeLab, about 250 peers, 2024 (ethresear.ch 19952) |
| IHAVE answered by IWANT | 1 in 100 (blocks), 1 in 10 (aggregates), 1 in 6 (sync contributions) | ProbeLab, 2024 (ethresear.ch 19686) |
| Available bandwidth in seconds 1-4 of the slot | mean 18-23 Mbit/s, 9-13 % less than in the rest of the slot | ProbeLab, December 2024 (ethresear.ch 21138) |
| Mesh size | stays inside 6 to 12; about 80 % of connections dropped within seconds | ProbeLab, Holesky, 2024 (ethresear.ch 19750) |
| Network diameter | 7 hops (model) | ProbeLab, 2025 (ethresear.ch 21561) |
| Block arrival | median 1.9 s after slot start, 99.94 % within 4 s | ethPandaOps, February 2026 |
| Gossip dispersion of blocks | median 104 ms (9 KB) to 348 ms (about 238 KB); ≈ 132 ms + 0.93 ms per KB | ethPandaOps, April-May 2026 |

Three conclusions follow, and they decide the rest of the chapter.

First, **for today's load, gossipsub works.** Blocks arrive well inside the deadline, and the gossip part of the
delay is a few hundred milliseconds. No measurement shows the mesh failing.

Second, **the cost is in the insurance, not in the delivery.** Most of a measuring node's bandwidth went to
duplicates and to IHAVE announcements sent and received, and almost all announcements for blocks were never claimed.
IDONTWANT cut the duplicate blocks by about a third, to about 3 copies in total. The heartbeat change that ProbeLab
recommended in 2024 (back to 1 s) was not made; it would reduce the number of IHAVE messages, not the number of
message IDs announced.

Third, **size is the variable that matters.** The fitted dispersion grows by about 0.93 ms per KB. Extrapolated far
beyond the measured range, which is a guess and not a measurement, a 2 MB block would add almost 2 s of gossip
dispersion: 132 + 0.93 × 2,000 ≈ 1,990 ms. Both regimes of Section 20.9 push exactly this variable.

## 20.9 Where gossipsub stops being enough

### 20.9.1 Large messages

Gossipsub is **store-and-forward**: a relay must receive and validate the whole message before it forwards any of it
(Section 19.7). Each hop costs a full transfer. For a home relay at 20 Mbit/s:

```text
150 KiB block:    153,600 × 8 / 20,000,000   = 0.061 s per copy   (unmeasured average, Section 20.6.1)
80 KiB payload:    81,920 × 8 / 20,000,000   = 0.033 s per copy   (measured compressed execution payload)
252 KiB proof:    258,048 × 8 / 20,000,000   = 0.103 s per copy
2 MB payload:   2,000,000 × 8 / 20,000,000   = 0.8 s per copy
```

A 2 MB message on a path with three home relays among 5 to 7 hops spends at least 2.4 s in their uplinks before the
farthest node has it, and each relay pays several copies, most of them duplicates. Our simulator shows the result:
with 50 % home nodes the 2 MB mesh needs 5.45 s to reach every node; with only home nodes, 17.0 s, and 12.4 s even
with IDONTWANT (Section 20.6.4 and Chapter 5). Chapter 16 expects average payloads of about 2 MB at a gas limit of
200 million, and Gloas gives the payload the second half of the slot. This is why EIP-8411 (Considered for Inclusion
in Hegotá on 29 October 2026, declined on 10 December) cuts the payload into 64 Merkle-committed chunks. Note how it
does so: each chunk is an ordinary gossipsub message on the topic `execution_payload_chunks`. EIP-8411 extends
gossipsub from the application side, with smaller messages and a cheap per-chunk check, and needs no change to the
router.

### 20.9.2 Many large votes

Post-quantum signatures create the opposite regime. A leanXMSS signature is 2,264 bytes (the scheme is under audit, so
the size is not final), and a vote is 240 - 96 + 2,264 = 2,408 bytes. How many such votes gossipsub must carry depends
on the design (Chapter 31).

- **PQ Orbit, the scheduled design** of Izar (Section 31.6), limits the votes instead of aggregating them. A slot has
  256 votes on one topic that every node joins: 256 × 2,408 B = 616,448 B.
- **PQ-Gasper**, the reference for a later aggregation step that no fork has scheduled, puts about 1,540 votes on each
  of 16 subnets per slot: 1,540 × 2,408 B = 3.7 MB per subnet before a 3-second deadline, and 24,600 × 2,408 B =
  59.2 MB in the whole network.
- **PQ-DC** (EIP-8453), the long-term research line, expects about 512 head votes per slot on one global topic. Each
  carries, besides the signature, a 1,320-byte proof that its sender was drawn for the slot, so it is
  8 + 41 + 2,264 + 1,320 = 3,633 bytes, and the topic carries 512 × 3,633 B = 1.86 MB.

Take four uploaded copies per message, the low end of Table 19.3; with 7-8 copies the figures almost double. Let the
votes arrive within two seconds (our assumption). Under PQ Orbit Bob then needs about 616,448 B × 4 × 8 / 2 s =
9.9 Mbit/s of upload, half of his 20 Mbit/s line. For one PQ-Gasper subnet, the one a beacon node relays, he needs about
3.7 MB × 4 × 8 / 2 s = 59 Mbit/s (our estimates). Now add what gossipsub spends per message, beside the payload, for a
node with about 100 peers:

```text
IHAVE:  ~22 targets × 3 heartbeats = 66 announcements × 20 B = 1,320 B
        per message
        (the same count as for the block in Section 19.11.2)
        PQ Orbit:          256 × 1,320 B ≈ 0.34 MB of IDs sent per slot
        PQ-Gasper subnet: 1,540 × 1,320 B ≈ 2.0 MB of IDs sent per slot
        PQ-DC head votes:   512 × 1,320 B ≈ 0.68 MB of IDs sent per slot
topic:  a topic string of about 47 B in every copy (today's attestation topic)
```

So the lazy path alone would add about half of the vote payload again, as IDs that are almost never claimed: 1,320 B
against a 2,408-byte vote is 55 %. The ethp2p authors report the same for today's attestations: "In some measurements
the receive bandwidth for IHAVE and IWANT is almost as much as the bandwidth used to transmit the actual messages
themselves." And IDONTWANT barely helps: a 2.4 kB vote crosses go-libp2p's 1 KB threshold, but its transfer takes about
1 ms (2,408 × 8 / 20,000,000), so the window 2d + T of Section 20.6.3 is almost all delay. Only copies that wait in a
queue can be saved. Izar does not require a change here; simulations of December 2026 found that plain gossipsub falls
behind on 50/25 Mbit/s links in the PQ Orbit slot, and that better request rules repair it (Csaba Kiraly,
https://ethresear.ch/t/26514, and Section 20.7.6).

The drafts already adapt gossipsub at the application level. For about a day (17-18 November 2026) PQ-Gasper had a
rule for aggregates: during the slot of the attestation, a node forwarded an aggregate only if it contained more
attesting balance than the best one it had seen for that committee (Chapter 28, Section 28.8.1). This
**only-the-best forwarding** fits the extended-validator interface of Section 19.7: an aggregate that is not better
than the best seen is IGNOREd, so it is neither forwarded nor penalised. Gossipsub needs no change for it. The draft
abandoned the rule because a dominant aggregate would have kept other votes off the chain. Since 19 November it limits
redundant aggregates at the sender instead: an aggregator does not broadcast an aggregate that one it has received
already covers. What gossipsub cannot change by validation is the per-message cost of the
mesh itself: the duplicates, the announcements and the per-hop store-and-forward of proofs of hundreds of kilobytes,
each verified again at every hop.

### 20.9.3 The case against gossipsub

The ethp2p project (Chapters 32 and 33) states the critique most completely. In its own words:

- **Store-and-forward.** Gossipsub "increases latency with message size, underuses available network capacity,
  wastes bandwidth due to the amplification factor necessary to retain security, and requires bookkeeping to contain
  that amplification."
- **No cancellation.** IHAVE and IDONTWANT "only help when the control message reaches a peer before that peer's
  queued push fires... Once a network write has started, gossipsub today has no cancellation semantics. Adding them
  would be a breaking change."
- **One size for all.** "Gossipsub, by contrast, treats every message identically", while "Ethereum objects tend to
  be bursty, time-sensitive, within specific size ranges, and often predictable (e.g. nodes know which attestations to
  expect in each committee)."
- **Overheads.** Topic names "represent 27% of the actual attestation data"; IHAVE/IWANT for attestations is
  "almost as much" as the messages.
- **No notion of a slot.** Messages of slot N-1 keep spreading in slot N, "a known problem with gossipsub today".

The answer ethp2p offers is erasure-coded broadcast over QUIC: relays forward coded chunks before they hold the whole
object, and redundancy comes from coding instead of from duplicate copies. "Redundancy via routing needs duplicate
tracking, control messages, and cancellation semantics. Redundancy via coding needs none of them." Our simulator
supports the direction for large messages on slow links: with only home nodes, a 2 MB message reaches every node in
3.1 s with Reed-Solomon chunks and 2.3 s with RLNC, against 17.0 s for the mesh. It also shows the limit: for 1 kB
and 100 kB messages with 50 % home nodes, both coded strategies are slower than the mesh. ethp2p's own simulation
of December 2026 finds gossipsub 5.2 times slower than Reed-Solomon for 2 MiB at the median, in a network of 500 nodes
with slow links (Chapter 33, Section 33.8).

## 20.10 The decision: extend gossipsub or replace it

This is the open networking decision of 2026. Both sides have strong arguments.

**For extending gossipsub.** It runs in every consensus client, with independent implementations in at least eight
languages (Go, Rust, Nim, JavaScript, Java, Zig, C# and Python). Its defences were evaluated under attack, and five
years of mainnet show no mesh failure. The v1.3 extension mechanism lets each improvement ship alone and without a fork:
partial messages went from a merged specification (February 2026) to default-on in Lighthouse on mainnet (about October
2026), and EIP-8411 chunks the payload on an ordinary gossipsub topic (in its merged text; an open pull request moves
the chunks to Waggle, Chapter 34). Rules such as only-the-best forwarding, tried and dropped in the PQ-Gasper draft,
live in the validation function. The request rule of Gossipsub-Plus is even local to one node, and in simulation it
repairs most of what the block of PQ Orbit breaks (Section 20.7.6). Small steps are also what client teams can agree on,
in the words of a Lighthouse developer: "it seems its difficult for us to agree to large changes to specifications". And
the replacement is young. In December 2026 ethp2p has no peer scoring, no discovery and no privacy layer; its wire
format was replaced as a whole on 7 December; its Reed-Solomon broadcast exists in one implementation, and the notes do
not yet let a second team build a compatible one; its evidence is simulation; and everything that gossipsub v1.1 learned
about Sybils would have to be learned again.

**For replacing it.** The two regimes of Section 20.9 are not tuning problems. Store-and-forward makes latency grow
with size times hops, and an extension cannot change that without per-part verification and forwarding, which is
already half a new protocol (PR #737, Waggle). Cancellation "would be a breaking change". One mesh rule cannot serve a
144-byte sync message, a 2.4 kB post-quantum vote, a 300 KiB proof and a 2 MB payload; Chapter 19 showed that even
the degree `D` is a compromise between small and large messages. The client team that wrote much of gossipsub's
evolution said in November 2025 that "we may be moving more towards custom implementations for our needs and shifting
from gossipsub" (a Lighthouse developer, closing PR #664). The post-quantum loads arrive in the same years that a new
stack would need to mature.

> **Design decision: extend gossipsub or replace it**
>
> - **The question.** For the loads of 2027 and later (megabyte payloads, hundreds of kilobytes of post-quantum votes
>   per slot under PQ Orbit, and with later aggregation megabytes of votes and large proofs), should Ethereum keep
>   gossipsub and extend it, or move to a purpose-built broadcast layer such as ethp2p? Debated in libp2p PRs and the
>   peer-to-peer calls since 2025.
> - **The options.** (a) Keep gossipsub and extend it (v1.3 extensions, partial messages, chunked messages, application
>   rules, better request and forwarding rules). (b) Run a coded broadcast beside gossipsub for the large objects only
>   (payloads, proofs), keeping gossipsub for votes and control. (c) Replace libp2p and gossipsub with a new stack
>   (ethp2p, "ethp2p unification").
> - **The choice and the reason.** Not decided. In practice the network moves along (a): v1.3, partial messages and
>   EIP-8411 are the steps that are specified or drafted (Hegotá declined EIP-8411 on 10 December 2026). Option (b) is
>   what the ethp2p work prepares: its shared QUIC connection lets ethp2p streams run beside libp2p on one connection
>   (Chapter 32), and its first stated target is execution-payload propagation after Glamsterdam through a canary in
>   one client. Option (c) appears only on the long-term roadmap.
> - **If we had chosen differently.** If Ethereum commits to (c) early, client teams carry two stacks for years and lose
>   the security record of v1.1 for a design measured only in simulation. If it stays with (a) too long, the
>   post-quantum votes and proofs meet a protocol that pays duplicates, announcements and full store-and-forward per
>   hop: in our simulator the all-home 2 MB case takes 17.0 s with the mesh and 2.3-3.1 s with coded broadcast, and the
>   IHAVE arithmetic above adds about half of the vote payload again. Option (b) splits the difference but
>   doubles the attack surface and needs a deduplication rule between the two paths; the lean clients that run both
>   today deduplicate at the consensus layer.
> - **Status.** Under debate as of 28 December 2026. Izar, the post-quantum fork after Hegotá, needs no new protocol:
>   gossipsub as today is its base case (All Core Devs consensus call #194, 22 December). Consensus specifications
>   mandate `/meshsub/1.1.0`; leanSpec (last changed 2026-09-02; archived on 29 November 2026 in favour of EthLib, so it
>   stays a record of the lean devnets) uses libp2p QUIC and gossipsub; two lean clients carry experimental,
>   off-by-default ethp2p paths beside gossipsub; ethp2p has no EIP and no fork assignment; the strawmap of 2026-12-14
>   places "p2p unification" in the fork L*. Two more candidates sit between (a) and (c): Waggle, a new pubsub draft
>   that runs beside gossipsub on the same libp2p connections (Chapter 34), and SEACAST, a dissemination schedule with
>   bindings onto gossipsub, Waggle and its own libp2p stream (Chapter 35). In one simulator SEACAST was faster and
>   lighter than both gossipsub and ethp2p's coded broadcast for a 1 MiB payload (Chapter 35, Section 35.10). For votes,
>   a simulation of November 2026 found that gossipsub cannot carry one PQ-Gasper subnet to home nodes (Chapter 36).

## 20.11 Back to the opening problem

We asked how a node can keep good mesh peers and push out bad ones when identities are free. Gossipsub v1.1 answers
with local behaviour: a score that rewards first deliveries, punishes silent mesh peers, invalid messages, colocated
identities and broken promises, and decays so that it measures recent behaviour; outbound quotas that inbound Sybils
cannot fill; backoffs; flood publishing; adaptive gossip; and opportunistic grafting to escape a poisoned mesh. In
2020 tests these defences kept delivery under a quarter of a second against 4,000 Sybils. On Ethereum they run with
parameters that every client chose for itself, and the record shows how easily a score punishes honest nodes that
are syncing, listening or simply running another client.

We also asked what the duplicates cost and how to reduce them. IDONTWANT halves them in a model and removed about a
third of them on mainnet, because it races transfers that cannot be cancelled. Partial messages, batch publishing and
chunked payloads went further for data columns and payloads, each by changing the application's messages rather than the
mesh. The new problem is the post-quantum workload. Under PQ Orbit a slot has 616,448 bytes of 2.4 kB votes on one
topic; the later aggregation designs would bring megabytes of votes and proofs of hundreds of kilobytes. Chapter 21
first gives the full arithmetic of today's attestations, Chapter 28 redoes it for post-quantum objects, and Chapters
32 and 33 examine the stack that proposes to replace the mesh.

## 20.12 What changes in the post-quantum era

Section 20.9 covered what the post-quantum loads do to gossipsub's dissemination. This section looks at the
defences of this chapter.

Gossipsub's scoring contains no public-key cryptography of its own. Its strongest input, P₄, comes from validation,
and validation means checking the signatures and proofs inside the messages. With hash-based signatures and STARK
proofs (Chapters 26 and 27), each check costs more. A REJECT will still come only after the check, so Mallory's
invalid messages will cost each victim more CPU before P₄ reacts. The graylist threshold, which lets a node stop
validating a spammer's messages, becomes more valuable, and the number of invalid messages a client tolerates before
it is reached is worth revisiting.

Three pieces around the score do depend on elliptic curves. Peer exchange carries signed peer records, signed with
the libp2p identity key (secp256k1 on Ethereum). P₆ counts peers per IP address, which assumes that identities are
cheap and addresses are not; that stays true, but post-quantum identities would make each handshake larger (Chapter
38), not identities more expensive. And the content of the IDONTWANT, IHAVE and partial-message bitmaps is hashes and
indices, which survive unchanged. Chapter 38 covers the post-quantum replacement of the node identity and the secure
channel; Chapters 28, 30 and 31 the topic layouts and loads of the proposed designs; Chapters 32 to 35 the
alternatives to the mesh; Chapter 36 what a simulation found when post-quantum votes met gossipsub's scoring and
queues. Izar's own change for this chapter is in the topics (Chapter 19): one attestation topic that every node joins,
so one set of topic score parameters covers all votes.

## Summary

- A gossipsub mesh trusts its peers to forward; with free identities, an attacker can try Sybil, eclipse,
  censorship, cold boot and covert flash attacks, and spam with invalid messages, IHAVE, IWANT and GRAFT.
- Gossipsub v1.1 defends with explicit peering, backoff, guarded peer exchange, outbound quotas (`D_out`), flood
  publishing, adaptive gossip, spam limits with promise tracking, score-based pruning and opportunistic grafting.
- The peer score is local and combines time in mesh, first deliveries, mesh delivery deficit and its sticky form,
  invalid messages, an application score, IP colocation and behavioural penalties; most penalties are squared, rewards
  are capped, counters decay.
- Thresholds turn the score into actions: below 0 a peer leaves the mesh, below the gossip threshold it loses
  IHAVE/IWANT, below the graylist threshold all its RPCs are ignored.
- In the 2020 evaluation with 4,000 Sybils, v1.1 kept p99 delivery between 141 and 205 ms, while v1.0 lost messages
  and needed up to 17 s.
- Ethereum never specified the score parameters; each client tunes its own, and only REJECT, which feeds P₄, is
  common to all; syncing nodes, short-lived subnets, listen-only tools and honest protocol slips all collided with
  scoring in practice.
- IDONTWANT (v1.2) asks mesh peers not to send a message the node already has; it can only stop copies that have not
  started, so it halves duplicates of large messages in the model but cut duplicate blocks on mainnet only from 3 to 2.
- After v1.2, the extension mechanism of v1.3 and partial messages shipped; choke, the lazy mesh of v2.0, preamble and
  topic streams are open drafts, each moving gossipsub toward fewer duplicates at some cost in latency.
- Two Ethereum drafts of 26 December 2026 change how a node asks and forwards. Gossipsub-Plus requests from one
  announcer at a time and needs no agreement. Gossipsub-PushPull pushes to at most two mesh peers and announces to the
  rest. In simulation both help slow home nodes when messages are large, and push-pull delays fast nodes.
- Waggle, a protocol beside gossipsub, is an experimental Ethereum specification since 11 December 2026.
- Gossipsub works for today's load, but store-and-forward and per-message overhead make large payloads and 2.4 kB
  post-quantum votes expensive; Izar's PQ Orbit keeps gossipsub and limits the votes to 256 a slot, and whether to
  extend gossipsub or later replace it with coded broadcast (ethp2p) is undecided.

## Check yourself

1. Why does Ethereum not admit only validators to the gossip mesh, as some other chains do?
2. A peer in your mesh forwards every message, but always 20 ms after your first copy has been validated. With a
   `MeshMessageDeliveriesWindow` of 5 ms, what happens to its P₃, and why is the window so small?
3. With the example weights of Section 20.4.4, how many invalid messages can a peer send before it loses gossip? What
   if w₄ were -5?
4. A counter decays with factor 0.9 per 1 s interval. After how many seconds has a penalty halved?
5. Why does a negative score first remove a peer from the mesh but keep it in the gossip exchange?
6. Bob's mesh peer Dave is 30 ms away on a 1 Gbit/s link. Can Bob's IDONTWANT prevent Dave's duplicate of a 150 KiB
   block? What changes if Dave is a home node with Bob at the end of a queue of 9 copies?
7. Why did IDONTWANT not change the median delivery time in the simulator, but shorten the tail?
8. Why is lazy push (`IANNOUNCE`/`INEED`) attractive for data columns and unattractive for blocks?
9. Compute the IHAVE bytes a node with about 100 peers sends per slot for 512 post-quantum head votes of 3,633 bytes.
   Compare with the payload.
10. Give one argument for extending gossipsub and one for replacing it that the other side cannot easily answer.

### Answers

1. Most nodes run no validator, validators do not want their IP address linked to their key, and about 790,000 keys
   cannot form a mesh. Admission would also make networking capacity depend on stake.
2. A delivery 20 ms after validation is neither first nor near-first, so it does not count; its P₃ deficit grows and
   it is pruned after the activation time. A wider window would let a peer earn credit by replaying messages it
   received from you.
3. Score -25c²; gossip threshold -4,000 at c² = 160, so it loses gossip at the 13th invalid message. With w₄ = -5 the
   score is -2.5c², so c² = 1,600 and c = 40.
4. 0.9ⁿ = 0.5 gives n = ln 0.5 / ln 0.9 = 0.6931 / 0.1054 ≈ 6.6 s.
5. A slightly negative peer may be honest but slow or syncing; it loses the expensive role (full messages) but can
   still announce and fetch, so the network does not split honest nodes. Only a strongly negative peer is ignored.
6. No: the IDONTWANT reaches Dave after 30 ms, and his copy (1.2 ms of transfer) left long before; only duplicates
   arriving later than 2d + T ≈ 61 ms after the first copy can be prevented. In a home queue Bob's copy would start
   about 8 × 61 ms ≈ 0.49 s later, so the IDONTWANT arrives in time and the copy is dropped.
7. The first copy that reaches a node is never cancelled, so the median is unchanged; removing duplicates from slow
   uplink queues lets the last useful copies leave earlier, so the slowest nodes gain.
8. Columns are large and many, so duplicates cost upload seconds and a round trip is cheap in comparison; a block must
   arrive as fast as possible before the attestation deadline, and when the network is not congested an extra round
   trip per hop is pure loss.
9. 512 × 66 × 20 B = 675,840 B ≈ 0.68 MB of IDs. The payload is 512 × 3,633 B ≈ 1.86 MB, so the IDs add about 36 %
   again. The announcement costs the same for every message, so the smaller 2,408-byte PQ-Gasper vote does worse: 55 %.
10. Extend: the replacement has no scoring, no discovery, one implementation and only simulation evidence, while
    gossipsub has years of mainnet under attack. Replace: store-and-forward and uncancellable transfers are built into
    gossipsub, so latency for large objects grows with size times hops whatever extension is added.

## Terms introduced

- **Sybil attack** - creating many cheap identities to gain influence in a network.
- **eclipse attack** - occupying all of a victim's connections or mesh slots so that it sees only what the attacker
  passes on; single-target or network-wide.
- **censorship attack (gossip)** - Sybils that forward all traffic except the messages of one target.
- **cold boot attack** - Sybils present when meshes form, so that no honest score history exists.
- **attack at dawn** - a cold boot attack aimed at nodes that join an existing network.
- **covert flash attack** - Sybils that behave well to build up score and then attack together.
- **explicit peer** - a peer kept connected and forwarded to outside the mesh and scoring, by out-of-band agreement.
- **`D_out` (outbound mesh quota)** - the minimum number of mesh peers on connections the node opened itself.
- **peer score** - a local number per peer computed from observed behaviour, used for mesh, gossip and graylisting
  decisions.
- **topic weight** - the factor that sets how much a topic's parameters contribute to the peer score.
- **P₁-P₇** - the score parameters: time in mesh, first deliveries, mesh delivery deficit, mesh failure penalty,
  invalid messages, application score, IP colocation, behavioural penalty.
- **near-first delivery** - a delivery that arrives while the first copy is being validated or within a few
  milliseconds after.
- **decay (score)** - the periodic multiplication of score counters by a factor below 1, so that the score reflects
  recent behaviour.
- **broken promise** - an IHAVE whose message never arrives after the IWANT; penalised through P₇.
- **graylisting** - ignoring all RPCs of a peer whose score is below the graylist threshold.
- **opportunistic grafting** - periodically grafting peers with above-median score when the mesh's median score is
  low.
- **`AcceptPXThreshold`** - the score a peer needs before its peer exchange list is accepted.
- **`dont_send_message_ids`** - the per-peer set of message IDs that a peer has declared, by IDONTWANT, it does not
  want.
- **Extensions control message (v1.3)** - a one-time announcement of the extensions a peer supports, sent in the first
  RPC on a stream.
- **partial message** - one or more verifiable parts of a full gossip message, identified by a group ID and requested
  with a parts bitmap.
- **batch publishing** - sending the first copy of every message before any second copy when the publisher's uplink is
  the bottleneck.
- **choke / unchoke** - proposed control messages by which a receiver tells a mesh peer to switch between lazy and
  eager push.
- **`IANNOUNCE` / `INEED`** - proposed control messages of the gossipsub v2.0 draft for lazy push on mesh links.
- **Gossipsub-Plus** - a draft of request and announcement rules for one gossipsub node, without a new message: one
  request at a time, paced announcements, own messages announced late.
- **offer** - in Gossipsub-Plus, a stored announcement: one peer has announced one message that the node lacks.
- **request window (`W`)** - the time in which a node waits for the peer it asked before it asks the next one.
- **Gossipsub-PushPull** - a draft in which a node pushes a message to at most two mesh peers, minus those known to have
  it, and announces it to the rest at once.
- **store-and-forward** - forwarding a message only after receiving and validating all of it.
- **only-the-best forwarding** - a validation rule that forwards an aggregate only if it improves on the best seen
  for its committee; specified in the PQ-Gasper draft on 17 November 2026 and abandoned the next day.

## Sources and further reading

Primary sources:

- libp2p gossipsub v1.1: https://github.com/libp2p/specs/blob/master/pubsub/gossipsub/gossipsub-v1.1.md - all
  defences, the score function, thresholds, decay, spam limits; the tuning section still says "TBD".
- All gossipsub specifications (v1.2 IDONTWANT, v1.3 extensions, partial messages):
  https://github.com/libp2p/specs/tree/master/pubsub/gossipsub
- Consensus specification, phase0 networking:
  https://github.com/ethereum/consensus-specs/blob/master/specs/phase0/p2p-interface.md - the "under investigation"
  note on scoring and the extended validators.
- consensus-specs issue #2009, "Gossipsub v1.1 new parameters": https://github.com/ethereum/consensus-specs/issues/2009
  - the 2020 discussion of standardising score parameters.
- Vyzovitis et al., "GossipSub: Attack-Resilient Message Propagation in the Filecoin and ETH2.0 Networks" (2020):
  https://arxiv.org/abs/2007.02754 - the attack classes and the evaluation in Table 20.2.
- libp2p PR #548 (gossipsub v1.2, IDONTWANT): https://github.com/libp2p/specs/pull/548
- libp2p PR #642 (IDONTWANT on publish): https://github.com/libp2p/specs/pull/642
- libp2p PR #653 (gossipsub v2.0 draft, lazy mesh): https://github.com/libp2p/specs/pull/653 - includes the
  "strictly worse" objection.
- libp2p PR #681 (choke extension): https://github.com/libp2p/specs/pull/681 ; earlier draft PR #413:
  https://github.com/libp2p/specs/pull/413
- libp2p PR #654 (PREAMBLE and IMRECEIVING): https://github.com/libp2p/specs/pull/654
- libp2p PR #664 (Generalised Gossipsub, closed): https://github.com/libp2p/specs/pull/664 - the closing comment on
  "shifting from gossipsub".
- libp2p PR #685 (partial messages): https://github.com/libp2p/specs/pull/685
- libp2p PR #729 (Topic Streams): https://github.com/libp2p/specs/pull/729 ; PR #732 (Waggle):
  https://github.com/libp2p/specs/pull/732

- Gossipsub-Plus: https://github.com/ethereum/network-specs/pull/345 ; Gossipsub-PushPull:
  https://github.com/ethereum/network-specs/pull/346 (both opened on 26 December 2026) - the rules, the parameters and
  the results of Table 20.4. The set-up of the runs is in https://notes.ethereum.org/@cskiraly/gossipsub-plus-pushpull .

Measurements and discussion:

- ProbeLab, "Status Update: IDONTWANT Message Adoption on Ethereum Mainnet" (2025): https://ethresear.ch/t/21819
- ProbeLab, "Impact of IDONTWANT in the number of duplicates" (2025):
  https://ethresear.ch/t/impact-of-idontwant-in-the-number-of-duplicates/22652 - the mainnet effect of v1.2.
- ProbeLab, "Ethereum Node Message Propagation Bandwidth Consumption" (2024):
  https://ethresear.ch/t/ethereum-node-message-propagation-bandwidth-consumption/19952
- "Doubling the blob count with Gossipsub v2.0" (2025): https://ethresear.ch/t/21893 - the lazy-mesh simulation.
- Gossipsub batch publishing (2025): https://ethresear.ch/t/21713
- Partial messages and cell-level dissemination (2025): https://ethresear.ch/t/23017
- The book's experiment `experiments/gossip-sim/README.md` - the IDONTWANT, announce-pull and silent-node runs and
  their limits.
- ethp2p specifications and simulations: see Chapters 32 and 33 and `sources/notes/ethp2p.md`.
