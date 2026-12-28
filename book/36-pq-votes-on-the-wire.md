# Chapter 36. Post-quantum votes on the wire: what the simulations found

> **In one paragraph.** Chapters 28 and 31 showed on paper that one PQ-Gasper subnet carries about 1,540 votes of
> 2.4 kB in every slot, and they asked whether gossipsub can deliver that to home nodes. In November 2026 the first
> large simulation answered, for its model of the network: no, not on the links of EIP-7870. This chapter explains the
> study, follows one home node through one slot with the arithmetic, and then takes the failure apart mechanism by
> mechanism: the uplink, TCP, queues that expire, peer scoring and packet loss. Then it treats every proposed way out
> as a design decision with a price. The design that developers scheduled in December 2026, PQ Orbit, takes one of these
> ways: only 256 validators vote in a slot. Section 36.11 puts its slot on the wire. The votes become a small load, and
> the block becomes the large one. Afterwards you can read any simulation of post-quantum votes and ask the right
> questions about it.

**You need:** Chapter 19 (Gossipsub I), Chapter 20 (Gossipsub II), Chapter 21 (Attestations on the wire), Chapter 28
(The attestation pipeline, redesigned), Chapter 31 (Roads to post-quantum finality). Chapters 33 to 35 help for
Sections 36.8.7 and 36.11. **You will meet again:** Chapter 37 (Choosing the broadcast layer), Chapter 41 (Migration),
Chapter 42 (The decision catalogue), Chapter 43 (Open problems), Chapter 44 (Laboratory).

## 36.1 The question the specifications cannot answer

A specification can say how large a message is and when it is due. It cannot say whether ten thousand real machines,
on real home lines, will deliver it in time. Chapter 31 ended with exactly this gap.

**Two designs, one scheduled.** This chapter needs two designs, and only one of them has a place in a fork.

- **PQ-Gasper** is the draft that keeps today's consensus protocol, in which every validator votes once per epoch, and
  replaces its BLS signatures with hash-based signatures (Chapter 31). It is not scheduled. It is the working draft
  for the step in which votes are aggregated into proofs.
- **PQ Orbit** (EIP-8558) is scheduled for Izar, the first post-quantum fork of the consensus layer, since 22 December
  2026. At most 8,192 validators vote in an epoch, 256 in a slot, and nothing is aggregated (Section 31.6).

Most of this chapter is about PQ-Gasper, because its load is what the simulations of November 2026 tested, and
because the plan after Izar is to let every validator vote again. Section 36.11 applies the same method to PQ Orbit.
A reader who only wants to know what Izar asks of a home node can start there.

Recall the problem of PQ-Gasper. Since 15 December 2026 the signature is 2,264 bytes (leanXMSS, Chapter 26, Section
26.8.4). A whole vote, the signature together with the vote data, is 2,408 bytes (Chapter 28). Every validator votes
once per epoch, so about 25,000 votes travel in each 12-second slot. The draft splits them over 16 attestation
subnets: gossip topics, each carrying the votes of one committee (Chapter 21). In every slot each subnet must bring
about 1,540 votes to the committee's **aggregators**, the few validators that turn the votes into one proof. That is
1,537 × 2,408 ≈ 3.7 MB. One of today's 64 subnets carries about 384 BLS votes of 240 bytes, 92 kB per slot (Chapter
31): 40 times less. And every node that joins a subnet, including a staker's machine at home, relays all of its votes
to its peers. The draft fixes the 16 subnets, the signature size and a deadline 3 seconds into the slot. Whether the
network can carry that, Chapter 31 said, "is answered by measurement, not by reading the specification".

The size is not final: the signature scheme is under audit. The study was run with 2,404-byte signatures, and this
chapter keeps the numbers of every simulation with the size it was run with. Section 36.2.1 shows why the study's load
is nevertheless almost exactly the load of the current draft.

Potuz, a developer of the Prysm client, had asked for the measurement on 9 November 2026: "We need POCs on the CL
right now to see whether gossipsub is even viable, or whether we will be forced to move to Waggle or whatever its
replacement is." He also asked that the simulations be checked: "We need to verify and audit the simulations, and not
just trust the few eyes that have gone over them."

Two weeks later the first quantitative answer was public. The repository `ethereum/dc-networking` received two draft
posts dated 24 November 2026, "Can PQ Gasper run on gossipsub?" and "What a node needs to carry one PQ Gasper subnet",
and the simulations behind them, merged on 25 November. Their headline is short: "**Not at 1,600 signatures per
subnet.**" In the worst simulated slot, only 23 % of home nodes without validators and 53 % of **home stakers**
(validators run on a home line) held every signature at the study's deadline, 8.0 s into the slot.

This chapter is about that result: what was simulated, why the home nodes fail, and what could fix it. Later sections
add the evidence that followed: the comparisons of broadcast designs for the proofs and the devnets that ran them
(Section 36.8.9), the first simulations of votes on announce-and-request protocols (Section 36.8.10), the first
networking design of PQ-DC, the "strawman" of 3 and 4 December (Section 36.9), and the simulated slot of PQ Orbit
(Section 36.11). The chapter describes the state of 23 December 2026. Each simulation keeps the date, the draft and the
message sizes it was run with; our own arithmetic uses the sizes of 15 December 2026.

One rule runs through the whole chapter. Three kinds of statement must never be mixed:

- **What the specification says.** Three texts of the consensus specifications matter here. The Izar upgrade in
  `specs/izar/` (PQ Orbit) is merged into the main branch. The `pq` branch (PQ-Gasper) is not merged. It also carries
  **PQ-DC**, decoupled consensus with post-quantum signatures, as EIP-8453 in `specs/_features/eip8453/`
  (Chapter 31).
- **What the model assumes.** The study's choices: when votes are published, what counts as a pass, which links the
  nodes have, which software they run. A model is a set of decisions made by its authors.
- **What was measured on a real network.** Little. Three devnets of the `pq` branch measured the broadcast of proofs
  between 8 and 12 December 2026, with 65,536 validators on 189 machines (Section 36.8.9). A first small devnet of PQ
  Orbit has run since 17 December, on servers and without a published study of delivery times (Section 36.11.5).
  Nobody has carried mainnet-sized post-quantum vote traffic over real home lines.

A simulation result is a measurement of the model, not of the network. When this chapter says "the home nodes fail",
read "the simulated home nodes fail under the model's assumptions". The assumptions are listed, and Section 36.10
shows how to judge them.

> **Status (23 December 2026).**
>
> - **PQ Orbit** (EIP-8558): **Scheduled** for Izar at the consensus-layer call of 22 December (ACDC #194), and
>   specified in `specs/izar/` of the consensus specifications. The fork epoch is not set. The maximum size of a block
>   and optional changes to its broadcast are open.
> - **PQ-Gasper** (EIP-8530 on the unmerged branch `pq`, head `4aa9b2e` of 15 December): **Specified**, on devnets, in
>   no fork. **PQ-DC** (EIP-8453, the same branch): Specified with open parts, in no fork; its networking strawman is
>   agent-written.
> - **The study** (dc-networking): a simulation, written up as drafts dated 24 November 2026. The repository stands at
>   `fe45a63` (7 December).
> - **WOOF** for proofs (EIP-8529): **Devnet**, in an open pull request (#12792). Three devnets compared it with
>   gossipsub between 8 and 12 December (Section 36.8.9).

## 36.2 The load, restated

### 36.2.1 The bytes: the book's numbers and the study's numbers

Chapters 28 and 31 computed the vote stage of PQ-Gasper from the specification and from the validator count of
18 November 2026. The study computed it from a round number of validators and counted only the signature bytes. Table
36.1 puts the two side by side.

Table 36.1 - One PQ-Gasper subnet per slot: the book's reference values and the study's load

| Quantity | Chapters 28 and 31 | The dc-networking study |
|---|---|---|
| Validators | 786,795 (18 November 2026) | 800,000 ("800k") |
| Votes per slot (validators / 32) | about 24,600 | 25,000 |
| Subnets | 16 (`ATTESTATION_SUBNET_COUNT_PQ`) | 16 |
| Votes per subnet per slot | about 1,540 | 1,600 simulated (800,000 / 32 / 16 = 1,562.5, "about 1,600") |
| Bytes counted per vote | 2,408 (whole `SingleAttestation`: 144 + a 2,264-byte signature) | 2,404 (signature only, at the size of November 2026) |
| Bytes per subnet per slot | 3.70 MB | 3.84 MB |
| Messages per subnet per slot | about 1,540 (one vote each) | 302 (bundles of up to 16) |
| Published | due at 3 s (specification) | 4.0-4.5 s (model) |
| Needed by | the aggregators' cutoffs, 4.8-6.6 s (specification) | 8.0 s, by every node (model) |

The bytes per vote are almost equal, and this is a coincidence of two differences. The study's signature is 140 bytes
longer than the current one. But the study leaves out the 144 bytes of indices and vote data of a
`SingleAttestation` (8 + 8 + 128 bytes, Chapter 28). So its 2,404 bytes per vote stand for the 2,408 bytes of a whole
vote today. What remains is the count: 1,600 votes per subnet instead of 1,537. The study therefore simulates
1,600 × 2,404 = 3,846,400 bytes, 4 % more than our 1,537 × 2,408 = 3,701,096 bytes. **Its result applies to the
current draft without scaling.** Our calculator gives the same answer from the book's side:

> **Try it.** `experiments/attestation-bandwidth` (Chapter 28) with the study's validator count:
>
> ```text
> python attestation_bandwidth.py --design pq-gasper --validators 800000
> ```
>
> prints, among other lines,
>
> ```text
> one subnet x 4 copies: 15.05 MB/slot, 10.0 Mbit/s avg, 60.2 Mbit/s in 2 s
> ```
>
> Its votes row shows 25,000 votes of 2,408 bytes and 3.76 in the column `subnet MB`: 3.76 MB per subnet with whole
> `SingleAttestation`s, against the study's 3.84 MB of signatures. With `--sig-size 1200` you can see what a much
> smaller signature would change: 1,344-byte votes and 2.10 MB per subnet.

The message count is the real difference, and it is a model choice. The specification validates one
`SingleAttestation` per gossip message on `beacon_attestation_{subnet_id}`. The study lets each publisher "bundle its
own into messages of up to 16". A node that runs many validators thus sends one message for up to 16 of its votes.
This is close to the idea of EIP-8334 (Section 36.8.6), but it is not EIP-8334's wire format and not the
specification. It makes the load easier for gossipsub, because every message also costs control traffic. Keep this in
mind: the specification's 1,540 single messages would be harder than the study's 302 bundles.

Who publishes matters too. The study draws each slot's signers in proportion to the validators on each host of a
mainnet crawl. Hosts with more than 8 validators hold most validators, so 97.6 % of the signatures come from hosts on
1 Gbit links (the study's report; the post rounds this to 98 %). The home nodes publish almost nothing. Their load is
the votes of others, which they receive and forward.

### 36.2.2 The clock: the PQ-Gasper specification and the study's model

This chapter uses the `pq` branch at commit `4aa9b2e` of 15 December 2026. Its timing of votes and aggregates is that
of 26 November. Three later changes matter for the load. A node joins **one** attestation subnet instead of two
(`SUBNETS_PER_NODE_PQ = 1`, commit `780d3d1` of 7 December). The payload timeliness committee has 32 members
(`PTC_SIZE_PQ`, the same day). And `XMSS_SIGNATURE_SIZE` is 2,264. Chapter 28 describes the pipeline in full: the
staggered schedule with the specification's own timing table in Section 28.5.1, and the rules for forwarding and
skipping aggregates in Section 28.8.1. Table 36.2 is only a recap of the four rules that matter here.

Table 36.2 - Rules of the vote and aggregate stages of the `pq` branch (recap of Chapter 28)

| Rule | What it means for this chapter |
|---|---|
| Superset rule for aggregates | gossip ignores an aggregate only if one already seen covers all of its attesters |
| Votes included two slots later | `MIN_ATTESTATION_INCLUSION_DELAY_PQ = 2`: the votes of slot N go into block N+2 at the earliest, 24 s after the start of slot N |
| Staggered aggregators | the aggregator at position p (0 to 3) stops collecting at 4.8 + 0.6 × p s and broadcasts at 7.2 + 0.6 × p s (`AGGREGATION_CUTOFF_BPS = 4000`, `AGGREGATOR_DELAY_BPS = 500`, `AGGREGATE_DUE_BPS_PQ = 6000`) |
| Skip redundant aggregates | an aggregator does not broadcast if an aggregate it has received already includes all of its attesters |

Votes are due at 3 s (`ATTESTATION_DUE_BPS_GLOAS = 2500`), and each committee has exactly 4 aggregators
(`AGGREGATORS_PER_COMMITTEE`). So the first aggregator of a committee collects votes for
1.8 s after the deadline, the last for 3.6 s.

The study does not use this schedule. Its votes go out at 4.0-4.5 seconds and must be everywhere at 8.0 seconds.
These are the times of today's beacon chain before the Gloas fork: attestations at one third of the slot, aggregation
at two thirds. Figure 36.1 puts the two clocks on one line.

Figure 36.1 - The vote window: PQ-Gasper specification versus the model

```mermaid
%%{init: {"gantt": {"fontSize": 14, "sectionFontSize": 14, "barHeight": 24, "leftPadding": 110}}}%%
gantt
    dateFormat x
    axisFormat %s s
    tickInterval 1second
    section Slot N
    slot N, 0 to 12 s                   :0, 12000
    section Specification
    votes due, 3 s                      :milestone, 3000, 3000
    aggregator 0, 1.8 s to its cutoff   :3000, 4800
    aggregator 3, 3.6 s to its cutoff   :3000, 6600
    section Model
    votes published, 4.0-4.5 s          :4000, 4500
    window, 3.5-4 s                     :4000, 8000
    every node holds all, 8 s           :milestone, 8000, 8000
```

Each bar is a stretch of time in slot N. In the specification, aggregator 0 collects votes from 3 s to its cutoff
at 4.8 s and aggregator 3 until 6.6 s; the cutoffs of aggregators 1 and 2 fall between them, at 5.4 s and 6.0 s. In
the model, the votes go out between 4.0 and 4.5 s and every node must hold all of them at 8 s.

So the study's window, 3.5 to 4 seconds, is about what the *last* aggregator of a committee gets in the
specification (3.6 s). The first aggregator gets half of it. The study does not make this comparison; it is ours. It
means that the study is not harsher than the specification on time. If anything, the specification asks for more.

### 36.2.3 Who must hold the votes

The study's pass rule demands that every node of the subnet hold every signature at 8.0 seconds. Is that too strict?
In the specification only the 4 aggregators of a committee need all of its votes. But the 4 aggregators are sampled
in proportion to effective balance, so any validator can be drawn, including a home staker with one validator. The
aggregation committee is public 1 to 2 epochs ahead, but gossip does not route votes to it: the subnet delivers to
all of its members alike. A subnet that leaves a quarter of its members incomplete leaves some aggregators incomplete
too. The rule "every member, 99 % of each class" is a way to measure the subnet as a delivery
system.

There is a second reader of the votes. Fork choice counts them. The study's builders post (Section 36.8.4) states
the safety point in one line: "slot N's votes have to reach every node before block N+1 does", because the next
proposer's block carries a boost worth 40 % of one slot's stake. Today most nodes learn the votes from aggregates; in
PQ-Gasper the aggregates are proofs broadcast at 7.2 to 9.0 seconds. That path is not simulated in the study.

### 36.2.4 The smallest possible load

Before we look at gossip, compute the floor. Suppose a perfect broadcast in which every node receives each byte of the
subnet exactly once, and in which every node uploads as much as it receives. Then each node moves 3.84 MB in and
3.84 MB out within the window.

```text
one copy of one subnet:  3,846,400 B × 8 / 4 s ≈ 7.7 Mbit/s, in and out

as a share of the uplink, over the 4 s window:
  EIP-7870 full node   50/15 Mbit/s    7.7 / 15  ≈ 51 %
  EIP-7870 attester    50/25 Mbit/s    7.7 / 25  ≈ 31 %
  home node in Lisbon  100/20 Mbit/s   7.7 / 20  ≈ 38 %
```

Keep these three percentages in mind. Section 36.5 will show that in the simulation a home class starts to fail when
the subnet takes about half of its uplink. A perfect broadcast with symmetric upload would already put the weakest
class at that line. Gossip is not a perfect broadcast: a gossipsub node in this study received each message about 4 to
5.5 times.

The current draft has almost the same floor. Counted in signature bytes only, as the study counts, 1,600 signatures of
2,264 bytes are 3.62 MB. Counted in whole votes, which is what the uplink carries, they are 3.85 MB. Gossipsub then
multiplies the floor by its copies; we take four, the low end of the measured range (our arithmetic):

```text
one copy, signatures only:  1,600 × 2,264 B × 8 / 4 s ≈ 7.2 Mbit/s
one copy, whole votes:      1,600 × 2,408 B × 8 / 4 s ≈ 7.7 Mbit/s
four copies, whole votes:   4 × 7.7 ≈ 31 Mbit/s over the 4 s window
  share of the uplink:      50/15: 205 %   50/25: 123 %   100/20: 154 %
```

So a perfect broadcast would leave some room on every home line. Gossipsub with four copies asks for more than the
whole uplink on all three. Section 36.4 follows this overload through one slot.

## 36.3 The study: dc-networking and its simulation

### 36.3.1 The project

`ethereum/dc-networking` describes itself as a "Cross-team tracker for the networking side of decoupled consensus
with post-quantum signatures (PQ-DC): delivering and aggregating hash-based AC (available-chain) and FG
(finality-gadget) votes at validator-set scale." It started in July 2026 as a working group for decoupled consensus
with BLS signatures (Chapter 31). Its meeting notes list researchers and client developers from several teams. After
the call of 12 November 2026 decided that decoupled consensus would only be built with post-quantum signatures, the
group turned to post-quantum votes. When PQ-Gasper appeared as the faster alternative, the group tested it too.

The study of PQ-Gasper is the work of Yann Vonlanthen, who merged it as pull request #1 on 25 November 2026 (commit
`5254f1af`). The repository contains material of three kinds, and they deserve different trust:

- **Posts** (`posts/`): short write-ups in the owner's voice. The two posts about the study are marked "Draft,
  2026-11-24"; the post on avenues and the post on builders carry no date. This chapter quotes the posts most.
- **Reports and research notes** (`research/`): the full result tables of each study, and analyses. Several notes are
  marked "provenance: agent": they were written by a software agent from sources the owner collected, and the owner
  "has not reviewed the text line by line". This chapter says so when it uses one.
- **Personal folders** (`personal/`): unreviewed scratchpads, such as slides for a call. Treat them as a person's
  working notes, not as results.

Meeting summaries in the repository are machine-made by the video-call software. Where the chapter quotes a call, it
uses the transcript, not the summary, unless it says otherwise.

Besides the study, the repository (commit `fe45a63`, 7 December 2026) holds four things that this chapter uses:

- agent-written studies of how aggregators should cover the subnets (Section 36.8.1);
- Sukun Tarachandani's runs of Pollinate (Section 36.8.10);
- the PQ-DC strawman with its Shadow runs (Sections 36.8.10 and 36.9);
- **Weave** (draft v0), an agent-written protocol draft in which aggregates travel on the gossip topics
  `attestation_aggregate_{subnet_id}` and `attestation_aggregate`. Its header says that it "is a first draft to react
  to" and that "nothing in it is decided beyond what is marked as his" (Yann's).

Some of the agent-written files no longer carry the agent mark. This chapter names the origin wherever it uses one.

### 36.3.2 The simulator and the node

The study uses **Shadow**, a discrete-event network simulator that "runs each node's real binary as a Linux process,
and emulates the network and TCP under it in simulated time". The code that runs is real networking code; the wires,
routers and the kernel's TCP are simulated. Shadow 3.3.0 was patched three times:

1. Two bug fixes. Shadow ignored the upload limit of a host and used its download limit instead. A two-host check in
   the patch notes shows the size of the bug: a client with 50 Mbit/s down and 15 Mbit/s up sent 6.7 MB in 1.1 s
   before the fix and in 3.7 s after it. A second bug capped each `send()` at 65,535 bytes and could stall a
   connection for good on fast links. Any older Shadow study of home uplinks without the first fix overstates them.
2. Per-packet jitter.
3. A TCP that follows Linux 6.12: CUBIC congestion control with HyStart, Linux's round-trip estimate and timeouts, and
   **slow start after idle** (explained in Section 36.6.6).

Each simulated host runs `wbsim`, "a rust-libp2p node (TCP, noise, yamux) on gossipsub 0.49.5". The version is that
of the `libp2p-gossipsub` crate. The node sends `IDONTWANT` for messages above 1,000 bytes (Chapter 20). It scores
peers as each client does (below). Two small patches change gossipsub. One allocates send queues only when needed, to
save memory; the authors state that "Messages are queued and dropped exactly as before". The other adds each client's
rules for scoring `IWANT` promises.

Every simulated node is a member of the one subnet under test, and only of it. The 2,048 hosts "stand for one
subnet's members". This matches the current draft, in which a node joins one subnet (`SUBNETS_PER_NODE_PQ = 1`). When
the study was written, the draft still had today's two subnets per node (`SUBNETS_PER_NODE = 2`, Chapter 21), so a real
node would have carried twice the study's load: "The load adds up per subnet joined", in the authors' words.

### 36.3.3 The hosts and their links

The 2,048 hosts are sampled from a crawl of mainnet that maps validators to nodes. The crawl itself is not published,
"because it maps validators to nodes". Its validator counts decide each host's link:

- Hosts with more than 8 validators, plus a random 20 % of the rest, get **1 Gbit/s**: 742 hosts, 36 %. The authors
  call this share "an assumption".
- The other hosts keep the links of **EIP-7870**: 50/25 Mbit/s (down/up) if they run validators, 976 hosts; 50/15
  without validators, 330 hosts.

**EIP-7870** is an informational EIP with status "Living", created in January 2025, that recommends hardware and
bandwidth for node operators. Its table gives 50 Mbit/s down and 15 Mbit/s up for a full node, 50/25 for an
attester, and 100/50 for a local block builder. For the attester it notes a "Minimum tested: 15 Mbps (as per
ethPandaOps simulations where 40% of the network had Gigabit connections and the other 60% had 15 Mbps upload)", and
"25 Mbps was chosen as a buffer". So the two home classes of the study are the two EIP-7870 home recommendations.
This book calls a group of simulated hosts with the same link a **link class**: 50/15, 50/25 and 1 Gbit.

Our home node in Lisbon, at 100/20 Mbit/s, is not one of the classes. Its uplink lies between the two home classes,
and its downlink is twice theirs. Section 36.6 shows that the uplink decides; the Lisbon node should therefore behave
between the two home classes. That is our inference, not a run.

### 36.3.4 Clients, scoring and the realism layer

Each host runs the gossipsub parameters, peer target and peer scoring of one client, in the shares that the ProbeLab
crawler reports:

Table 36.3 - Client parameters in the simulation (from the study's setup)

| Client | Share | Peer target | Mesh degree D (low / high) | Heartbeat |
|---|---|---|---|---|
| Lighthouse | 53 % | 200 | 5 (3 / 10) | 1 s |
| Prysm | 21 % | 70 | 8 (6 / 12) | 0.7 s |
| Nimbus | part of the other 26 % | 160 | 8 (6 / 12) | 0.7 s |
| Teku | part of the other 26 % | 100 | 8 (6 / 12) | 0.7 s |
| Lodestar and others | part of the other 26 % | 200 | 8 (6 / 12) | 0.7 s |

All of them run on rust-libp2p's send queues, whatever the real client uses. This matters later (Section 36.6.3).
Scoring is "client-faithful": the authors read each client's scoring code and reproduced it (a report in the
repository lists the rules per client). The post-quantum topic is scored as one of 16 subnets.

On top of the topology the study adds a **realism layer**, calibrated against today's mainnet:

- Round-trip times between 12 cities, from public ping measurements.
- An access line for each home node, drawn independently of its speed: fiber-grade (45 %), cable-grade (33 %) and
  DSL-grade (22 %), adding 4, 8 and 13 ms each way and losing 0.05, 0.1 and 0.25 % of packets in each direction. The
  latencies come from measurements of the US regulator FCC; the loss values are "estimates within the FCC's 'a few
  tenths of a percent is common'". Data-centre links lose 0.01 % within a continent and 0.05 % between continents.
- Packets are lost independently of each other. Real lines lose packets in bursts.
- 30 % of home hosts behind NAT ("never discovered, inbound refused").
- Churn: connections live 30 minutes on average, nodes restart, 0.5 % leave and 0.5 % join.
- Signature verification costs 400 µs per signature, on 4 worker threads on home hosts and 8 on 1 Gbit hosts, and
  three times more on a fifth of home hosts.
  The 0.4 ms comes from older leanSig benchmarks and was "not re-checked". A later measurement of leanXMSS verification
  gives about 32 µs (Section 36.6.8), so the model is pessimistic here.
- Incoming packets of each node wait in a **CoDel** queue: "once packets have waited more than 10 ms for 100 ms, it
  drops packets at a rising rate until the wait is short again." The upload side has no such queue; outgoing data
  waits in TCP send buffers and "is delayed, not dropped".
- Background traffic: blocks, data columns, aggregates and sync-committee messages at mainnet rates. Today's BLS
  attestations are left out, because PQ-Gasper replaces them.

The authors calibrated this layer with today's BLS traffic and no post-quantum votes, at 2,048 hosts. The simulated
blocks reached nodes at a median of 1.84 s, against 2.06 s on mainnet; at the 99th percentile 4.48 s against 4.52 s.
Duplicates per attestation were 2.17 against a mainnet median of 2. "The calibration found the sim's blocks spread
faster than mainnet's (about one gossip hop fewer than a ~10k-node network)."

### 36.3.5 Runs and the pass rule

A run simulates 30 seconds of warm-up and then 20 slots of 12 seconds. The main study has twelve runs: six loads (200,
300, 400, 600, 800 and 1,600 signatures per subnet per slot), five runs that change one thing at a time, and one
diagnostic. All use one random seed. "2,048 nodes is the largest network that fits the simulation machine", a server
with 96 CPUs and 503 GiB of memory; a run took 1.3 to 2.6 hours and up to 235 GiB. The 1,600 run "stopped after slot
14 at its memory limit".

The **pass rule** of the study: from slot 2 on, at least 99 % of the nodes of each link class hold every signature of
the slot at 8.0 s, in every slot, and late first deliveries (signatures first received between 8 and 16 s) do not
build up over the run. Slots 0 and 1 are warm-up.

Read the rule carefully. It is a rule about *classes* in the *worst slot*. A class with 330 nodes may have at most 3
incomplete nodes in any slot. A result like "53 % complete" means that in the worst slot only 53 % of the class had
everything; it does not mean that they lost half of the signatures. The study reports the missing share separately.

> **Common mistake.** "The simulation shows that home stakers lose half of the votes." No: in the worst slot of the
> 1,600 run, 53 % of home stakers held *every* signature, and on average a home staker lacked 4.1 % of them at 8.0 s
> (65 of about 1,600). The pass rule is strict on purpose. An aggregator that lacks 4 % of its committee produces a
> weaker aggregate, and a subnet in which half of the members lack something is not a reliable delivery system.

## 36.4 One slot at a home node

Before the result tables, follow one node through one slot. It is Bob's node in Lisbon, 100/20 Mbit/s, a member of
one PQ-Gasper subnet with about 1,600 signatures per slot. The times are those of the study's model (Figure 36.1).
The arithmetic is ours; the measured values come from the study's 1,600 run and belong to its two home classes,
which bracket Bob's uplink. Carol is a data-centre node on 1 Gbit, one of Bob's mesh peers.

**Before 4 s: quiet connections.** The block of slot N reached most simulated nodes before 3 s. Bob holds TCP
connections to his peers, and about 6 of them are his mesh peers on the post-quantum topic (the study measured an
average mesh degree of 6.1 for 50/15 nodes and 6.5 for 50/25 nodes, just before the burst). Many of these connections
have carried little for several seconds.

**4.0 s: the burst begins.** Within half a second, 302 messages leave their publishers. They carry the 1,600
signatures, about 5.3 per message on average; a full bundle of 16 signatures is 16 × 2,404 = 38,464 bytes, and we use
full bundles for the arithmetic below. Almost all signatures come from 1 Gbit hosts. Carol sends a full bundle to each
of her mesh peers in a fraction of a millisecond per peer (38,464 × 8 / 1 Gbit/s ≈ 0.3 ms). Bob's 100 Mbit/s downlink
takes in a bundle in about 3 ms. Receiving is not his problem.

**Bob's duty: forward.** Gossipsub asks every mesh member to pass each new message on (Chapter 19). When Bob receives
a valid bundle for the first time, he queues it for each mesh peer that has not already sent it to him and has not
sent an `IDONTWANT` for it. How long does that take on a 20 Mbit/s uplink?

```text
one bundle to one peer:     38,464 B × 8 / 20 Mbit/s  ≈ 15 ms
one bundle to 4 peers:      4 × 15 ms                 ≈ 62 ms
the whole subnet, 1 copy:   3,846,400 B × 8 / 20 Mbit/s ≈ 1.54 s
the whole subnet, k copies: k × 1.54 s

  k = 2:  3.1 s     k = 3:  4.6 s     k = 4:  6.2 s     (window: 3.5-4 s)
```

The same arithmetic for the study's classes gives 2.05 s per copy on a 15 Mbit/s uplink and 1.23 s on 25 Mbit/s. How
many copies does a gossipsub node really forward? The study measured that a node *received* each needed message 4.2 to
4.6 times at this load. In a network where every copy is sent by someone, the average node also sends about as many
as it receives. So Bob would need roughly four times 1.54 s, about 6 seconds of uplink, in a window of 4 seconds. (Fast
nodes send more than the average: 36 % of the nodes sent about half of the traffic. Bob's share is then nearer 3.4
copies or 5.3 s, still more than the window.) And
the votes do not arrive evenly over the window: most of them arrive in the first second.

> **Example.** Repeat the arithmetic at 300 signatures per subnet, the highest load at which every class passed:
> 300 × 2,404 B = 0.72 MB, so one copy takes 0.29 s on Bob's uplink and four copies take 1.15 s. That is 29 % of
> the window. At 1,600 signatures the same four copies take about 154 % of it. The study's result tables in Section 36.5
> show the line between these two cases. With the whole 2,408-byte votes of the current draft all these numbers stay
> the same.

**4.0 to 5.0 s: the uplink overflows.** The study records what each node "hands to TCP", the bytes it writes into its
sockets, as a share of its uplink. In the first second after publication a 50/15 node handed TCP 145 % of its uplink
at 1,600 signatures, a 50/25 node 110 %. Above 100 % the socket buffers fill: the data waits in the node.

**The ACKs wait too.** Bob is also receiving. For the data that Carol sends him, Bob's TCP returns acknowledgements
(ACKs), and the ACKs leave through the same full uplink, behind his own forwards. Carol's TCP sees the round-trip time
to Bob grow. In a diagnostic run the smoothed round-trip time from 1 Gbit senders to forwarding 50/15 nodes was 44 ms
above its base value at the median and 441 ms above it at the 99th percentile. When an ACK is late beyond Carol's
retransmission timeout, her TCP declares a loss, resends, and shrinks its congestion window. Paths into forwarding
50/15 nodes saw 12.9 timeouts per 1,000 data packets.

**Carol's queue for Bob expires.** With a small window, Carol's TCP connection to Bob drains slowly, and her gossipsub
send queue for Bob grows. rust-libp2p drops a forward that has waited 1 second in a peer's queue (a publish after 5
seconds). Those copies never reach Bob from Carol. At 1,600 signatures the 1 Gbit nodes dropped 39 % of their
post-quantum sends this way, while using about 5 % of their uplink. The home nodes, whose own uplinks were full,
dropped even more of their own sends: 49 % (50/15) and 52 % (50/25).

**Repair is stuck in the same queue.** Bob can still learn about a missed message from `IHAVE` announcements and ask
for it with `IWANT` (Chapter 19). But in rust-libp2p 0.49 his `IWANT` requests wait in the same send queue as his
forwards. A 50/25 node sent about 1,035 `IWANT` requests per slot; a 1 Gbit node, 99.

**Scoring blames Bob.** Lighthouse and some other clients lower a peer's score when their own sends to it fail. Under
this load Carol's failed sends count against Bob, although the cause is Bob's uplink and Carol's queue. From slot 6 of
the run, 20 to 23 % of the connections to 50/25 nodes had a negative score, and the heartbeat pruned such peers from
the mesh. Bob's mesh thins.

**8.0 s: the deadline.** A 50/25 node held on average 76 % of the signatures at 6 s, 92 % at 7 s and 96 % at 8 s.
Only 53 % of the class held all of them in the worst slot. The last needed signature reached half of the class by
7.6 s and 90 % of it by 11.4 s; 5 % were still incomplete at 20 s. A 50/15 node did worse: 87 % of the signatures at
8 s, and 23 % of the class complete in the worst slot.

**Then the next slot.** Bob's connections fall quiet again. On Linux a connection that has been idle for longer than
one retransmission timeout starts the next burst with a small congestion window. And if Bob's line is a DSL-grade line,
it also loses 0.25 % of his packets in each direction, which TCP repairs slowly.

Figure 36.2 shows the chain.

Figure 36.2 - Why a forwarding home node falls behind (one slot, model times)

```mermaid
flowchart TD
    A(["<b>4.0 s</b><br/>bundles arrive<br/>from fast peers"])
    B["Bob forwards each<br/>new bundle to<br/>~4-6 mesh peers"]
    C(["<b>4-5 s</b><br/>uplink > 100 %:<br/>socket buffers fill"]):::shown
    D1["Bob's ACKs wait<br/>behind his forwards"]
    E1["senders' RTT grows,<br/>TCP timeouts,<br/>small windows"]
    E2["senders' queues<br/>to Bob back up"]
    E3["forwards older than 1 s<br/>are dropped"]
    D2["Bob's IWANTs wait<br/>in the same queue"]
    R2["repair is late"]
    D3["senders' failed sends<br/>lower Bob's score"]
    R3["Bob's mesh thins"]
    F(["<b>8.0 s</b> deadline:<br/>some signatures missing"])
    G(["<b>next</b><br/>idle connections restart<br/>in slow start,<br/>line loss adds repairs"])
    A --> B
    B -- "k copies × 3.84 MB,<br/>~1.5 s per copy<br/>at 20 Mbit/s" --> C
    C --> D1 --> E1 --> E2 --> E3
    E3 -- "fewer copies<br/>reach Bob" --> A
    C --> D2 --> R2
    C --> D3 --> R3
    E3 ~~~ F
    R2 ~~~ F
    R3 ~~~ F
    F ~~~ G
    classDef shown stroke-width:4px
```

The rounded boxes are moments of the slot; the square boxes are effects, and an arrow points from a cause to its
effect. Everything starts at Bob's uplink (thick border). The left branch closes a loop back to the arrival of
bundles: dropped forwards mean fewer copies reach Bob.

The chain has a property that matters for every proposed fix: the overload starts at Bob's uplink, but it shows up as
missing copies *into* Bob. The simulated home nodes used only 41 to 50 % of their downlinks in the window. Section
36.6 takes each link of the chain and shows the evidence for it.

## 36.5 The results, by load and link class

### 36.5.1 The load sweep

The study ran the same network at six loads. Table 36.4 is its main result. Each cell gives the share of the class
that held every signature at 8.0 s in the worst slot, and whether the class passed the rule of Section 36.3.5.

Table 36.4 - One subnet on gossipsub, 2,048 hosts, full realism layer, seed 1 (study's verdict table)

| Signatures per subnet per slot | 200 | 300 | 400 | 600 | 800 | 1,600 |
|---|---|---|---|---|---|---|
| Messages, MB per slot | 90, 0.48 | 115, 0.72 | 137, 0.96 | 172, 1.44 | 203, 1.92 | 302, 3.84 |
| 50/15, 330 hosts | pass 100 % | pass 99.1 % | fail 98.5 % | fail 90.3 % | fail 77.9 % | fail 23.3 % |
| 50/25, 976 hosts | pass 100 % | pass 99.7 % | pass 99.1 % | fail 95.5 % | fail 90.8 % | fail 53.3 % |
| 1 Gbit, 742 hosts | pass 100 % | pass 100 % | pass 100 % | pass 99.9 % | pass 99.6 % | fail 98.9 % (slot 2 only) |
| Signatures missing at 8.0 s, 50/15 / 50/25 / 1 Gbit (%) | 0 / 0 / 0 | 0.012 / 0.004 / 0 | 0.046 / 0.025 / 0 | 0.40 / 0.19 / 0 | 1.3 / 0.58 / 0.002 | 12.8 / 4.1 / 0.020 |
| Upload handed to TCP over 4-8 s, 50/15 / 50/25 (% of uplink) | 34 / 23 | 46 / 31 | 56 / 39 | 72 / 50 | 84 / 59 | 115 / 85 |
| Upload handed to TCP over 4-5 s, 50/15 / 50/25 (% of uplink) | 108 / 75 | 126 / 93 | 135 / 101 | 141 / 107 | 140 / 108 | 145 / 110 |
| Download over 4-8 s, 50/15 / 50/25 (% of downlink) | 13 / 13 | 18 / 18 | 23 / 24 | 30 / 32 | 34 / 39 | 41 / 50 |
| Post-quantum sends that the class dropped after 1 s in a peer queue, 50/15 / 50/25 / 1 Gbit (%) | 7 / 5 / 2 | 14 / 11 / 4 | 22 / 18 / 6 | 33 / 29 / 12 | 39 / 38 / 18 | 49 / 52 / 39 |
| Last needed signature, 90th percentile, 50/15 / 50/25 / 1 Gbit (s) | 5.3 / 5.2 / 4.9 | 5.7 / 5.5 / 5.0 | 6.1 / 5.7 / 5.1 | 7.0 / 6.3 / 5.0 | 8.9 / 7.0 / 5.2 | 15.4 / 11.4 / 5.4 |

The 1,600 column covers slots 2 to 14 only, because the run reached the memory limit. Read the table in four steps.

**1. The boundaries.** In the authors' words, the boundary lies "between 300 and 400 signatures per subnet per slot for
50/15 nodes (0.72-0.96 MB per slot ...), between 400 and 600 for 50/25 nodes (0.96-1.44 MB) and at about 1,600 for 1
Gbit nodes." One PQ-Gasper subnet at about 1,600 is four to five times the home boundary. The post puts it in one
line: "A Gasper subnet is four to five times what home nodes can carry."

**2. The half-uplink line.** "A home class starts to fail once the subnet takes about half of its uplink over 4-8 s:
50/15 nodes pass at 46 % and fail at 56 %, 50/25 nodes pass at 39 % and fail at 50 %." This is an empirical line in
this model, not a law. It says that a gossipsub node on TCP with these queues needs about twice the average rate,
because the load is a burst.

**3. The first second.** Look at the 4-5 s row. Even at 200 signatures a 50/15 node handed TCP 108 % of its uplink in
the first second, and it still passed. Every home node overfills its uplink at the start of every slot. What decides
the result is whether the backlog drains before 8.0 s.

**4. The downlink is not full.** The download row never exceeds 50 %. The class fails with half of its downlink unused.

Where would Bob's node in Lisbon fall? Its uplink of 20 Mbit/s lies between the classes. Our inference from the
table: it would pass at 300, sit near the line at 400, and fail at 600 and above. At 1,600 it would fail by far.
Chapter 28 reached the same verdict for the Lisbon node from averages alone (Table 28.3). The simulation adds that the
verdict holds even when the averages leave room, because of the burst.

### 36.5.2 One change at a time

The authors then changed one thing at a time to see whether any single setting rescues the full load. Their heading
for this part is "No single setting rescues 1,600".

Table 36.5 - Single-change runs (2,048 hosts unless noted; one seed)

| Change | Load | Effect on home nodes, worst slot |
|---|---|---|
| 80 % of hosts on 1 Gbit instead of 36 % | 1,600 | No rescue: 23.2 % (50/15), 52.9 % (50/25). Missing signatures fall by about 40 % (12.8 to 7.3 %; 4.1 to 2.3 %). 1 Gbit nodes pass at 99.8 % |
| No packet loss, churn, NAT or slow CPUs | 400 | 50/15 passes at 99.4 % |
| TCP without slow start after idle | 400 | 50/15 passes at 99.1 %, with 3 of 330 incomplete, the most the rule allows |
| 512 hosts instead of 2,048 | 400 | Same verdict (50/15 fails, 1 of 86 incomplete); missing signatures halve |
| Today's BLS attestations kept as well | 300 | 50/15 fails in slot 2 only (98.8 %, 4 of 330) |
| 800 signatures of 2.4 kB, standing in for 1,600 of about 1.2 kB | 800 | Fails both home classes (77.9 %, 90.8 %) |

Three of these runs answer questions that come up in every discussion.

*"Mainnet has more fast nodes than you assume."* Maybe. With 80 % of the hosts on 1 Gbit, the home nodes did not
improve at all in the worst slot. Fast peers delivered more to them, but each home node still had to forward every
message to its own mesh peers, about 6 of them. Its uplink stayed above capacity, and the first second became worse
(a 50/15 node handed TCP 163 % instead of 145 %). A larger fast share helps the network but not the home node's own
duty.

*"Signatures will be smaller."* Potuz mentions "2KB or 1.2KB signatures". The study could not simulate a 1.2 kB
signature directly, so it ran 800 signatures of 2,404 bytes: 1.92 MB, the same bytes as 1,600 signatures of 1.2 kB.
Both home classes fail. The authors add that the real 1.2 kB option would do slightly worse, because 1,600 small
signatures in bundles of 16 make about 302 messages instead of 203, and "its 99 extra messages per slot add about
0.3 MB of control traffic per node in the 4-8 s window". "The message count changes the margin, not the verdict."
The current signature of 2,264 bytes is far from that option. If bytes decide, as the authors' sentence suggests,
the boundaries of Table 36.4 carry over to the current draft almost unchanged: 0.72 MB, which every class passed,
is 720,000 / 2,408 ≈ 300 whole votes. That is our estimate; no run used 2,264 bytes.

*"Your network is too small."* The study could not go above 2,048 hosts. At 400 signatures, 512 hosts gave the same
verdict as 2,048. A home node's upload "is set by its mesh degree, not by the node count". The smaller network missed
fewer signatures, partly because each host held more validators, so the same 400 signatures travelled in 73 bundles
instead of 137, and partly because there were fewer hops. The authors conclude that a larger network "would likely do
slightly worse", and they mark that as an inference.

> **History.** The study is the last of a series in the same repository. Earlier runs, now marked "superseded", used a
> clean network and Shadow's original TCP. One of them already found that home nodes failed at 2.5 to 3.1 MB per slot
> on a single topic, less than the 3.84 MB of a PQ-Gasper subnet, with no loss, churn or scoring at all. The realism
> layer and the Linux TCP came later. The authors' own reading is that removing the perturbations "cannot fit a
> 50/15 node's 115 % into its uplink": the problem is the volume, and the realism layer only moves the boundary.

## 36.6 The failure mechanisms, one by one

Figure 36.2 is a story. This section gives the evidence for each step. Most of it comes from one diagnostic run that
the authors designed for the purpose: 512 hosts, 8 slots, 1,600 signatures, in which 30 % of all hosts are **leaves**
that receive but never forward (the flag `--freeride-share 0.3`). Forwarding nodes and leaves then sit on the same
links in the same network, and any difference between them is caused by forwarding. The authors call this run "a
diagnostic, not a protocol option".

Table 36.6 - Forwarding nodes and leaves on the same links (512 hosts, 1,600 signatures, slots 2-7)

| | 50/15 forwarding | 50/15 leaf | 50/25 forwarding | 50/25 leaf | 1 Gbit forwarding | 1 Gbit leaf |
|---|---|---|---|---|---|---|
| Nodes holding all at 8.0 s, mean | 24.9 % | 74.0 % | 52.7 % | 79.1 % | 97.9 % | 97.7 % |
| Signatures missing at 8.0 s | 17.3 % | 2.2 % | 6.6 % | 2.0 % | 0.25 % | 0.11 % |
| Upload over 4-8 s | 106 % | 2 % | 88 % | 1 % | 6 % | 0.2 % |
| Download over 4-8 s | 31 % | 46 % | 40 % | 47 % | 2.5 % | 2.0 % |

Table 36.7 - TCP on the paths from 1 Gbit senders, per 1,000 data packets (same run)

| Path | TCP timeouts | Retransmitted packets | Smoothed RTT minus base RTT, p50 / p90 / p99 |
|---|---|---|---|
| 1 Gbit to 50/15 forwarding | 12.9 | 49 | 44 / 179 / 441 ms |
| 1 Gbit to 50/15 leaf | 0.41 | 2.7 | 7 / 11 / 24 ms |
| 1 Gbit to 50/25 forwarding | 6.7 | 25 | 12 / 49 / 143 ms |
| 1 Gbit to 50/25 leaf | 0.41 | 2.6 | 6 / 11 / 26 ms |
| 1 Gbit to 1 Gbit | 0.20 | 0.4 | 1 / 3 / 5 ms |

### 36.6.1 The uplink, not the downlink

The first mechanism is the volume itself: "Every node in a subnet's mesh forwards each signature to its mesh peers. At
1,600, a home node without validators hands TCP 115 % of its uplink over 4-8 s on average, and 171 % at the busiest
node. A home staker hands it 85 %, and 140 %. Downloads average 41 % and 50 % of the link."

The evidence is in Table 36.4: as the load grows, the upload share grows with it and the result falls, while the
download share stays at or below 50 %. Table 36.6 makes the point sharper. A 50/15 leaf, which uploads 2 % of its
link, misses 2.2 % of the signatures; a 50/15 node that forwards, on the same kind of link in the same network, misses
17.3 %. "The same senders reach a forwarding home node with 16-31× the TCP timeouts of a leaf on the same link."

> **Common mistake.** "Home nodes have 50 or 100 Mbit/s of download, and one subnet is 3.84 MB in 4 s, about 7.7
> Mbit/s, so it fits." This counts one copy, and it counts the wrong direction. In gossip, every byte that a node
> receives was uploaded by another node, and a forwarding node uploads several copies of what it receives. The
> simulated home nodes failed with their downlinks half used. There is one exception, found in the follow-up study:
> a 50 Mbit/s downlink also fails when the uplink is fast, because the simulated downlink queue drops packets from
> the burst (Section 36.7).

### 36.6.2 ACKs and control messages behind data

Why should a full uplink make a node *receive* less? Because receiving needs the uplink too. TCP data flowing in
needs ACKs flowing out, and gossip repair needs `IWANT` requests flowing out. In the authors' words: "the forwarding
node's ACKs wait behind its own forwards (measured as the RTT above), and so do its IWANTs and IDONTWANTs, which share
the gossipsub send queue with forwards in rust-libp2p 0.49 (not measured separately)."

Table 36.7 is the measurement for the ACKs. The paths into leaves look almost like paths between data centres: a few
milliseconds of extra delay and 0.41 timeouts per 1,000 packets. The paths into forwarding home nodes have tens to
hundreds of milliseconds of extra delay and 16 to 31 times the timeouts. Nothing else differs between the two groups.

For `IWANT` and `IDONTWANT` the effect is inferred, not measured. An `IDONTWANT` that waits behind data arrives too late
to stop a duplicate. An `IWANT` that waits behind data delays the repair of a missing message. Both make the overload
worse in the same direction.

### 36.6.3 Queued forwards that expire

"After the timeouts the senders' windows collapse, their queues to the node back up, and forwards that waited 1 s are
dropped." rust-libp2p 0.49.5 gives each peer a send queue and drops a queued forward after 1 second and a queued
publish after 5 seconds. Table 36.4 shows the dropped share growing with the load, from 7 % to 49 % of the sends of
50/15 nodes, and from 2 % to 39 % even for 1 Gbit nodes. A dropped forward is not lost for the network; another peer
may deliver the message, or gossip may repair it. But each drop removes one of the paths by which the message could
reach the node in time.

This mechanism belongs to one implementation, and the authors say so in their caveats: "Lighthouse's fork keeps
control messages in a separate queue, and the non-Rust libraries do not expire queued messages." So the study
simulates every client with the queue behaviour of rust-libp2p. Whether the other behaviours would do better is not
obvious. A queue that never expires keeps sending stale copies that the receiver may already have; a queue that
expires drops copies that might have been the first. The study did not test this. It is one of the places where a
real network of mixed clients may differ from the model.

### 36.6.4 Saturated peers

Some forwards are dropped because the *sender* is saturated, not the receiver. A home node's mesh contains other home
nodes, and their uplinks are full too. The authors call this "the smaller part". The evidence is again in Table 36.6:
leaves, whose own uplinks are idle, "still miss 2 % and stay at 74-79 % complete". Home senders reached them with 2.5
to 3.4 timeouts per 1,000 packets, against 0.4 from 1 Gbit senders.

### 36.6.5 Packet loss on the access line

Near the boundary, the loss of the home node's own line decides who misses. "At 300 and 400, DSL hosts, about a fifth
of home hosts, hold 73-92 % of the incomplete home node-slots." In the run without loss, churn, NAT and slow CPUs,
every DSL host was complete. NAT made no difference (50/15 at 400: 99.4 % complete behind NAT, 99.3 % without), and
slow CPUs made little. The run removed all four perturbations at once, so the authors mark "packet loss on the home
node's own access link" as the most likely cause, inferred.

The simulated TCP makes loss expensive. It has selective acknowledgements (SACK) and a 200 ms minimum retransmission
timeout, but "no tail loss probe or RACK, so it repairs losses more slowly than Linux, and these results are
pessimistic for lossy lines". **TLP** (tail loss probe) and **RACK** (recent acknowledgement) are two Linux TCP
mechanisms that detect a lost packet at the end of a burst sooner. A slot's burst ends often, so these are exactly the
losses that matter. Section 36.7 shows how much the loss assumption decides.

### 36.6.6 Slow start after idle

TCP starts each connection carefully: the sender may have only a small amount of unacknowledged data in flight, its
**congestion window**, and doubles it with each round trip while no loss occurs. This is slow start. Linux also
returns an established connection to slow start when it has been idle for longer than one retransmission timeout
(the setting `net.ipv4.tcp_slow_start_after_idle`, on by default). The reason is sound in general: after a pause the
sender no longer knows how busy the path is. For a slot it is costly. "Each slot's burst starts in slow start on idle
connections."

With the setting off, at 400 signatures, the 50/15 class passed "by the rule's last node (3 of 330)", and the missing
signatures fell about three times (0.046 to 0.016 %). "One seed, so this is a margin, not a firm pass." It is a
setting that an operator can change today on Linux, so it is the cheapest lever in the study. It does not come close
to rescuing 1,600.

### 36.6.7 Peer scoring

Gossipsub's peer scoring (Chapter 20) was built to push out peers that misbehave. Under this load it pushes out peers
that are slow. Lighthouse's slow-peer penalty is "-10 per message that rust-libp2p fails to send to a peer, from a full
or timed-out queue". The study's calibration notes describe the effect: "Under PQ load, a node's own congested uplink
drops forwards and blames the peer. Honest peers go negative, and the heartbeat prunes them from the mesh." In the
1,600 run, 22 to 26 % of the connections to 50/15 nodes were negative from slot 6, and 24 to 46 % of 50/15 nodes had
fewer than 6 mesh peers on the topic, never zero.

The authors report this as an effect, not as a primary cause at 1,600. Its direction is mixed. A home node with fewer
mesh peers has fewer paths in, but also fewer peers to forward to. The study's mesh-delivery scoring on the topic
starts only around slot 15, after about 204 seconds in the mesh, and the 1,600 run stopped before that. So the full
scoring behaviour under this load was not observed.

### 36.6.8 What is not the cause

Four suspects were cleared, and they matter because they are common guesses.

- **The mix of peers.** "50/15 node-slots with every signature had 32.5 % 1 Gbit peers in their PQ mesh, and those
  missing some had 36.2 %." Having fast peers did not predict success.
- **The number of nodes.** As above: a home node's upload "is set by its mesh degree, not by the node count".
- **NAT.** No difference.
- **CPU.** At 1,600, home nodes with a three times slower CPU did no worse. The follow-up study charged five times the
  modelled verification time (2 ms per signature) and nodes still passed (Section 36.7). A direct measurement by Anton
  Nashatyrev on an Apple M3 Max gives a median of 32 µs to verify one leanXMSS signature of November 2026 (2,404
  bytes), about one twelfth of the model's 0.4 ms. The current scheme needs fewer hash calls (Chapter 28, Section
  28.3.3). Verification of 1,600 signatures per slot is not the limit.

The authors' conclusion follows from the mechanisms: "Levers that should help therefore cut a home node's upload in
the 4-8 s window: fewer signature bytes per slot, not forwarding, a lower mesh degree for home nodes, or uplink
queueing that does not hold ACKs and control messages behind data. TCP without slow start after idle helps at the
margin." Keep this sentence; Section 36.8 sorts every proposed way out by it.

## 36.7 What one subnet needs from a node

The first study asked whether EIP-7870 home links can carry a subnet. A follow-up, run on 23 and 24 November 2026,
turned the question around: which link *can*? It kept the same network of 2,048 nodes, the same 742 data-centre
nodes and the same 1,600 signatures, and gave all 1,306 home nodes the link under test. It also varied the loss of
the home access lines: the usual values, one fifth of them (0.01, 0.02 and 0.05 %), or none. The pass rule was
slightly different: at most 1 % of the home nodes that are online may miss a signature at 8.0 s, in every slot. The
whole study was repeated on 1,024 nodes.

The headline of the post: "**A node needs about 100 Mbit/s of download and 75 to 100 of upload, on a line that loses
almost no packets.**"

Table 36.8 - Home links on loss-free access lines (2,048 nodes, one subnet of 1,600 signatures, worst slot)

| Home link, down/up (Mbit/s) | Complete (incomplete nodes) | Signatures missed | Last signature, p99 | Upload: 4 s / first second (% of link) | Download: 4 s / first second (% of link) |
|---|---|---|---|---|---|
| 1,000/100 | 99.7 % (4 of 1,302) | 0.007 % | 5.9 s | 34 / 94 | 4 / 9 |
| 1,000/75 | 99.4 % (8 of 1,302) | 0.006 % | 6.2 s | 42 / 106 | 4 / 8 |
| 100/100 | 99.2 % (11 of 1,302) | 0.013 % | 6.7 s | 33 / 71 | 41 / 60 |
| 100/100, seed 2 | 99.4 % (8 of 1,319) | 0.013 % | 6.7 s | 34 / 73 | 42 / 61 |
| 1,000/50 | 96.2 % (50 of 1,302) | 0.040 % | 7.0 s | 55 / 123 | 4 / 6 |
| 50/100 | 77.8 % (289 of 1,303) | 0.28 % | 9.8 s | 30 / 43 | 64 / 63 |

**Upload.** 75 Mbit/s passes behind a fast downlink, 50 fails narrowly. 100/75 was not run, so 100/100 is the
smallest link that passed with both directions limited. Compare with the floor of Section 36.2.4: one copy of the
subnet needs 7.7 Mbit/s over the window, and a passing home node used about 33 Mbit/s, so it uploaded roughly four
copies' worth (other traffic included). In the first second it handed TCP 71 Mbit/s on average and 110 at the 90th
percentile. "The first second sets the link."

**Download.** At 50/100 the home nodes fail at 77.8 %, "because the simulated downlink queue drops packets from the
burst". A packet capture of a 512-node rerun showed packets waiting up to 109 ms in the CoDel queue at the 99th
percentile. The authors warn that this limit comes from the simulator: "A real line whose queue delays a burst instead
of dropping from it may pass with less than 100." A home node at 100/100 downloaded about 21 MB in the 4 seconds and
"receives each message 5.5 times".

**Loss.** This is the surprise of the follow-up. With the usual access-line loss, no tested link passed, not even
1,000/200.

Table 36.9 - Complete node-slots by access line (2,048 nodes; mean over slots 2-19, worst slot in brackets)

| Line | Delay each way | Usual loss, home links 1,000/200 | One fifth of the loss, 1,000/200 | No access loss, 1,000/100 |
|---|---|---|---|---|
| Data-centre, 742 nodes | none added | 99.9 (99.9) | 99.9 (99.6) | 99.98 (99.9) |
| Fiber-grade, 591 nodes | 4 ms | 0.05 %: 98.2 (97.4) | 0.01 %: 99.7 (99.3) | 99.9 (99.7) |
| Cable-grade, 436 nodes | 8 ms | 0.1 %: 79.0 (73.2) | 0.02 %: 98.2 (96.8) | 99.8 (99.5) |
| DSL-grade, 279 nodes | 13 ms | 0.25 %: 49.2 (44.1) | 0.05 %: 86.2 (81.4) | 99.6 (99.3) |

"More upload does not help": on the usual lines, 1,000/100 and 1,000/200 leave 78.8 % and 77.9 % of home nodes complete
in the worst slot, while their uplinks are only 26 % and 13 % busy. Switching the access loss off, with the latency and
jitter kept, takes the same nodes at 1,000/100 from 78.8 % to 99.7 %. "The same loss costs more on a line with more
delay." So the authors set the third requirement at "at most about 0.01 % packet loss per direction".

Read this result with its caveats, which the authors state themselves. The loss values are estimates, not
measurements of real home lines. The model drops each packet independently, and "real lines lose packets in bursts,
which costs TCP less at the same average rate". The simulated TCP lacks TLP and RACK and "repairs a loss at the end of
a burst more slowly than Linux". "The model is probably harsher than real lines." The line types are drawn
independently of speed, so "Read the line types as loss and delay levels, not speeds"; a real 100 Mbit/s uplink is
almost always fiber.

What the loss result shows with more certainty is a mechanism: a burst that must arrive within a few seconds is
sensitive to how fast TCP repairs a loss. Every repair that waits for a timeout of at least 200 ms costs a noticeable
part of a 4-second window.

**CPU and memory.** "Not the limit on 4 cores." At 2 ms per signature, five times the model, 100/100 still passed. The
home nodes with a slow CPU then needed 6 ms per signature, 2.4 s of their 4 workers' time for 1,600 signatures, and
still finished by 6.9 s. By the same arithmetic they would run out of time at about 9 ms per signature, "an
extrapolation, not a run". The simulated networking stack held about 90 MiB at 100/100 after 20 slots, against about
61 MiB with 200 signatures: "tens of MiB for gossip".

**Validators do not matter.** "The load is forwarding, so the requirement holds for any node in the subnet." Nodes with
more than 8 validators stayed within 4 % of the others in the run with 80 % of nodes on 1 Gbit, although they
published most signatures. Data-centre nodes,
36 % of the nodes, sent 49 % of all upload in the 100/100 run, 56 Mbit/s each against 33 for a home node.

**On 1,024 nodes** "every run agrees": the same links pass and fail by similar margins. 100/100 passed with no node to
spare on one seed (6 incomplete of 655, the most the rule allows).

The authors compare the result with EIP-7870: "The subnet asks for twice an attester's download and three to four
times its upload. A local block builder's 100/50 has the download, and its upload is the 50 that fails narrowly." For
the 50/15 full-node recommendation the upload ratio is 5 to 6.7 times. For Bob's 100/20 line in Lisbon it is about
four to five times the upload, and his downlink is enough.

The follow-up names its own risks: real lossy lines may do better than the model; the download limit comes from the
simulator's queue; "100/100 is close to the bar"; and "the result assumes that 36 % of nodes are on 1 Gbit. They send
about half of the traffic. With fewer of them, each home node forwards more. No run tests this." Also out of scope: "A
node that joins several subnets. The load adds up per subnet joined."

> **Try it.** The calculator of Chapter 28 assumes 4 copies uploaded per message and spreads a subnet over a window.
> For one PQ-Gasper subnet it prints
> `one subnet x 4 copies: 14.80 MB/slot, 9.9 Mbit/s avg, 59.2 Mbit/s in 2 s`. Over the study's 4-second window,
> 14.80 MB is 29.6 Mbit/s, close to the 33 Mbit/s that the simulated 100/100 home nodes handed TCP over the 4 s. With
> the measured 5.5 copies:
>
> ```text
> python attestation_bandwidth.py --design pq-gasper --copies 5.5
> ```
>
> prints `one subnet x 5.5 copies: 20.35 MB/slot, 13.6 Mbit/s avg, 81.4 Mbit/s in 2 s`. Over 4 s, 20.35 MB is about
> 41 Mbit/s, far above a 25 Mbit/s attester uplink. The calculator is arithmetic, not a simulation. It agrees
> with the simulation on the average, and it cannot show the first-second peak or the effects of TCP. That is what
> the simulation adds.

## 36.8 The ways out, and what each one costs

The study's author published a list of "possible changes that I think *might* make PQ Gasper work (either on their
own, or combined)", with a warning: "I'm not saying any of these are good (quite the opposite in fact, to me it seems
that doing PQ-DC seems preferable), this is purely intended to understand the trade-offs better." Other avenues came
from the calls and from other simulations. We sort all of them by the mechanism they attack (Section 36.6.8): fewer
bytes per subnet, less forwarding by home nodes, a better transport underneath, more time, or a different way to
deliver votes.

The first post-quantum fork has since taken an avenue that was not on the list in this form. PQ Orbit, scheduled for
Izar, lets only a part of the validators vote, so that all votes of a slot fit on one subnet and no proof is needed.
Section 36.11 puts that slot on the wire. The avenues below remain the options for a later fork in which every validator
votes again.

Table 36.10 - The avenues at a glance (23 December 2026)

| Avenue | What it changes | Evidence | Main price | Status |
|---|---|---|---|---|
| Fewer voters per slot (PQ Orbit: 256) | bytes per subnet; no aggregation | load sweep: ≤ 300 per subnet passes; full-slot simulation (Section 36.11) | most validators do not vote in a given epoch; signatures sit in the block | Scheduled for Izar (EIP-8558, 22 December) |
| More subnets (about 80) | bytes per subnet | load sweep: ≤ 300 per subnet passes | 5× more proofs to make and merge | Proposed (draft post) |
| Validator cap or consolidation (about 150k) | bytes per subnet | same | who can stake | Idea |
| Home nodes as leaves (two-tier) | forwarding by home nodes | diagnostic leaves; 80 % 1 Gbit run; other simulators | thinner, more fragile subnets | Idea; simulated in parts |
| Lower mesh degree on weak nodes | forwarding by home nodes | other simulators (D = 4) | less resilience under attack | Idea; open pending a security review |
| Votes straight to aggregators | the whole subnet | separate small simulation | privacy, connections, registry | Proposed (WB-PQ) |
| Builders or an aggregator role | who must receive all votes | none for votes | dependence on few parties | Idea; role postponed (24 November) |
| Higher bandwidth floor (EIP-7870) | the uplink | follow-up study | excludes some home stakers; loss not fixed | Idea |
| Smaller signatures | bytes per vote | 800-signature proxy for 1.2 kB fails | security margin of the signature, proving time | Idea; the `pq` branch specifies 2,264 bytes (15 December 2026, under audit) |
| Bundling (EIP-8334) | messages per slot | per-message cost measured | little per byte for large votes | Specified for BLS (draft EIP, open pull request); declined for Hegotá on 10 December |
| TCP and queue fixes | transport | slow start after idle: margin at 400 | client and operator work | Idea (lever in simulation) |
| New broadcast (Waggle binding, WOOF, SEACAST) | the protocol | votes: simulations of December (Section 36.8.10); proofs: several simulators and three devnets (Section 36.8.9) | new stack, hard-fork switch-over | proofs: Devnet (WOOF, EIP-8529); votes: Proposed (Pollinate spec, paced pull in the PQ-DC strawman) |
| Inclusion two slots later | aggregate-to-proposer time | not a vote fix | votes reach the chain one slot later | Specified (`pq`, 18 November) |
| Longer slots, slower finality | time | none | user experience; security of Gasper | Idea |

### 36.8.1 Shrink the subnet: more subnets or fewer validators

The most direct way out follows from Table 36.4: put fewer votes into each subnet. Every class passed at 300 per subnet
per slot. The post draws the consequence: "About 300 signatures per subnet per slot. At 25,000 per slot that is about
80 subnets, five times leanVM's 16, so five times as many aggregates to merge. If home nodes keep joining two backbone
subnets as today, the budget per subnet nearly halves. With 16 subnets, it means consolidating to about 150k
validators." The condition about two subnets no longer applies: since 7 December the `pq` branch puts each node into
one.

Our calculator shows what each choice moves. The vote stage shrinks; the proof stage grows.

```text
python attestation_bandwidth.py --design pq-gasper --subnets 64
                                      (also --subnets 16 and 80)
python attestation_bandwidth.py --design pq-gasper --validators 150000
```

Table 36.11 - Subnet count and validator count against the two stages (calculator output; 2,408-byte votes and
proofs of 252 KiB, December 2026)

| Setting | Votes per subnet | MB per subnet per slot | Leaf proofs per slot | Proof bytes produced per slot |
|---|---:|---:|---:|---:|
| 16 subnets, 786,795 validators (`pq` branch) | 1,537 | 3.70 | 64 | 15.75 MiB |
| 64 subnets | 384 | 0.93 | 256 | 63.00 MiB |
| 80 subnets | 307 | 0.74 | 320 | 78.75 MiB |
| 16 subnets, 150,000 validators | 293 | 0.71 | 64 | 15.75 MiB |

The calculator ties committees to subnets and gives each committee 4 aggregators, as the `pq` branch does. So 80
subnets means 80 committees and 80 × 4 = 320 aggregates of 252 KiB each per slot. This is an upper bound: 252 KiB is
the size that leanVM reports for 1,300 signatures, and a smaller committee gives a somewhat smaller proof. (The
calculator also forwards all 4 aggregates of a committee, as the superset rule of the branch allows. The proof bytes
produced do not depend on the forwarding rule.) An agent-written note on PQ-DC in the same repository finds that even
64 distinct leaf proofs per slot, 13 MiB with the proofs of November, are too many for one global topic: "A recursion
tier has to sit between the subnets and the global topic (64 → 4 → 1)". With 80 subnets there would be 80 distinct
leaf proofs. The 16 of the draft were chosen for the opposite reason: proofs are the scarce resource. On the first
post-quantum consensus-layer call (17 November) a participant stated it directly: "the number of proofs scales of the
number of committees and not the subnets". Our arithmetic adds one caution. The row with 64 subnets, 0.93 MB per
subnet, lies just under the 0.96 MB at which 50/15 nodes already failed in Table 36.4. With 80 subnets it is 0.74 MB,
about the 0.72 MB at which every class passed. A node that joined two such subnets would carry 1.48 MB, the load at
which both home classes failed (1.44 MB).

Two December documents give the layout question more weight. An agent-written study in dc-networking
(`research/pq-gasper/multi-subnet-aggregation.md`, 1 December, 800,000 validators) counts how many aggregators an
attacker must flood to halt finality: about 24 with the 16 aligned subnets of the specification, about 35 with 64
"woven" subnets, in which each aggregator's committees cut across the others', and about 43 with 256. And the PQ-DC
strawman of 3 December takes 64 vote subnets by Yann Vonlanthen's decision (Section 36.9). The `pq` branch also has a
devnet-only setting `X_COMMITTEE_COUNTS` that rotates the number of committees every 8 epochs (committees of 128 to
2,048 validators in the specification's example), so that one devnet can compare proving and aggregate traffic across
committee sizes. The devnets of 8 to 12 December rotated from 1 to 16 committees per slot; Section 36.8.9 gives the
results for the proofs.

The other half of the trade is the validator count. A cap of about 150,000 validators would put 293 votes into each
of 16 subnets and keep 64 proofs. The cost is not in the network: a cap decides who can stake. The avenues post lists
it with the cost "Could worsen decentralization". The strawmap of 14 December 2026 has no cap on it, but it lists
"return to 1M attesters" among the longer-term goals (Chapter 28), so its authors expect a smaller number until then.
Consolidation (EIP-7251) reduces the count without a cap, but slowly.

> **Design decision: keep subnets and shrink them, or change the dissemination protocol**
>
> - **The question.** The study shows that gossipsub subnets fail home nodes at about 1,600 votes of 2.4 kB per
>   subnet per slot and pass at about 300. Should a post-quantum fork keep gossipsub subnets and reduce their
>   load, or change how votes travel? Raised by the study (24 November 2026).
> - **The options.** (a) Keep 16 subnets and accept that home nodes cannot relay (combine with Section 36.8.2). (b)
>   About 80 subnets at today's validator count. (c) Keep 16 subnets and reduce the validator count to about 150,000.
>   (d) Keep the count and change the protocol: direct delivery (Section 36.8.3) or a new broadcast (Section 36.8.7).
>   (e) Keep every validator, but let only 8,192 of them vote in an epoch, on one subnet (PQ Orbit).
> - **The choice and the reason.** For Izar, (e): 256 votes a slot, 0.62 MB, below the 300 votes that passed, and no
>   proofs. The reasons lie mostly outside the network: no aggregation has to be ready for the fork (Section 31.6).
>   For a later fork in which every validator votes again, nothing is chosen. The `pq` branch has 16 subnets because
>   proofs scale with committees. The study's author leans to neither (b) nor (c) for PQ-Gasper and prefers PQ-DC ("to
>   me it seems that doing PQ-DC seems preferable").
> - **If we had chosen differently.** (b) passes the vote stage in the simulation's terms but multiplies proving by
>   five: 320 aggregates and about 79 MiB of proofs produced per slot (Table 36.11), and a recursion tier that the
>   design does not have. (c) keeps the proof stage at 64 proofs and passes the vote stage, but it is a change to
>   staking, not to networking, and the network cannot decide it alone. (d) keeps the validator set and the proof
>   count, and pays with a new protocol whose vote runs are few, small or agent-written (Sections 36.8.3, 36.8.7 and
>   36.8.10). Option (a) changes the least in the specification, but it changes who carries the network. Option (e)
>   moves the problem from the subnet to the block, which now carries the signatures (Section 36.11).
> - **Status.** (e): Scheduled for Izar (22 December 2026). 16 subnets: Specified (`pq` branch, in no fork). About 80
>   subnets and a cap of about 150,000: Proposed, as arguments in a draft post. For PQ-DC the strawman proposes 64 vote
>   subnets (Section 36.9).

### 36.8.2 Home nodes as leaves, or a lower mesh degree

The mechanisms point at the home node's own forwarding. The second family of avenues removes it or reduces it.

**Home nodes as leaves.** A home node publishes its own votes but does not join the subnet mesh; fast nodes carry the
subnets and aggregate. The avenues post words it as "Solo stakers only subscribe to subnets for aggregator duty. Drop
the default two-subnet subscription." The evidence comes from three places. In the diagnostic run, leaves on home
links missed 2.0 to 2.2 % of the signatures, against 6.6 to 17.3 % for forwarding home nodes on the same links (Table
36.6). In the run with 80 % of hosts on 1 Gbit, "the 1 Gbit nodes passed 1,600 (99.8 % in the worst slot)". And
Anton Nashatyrev's simulation in jvm-libp2p (Section 36.10) took exactly this choice: its home tier at 50/25 "does
not subscribe to any attestation subnet. It only publishes its own votes and receives the aggregates", and every node
had all 16 aggregates by 11.05 s. The study's author adds the open question: "How many fast nodes mainnet has, and how
many subnets each could carry, is untested."

**A lower mesh degree.** Instead of leaving the mesh, a home node keeps fewer mesh peers, so it forwards fewer copies.
At a dc-networking call on 22 September 2026, according to the machine-made summary, the "Mesh size parameter was
proposed for reduction to 4 for weak nodes", and the group "left the proposal open pending further security review".
The study lists "a lower mesh degree for home nodes" among the levers that should help, but did not run it. Two other
simulators ran D = 4 for all nodes. Nashatyrev found "D = 4 halves the vote traffic at no latency cost in an honest
network, and holds up to 70% withholding attackers. From 80% attackers it degrades earlier than D = 8": copies of each
vote fell from 8.7 to 4.4, and with 80 % of nodes withholding, 96.9 % of votes were delivered at D = 4 against 98.7 %
at D = 8. Kamil Salakhiev reported on the P2P call of 18 November that duplicates fell "from 4 to 2.5" with D = 4,
and that with D = 3 "Some peers, they actually stopped receiving the messages".

Both avenues have the same price: the subnet is carried by fewer nodes, or by the same nodes with fewer links. Chapter
21 explained why a thin subnet is easier to eclipse, and Chapter 28 said the same for PQ-Gasper. Kamil reported a
concern raised in the post-quantum networking group, that a smaller mesh makes a split of the network on the head of
the chain easier; he himself did not think it "too much valid concern, especially with Waggle". Mikel Cortes of
ProbeLab answered his duplicate-reduction results with a general warning: "reducing the duplicates to almost zero ...
it's gonna backfire if you go away from the happy path". And the avenues post names the security cost of leaves:
"changes in security assumptions, given solo stakers won't be in the backbone anymore."

> **Design decision: everybody forwards, or home nodes as leaves**
>
> - **The question.** Must every node in a subnet relay all of its votes, as gossipsub assumes, or may weak nodes
>   publish and receive without relaying? Proposed for weak nodes in September 2026; sharpened by the study.
> - **The options.** (a) Everybody forwards with today's mesh degree (5 in Lighthouse, 8 elsewhere). (b) A lower
>   degree on weak nodes, for example D = 4. (c) Home nodes as leaves: no subnet membership except for aggregator
>   duty; fast nodes form the subnets. (d) Leaves that still receive the subnet from a few fast peers, without
>   forwarding.
> - **The choice and the reason.** Today's beacon chain chose (a): every node joins two subnets, so the subnet
>   backbone is wide and hard to capture (Chapter 21). The study shows that (a) fails home nodes at the PQ-Gasper load.
>   Izar keeps (a) and shrinks the load: every node joins the one subnet and forwards its 256 votes. Nothing is decided
>   for a later fork in which every validator votes.
> - **If we had chosen differently.** (b) roughly halves copies in two independent simulators, with no latency cost in
>   an honest network; it is weaker when most peers withhold, and D = 3 already disconnected some peers in one of them.
>   Whether D = 4 alone brings a 50/15 node from 115 % of its uplink to the half-uplink line is untested. Under (c)
>   the fast nodes delivered in Nashatyrev's simulation and passed in the study's run with 80 % of hosts on 1 Gbit,
>   but in the diagnostic run with 30 % leaves they stayed just under the bar (97.9 % complete on average). Each
>   subnet is then carried by the fast nodes alone, whose number on mainnet is unknown, and a home staker selected
>   as aggregator must still receive its whole committee. (d) is the diagnostic leaf of Table 36.6: it still missed
>   about 2 % of signatures, mostly because its home peers, whose uplinks were full, dropped forwards too. The honest
>   case for (a) is security: a backbone of thousands of independent home nodes is the reason today's subnets are
>   hard to eclipse.
> - **Status.** (a): Mainnet since 2020 (with BLS); Scheduled for Izar with one subnet. (b): Idea, open pending a
>   security review. (c), (d): Ideas, simulated in parts.

### 36.8.3 Votes straight to aggregators

If only the aggregators need all of a committee's votes, why broadcast them to everybody? The avenues post asks this in
its most direct form: "**Drop vote privacy: send attestations directly to ~128 aggregators.** A validator sends its
vote point-to-point to its committee's aggregators (up to 128), with no gossip in between." Its cost: "aggregators
learn which IP runs which validator, not permissionless, changes security assumptions."

The study's folder in the repository contains a more detailed design, **WB-PQ**, named after the Wonderboom paper
(arXiv:2602.06655) which it follows. The folder's README, marked "provenance: agent", calls it "the original
proposal". The design note itself names no reviewer, so read it as working material, not as a reviewed result. Its
main rules:

- Any node may subscribe to a topic by publishing a signed `Subscription{node_id, quic_addr, topic_bitfield, epoch,
  validator_index, sig}` once per epoch. A subscription "must be backed by a validator key", so Sybil subscribers cost
  stake.
- "The voter picks **K = 16 recipients** among the topic's subscribers by rendezvous hashing (highest
  `H(validator_index, slot, subscriber_id)`)". **Rendezvous hashing** chooses, for each key, the candidates with the
  highest hash of key and candidate, so every party computes the same set without coordination.
- The voter pre-opens QUIC connections to its recipients, because duties are known an epoch ahead, and sends its vote
  to all K in one hop.
- A vote is censored only if all K recipients are adversarial. With a third of subscribers adversarial, the design note
  computes 2.3 × 10⁻⁸ for K = 16 and 1.5 × 10⁻⁴ for K = 8.
- Aggregates then move up a tree by announce-then-pull: a parent pulls "the **largest** aggregate and **one random**
  one per child", Wonderboom's rule against censorship.

Its Shadow simulation modelled what one mainnet node sees: 312 hosts in 2 subnets of 391 votes each, votes of 3,272
bytes (an older and larger signature), EIP-7870 links, rust-libp2p 0.56, 5 slots and 3 seeds. Table 36.12 gives the
result next to gossipsub on the same hosts.

Table 36.12 - Gossip versus direct delivery in the WB-PQ simulation (312 hosts, 2 × 391 votes of 3,272 B)

| | gossipsub | WB-PQ direct |
|---|---|---|
| Bytes received per needed vote byte | 4.2 (5.9 with one subnet; 6.7 when links keep up) | 1.02 |
| Vote latency, p99 | 2.3-2.6 s | 0.42 s |
| Votes missing at the deadline | 0.10-0.20 % | 0 ("480 of 480 recipient·slots complete") |
| Same, at the 8-slot cadence of decoupled consensus (1,560 votes per subnet) | 16 % | 0 |

The comparison is striking, and its scale must be read correctly. These are 391 votes per subnet, about a quarter of a
PQ-Gasper subnet, on a 312-host network. The design note also simulated a Gasper-like case: all 32,768 votes sent to
all 128 aggregators. It worked "with under 1 s of margin, if the aggregators have fast downlinks": each aggregator
downloaded 102 MiB in the window, 214 Mbit/s. On 50 Mbit/s attester links the aggregators held "under 3 %" of the
votes. And the voters' uplink became the limit: 409 KiB per validator per slot, so "A 25 Mbit/s home node manages ~512
validators".

What direct delivery removes is exactly the mechanism of Section 36.6: a home voter uploads its own vote K times and
forwards nothing. Its prices are elsewhere. The design note itself lists them: "Proving is the bottleneck" (16
redundant provers per topic, about 250 eight-core aggregator machines, 2.5 % of nodes); "Connections are the
engineering risk" (a leaf aggregator hears from thousands of distinct nodes per epoch); and privacy: "direct sends
reveal which node hosts which validator to K aggregators per vote, no worse than today's subnet fingerprinting
(accepted for phase 1 in requirements.md), but more targeted." The working group's requirements, settled on 20 July
2026 for the BLS design, chose "the standard gossip vertical" with "No bespoke path (point-to-point-primary stays a
future idea ...)".

> **Design decision: broadcast, or direct delivery to aggregators**
>
> - **The question.** Should a vote reach its aggregators through a broadcast that every subnet member relays, or
>   directly, point to point? Asked by the WB-PQ design (autumn 2026) and the avenues post (November 2026).
> - **The options.** (a) Gossipsub subnets, as today. (b) Direct sends to all of a committee's aggregators (avenues
>   post: "~128"). (c) WB-PQ: direct sends to K = 16 stake-backed subscribers chosen by rendezvous hashing, plus a tree
>   of aggregators. (d) A hybrid with gossip as a fallback (the group's open question "point-to-point primary").
> - **The choice and the reason.** Today's beacon chain chose (a) in 2020: votes reach aggregators who are secret
>   until they publish, the voter's network address is hidden in a crowd of relays, and anyone can join. The
>   dc-networking requirements kept (a) for the BLS design. Izar keeps (a) too, and has no aggregators: each proposer
>   collects the votes itself. Nothing is decided for a fork that aggregates.
> - **If we had chosen differently.** (b) and (c) cut the bytes a node receives per needed vote byte from about 4-6 to
>   1.02 in simulation and remove relaying from home nodes. They reveal which node runs which validator to the chosen
>   recipients. In PQ-Gasper the aggregators are public anyway, 1 to 2 epochs ahead, so (b) makes them a fixed
>   target with every vote of their committee aimed at them. An agent-written note in the repository computes that
>   flooding "at most 4" known machines silences a committee, and about 21 machines at any moment halt finality if the
>   attacker holds a full map from validator to IP address; it proposes "4 public primaries plus a permissionless
>   fallback". (c) spreads the votes over 16 recipients but needs a registry, stake per subscription, many
>   connections and much redundant proving. The honest case for (b) and (c) is that today's subnets already leak
>   which node hosts which validator to an observer who watches subscriptions (Chapter 24), so the privacy loss is
>   one of degree.
> - **Status.** (a): Mainnet (BLS, since 2020), Scheduled for Izar. (c): Proposed, with a design and a small simulation
>   in the repository. (b): Idea, one item of a draft post.

### 36.8.4 Who aggregates: builders, an aggregator role, fewer aggregators

The vote stage is only half of the pipeline. Several avenues change who must receive all votes, and therefore which
machines must carry a subnet.

**Fewer aggregators** are already specified. The `pq` branch selects exactly 4 per committee (commit `e26cc6f`,
17 November), "exactly four aggregators rather than a random number that is sometimes zero", and staggers them (Table
36.2). With 16 committees, 64 aggregators per slot must hold whole committees. Their exposure is the price discussed
in Section 36.8.3 and in Chapter 28.

**An aggregator role.** On the post-quantum consensus-layer call of 24 November Kevaundray Wedderburn, who led it,
asked: "are we okay with defining an aggregator role, and, potentially adding it to 7870?" Potuz answered that a role
could be sampled by balance from a registered set, but "if we start making these changes, affecting issuance, and
changing rewards and penalties and so forth, I feel like we are already in territory that we should be moving into DC
if this is required." Wedderburn closed the item: "I don't think we're gonna make a decision on this today". In his
summary at the end of the call he said: "We're gonna postpone the separate aggregator role" (transcript, about 1 h 3
min into the call). EIP-8292, a draft, already specifies an opt-in aggregator role, and asks a node with enough stake
to act as a "super-aggregator" across all subnets.

**Builders.** A post in the repository, "Emergency PQ Consensus Could Rely on Builders", explores the most radical
version, with a disclaimer: "This write-up does not mean that I believe this is the right path forward." Its idea:
"We keep a very simple regular path for attestation aggregation, and accept that it may not get a slot's votes to
EIP-7870 nodes before the next block." EIP-7870 nodes join no attestation subnet. To protect fork choice, "The
proposers of the last k slots, say k = 8, may each publish one aggregate per slot, in a new lightweight global topic,
specifically for EIP-7870 nodes", and a proposer on a home node may let its builder do the proving. Spam is bounded
"at k aggregates per slot: 2.4 MiB for k = 8". The claimed guarantee: "An honest block is never reorged if one proposer
among the last k is honest and can aggregate." The post's evidence is economic: 93.1 % of blocks came through
MEV-Boost in the week to 18 November 2026, and including one slot's votes pays the proposer 0.051 ETH, while "95 % of
winning bids are below that". The avenues post states the cost: "vote inclusion and liveness depend on a few builders
(vote censorship, incentives, ...)." The design has no counterpart in the specification.

> **Design decision: who aggregates**
>
> - **The question.** Which machines must receive all votes of a committee in time and turn them into a proof? With
>   BLS this was cheap and could be done by any validator. With 2.4 kB votes and proofs it decides which machines must
>   carry a whole subnet. Debated on the post-quantum consensus-layer calls of November 2026.
> - **The options.** (a) Exactly 4 validators per committee, sampled by balance and published in advance (`pq`
>   branch). (b) A registered aggregator role, sampled from volunteers (discussed 24 November; related to EIP-8292).
>   (c) Builders and recent proposers, with a restricted global topic (builders post). (d) Anyone, permissionless,
>   with direct delivery (Section 36.8.3).
> - **The choice and the reason.** The branch chose (a) on 17 November 2026, because secret self-selection with a
>   signature no longer works (Chapter 31) and proofs are expensive. (b) was postponed on 24 November; Potuz argued
>   that such a change already points to decoupled consensus.
> - **If we had chosen differently.** (b) lets only capable machines aggregate, which matches the study's finding
>   that 1 Gbit nodes carry a subnet; the price is a new role with rewards, penalties and Sybil questions, and a
>   smaller set to attack. (c) uses machines that already exist and have reasons to protect their blocks, and it
>   frees home nodes from subnets altogether; the price is that vote inclusion and fork-choice safety depend on a few
>   commercial parties. Under (a) a home staker can be drawn and must then receive a whole committee in 1.8 to 3.6
>   seconds, which the study's home classes could not do at 1,600 votes.
> - **Status.** Open for the fork that brings aggregation. Izar does not need an answer, because nobody aggregates in
>   it. (a): Specified (`pq` branch). (b): Idea for PQ-Gasper, postponed on 24 November 2026; EIP-8292, a
>   related role, is a draft EIP. (c): Idea, explored in a draft post. (d): Proposed (WB-PQ).

### 36.8.5 Raise the floor

If home links are too slow, ask for faster links. The avenues post: "Raise the attester bandwidth floor, and make the
recommendation grow with the number of validators a node runs, so large operators are budgeted for load in proportion
to their stake." Kamil Salakhiev argued on the P2P call of 18 November that EIP-7870 should be revisited: "it was
presented 21 months ago", the period in which Nielsen's law expects bandwidth to double, and "if someone has 32 ETH
... Can we really assume that it cannot afford to have reliable connection?" He also mentioned operator surveys that
reported higher bandwidth than EIP-7870; the transcript gives no numbers.

The follow-up study of Section 36.7 is the quantitative input: about 100 Mbit/s down and 75 to 100 up, "on a line that
loses almost no packets". It also shows the limit of this avenue. In the model, loss on the access line failed nodes at
every speed tested; a bandwidth recommendation does not change a line's loss.

> **Design decision: a higher bandwidth floor**
>
> - **The question.** Should the recommendation for an attester's line (EIP-7870, 50/25 Mbit/s) rise so that home
>   stakers can carry a post-quantum subnet? Discussed in November 2026.
> - **The options.** (a) Keep EIP-7870 and design the protocol for it. (b) Raise the floor, for example to about 100/100
>   for a node in one subnet. (c) Scale the floor with the number of validators a node runs.
> - **The choice and the reason.** EIP-7870 is a recommendation, not a protocol rule, and no change was made. The
>   study's author sorts a higher floor among the changes that would be kept for PQ-DC (in personal, unreviewed slides
>   of 17 November).
> - **If we had chosen differently.** (b) would let a home node relay one subnet in the model, but only on a line that
>   loses almost no packets, and with two seeds passing by a few nodes. It excludes every staker whose line is slower,
>   and the sources give no count of how many that would be. Every further subnet needs about as much again. In the
>   model a line with 0.05 % loss fails at 1,000/200 too, so a higher number on paper does not guarantee delivery. (c)
>   answers a different problem: the study found that "Validators don't change it", because the load is forwarding,
>   not publishing. A per-validator floor fits direct delivery (Section 36.8.3), where a node's upload grows with its
>   validators, better than gossip.
> - **Status.** Idea. EIP-7870 is a Living informational EIP, unchanged on this point on 23 December 2026.

### 36.8.6 Fewer bytes, fewer messages, a better transport

**Smaller signatures.** A 1.2 kB signature would halve the bytes. The 800-signature proxy of Section
36.5.2 already failed both home classes, and the real option would send more messages. The draft uses 2,264 bytes,
because its hash values have 160 bits for a higher security level (Chapter 26, Section 26.8.4). A smaller signature is
possible in principle, but it costs security or proving time. It would help, and it would not rescue the 1,600-vote
subnet on its own.

The size was also argued over in terms of network packets. A **maximum transmission unit (MTU)** is the largest packet a
path carries without splitting it, 1,500 bytes on most of the Internet. On the post-quantum consensus-layer breakout
#7 of 4 December 2026 the question was whether a signature small enough for a vote to fit in one packet is worth its
cost in proving time. Barnabé Monnot set out the options in the chat as "1) single layer 1a) sub-MTU => 25% faster
aggregation 1b) sup-MTU => 50% faster agg 2) double layer", and Tom Wambsgans answered "correct". (The double layer was
the scheme of November.) Kamil Salakhiev wrote: "IMO, lets go above 1 MTU". owen wrote: "If we can't guarantee it will
be 1 MTU then it's not worth giving up the massive cpu gain". The call took the larger single tree, which is faster to
aggregate. Two notes gave the networking side:

- Csaba Kiraly, "The MTU budget for post-quantum votes" (7 December 2026), computes the largest signature with which
  each vote still fits in one or in two packets. In his model one packet needs a signature of at most 1,071 B for the
  PQ-Gasper attestation on the tightest 1,500-byte path (1,102 B on QUIC alone). Two packets allow 2,499 B there, so
  the current vote takes two packets, with 235 B to spare. On paths with 1,280-byte packets the limit for two is
  2,079 B, and over Tor 2,063 B. There the current vote takes three packets. The EIP-8453 head vote carries a VRF proof
  of 1,320 bytes and takes three packets even on a 1,500-byte path (our arithmetic with his limits). On a busy stream,
  where messages follow each other, he finds no step at the MTU.
- Kamil Salakhiev, "Crossing the MTU Is Not the Goal" (before 4 December), simulated 1,024 nodes with QUIC in Shadow:
  messages of 1,500 B against 1,400 B gave a 95th percentile of 1,731 against 1,698 ms, "no cliff at the MTU".

Neither note changes this chapter's diagnosis. The study's failures came from volume per uplink, not from packet
counts.

**Bundling.** **EIP-8334**, "Bundled Attestation Propagation", is a draft EIP in an open pull request (ethereum/EIPs
#11905). It carries several attestations with the same vote data of one committee in one message, so the vote data
travels once. Chapter 34 (Section 34.5.2, Table 34.8) explains it and computes the sizes: with BLS votes a full
bundle of 50 is 5,344 bytes instead of 12,000, a saving of 55 %. With 2,264-byte signatures the same bundle is 113,744
bytes instead of 120,400, a saving of 5.5 % (our arithmetic).
Kamil Salakhiev: "with large signatures, this doesn't really save much." What bundling still saves is per-message
cost. The study measured that "The traffic a node receives in 4-8 s besides PQ messages rises by 2.8-3.7 kB per extra
message per slot". The study already bundles each publisher's own votes, so its result includes part of this saving.

A benchmark on a BLS devnet of the working group (October 2026) points to a price: partial attestations in the style
of EIP-8334 cut the received gossip traffic by 42.8 %, "while the mean of node-level FFG validation-delay p99s rises
from 146.7 ms to 1,177.7 ms". The authors call it "not an isolated causal estimate or a repeated experiment".

**TCP and queues.** Two transport fixes come straight from the mechanisms. Turning off slow start after idle helped at
the margin (Section 36.6.6). And "uplink queueing that does not hold ACKs and control messages behind data" was named
but not run. Lighthouse's fork of rust-libp2p already keeps control messages in a separate queue. Neither fix touches
the volume, so neither rescues 1,600. The study used TCP only; QUIC, whose streams and congestion control differ, was
not simulated.

### 36.8.7 A new broadcast: the Waggle vote binding and SEACAST

The fourth avenue of the post is the largest change: "**Fully new vote broadcast + new payload broadcast, e.g. on
waggle** (first-class partial messages, EC broadcast, per-topic priority, etc.). *Cost:* a new p2p stack and a
hard-fork switch-over, **not clear if enough on its own.**"

Recap, with pointers. Waggle is an experimental protocol for objects made of pieces, which leaves the dissemination
policy to the application (Chapter 34, Section 34.2). The current text of EIP-8334 is such a policy for votes, written
for BLS (Section 34.5). The one parameter that matters here: a node pushes each new vote to
`ATTESTATION_PUSH_FACTOR` = 8 random peers, then advertises what it holds and lets peers request the rest. SEACAST
(Chapter 35) is a more complete design for large objects: push a little, then let peers ask for the rest, with a send
window sized to the node's uplink. Its author does not claim it for votes (Section 35.14).

What does the vote study say about these as ways out? Three things.

*First, the evidence is young.* The dc-networking study simulated no Waggle or SEACAST votes. The first vote runs of
announce and request are from December 2026 (Section 36.8.10). For the aggregate proofs there is more. In Kamil
Salakhiev's simulator leansim, pieces of the proof on Waggle (WOOF) sent 1.76 to 1.86 times the bytes of one copy of
every proof, and the whole proof on gossipsub 6.3 to 6.8 times (Section 36.8.9). Proofs are few and large, and votes are
many and small, so these factors do not carry over to votes.

*Second, a protocol helps only if it changes a mechanism.* The study's list is short: per-hop forwarding volume on the
home uplink, and control messages and ACKs waiting behind data. The EIP-8334 binding as written pushes each new vote
to 8 peers, the same fan-out as a gossipsub mesh of degree 8. It avoids sending a vote to a peer twice, and its pulls
can replace blind duplicates, but its default does not make a home node upload less. Waggle's real offer is control:
the push factor is a configurable recommendation, so a weak node could push to fewer peers and let others pull (the
idea of Section 36.8.2 inside a new protocol), and its one stream per topic, with QUIC stream priorities, could keep
control traffic out of the data queue. Those are policies on top of the framework; Chapter 34 makes the same point as
"framework versus policy" (Section 34.7).

*Third, there is a floor that no broadcast removes.* Section 36.2.4 computed it: one copy of one subnet is 7.7 Mbit/s
over the window, 51 % of a 15 Mbit/s uplink, both for the study's load and for whole votes of the current draft. If
every node uploads as much as it receives, even a broadcast with no
duplicates at all puts the 50/15 class at the half-uplink line where gossipsub began to fail, before blocks, proofs
and other traffic. A new protocol can go
below that line only by making home nodes upload *less* than they receive, so that fast nodes carry the difference.
The study's follow-up shows that this already happens partly in gossipsub (data-centre nodes, 36 % of the nodes, sent
49 % of the upload). SEACAST has a mechanism of exactly this kind: a node with a fast uplink pushes each chunk to
more peers than a slow one (6 instead of 2 from 500 Mbit/s up, Section 35.7.4). Its send window sized to the uplink
is a different tool: it keeps a slow uplink's queue short, and does not move upload to other nodes (Section 35.7.3).
Whether SEACAST carries 2.4 kB pieces from thousands of sources as well as the megabyte objects it was designed for
is not shown. Its author
called vote aggregation "a different regime of networking techniques" (P2P call, 21 October 2026; Section 35.14).

This is why the post says "not clear if enough on its own". In the author's personal, unreviewed slides of 17
November, the new broadcast is sorted among the changes to "Keep for PQ-DC": decoupled consensus would need it too.

### 36.8.8 Buy time: later inclusion, longer slots, slower finality

**Include votes two slots later.** The avenues post proposed: "Proposers of slot N include attestations from slot N-2,
instead of N-1 ... The critical path is now getting attestations to all nodes by t = 3s of the following slot for fork
choice ... *Cost:* manageable cost in spec changes", and the author adds that it is not enough alone. The `pq` branch
adopted it on 18 November (`MIN_ATTESTATION_INCLUSION_DELAY_PQ = 2`). It gives aggregates and the final merge until
the start of slot N+2 (Table 36.2). It does not give the votes more time: the aggregators' cutoffs are still 4.8 to
6.6 seconds into slot N, and fork choice still wants the votes before block N+1. The study's window is untouched.

**Longer slots or slower finality.** "Longer slots: Go from 12 seconds to say 24 seconds", and "Fewer voters per slot
aka slower FFG cadence", with costs "Worse UX, costly on many levels" and "Worse UX, also seems dangerous given
insecurity of Gasper". Neither was simulated for PQ-Gasper. Both are exactly the changes that Potuz named as his
reason to move to decoupled consensus instead, and the author's slides sort both among the shortcuts to "Revert for
PQ-DC". For PQ-DC itself, a slower cadence was simulated on 4 December 2026: the strawman of Section 36.9, written by
agents, runs rounds of 32 slots with inclusion three slots later (k = 3) in Shadow.

### 36.8.9 The proofs on the wire: the leansim comparison

The vote study stops at 8.0 s and leaves out the second half of the pipeline (Section 36.10.1). After the votes, each
aggregator broadcasts its proof. In the `pq` branch each of the 16 committees has 4 aggregators, so up to 64 proofs of
about 200 to 300 kB travel per slot, broadcast at 7.2 to 9.0 s (Table 36.2). Izar has no such stage; this section
matters for the fork that brings aggregation. The new broadcast designs of Chapters 33 to 35 were built for large
objects like these. One public harness has run several designs side by side on the same simulated network: leansim.
This section tells what it ran, what it found and what it does not show. It reads the report the way Section 36.10
reads the vote study: the model first, then the results, then the limits. The end of the section compares it with the
first devnets.

**Who ran it, and on what.** leansim is Kamil Salakhiev's simulator, in the repository `kamilsa/leansim`. It is
written in Rust, uses QUIC, and runs under Shadow 3.3.0, the simulator of the vote study. Kamil is the champion of
EIP-8411 and the author of the WOOF draft (Chapter 34, Section 34.6), so the harness belongs to the author of one of
the candidates. The report, "Propagating committee proofs: three strategies", has been on GitHub Pages since 24
November 2026 and changes often. We read it at commit `8c91059d` of 2 December; it says "updated 1 December 2026".
Table 36.13 gives the network and the workload.

Table 36.13 - The leansim network and workload (report of 1 December 2026)

| Item | Value |
|---|---|
| Hosts | 3,713: 671 supernodes (18.1 %) and 3,042 regular hosts (81.9 %) |
| Links (up / down) | supernodes 1,000 / 1,000 Mbit/s; regular hosts 50 / 100 Mbit/s |
| Supernode | a host with at least 10 validators; supernodes hold 96.4 to 96.6 % of the validators |
| Validators | 32,768, in 16 committees of 2,048 |
| Latency | by pair of 16 countries; "no jitter, no loss" |
| Connections | about 33 per host by the report's count; Kamil on the call of 2 December: "I did 50 connections" |
| Proof | 200,000 bytes, synthetic |
| Producers | 1, 2 or 4 per committee, so 16, 32 or 64 proofs, all released at the same instant |
| Runs | two seeds (42 and 43); two rounds a slot apart; the results are those of the second round |

The report uses three measures:

- **Ready**: "time from the release until a host holds at least one complete proof for every one of the 16 committees,
  which is what a proposer would need before it can combine them". It gives the median host, the 95th-percentile host
  and the last of the 3,713 hosts.
- **MB sent per host**: the bytes written to QUIC streams, averaged over all hosts. They include duplicates,
  signatures, framing and control messages. The count "leaves out UDP/IP and QUIC packet overhead and retransmissions,
  so it is not wire bytes".
- **× one copy**: those bytes divided by one transfer of every proof to every other host, which is 3.20, 6.40 and
  12.80 MB per host for 16, 32 and 64 proofs. "A strategy that delivers every proof cannot go below 1." This is the
  floor of Section 36.8.7, applied to proofs.

**The designs and their constants.** Five designs ran at some point. The current report keeps three.

- *Announce and pull.* A host that holds a complete proof announces it to all its peers. A peer requests the whole
  proof from the first announcer, keeps one request open per proof, and asks the next announcer if a request fails
  (timeout 10 s). Each announcement and each request is a request-response exchange on a new stream, and libp2p's
  protocol negotiation waits one round trip each time. A host announces only after the whole proof has arrived, "so
  each hop adds a full 200 kB transfer".
- *Whole proof on gossipsub.* One message per proof on a global topic, with IDONTWANT for messages above 1,000 bytes.
  The mesh setting is 4/8/12 (low, target, high); with four proofs per committee it also ran at 3/4/6.
- *WOOF: pieces on Waggle.* The producer cuts the proof into 64 pieces of 3,125 bytes, builds a Merkle tree over them
  and signs only the root, with one 2,400-byte signature. Every piece carries its 192-byte Merkle path, and the
  signature rides along only while the peer may lack it. There is no erasure coding, so a host needs all 64 pieces. A
  host pushes each piece to at most two peers, those with the shortest send queues. "A relay pushes only during the
  250 ms after its first verified piece; the producer always pushes." Hosts advertise what they hold every 50 ms.
  From 100 ms after a host first hears of a proof, it requests missing pieces, rarest first, with one open request per
  peer per proof, and asks another peer after 550 ms. "The policy sits in the application; the vendored Waggle
  library is unchanged." The report prints the constants:

  ```text
  # src/node/subnet_proof_waggle.rs (WOOF)
  FANOUT = 2; PUSH_WINDOW = 250 ms; ANNOUNCE_INTERVAL = 50 ms;
  REQUEST_DELAY = 100 ms; request timeout = 550 ms
  ```

  They match the values of the WOOF draft, which are those "proposed for execution payloads over Waggle" (Chapter 34,
  Section 34.4): a request timeout of 500 ms plus 16 µs per byte gives 550 ms for a 3,125-byte piece (our arithmetic).
- *SEACAST on Waggle* (removed on 1 December). "SEACAST v0.12.0 in its tier 4 setting, carried on its Waggle
  binding" (Chapter 35): 64 data chunks of 3,125 bytes plus 64 Reed-Solomon parity chunks, any 64 of which rebuild the
  proof, each with a 224-byte path. A push relation of 6 to 12 peers (target 8); each chunk pushed to at most 2 of
  them (6 on a 1 Gbit/s host); one announcer asked at a time, the next after 200 ms, a silent peer parked after
  400 ms; a byte window of about one round trip of the uplink; heartbeat 700 ms. The report names its simplifications:
  "the per-peer queue never refuses, card 16's guard, scoring and group expiry are left out".
- *Pieces on gossipsub* (removed from the report on 2 December). The 64 pieces as 64 messages on one global topic,
  each with the signature, "because a publisher cannot know which receivers already hold it"; 5,717 bytes per
  message. This was the chunked gossipsub path of the EIP-8411 draft.

**The results.** Table 36.14 gives every row. The rows of the two removed designs come from the version of the
report of 30 November (commit `1b172434`); its rows for the other three designs are identical to the current ones, so
all rows come from the same hosts, links and producers.

Table 36.14 - Proof propagation in leansim, second round (seed 42 / seed 43)

| Proofs per committee | Design | Median ready (s) | 95th pct ready (s) | Last host (s) | MB sent per host | × one copy |
|---|---|---|---|---|---|---|
| 1 (16 proofs) | announce and pull | 2.16 / 2.00 | 3.05 / 2.83 | 3.96 / 3.67 | 3.3 / 3.3 | 1.02 / 1.02 |
| 1 | whole proof, gossipsub 4/8/12 | 1.07 / 1.18 | 1.80 / 1.84 | 3.73 / 2.91 | 20.3 / 20.2 | 6.36 / 6.32 |
| 1 | WOOF | 1.24 / 1.23 | 1.44 / 1.43 | 1.90 / 2.06 | 5.8 / 5.8 | 1.82 / 1.82 |
| 1 | SEACAST on Waggle (removed) | 1.62 / 1.52 | 1.86 / 1.82 | 2.79 / 2.88 | 7.6 / 7.7 | 2.38 / 2.41 |
| 2 (32 proofs) | announce and pull | 1.70 / 1.74 | 2.33 / 2.33 | 3.35 / 3.60 | 6.6 / 6.6 | 1.02 / 1.02 |
| 2 | whole proof, gossipsub 4/8/12 | 1.28 / 1.34 | 2.24 / 2.35 | 4.50 / 5.76 | 43.7 / 43.5 | 6.83 / 6.79 |
| 2 | WOOF | 1.65 / 1.64 | 1.86 / 1.84 | 2.26 / 2.17 | 11.3 / 11.2 | 1.77 / 1.76 |
| 2 | SEACAST on Waggle (removed) | 2.02 / 2.06 | 2.60 / 2.65 | 3.76 / 3.88 | 16.0 / 16.1 | 2.50 / 2.51 |
| 4 (64 proofs) | announce and pull | 1.43 / 1.48 | 2.03 / 2.07 | 4.44 / 2.94 | 13.1 / 13.1 | 1.02 / 1.02 |
| 4 | whole proof, gossipsub 4/8/12 | 1.67 / 1.72 | 3.17 / 3.14 | 6.93 / 6.39 | 85.9 / 85.4 | 6.71 / 6.67 |
| 4 | whole proof, gossipsub 3/4/6 | 1.77 / 1.75 | 3.14 / 3.27 | 9.95 / 7.06 | 70.9 / 70.7 | 5.54 / 5.53 |
| 4 | WOOF | 2.43 / 2.44 | 2.87 / 2.88 | 3.38 / 3.45 | 23.7 / 23.7 | 1.86 / 1.85 |
| 4 | SEACAST on Waggle (removed) | 2.99 / 2.92 | 3.80 / 3.81 | 5.89 / 5.05 | 35.7 / 35.7 | 2.79 / 2.79 |
| 4 | pieces on gossipsub 3/4/6 (removed) | 7.11 / 6.80 | 12.46 / 12.53 | 19.48 / 18.73 | 112.7 / 112.3 | 8.81 / 8.77 |

Times are seconds from the release. "Every strategy delivered every proof to every host in every run." The report
reads its own numbers as follows:

- WOOF "had the lowest 95th percentile with one and two proofs per committee, and the only full coverage by 4 s in
  every run".
- With four proofs per committee, announce and pull "was fastest at the median and the 95th percentile", at 2.5 %
  above one copy. In the summary, as means of the two seeds: 2.05 against 2.87 s, "while sending 45% fewer bytes".
  Its tail is less even (last host 4.44 / 2.94 s).
- Announce and pull gets faster as producers are added (95th percentile from 2.94 to 2.05 s), "probably because a
  host needs only one proof per committee and more producers put one closer; we did not measure hop counts". WOOF goes
  the other way, from 1.43 to 2.87 s.
- The whole proof on gossipsub sends 6.3 to 6.8 times the one-copy bytes. The smaller mesh "sends 17% less and its
  95th-percentile host is 0.05 s later".
- With four proofs per committee, the bytes a host sends above one copy, per proof of 200 kB, are 5 kB for announce
  and pull, 1,143 / 1,134 kB for the whole proof on gossipsub and 171 / 170 kB for WOOF. In WOOF "The Merkle paths add
  6.1% to every piece", and the signature "makes up 7.6 to 9.1% of the bytes".
- In the version of 30 November: "SEACAST trails WOOF in every case and seed". Pieces on gossipsub left only 669 and
  682 hosts ready by 4 s with four proofs per committee.

Two further experiments in the current report matter for the specification. With the `pq` branch's schedule, four
aggregators 0.6 s apart, the first proof of every committee reached 95 % of hosts 0.85 s sooner for the whole proof,
no sooner for WOOF and 0.41 s later for announce and pull, and all four proofs took 0.50 to 0.73 s longer. And
announce and pull carried on Waggle instead of on a request-response stream per message got the first proof to 95 %
of hosts 0.53 s sooner and all four 0.68 s sooner, with 2.1 % fewer bytes. Released together, it beat WOOF to the
first proof by 1.13 s, was 0.19 s later for all four, and "sent 46% fewer bytes".

**What it means for Bob in Lisbon.** Bob's uplink is 20 Mbit/s, 2.5 MB per second; a regular leansim host has
50 Mbit/s, 6.25 MB per second. Suppose Bob sends the average bytes of Table 36.14:

```text
four proofs per committee     MB per host   at 2.5 MB/s   at 6.25 MB/s
one copy (the floor)             12.80          5.1 s         2.0 s
announce and pull                13.1           5.2 s         2.1 s
WOOF                             23.7           9.5 s         3.8 s
SEACAST (removed version)        35.7          14.3 s         5.7 s
gossipsub, mesh 3/4/6            70.9          28.4 s        11.3 s
gossipsub, mesh 4/8/12           85.9          34.4 s        13.7 s

one proof per committee
one copy (the floor)              3.20          1.3 s         0.5 s
announce and pull                 3.3           1.3 s         0.5 s
WOOF                              5.8           2.3 s         0.9 s
gossipsub, mesh 4/8/12           20.3           8.1 s         3.2 s
```

The report gives the same scale for its own hosts: the whole proof is "about 14 s of such an uplink, against 2.1 s
for announce and pull and 3.8 s for WOOF". It adds the warning that matters most here: "These are averages; we
recorded neither queues nor per-host bytes, and the 1 Gbit/s hosts likely send more." A home node may therefore send
less than the average. Still, three things follow, by our arithmetic:

- The whole proof on gossipsub does not fit a home uplink like Bob's. With four proofs per committee it would need
  more than two slots of his uplink; even with one proof per committee it needs 8 s.
- The proofs leave at 7.2 to 9.0 s of slot N, and the votes of slot N+1 are due at 3 s of that slot, 15 s on slot N's
  clock. That leaves Bob about 7.8 s of uplink between the first proof and the next burst of votes, a burst that alone
  already overfills his uplink on gossipsub (Section 36.4). Announce and pull (5.2 s) fits in that gap on average; WOOF
  with four proofs per committee (9.5 s) does not; WOOF with one proof per committee (2.3 s) does. But the block and the
  payload of slot N+1 leave in the same gap. Four copies of 0.37 MB and of 1.06 MB take another 2.3 s, so announce and
  pull fits with almost nothing to spare (7.5 of 7.8 s). On the call of 2
  December Sukun Tarachandani made the same point about the simulated hosts: "22MB in 4s is pretty much full bw
  utilisation of that node which will interfere with other messages."
- One copy of 64 proofs is already 5.1 s of Bob's uplink. As for the votes (Section 36.8.7), only a design in which
  home nodes upload less than they receive goes below that floor. The report does not split bytes by link class, so it
  cannot tell whether any of the designs does that.

**The limits.** Measured against the questions of Section 36.10.1:

- **One author, one harness, two seeds.** The report is the work of the author of one candidate. By 2 December
  nobody else had reviewed or reproduced it; on 3 December Csaba Kiraly reproduced its WOOF rows in the same harness
  (see below).
- **Constants not tuned for each design.** WOOF runs with the payload binding's values; its own draft says they "were
  not tuned for proofs". "SEACAST was run with its reference constants; nothing was tuned for 200 kB proofs on this
  network. Several of them are sized for a 1 MiB payload." The report adds: "We have not run the sweep that would show
  which of these costs the time." Gossipsub ran at two mesh settings only.
- **No adversary and a clean network.** All hosts are honest, and links have "no jitter, no loss" (Kiraly's runs of 3
  December added withholders and liars; see below). The vote study found that loss on the access line matters more than
  speed (Section 36.6.5). The report of 30 November names what is missing: SEACAST "is the one to tune if erasure coding
  matters, for example against withholding producers, which none of these runs model". Felix, of the Geth team, asked on
  the call of 2 December to compare "the behavior in some kind of degraded network state". And the WOOF draft names a
  cost that no run measures: because pieces travel before anyone can check the proof, "an aggregator can make the
  network disseminate an invalid proof".
- **Proofs only, and the most proofs.** "These are proof transfers only: the runs carry no signature traffic or
  proving, which would compete for the same uplinks in a real slot." And: "All four always broadcast ... This is the
  most traffic the schedule can cause." In the specification an aggregator skips an aggregate that adds nothing.
- **A fast network.** Regular hosts have 50 Mbit/s up, more than both home classes of the vote study (15 and 25) and
  Bob's 20. Supernodes are 18.1 % of hosts and hold about 96 % of the validators.
- **A warm network.** The tables are for the second round. The version of 30 November says: "The earlier single-round
  report found WOOF fastest in all six cases. That still holds for the first round of these runs; the second round
  changes the result with four proofs per committee."
- **One candidate removed, and a challenge.** SEACAST was added on 24 November (commit `84e5dbac`), reported over two
  slots on 27 November (`d716d348`), and removed on 1 December (`894fadf7` and `70632ad9`). Neither the commits nor
  the report give a reason. The same day, `vladimir-ea` opened pull request #3, "add seacast node", which
  builds a SEACAST node on the library seacast-rs. He also questions the set-up: "I notice that the aggregate test has
  all nodes forwarding 64 aggregates - as you probably know in gossip aggregates get dropped and are not forwarded if
  they do not add more votes", and adds "a/c the migalabs presentation at Devon, 53% of node ips are in data centres".
  On 2 December the pull request was open, with no reply.

**What it does not show.** It says nothing about single votes, the subject of Sections 36.2 to 36.7: thousands of
2.4 kB messages from thousands of sources are a different load from 64 objects of 200 kB. It does not show that home
nodes on EIP-7870 links can carry the proofs, because no host had a 15 or 25 Mbit/s uplink and no line lost packets.
It is not a reproduction of SEACAST's own results at 1 MiB (Chapter 35), and not a fair verdict on SEACAST, which ran
untuned and simplified and was then removed. It does not show how any design behaves under attack, with withholding
producers or with invalid proofs. And it does not show which design wins in a real slot, where the proofs share the
uplink with votes, blocks and proving.

**What the call of 2 December made of it.** Kamil presented the results on the P2P networking call #12 of 2 December
2026: "And surprisingly, actually, with announce and pull, results were not much worse." A little later: "Seems to be
good enough, to be honest." Mikhail Kalinin wrote in the chat that "Announce and pull fits DC well where we really can
trade latency for low bandwidth consumption", and then, "it seems a good candidate for FG part, for AC part we need
low latency". Csaba Kiraly warned that "we are just making calls too early, on, before actually doing the evaluation".
Kamil answered that WOOF need not choose: "for Woof, we can design it so that, yeah, it has both. I mean, we can just
do a parameter change."

**What WOOF became.** The WOOF draft became a pull request to the EIPs repository on 2 December (ethereum/EIPs #12792)
and received the number **EIP-8529** on 3 December; its authors are Kamil Salakhiev and Daniel Knopik. On 3 December
two commits set `PUSH_PHASE` from 250 ms to 0 and `REQUEST_DELAY` from 100 ms to 0. The EIP now says: "With
`PUSH_PHASE` and `REQUEST_DELAY` set to `0`, only the aggregator pushes chunks. Every other node announces the chunks
it holds and requests those it lacks as soon as it learns of them, so the protocol is essentially a segmented
announce-and-pull protocol." The EIP does not give the reason. On the breakout of 4 December Kamil froze the text for
the devnets and called the EIP "not, like, some final thing". The head of the pull request, still open on 23 December,
is `2d8a596` of 11 December. It adds `ANNOUNCE_PEERS` = 6: a node announces an aggregate to at most six peers in a
round, 50 ms apart, and not to all peers at once. On 22 December Kamil opened the same protocol as a second text,
`consensus/woof.md`, in `ethereum/network-specs` (pull request #343, open). It has the same parameters and a few
different validation rules (Chapter 34, Section 34.6.4). Two changes to the EIP proposed by Csaba Kiraly are
also open: Reed-Solomon coding, so that any 32 of the 64 chunks rebuild the proof, and up to two spare requests per
aggregate. The EIP still uses `XMSS_SIGNATURE_SIZE` 2404, a 2,843-byte header for a committee of 2,048 and "77%" for a
signature in every chunk; with 2,264 bytes these become 2,703 bytes and 72 % (our arithmetic).

Csaba Kiraly ran Kamil's variants and his own in leansim on 3 December ("WOOF protocol variants"; Shadow 3.3.0,
928 hosts, 168 of them at 1 Gbit/s and the rest at 100/50 Mbit/s, 16 committees with proofs of 200,000 bytes,
seed 42). **KW4** is his name for the EIP-8529 settings. **SW-Pull+2** is a SEACAST profile: the proof is cut at
16 KiB into 13 data and 13 parity chunks, and nobody pushes. A node keeps at most one ask open at each peer for a
proof, plus two spare asks beyond the chunks it lacks; it asks another peer after 400 ms and parks a peer after
800 ms. The results, as 95th-percentile ready times:

Table 36.15 - WOOF variants in Kiraly's leansim runs (928 hosts, one proof per committee unless stated, seed 42;
3 December 2026)

| Case | SW-Pull+2 | KW4 (EIP-8529 settings) |
|---|---|---|
| All peers honest | 1,185 ms, 4.35 MB per host | 1,238 ms, 3.86 MB per host |
| 20 % withholders | 1,502 ms | 3,400 ms |
| 20 % liars | 1,633 ms | 3,650 ms |
| 40 % liars | 2,608 ms | 6,875 ms |
| Four proofs per committee, staggered | 3,173 ms, 17.24 MB | 3,175 ms, 15.37 MB |

A **withholder** announces chunks and never serves them; a **liar** also announces every chunk. Announce and pull of
the whole proof on Waggle took 1,976 ms at 3.21 MB. Kiraly concludes of SW-Pull+2: "That is why we recommend it." Read
the table with his own caveats: Shadow charges no CPU, SW-Pull+2 runs in a Go host and KW4 in a Rust host, so two
stacks are compared, and liars that announce only what honest peers announce were not run. At 3,713 hosts his KW
rows reproduce Kamil's (KW4 3,262 ms against Kamil's 3,253 ms), which is a cross-check of the harness by a second
person.

**The devnets (8 to 12 December 2026).** Then the same question went to real clients. ethPandaOps launched three devnets
one after another on the same 189 machines, and Kamil Salakhiev reported the results. 65,536 validators ran on 182
nodes: 127 supernodes with 1 Gbit/s, 30 large nodes with 100/50 Mbit/s and 25 small nodes with 50/15 Mbit/s. Every
slot had 2,048 votes. The number of committees rotated from 1 to 16, so a slot carried proofs for 1 to 16 committees,
each of 175 to 213 KB. Only the transport of the proofs changed: gossipsub on pq-devnet-2, WOOF with a push phase of
250 ms on pq-devnet-3, and WOOF as EIP-8529 has it now, with announce and pull, on pq-devnet-4.

Table 36.16 - Three devnets, the same machines: time until a node holds an aggregate of a committee (95th percentile
in seconds from the committee's first broadcast; supernodes / large / small nodes; 8 to 12 December 2026)

| Committees per slot | pq-devnet-2, gossipsub | pq-devnet-3, WOOF with push | pq-devnet-4, WOOF with announce and pull |
|---|---|---|---|
| 1 | 0.5 / 1.0 / 1.7 | 0.8 / 1.0 / 1.5 | 0.9 / 1.1 / 1.5 |
| 2 | 0.4 / 0.9 / 1.6 | 1.0 / 1.2 / 2.1 | 0.9 / 1.1 / 1.6 |
| 4 | 0.4 / 1.0 / 2.2 | 1.5 / 1.9 / 8.5 | 0.9 / 1.2 / 1.9 |
| 8 | 0.5 / 1.2 / 3.9 | 4.7 / 4.5 / >24 | 1.1 / 1.4 / 2.7 |
| 16 | 0.5 / 1.9 / 12.3 | 6.2 / 8.1 / >24 | 2.9 / 4.3 / 6.9 |

At 16 committees the uplink of a small node was full in 51 % of the seconds with gossipsub, 63 % with the pushing WOOF
and 49 % with announce and pull. With one committee it was already full in 23 to 25 % of the seconds, whatever carried
the proof: the rest of a slot, with its 2,048 votes on gossipsub, loads a 15 Mbit/s line too. The report concludes that
announce and pull "is the safest for the network as a whole", that "GossipSub is the fastest among supernodes", and that
WOOF with the push phase "is the least safe". So the
devnets agree with the simulations on the main point: with many proofs, a slow node is better served by pulling
pieces. They disagree on the push phase, which looked good in the first leansim runs and failed on real clients.

Three limits belong to the table. The supernodes were 70 % of the machines, far more than on mainnet. "The devnets did
not cover the worst case", in which all four aggregators of every committee send: 19 to 34 proofs a slot were
broadcast at 16 committees, of 64 possible. And client faults are part of the result. Without the Lodestar, Nimbus and
Prysm nodes as receivers, announce and pull needed 2.6 s instead of 6.9 s on small nodes at 16 committees, and
gossipsub 15.8 s instead of 12.3 s.

> **Design decision: how to carry the aggregate proofs**
>
> - **The question.** Which broadcast carries the post-quantum aggregate proofs, up to 64 objects of 200 to 300 kB per
>   slot? Asked on the post-quantum breakouts of 27 November and 1 December and on P2P call #12 (2 December 2026). It
>   concerns the devnets and a fork with aggregation, not Izar, which has no aggregate proofs.
> - **The options.** (a) The whole proof on gossipsub, as the `pq` branch specifies. (b) WOOF: signed pieces on
>   Waggle, a short push, then rarest-first requests. (c) Announce and pull of the whole proof, on a request-response
>   stream or on Waggle. (d) SEACAST on Waggle, with erasure-coded chunks. (e) WOOF with no relay pushes and no request
>   delay (KW4), which is what EIP-8529 specifies since 3 December 2026. (f) SW-Pull+2, an erasure-coded SEACAST
>   profile in which nobody pushes (Kiraly, 3 December).
> - **The choice and the reason.** Not final. On P2P #12 nobody objected when Kamil proposed to build the new
>   protocols "on top of Waggle", and the proof protocol was given the name WOOF. Whether WOOF pushes pieces, only
>   announces and pulls, or does both was left to a further call on 3 December, according to the call's machine
>   summary. Kamil had said on 1 December that WOOF can become announce and pull "just by simple configuration change".
>   On 3 December his commits chose (e) for the EIP. Kiraly's runs show (e) as the fastest of Kamil's variants, and the
>   devnets showed it as the safest of the three transports they tested (Table 36.16).
> - **If we had chosen differently.** (a) is the only option already in every client, and a node checks the proof
>   before it forwards it; but it sent 6.3 to 6.8 times the one-copy bytes, 86 MB per host with four proofs per
>   committee, about 34 s of Bob's uplink. (b) gave the only full coverage by 4 s in every run, at 1.8 to 1.9 times one
>   copy (23.7 MB, about 9.5 s of Bob's uplink); an invalid proof reaches most nodes before anyone can check it. (c)
>   sent 1.02 times one copy and was fastest with four proofs per committee (2.05 against 2.87 s at the 95th
>   percentile), but 1.51 s behind WOOF with one proof per committee, with a less even tail; a host that announces only
>   whole proofs could check each proof before it announces it (our reading). (d) trailed WOOF in every case in the
>   runs before its removal, at 2.4 to 2.8 times one copy, untuned; it is the only option with erasure coding, which
>   the report names as what matters against withholding producers. In Kiraly's runs (f) was as fast as (e) with
>   honest peers, at 13 % more bytes, and two to three times faster with 20 % withholders or liars (1,502 against
>   3,400 ms; 1,633 against 3,650 ms); the comparison crosses two software stacks.
> - **Status.** (e): Devnet (pq-devnet-4, 12 December 2026), as EIP-8529 in an open pull request (#12792, head
>   `2d8a596`). For PQ devnet 5 Kamil Salakhiev said they "might just stick with WOOF" (P2P call #13, 16 December). (b):
>   Devnet (pq-devnet-3), the slowest of the three. (a): Specified in the `pq` branch, Devnet (pq-devnet-2). (f):
>   Proposed by one author, not adopted. No fork contains aggregate proofs yet.

Chapter 37 (Choosing the broadcast layer) puts these designs side by side for every object that must travel, not
only for the proofs.

### 36.8.10 Votes by announce and request: the first runs (December 2026)

Section 36.8.7 ended with a floor and a question: does a new broadcast make home nodes upload less? In December 2026
the first simulations of single votes on something other than gossipsub appeared. All runs of this section use
a signature of 2,404 bytes, so their votes are 4 to 6 % larger than those of the current draft. All are small, young or
written by agents, or come from the author of one candidate. This section lists them with their
origin, because their origin decides how much weight they can carry.

**The idea.** Gossipsub pushes every vote along the mesh and sends announcements only as a repair. An
**announce-and-request** protocol turns this around for most of the traffic: a node tells its peers which votes it
holds, as a short list or bitmap, and each peer requests only the votes it lacks. A vote then crosses each link about
once, at the price of one extra round trip per hop. For proofs, announce and pull did well in leansim (Section
36.8.9); the question is whether thousands of small votes from thousands of sources behave the same.

**Pollinate.** Sukun Tarachandani wrote a protocol for post-quantum votes on one Waggle topic, in the branch `woof` of
his go-waggle repository (spec of 2 December 2026). Its spec: "Pollinate is a protocol to broadcast PQ attestations
over a single waggle topic. Informally, nodes share the set of attestations they have, without forwarding the
attestation data itself, with many peers. Peers then pull specific attestations they want." Every 50 ms a node sends
a bitlist of what it holds to 10 of its 20 announce peers; it requests what it lacks, with a timeout of 500 ms; a
publisher sends its own vote to 8 peers. The metadata costs about 80 KB/s. The repository's README draws a line: "The
spec in pollinate.md is human reviewed and can be implemented. The implementation is completely vibecoded", that is,
written by an AI agent, and "not fit for production use".

His run of 3 December (human, in dc-networking `personal/sukun/`) used 100 nodes, 20 of them supernodes and 80 home
nodes, QUIC, and 2,000 votes with signatures of 2,404 bytes, released in one burst. On home links of 50/25 Mbit/s
(down/up) the last
vote arrived after 2.15 s with Pollinate, after 15.10 s with gossipsub at mesh degree 8 and after 9.31 s at degree 2.
Pollinate sent 1.3 to 1.5 times the minimum bytes, gossipsub 4.6 to 8.5 times. On 4 December his agent ran full slots
with Pollinate for votes and WOOF for proofs on 100 and 200 nodes (`pollinate-woof-sims`, marked "Not reviewed by a
person"): on the same home links, in slot 3 with 100 nodes, the votes reached nodes at a median of 764 ms and a 95th
percentile of 1,539 ms; with 200 nodes 95.7 % of the votes reached a block, and the missing arrivals were all at home
aggregators outside their subnet.

**The paced pull of the PQ-DC strawman.** The strawman of Section 36.9 was written by agents, and Yann Vonlanthen has
not reviewed it. Its Shadow runs of 4 December (2,048 nodes: 330 on 50/15, 976 on 50/25, 742 on 1 Gbit/s; 20 slots,
one seed) give each node one topic of 977 votes of 2,509 bytes per slot, each sent at a random moment in a 4-second
window. The **paced pull** is the configuration of an earlier agent study with one round per slot: a node pushes each
of its own votes to 2 partners and pulls the rest within a download budget of 5 Mbit/s on EIP-7870 nodes. The pass
rule is that 99 % of each class holds every vote.

Table 36.17 - Gossipsub against paced pull in the strawman's Shadow runs (2,048 nodes, 977 votes of 2,509 B; agent
runs of 4 December 2026)

| Run | 50/15 nodes holding every vote at 12 s (worst slot / mean) | Copies received per vote |
|---|---|---|
| Gossipsub, with disciplined IWANT and batch publishing | 60.9 / 78.7 % | 3.95 |
| Paced pull | 99.70 / 99.92 % | 1.008 |
| Paced pull, all votes sent within 0.5 s | 98.48 / 99.46 % | 1.055 |

Read the table with three cautions. First, the simulator of the paced pull is not in the repository, and the draft
report is not public, so the numbers are as the agents state them. Second, 977 votes per node is less than a
PQ-Gasper subnet of 1,537. Third, the same agents then ran the whole slot, votes plus proofs plus head votes, on
512 hosts (run AT512): on average only 15.6 % of 50/15 nodes, 49.4 % of 50/25 nodes and 81.9 % of 1 Gbit nodes held
every vote at 12 s, and with the leaf proofs carried by 1 Gbit nodes only, 48.1, 89.2 and 99.1 %. Under full load
every class failed the pass rule. Votes alone pass; the slot as a whole does not, yet.

**Batch IWANT.** An agent-written study of 26 November kept gossipsub and changed its rules: ask one announcer at a
time for a missing message (disciplined IWANT), send a node's own messages round-robin (batch publishing), and, in a
third variant, hold a node's own votes until its last one of the slot. With these, 50/15 nodes pass 400 votes per
subnet, and 50/25 nodes pass 600 with the hold; 1,600 still fails.

**Kiraly's full slot, four arms.** The widest comparison over a whole slot comes from Csaba Kiraly, author of SEACAST
("Efficient networking for a post-quantum slot", 22 December 2026, updated on 23 December; the full tables are in his
note "Gossipsub and SEACAST over a full post-quantum slot"). 1,000 nodes run go-libp2p over QUIC in virtual time: 100
staking operators at 10 Gbit/s, 600 rented servers at 500/500 Mbit/s, and 100 home nodes each at 200/100, 100/50 and
50/25. The block goes out at 0 s, the payload (1 MiB) and the columns at 1 s, the votes at 3 s, the aggregates from
7.2 s and the payload timeliness votes at 9 s. Each run has four slots in a row, from a cold start, with three seeds.
He compares four set-ups, which he calls arms:

- **Gossipsub** as Prysm configures it: mesh degree 8, a heartbeat of 700 ms, and a request to every peer that
  announces a missing message.
- **Gossipsub-Plus**, his set of better request rules (Chapter 20, Section 20.7.6). The wire format stays. A node asks
one announcer at a time and spreads its announcements over the heartbeat, at most 16 `IHAVE` messages in each.
- **EIP-8529 for the aggregates**, plain gossipsub for everything else.
- **SEACAST** for everything (Chapter 35).

Table 36.18 - A PQ-Gasper slot in four arms: the least share delivered in time over four slots and three seeds
(1,000 nodes, payload of 1 MiB, signatures of 2,404 B, no arm drops old messages; Kiraly, 22 December 2026)

| Message and deadline | Home tier | Gossipsub | Gossipsub-Plus | EIP-8529 + gossipsub | SEACAST |
|---|---|---:|---:|---:|---:|
| Block, 3 s | 50/25 | 1 % | 98 % | 4 % | 100 % |
| Payload, 6 s | 100/50 | 8 % | 100 % | 100 % | 100 % |
| Payload, 6 s | 50/25 | 0 % | 9 % | 0 % | 100 % |
| Votes, 5 s (12 nodes in a vote subnet) | 100/50 | 4.4 % | 92.8 % | 61.9 % | 100 % |
| Votes inside the aggregates, 12 s | 50/25 | 0.1 % | 27.1 % | 97.9 % | 100 % |
| Payload timeliness votes, 12 s | 50/25 | 1.6 % | 76.2 % | 1.8 % | 100 % |
| Received per slot, median node | 50/25 | 67-75 MB | 42-75 MB | 67-75 MB | 19-21 MB |

The last row explains the others. A downlink of 50 Mbit/s carries 75 MB in 12 s, so under plain gossipsub it is full,
and the traffic of one slot runs into the next. The table confirms the study of Section 36.3 with other software,
another transport and a whole slot: gossipsub as configured today does not carry PQ-Gasper to slow home nodes. It also
shows that a new broadcast for one kind of message does not repair the others. With the proofs on EIP-8529 the votes
inside them arrive, and the block and the payload on plain gossipsub still do not.

No arm of the table forgets old messages, and that rule changes the result. Kiraly ran Gossipsub-Plus again with a
**12 s drop**: at the end of the slot a node stops sending and accepting the slot's votes, aggregates and payload
timeliness votes, and deletes the queued copies. Then every 50/25 node had every block and every payload in time, and
at least 98.7 % of the votes inside the aggregates. A second repair needs no drop. With the aggregates on EIP-8529 and
everything else on Gossipsub-Plus, 93 to 100 % of the 50/25 nodes had the payload in time. So in this model gossipsub
with its present message format can carry the slot to 50/25 homes, if nodes request with care and forget old messages.
Two limits remain. The runs do not count the late votes that a proposer loses through the drop. And with a payload of
5.6 MB only SEACAST delivered everything.

Read it with its limits. The author of two of the arms ran all four. The run follows the draft of 26 November, with 512
payload timeliness votes (1.26 MB) instead of 32 and two subnets per node instead of one, so its load is heavier than
that of the current draft. It holds 2 of the 16 vote subnets, 3,906 votes; runs with all 16 changed little. The 50/25
tier joins no vote subnet and the 100/50 tier has 12 members in all, six in each, so it hardly tests home nodes that
relay votes. All nodes are honest. Checking a vote costs time, but proofs, chunks and coding cost none. The code of the
runs is public (tag `pq-slot-code` of `cskiraly/eth-networking-studies`), and version 0.4.0 of his simulator
**Wavetank** repeats a part of them, without Gossipsub-Plus. We found no rerun by others. Since 26 December
Gossipsub-Plus also has a written specification, with rules that this run did not have yet: a publisher announces its
own message late, and the window before a second request is 800 ms.

What these runs show together, by our reading: on one topic of a few hundred to two thousand votes, a pull-based
protocol sends 1.0 to 1.5 times the minimum bytes where gossipsub sends four to eight times, and home nodes then keep
up. Only the agent-written run of 4 December lets home nodes relay a full subnet beside the rest of a slot: 200 nodes,
164 of them at home, and 2,000 votes in each of two subnets. On 50/25 links the votes came in time, but other objects
did not. In slot 3 the block took 2.2 s at the median and 6.7 s at the 95th percentile, although votes are due at 3 s.

> **Design decision: votes by announce and request**
>
> - **The question.** Should single post-quantum votes travel by an announce-and-request protocol instead of
>   gossipsub? Asked by the PQ-DC write-up of 3 December 2026 and the strawman of 4 December.
> - **The options.** (a) Gossipsub as today, possibly tuned (disciplined IWANT, batch publishing). (b) Pollinate on
>   Waggle (Sukun Tarachandani's spec). (c) The paced pull of the strawman. (d) SEACAST, run for votes only in
>   Kiraly's full slot.
> - **The choice and the reason.** For Izar, (a), because 256 votes a slot are few and the call of 22 December wanted
>   no change of the network layer (Section 36.11). Sukun Tarachandani, Pollinate's own author, wrote in the chat of
>   P2P call #13 (16 December): "I think pq-orbit will be fine without it and that's the point of the system, minimal
>   possible changes. If orb-devnet-1 shows issues then we can use pollinate." For PQ-DC the choice is not made. Yann
>   Vonlanthen's write-up (human) says "Approach: POLLINATE - or tuned gossipsub" for votes. The strawman's overview,
>   written by agents, puts "the paced pull or Pollinate" into its decision table as proposed. The reason is the runs
>   above: about one copy per vote instead of four, and home nodes that keep up when votes travel alone.
> - **If we had chosen differently.** (a) is in every client and has been run at full scale; tuned, it carries 400 to
>   600 votes per subnet on home links, not 1,600, and 3.95 copies per vote in the strawman's runs. (b) and (c) cost a
>   round trip per hop and a new protocol on Waggle; their runs are at 100 to 2,048 nodes, with agent code or agent
>   reports, and under full slot load nothing passes at 50/15 yet. (d) has the strongest full-slot result, from its
>   own author, with few home nodes in a vote subnet.
> - **Status.** (a): Mainnet (with BLS), Scheduled for Izar. (b), (c), (d): Proposed, not in any specification. No
>   devnet has carried votes on anything but gossipsub.

## 36.9 What this means for PQ-Gasper against PQ-DC

In November 2026 these two drafts competed for the first post-quantum fork. Since 22 December that fork has PQ Orbit,
and the two drafts are candidates for what comes after it. The question of this section is therefore no longer urgent,
but it is still the question of the network: what does each design ask of a home node once every validator votes again?

One of the measurements that Chapter 31 asks for is "the time for about 25,000 messages of 2.4 kB to cover 16
subnets". The study gives the first answer, for one subnet and in simulation: on gossipsub as configured today, with
EIP-7870 home links, they do not cover it in time. The fast nodes carried the subnet when 80 % of hosts were fast, and
in Nashatyrev's simulation, where home nodes do not join subnets; and home nodes on lines of about 100/100 with almost
no loss carried it too.

So PQ-Gasper on gossipsub needs at least one of the avenues of Section 36.8. Which ones would it need, and what would
PQ-DC need instead? The study's author answered with a sorting, in slides for the working group's call of 17
November. The slides are in the `personal/` folder, unreviewed, and the author marks his uncertainty: "question marks
are where I'm least sure which side they fall on".

Table 36.19 - The author's first sorting of the avenues (personal slides, 17 November 2026)

| Keep for PQ-DC (upgrades) | Revert for PQ-DC (shortcuts) |
|---|---|
| New vote broadcast (Waggle) | Votes straight to aggregators ? |
| Higher bandwidth floor | Builders aggregate |
| Validator cap ? | Fewer aggregators |
| Solo stakers: aggregate only ? | Slower finality |
| | Longer slots |

The idea behind the sorting: a change that decoupled consensus would also need is an investment; a change that only
makes PQ-Gasper fit would have to be undone later.

Now apply the study's numbers to PQ-DC itself. The arithmetic is ours and is an extrapolation: the study simulated
neither PQ-DC message.

**Head votes.** EIP-8453 on the `pq` branch has 512 expected head-vote tickets per slot, "an expectation, not a bound".
All head votes travel on one global topic and are due at 3 seconds. A head vote carries a 1,320-byte VRF proof besides
its signature: 8 + 41 + 2,264 + 1,320 = 3,633 bytes (Chapter 31, Section 31.5.2). So 512 head votes are 512 × 3,633 ≈
1.86 MB per slot. The dc-networking texts count only the signatures of November ("512 × 2,404 B ≈ 1.2 MB per slot";
"Only a 512-member committee votes on the chain's critical path"). Place the cases on Table 36.4:

```text
512 head votes per slot       bytes     nearest rows of Table 36.4
signatures only, 2,264 B      1.16 MB   400 (0.96 MB): 50/15 fails just
                                        600 (1.44 MB): both home classes fail
whole messages with the       1.86 MB   800 (1.92 MB): both home classes fail
  VRF proof, 3,633 B
```

The VRF proof is not a signature byte, but it travels on the same uplink, so the last row is the fairer comparison.

If every node relayed head votes on gossipsub as in the study, even the critical path of PQ-DC would be far above the
home boundary: 1.86 MB is 2.6 times the 0.72 MB that every class passed. In the 800 row, 77.9 % of the 50/15 nodes and
90.8 % of the 50/25 nodes held everything in the worst slot. This qualifies Table 28.3 of Chapter 28, where PQ-DC's
head votes fit a home line on average (5.0 Mbit/s):
the simulation shows that in a burst the average is not enough. Three differences limit this extrapolation. The topic
is global, so all nodes carry it. A head vote is one message per vote, not a bundle, which costs more control traffic.
And head votes expire after one slot (Chapter 31), so a late head vote is lost, not delayed. The PQ-DC argument "we
can get a stable chain by broadcasting 512 votes instead of the current 30K" (Potuz) is right about the count.
Whether 512 head votes of 3.6 kB reach home nodes in time on gossipsub is not shown. The study's numbers suggest that
they would not reach all of them. More than a third of these bytes is the VRF proof, so a cheaper way to prove a ticket
would help here as much as a smaller signature. The strawman below has almost the same count: 1.8 MB per slot for every
node, with the message sizes of early December.

**Finality votes.** Here the study's author is explicit: "Finality votes still come from the full validator set, in 4
s units sized like today's attestation slot ..., so the same per-subnet limit applies, though a late vote only delays
finality." An 8-slot round, the value of `SLOTS_PER_ROUND` in the specification, carries four times the votes per slot
of a 32-slot epoch. The WB-PQ simulation of Section 36.8.3 tried gossip at that cadence on a small network and lost
16 % of the votes that aggregators needed; direct delivery lost none. PQ-DC moves this load off the critical path. It
does not make it fit on gossipsub.

**The PQ-DC strawman (3 and 4 December 2026).** The first concrete networking design for PQ-DC changes that
arithmetic. On 3 December Yann Vonlanthen sent a write-up with decisions; five AI agents turned it into a strawman in
dc-networking (`overview.md` and `research/strawman/`), and Yann has not reviewed their text. Who decided what
matters, so this book keeps them apart. The agents' README quotes Yann's messages of 3 December, and the repository's
`design/requirements.md` also records the round length. Yann decided: "we're fine with 32-slot rounds, especially for
the regular path"; "let's consider the version coupled to slot for now"; and "We like option 2 - perhaps lets go for
that, but with 64 subnets - 256 subnets as future option ... 4 intermediate aggregator subnets". Everything else is
the agents' proposal: inclusion three slots later (k = 3), "woven" assignments of committees to aggregators with a
merge that takes the union of overlapping aggregates, a global topic for the last proposers, the re-merge by past
proposers, and the paced pull of Section 36.8.10 under the name "Hum".

With 1,000,000 validators and rounds of 32 slots, the validators that vote in one slot, the **cohort**, are 31,250:
the same count per slot as PQ-Gasper's 32-slot epoch, not four times as many. On 64 vote subnets that is 488 votes
per subnet per slot. A node backs 2 subnets and takes 977 votes per slot, 2.45 MB at the 2,509 bytes that the agents
count per finality vote, or 977 × 2,369 = 2.31 MB with the current signature (our arithmetic). 64 leaf aggregators per
slot, 16 per **aggregation subnet**, each prove 4 vote subnets, and 4 intermediate aggregators per aggregation subnet
merge the 16
leaf proofs: 80 aggregator roles against PQ-Gasper's 64. The agents compute finality after 774 s at 95 % participation
and 1,047 s near two thirds (Gasper today: 954 s), and a fast path outside the specification that finalises in 54 to
84 s when 70 % of the stake votes every slot. Against an attacker who floods aggregators, they count 37 aggregators to
silence with the woven layout against 24 with the aligned one.

Their Shadow runs (Section 36.8.10) pass for votes alone and fail at full slot load for every link class. None of the
changes is in a specification branch as of 23 December 2026: EIP-8453 on `pq` still has rounds of 8
slots and 16 subnets.

> **Design decision: rounds of 32 slots for the PQ-DC networking design**
>
> - **The question.** How many slots should one round of PQ-DC finality votes span, and should votes stay tied to the
>   slot? Asked by Yann Vonlanthen's write-up of 3 December 2026.
> - **The options.** (a) 8 slots, as in EIP-8453 and `pq-dc`: 1,953 votes per subnet on 64 subnets, finality in about
>   264 s. (b) 16 slots: 977 votes, about 444 s. (c) 32 slots: 488 votes, about 774 s. Votes coupled to the slot, or
>   decoupled sub-rounds. (Figures from the agents' strawman, with inclusion at s+3.)
> - **The choice and the reason.** (c), coupled to the slot, decided by Yann Vonlanthen on 3 December: "we're fine with
>   32-slot rounds, especially for the regular path", and "let's consider the version coupled to slot for now - add
>   slot decoupling in future version". By the agents' figures the mean vote load per node is then about
>   7.0 Mbit/s at gossipsub's 4.5 copies, against 28.2 Mbit/s with 8-slot rounds. Inclusion at s+3 is the agents'
>   proposal.
> - **If we had chosen differently.** (a) keeps finality near 4.4 minutes but puts four times the votes into each
>   slot, which the study's numbers rule out for home nodes on gossipsub. (c) makes regular finality near two thirds
>   participation slower than Gasper's today (1,047 against 954 s), so the design leans on a fast path, and reward
>   and leak constants must be reviewed.
> - **Status.** Proposed: decided by Yann Vonlanthen for the networking design, not specified (`SLOTS_PER_ROUND` is
>   8 in EIP-8453 at `pq` `4aa9b2e`, 15 December 2026).

> **Design decision: 64 vote subnets and 4 aggregation subnets for PQ-DC**
>
> - **The question.** How should PQ-DC finality votes and their proofs be laid out over topics? Asked by the same
>   write-up.
> - **The options.** (a) 16 subnets, as in the specification. (b) 64 vote subnets (Yann's option 2). (c) 256 vote
>   subnets. For the proofs: aggregation topics left unspecified, as in EIP-8453, or 4 aggregation subnets with leaf
>   and intermediate aggregators, with aligned or woven covers.
> - **The choice and the reason.** (b) with 4 aggregation subnets, decided by Yann Vonlanthen: "We like option 2 -
>   perhaps lets go for that, but with 64 subnets - 256 subnets as future option ... 4 intermediate aggregator
>   subnets". The woven covers with a uniting merge and the global topic are the agents' proposal, for resilience.
> - **If we had chosen differently.** (a) would put 1,953 votes per subnet per slot at 32-slot rounds, more than the
>   1,600 that failed in the study. (c) shrinks a subnet to about 122 votes per slot; the agents note that 256
>   subnets do not fit `attnets`, the field in which a node advertises its subnets, and Yann left them for later.
>   The woven layout makes an attacker silence 37 aggregators instead of 24, at the price of a new merge rule in the
>   specification.
> - **Status.** Proposed: subnets decided by Yann Vonlanthen for the networking design; woven covers, global topic
>   and re-merge proposed by agents. Not in any specification branch as of 23 December 2026.

So the study does not decide between the two drafts, and its author does not claim that it does. It shows that both
need a better way to carry votes than gossipsub subnets with every home node relaying. It also shows where the
difference lies. In PQ-Gasper the 25,000 votes have a deadline of seconds and decide the head. In PQ-DC 512 to 1,024
votes have that deadline, and the large volume has minutes. Mikhail Kalinin put the argument on the call of 18
November: "with decoupled Consensus, we don't have to, you know, compromise bandwidth requirements or whatever. We
have more freedom."

**The debate in December 2026.** PQ Orbit took the pressure out of this choice. On the breakout of 15 December the
developer cayman wrote in the chat: "It makes sense to me to just skip pq-gasper and go straight to pq-dc after
pq-orbit", because PQ-Gasper "has always been just a patch fork to urgently transition to pq". Mikhail Kalinin, Justin
Traglia, Ben Edgington and Potuz reacted with approval. Barnabé Monnot saw it differently: "so right now I'm happy with
pq-orbit -> pq-gasper -> pq-dc as a path, and pq-gasper following shortly after pq-orbit", because he wants the full
validator set to vote again as soon as possible. The network enters this debate directly. Mikhail Kalinin wrote that he
is "just not sure that any new p2p protocol is on the critical path to pq-dc", which leaves more time for each large
object. Kamil Salakhiev answered that "gossipsub is still inefficient for large objects broadcast", "especially if we
care about slow nodes".

> **Design decision: PQ-Gasper or PQ-DC after PQ Orbit, in the light of the study**
>
> - **The question.** Which design should bring back the votes of the whole validator set after Izar, and what does the
>   simulation of PQ-Gasper's vote stage say about it? Asked on the working group's calls since 17 November 2026.
> - **The options.** (a) PQ-Gasper with gossipsub as configured. (b) PQ-Gasper with one or more avenues of Section
>   36.8 (leaves, more subnets, a cap, a new broadcast, direct delivery, builders). (c) PQ-DC, with a vote transport
>   still to be designed.
> - **The choice and the reason.** None yet. The study's author prefers (c): "to me it seems that doing PQ-DC seems
>   preferable". Several developers would go to it straight from PQ Orbit.
> - **If we had chosen differently.** (a) is ruled out by the study for home nodes on EIP-7870 links, unless its
>   assumptions are wrong in the optimistic direction (Section 36.10). (b) can be made to pass in simulation, at the
>   prices of Section 36.8: proving, staking rules, a thinner backbone, privacy or a new stack; several of these are
>   "shortcuts" that would be undone later. (c) avoids the 3-second deadline for most votes, but its 512 head votes,
>   1.86 MB per slot with their VRF proofs, are above the home boundary on gossipsub by our extrapolation, and
>   its finality votes need the same new transport. Its own aggregation topics are still left unspecified in the
>   specification; the agents' strawman of 4 December proposes 4 aggregation subnets and a global topic.
> - **Status.** Under debate on 23 December 2026, with no date and no fork. PQ-Gasper and PQ-DC (EIP-8453): Specified
>   on the `pq` branch (`4aa9b2e`), PQ-DC with open parts; its networking design is a strawman (Proposed).

## 36.10 How to read a simulation study

### 36.10.1 What this study does not model

The authors list their caveats openly. Collected in one place, they are the questions that any reader should ask of
any simulation of votes:

- **One subnet per node.** This is what the draft asks since 7 December 2026. An operator with aggregator duties in
  several committees, or any node that joins more subnets, carries more: "The load adds up per subnet joined."
- **No aggregation.** "Aggregation is not part of the subnet's gossip and is not simulated." Neither is anything after
  8.0 s: the proofs on the global topic, the merge, the block.
- **The model's clock, not the specification's.** Votes at 4.0-4.5 s and a deadline at 8.0 s, not the 3 s and the
  staggered cutoffs of 4.8-6.6 s of the branch (Figure 36.1).
- **Bundles of up to 16 per publisher**, not one `SingleAttestation` per message as in the specification.
- **2,048 nodes.** The ProbeLab crawler saw 8,115 consensus-layer nodes on mainnet on 17 November 2026 (Chapter 1).
  The 512-node test suggests that a larger network does "slightly worse".
- **One seed per load** in the main study; several verdicts were decided by the last node the rule allows.
- **20 slots per run.** Duplicate copies arriving after 8 s grew during every run: "Longer runs could move the
  boundaries down."
- **36 % of nodes on 1 Gbit**, "an assumption". They send about half of the traffic.
- **One gossip implementation.** Every client uses rust-libp2p 0.49.5's queues, including the 1-second expiry and a
  shared queue for control messages, which not all clients have.
- **TCP only, as simulated.** No QUIC. No TLP or RACK, so loss is repaired more slowly than on Linux.
- **Independent packet loss** at estimated rates, while real lines lose packets in bursts.
- **A CoDel downlink queue** with a 10 ms target, which drops from bursts where a deep buffer would delay them.
- **No attacks.** All nodes are honest; there are no withholding or eclipse attempts.
- **No large nodes on slow links.** Hosts with more than 8 validators are always on 1 Gbit.

Some of these make the result pessimistic (TCP without TLP and RACK, independent loss, slow verification). Others make
it optimistic (bundles, a smaller network, no attackers, short runs). The authors name caveats in
both directions; they call the failure at 1,600 "large and steady". Our reading: the verdict at 1,600 is far from the
boundary, 23 % and 53 % complete against a bar of 99 %, so a model error that moves the boundary by one load step does
not change it.

### 36.10.2 Three studies, three models

Two other simulators looked at the same problem in November 2026. Their models differ, and so their numbers cannot be
compared directly. Table 36.20 shows how.

Table 36.20 - Three simulations of post-quantum votes (as published in November 2026)

| | dc-networking (Shadow) | Nashatyrev (jvm-libp2p) | Salakhiev (own simulator) |
|---|---|---|---|
| Write-up | posts and reports, 24 November | repository notes, 17 November | oral for votes; a report on proofs (leansim, 24 November; Section 36.8.9) |
| Nodes | 2,048 (and 1,024) | 1,000 | about 3,700 to 4,000 |
| Votes | 1,600 per subnet, one subnet simulated | 31,250 on 16 subnets | 32,000 per slot |
| Home links | EIP-7870: 50/15, 50/25 | five tiers from 10 Gbit to 50/25 | 100/50 for regular nodes; half of the network "super nodes" |
| Home nodes relay? | yes, every node | no: 50/25 tier "does not subscribe" | yes |
| Transport | TCP (Linux-like), loss, churn | "UDP" in its traffic tables; no loss or churn stated | not stated |
| Published at | 4.0-4.5 s, deadline 8.0 s | 3.0 s (specification time) | not stated |
| Main finding | home nodes fail at 1,600; pass at 300 | all aggregates everywhere by 11.05 s; D = 4 halves copies | D 8 to 4: duplicates 4 to 2.5; turn-taking 2.6 to 1.6 |

The two written studies agree on the central point. Home nodes on EIP-7870 links cannot be subnet relays at this load.
The dc-networking study shows it by letting them relay and watching them fail; Nashatyrev's design avoids it by not
letting them relay. Neither contradicts the other. Salakhiev himself called his first set-up "not realistic" ("half of
the network runs super nodes"). Barnabé Monnot's analytical model of aggregation, a calculator rather than a
simulation, assumes 2 copies of each signature per node; the dc-networking post notes that "our earlier runs measured
4 to 5".

December added more models, not fewer (Section 36.8.10): Sukun Tarachandani's runs on 100 and
200 nodes with QUIC and Pollinate, the strawman's Shadow runs on 2,048 and 512 nodes written up by agents, and Csaba
Kiraly's Wavetank on 1,000 nodes in five tiers. All three use signatures of 2,404 bytes, but each has its own link
classes, vote counts and size of a whole vote (2,509 bytes in the strawman, 2,548 in Wavetank). So the same caution
applies: compare each with its own baseline, as each author does, and not across studies.

### 36.10.3 Simulations or devnets

How are networking questions settled, by simulations or by devnets? On the call of 24 November, Kevaundray
Wedderburn reported an idea to "use simulation and devnets for, let's say, 100 nodes, then 200 nodes, and then 300
nodes, and then we check that the simulation and the devnets are sort of matching", and to extrapolate from the
simulations beyond that.

The first beacon-chain devnet of the `pq` branch, **PQ devnet-0**, was running by then. It is small, and its first
lessons were about keys, not bandwidth. Barnabas, who operates the devnets, reported a stall "when we reached the 4096
slots", because clients had to generate new XMSS keys and "on the host, it sometimes takes up to, like, 2 hours to
generate the new set of keys". Kamil Salakhiev reported that "the peak uplink and downlink bandwidth we have is around
40 megabits". Its size was not stated in the parts of the transcripts we read; four days earlier Barnabas had said
"we need, like, 512, just to get the aggregations to be triggered". A devnet of this size does not test the vote load
of mainnet.

Then the developers asked for a comparison on real clients. On the breakout of 1 December, Mark
(ethDreamer) asked for "a baseline measurement with gossipsub" first, and Barnabas suggested relaunching the network
"on the same set of nodes" for each networking change. That is what happened from 8 to 12 December: pq-devnet-2, 3 and 4
ran on the same machines and differed only in the transport of the proofs (Table 36.16). (Do not confuse pq-devnet-2
with the lean devnet of the same name from January 2026, Chapter 27.) All clients implement one telemetry
specification, so gossip and Waggle are measured the same way.

The comparison is a good example of what each tool can do. The simulator leansim had run WOOF with a push phase as one
of the best designs for one proof per committee. On the devnets it was the slowest of the three as soon as a slot had
two or more committees. The devnets also showed differences between client implementations, which no simulator has.
In return, the simulations ran 3,713 hosts and the worst case of 64 proofs, which the devnets did not reach.

Two devnets come next, both without a date on 23 December. **pq-devnet-5** runs PQ-Gasper with WOOF as in pq-devnet-4.
It starts with BLS and changes to post-quantum signatures at epoch 5. **orb-devnet-1** runs PQ Orbit (Section 36.11.5).

So the evidence about the votes of PQ-Gasper is one careful simulation study with stated limits, several smaller
simulations with different models, and devnets with a twelfth of mainnet's votes per slot. That is enough to rule out
the simplest plan, PQ-Gasper on unchanged gossipsub with every home node relaying. It is not enough to choose a
replacement.

> **Try it.** Read the study as a reviewer. Take Table 36.4 and the list of Section 36.10.1, and for each caveat write
> down whether it moves the 50/25 boundary up or down, and by how much you would guess. Then check your guesses
> against the single-change runs of Table 36.5. The exercise shows which assumptions are worth a new run.

## 36.11 The PQ Orbit slot on the wire

Everything so far is about votes that a proof must compress. The first post-quantum fork, Izar, does without the proof.
Section 31.6 explains PQ Orbit: at most 8,192 validators vote in an epoch, 256 in each slot, and the next block carries
their signatures one by one. This section asks the chapter's question again for that design. Can home nodes carry it?
The answer has two halves. The votes have become easy. The block has become the new problem.

### 36.11.1 What travels

Izar has one vote topic, `beacon_attestation_0`, and every node subscribes to it. The topics for aggregates, exits,
credential changes and sync committees are gone (`specs/izar/p2p-interface.md`). So a node with no validators receives
exactly what a staker receives, apart from data columns. Table 36.21 lists one copy of everything.

Table 36.21 - One PQ Orbit slot, one copy of each message (full attesting set of 8,192; 21 blobs; median payload at a
gas limit of 200 million; Kiraly, "What a node must receive in a post-quantum slot", 23 December 2026)

| Message | When | Number × size | Bytes per slot |
|---|---|---|---:|
| Beacon block, with 256 signatures inside | from 0 s, needed by 3 s | 1 × 587,029 B | 0.59 MB |
| Execution payload with its access list | after the block, needed by 6 s | 1 × 1.06 MB | 1.06 MB |
| Data columns, node with 8 of 128 | with the payload | 8 × about 44 kB | 0.35 MB |
| Votes (`SingleAttestation`) | due at 3 s | 256 × 2,408 B | 0.62 MB |
| Payload timeliness votes | due at 9 s | 32 × 2,314 B | 0.07 MB |
| **Sum: the receive floor** | | | **2.70 MB** |

The **receive floor** is the number of bytes that a node must receive if it gets every message exactly once. No
protocol can go below it, and real traffic is a multiple of it. Table 36.22 compares the designs.

Table 36.22 - Receive floor per slot in MB (736,480 validators, 21 blobs; same source)

| Node | Today, payload at 60M gas | PQ Orbit | PQ-Gasper, one proof per committee | PQ-DC (EIP-8453) |
|---|---:|---:|---:|---:|
| 8 data columns | 1.26 | 2.70 | 9.47 | 19.0 |
| 64 data columns | 3.81 | 5.16 | 11.9 | 21.5 |
| 128 data columns | 6.71 | 7.98 | 14.8 | 24.3 |

PQ-Gasper's floor rises to 22.0 MB for a node with 8 columns if all four aggregators of every committee send a proof.
The PQ-DC column assumes that no finality aggregate reaches the node, because the draft leaves their topic open.
Part of the growth from today to PQ Orbit has nothing to do with signatures: with a payload at 200 million gas, today's
rules would need about 2.1 MB.

PQ Orbit's floor also does not grow with the validator count. Once the attesting set is full, more validators only
wait longer for their turn. If the attesting set itself grew to 16,384, the limit of its type, the floor would be
3.9 MB.

The floor counts what a node receives. The scarce direction is the uplink, and no source gives its load, so here is our
arithmetic. A node that forwards four copies of each message, as in the rest of this chapter, sends:

```text
all messages of a slot:   4 × 2.70 MB = 10.8 MB ≈ 7.2 Mbit/s on average
  share of the uplink:    50/15: 48 %   100/20: 36 %   50/25: 29 %
due by 6 s (no timeliness votes): 4 × 2.62 MB = 10.5 MB
  time on the uplink:     50/15: 5.6 s  100/20: 4.2 s  50/25: 3.4 s
```

The average fits. But almost all of the traffic belongs to the first half of the slot, and there it fills the uplink of
a 50/15 node almost completely. The payload is the largest part, not the votes.

### 36.11.2 The votes: below the line

The whole network now has one vote subnet, and it carries 256 × 2,408 = 616,448 bytes per slot. That is a sixth of one
PQ-Gasper subnet (3.70 MB), and 6.7 times one of today's subnets (92 kB).

Compare it with Table 36.4. Every link class passed at 300 signatures or 0.72 MB per subnet, and 50/15 nodes began to
fail at 400. Orbit's 256 votes lie below that line. This is our extrapolation, and it has two weak points. First, the
study put today's traffic into the background, not a block of 0.59 MB. Second, the study's 300 signatures travelled in
115 bundles, and Orbit sends 256 single messages. At the study's own 2.8 to 3.7 kB of extra traffic per message
(Section 36.8.6), the 141 additional messages cost a node 0.4 to 0.5 MB. That is more than the 0.1 MB by which Orbit's
votes are smaller.

Kiraly's simulation has the block and the single messages. It does not report Orbit's votes under plain gossipsub. With
Gossipsub-Plus (one seed, no 12 s drop) and with SEACAST every deadline was met in every tier, the 5 s of the votes
included.

The other load, checking the signatures, is small. At our estimate of 22 µs for one leanXMSS signature (Section
28.3.3), 256 of them take about 6 ms of one core.

The developers share this view of the votes. "For attestations I really think we should be fine", wrote Francesco
D'Amato in the chat of ACDC #194 (22 December 2026, 01:21:09).

### 36.11.3 The block: every signature a second time

Every signature crosses the network twice: first in the vote, then in the block that includes it. The second copy is
579,584 bytes per slot, about 21 % of the floor. It is there so that a node that missed a vote can still check the
block. It also arrives at the worst time. The block must reach the voters before 3 s, and it starts at one machine.

**The usual block** has 256 signatures and weighs 0.59 MB. **After missed slots** it grows, because the votes of the
missed slots still wait. The limit is 1,024 signatures, the votes of four slots (Section 31.6.4). Potuz explained on
ACDC #194 why the limit cannot be one slot. The chain should be able to finalise even "with, like, 23% of the
blocks", and "then you need at least 3 attestations, even in the best case"; that is "1.5 megabytes, in the worst case,
with 3" (01:19:39 and 01:20:21). The arithmetic: finality needs the votes of two thirds of the slots. If only 23 % of
the slots have a block and each block carries the votes of three slots, 3 × 23 % = 69 % of the votes get in. With
today's sizes three slots of votes are 1.74 MB.

Table 36.23 - Upload time of one Orbit block (our arithmetic: size × copies × 8 / uplink)

| Votes in the block | Size | 1 copy at 20 Mbit/s | 8 copies at 15 Mbit/s | 8 copies at 20 Mbit/s | 8 copies at 25 Mbit/s |
|---|---:|---:|---:|---:|---:|
| one slot (256) | 0.59 MB | 0.23 s | 2.5 s | 1.9 s | 1.5 s |
| two slots (512) | 1.17 MB | 0.47 s | 5.0 s | 3.7 s | 3.0 s |
| three slots (768) | 1.75 MB | 0.70 s | 7.5 s | 5.6 s | 4.5 s |
| four slots (1,024) | 2.33 MB | 0.93 s | 9.9 s | 7.4 s | 6.0 s |

Why eight copies? A gossipsub node sends a new message whole to each of its about eight mesh peers. If the uplink
serves the eight connections side by side, all copies finish at the same late moment, and until then no peer can forward
the block. Suppose Bob in Lisbon, at 20 Mbit/s, proposes. A usual block leaves his house after 1.9 s, and 1.1 s remain
for all further hops. A block with two slots of votes leaves after 3.7 s, when the voters have already decided without
it. If that block is late as well, its slot is lost, and the next block is no smaller.

This is a problem of sending whole objects, not of capacity. One copy of the largest block needs only 0.93 s. Chunks
let Bob send different parts to different peers, and each peer can forward a part before it has the rest (Section 34.1).

**The payload has the same shape.** Its median at 200 million gas is 1.06 MB. Kiraly estimates that somebody who pays
for it can fill one with about 5.6 MB that compression cannot shrink. This is his own estimate, and "no EIP states it".
It needs no post-quantum signature, so every design faces it. With the largest payload the Orbit floor is 7.2 MB, and
with the largest block as well 9.0 MB, more than three times the usual slot.

### 36.11.4 What the simulations found

**A usual slot.** Kiraly ran PQ Orbit in the network of Section 36.8.10: 1,000 nodes in five tiers, a publisher with 10
Gbit/s, four slots in a row. The block has one slot of signatures. Table 36.24 shows the slowest tier.

Table 36.24 - PQ Orbit at 50/25 Mbit/s: how many of 100 home nodes had the object in time, in slots 1 / 2 / 3 / 4
(range over three seeds; Kiraly, 23 December 2026, Tables 17a and 17b)

| Object and deadline | Gossipsub | Gossipsub-Plus | SEACAST |
|---|---|---|---|
| Block of 0.59 MB, 3 s | 87-93 / 23-26 / 9-13 / 7-10 | 99-100 / 100 / 100 / 100 | 100 in every slot |
| Payload of 1.05 MB, 6 s | 19-29 / 2-5 / 0 / 0 | 99-100 / 100 / 100 / 100 | 100 in every slot |
| Payload of 1.68 MB, 6 s | 7-12 / 0-1 / 0 / 0 | 91-94 / 91-98 / 94-97 / 93-96 | 100 in every slot |
| Payload of 5.6 MB, 6 s | 0 in every slot | 1-6 / 0 / 0 / 0 | 100 in every slot |
| Payload of 1.68 MB from a home builder, 6 s | 0 in every slot | 0 in every slot | 100 in every slot |
| Received per slot, median node, payload of 1.05 MB | 69-75 MB | 24-27 MB | 8-9 MB |

The first line is the important one. The design has no aggregates and few votes, and still plain gossipsub loses the
slowest home nodes from the second slot on. The last line says why. The floor is 2.7 MB, and gossipsub brings about 70:
nodes request the same large message from every peer that announces it. The copies fill the downlink, and the
leftovers of one slot delay the next. **Gossipsub-Plus** changes no message. It asks one announcer at a time and
spreads its announcements. That is enough for the usual slot. In these runs its nodes also used the 12 s drop of Section
36.8.10: at the end of the slot they stop sending and accepting its votes and payload timeliness votes. One run without
this rule (one seed, payload of 1 MiB) met every deadline too.

**The specifications of 26 December.** Three days later Kiraly published the request rules as a specification,
Gossipsub-Plus, and a second one, **Gossipsub-PushPull**, in which a node pushes a message to at most two mesh peers and
announces it to the rest at once (network-specs #345 and #346, open; explained in Chapter 20, Sections 20.7.6 and
20.7.7). Both texts report new runs of the same slot, with 128 columns, six random networks and no 12 s drop. One node
in ten receives no pushes and depends on requests. Counted over the last three of four slots, 99 % of the 50/25 nodes
had the block after 6.55 s with plain gossipsub, 2.73 s with Gossipsub-Plus and 2.42 s with push-pull for every message.
The deadline is 3 s. The median node of this tier received 74.6, 25.0 and 4.8 MB per slot. The floor for these nodes is
2.7 MB, so push-pull comes close to one copy of everything.

The new runs also test what the first ones left out, a **home proposer**. When a 50/25 node publishes the block of 0.59
MB, only 41 % of the votes are for it with plain gossipsub. With Gossipsub-Plus it is 98 %. Most of this gain comes from
one small rule: the proposer does not announce its own block while it is still pushing it. Without the rule, requests
for whole blocks come to the proposer and compete with its pushes, and only 5 % of the votes are for its block.
Push-pull is a little worse here than Gossipsub-Plus (93.7 against 98.6 % of the votes in time), because the block
reaches the fast voters one round trip per hop later.

**The block after missed slots** has its own simulations, by the same author. His draft EIP-8554, "Fast Beacon Block
Broadcast" (open pull request EIPs #12890, 10 December 2026), cuts the block into chunks of 16 KiB that travel on the
existing gossipsub topic. A second draft, EIP-8577, "Bitmap-Based Chunk Broadcast" (EIPs #13020, 23 December), adds
bitmaps, with which nodes tell each other which chunks they hold. It names Waggle (Chapter 34) as its preferred
transport. Section 36.11.7 explains both. The runs use the five tiers of Table 36.24 with three slots in a row, a
payload of 1 MiB, 128 columns and 256 votes beside the block. Table 36.25 has the results.

Table 36.25 - Largest block that reached 99 % of 1,000 nodes within 3 s in all nine simulated slots, by proposer
(tested: 0.58, 1.16, 1.74 and 2.32 MB of signatures; EIP-8554 and EIP-8577)

| Way to send the block | Home, 25 Mbit/s up | Server, 500 Mbit/s | Data centre, 10 Gbit/s |
|---|---:|---:|---:|
| Whole, gossipsub defaults | none (only 0.58 MB run) | none | none |
| Whole, requested from one peer at a time | none | 0.58 MB | 0.58 MB |
| Chunks to the whole mesh | 1.16 MB | 1.16 MB | 1.16 MB |
| Chunks as EIP-8554 recommends: push to two peers, announce to the rest | 1.16 MB | 1.74 MB | 1.74 MB |
| Chunks with bitmaps (EIP-8577) | 2.32 MB | 2.32 MB | 2.32 MB |

Read three things from it. Better requests alone make the usual block safe from a server, but not from a home
proposer. (The simulation notes do not mention the later rule of Gossipsub-Plus for the proposer.) Chunks on gossipsub
carry the block after one missed slot from everybody, if nodes also accept more control messages. The draft asks for
four times the largest number of chunks per block, and at least 512 per heartbeat; gossipsub's default is 10 `IHAVE`s.
Only the bitmaps
carried the largest block from a home line, so, in the draft's words, "the need for this EIP depends on how many
signatures a block may hold".

> **Try it.** Suppose a proposer at 15 Mbit/s sends eight whole copies side by side. How large may the block be if all
> copies must be out after 3 s? Solve size × 8 copies × 8 bits / 15,000,000 = 3 s. The result is 0.70 MB: enough for one
> slot of signatures, not for two.

### 36.11.5 What nobody has tested

The runs of Table 36.24 and Table 36.25 come from one author, who also wrote the winning designs. The texts list the
limits openly:

- **No missed slots.** In the runs of Table 36.24 every block carried one slot of signatures. Those of Table 36.25 have
  larger blocks, but no slot is missed: every slot has a block of the same size, released on time.
- **Little misbehaviour.** "No simulated node misbehaved" (EIP-8554). Only the bitmaps were tested with bad peers: a
  fifth of the nodes offered chunks of the largest block and never sent any. From a home proposer, at least 792 of the
  799 other nodes still had the block in time in eight of nine slots, and none had it in the ninth. No proposer held
  chunks back.
- **No mixture.** All nodes run the same software: "We did not test a mix of upgraded and unmodified clients". An
  optional improvement will meet exactly that mixture.
- **Almost no CPU time.** Table 36.24 charges time only for checking votes and payload timeliness votes. Checking the
  block's signatures and the chunks, and coding, cost nothing.
- **One strong publisher.** In Table 36.24 a node with 10 Gbit/s publishes the block. The home builder was
  tested only for the payload.
- **No consequences.** The model does not say how validators vote when half of the home nodes lack the block.
- **The rest of the slot was improved too.** In all rows of Table 36.25 but the first, nodes also spread their gossip
  about the payload, the columns and the votes. With unchanged gossipsub for these messages, the bitmaps still brought
  the largest block to every node in the first slot. In the two slots after it, only 894 to 991 of 999 nodes had the
  block of a home proposer in time.
- **Only the signatures were cut into chunks**, and checking and rebuilding took no time. The first runs of the bitmaps
  used gossipsub's connections. Later runs over Waggle, with the rules as written, brought every block to every node
  within 3 s.

**The devnet that runs.** orb-devnet-0 started on 17 December 2026 with PQ Orbit active from its first slot. Its public
explorer, read on 23 December at epoch 1,486, shows the design working:

- 45,116 validators. The core has its full 7,168 members, with 61.09 % of the active stake; the orbit has its full
  1,024, with 1.12 %.
- All of the 98 completed epochs before it are finalized. The target votes had between 88.4 and 92.2 % of the attesting
  stake.
- The median epoch had 29 blocks in its 32 slots, the worst 22. So slots without a block are common there, and the next
  block has to carry the older votes too.

The number of votes per slot, 256, is the one planned for mainnet, although the devnet has far fewer validators. But the
devnet does not answer the question of this section. Its 40 to 53 nodes run on servers, so it says nothing about home
links, and nobody has published how long a block takes to reach the nodes. The explorer shows only when its own node had
each block. In the 42 latest slots of that moment four had no block, and the block after such a slot arrived 0.17 to
0.48 s into its slot, against 0.10 to 0.41 s for the others (our count). That is one observer on fast links.

**The devnet that is planned.** orb-devnet-1 has no launch date yet. Its specification says "orbit consensus on
gossipsub", with Izar at epoch 10, about 75,000 validators and 30 nodes. Fifteen of them are limited to 25-50 Mbit/s, so
it can test the slow end of Table 36.24. Thirty nodes cannot test the number of hops of mainnet.

### 36.11.6 What was decided

ACDC #194 scheduled PQ Orbit for Izar on 22 December 2026 and then discussed the network for seven minutes. Potuz
asked to "agree that we do not want to have P2P changes for broadcasting of the CL block", together with "a constraint
of the maximum size of that block" (01:17:55). D'Amato found this "most consistent with this being a fast path"
(01:18:20). Kamil Salakhiev proposed optional changes: chunks through partial messages, Waggle, or a block without the
signatures that the peers already hold (01:20:29). Mikhail Kalinin put the two together (01:21:39): "Let's just say
that we have the P2P stack as we have it today, and it's not gonna change. That's the worst case", but "I don't think
we should agree that we will not use them if we have them". Ben Edgington closed with "I think we're broadly in
agreement" (01:25:22). The maximum size of a block was left for later.

> **Design decision: a new broadcast for the block in Izar, or gossipsub as it is**
>
> - **The question.** The block of PQ Orbit is 0.59 MB in a usual slot and up to 2.33 MB after missed slots. Must the
>   network layer change before Izar?
> - **The options.** (a) No change: gossipsub, and block limits that it can carry. (b) Better rules without a new
>   message: Gossipsub-Plus, which each client can ship alone (ask one peer at a time, spread announcements), and
>   Gossipsub-PushPull, which needs a common switch (push to two peers, announce to the rest). (c) Chunks on the
>   existing topic (EIP-8554); its commitment to the chunks is a field of the block, so it needs a fork. (d) Chunks with
>   bitmaps, preferably on Waggle (EIP-8577). (e) A block that names the signatures instead of repeating them:
>   eight-byte references to 256 signatures take 2,048 bytes instead of 579,584 (Kiraly, "Rebuilding Ethereum blocks and
>   payloads from data the network already holds", 23 December). (f) Fewer signatures per block.
> - **The choice and the reason.** (a) is the base case, and (b) to (e) stay possible as options. PQ Orbit was chosen
>   because it needs little new code. A dependency on a new broadcast would give that up. Sending chunks "just to have
>   a bit of a larger set" is not worth it now, D'Amato wrote, although he "100%" wants chunks later (chat, 01:21:50).
> - **If we had chosen differently.** (c) and (d) carry larger blocks in simulation, but every client must implement
>   them before the fork, and a mistake would delay the switch to post-quantum signatures. (e) saves the most. Its hard
>   case is a missing vote: "this requires Pollinate so that nodes can fetch attestations that are missing when the
>   block is received" (Daniel Knopik, chat of P2P call #13, 01:34:56). Also, XMSS signatures are not unique, so a
>   reference must name the exact bytes. (f) is free for the network, but with fewer votes per block the chain
>   finalises less easily after missed slots.
> - **Status.** (a): Scheduled for Izar. (b): Proposed, two experimental drafts of 26 December (network-specs #345 and
>   #346); Gossipsub-Plus is each client's own choice. (c) and (d): Proposed. (e): Idea. (f): the specification says
>   1,024 signatures; a lower limit is under discussion.

Our reading: the choice fits the evidence for the votes and is a bet for the block. The simulations say that gossipsub
with its present request rules leaves the slowest home nodes behind in a *usual* slot, and takes most votes away from a
home proposer. The cheapest answer, Gossipsub-Plus, needs no fork and no agreement, so it can come as soon as a devnet
shows the problem. The open question is the block after missed slots. No published run with whole blocks on gossipsub
brought one to 99 % of the nodes in time, and a calm devnet will not show the problem. Somebody must stop proposers on
purpose and measure the next block.

### 36.11.7 The block in chunks: EIP-8554 and EIP-8577

A gossipsub node forwards a message only when it holds and has checked all of it. For a block of 0.59 MB that wait
repeats at every hop. The repair is to cut the block into **chunks** that a node can check one by one, so that it
forwards the first chunk while the others are still on their way. Two drafts by Csaba Kiraly do this. **EIP-8554**
("Fast Beacon Block Broadcast") defines the chunks and sends them over gossipsub. **EIP-8577** ("Bitmap-Based Chunk
Broadcast") keeps the chunks and replaces the way in which nodes exchange them. We read both at their state of 26
December 2026 (commits `9b87332` and `ff0ad06`).

**What is cut.** The proposer serialises the block body and cuts it into consecutive slices of 16,384 bytes; the last
one can be shorter. The hashes of the chunks are the leaves of a Merkle tree with room for 2,048 chunks, so the proof
of one chunk has 11 hashes. The root of this tree and three numbers form the **descriptor** (`BlockChunksDescriptor`):
the scheme (how the body was cut), the number of chunks, their size, and `chunks_root`. The descriptor becomes a new
last field of the body, `body_chunks`. A descriptor cannot commit to itself, so the chunks carry the body with this
field set to its default value, and the receiver puts the real descriptor back. The proposer signs the block as always,
and this one signature now covers every chunk.

**What travels.** The topic `beacon_block` no longer carries a whole block. It carries two kinds of message, and the
first byte tells them apart (sizes before compression, our arithmetic from the EIP's types):

```text
0x01  BlockChunksHeader
        block header 112 + signature 2,264                    2,376 B
        descriptor 1 + 8 + 8 + 32                                49 B
        proof that the body contains it, 8 x 32                 256 B
        with the first byte                                   2,682 B
0x02  BlockChunk
        block_root 32 + index 2 + offset 4 + proof 11 x 32      390 B
        chunk                                         up to  16,384 B
        with the first byte                           up to  16,775 B
```

**What a node checks.**

1. **The header message.** Is it the first for this slot and proposer? Is the parent block known and valid? Does the
   proof lead from the descriptor to the body root in the block header? Is the signature valid, and is it the right
   proposer? Is the number of chunks within the limit of the fork? If so, the node forwards the header to its whole
   mesh before it sends any chunk.
2. **Each chunk.** Is the index below the number of chunks, is the length right, and do the 11 hashes lead to
   `chunks_root`? If so, the node stores the chunk and forwards it at once. A chunk that arrives while the node still
   checks the header waits in a bounded buffer.
3. **The block.** With all chunks, the node rebuilds the body, compares its root with the signed header, and runs the
   checks that need the body, such as the number of signatures. If one fails, the block has **failed**: the node stops
   forwarding its chunks, but it does not punish the peers that sent them, because they could not know.

Table 36.26 - The usual and the largest block in chunks (our arithmetic; the largest one is the usual block plus 768
signatures, and the few hundred bytes of each further attestation are left out)

| | 256 votes | 1,024 votes |
|---|---:|---:|
| Signed block | 587,029 B | 2,325,781 B |
| Body with the descriptor | 584,726 B | 2,323,478 B |
| Chunks | 36, the last of 11,286 B | 142, the last of 13,334 B |
| One copy: header message and all chunks | 601,484 B (+2.5 %) | 2,381,682 B (+2.4 %) |
| Two copies of every chunk at 25 Mbit/s | 0.38 s | 1.5 s |
| For comparison: eight whole blocks at 25 Mbit/s | 1.5 s | 6.0 s |
| A bitmap with one bit per chunk | 5 B | 18 B |

The larger gain is not in the table. Suppose Alice proposes from a home line with 25 Mbit/s up. Her first chunk leaves
after 5.4 ms, and Carol can forward it when it arrives. A whole block reaches Carol complete only after 1.5 s.

**EIP-8554: push two, announce the rest.** By default gossipsub would push every chunk to the whole mesh, and the
median home node then received 8 to 12 copies of the block. So the EIP recommends other rules. A node pushes a new
chunk to two random mesh peers, or to fewer if some already sent an `IDONTWANT` for it. It announces the chunk to its
other mesh peers at once with an `IHAVE`. A peer that lacks the chunk asks one announcer with an `IWANT`, and another
one after 200 ms. (Gossipsub-PushPull, Section 20.7.7, applies the same idea to whole messages.) The messages are those
of gossipsub v1.2, but the libraries need changes to use them this way. They must also accept more of them: four times
the largest number of chunks that a block may have, and at least 512 per heartbeat.

Figure 36.3 - One chunk under EIP-8554, from the proposer to a peer that has to ask

```mermaid
sequenceDiagram
    participant A as Alice<br/>(proposer, home line)
    participant C as Carol<br/>(relay)
    participant B as Bob<br/>(relay)
    A->>C: BlockChunksHeader (2,682 B)
    Note over C: checks proof, signature<br/>and proposer
    C->>B: BlockChunksHeader (to the whole mesh)
    A->>C: BlockChunk 5 (16,775 B)
    Note over C: checks index, length, 11 hashes,<br/>pushes to two other peers
    C->>B: IHAVE chunk 5 (at once)
    B-->>C: IWANT chunk 5
    C-->>B: BlockChunk 5
    Note over B: holds all 36: rebuilds the body,<br/>compares the root, checks the block
```

Solid arrows are sent unasked, dashed arrows belong to a request. Bob gets chunk 5 one round trip later than the two
peers to which Carol pushed it, but he gets it once.

**EIP-8577: bitmaps.** The header, the chunks and their checks stay. The gossipsub topic is replaced by a topic of
another transport, preferably Waggle (Chapter 34). A node no longer names chunks one by one. Its message `Have` holds
one bit per chunk, so 5 bytes describe everything that it holds of a usual block. A `Have` is either a **holding**,
which tells the peer not to send these chunks, or an **offer**, which invites the peer to request them. A `Want`
requests chunks. Two nodes form a **push relation** with messages like gossipsub's `GRAFT` and `PRUNE`. A node must push
or offer each new chunk to every relation peer that lacks it. Which of the two is its own choice, and the EIP gives an
example schedule:

- A node has about 8 relation peers. It pushes a chunk until 4 of them hold it, or 6 if its uplink has at least 500
  Mbit/s. It offers the chunk to the others.
- The proposer pushes each chunk to 2 peers, and the first copy of every chunk goes before the second copy of any.
- A node keeps only as many chunks in flight as its uplink sends in 132 ms, 26 chunks at 25 Mbit/s. The others wait in
  its own queue. There it can still drop a chunk that the peer has received from somebody else, and it sends first the
  chunk that the fewest peers hold.

Table 36.27 - Blocks from a home proposer: time until 99 % of the nodes had the block (range over nine slots), and
copies received by the median home node, over all proposers (simulations in the assets of the two EIPs)

| Signatures in the block | EIP-8554 | EIP-8577, first runs | EIP-8577, rules as written, over Waggle |
|---|---:|---:|---:|
| 256 (0.58 MB) | 0.97-1.20 s | 0.74-0.83 s | 0.70-0.83 s |
| 512 (1.16 MB) | 1.33-2.98 s | 1.05-1.23 s | 0.96-1.23 s |
| 768 (1.74 MB) | 1.93-5.20 s | 1.73-2.22 s | 1.54-2.03 s |
| 1,024 (2.32 MB) | 2.98-5.43 s | 2.31-2.63 s | 1.87-2.29 s |
| Copies received | 1.3-3.4 | 1.8-4.0 | 2.1-4.8 |

The bitmaps make large blocks from slow links reliable. They do not save bytes. The author adds that the values were
not tuned, and that "what each of its rules contributes to the results is not known". Section 36.11.5 lists the other
limits of these runs.

**A coded variant.** Clients may also support Reed-Solomon chunks, one parity chunk per data chunk. Any half of the set
then rebuilds the block: 36 of 72 in a usual slot, 142 of 284 for the largest block. The EIP says that coding "showed no
gain at the simulated sizes", and it was not simulated with the push to two peers.

**What the chunks cost.** The block gets a new field and the topic new messages, so all clients must change at one
fork. EIP-8577 adds a second protocol to every client. There is also a new kind of waste. Today a node checks a block
before it forwards it. A chunk is forwarded before anybody can check the block, so a proposer can make the network
carry one full set of chunks per slot that rebuilds no valid block, and no peer can be blamed for it. WOOF has the same
gap (Section 34.6.4). A limit on the size of a body, set by each fork, bounds the damage.

> **Design decision: the commitment to the chunks is a field of the block body**
>
> - **The question.** A relay can check a single chunk only against something that the proposer signed, and the proposer
>   signs only the block. Where does the root of the chunks go?
> - **The options.** (a) A descriptor in the block body, with a Merkle proof in the header message. (b) The root of the
>   descriptor in the beacon block header. (c) A second signature, over the descriptor. (d) No new field: each chunk
>   is a slice of the block's own SSZ tree, with a proof to the block root. (e) A header message that is the block
>   with its large fields replaced by their roots.
> - **The choice and the reason.** (a), proposed by Csaba Kiraly. It works for a block with many signatures and for one
>   with a single large proof, and parity chunks fit under the same root. Consensus does not check the descriptor, so a
>   new way to cut the block needs no fork: "one byte per block names the scheme, and clients can add schemes in
>   ordinary releases".
> - **If we had chosen differently.** (b) saves 224 bytes per header message, but proposer slashings, light clients, the
>   state and the Beacon API share the type of the block header, and each would need a new type per fork. (c) costs
>   2,264 bytes more per block and one more one-time leaf of the proposer's key. (d) suits a block with one large list;
>   the signatures of PQ Orbit lie in several lists, and parity chunks would have no proof. (e) lets a node check the
>   small fields before any chunk arrives, but each fork would have to name its large fields. The price of (a): a valid
>   block with a wrong descriptor spreads only by request.
> - **Status.** Proposed, in two open pull requests (EIPs #12890 and #13020). In no fork.

EIP-8577 itself says when it is needed. With "two slots' signatures or fewer", the rules of EIP-8554 "carried the block
in every simulated slot". So in this model a limit of 512 signatures per block would make the bitmaps unnecessary. The
margin is thin, though: from a home proposer the slowest of the nine slots took 2.98 s of the 3 s.

## 36.12 What is decided and what is open

Decided, as far as public sources show on 28 December 2026:

- **For Izar, the first post-quantum fork:** PQ Orbit, with 256 whole votes per slot on one gossipsub topic and no
  aggregates (Scheduled, 22 December). The network protocol of today is the base case, and improvements are optional
  (Section 36.11.6). The scheme behind the 2,264-byte signature is under audit.
- **For the proofs of a later fork:** on P2P networking call #12 (2 December) nobody objected to carrying them on a new
  protocol over Waggle instead of gossipsub. The protocol is WOOF, EIP-8529. It ran on two devnets in December and is
  planned for pq-devnet-5 (Section 36.8.9). This is a decision for devnets. Kamil Salakhiev said on that call: "It's not
  for mainnet, definitely".
- **For PQ-DC's networking:** Yann Vonlanthen decided on 3 December for rounds of 32 slots coupled to the slot,
  64 vote subnets and 4 aggregation subnets (Section 36.9). These are design decisions, not specification text.

Not decided: whether PQ-Gasper or PQ-DC follows PQ Orbit, and when.

Established in simulation, under the stated assumptions:

- Gossipsub with today's client parameters does not deliver one PQ-Gasper subnet of about 1,600 signatures to home
  nodes on EIP-7870 links in time. It does deliver about 300 per subnet to every class.
- The cause is the home node's own uplink: forwarding fills it, ACKs and control messages wait behind data, senders'
  TCP times out and their queued forwards expire.
- A node needs about 100/75-100 Mbit/s on a line with almost no loss to carry one subnet in the model, and loss on the
  access line matters more than speed.
- Home nodes that do not relay do much better, and 1 Gbit nodes carry a full subnet.
- In a usual slot of PQ Orbit, gossipsub with Prysm's settings brings the block and the payload to most 50/25 nodes too
  late from the second slot on. Asking one peer at a time repairs this for a payload of 1 MiB. It also lets a home node
  propose the block: 98 % of the votes are then for it, against 41 %.

Open:

1. **Is the model right?** No independent reproduction exists, and the node crawl behind it is not public. The
   strongest open assumptions are the 36 % share of 1 Gbit nodes, the loss of real home lines, and the queue behaviour
   of clients that do not use rust-libp2p.
2. **The specification's clock.** No study yet uses the votes at 3 s and the staggered cutoffs of 4.8 to 6.6 s.
3. **How many fast nodes mainnet has**, and how many subnets each can carry. The leaf avenue depends on it.
4. **Whether a lower mesh degree on weak nodes is safe** against eclipse and splits; a security review is pending.
5. **Whether a new broadcast is enough for the votes of all validators.** The first vote runs of Pollinate, the
   paced pull and SEACAST (Section 36.8.10) have 100 to 2,048 nodes and are partly written by agents.
   Under full slot load the strawman's runs failed for every class. SEACAST carried a whole slot, in runs by its own
   author. So did, almost, Gossipsub-Plus with a rule that drops old messages, but almost no home node relayed votes in
   those runs.
6. **The block of PQ Orbit after missed slots**: how many signatures a block may hold, and how a block of 1.2 to 2.3 MB
   leaves a home line (Section 36.11.3).
7. **Aggregation and proofs at mainnet's size.** The devnets had 65,536 validators, at most 34 proofs in a slot instead
   of 64, and mostly fast machines (Section 36.8.9). The simulations of proofs ran without votes in the same slot.
8. **PQ-DC's own vote transport**, including whether 512 head votes of 3,633 bytes (1.86 MB per slot) fit the critical
   path, and the aggregation topics that EIP-8453 leaves unspecified ("Specify this topic"). There are two
   agent-written proposals: the Weave draft (Section 36.3.1), on gossip topics, and the strawman of 4 December, with 4
   aggregation subnets and a global topic (Section 36.9). Whether Yann Vonlanthen accepts the agents' parts of the
   strawman is open.

Return to the question of Section 36.1. A specification could not tell whether the network carries post-quantum votes.
The simulations now say: not the votes of all validators in the simplest form, and they say why. The reason is not the
size of a signature or the speed of a CPU. It is that gossip asks every member to upload several copies of everything,
in a burst, over the slowest direction of a home line, through a transport that punishes queues. Every way out either
asks home nodes to upload less, gives the network fewer bytes, or changes who receives what. Each has a price in
security, in proving, in staking rules or in new code. Izar takes the second way: it gives the network fewer bytes,
and pays in the stake that votes.

The study also leaves a new problem in plain view: votes are not the only thing that elliptic curves protect on the
wire. The peers that carry them identify themselves with secp256k1 keys and encrypt their connections with elliptic-
curve key agreement. Chapter 37 first compares all the candidates for the broadcast layer. Chapter 38 (Secure channels
and node identity after elliptic curves) then asks what replaces those keys.

## Summary

- The first large simulation of post-quantum votes on gossipsub (dc-networking, Shadow, 2,048 nodes, published 24-25
  November 2026) found that one PQ-Gasper subnet of about 1,600 signatures of 2,404 bytes is "four to five times what
  home nodes can carry": in the worst slot only 23 % of 50/15 nodes and 53 % of 50/25 nodes held every signature at
  the deadline.
- Every link class passed at 300 signatures per subnet per slot; home classes began to fail when the subnet took about
  half of their uplink over the 4-second window, because the load arrives as a burst that overfills the uplink in the
  first second.
- The cause is the home node's own uplink, not its downlink: forwarding fills it, its ACKs and `IWANT`s wait behind its
  forwards, senders' TCP connections time out, and rust-libp2p drops forwards that wait more than 1 second.
- More fast nodes, a cleaner network, smaller signatures, a smaller network or TCP without slow start after idle each
  move the margin; none rescues the full load, because none reduces the home node's own forwarding duty.
- In the model a node needs about 100 Mbit/s down and 75 to 100 up to carry one subnet, on a line with at most about
  0.01 % loss; with the modelled home-line loss no tested speed passed, which the authors consider harsher than real
  lines.
- The study's model differs from the PQ-Gasper draft: votes at 4.0-4.5 s and a deadline at 8.0 s
  instead of 3 s and staggered cutoffs at 4.8-6.6 s, and bundles instead of single attestations.
- The ways out either shrink the subnet (about 80 subnets or about 150,000 validators, at the price of proofs or of
  staking rules), stop home nodes from relaying (at the price of a thinner backbone), deliver votes directly to
  aggregators (at the price of privacy and connections), or replace the broadcast (at the price of a new stack whose
  vote performance is not yet shown).
- The study counts 2,404 bytes per vote, and a whole vote of the current draft (15 December 2026, 2,264-byte signature,
  under audit) is 2,408 bytes. So the study's result applies to the current draft without scaling: 3.7 MB per subnet
  per slot, five times the 0.72 MB that every class passed.
- PQ Orbit, the design scheduled for Izar, has one vote subnet with 256 votes, 0.62 MB per slot. This is below the
  boundary of the study (our extrapolation). A node must receive at least 2.70 MB per slot, against 9.47 MB with
  PQ-Gasper and 1.26 MB today.
- Its hard part is the block, which repeats the signatures: 0.59 MB in a usual slot and up to 2.33 MB after missed
  slots, due within 3 s. In simulation, gossipsub with Prysm's settings brought the usual block to 7 to 26 of 100 slow
  home nodes in time from the second slot on; Gossipsub-Plus and SEACAST brought it to all. In later runs a push-pull
  variant of gossipsub needed 4.8 MB per slot at such a node, against 25.0 MB with Gossipsub-Plus and 74.6 MB with plain
  gossipsub. Blocks after missed slots needed chunks.
- For Izar the developers keep gossipsub as the base case and allow optional improvements (ACDC #194, 22 December 2026).
  The maximum size of a block is still open.
- No broadcast can go below one copy per node: 7.7 Mbit/s for one subnet, half of a 15 Mbit/s uplink. A design helps
  home nodes only if they upload less than they receive.
- A vote takes two packets of 1,500 bytes, or three on paths of 1,280 bytes. Two notes found no cliff at the packet
  size; volume decides.
- By our extrapolation PQ-DC's 512 head votes, 3,633 bytes each with their VRF proofs and 1.86 MB per slot, also lie
  above the home boundary on gossipsub.
  Its finality votes face "the same per-subnet limit", so both drafts need a better vote transport; PQ-DC needs it
  for fewer votes under a short deadline.
- The PQ-DC strawman of 3 and 4 December 2026 has rounds of 32 slots, 64 vote subnets and 4 aggregation subnets (Yann
  Vonlanthen's decisions) and agent proposals for the rest; 31,250 votes per slot, finality after about 774 s.
- The first vote runs of announce and request (Pollinate, 100 and 200 nodes; the strawman's paced pull, 2,048 nodes,
  agent-written) delivered about one copy per vote where gossipsub needed four or more; under full slot load the
  strawman's runs failed for every class.
- For the aggregate proofs, one simulator (leansim, 3,713 hosts, 200 kB proofs, one author) compared designs: pieces
  on Waggle (WOOF) sent 1.8 to 1.9 times one copy and gave the only full coverage by 4 s in every run; announce and
  pull sent 1.02 times one copy and was fastest with four proofs per committee; the whole proof on gossipsub sent 6.3
  to 6.8 times one copy. SEACAST trailed WOOF untuned and was removed from the runs on 1 December.
- For Bob's 20 Mbit/s uplink, the average bytes of four proofs per committee mean about 34 s of uplink on gossipsub,
  9.5 s with WOOF and 5.2 s with announce and pull; the runs had no loss, no adversary and no votes in the same slot.
- WOOF became EIP-8529, a segmented announce and pull without relay pushes. On three devnets on the same machines (8 to
  12 December) it was the safest of three transports for slow nodes with 16 committees: 6.9 s at the 95th percentile,
  against 12.3 s with gossipsub and more than 24 s for WOOF with its earlier push phase.
  Kiraly's runs found it two to three times slower with 20 % withholders or liars than his erasure-coded SW-Pull+2.
- Whether PQ-Gasper or PQ-DC follows PQ Orbit is open.

## Check yourself

1. The study counts 3.84 MB per subnet per slot, and Chapter 31 counts 3.7 MB. Name the differences in the inputs.
   Why does the study describe the current votes well, although it used another signature size?
2. Compute how long Bob's node in Lisbon (20 Mbit/s up) needs to forward three copies of one PQ-Gasper subnet. Compare
   with the study's window.
3. In the run with 80 % of the hosts on 1 Gbit, the home nodes did not improve in the worst slot. Why not, when their
   peers were faster?
4. Why does a home node whose uplink is full *receive* fewer signatures, although its downlink is half idle? Name
   three links of the chain.
5. In the diagnostic run, leaves missed about 2 % of signatures. Their uplinks were idle. What explains their misses?
6. The `pq` branch moved vote inclusion to two slots later. Which deadline does this relax, and which does it not?
7. A colleague proposes Waggle with EIP-8334 as written to fix the home-node problem. Using the study's mechanisms
   and the parameters of the binding, what would you ask before agreeing?
8. Show that a broadcast with no duplicates at all, in which each node uploads as much as it receives, still puts a
   50/15 node at the line where gossipsub began to fail. What must a design do to go below it?
9. Place PQ-DC's 512 head votes on Table 36.4, first with their 2,264-byte signatures only, then as whole messages of
   3,633 bytes with the VRF proof. What would you conclude, and what three differences limit the conclusion?
10. In Table 36.14, announce and pull sends 13.1 MB per host with four proofs per committee, and WOOF 23.7 MB. Compute
    the multiple of one copy for each, and explain where WOOF's extra bytes go, using the report's overhead figures.
11. Announce and pull gets faster with more proofs per committee, and WOOF gets slower. Give the report's explanation
    for each, and say which of the two explanations was measured.
12. A colleague reads Table 36.14 and concludes that SEACAST is slower than WOOF and should be dropped. List four
    reasons from Section 36.8.9 why the table does not support that conclusion.
13. Suppose a later draft had a 1,200-byte signature. Recompute the floor of Section 36.2.4 with whole votes: one copy
    of 1,600 votes in 4 seconds, as a share of a 15 Mbit/s uplink, for today's 2,408-byte votes and for the smaller
    ones. Does a perfect broadcast then leave a 50/15 node below the half-uplink line? Why does this not mean that the
    1,600-vote subnet would pass on gossipsub?
14. PQ Orbit publishes 0.62 MB of votes per slot on a topic that every node joins, and then sends almost the same bytes
    again. Where do they go the second time? Why is the second copy the harder one for the network, although it is
    smaller than the first?
15. Two slots in a row had no block. Alice proposes the next block from a home line with 25 Mbit/s up. How large can her
    block be? Use Table 36.23 and Table 36.25: does it arrive in time as a whole message, with EIP-8554, and with
    bitmaps?
16. A colleague says: "Orbit's receive floor is 2.7 MB in a slot of 12 s. That is 1.8 Mbit/s, so a line of 50/25 Mbit/s
    has no problem." Give two reasons why Table 36.24 shows the opposite.

### Answers

1. The study uses 800,000 validators instead of 786,795, so about 1,600 instead of 1,537 votes per subnet. It counts
   only a signature of 2,404 bytes, the size of November; Chapter 31 counts the whole `SingleAttestation` of 144 +
   2,264 = 2,408 bytes. Its longer signature almost equals the vote data that it leaves out, so the bytes per vote agree
   and only the count differs: 1,600 × 2,404 ≈ 3.85 MB against 1,537 × 2,408 ≈ 3.70 MB, 4 %.
2. One copy: 3,846,400 × 8 / 20,000,000 ≈ 1.54 s. Three copies: about 4.6 s, more than the 3.5-4 s window, and the
   votes arrive mostly in the first second.
3. A home node's upload is set by its own mesh duty: it still forwards every new message to its own 5 to 8 mesh peers.
   Faster peers delivered more to it (40 % fewer missing signatures), but its uplink stayed above capacity, and the
   first second got worse (163 % instead of 145 % for 50/15).
4. Its ACKs leave through the full uplink behind its forwards, so senders see long round-trip times and TCP timeouts
   and shrink their windows; the senders' gossipsub queues to it back up, and forwards that wait more than 1 s are
   dropped; its `IWANT` requests wait in the same send queue as its forwards, so repair is late. Scoring then prunes
   peers from its mesh.
5. Their senders' queues. Home senders whose own uplinks were full reached the leaves with 2.5 to 3.4 timeouts per
   1,000 packets, and queued forwards still expired. The authors call this "the smaller part".
6. It gives aggregates and the final merge until the start of slot N+2. It does not change the vote window: the
   aggregators' cutoffs remain at 4.8 to 6.6 s of slot N, and fork choice still wants the votes before block N+1.
7. Whether a home node would upload less than with gossipsub: the binding pushes each new vote to 8 random peers,
   the same fan-out as a degree-8 mesh. Whether control messages get their own stream or priority. Whether the push
   factor would be lowered on weak nodes, and with what effect on resilience. And whether anyone has simulated it with
   post-quantum votes, home links and loss; by 2 December 2026 nobody had published that (the leansim runs of Section
   36.8.9 concern proofs, not votes). The first vote runs on Waggle used Pollinate, not the EIP-8334
   binding, on 100 and 200 nodes with no loss stated (Section 36.8.10).
8. One copy of 3,846,400 bytes in 4 s is about 7.7 Mbit/s, which is 51 % of a 15 Mbit/s uplink; the 50/15 class passed
   at 46 % and failed at 56 % in the study. To go below, home nodes must upload less than they receive, so that fast
   nodes carry more of the upload (leaves, a lower degree on weak nodes, a push degree that grows with the uplink, or
   direct delivery).
9. Signatures only: 512 × 2,264 bytes ≈ 1.16 MB, between the 400 row, where 50/15 already fails, and the 600 row, where
   both home classes fail. Whole messages: 512 × 3,633 bytes ≈ 1.86 MB, almost the 800 row (1.92 MB), where both home
   classes fail clearly. If every node relayed head votes on gossipsub, many home nodes would miss votes in the worst
   slot. The limits: the
   head-vote topic is global, its messages are single votes and not bundles, and head votes expire after one slot,
   so lateness means loss. The study simulated none of this.
10. One copy of 64 proofs is 12.80 MB per host. Announce and pull: 13.1 / 12.80 ≈ 1.02. WOOF: 23.7 / 12.80 ≈ 1.85. Per
    proof of 200 kB, WOOF sends about 171 kB more than one copy, against 5 kB for announce and pull. Part of it is fixed
    by the design: a 192-byte path on every 3,125-byte piece (6.1 %) and the 2,400-byte signature, which rides on some
    pieces and makes up 7.6 to 9.1 % of the bytes. By our rough estimate these two are about 50 kB of the 171 kB. The
    rest is duplicate pieces (probably from the pushes, which go out before the receivers can say what they hold),
    framing and the inventory messages every 50 ms. The report does not split the rest further. Announce and pull has
    almost no duplicates because a host fetches each proof once, from one peer.
11. Announce and pull: "probably because a host needs only one proof per committee and more producers put one
    closer"; the report adds "we did not measure hop counts". For WOOF the report gives no cause. A plausible reading
    (ours): a WOOF host fetches the pieces of every proof, so with four producers per committee it moves four times
    the bytes (5.8 to 23.7 MB) although it needs only one proof per committee; the WOOF draft lists this as an open
    question: "Nodes fetch every aggregate, although a proposer includes one per committee." Neither explanation was
    measured.
12. Any four of these: SEACAST ran with reference constants sized for 1 MiB, and "nothing was tuned for 200 kB
    proofs"; the implementation left out the guard, scoring and group expiry, and its queue never refused; the runs
    had no loss and no withholding producers, the case that its erasure coding is for; the harness belongs to the
    author of a competing design, and nobody has reproduced the runs; the tables show only the second, warm round;
    SEACAST was removed with no reason given, and pull request #3, which questions the set-up, is open.
    The table shows how one untuned implementation did on one network, not how SEACAST does.
13. Today: 1,600 × 2,408 = 3,852,800 bytes; × 8 / 4 s ≈ 7.7 Mbit/s, 51 % of 15 Mbit/s. With 1,200-byte signatures a
    vote is 144 + 1,200 = 1,344 bytes: 1,600 × 1,344 = 2,150,400 bytes ≈ 4.3 Mbit/s, 29 %, below the half-uplink line
    (the 50/15 class passed at 46 %). But the line was observed for gossipsub, which sends several copies; blocks,
    proofs and head votes share the uplink; and 2.15 MB is still more than the 1.92 MB proxy that failed both home
    classes on gossipsub (Section 36.5.2). The floor says what is possible, not what a protocol achieves.
14. Into the next beacon block, which contains the 256 signatures (579,584 bytes). The votes start at 256 different
    machines and are 256 small messages, so many uplinks work in parallel, and one late vote costs one vote. The block
    starts at one uplink, is one message that a peer must receive completely before it forwards it, and is due within
    3 s. If it is late, the whole slot suffers.
15. Three slots of votes wait: 768 signatures, about 1.75 MB. As a whole message, eight copies need 4.5 s at 25 Mbit/s,
    so it is too late before the first peer can forward it. With EIP-8554 the home proposer was reliable up to 1.16 MB
    in simulation, so 1.74 MB is not safe (two of nine slots had no node with the block in time). With bitmaps 2.32 MB
    passed in all nine slots. Alice may also include fewer votes: the limit is a maximum, not a duty.
16. The floor counts one copy, and gossipsub brought about 70 MB per slot to the median node of this tier, 26 times as
    much, which fills a 50 Mbit/s downlink. And the average hides the deadlines: the block has 3 s and the payload about
    5 s, and each hop must receive the whole object before it can send it on.

## Terms introduced

- **dc-networking** - the Ethereum Foundation repository that tracks the networking of decoupled consensus with
  post-quantum signatures, and that published the Shadow study of PQ-Gasper votes in November 2026.

- **Home staker** - a validator run on a home line; in the study, a home node with at least one validator, on the
  EIP-7870 attester link of 50/25 Mbit/s.
- **Link class** - a group of simulated hosts with the same link; in the study 50/15 Mbit/s (EIP-7870 full node),
  50/25 (EIP-7870 attester) and 1 Gbit/s (data centre).
- **EIP-7870** - a Living informational EIP with hardware and bandwidth recommendations for node operators: 50/15
  Mbit/s for a full node, 50/25 for an attester, 100/50 for a local block builder.
- **Pass rule** - the study's criterion: from slot 2, at least 99 % of each link class holds every signature at
  8.0 s in every slot, with no build-up of late first deliveries.
- **Realism layer** - the study's perturbations on top of the topology: city latencies, access-line delay and loss,
  jitter, NAT, churn and slow verification, calibrated against mainnet.
- **Upload handed to TCP** - the bytes a node writes to its sockets as a share of its uplink; above 100 % the socket
  buffers fill.
- **Half-uplink line** - the study's empirical observation that a home class begins to fail when the subnet takes
  about half of its uplink over the 4-second window.
- **Forward expiry** - rust-libp2p 0.49's rule that drops a forward which has waited 1 second in a peer's send queue
  (a publish after 5 seconds).
- **Leaf** - a node that receives a topic's messages but does not forward them; in the study, a diagnostic setting.
- **Two-tier mesh** - a design in which fast nodes form the forwarding mesh of a subnet and home nodes attach as
  leaves or publish only.
- **Slow start after idle** - Linux's rule that returns an idle TCP connection to a small congestion window after
  more than one retransmission timeout without traffic (`net.ipv4.tcp_slow_start_after_idle`).
- **Congestion window** - the amount of unacknowledged data a TCP sender may have in flight.
- **CoDel** - a queue management method that drops packets when their waiting time stays above a target (10 ms in the
  study) for an interval (100 ms).
- **TLP / RACK** - tail loss probe and recent-acknowledgement loss detection, Linux TCP mechanisms that detect lost
  packets at the end of a burst faster; missing in the simulated TCP.
- **WB-PQ** - a design in the dc-networking repository for direct delivery of votes to K = 16 stake-backed
  subscribers chosen by rendezvous hashing, with tree aggregation; named after the Wonderboom paper.
- **Rendezvous hashing** - choosing recipients for a key as the candidates with the highest hash of key and
  candidate, so that every party computes the same set without coordination.

- **PQ devnet-0** - the first devnet of the beacon-chain `pq` branch, in November 2026; small, and not a test
  of mainnet vote load.
- **leansim** - Kamil Salakhiev's simulator (Rust, QUIC, run under Shadow) that compared broadcast designs for
  post-quantum aggregate proofs on 3,713 hosts in November and December 2026.

- **MTU (maximum transmission unit)** - the largest packet a path carries without splitting it, 1,500 bytes on most
  paths; the **MTU budget** is the largest signature with which a vote still fits in one or two packets.
- **Announce and request** - a broadcast for many small messages in which nodes tell peers which messages they hold
  and peers request only those they lack; Pollinate and the paced pull are examples.
- **Pollinate** - Sukun Tarachandani's protocol for post-quantum votes on one Waggle topic: nodes send bitlists of the
  votes they hold to many peers, and peers pull the ones they lack (spec of 2 December 2026, human-reviewed; code
  written by an agent).
- **Paced pull ("Hum")** - the strawman's announce-and-request configuration: a node pushes its own votes to 2
  partners and pulls the rest within a download budget (5 Mbit/s on EIP-7870 nodes); proposed by agents.

- **Cohort** - the validators of a round that vote in a given slot: 31,250 at 1,000,000 validators and 32-slot rounds.
- **Aggregation subnet** - in the strawman, a topic on which leaf proofs travel to intermediate aggregators, who
  merge them; 4 of them.

- **One-copy multiple** - the bytes a node sends divided by one transfer of every object to every other node; a
  broadcast that delivers everything cannot go below 1.
- **Weave** - an agent-written draft (v0, 30 November 2026) in the dc-networking repository for proving, merging and
  carrying PQ-DC finality votes on gossip topics; not reviewed.
- **pq-devnet-2, -3, -4** (of the `pq` branch) - three devnets of 8 to 12 December 2026 on the same 189 machines, which
  carried the aggregate proofs on gossipsub, on WOOF with a push phase, and on WOOF with announce and pull; not the lean
  devnets of the same names.
- **orb-devnet-0, -1** - the devnets of PQ Orbit; the first runs since 17 December 2026 on servers, the second, with
  slow links, has no launch date yet.
- **Receive floor** - the bytes that a node must receive in a slot if every message on its topics reaches it exactly
  once; real traffic is a multiple of it.
- **Gossipsub-Plus** - Csaba Kiraly's request rules for gossipsub without a new message format: a node requests a
  missing message from one announcer at a time and spreads its announcements over the heartbeat; a draft specification
  since 26 December 2026.
- **Gossipsub-PushPull** - his second draft: a node pushes a message to at most two mesh peers and announces it to the
  rest at once.
- **EIP-8554** - "Fast Beacon Block Broadcast", a draft (open pull request EIPs #12890) that cuts the beacon block into
  chunks of 16 KiB on the existing gossipsub topic; a node pushes each chunk to at most two peers and announces it to
  the rest.
- **EIP-8577** - "Bitmap-Based Chunk Broadcast", a draft (open pull request EIPs #13020) that exchanges the chunks of
  EIP-8554 with bitmaps of held chunks, preferably over Waggle.
- **Chunk descriptor** - in EIP-8554, a new field of the block body with the way the body was cut, the number and the
  size of the chunks and the Merkle root over them; one proposer signature thus covers every chunk.

## Sources and further reading

- dc-networking repository: <https://github.com/ethereum/dc-networking> - commit `5254f1af` of 25 November 2026. Read
  `posts/pq-gasper-on-gossipsub.md` ("Can PQ Gasper run on gossipsub?") and `posts/pq-gasper-subnet-specs.md` ("What a
  node needs to carry one PQ Gasper subnet") first, both drafts of 24 November; then the full reports in
  `research/pq-gasper/gossipsub/results/` (`pq-gasper-one-subnet.md`, `pq-gasper-subnet-specs.md`,
  `realism-calibration.md`). `posts/pq-gasper-avenues.md` lists the avenues; `posts/pq-gasper-builders.md` explores
  aggregation by builders. Local copies: `sources/raw/dc-networking/`. The repository's later state, commit `2736814`
  of 30 November 2026, adds `properties/` and the agent-written `research/pq-aggregation/` with the Weave draft:
  <https://github.com/ethereum/dc-networking/blob/2736814/research/pq-aggregation/weave/draft-v0.md>. Copies:
  `sources/raw/broadcast-choice/dc-networking-2736814-*.md`.
- PQ-Gasper specification: <https://github.com/ethereum/consensus-specs/tree/pq/specs/_features/pq> - state described
  here: the branch head `4aa9b2e` of 15 December 2026; `validator.md`, section "Construct aggregate", has the staggered
  timing table; `p2p-interface.md` has the subnet and aggregate rules; `eip8453/` holds the current PQ-DC text (512
  expected head-vote tickets). The copies in `sources/raw/dc-networking/specs/` are older (`b73c695`, 26 November), with
  the same timing.
- PQ-DC specification: <https://github.com/ethereum/consensus-specs/tree/pq-dc/specs/_features/pq> - commit
  `bde2349`, unchanged from 17 November to 2 December 2026; head votes and the aggregation topics still to be
  specified.
- EIP-8453 on the `pq` branch: <https://github.com/ethereum/consensus-specs/tree/pq/specs/_features/eip8453> - added
  in commit `241e84f19` (29 November 2026); its `p2p-interface.md` leaves `head_vote_aggregate` and
  `attestation_aggregate` to be specified.
- kamilsa/leansim, "Propagating committee proofs: three strategies":
  <https://github.com/kamilsa/leansim/blob/8c91059d/leansim-html/reports/proof-propagation-report.html> - the report of
  Section 36.8.9, read at commit `8c91059d` (2 December 2026); the last version with SEACAST is at commit `1b172434`
  (30 November). Copies: `sources/raw/broadcast-choice/leansim-proof-propagation-report-*.txt`.
- kamilsa/leansim pull request #3, "add seacast node": <https://github.com/kamilsa/leansim/pull/3> - opened on 1
  December 2026, open on 2 December.
- Kamil Salakhiev, "Fast leanVM Proof Broadcast" (WOOF, draft EIP, 23 November 2026):
  <https://notes.ethereum.org/@kamilsa/rk_I4TMJme> - the proof binding on Waggle; Chapter 34, Section 34.6. Copy:
  `sources/raw/broadcast-choice/hm-kamilsa-woof-spec.md`.
- P2P networking call #12 (2 December 2026): <https://github.com/ethereum/pm/issues/2326>; recording
  <https://youtu.be/1glZeY1ocuE>; transcript, chat and machine summary
  <https://github.com/ethereum/forkcast/tree/12987333/public/artifacts/p2p/2026-12-02_012>. Copies:
  `sources/raw/broadcast-choice/calls/p2p-012/`.
- Post-quantum consensus-layer breakouts #5 (27 November 2026, <https://github.com/ethereum/pm/issues/2319>) and #6
  (1 December 2026, <https://github.com/ethereum/pm/issues/2321>; transcript
  <https://github.com/ethereum/forkcast/tree/495d23a/public/artifacts/pqcl/2026-12-01_006>). Excerpts in
  `sources/raw/broadcast-choice/calls/`.
- EIP-7870, hardware and bandwidth recommendations: <https://eips.ethereum.org/EIPS/eip-7870> - the link classes.
- EIP-8334, bundled attestation propagation (draft, open pull request): <https://github.com/ethereum/EIPs/pull/11905> -
  the Waggle binding for votes; Chapter 34 explains it.
- Waggle: <https://github.com/ethereum/network-specs/blob/master/broadcast/waggle.md> - the framework; Chapter 34.
- EIP-8292, post-quantum attestation aggregators (draft): <https://eips.ethereum.org/EIPS/eip-8292> - the opt-in
  aggregator role and the super-aggregator.
- Anton Nashatyrev, post-quantum attestation measurements and simulation:
  <https://github.com/Nashatyrev/jvm-libp2p/blob/pq-gasper/pq-gasper.md> and the follow-up on mesh degree
  <https://github.com/Nashatyrev/jvm-libp2p/blob/pq-gasper/pq-gasper-mesh-degree.md> - leanXMSS timings, a 1,000-node
  simulation with home nodes off the subnets, and D = 4 against D = 8.
- Barnabé Monnot, PQ aggregation model: <https://github.com/barnabemonnot/pq-aggregation-model> - an analytical model;
  compare its copy assumption with the measured one.
- Shadow simulator: <https://shadow.github.io/> - how the simulator works.
- Wonderboom: <https://arxiv.org/abs/2602.06655> - the paper behind the WB-PQ design (not read for this chapter).
- A. Kumar, P. Manolios, "Lean Gossip: Big Gains From Small Talk", DEBS '26: <https://doi.org/10.1145/3809481.3812610>
  - gossip parameters under churn, with small messages; background for the lower-degree avenue.
- Potuz, "My Thoughts on the PQ Roadmap" (9 November 2026): <https://www.potuz.net/posts/pq/> - the request for proofs
  of concept and the exit condition.
- Ethlabs, "pqai27": <https://ethlabs.org/writings/pqai27.html> - the plan for post-quantum consensus in Hegotá.
- Call transcripts: forkcast, <https://github.com/ethereum/forkcast> - P2P networking calls #10 (21 October 2026)
  and #11 (18 November 2026), post-quantum consensus-layer breakouts #1 to #4 (17, 18, 20 and 24 November), ACDC
  #191 and #192. Excerpts in `sources/raw/dc-networking/calls/`; the closing summary of breakout #4 is in the full
  transcript (`public/artifacts/pqcl/2026-11-24_004/transcript_corrected.vtt`).
- Csaba Kiraly, SEACAST: <https://ethresear.ch/t/26167> - the large-object broadcast of Chapter 35.

Added for the update of 7 December 2026:

- EIP-8529, "Fast leanVM Proof Broadcast (WOOF)": <https://github.com/ethereum/EIPs/pull/12792> - open pull request,
  head `2d8a596` (11 December 2026); `PUSH_PHASE` and `REQUEST_DELAY` 0 since 3 December. The same protocol as a
  networking specification: <https://github.com/ethereum/network-specs/pull/343> (open since 22 December). Kiraly's
  proposed changes: <https://github.com/kamilsa/EIPs/pull/3> (coding), <https://github.com/kamilsa/EIPs/pull/4> (spare
  requests).
- dc-networking at commit `fe45a63` (7 December 2026), in the repository above: `overview.md` and
  `research/strawman/README.md` (agent-written; Yann Vonlanthen has not reviewed them),
  `research/strawman/write-up-*.md` (Yann's write-up, human); `research/pq-gasper/multi-subnet-aggregation.md`,
  `woven-aggregation.md` and `voluntary-aggregation.md` (agent); `gossipsub/results/pq-gasper-batch-iwant.md` (agent,
  note removed on 7 December); `personal/sukun/pollinate-sim-results.md` (human) and
  `personal/sukun/pollinate-woof-sims/` (agent, "Not reviewed by a person").
- Sukun Tarachandani, go-waggle branch `woof`, with the Pollinate spec: <https://github.com/sukunrt/go-waggle/tree/woof>
  - spec `18c45951` (2 December 2026), human-reviewed; the code is "completely vibecoded".
- Csaba Kiraly, "WOOF protocol variants" (3 December 2026):
  <https://notes.ethereum.org/@cskiraly/woof-protocol-variants>;
  "SEACAST for WOOF: the SW-Pull+2 profile": <https://notes.ethereum.org/@cskiraly/seacast-for-woof-sw-pull2>.
- Csaba Kiraly, "Efficient networking for a post-quantum slot" (22 December 2026, updated on 23 December):
  <https://ethresear.ch/t/efficient-networking-for-a-post-quantum-slot/26514>, with the full tables in "Gossipsub and
  SEACAST over a full post-quantum slot": <https://notes.ethereum.org/@cskiraly/pq-slot-over-seacast> - Section 2.10
  has PQ Orbit. The code is in <https://github.com/cskiraly/eth-networking-studies>, tag `pq-slot-code`.
- Csaba Kiraly, "The MTU budget for post-quantum votes" (7 December 2026):
  <https://notes.ethereum.org/@cskiraly/pq-vote-mtu>.
- Kamil Salakhiev, "Crossing the MTU Is Not the Goal": <https://notes.ethereum.org/@kamilsa/r1dqD6wqMg>.
- Post-quantum consensus-layer breakout #7 (4 December 2026): chat, transcript and machine summary in the ethereum/pm
  repository, folder `pqcl/2026-12-04_007/`. Quote the raw transcript for WOOF: the corrected transcript and the
  summary turn "Woolf" into "Waggle".
- leanXMSS: <https://github.com/ethereum/lean-xmss-specs> (commit `d0c79c5`, 22 December 2026) - the signature scheme
  behind
  the 2,264 bytes, under audit; explained in Chapter 26, Section 26.8.4.

For PQ Orbit on the wire and the devnets (read on 23 December 2026):

- Izar specification: <https://github.com/ethereum/consensus-specs/tree/v1.7.3/specs/izar> - `p2p-interface.md` has the
  single vote topic and the removed topics, `validator.md` the order in which a proposer packs votes.
- Csaba Kiraly, "What a node must receive in a post-quantum slot":
  <https://notes.ethereum.org/@cskiraly/pq-slot-bytes> - the receive floors; and the summary "Post-quantum blocks and
  payloads: how large can they get, and can home nodes keep up?":
  <https://ethresear.ch/t/post-quantum-blocks-and-payloads-how-large-can-they-get-and-can-home-nodes-keep-up/26527>.
- Csaba Kiraly, "Rebuilding Ethereum blocks and payloads from data the network already holds":
  <https://ethresear.ch/t/rebuilding-ethereum-blocks-and-payloads-from-data-the-network-already-holds/26525>.
- EIP-8554, "Fast Beacon Block Broadcast": <https://github.com/ethereum/EIPs/pull/12890> - open pull request, head
  `9b87332`; and EIP-8577, "Bitmap-Based Chunk Broadcast": <https://github.com/ethereum/EIPs/pull/13020> - draft pull
  request, head `ff0ad06` (both of 26 December 2026). Each has a page `simulations.md` in its assets.
- Gossipsub-Plus and Gossipsub-PushPull: <https://github.com/ethereum/network-specs/pull/345> and
  <https://github.com/ethereum/network-specs/pull/346> - open pull requests of 26 December 2026; the runs are described
  in <https://notes.ethereum.org/@cskiraly/gossipsub-plus-pushpull>.
- Kamil Salakhiev, report on pq-devnet-2, 3 and 4: <https://notes.ethereum.org/@kamilsa/rJc7jEKxQg>.
- ethpandaops, specifications of the devnets: <https://notes.ethereum.org/@ethpandaops/pq-devnet-5>,
  <https://notes.ethereum.org/@ethpandaops/orb-devnet-0> and <https://notes.ethereum.org/@ethpandaops/orb-devnet-1>.
  Explorer of the first: <https://dora.orb-devnet-0.ethpandaops.io>, read on 23 December 2026.
- Calls: ACDC #194 (22 December 2026, the network from 01:17:38), post-quantum breakout #10 (15 December), P2P
  networking call #13 (16 December) and ACDT #108 (21 December), as transcripts and chats at
  <https://github.com/ethereum/forkcast>. The transcripts are machine-made; the times are positions in the recording.
