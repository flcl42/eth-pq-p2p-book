# Chapter 43. Open problems and how to follow the research

> **In one paragraph.** The book has described a network that works today and a network that is being designed.
> This chapter is about the gap between them. Its first part lists the problems that are not solved as of November
> 2026, grouped by theme and ranked by how much depends on each answer. For each problem it states the question
> precisely, explains why it is hard, gives the positions and who holds them, and names the evidence that would
> settle it. Its second part is a practical guide: where the work is discussed, how to read a specification pull
> request, an EIP or a research post critically, how a proposal moves from idea to fork, and how an engineer can
> take part. Chapter 44 then turns the method into experiments.

**You need:** the whole book. Each theme leans on a few chapters most: post-quantum consensus and aggregation on
Chapters 21, 26-29 and 31; dissemination on Chapters 5, 19, 20 and 32-36; data availability on Chapters 23 and 40;
the execution-layer network and transactions on Chapters 10-12 and 39; transport, identity and discovery on Chapters
4, 8, 9, 17, 18 and 38; privacy and attacks on Chapter 24; the order of change on Chapter 41. **You will meet again:**
Chapter 44 (the laboratory), Appendix F (sources), Appendix G (the Discord record).

## 43.1 How to read this list

A list of open problems is easy to write and hard to use. "Post-quantum aggregation is unsolved" is true, but it does
not tell you what to measure, whom to ask, or which result would change a decision. So every problem below has the
same five parts:

1. **The question**, stated so that an answer could be checked.
2. **Why it is hard**: the constraint or trade-off behind it. Most of them are the four constraints of Chapter 1
   (open membership, home nodes, many clients, adversaries with money) or the time budget of the slot.
3. **The positions**: the candidate answers, and who holds them, as recorded in the sources.
4. **What would settle it**: a measurement, a simulation, a specification or a decision on a call.
5. **Background**: the chapter that explains the mechanism.

Inside each theme the problems are ranked by how much depends on the answer. The first problem of Section 43.2 blocks
most of Part V; the last problem of Section 43.8 blocks only better numbers.

Three warnings about the sources. First, the state described here is that of 18 November 2026, except where an entry
gives a later date: the entries on the broadcast layer, on votes and on the `eth` version numbers were updated to
27 November 2026, after Chapters 34 to 36 were written, and the entries on the broadcast layer and on votes again to
2 December 2026, after the P2P networking call of that day. A third update brought every entry that the first week
of December touched to the state of 7 December 2026. It covers the signature parameters, the leaf rule, the two
consensus designs, the votes and proofs on the wire, the registry, the fork plan, the transactions, data
availability and the specifications, and it adds one new problem (Section 43.6.5). Several items were still waiting
for calls on that date. The scope of Hegotá is to be decided on 10 and 17 December 2026. The mainnet date of
Glamsterdam, pencilled in for 26 January 2027, holds only if its fork on the Hoodi test network on 15 December goes
well. Second, the public archive of the Eth R&D Discord stops on
2026-10-09, and the channel created on 2026-11-10 for the post-quantum consensus work is not in the sources of this
book (`sources/discord/README.md`). The weeks in which PQ-Gasper and PQ-DC were written are therefore covered by
forum posts, call notes and commit messages, not by chat. Third, every item below can be traced to a research note in
`sources/notes/` or to a chapter of this book. Where a position is our extrapolation, we say so.

# Part 1. The open problems

## 43.2 Post-quantum consensus and aggregation

This theme comes first because the other themes wait for it. The size of a vote, the number of votes per slot and
the place where they are aggregated set the load for the gossip layer, for discovery of aggregators, for the time
line of the slot and for the order of the migration.

### 43.2.1 PQ-Gasper or PQ-DC for the first post-quantum fork

**The question.** Which consensus protocol should the first post-quantum fork of the beacon chain carry: Gasper with
hash-based signatures and proof-based aggregation (**PQ-Gasper**, `specs/_features/pq` on branch `pq` of
`ethereum/consensus-specs`, written up as EIP-8530 on 3 December 2026), or decoupled consensus with the same
cryptography (**PQ-DC**, EIP-8453)? Since 29 November 2026 both live in one branch: commit `241e84f19` put EIP-8453 on
top of PQ in `specs/_features/eip8453/`, as a separate fork after PQ. The branch `pq-dc` has not moved since
17 November and is now the older version of PQ-DC. And how soon can that fork follow Hegotá? On 4 December the
working group planned to put only the key registrations into Hegotá and to prepare the signature switch as a later
fork (Section 43.2.7).

**Why it is hard.** Three quantities must fit into one slot: the burst of signatures, the time to compress them, and
the size of the result (Chapter 31, Section 31.1). With today's validator count of 786,795, PQ-Gasper keeps about
24,600 votes per slot on the critical path. With the leanXMSS signature of 2,264 bytes (in the `pq` branch
since 15 December 2026), a vote is 240 − 96 + 2,264 = 2,408 bytes, so the votes are 24,600 × 2,408 B = 59.2 MB on
16 subnets, due at 3 s. Up to 64 proofs from staggered
aggregators follow (broadcast at 7.2-9.0 s), and one merged proof goes into the block two slots later (since
18-19 November 2026, Chapter 28). PQ-DC moves most votes off the critical path. In EIP-8453 as it stands on the `pq`
branch, about 512 head votes per slot go to one topic. Each carries a 1,320-byte VRF proof and has 49 + 1,320 + 2,264 =
3,633 bytes, so 512 × 3,633 B ≈ 1.86 MB per slot (our estimate; the `pq-dc` branch had 1,024 head votes). Its
finality gadget lets every validator vote once per round. With rounds of 8 slots, as in the specification, that is
786,795 / 8 ≈ 98,300 finality votes per slot of 105 + 2,264 = 2,369 bytes.
The networking strawman of 3-4 December 2026 uses rounds of 32 slots instead (Section 43.2.6). Decoupled consensus
with BLS signatures is no longer an option: the machine-made summary of ACDC #191 (12 November 2026) records "BLS
decoupled Consensus declared dead; any DC work must target PQ-DC directly". The first design is the smaller change with the larger risk of not
fitting. The second fits the critical path with room to spare, but its finality pipeline is not designed yet.

**The positions.**

- *PQ-Gasper first.* Potuz ("My Thoughts on the PQ Roadmap", 9 November 2026) argues that decoupled consensus "is
  very likely to require much more effort than Gasper", reports a preliminary exploration at Devcon suggesting that
  "Gasper may be viable" (no data published), and gives an exit condition: if Gasper cannot handle the load with
  12-second slots, move to decoupled consensus and delay the fork.
- *PQ-DC.* The commit that created the `pq-dc` branch says the aggregation load of PQ-Gasper "looks infeasible
  within a slot".
- *The working group.* The first post-quantum consensus-layer call (17 November 2026) records a PQ-Gasper
  specification drafted on top of Glamsterdam (the choice of base was "decided at Devcon as an emergency-preparedness
  measure"; the choice of PQ-Gasper is still open), the 64 proofs per slot on the global topic
  as the main open bandwidth problem, and "move directly to Decoupled Consensus" as the fallback.
- *Ethlabs (pqai27).* PQ-Gasper is "plausibly the easier change"; decoupled consensus "is the desirable end state".
- *The authors of EIP-8530* (Traglia, Kalinin, Wedderburn, Potuz; Draft of 3 December 2026) keep Gasper so that the
  migration "can be specified, implemented, and tested on its own", and add: "If the existing mechanism proves unable
  to support post-quantum signatures, this EIP can instead be deployed together with a new consensus mechanism."
- *Mikhail Kalinin* (PQ-CL breakout #7, 4 December 2026, machine transcript): for PQ-Gasper a "shorter aggregation time
  ... is more critical than saving on the bandwidths"; with PQ-DC "we could save on the bandwidth".
- *Jihoon Song* (Ethereum Magicians topic 30522, 26 November 2026) proposed to "keep FOCIL in Hegotá and develop PQ DC
  in parallel". The fork plan of early December went the other way (Section 43.2.7).

Both sides accept that decoupled consensus is the better final design and that PQ-Gasper is less work. They disagree
about the order and its risk.

**What would settle it.** Chapter 31 names four measurements on a test network with realistic latency and bandwidth:
(1) the time for about 25,000 messages of 2.5 kB to cover 16 subnets, and for 1,024 such messages to cover a global
topic; (2) proving time for a committee of 1,500 to 2,000 signatures on the hardware aggregators are expected to have;
(3) the delivery time of the staggered proofs to every node before the fork choice of the next slot, and how many of
the four per committee are sent (an earlier version of this measurement assumed the "only the best" forwarding rule,
abandoned on 18 November 2026); (4) the
time of the final merge. A simulation shown at the Cambridge workshop, with 1,024 nodes and messages of about 1.4 kB,
reached 95 % of nodes holding 90 % of the messages in about 1.7 s. A Shadow simulation of one PQ-Gasper subnet now
answers (1) for one subnet: home nodes on the lines of EIP-7870 fail at about 1,600 votes per subnet (Chapter 36).
Francesco D'Amato "called for a large globally distributed devnet". A small PQ devnet-0 of the `pq` branch was
running by 24 November 2026, far below mainnet scale. The agenda of P2P networking call #11 (18 November 2026) lists
an "XMSS signatures broadcast simulation".

By 2 December 2026 the question had a proposed date and a devnet path. On the post-quantum breakout of 1 December,
Kevaundray Wedderburn asked when the group wants to decide between PQ-Gasper and PQ-DC; Justin Traglia answered: "I
think our deadline should be end of January, and if we come to a decision before that, that would be great." A later
devnet of the `pq` branch, pq-devnet-2 (not the lean devnet of the same name), is to measure gossipsub first, as a
baseline: "That's the whole point of pq-devnet-2" (Mark, ethDreamer). PQ devnet-0, launched on 23 November, runs the
`pq` branch at `2f43bc0f` on plain gossipsub. For measurement (3), the delivery of the proofs, one simulator has
compared broadcast designs on 3,713 hosts (Chapter 36, Section 36.8.9); it moved proofs only, with no votes and no
loss.

By 7 December 2026 more had been simulated, and three devnets were set. For measurement (1), the decoupled-consensus
networking group ran votes by announce and request in Shadow (2,048 nodes, 4 December; text and runs by agents, not
reviewed by the design's owner). For the slowest home links (50 Mbit/s down, 15 Mbit/s up), gossipsub delivered every
vote by 12 s to 60.9 % of the nodes in the worst slot, and a paced pull to 99.70 %. Under the full load of a slot,
nothing passed on those links yet. Smaller runs of Pollinate, a vote protocol on Waggle, used 100 and 200 nodes
(most of them written up by agents, not reviewed by a person). Csaba Kiraly simulated a whole post-quantum slot over
SEACAST in his own simulator, which is not public (draft of 5 December).
These runs used signatures of 2,404 bytes, 6 % more than today's 2,264 (Chapter 36, Section 36.8.10; Chapter 37,
Section 37.5.7). On the PQ-CL breakout of 4 December the group planned three devnets for 8 December: pq-devnet-2 on
gossipsub (65,000 validators, according to forkcast's report of 4 December) and two Waggle devnets. According to
Kamil Salakhiev the two Waggle devnets run the same code with different parameters, one with a push window of 0 ms.
Their results were not known on 7 December 2026. Kamil Salakhiev expects the choice between the two designs
"somewhere in January" (P2P call #12).

**Background.** Chapter 31 (Roads to post-quantum finality), Chapter 28 (The attestation pipeline, redesigned).

### 43.2.2 Who aggregates, how they are chosen, and how they are paid

**The question.** Which validators turn the raw signatures of a committee into a proof; how are they selected; what
do they earn; and how does the protocol defend itself when they are slow, offline, attacked or dishonest?

**Why it is hard.** With BLS, aggregation is cheap, anyone can do it, and the aggregators are chosen by a secret
lottery (Chapter 21). With proofs, aggregation needs a many-core machine for 0.9-1.6 s per committee of 1,300 (December
2026 measurements with 8 threads, Section 27.4.5), so it has a hardware floor. If aggregators are few, they are a
target; if they are public in advance, they are an easier target; if they are paid too little, nobody runs the
hardware; if they are paid well, the role centralises.

**The positions.**

- *Opt-in aggregators* (EIP-8292, Draft, June 2026), as in the lean devnets. Its own open questions include
  incentives and centralisation.
- *Sampled aggregators*: the `pq` branch gives every committee exactly four aggregators, sampled by effective balance
  and known one to two epochs ahead (ethereum/pm issue #2310).
- *Builders as aggregators* (raised by Potuz); others called this "brittle" (`lean-consensus.md`).
- *No aggregators at all*: short-lived BLS keys derived from or certified by post-quantum keys (Potuz, Discord,
  June-July 2026). This is an idea with no written design.
- *PQ-DC*: in EIP-8453 on the `pq` branch, the finality votes use the same aggregation committees of four; the selection
  of head-vote aggregators is still to be written. The networking strawman of 3-4 December 2026 proposes 64 leaf and 16
  intermediate aggregators in four aggregation subnets. The design's owner, Yann Vonlanthen, chose this option; the
  agents added a global topic for full proofs and a merge that unites proofs.
- *More aggregators per vote.* Agent-written studies of 27 November to 1 December 2026 in `ethereum/dc-networking`
  count how many aggregators an attacker must flood to halt finality: 24 for the specification's 16 subnets, about 35
  with "woven" committees on 64 subnets. No selection rule was adopted.

EIP-8530 explains the choice of four: self-selection "with a target of four ... would regularly leave a committee
without an aggregator". No draft specifies a reward for aggregators. Kamil asked on a workshop slide whether an
attestation aggregation timeliness committee (AATC) is needed against proof withholding; no draft contains one.

**What would settle it.** For selection: the head-vote part of EIP-8453, and an attack analysis of four public
aggregators per committee (denial of service, censorship of single votes). For incentives: a reward rule and a cost
model of the hardware floor. Neither exists as of 7 December 2026.

**Background.** Chapter 27, Section 27.6 and the decision box "A dedicated proving role"; Chapter 28, Section 28.6.

### 43.2.3 Does the proving budget fit the slot?

**The question.** What proof size, proving time, fan-in and recursion depth make aggregation fit between the vote
deadline and the block that includes the votes, on hardware an aggregator can be asked to own?

**Why it is hard.** Every choice trades one cost against another. A proof for 1,300 signatures has about 252 KiB and
takes 0.746 s on a 16-core laptop (leanVM README, 22 December 2026). So the 64 proofs of a slot are 64 × 252 KiB =
16,128 KiB, or 15.75 MiB. The working group had counted with 100 KiB per proof, which gives 6.25 MiB; such small
proofs cost more proving time. The numbers also move with decisions made for other reasons. In December 2026 two
security decisions, a larger field in leanVM and wider hash values in the signature, halved the proving speed and
made the proof 23 % larger (Section 27.4.5). The proposer's merge of 16 proofs into one (358 KiB) takes 1.2-1.9 s
with 8 threads, with more expected under real load, and a block-level proof was the slowest step in pq-devnet-5; the
PQ-Gasper draft has since given the proposer an extra slot for it. The lean devnets gave aggregators 800 ms in the
specification and measured 3-4 s. A deadline in a specification is a wish until a network has met it (Chapter 31,
Section 31.7).

**The positions.** EIP-8292 leaves `SUBNET_COMMITTEES` as "TBD". The leanVM measurement post (ethresear.ch 26227)
asks the authors of leanSpec directly what aggregation interval and how many signatures per aggregator to target
(leanSpec was archived on 29 November 2026; what this chapter quotes from it remains a record of the lean devnets,
Section 43.10.4), and reports that
folding (Path B) gives no gain over full-verifier recursion today. Hardware minimums of 16 cores were suggested for
aggregators in the lean interop calls. A survey of aggregation trees lists the optimal tree construction as open.

**What would settle it.** Benchmarks of the generation-2 leanVM (binary fields, Keccak) at committee sizes of 1,500 to
2,000 on named hardware, and a devnet that runs the full pipeline at mainnet scale. Re-check the leanVM README
benchmarks, which changed several times in November and December 2026. The README machine is a laptop; the leanVM
site lists four machines, with 0.94-1.59 s on 8 threads for an aggregation of 1,300 signatures.

**Background.** Chapter 27, Sections 27.4-27.8; Chapter 28, Sections 28.4 and 28.5.

### 43.2.4 Which signature parameters and which hash

**The question.** Are the parameters of the two hash-based signatures final, and do the parts around them have the same
strength? Until December 2026 the question was wider: which hash, which tree, which security level.

**What was decided.** Three choices are made, and Chapter 26 explains them.

- *The hash and the tree.* Both schemes use Keccak-256. leanXMSS, for validators, is one Merkle tree with 2^32 leaves
  (working group, 4 December 2026).
- *The security level.* Since 14 December both schemes aim at 160 bits, with hash values of 20 bytes (Section 25.4.4).
  leanXMSS has a signature of 2,264 bytes and a check of 126 Keccak permutations (Section 26.8.4). leanSPHINCS, for
  accounts, has 6,772 bytes and 920 permutations (Section 26.11.2). Both have a public key of 40 bytes.
- *The normative text.* Each scheme has its own repository, `ethereum/lean-xmss` and `ethereum/lean-sphincs`. The
  specification is a program in Lean 4, and the security statement is a theorem about that program. This closes an old
  item: before, the scheme was described in several places that did not agree.

The statement about quantum attackers changed as well. The drafts of early December only expected "about 64 quantum
bits" and called it a conjecture. Now there is a proved bound in an idealised model of Keccak (Section 25.4.4).

**Why it is still hard.** A signature scheme is only one link. A vote is first hashed to a short value, then signed,
then replaced by a proof. An attacker chooses the weakest of these steps. And every parameter that saves bytes costs
time somewhere else: in signing, in key generation or in the prover.

**What is still open.**

- *The audit.* Both repositories say: "The scheme is currently undergoing an audit and may change for security reasons."
  A change would reach far. The registration contract (Section 41.4.2) checks one exact version of leanXMSS, and
  EIP-8141 names one exact commit of leanSPHINCS.
- *17 or 18 trees in leanSPHINCS.* A leanSPHINCS signature contains a few-time signature called FORS, which is made of
  small trees (Section 26.10.3). The chosen version has 17 of them, and three layers of larger trees with heights 20, 5
  and 5. A post on ethresear.ch (26451) proposes 18 trees and the heights 16, 6 and 6. The signature would grow by 180
  bytes, to 6,952 (+2.66 %). In return, making a full key would be 16 times cheaper, but each signature would take
  longer to make. These are the proposer's figures; we did not check them.
- *The message of a vote.* leanXMSS signs 40 bytes, but a signing root in the beacon chain is a 32-byte SHA-256 hash.
  The `pq` branch fills the gap with 8 zero bytes (`compute_signing_root`). The zeros add length, not strength. Suppose
  that Mallory finds two different votes with the same 32-byte root. Then a signature on one is a signature on the
  other. Finding such a pair takes about 2^128 hash calls, not 2^160. EIP-8141 does it differently for transactions: its
  signing hash has 40 bytes from the start. Whether consensus objects should get wider roots is not decided.
- *Fields of 32 bytes in other drafts.* EIP-8288, which aggregates transaction signatures, still stores a leanSPHINCS
  key and message in fields of 32 bytes. EIP-8141 notes that they "cannot hold the 40-byte leanSPHINCS key and
  message". The text of EIP-8530, the EIP form of PQ-Gasper, also still has a 32-byte validator key, although its branch
  has 40 bytes.
- *Aggregation at 128 bits.* The proof that replaces the signatures in a block claims 128 bits (Section 27.4.6).
  Nobody has published the size or the time of a 160-bit proof.
- *One packet.* A signature of 2,264 bytes does not fit one packet; a vote needs two packets on a 1,500-byte path
  (Section 28.8.5). Csaba Kiraly's budget (7 December 2026) allows at most 1,071 bytes for one packet. At the 160-bit
  level this looks out of reach. Kamil Salakhiev's simulation found "no cliff at the MTU" on QUIC streams, so the packet
  count matters mainly for datagrams.
- *Keys for distributed validators.* A threshold key must be generated in a multi-party computation, and pruned keys
  make this shorter (Section 41.4.5). Obol's analysis (`ObolNetwork/pqdv`, 7 December 2026) lists key rotation and
  leaf-protection rules for threshold signers as open. A new key today means a new validator through the activation
  queue; Potuz argued against in-protocol rotation in the first fork.

One alternative is closed for validators. Justin Traglia wrote in the EIP-8530 thread (4 December 2026): "We will not
use a lattice-based signature scheme in the consensus layer."

**What would settle it.** The published result of the audit, before the registration contract is deployed. A measured
comparison of the 17-tree and 18-tree versions by somebody other than their authors. A decision on the width of signing
roots, together with the first estimate of a 160-bit aggregate proof, because raising only one of the two gains nothing
inside a block (our reading). Until then, ask of every size you read: which instance, and which date?

**Background.** Chapter 26 (Sections 26.8, 26.9 and 26.11); Chapter 27, Sections 27.3 and 27.4; Chapter 25, Section
25.4.4.

### 43.2.5 The size of the validator set

**The question.** How many validators must vote, and how often?

**Why it is hard.** Every load number in Chapters 28 and 31 is proportional to the validator count. Consolidation
(EIP-7251, on mainnet since Electra in May 2025) lets large operators merge validators, but the count falls slowly:
786,795 active validators on 18 November 2026. A cap reduces load but changes who can stake.

**The positions.** The strawmap of 2 November 2026 carries both a note about a 128K attester cap (fork I*) and a
long-term wish to "return to 1M attesters". Kamil's designs assume 2^17 voters per slot. The leanroadmap goal is a
minimum stake of 1 ETH. In PQ-DC, the finality-gadget load grows with the number of validators per round.

Since 4 December 2026 a written proposal exists for PQ-DC: the "finality participation cap" (author aelowsson, EIPs
pull request #12809, Ethereum Magicians topic 30606; Proposed). Built on EIP-8453, it lets only the validators with
the largest effective balances, up to a cap, cast finality votes. The others keep proposals, head votes and custody.
Entries to this "finality set" are charged to a separate churn balance. A reviewer pointed out that consolidations
bring stake into the set without passing that churn. The PQ-DC networking strawman takes a different route to the same
load: rounds of 32 slots instead of 8, with an agents' proposal to step down to 16 or 8 slots if the validator count
falls (Section 43.2.6).

**What would settle it.** A roadmap decision, or a review that accepts or rejects the participation cap; the
measurements of Section 43.2.1 tell how expensive each validator count is.

**Background.** Chapter 28, decision box "validator-set size and voting frequency"; Chapter 31, Section 31.9.

### 43.2.6 The open parts of decoupled consensus

**The question.** If PQ-DC is chosen, how does it handle its head votes and its finality votes?

**Why it is hard.** The design moves the large broadcast off the critical path, but the moved part still needs a
pipeline. A finality vote in a round of 8 slots must be aggregated across slots. In the November drafts, hash-based
signatures could be aggregated only if the signers used the same one-time leaf, so aggregates were per round. Since
4 December 2026 a proof statement in the `pq` branch no longer fixes a leaf (Section 43.2.7), so signatures at
different leaves can be proven together. A committee chosen by a verifiable random function needs one selection
proof per member, and those proofs cannot be aggregated: in EIP-8453 each head vote carries a 1,320-byte VRF proof.

**What the `pq` branch settled.** EIP-8453 on the `pq` branch (since 29 November 2026) answers several items that the
`pq-dc` branch left open. Head votes come from a per-slot lottery of tickets with 512 expected tickets ("an
expectation, not a bound"); the fast lock needs 327 tickets and the unlock 277; `SLOW_LOCK_WINDOW` is 32 slots.
Head-vote rewards and finality-gadget rewards and penalties were added on 30 November (commit `4619847`). Builder
payments need 256 distinct head voters. Chapter 31 describes the mechanism.

**The positions and open items** (the parts that EIP-8453 on the `pq` branch leaves to be written, and the
networking strawman):

- head votes: how their signatures are proven, and who aggregates them;
- the finality gadget: a proof that spans several slots, and the aggregate topics, which are not yet written;
- the networking design: on 3 December 2026 Yann Vonlanthen chose rounds of 32 slots, 64 vote subnets and four
  aggregation subnets. Agents turned his write-up into a strawman with first Shadow runs on 4 December; he has not
  reviewed their text, and eleven questions to him are open. The strawman estimates finality at 774 s with 95 %
  participation and 1,047 s near two thirds, against 954 s for Gasper today (agent-written figures). None of this is in
  a specification branch;
- Goldilocks or a full stabilisation gadget;
- the fork transition (one fork with PQ or a second fork after it) and the slasher.

**What would settle it.** A complete specification and a devnet. The lock rules were adopted only in October 2026
and changed again on 30 November (commit `d36376e` on the `decoupled-consensus` branch).

**Background.** Chapter 31, Sections 31.3 and 31.5.

### 43.2.7 Smaller items that follow from the choice

These are open, but each depends on the answers above.

- **Light clients after sync committees.** Both branches remove sync committees and specify no replacement. Potuz:
  a replacement is needed but is not on the critical path (Chapter 22, Chapter 31). EIP-8530 gives the reason: 512
  signatures per slot "would add about 1.2 MB to each block" (512 × 2,264 B = 1,159,168 B), and light clients "can
  instead rely on an alternative such as EIP-8025 optional proofs". Since 3 December the `pq` branch also removes
  `syncnets` from the ENR and from `MetaData` (`GetMetaData` v4).
- **Repacking votes after a reorganisation.** With BLS, an aggregate can be split into its votes again by keeping
  them; a proof cannot. The lean notes list repacking as "TBD" (Chapter 27, Section 27.8).
- **Slot length.** Quick slots (EIP-8198, 10 s) were moved from "considered" to "declined" for Hegotá on 12 November
  2026 (ACDC #191), at their champion's request, according to the published call summary. The transcript records
  Potuz's reason: "Gasper and PQ would not work with 10 seconds". The strawmap places them in J*. On the lean side, the
  decision of June 2026 to lengthen devnet slots was never written into the specification, which still says 4 s
  (Chapter 16, Chapter 29).
- **One-round finality.** Raising the finality threshold from 2/3 to 80-83 % and accepting a fault bound below 20 %
  was discussed (Vonlanthen, citing Vitalik); no specification exists. The strawmap shows "1-round finality" in L*
  (Chapter 31, Section 31.8).
- **FOCIL in Hegotá.** FOCIL (EIP-7805) was Scheduled for Inclusion, and it was "contested" at ACDC #191 because
  Ethlabs and Potuz argue that it slows post-quantum readiness and has unclear compatibility with it (Chapter 16).
  Jihoon Song argued in late November that FOCIL fits with leanXMSS, but that inclusion lists carrying recursive
  proofs would need a one-slot enforcement delay or 8 includers instead of 16 (ethresear.ch 26292). On ACDE #250
  (3 December 2026) its champions withdrew their support for FOCIL as headliner of Hegotá, "given the recent
  announcements" of the NSA and of major companies, and the six execution clients agreed. On 5 December the
  specification moved FOCIL out of `specs/heze/` into the feature folder `specs/_features/eip7805/`. The formal
  decision is a consensus-layer one, due at ACDC #193 on 10 December 2026; until then the removal is pending, and the
  meta EIP-8081 still lists FOCIL as Scheduled (6 December).
- **The key registry.** EIP-8483 registers post-quantum keys in advance through execution requests sent from the
  withdrawal address. It was merged as a Draft EIP on 3 December 2026 and has been part of the Heze specification on
  the consensus-specs default branch since 5 December. On 4 December the working group preferred it to EIP-8450
  (registration signed with the BLS key) and planned to add the registrations to Hegotá; the formal inclusion waits
  for the scope decisions of 10 and 17 December. EIP-8530 consumes the registrations at the post-quantum fork. Some
  items of the registry post (ethresear.ch 25040) are now answered. A new registration overwrites the old one.
  Validators with `0x01` or `0x02` credentials that have not exited may register. The proof of possession has the
  current size, may use any leaf, and is checked by a verifier contract of its own; one call has 2,394 bytes and
  costs a fixed fee of 0.0005 ETH. Still open: hash agility, the deployment of the contract (it waits for the audit
  of leanXMSS), and whether the fee is high enough against spam. **Front-running** of new deposits stays open as
  well: without deposit signatures, an attacker can front-run a new deposit unless the validator preregisters, and
  Justin Traglia wrote that he has not "thought much about making it mandatory" (EIP-8530 thread, Ethereum Magicians
  topic 30592). EIP-8394, a new deposit contract with a proof of possession, would close the gap; its design is still
  changing (Section 41.4.6). The rule that exits unregistered validators at the fork is in both branches; its stake
  threshold was agreed on a call but is not yet written into a specification (Chapter 41, Sections 41.4 and 41.5).
- **Which leaf signs.** On 4 December 2026 the `pq` branch stopped checking at which leaf a message is signed
  (commit `9e6a7e4`). On 5 December it replaced the slot-derived leaf layout by a counter in the validator client,
  given as "a minimal example of leaf management" (commit `60f3e77`). The PQ-CL breakout of 4 December agreed on this
  for distributed validators, which must not waste leaves that they generate in a multi-party computation. The cost:
  a leaked leaf can now sign for any slot, and the one-time rule and the slashing rule are separate rules again
  (Chapter 26, Section 26.6). A common format for the record of used leaves, so that a validator can move
  between clients, exists as a Draft since 14 December: EIP-8559 extends the slashing-protection file of EIP-3076. Open:
  a common rule for which leaves each tool may use. Potuz asked for one on the breakout of 18 December, so that the tool
  that signs a proof of possession and the validator client never pick the same leaf. The text of EIP-8530 still
  describes leaves bound to slots and message types.
- **The scope and date of Hegotá.** On ACDE #250 (3 December 2026) client teams and researchers discussed cutting
  Hegotá to a minimal post-quantum fork, with dates from "March, April" to "June, July" 2027; no date was decided. A
  new weekly post-quantum execution-layer breakout starts on 8 December. ACDC #193 (10 December) is to decide the
  consensus-layer items, and ACDE #251 (17 December) the final scope. The first post-quantum consensus fork itself
  (EIP-8530, with or without EIP-8453) has no fork name or date.
- **Activating the post-quantum fork on finality.** Potuz suggested on 4 December that the fork start at the first
  epoch after a set epoch in which finality is recent, so that no reorganisation crosses the switch of signature
  schemes. This is an Idea; gossip validation across the switch is also open.
- **3SF-mini's justifiability rule.** leanSpec issue #1211 asks whether the rule should change; it matters only if
  the lean chain itself becomes the mainnet path (Chapter 29).

## 43.3 Dissemination and the network stack

The post-quantum era asks the gossip layer for two things it was not built for: a few megabytes of small messages to
thousands of nodes in about a second, and proofs of hundreds of kilobytes without sending each one eight times
(Chapter 31, Section 31.9). The execution payload of Glamsterdam asks for a third: megabyte payloads in a fraction of
a slot. So the problems of this theme are about the shape of the broadcast layer.

### 43.3.1 Extend gossipsub, add a coded broadcast beside it, or replace it

**The question.** For the loads of 2027 and later, should Ethereum keep gossipsub and extend it, run a coded
broadcast beside it for large objects only, or move to a new stack (ethp2p)?

**Why it is hard.** This is the duplicates-latency-robustness triangle of the book in its sharpest form. Gossipsub
pays for robustness with copies: in 2024 measurements on Holesky, sent IHAVE messages took 23.4 % of a measuring
node's bandwidth, and duplicates an estimated 42 % (only the received duplicates were measured; Chapters 19 and 20). Each relay must receive a whole message before it validates and forwards it, so a large
message pays its full transfer time at every hop. In the simulator of Chapter 20, a 2 MB message in an all-home
network took 17.0 s with the mesh and 2.3-3.1 s with coded broadcast. But gossipsub v1.1 has a security record of
years, and a new stack has a record of simulations. A second stack also doubles the attack surface and needs a rule
to remove duplicates between the two paths.

**The positions.**

- *Extend gossipsub.* This is what the network does in practice: gossipsub v1.3 extensions, partial messages for
  columns (on by default on mainnet in Lighthouse since October 2026, according to the call summary), batch
  publishing. Several further libp2p
  proposals are open: Waggle (#732), Topic Streams (#729), choke (#681), v2.0 lazy push (#653), PREAMBLE (#654,
  #706, #720). No consensus-layer fork mandates anything beyond `/meshsub/1.1.0`.
- *Move away from gossipsub.* Age Manning (2025-11-26) spoke of "moving more towards custom implementations ... and
  shifting from gossipsub".
- *Coded broadcast beside gossipsub.* ethp2p's shared QUIC connection lets its streams run beside libp2p; its first
  stated target is execution-payload propagation after Glamsterdam, through a test deployment in Prysm (ethp2p issue
  #12). Two lean clients run it today as an extra network and remove duplicates at the consensus layer.
- *Replace.* The strawmap places "ethp2p unification" in fork L*.
- *A new pubsub on the same connections.* Waggle (libp2p PR #732, open, text unchanged since 6 August 2026; head
  `9328b68` on 2 December) carries
  objects made of pieces and leaves every dissemination rule to the application; open drafts bind EIP-8411 and
  EIP-8334 onto it (Chapter 34). Its authors themselves read the draft in two ways, as an engine and as a transport.
- *A better schedule on any carrier.* SEACAST (Chapter 35) pushes a little and lets peers ask for the rest, with
  bindings onto gossipsub, Waggle and its own stream. In one simulator it delivered a 1 MiB payload faster and with
  fewer bytes than gossipsub and ethp2p's coded broadcast; nobody outside its author's work has reproduced this. An
  independent implementation of SEACAST ran on 200 kB proofs in another simulator, leansim, untuned, and trailed that
  simulator's own design (WOOF); that is not a reproduction of the 1 MiB results, and it was removed from the runs on 1
  December 2026 with no reason given (Chapter 36, Section 36.8.9).
- *For the proofs, Waggle now.* On P2P networking call #12 (2 December 2026) Kamil Salakhiev said: "I think we kind of
  have the consensus that we don't want to use gossip-sub", and "we want to build new protocols on top of Waggle. ...
  Anyone is against that?" No objection is recorded. The proof protocol is to be called WOOF; its techniques are not
  chosen. This covers the aggregate proofs of the post-quantum devnets only: "It's not for mainnet, definitely"
  (Kamil). The call's machine summary records it as a decision, "reconfirming the Mumbai agreement". The techniques
  were chosen in the next two days. WOOF is now EIP-8529 (ethereum/EIPs pull request #12792, opened 2 December, open
  on 7 December). On 3 December its `PUSH_PHASE` and `REQUEST_DELAY` became 0, so that "only the aggregator pushes
  chunks" and the protocol "is essentially a segmented announce-and-pull protocol". On 4 December Kamil froze it for
  the devnets "if no other comments changing wire format", and the plan for devnet 3 takes "WOOF v1 (which implies
  having waggle v1)". Votes stay on gossipsub; a vote protocol on Waggle may come "maybe fourth" (Chapter 34).

**What would settle it.** Measured copy factors for large messages on gossipsub with `IDONTWANT` (whose real-world
benefit is disputed, `discord-cl-networking.md`), and a benchmark of ethp2p for post-quantum objects, which was
prototyped but not benchmarked (lean interop call #48). For Waggle and SEACAST: the same binding run by two
independent implementations on one simulated network with home links, against gossipsub with partial messages, and
with peers that announce pieces but do not serve them (Chapter 34, Section 34.7.3). The post-quantum track now has a
path to real measurements: pq-devnet-2 of the `pq` branch is to measure gossipsub first as a baseline (post-quantum
breakout of 1 December 2026), and Barnabas proposed to relaunch the same nodes with each networking change. The plan
of 4 December runs pq-devnet-2 on gossipsub and two Waggle devnets side by side from 8 December 2026, with a common
telemetry specification (version 0.6) so that the runs can be compared; no result was known on 7 December. The choice
between PQ-Gasper and PQ-DC, which decides which vote objects must travel at all, has a proposed deadline of "end of
January" (Justin Traglia, 1 December 2026).

**Background.** Chapter 20 (decision box "extend gossipsub or replace it"); Chapters 32 to 36; Chapter 37, which
puts the candidates side by side and lists the evidence that is missing for each.

### 43.3.2 Proofs on a global topic

**The question.** How do 64 aggregate proofs per slot, each about 100-300 KiB, reach every node in time?

**Why it is hard.** The first post-quantum consensus-layer call named this bandwidth the "main open blocker". A proof
cannot be split and checked in parts; a relay must hold it whole. Chapter 28 estimates 0.61 s per hop for a home
relay that sends 217 kB to 7 peers at 2.5 MB/s, against about 12 ms plus latency for a data-centre relay. That is an
estimate, not a measurement: nobody has measured it on a mainnet-sized network.

**The positions.** The `pq` branch first forwarded only the "best" aggregate per committee during the slot, to cut
copies, and dropped that rule after one day (17-18 November 2026) because it could keep votes off the chain. Since
19 November it keeps today's superset rule on gossip and cuts copies at the sender instead: its four aggregators
take turns, and one that has received an aggregate covering all of its attesters stays silent, so a committee sends
one to four proofs (Chapter 28, Section 28.8.1). Coded broadcast (Chapter 33) and Waggle (Chapter 34) are the other
answers. PQ-DC removes the problem from the critical path but not from the network.

Since 23 November 2026 a draft EIP, "Fast leanVM Proof Broadcast" (WOOF, Kamil Salakhiev), would replace the gossipsub
topic for aggregates with a Waggle topic: the proof travels in 64 pieces under one signed Merkle root, each piece
checked and forwarded on arrival (Chapter 34, Section 34.6). Its price: "an aggregator can make the network
disseminate an invalid proof". One simulator, leansim (3,713 hosts, 200 kB proofs, by the same author), compared the
designs (Chapter 36, Section 36.8.9). With four proofs per committee, the whole proof on gossipsub sent 85.9 MB per
host, 6.7 times one copy; WOOF 23.7 MB, 1.9 times, with every host ready by 4 s in every run; announce and pull
13.1 MB, 1.02 times, fastest at the 95th percentile (2.05 against 2.87 s for WOOF, means of two seeds). On P2P call
#12 (2 December 2026) nobody objected to building the proof protocol on Waggle under the name WOOF.

Since 3 December the draft is EIP-8529 (pull request #12792), with a push window and a request delay of 0: only the
aggregator pushes, and every other node announces and pulls pieces. It was frozen for the devnets on 4 December. Its
text still uses the 2,404-byte signature: a header of 2,843 bytes for a committee of 2,048, which would be about
2,703 bytes with 2,264-byte signatures (our arithmetic). On 3 December Csaba Kiraly re-ran WOOF's variants in leansim
(928 hosts, one proof of 200,000 bytes). The EIP-8529 settings reached the 95th percentile in 1,238 ms with 3.86 MB per
host, and his erasure-coded profile SW-Pull+2 in 1,185 ms with 4.35 MB. With 20 % of peers that announce pieces but
never serve them, the EIP-8529 settings slowed to 3,400 ms and SW-Pull+2 to 1,502 ms. Kiraly recommends SW-Pull+2;
that is one author's proposal, not adopted. His runs at 3,713 hosts reproduce Kamil's figure for the EIP-8529
settings (3,262 against 3,253 ms). On the devnets of the `pq` branch, a developer observed one proof per
subnet instead of four, because gossipsub drops proofs that add no votes (P2P call #12).

**What would settle it.** Measurement (3) of Section 43.2.1: the delivery time of the staggered proofs to every node
before the fork choice of the next slot, and how many of the four per committee are sent, on a network with home
nodes. The leansim runs answer part of it in simulation, without loss, votes in the same slot or home uplinks below
50 Mbit/s; only Kiraly's runs add peers that withhold pieces. The devnets of 8 December 2026 compare gossipsub and
Waggle on one test network; their results were not known on 7 December 2026.

**Background.** Chapter 28, Sections 28.4 and 28.8; Chapter 33.

### 43.3.3 Is payload propagation the next bottleneck?

**The question.** Should fast payload broadcast (EIP-8411: the execution payload envelope cut into 64 chunks,
Merkle-committed in the bid) go into Hegotá, or wait for evidence from mainnet?

**Why it is hard.** Under ePBS the builder publishes the payload late, and the payload grows with the gas limit (200M
on Sepolia after the Glamsterdam fork). Proponents see a coming bottleneck; opponents see no data yet. FOCIL makes the
question sharper: Potuz called EIP-8411 "Probably a must have for FOCIL includers".

**The positions.** For: Csaba Kiraly, Kamil Salakhiev, Potuz and builders; simulations report a 3-4× improvement in
propagation (ACDC #190). Against inclusion now: Lodestar and Teku developers, who ask for mainnet data and want FOCIL
first. On P2P call #9 (7 October 2026) Csaba Kiraly argued for "at least the minimum, the segmentation and the batch
publishing"; the only decision in forkcast's record of the call is that Lighthouse would implement EIP-8411 whether
or not Hegotá includes it (the "consensus to proceed with minimal segmentation and batch publishing" is the wording of
a machine-made summary). EIP-8411 became Considered for Inclusion for Hegotá at ACDC #190 (29 October 2026), on its
gossipsub text. As of 2 December 2026 that text is unchanged on master, and three open pull requests would change it:
#12535 puts the block access list first in the chunk stream, #12671 moves the chunks onto Waggle (Chapter 34), and
#12674 adds a chunking descriptor and Reed-Solomon coding and leaves the schedule to each node (Chapter 35). Only
#12674 changed after 27 November (last commit 2 December). Kiraly's comparison of 3 December on 1 MiB payloads found
his schedule for #12674, "Wildcomb", 29 to 39 % faster than #12671 for the median node, at 2 to 3 payloads of traffic
against 1.5 to 2 (his own simulator). The fork itself is under review: at ACDC #192 (26 November) Ben Edgington said
"We will come back to that in two weeks' time, and try to make decisions about the whole, Heze Hegota scope" (machine
transcript), that is, at ACDC #193 on 10 December 2026. On ACDE #250 (3 December) he said that the consensus-layer
scope has "8 EIPs, including FOCIL", to be decided "whether they are in or out" on that call. A chat proposal on the
same call would keep only EIP-8141, EIP-8298, EIP-8365 and EIP-8483 and postpone everything else. The final scope of
Hegotá is due on ACDE #251 (17 December 2026).

**What would settle it.** Payload arrival times on mainnet after Glamsterdam activates, at the higher gas limits.

**Background.** Chapter 16; Chapters 33 to 35.

### 43.3.4 Attestation bandwidth

**The question.** Should attestations be bundled, or their common `AttestationData` gossiped once, instead of
carrying it in every message?

**Why it is hard.** Redundant aggregates and per-attestation signatures dominate message counts today. A 2024 post
(ethresear.ch 19157) claimed attestations are "responsible for 90% of the traffic" and that gossiping
`AttestationData` separately "would halve" that traffic. The question becomes acute with signatures of kilobytes.

**The positions.** A "Bundling attestations EIP" was presented on P2P call #5 (29 July 2026); EIP-8334 (bundled
attestation propagation) became Considered for Inclusion for Hegotá at ACDC #190 (29 October 2026). On the same day
its text moved from gossipsub partial messages to Waggle; it is still an open pull request (#11905), and the meta EIP
of Hegotá does not list it (Chapter 34, Section 34.5). With post-quantum signatures, bundling saves little: a bundle of
20 votes is 144 + 20 × (8 + 2,264) = 45,584 bytes against 20 × 2,408 = 48,160 bytes for separate votes, 5.3 % less.
A simulation of November 2026 found that gossipsub cannot
deliver one PQ-Gasper subnet of about 1,600 votes to home nodes on EIP-7870 links; it passed every link class at
about 300 votes per subnet (Chapter 36, Section 36.5). Runs that ended on 26-27 November confirm the failure at 1,600
votes even with a more careful IWANT and batch publishing. The rest is unresolved.

**What would settle it.** Measured savings on a devnet, a decision on how much of the change survives the post-quantum
redesign of attestations, and a simulation of a new vote broadcast at the load of Chapter 36. The first such runs
appeared on 3-4 December 2026: Pollinate on Waggle (100 and 200 nodes, mostly agent-written) and a paced pull in the
PQ-DC strawman (2,048 nodes, agent-written), both announce-and-request designs, and Kiraly's whole slot over SEACAST in
a simulator that is not public (Section 43.2.1; Chapter 36, Section 36.8.10). Nobody has reproduced them yet, and the
devnet plan keeps votes on gossipsub.

**Background.** Chapter 21; Chapter 28; Chapters 34 and 36.

### 43.3.5 Coded broadcast without a stake-weighted relay set

**The question.** Can erasure-coded or network-coded relay keep its gains in a permissionless network that protects
validator privacy?

**Why it is hard.** Solana and Monad show that coded relay works when the relay set is known and weighted by stake.
Ethereum's network has neither a public map of validators nor a wish to create one (Chapter 24).

**The positions.** Random linear network coding (Potuz 2025; homomorphic signatures, February 2026), segmentation
with push and pull ("Wen fast payload broadcast?", ethresear.ch 25913), gossipsub partial messages, and Turbine- or
Rotor-style relays (`p2p-foundations-attacks-alternatives.md`).

**What would settle it.** Simulations with adversarial relays and home nodes, then a devnet.

**Background.** Chapter 5; Chapter 33.

### 43.3.6 The open questions of ethp2p itself

ethp2p is the most complete proposal for a new stack, and its own documents list what is missing. Before it can carry
a payload or a proof on mainnet, these need answers (`ethp2p.md`; Chapter 33, Section 33.12):

1. **Chunk authentication** for execution payloads: the bid in the preamble or a reference to it; a bid that commits
   to the payload body (today's bid signs the header); the builder's signing cost per chunk; Merkle proofs instead.
2. **Session lifetime against slot deadlines.** Sessions live 5 minutes; what happens to a session whose payload
   misses the attestation deadline is open.
3. **Admission control.** Relay sessions per peer are bounded only by the time-to-live; each session may pin 64 MiB;
   preambles are unauthenticated; false routing and false `Reconstructed` signals are listed as failure modes.
4. **Reed-Solomon parameters** as a function of size and network: "an open empirical question".
5. **Coexistence with gossipsub**: replace the topic, run a parallel topic, or use a fallback, in a fleet of mixed
   clients.
6. **Per-protocol fairness** of stream credit: "No per-protocol limits ... known limit".
7. **A second implementation.** The specification says: "No second implementation exists, so interoperability is
   untested." The Zig and Rust ports speak an older wire format.
8. **Specifications for other implementers**: the Leopard Reed-Solomon code (issue #7) and the licence of the
   specification (CC0 pull request #3 open).
9. **Privacy against latency** under back-pressure: whether to "revert to more transparent communication".

**Background.** Chapters 32 and 33.

### 43.3.7 Smaller items in the gossip layer

- **Peer scoring standardisation.** Scoring is still specific to each client. A new client team in 2026 was told that
  peer scoring "is mostly up to implementation ... kind of self-regulating" (Chapter 20).
- **Gossip parameters.** ProbeLab recommends a 1 s heartbeat and limits on IWANT; the parameters remain 0.7 s and
  D = 8 (Chapter 19).
- **Forwarding of IGNOREd messages.** Lighthouse defers; Nimbus does not; go-libp2p now re-validates local
  re-publishes (Chapter 20).
- **Timing games against faster propagation.** Saved gossip milliseconds can be absorbed by proposers who wait
  longer (0.0065 ETH per second of delay, 2023). Under ePBS the game moves to the builder's reveal time. Who captures
  the saved time depends on deadline and fork-choice design (Chapter 16).
- **ePBS gossip rules.** Bid filtering (consensus-specs PR 5774, any bid accepted, against PR 5776, a 3 % minimum
  increment) was open at ACDC #190. Malicious payloads caused up to 12 s of execution on devnet 8 (ACDC #191);
  whether payload-timeliness or fork-choice rules must tighten is open (Chapter 16).

## 43.4 Data availability

PeerDAS as shipped in Fulu is subnet sampling only: a node without validators custodies 4 of 128 columns, a
validator at least 8. The open problems of this theme are about how far that design scales, and about the KZG
commitments under it, which a quantum computer breaks.

### 43.4.1 When to raise blob capacity again

**The question.** When should the next blob-parameter-only fork raise the blob target, and which network changes
must come first?

**Why it is hard.** PeerDAS made the typical node cheaper, but the tail got worse at high blob counts: columns depend
on the proposer's uplink, on `getBlobs`, on the subnets and on supernodes, and the slowest of them sets the tail
(Chapter 23, Section 23.8). Demand was low in 2026: client developers quoted 3.9 blobs per slot in June and "below 5
blobs/block on average" in October. Raising capacity early wastes nothing if the network holds; raising it late may
miss demand.

**The positions.** MigaLabs (2026-01-15): no further increase until high-blob miss rates normalise and demand appears.
Chainbound: tail latency and attestation rates worsen with blob count; it proposed a seeding network of supernodes.
In the Discord (2026-10-09) one researcher argued for preparing for latent demand; another asked whether the network
can sustain high bandwidth; a networking researcher replied that capacity needs networking changes made in advance;
a testing lead said an increase could be scheduled in about three weeks if usage trends up.

**What would settle it.** Tail latency and missed-slot rates at 21 blobs after the improvements of Chapter 23,
Section 23.10 (partial messages, sparse blobpool) are deployed.

**Background.** Chapter 23.

### 43.4.2 The sparse blobpool: when, and with which Engine API

**The question.** Does the sparse blobpool (EIP-8070, which makes execution clients fetch only the cells that match
their consensus client's custody) go into Glamsterdam or later, and what shape does the Engine API take?

**Why it is hard.** EIP-8070 crosses both layers. The execution client must learn the custody columns from the
consensus client, and the consensus client must fetch cells (`getBlobsV4`), which most consensus clients lacked in
June 2026. The blob pool is also an attack surface of its own: replace-by-fee, selective withholding and eclipse
are listed as open points in the EIP.

**The positions.** Whether `custodyColumns` belongs in `forkchoiceUpdatedV4` (Potuz) or in a separate call is
unresolved. Whether `getBlobs` should be V3, a `hasBlobs` call or V4 with cells is open. EIP-8070 was in Last Call
(deadline 2026-11-01) but listed only under "Networking EIPs", not as a fork item. Clients also disagree on a wire
detail: reth uses the nested request-id shape of EIP-2481, while Geth, Nethermind and Besu use the flat devp2p shape
(Magicians thread, 2026-11-05).

**What would settle it.** A decision on the Engine API call shape, consensus-client support for cell retrieval, and
devnet results; sparse blobpool on devnet 6 had bugs in July 2026.

**Background.** Chapter 11; Chapter 23.

### 43.4.3 Post-quantum data availability

**The question.** When should KZG be replaced, and by what? The only concrete draft is EIP-8479 (Merkle commitments
per blob plus a LeanDA proof that the cells form a code word), an open pull request since 2026-10-26.

**Why it is hard.** KZG gives PeerDAS small proofs per cell (48 bytes) and cheap checks. The hash-based replacement
costs 224 bytes per cell, about 8-10 % more per column at today's cell size, and moves seconds of proving work to a
"proof producer". It depends on the proving stack of Chapter 27 and on the aggregating mempool of EIP-8288, so it can
only move after them.

**The positions and open items** (Chapter 40, Section 40.7):

- *Who proves*: the blob submitter, a mempool aggregator or the builder. The draft names a role, not an actor. The
  answer decides whether senders need prover hardware.
- *Cost of the draft's own construction*: all benchmarks are for a Poseidon-based prototype with a block-wide
  commitment, not for the draft's Keccak-256 trees.
- *Small blobs*: at equal blob gas, 2,048-byte blobs put about 4.2 times more bytes on the column network than
  131,072-byte blobs, because the network carries a path per column.
- *Timing*: the strawmap shows "leanDA PQ sampling" in J*; pqai27 proposes I*. No fork includes EIP-8479.
- *Security analysis*: the formal proof covers the abstract scheme, not the recursion path or an implementation. Its
  bound is also loose: with a 128-bit hash it "becomes vacuous at roughly Q = 2^85.3" hash queries, not at 2^128.
  On 24 November 2026 Benedikt Wagner proposed a variant that hashes a second proof into the challenge and proves a
  bound close to 128 bits in Lean, at the price of a second SNARK per commitment (ethresear.ch 26285; Proposed).
  Whether EIP-8479 adopts it "depends on how big the efficiency impact would be" (Wagner).

**What would settle it.** Benchmarks of the draft's construction inside leanVM (with one SNARK and with two), an
assignment of the proving role, and a fork placement.

**Background.** Chapter 40.

### 43.4.4 Scaling the sampling design

- **Reconstruction.** RowDAS (EIP-8371; its authors proposed it for Hegotá, and the Hegotá meta EIP-8081 lists it as
  Declined for Inclusion as of 17 November 2026) against relying on supernodes;
  consensus-specs PR #4657 on publishing only custody columns is open (Chapter 23).
- **One dimension with smaller cells, or two dimensions.** Smaller cells of 32 field elements, against FullDAS with
  separate row and column sampling. The per-message overhead at 200 or more blobs and the cost of a vertical
  extension on the critical path are the arguments (Chapter 23). Under EIP-8479 every smaller sample also pays a path
  and proving time (Chapter 40, Section 40.5.3).
- **Ahead of time or just in time.** Blob streaming and tickets (ethresear.ch 24202) would make pre-propagation
  reliable and sampled; under ePBS builders reveal columns after the attestation deadline (Chapter 23).
- **Partial messages in production.** Scoring of peers that send partial messages, eager push policy, mixed networks
  and IHAVE leakage, and client coverage (Teku was behind in September 2026) (Chapter 20, Chapter 23).
- **Execution proofs.** Caps of 400 KiB or 4 MiB for proofs, and whether payload blobs (EIP-8142) plus PeerDAS can
  carry the payload when attesters stop downloading it. Optional execution proofs (EIP-8025) were declined for
  Hegotá at ACDC #189 (Chapter 16).

## 43.5 The execution-layer network and transactions

### 43.5.1 Post-quantum transactions on the wire

**The question.** How do post-quantum transaction signatures, and the proofs that replace them in blocks, travel
between execution clients?

**Why it is hard.** A leanSPHINCS signature is 6,772 bytes against 65 for ECDSA. EIP-8288 takes signatures out of the
block and replaces them with recursive proofs made in the mempool, so every mempool node becomes a prover with a
standing upload of 8-17 Mbit/s and a proving job about every second (Chapter 39). That makes the mempool a second
aggregation network, with the same questions as the consensus layer's.

**The positions.**

- *Wire protocol.* Until mid-November 2026 three drafts claimed the name `eth/73`. On 23 November 2026 they were
  chained: EIP-8408 (indexed cell masks; little evidence of need) is `eth/73`; EIP-8512, "eth/74 - Dependency Proof
  Exchange", extends it (the same pull request, #12551, carried the number EIP-8498 until it was assigned 8512 and
  merged); EIP-8437 (proof wrappers for EIP-8288) became `eth/75` and was merged as a Draft; and the open pull request
  of EIP-8479 (post-quantum data availability) now introduces a provisional `eth/76`. EIP-8437 still calls its
  version and message IDs "provisional". The authors of EIP-8408 themselves say measurements are needed. A second
  claim on `eth/76`, EIP-8518 (pull request #12713, opened 24 November 2026), was closed unmerged by its author on
  30 November. Its content moved into an open pull request (#12784, 1 December) that would make EIP-8437 an
  aggregate-only mempool transport, and pull request #12787 adapts EIP-8288 to the proof frames of EIP-8141. EIP-8479
  is again the only candidate for `eth/76`.
- *Push or fetch.* Push proofs to some peers every interval, or announce coverage and let peers fetch. Open items
  include the number of push peers, the interval against the prover's speed, who aggregates, caps per wrapper, and
  proof reuse (Csaba Kiraly, "EIP-8288: the networking side of recursive aggregation", ethresear.ch 26263). A cap of
  16 STARKs per block would limit privacy transactions to about 1.3 per second.
- *Scheme.* Until 5 December 2026 the choice was between adding `LEANSPHINCS` to the signature list of EIP-8141
  (EIPs PR #12616) and verifying signatures in the EVM through `ARBITRARY` (PR #12668). On 5 December pull request
  #12714 was merged: EIP-8141 lost its signature list and gained `PROOF` frames, which assert a claim that a verifier
  checks. Three protocol verifiers are built in, among them `LEANSPHINCS_VERIFIER` (6,772-byte signature, 23,500 gas);
  their addresses are "provisional devnet assignments". PRs #12616 and #12668 are still open but target the removed
  list. The ML-DSA precompile (EIP-8355) was declined for Hegotá; lattice supporters (ZKnox, Circle, Fireblocks, the
  ML-DSA EIP authors) still argue for standards and hardware-module compatibility (ethresear.ch 26003).
- *Inline or segregated witnesses.* The merged design carries the signature inside the transaction's proof frame.
  EIP-8504 (open PR #12672) would keep it beside the transaction, as EIP-8288's dependency triples do. LambdaClass
  compared four such designs on one client (ethresear.ch 26304, 27 November 2026): without aggregation a 200M-gas
  block holds 270-385 leanSPHINCS transfers (with the 7,740-byte signature of that month), against 7,677 with
  secp256k1. With a builder's proof it holds
  2,989-3,591, but building the block took 7.6-9.3 s, and peers still carry every raw signature. Open: whether proofs
  may be stripped from blocks and the mempool, and how a transaction keeps one identity when they are; LambdaClass's
  prototype of the merged design changed the transaction hash.
- *Key lifetime.* The debate of November was about 2^24 or 2^30 signatures per key. The scheme of 14 December answers it
  with two profiles (Section 26.11.2): a standard key may sign 130,687 times, an automated key 33,981,680 times. A
  verifier cannot tell them apart, and "Neither the verifier nor the protocol enforces" the limit. 130,687 signatures
  are about 100 a day for 3.6 years (our arithmetic). So wallets must count signatures and change the key in time.
  Who counts when several devices share one key is open. The audit is also asked whether the scheme is "a good fit
  for the intended use, transaction signing on Ethereum".

**What would settle it.** Measurements of the wrapper protocol on a testnet (the daisugi testnet runs EIP-8288 at
version 0.3), a rule for transaction identity when witnesses are stripped, and agreement among client teams on the
chain `eth/73` to `eth/76`, whose drafts are not scheduled for any fork.

**Background.** Chapter 39; Chapter 10.

### 43.5.2 Mempool views and announcements

**The question.** Should transaction announcements carry more metadata, and should nodes keep only part of the pool?

**Why it is hard.** More metadata helps scheduling but costs bytes on every announcement. Partial views save
bandwidth but make the pool easier to manipulate.

**The positions.** EIP-8077 (nonce in announcements) is Considered for Inclusion for Hegotá; frame transactions
(EIP-8141, Scheduled for Hegotá) change nonce semantics. EIP-8094 proposed a blob pool keyed by versioned hash (Declined for Hegotá in EIP-8081);
several "mempool sharding" proposals exist. CHAMP-style peer scoring stands against EIP-8070's rejection of normative
scoring.

**Background.** Chapter 11.

### 43.5.3 History, sync and state

- **Retention window.** Clients converged on 33,024 epochs, the consensus-layer window that applies until Gloas;
  the specifications point to `HISTORY_PRUNE_EPOCHS` = 14,299 epochs, the Gloas formula. Developers question the
  safety basis of the formula, and EIPs PRs 11601 (reorg depth) and 12188 (retention during non-finality) are
  pending (Chapter 12).
- **Who serves expired history.** `etha` (EIP-7801), the Portal history network inside execution clients, torrents
  and era files over HTTP all coexist. Nobody has committed to a mandatory mechanism; receipts are the pressure point
  for staking operators (Chapter 12).
- **snap/2** (EIP-8189): whether to roll out serving and syncing together, how long snap/1 lives, and the retention
  of block access lists (3,533 or 14,299 epochs, and whether lists of orphaned blocks are kept for reorg recovery)
  (Chapter 12).
- **Binary Engine API**: experimental for Glamsterdam, possibly mandatory in Hegotá; the benefit of HTTP/2 is unproven
  (Chapter 13).
- **Specification hygiene** in devp2p: pooled-transaction encoding for type 3 (PR #281), integer encodings of block
  access lists (PRs #284, #289), frame-transaction receipts (PR #283), an ENR `snap` entry (PR #287), EIP-8288 proofs
  in block bodies (PR #288) (Chapter 10). These are small, reviewable, and a good place to start (Section 43.12).
- **Freeze policy**: whether and when to set `QUANTUM_FREEZE_TIME` for accounts that never migrate. It is still
  "TBD" in EIP-8425, which by 6 December 2026 keeps only one recovery path, a proof of knowledge of the wallet seed
  (Chapter 39, Chapter 41).
- **How an account retires its ECDSA key in Hegotá**: by `SETCODEFROM` (EIP-8298), by a simpler alternative
  (EIP-7851, raised again on ACDE #250), or by a stored key that the protocol's default code checks (set-key, EIPs PR
  #12803, 3 December 2026). Measurements posted on 6 December (ethresear.ch 26358) find that either road leaves most
  permit tokens accepting the old key unless EIP-8151 also ships, and EIP-8151 was contested on ACDE #250 because of
  funds it could lock. The decision belongs to the Hegotá scope of 17 December (Chapter 39, Chapter 41).

## 43.6 Transport, identity and discovery

### 43.6.1 Node identity after elliptic curves

**The question.** What key identifies a node once a quantum computer can break secp256k1, what is the node ID, and
what replaces the 300-byte ENR? (Section 43.6.5 asks the same question for a classical attack, which was claimed in
December 2026 but not published.)

**Why it is hard.** A node must be found before it can be authenticated, and the record that lets it be found has
room for 300 bytes; no post-quantum signature fits in it or in a 1,280-byte discovery packet (Chapter 38). Discovery
and both handshakes rest on the same identity. A quantum attacker who can forge identities can impersonate bootnodes,
the signer of a DNS list, or a validator's trusted peers (Chapter 24, Section 24.9).

**The positions.** A KEM key with authentication that needs no signature (the "Tectonic" proposal for RLPx, March
2026) against a lattice signature such as ML-DSA (libp2p specs PR #710); one key for both layers or two keys with an
authenticated mapping. Node IDs will be hashes of the large keys; that much is agreed. For discv5 and the ENR no
proposal exists as of 18 November 2026. Our extrapolation, not a recorded position: any post-quantum discovery needs a
new identity scheme, a larger record or a hash commitment, and a KEM-based handshake.

**What would settle it.** A concrete post-quantum discv5 and ENR design with measured lookup costs on a large
simulated network; the author of the Nyx inventory announced "a specific migration plan focused on Discv5".

**Background.** Chapter 38; Chapters 8 and 18.

### 43.6.2 The execution-layer transport

**The question.** Should RLPx be upgraded in place, or replaced by QUIC with TLS?

**Why it is hard.** RLPx's cryptography has not changed since Frontier in 2015, and its encryption has been called
broken since about 2019. Every execution client must change at once if the handshake changes, but no fork is
needed. The priority is contested: Kamil says the execution-layer transport is not urgent; Felix (Geth) says it is
lower than accounts and validators but in progress, and a presentation by him was pending at ACDC #191.

**The positions.** The QUIC draft (devp2p PR #276, updated 2026-11-17) was written browser-first; node-to-node binding
and session resumption are unclear, and authors disagree on a PKIX extension against a stream-level identity proof.
ethp2p's issue #19 asks whether its handshake and the execution layer's can merge. No decision to deprecate RLPx
exists.

**What would settle it.** The execution-layer design announced on All Core Devs, and an interoperable implementation
in two clients.

**Background.** Chapter 9 (decision box "Patch RLPx, replace it, or leave it alone"); Chapter 32; Chapter 38.

### 43.6.3 Hybrid key exchange on libp2p Noise

**The question.** How exactly should libp2p's Noise handshake add ML-KEM, and when may a node refuse plain `/noise`?

**Why it is hard.** On QUIC, hybrid X25519MLKEM768 is negotiated by TLS libraries when both sides support it (an oral
estimate on the call of 12 November 2026 put this at about 80 % of the consensus-layer network; not a measurement).
The TCP path with Noise is still classical, and two designs compete.

**The positions.** `/noise-mlkem768-hfs/0.1.0` (libp2p specs #727) against a competing `Noise_hybridXX`; open details
are the protocol id, the placement of the hybrid token and the order of key derivation, ML-KEM-768 only, test vectors,
and whether post-quantum authentication of the static key is needed (specs #723). A hybrid stays secure while either
of its parts holds. In December 2026 the public warnings about undisclosed weaknesses named elliptic curves or
no algorithm at all, and the two AI laboratories that reported them said that their findings "do not affect NIST's
post-quantum standards" (Section 43.6.5).

**Background.** Chapter 38, Sections 38.5 and 38.6; Chapter 41, Section 41.3.

### 43.6.4 Discovery and connection management today

- **Turning off discv4** on the execution layer. Geth's maintainer wants it off by default; Nimbus will not turn it
  off unless other clients commit to discv5; Besu's mainnet default still includes v4; some Hive discv5 tests fail.
  Whether to tie the switch to Glamsterdam or do it client by client is open (Chapter 8).
- **Topic discovery** (TopDisc), merged into the devp2p specification in June 2026, is not deployed. Open: the
  parameter δ, conventions for topic identifiers, ENR key names, and a message-type collision with discv5.2 hole
  punching (Chapter 8, Chapter 18).
- **discv5 v5.2**: NAT hole punching, the notification packet, the id-nonce change, version-upgrade semantics, and
  Portal's multi-packet needs, all open since 2023 (Chapter 8).
- **NAT and reachability.** About half of the nodes that discovery shows cannot accept inbound connections. The
  consensus specification still says relay and AutoNAT use "will be specifically re-examined soon" (Chapter 4,
  Chapter 18).
- **mplex and the TCP fallback.** QUIC became primary in July 2026. The merged text still requires mplex on TCP;
  removal is Proposed in consensus-specs PR #3866, to follow Glamsterdam. Lodestar argues for QUIC only; others want a
  TCP fallback with yamux; some prefer to keep mplex (Chapter 17).
- **Light-client servers.** Serving is optional and inconsistent across consensus clients, and there is no discovery
  for light-client servers (Chapter 22).
- **The lean network.** Its specification has no discovery, no peer scoring and no Ping, MetaData or Goodbye; these
  were devnet simplifications, and no design for a public lean network exists (Chapter 30, Section 30.12).

### 43.6.5 The classical security of the elliptic curves in the networks

This problem is new in December 2026. The book assumed until then that the elliptic curves of the networks are safe
against classical computers and fall only to a quantum computer.

**The question.** How secure, against classical attackers, are the elliptic curves that Ethereum's networks use, and
what must change first if that security is lower than believed? The keys concerned are these. The node identities of
RLPx, discv4, discv5 and the ENR, and the libp2p identities of the consensus layer, are secp256k1 keys; RLPx also
derives its session keys by ECDH on secp256k1. Noise over TCP and TLS 1.3 over QUIC agree their session keys with
X25519, and X25519 is also the elliptic-curve half of the hybrid X25519MLKEM768. The libp2p TLS certificate key is
usually a P-256 key (Chapters 9, 17 and 38).

**What was said, and by whom.** No attack is published, and no key is known to be broken. These are the statements of
the first week of December 2026 (Chapter 25, the account of December 2026, quotes them in full):

- On 2 December the US government (ONCD, NSA and CISA) said that "American SI companies have disclosed discoveries
  that impact the security of some cryptography currently in use", and that these advances "do not present an
  immediate and widespread threat". "SI" is the statement's word for super intelligence. The statement names no
  algorithm and no curve.
- On ACDE #250 (3 December) Justin Drake of the Ethereum Foundation said: "We're looking at classical attack, so no
  quantum computer required on elliptic curves. We don't yet know exactly the details of the attack". On X the same
  day he wrote that secp256k1 "can no longer be considered unconditionally safe" and that "the attack runtime is not
  public". His figure of about 85 bits for secp256k1 is, in his words, a "speculative" guess.
- On 5 December Anthropic and OpenAI said that they had found "weaknesses in some of the cryptography that protects
  the internet", that the findings "do not affect NIST's post-quantum standards", and that they "are not publishing
  our methods".
- On 6 December the Ethereum Foundation wrote that BN254 "should now be treated as insecure, including against
  classical, non-quantum attackers", and that "Ethereum L1 is not at risk". BN254 is used by precompiles and SNARK
  verifiers, not by the network; the post gives no reason.
- Filippo Valsorda read the NSA advisory of 1-2 December as saying that 256-bit curves such as P-256 and X25519 are
  "likely broken or significantly weaker than we thought". That is his interpretation, "reading between the lines";
  the advisory text itself was not readable for this book.

None of the calls of that week (P2P #12, ACDE #250, PQ-CL #7) discussed transport or discovery keys.

**Why it is hard.** Without an algorithm or a runtime, nobody can say what an attack on one key would cost, so nobody
can rank the network's keys by risk. The book's plan of migration (Chapter 41) assumes that the curves fail only when
a quantum computer arrives: classical authentication was thought acceptable until close to that day, and only
recorded traffic was urgent. A classical attack, if it is real, would make both live impersonation and the decryption
of recorded sessions a question of cost, before any quantum computer exists (our reading). The hybrid key exchange on
QUIC would still protect session keys as long as ML-KEM holds, but the identity keys and the certificate keys are not
hybrid, and Noise over TCP, RLPx and discv5 are wholly classical. The post-quantum replacements are not ready either:
no design for a post-quantum discv5 or ENR exists (Section 43.6.1).

**The positions.** None is recorded for the networks. Drake wrote that "exclusive focus on PQAI" (post-quantum and
post-AI work) "is now IMO warranted" for Ethereum's researchers and developers,
and the fork plan narrowed Hegotá (Section 43.2.7). A client developer wrote in the ACDE #250 chat that "every warning
so far has been overhyped". Cloudflare wrote on 1 December that "nothing indicates a practical threat", and on
3 December moved its own timeline "to be fully post-quantum" from 2029 to 2027.

**What would settle it.** Publication of the attack: the algorithm, its runtime, and the curves it applies to. Then an
estimate of the cost per key type, and a decision on which network keys to replace first. On 3 December Drake said
on the call: "There's going to be an announcement from myself and from the Foundation and various other entities in
the coming hours". By 7 December only the BN254 warning had appeared.

**Background.** Chapter 25, the account of December 2026; Chapter 38; Chapters 9 and 17.

## 43.7 Privacy and attacks

### 43.7.1 Validator privacy

**The question.** Can the network hide which IP address hosts which validator, at an acceptable cost in latency and
spam resistance?

**Why it is hard.** In 2024, four rented machines and three days were enough to locate validators from subnet
subscriptions and first-seen timing, and no protocol fix has shipped since (Chapter 24). Anonymity, latency and spam
resistance form a triangle: delays that hide the sender cost time, and anonymous senders are hard to penalise. Faster
slots leave less room for Dandelion-style delays. The post-quantum drafts make it worse in one place: aggregators are
public one to two epochs in advance (Chapter 28, Section 28.7), and lean simulations noted that aggregators learn the
IP addresses of the validators that send to them.

**The positions.** More backbone subnets (affordable after consolidation), setups with several nodes, trusted
peering, secret single leader election (whose Whisk design was abandoned in 2026), and SPREAD (anonymous gossipsub, experimental, presented on P2P call #4,
ethresear.ch 25343). No consensus-specification change has been proposed.

**What would settle it.** A defence measured against the 2024 method on a test network, with its latency cost.

**Background.** Chapter 24, Sections 24.5 and 24.7.

### 43.7.2 Other attack surfaces that remain

- **Sybil resistance of discovery** still rests on the price of IPv4 /24 subnets; IPv6 makes addresses nearly free.
  Lookups can lie, and disjoint paths are allowed but not used by default. Cold boot is the weak moment of every
  scoring scheme (Chapter 24, Section 24.2.7).
- **Denial of service with expensive messages.** Post-quantum signatures are larger and slower to check, so every
  guard that checks a signature costs the victim more (Chapter 24, Section 24.9). Public aggregators need defences
  against denial of service, and the network needs defences against censoring aggregators and withholding proposers
  (Chapter 28).
- **Proposer privacy.** The secret leader election that was designed (Whisk) was removed from the specifications as
  stagnant in March 2026 (consensus-specs PR #4977; Abandoned). It also used elliptic curves and would not survive a
  quantum computer, so any future design must start again on post-quantum primitives (Chapter 24).

## 43.8 Measurement and tooling

The problems above end with "what would settle it", and most answers are measurements. This theme lists the
measurements and tools that are missing.

1. **A large, globally distributed devnet for post-quantum consensus.** Requested on the working-group call of
   17 November 2026; it would answer the four measurements of Section 43.2.1 and the proof-delivery question of
   Section 43.3.2. Lean devnets reached only tens to low hundreds of validators, and multi-subnet devnets never
   stabilised. The devnets of the `pq` branch planned from 8 December 2026 (pq-devnet-2 with 65,000 validators,
   according to forkcast, and two Waggle devnets) are a step towards this, still far below mainnet scale. A devnet-only
   setting, `X_COMMITTEE_COUNTS`, lets one network rotate through committees of 128 to 2,048 members; no results had
   been published by 7 December.
2. **Networking conformance tests for the consensus layer.** A developer proposed tests in the style of the
   execution-spec tests in June 2026; Geth's maintainer noted that devp2p has Hive tests and "something similar is
   needed for CL testing" (`discord-cl-networking.md`).
3. **Who propagates blocks.** Under MEV-Boost relays publish most blocks, under ePBS builders publish payloads and
   columns; the relay share in propagation was not measured in the sources (`slot-timeline-block-pipeline.md`).
4. **How many machines run Ethereum.** Crawlers count reachable nodes (8,115 consensus-layer and 9,546
   execution-layer nodes on 2026-11-17); the total may be about twice as large if the 2024 ratio of seen to
   reachable still holds, but no source measures it (Chapter 24, Section 24.8.5).
5. **The real benefit of `IDONTWANT`** and the copy factor of large messages (Sections 43.3.1-43.3.2).
6. **Simulators at scale.** The tools exist but their results are scattered: Shadow (used for the fast payload
   broadcast study), a planned 500-node ethshadow test, a simulator reported to reach 8,000 nodes on P2P call #5,
   `lean-shadow-fuzzer`, and the leanBench topology explorer. P2P call summaries are machine-generated and contain
   transcription errors, so figures from them need the recordings (`discord-el-networking-blobs-slots.md`). Two
   studies of November 2026 publish their method and data: SEACAST's research harness and its Shadow cross-check
   (Chapter 35), and the dc-networking Shadow study of post-quantum votes with 2,048 nodes (Chapter 36). Neither has
   been reproduced by another group, and SEACAST's harness code is not public. A third, Kamil Salakhiev's leansim
   (3,713 hosts under Shadow), publishes a report on broadcast designs for the aggregate proofs, the only public
   harness that ran several designs together; one candidate was removed from it on 1 December 2026 (Chapter 36,
   Section 36.8.9). On 3 December Csaba Kiraly ran it again with WOOF's variants and reproduced Kamil's figure at
   3,713 hosts, the first cross-check of these studies by a second person. The runs of early December add two more
   sources that nobody else can re-run: the PQ-DC strawman's Shadow runs, whose simulator is not committed and whose
   text is written by agents, and Kiraly's simulator Wavetank, which is not public.

## 43.9 The problems in one table

Table 43.1 ranks the most consequential problems across themes by how much depends on them, with the evidence that
would settle each.

Table 43.1 - Ten open problems that block the most (18 November 2026; rows 1, 4, 8 to 27 November; all rows except
10 to 7 December 2026; rows 3 and 5 to 22 December 2026)

| # | Problem | What depends on it | What would settle it | Chapter |
|---|---|---|---|---|
| 1 | PQ-Gasper or PQ-DC (both on branch `pq` since 29 November) | the whole post-quantum fork; slot length; aggregator design | the four network and proving measurements (the first simulated for one subnet, and for PQ-DC votes in the strawman); the devnets of 8 December, results not yet known; proposed deadline "end of January" | 31, 36 |
| 2 | Who aggregates, how chosen and paid | security and decentralisation of both designs | the head-vote part of EIP-8453; attack and cost analysis | 27, 28 |
| 3 | Proving budget in the slot | whether any design fits 12 s | leanVM benchmarks on aggregator hardware (0.9-1.6 s per 1,300 votes in December); mainnet-scale devnet | 27, 28 |
| 4 | Broadcast layer for large objects | proofs, payloads, columns | copy factors on gossipsub; ethp2p benchmarks; independent runs of SEACAST and of the Waggle bindings; devnet results for WOOF v1 (EIP-8529) on Waggle (proofs) | 20, 33-37 |
| 5 | Signature parameters: fixed at the 160-bit level since 14 December, under audit | every size in Part V; the registration contract | the result of the audit; a decision on 17 or 18 FORS trees, on 32-byte signing roots and on 128-bit aggregate proofs | 25-27 |
| 6 | Validator-set size | every load number | a roadmap decision, or a review of the finality participation cap (Proposed, 4 December) | 28, 31 |
| 7 | Node identity and discovery after ECC, and the claimed classical attack on elliptic curves | all connections, both layers | a post-quantum discv5 and ENR design, simulated; publication of the claimed attack | 25, 38 |
| 8 | Post-quantum transactions on the wire | the execution-layer mempool | measurements of the wrapper protocol (`eth/75`, EIP-8437); a rule for transaction identity with proof frames | 39 |
| 9 | Post-quantum data availability | blobs after KZG | proving role; draft benchmarks; one SNARK or two | 40 |
| 10 | Validator privacy | home stakers' safety | a measured defence | 24 |

Read the last column but one. Five of the ten problems wait for a measurement, not for an argument. That is the
practical lesson of Part 1: much of this work is open to anyone who can run a network and measure it carefully.

# Part 2. How to follow the research and take part

## 43.10 Where the work is discussed

Ethereum has no single place where decisions are made. Ideas start in forum posts and chat, become EIPs and
specification pull requests, and are decided on calls. You need to know all four kinds of place, because each one
shows a different stage.

### 43.10.1 The two forums

- **Ethereum Research, `ethresear.ch`.** Research posts, with a Networking category (category id 27; listing at
  `https://ethresear.ch/c/networking/27.json`). Most of the designs in Part V first appeared here: the registry post
  (ethresear.ch 25040), the folding measurements (26227), "Wen fast payload broadcast?" (25913), SPREAD (25343),
  RowDAS (25897), the networking side of EIP-8288 (26263). Posts are proposals, not decisions.
- **Ethereum Magicians, `ethereum-magicians.org`.** The discussion forum for EIPs. Every EIP names a
  `discussions-to` thread here, and there is an "EIPs networking" category (category id 64). The category "Protocol
  Calls & happenings" carries an automatic post for every call, with its agenda and, later, links to the summary.
  Plans that span forks also appear here: "An Ethlabs view on post-quantum and post-AI timelines: pqai27"
  (ethereum-magicians.org topic 30351) and "Thoughts on pqai, Hegota, and FOCIL" (topic 30421).

Both forums run Discourse, so every topic is available as Markdown at `https://ethresear.ch/raw/<topic_id>` and as
JSON at `.../t/<topic_id>.json` (`sources/RESEARCH_GUIDE.md`). The index in `sources/links.md` lists 462 topics on
networking, post-quantum cryptography, lean consensus, data availability, mempools, discovery and slot timing, as of
18 November 2026.

### 43.10.2 The calls

Table 43.2 - The calls that matter for networking (November 2026; ACD, P2P and PQ rows as of 7 December 2026)

| Call | Rhythm and scope | Where the agenda is | Where the record is |
|---|---|---|---|
| All Core Devs Execution (ACDE) | execution layer; fork scope and dates; #250 on 3 December 2026, #251 on 17 December (final Hegotá scope) | issues of `github.com/ethereum/pm` (#2316 for #250, #2336 for #251) | forkcast transcripts and machine-made summaries; the same files with the chat under `.github/ACDbot/artifacts/` in `ethereum/pm` |
| All Core Devs Consensus (ACDC) | consensus layer; fork scope; #193 on 10 December 2026 (consensus-layer Hegotá items, perhaps across both layers) | same (#2322 for #193) | same |
| All Core Devs Testing (ACDT) | devnets, testnets, readiness for Scheduled for Inclusion | same | same |
| P2P Networking | about every two weeks since 2026-05-20; both layers | `ethereum/pm` issues #2051 to #2302 (calls #1-#11) and #2326 (#12, 2 December 2026) | Magicians posts, e.g. topic 28500 (#1), 30433 (#11), 30557 (#12); forkcast transcripts (`p2p`) |
| PQ Interop | lean consensus devnets; calls #1-#49 | `leanEthereum/pm` | forkcast pages such as `forkcast.org/calls/pqi/031/` |
| PQTS breakout | post-quantum transaction signatures; #1 (Feb 2026) to #19 (25 Nov 2026) | Magicians, e.g. topic 27554 (kickoff) | Magicians, forkcast, EIPsInsight |
| PQ-CL breakout | post-quantum beacon-chain specifications; #1 (17 November 2026) to #7 (4 December 2026); #8 on 8 December | `ethereum/pm` issues #2304, #2310, #2319 (#5), #2321 (#6), #2333 (#7), #2335 (#8) | issue comments; forkcast transcripts (`pqcl`) |
| PQ-EL breakout | new series from 8 December 2026: the execution-layer post-quantum scope of Hegotá; weekly, 2 hours | `ethereum/pm` issue #2334 (#1) | expected under the series name `pqel` in `ethereum/pm` |

The P2P Networking call is the one closest to this book. Its agendas in 2026 covered cell-level deltas, the sparse
blobpool, ethp2p, SPREAD, attestation bundling, Waggle, RowDAS, EIP-8411, service discovery and decoupled consensus
simulations; call #11 (18 November 2026) had "Networking specs (Felix)" and an "XMSS signatures broadcast simulation" on
its agenda, with "8411, waggle discussions". No P2P call took place between 18 and 27 November 2026. Call #12 (2
December 2026) had "Silver p2p (Vlad) – PQ proofs broadcast: WOOF (Kamil) – PQ simulations with gossipsub (Sukun) –
SEACAST (Csaba)" on its agenda; the last item was not reached, and the call recorded no objection to building the proof
protocol on Waggle under the name WOOF (Section 43.3.1). A follow-up call on the techniques of WOOF was set for 3
December 2026 (machine summary); `ethereum/pm` holds no record of it. The commits of EIP-8529 of that day set the
techniques (Section 43.3.2). On ACDE #250 a proposal in the chat to hold one merged call of both layers every Thursday
found support, but it was not decided. Each `ethereum/pm` agenda issue usually holds the previous call's minutes as
well. The decoupled-consensus networking working group keeps its meeting notes, machine-made by the video-call software,
in the `ethereum/dc-networking` repository (Chapter 36, Section 36.3.1).

Two cautions about the records. The forkcast and Magicians summaries are machine-generated. They garble names: the
PQ Interop summaries write "Zim" for Zeam and "Reem" for Ream. They also get figures wrong, so check a number against
the recording or transcript before you use it. And a summary records what was said, not what was decided: "declared
dead" in a summary is a sentence on a call, not a change to a specification.

### 43.10.3 The R&D Discord

The Eth R&D Discord server (server id `595666850260713488`) is where client developers talk between calls. Its public
archive, `github.com/ethereum/eth-rnd-archive`, is updated weekly; the copy in `sources/discord/archive/` holds 165
channels and threads and 299,409 messages from 2019-07-02 to 2026-10-09. Table 43.3 maps the themes of Part 1 to channels.

Table 43.3 - Discord channels by theme

| Theme | Channels |
|---|---|
| Post-quantum consensus and aggregation | `#post-quantum` (mostly a mirror of a Telegram group by `bridge-bot`; the real author is in angle brackets), `#pos-consensus`, `#consensus-dev` |
| Dissemination | `#networking` (consensus layer), `#8411-fast-payloads`, `#epbs`, `#inclusion-lists`, `#shorter-slot-times`, `#8198-quick-slots` |
| Data availability | `#cell-level-deltas`, `#sparse-blobpool`, `#data-availability-sampling` |
| Execution-layer network | `#el-networking`, `#block-access-lists`, `#history-expiry`, `#8141-frames` |
| Discovery, sync, light clients | `#light-clients`, `#history-network`, `#beacon-network` |
| Testing and devnets | `#interop` threads, `#cl-testing`, `#el-testing`, `#testnets` |
| Process | `#allcoredevs`, `#eip-editing` |

Some channels that matter for history are archived in the "Channel Graveyard" category: `#libp2p` (to 2021),
`#discv5-focus` (to 2021), `#sync` (to 2021) and `#portal-network` (to 2021). Read them for the reasons behind old
decisions, not for the current state. New channels and threads appear for each EIP under discussion, and the newest
are not in the archive: the channel created on 2026-11-10 for the post-quantum consensus work, for example. Appendix G
describes how to export a channel.

### 43.10.4 The specification repositories and their branches

Table 43.4 - Where the specifications live (as of 7 December 2026)

| Repository | What it holds | Branches and folders to watch |
|---|---|---|
| `github.com/ethereum/consensus-specs` | beacon chain, p2p interface, fork choice | `specs/` on the default branch for forks (`specs/heze/` holds EIP-8483 since 5 December 2026); `specs/_features/` for features without a fork (e.g. `eip8198`, `eip8025`, and `eip7805`, FOCIL, since 5 December); branch `pq` with `specs/_features/pq` (PQ-Gasper, EIP-8530) and `specs/_features/eip8453` (decoupled consensus, since 29 November); branch `pq-dc`, unchanged since 17 November |
| `github.com/ethereum/execution-apis` | Engine API, JSON-RPC | Engine API files per fork (e.g. Amsterdam) |
| `github.com/ethereum/devp2p` | RLPx, discv4, discv5, `eth`, `snap` | open pull requests (#276 QUIC; #281-#289 hygiene) |
| `github.com/ethereum/EIPs` | all EIPs, including fork meta EIPs | merged Drafts EIP-8530 (post-quantum consensus signatures) and EIP-8483 (registration), both 3 December; open pull requests for drafts (e.g. #12604, EIP-8479; #12792, EIP-8529, WOOF; #11905, EIP-8334 over Waggle; #12535, #12671 and #12674, changes to EIP-8411) |
| `github.com/libp2p/specs` | gossipsub, Noise, TLS, QUIC | open PRs #653-#737 (gossipsub extensions, Waggle #732, hybrid Noise, ML-DSA peer IDs) |
| `github.com/ethereum/dc-networking` | the decoupled-consensus networking working group: posts, reports, simulations of post-quantum votes | `posts/` (drafts, dated), `research/` (reports; some marked "provenance: agent"), `research/strawman/` and `overview.md` (the PQ-DC strawman of 3-4 December, written by agents) |
| `github.com/cskiraly/seacast-spec` (renamed from `informed-diffusion-spec` on 18 November 2026) | SEACAST: executable specification, bindings, formal models, toy simulator | releases (v0.12.0 on 22 November 2026; v0.13.0-rc.1) and the CHANGELOG |
| `github.com/cskiraly/eth-networking-studies` | Csaba Kiraly's studies with data tags | tags such as `bytes-a-slot` and `vote-mtu` (7 December 2026) |
| `github.com/ethereum/execution-specs` | executable execution-layer specification | `devnets/<upgrade>/<version>` branches |
| `github.com/leanEthereum/leanSpec` | lean consensus (`lstar`) | archived on 2026-11-29 (commit `657c740`); its README points to EthLib; the frozen text remains the record of the lean devnets |
| `github.com/ethereum/EthLib` | Lean 4 library: formally verified Ethereum primitives, encodings, networking and beacon-chain definitions | named as leanSpec's successor, but on 7 December 2026 it held no `lstar` modules, and on 4 December it removed its leanXMSS and leanSPHINCS modules. EthCLLib (Etheorem project, ethresear.ch 26283) is a different Lean framework |
| `github.com/leanEthereum/leanVM` | the proving system | the README's benchmarks; `doc/leanvm` for the proof system, `formal/` for its security statement |
| `github.com/ethereum/lean-xmss` and `github.com/ethereum/lean-sphincs` | the two signature schemes (since 14 December 2026) | `formal/Scheme/Spec.lean`, the normative specification; `formal/Statements` for costs and security; the README for the state of the audit |
| `github.com/ethp2p/ethp2p` | ethp2p specification and Go reference | adoption drafts and open issues (#7, #12, #19) |

Two roadmap pages complete the picture: the strawmap (`strawmap.org`, version of 2026-11-02), which places features in
forks I*, J*, K* and L*, and `pq.ethereum.org`, the post-quantum roadmap and workshop pages. Both are drafts by
Ethereum Foundation researchers. A placement there is a plan, not a schedule.

## 43.11 How to read a proposal critically

Every chapter of this book used one method: write down the constants, do the arithmetic, place the result on the time
line of the slot, and say what its status is. The same method works on a document you meet for the first time.

### 43.11.1 What to look at first

Before you read the argument, answer four questions from the document's frame.

1. **What kind of document is it, and what is its state?** A research post, an EIP (with an EIP status: Draft,
   Review, Last Call, Final), a pull request (open, merged, or on a feature branch), or a call summary. The `pq` and
   `pq-dc` drafts are unmerged branches; Chapter 31 noted that the `pq` branch was "not merged, not reviewed". A merged
   feature specification in `_features/` is still not a fork.
2. **When was it written, and what changed since?** Dates drift. EIP-7773 still listed a Hoodi activation date for
   Glamsterdam after the fork on Hoodi had been postponed; forkcast's projected activation of 2026-12-02 was a planning
   assumption that a later call contradicted (`slot-timeline-block-pipeline.md`). By 7 December forkcast showed
   2027-01-26, the mainnet date pencilled in on ACDE #250, which holds only if the Hoodi fork of 15 December goes
   well. The saved copy of the pqai27 post
   is dated 17 November, but its first reply is dated 12 November (Chapter 31).
3. **What does it change on the wire?** New topics, new messages, new fields, new limits. This is where a networking
   engineer can judge a proposal fastest.
4. **Who wrote it, and who has to implement it?** A proposal from one client team that needs all clients to change
   has a long road; Section 43.12 shows the road.

### 43.11.2 Check the constants

Copy every constant from its source, with the instance it belongs to. The book met six different post-quantum signature
sizes in seven weeks: 2,536 bytes (leanSig in leanSpec, Poseidon, 52-byte key), "about 1.17 KiB" (EIP-8292, an instance
that is not fully explained), and four versions of leanXMSS over Keccak, with 2,404, 1,556, 1,894 and 2,264 bytes. Only
the last one is current (22 December 2026). The others live on in simulations, EIP texts and forum posts. A claim
that "PQ votes are 1.2 KB" and a claim that "they are 2.4 KB" can both be true; the question is which instance a
design is built on, and on which date. Two texts can even give the same key in a different order. The specification
of leanXMSS puts the public parameter first and the root second, while a comment in the `pq` branch says the
opposite. Also look for placeholders: `LEANDA_GUEST_VERIFICATION_KEY_HASH` = "TBD" in EIP-8479, `SUBNET_COMMITTEES` =
"TBD" in EIP-8292, or the lean `GOSSIP_DIGEST = "12345678"`. A placeholder means the design question behind it is
open.

### 43.11.3 Redo the arithmetic

Recompute every derived number. Two examples from this book show why.

> **Example.** A post-quantum consensus call cites 6.25 MiB per slot of aggregation proofs. Redo it: 64 proofs ×
> 100 KiB = 6,400 KiB = 6.25 MiB. Now check the input. The proof for 1,400 signatures measured on the day of the call
> was about 209 KiB, so 64 × 209 KiB = 13,376 KiB, about 13 MiB. The cited figure is correct for its assumption, and
> the assumption is half the measured size. Both numbers are useful; only one is a measurement. And measurements
> move too: a week later the same benchmark gave 204 KiB. In December its input changed to 1,300 signatures with wider
> hash values, and the proof system got a larger field. On 22 December the proof has 252 KiB, so 64 proofs are
> 15.75 MiB. Always note the commit, the date and the input.

> **Example.** The Tectonic post on a post-quantum RLPx handshake prints today's RLPx sizes as 385-485 bytes and
> 312-412 bytes in a figure, while its text says "800 B". go-ethereum's real sizes are 384-483 bytes for `auth` and
> 317-416 bytes for `ack` (Chapter 38). The design may still be good; its size comparison must be redone before you
> use it.

Watch also for counts that hide a factor: the number of copies each node uploads (4 at the measured low end for
small messages, up to 7-8 in the corrected model, Chapter 19), or the number of validators (786,795 today, one
million in many design documents).

### 43.11.4 Place it on the time line of the slot

A message that is small enough may still arrive too late. Ask at what offset from the start of slot N the message is
created, by which deadline it must arrive, and what else uses the same seconds. Under Gloas the deadlines are
fractions of the slot: attestations at 25 %, aggregates and the payload at 50 %, payload-timeliness votes at 75 %.
A proposal that adds proving work between two deadlines, as the first PQ-Gasper draft did with 3 s between the vote
deadline and the aggregate deadline, must show that the work fits on the hardware it assumes. The current draft
staggers its aggregators and gives each a fixed 2.4 s between its cut-off and its broadcast (Chapter 28). The lean
devnets are the warning: 800 ms
in the specification, 3-4 s on the network. And a proposal that shortens the slot must say which deadline it
shrinks: quick slots would have cut the 3 s for proving to 2.5 s (Chapter 31).

### 43.11.5 Label the status

Finish by giving the mechanism one label from the book's list: Mainnet, Scheduled, Specified, Devnet, Proposed,
Idea, Abandoned. Most confusions in discussions come from mixing them. "Hybrid TLS is deployed" is true for
consensus-layer QUIC connections where both libraries support it; it is false for Noise over TCP and for all of devp2p
(Chapter 38). "Potuz's exploration shows Gasper may be viable" is a statement with no public data behind it
(Chapter 31). Write such facts down with their status and date, and re-check them when you return to the topic.

> **Common mistake.** Treating an EIP's status as a fork decision. An EIP in Last Call (EIP-8070, for example) is
> close to a final text, but that says nothing about which fork includes it. Inclusion is a separate track, described
> next.

## 43.12 How a proposal moves from idea to fork

### 43.12.1 The usual path

A change to the protocol usually passes through these steps:

```mermaid
flowchart TD
    I1["<b>idea</b><br/>chat, call<br/>status: Idea"]
    I2["<b>research post</b><br/>ethresear.ch<br/>status: Proposed"]
    I3["<b>EIP draft +<br/>Magicians thread</b><br/>status: Specified<br/>(draft)"]
    P["<b>Proposed for Inclusion<br/>(PFI)</b><br/>someone opens a PR to<br/>the fork's meta EIP"]
    C["<b>Considered for<br/>Inclusion (CFI)</b><br/>client teams intend<br/>to try it on devnets"]
    S["<b>Scheduled for<br/>Inclusion (SFI)</b><br/>stable devnet,<br/>near-final spec, tests"]
    M["<b>public testnets,<br/>then mainnet</b><br/>Included"]
    D["<b>Declined for<br/>Inclusion (DFI)</b><br/>possible from any<br/>stage, per fork"]
    I1 --> I2 --> I3
    I3 -- "feature spec:<br/>consensus-specs<br/>specs/_features/..." --> P
    P --> C --> S --> M
    P -.-> D
    C -.-> D
    S -.-> D
```

Each box is one step, with the book's status label of the mechanism where the step changes it. The dashed arrows
show that a fork can decline the EIP at any of the inclusion stages.

The inclusion stages come from EIP-7723, "Network Upgrade Inclusion Stages" (a Meta EIP in Last Call). Its rules
that matter most for a reader of call notes:

- Every stage applies to **one** network upgrade. Proposals do not carry over: an EIP declined for Hegotá may be
  proposed again for the next fork.
- **Anyone** may draft the upgrade's meta EIP, and "someone MUST open a pull request" to add an EIP to its Proposed
  for Inclusion list. The proposer should be the contact for the whole cycle.
- **Considered for Inclusion** "signals that client developers intend to attempt to include the EIP in devnets"; it is
  "similar to 'concept ACK'" and "not sufficient to result in deployment to mainnet".
- **Scheduled for Inclusion** needs strong intent and maturity: a devnet that has shown stability (for example no
  critical bugs for at least a week), a specification "close to final (no placeholder values or pending design
  decisions)", tested interactions with other EIPs, and adequate test coverage. Testing calls review eligibility;
  ACDE or ACDC ratify it.
- **Declined for Inclusion** may happen at any stage if client teams are against the EIP for that upgrade.
- Upgrade devnets are named `upgradeName-devnet-version`.

The Hegotá cycle of autumn 2026 shows every stage on networking items: FOCIL (EIP-7805) and frame transactions
(EIP-8141) Scheduled for Inclusion; fast payload broadcast (EIP-8411), bundled attestation propagation (EIP-8334) and
mempool announcement metadata (EIP-8077) Considered; the key registry (EIP-8483) Proposed; quick slots (EIP-8198)
moved from Considered to Declined; RowDAS (EIP-8371), the blob-aware mempool (EIP-8094), optional execution proofs
(EIP-8025) and the ML-DSA precompile (EIP-8355) Declined (`slot-timeline-block-pipeline.md`,
`pq-threat-roadmap-transport.md`, EIP-8081, Chapter 39). In December the cycle reopened. On ACDE #250 (3 December
2026) FOCIL's champions withdrew their support for it as headliner, and the execution clients agreed; the formal
removal waits for ACDC #193 on 10 December. The registry, EIP-8483, entered the Heze specification on 5 December,
and the final scope of Hegotá is due on 17 December. The meta EIP can lag the calls: on 27 November 2026 EIP-8081
listed neither EIP-8411 nor EIP-8334, although the transcript of ACDC #190 records both decisions, and on 6 December
it still listed FOCIL as Scheduled and did not list EIP-8483.

### 43.12.2 Changes that need no fork

Much of the network changes without a fork, because peers negotiate it. Hybrid key exchange arrived on
consensus-layer QUIC through library defaults. Gossipsub partial messages were turned on by default by one client.
Turning off discv4 needs what the sources call "implementation consensus": clients agreeing to change defaults, often
tied to a fork as a forcing function but not part of it. New `eth` versions are negotiated per connection. ethp2p's
planned first step is a test deployment in one client. For these changes the decisive places are the P2P Networking
call, the client repositories and the specification repositories, not the meta EIP.

### 43.12.3 Changes that need a large plan

The post-quantum migration does not fit one EIP. It moves through plans (pqai27), working groups (the PQ-CL and,
since 8 December 2026, the PQ-EL breakouts), specification branches (`pq`, which since 29 November also holds
decoupled consensus, and the older `pq-dc`), a registry EIP (EIP-8483) specified in Heze since 5 December 2026, the
signature EIP of the `pq` branch (EIP-8530, 3 December 2026), and roadmap placements on the strawmap. The written
EIP can lag its branch: EIP-8530 still described leaves bound to slots after the branch had dropped them. Chapter 41
shows how these pieces depend on each other. When you follow it, track the branches and the breakout agendas; the
meta EIP will show the result last.

## 43.13 How an engineer can contribute

The sources show five ways in which engineers outside the core teams already take part. None of them needs
permission.

1. **Run a devnet and report what you see.** Multi-client devnets can be started with the Kurtosis
   `ethpandaops/ethereum-package`; lean clients with `blockblaz/lean-quickstart` or `ReamLabs/pq-devnet-package`.
   Upgrade devnets and their bugs are discussed in the `#interop` threads and on the testing calls; the slot
   explorer `ethpandaops/dora` and the traffic generator `ethpandaops/spamoor` help to see and load a devnet.
2. **Simulate.** Most open problems of Part 1 need simulations with realistic latency, bandwidth and adversaries.
   Shadow (`shadow/shadow`) runs real client code on simulated networks; `libp2p/unified-testing` targets libp2p and
   ethp2p implementations; `kamilsa/lean-shadow-fuzzer` fuzzes lean clients under Shadow; the leanBench topology
   explorer (`bench.leanroadmap.org/topology.html`) models aggregation topologies. A simulation of 25,000 messages of
   2.5 kB on 16 subnets, or 1,024 on one topic, would answer part of measurement (1) of Section 43.2.1. The
   experiments of this book (`experiments/gossip-sim`, `attestation-bandwidth`, `erasure-coding`, `hash-sigs`,
   `kademlia-sim`, `wire-formats`) are starting points; Chapter 44 explains them.
3. **Measure the live network.** Crawlers and listeners are open source: `dennis-tra/nebula`, `migalabs/armiarma`,
   `probe-lab/hermes` (a gossipsub listener), `probe-lab/eth-das-guardian` (PeerDAS custody), `ethpandaops/xatu`
   (monitoring pipeline), `cskiraly/fast-ethereum-crawler`. The missing measurements of Section 43.8 (relay share in
   propagation, the copy factor of large messages, the number of unreachable machines) are open to anyone with these
   tools and a careful method. Say where your instrument stands; Chapter 24, Section 24.8 explains why.
4. **Work on clients and specifications.** The devp2p hygiene pull requests (#281-#289), the open questions of
   EIP-8070 and EIP-8288, and the ethp2p issues (#7, the Leopard specification for other languages; #12, payload
   adoption; #19, handshake convergence) are concrete and reviewable. A second implementation of the current ethp2p
   wire format would answer its "interoperability is untested" in one step. Comment on the EIP's Magicians thread;
   review the pull request on GitHub.
5. **Write tests.** Hive (`ethereum/hive`) already tests devp2p and discv5. Its discv5 tests were "quite red" in
   April 2026, one of the reasons why the discv4 sunset is slow (Chapter 8). Networking conformance tests for the consensus layer were proposed but do not
   exist yet.

When you bring results to a call or a forum, bring them in the form this book has used: constants with their sources,
arithmetic shown, a place on the slot's time line, and a status. Call agendas are issues in `ethereum/pm`, and the
P2P Networking agendas of 2026 made room for research results next to client updates: a networking simulator,
Chainscope's map of node IDs, SPREAD, and simulations of decoupled consensus.

## 43.14 Back to the map

Chapter 1 opened with a question: how do thousands of computers that do not trust each other find each other, pass
every new block and every vote to everybody within a few seconds, and do so on home internet connections, with no
machine in charge?

For today's network the book has given the answer, decision by decision: two peer-to-peer networks, discovery tables
defended by the price of IP addresses, a gossip mesh with scores, subnets and BLS aggregates, columns sampled instead
of blobs downloaded, and a slot cut into deadlines. On 18 November 2026 that answer works for about 790,000
validators, 8,115 reachable consensus-layer nodes and 9,546 reachable execution-layer nodes.

For the post-quantum network the question is the same, but every word in it has become harder. "Find each other":
the record that lets a node be found has 300 bytes, and no post-quantum signature fits; and since December 2026 even
the classical security of the curves under today's records is in public doubt, though no attack is published. "Pass
every vote": a vote is about 2.4 kilobytes instead of 240 bytes, and votes can no longer be added together. "Within a
few seconds": the compression of votes takes seconds of many-core proving. "On home connections": under PQ-Gasper the
two subnets a home node relays carry 2 × 1,537 votes × 2,408 bytes × 4 copies ≈ 29.6 MB per slot, while a 20 Mbit/s
uplink sends 2.5 MB/s × 3 s = 7.5 MB before the 3 s deadline. "No machine in charge": the aggregators that make the
numbers fit are few, public and well equipped.

The designs that answer these points exist on paper. Most of them have not met a real network. Section 43.9 showed
that half of the top problems wait for a measurement, so the next answers will come from devnets, simulators and
crawlers. A reader who can write down the constants, multiply, place the result on the time line of the slot and
label its status can produce those answers, not only read them. Chapter 44 is where to start.

## Summary

- As of 18 November 2026 the most consequential open problem is the choice between PQ-Gasper and PQ-DC for the first
  post-quantum fork; both sides agree it is an empirical question that four network and proving measurements would
  settle.
- Aggregation by proofs moved the hard problem to the aggregators: who they are, how they are chosen and paid, and
  whether proving fits between two deadlines are all open, and no draft specifies a reward. The drafts also make
  aggregators public in advance, while validator privacy has had no protocol fix since the 2024 deanonymisation.
- The broadcast layer must carry megabytes of small votes and proofs of hundreds of kilobytes; whether gossipsub is
  extended, joined by a coded broadcast, or replaced by ethp2p is not decided, and ethp2p itself lists open questions
  from chunk authentication to admission control. Waggle and SEACAST joined the candidates in 2026, and a simulation
  of 24-25 November 2026 found that gossipsub cannot carry one PQ-Gasper subnet to home nodes (Chapters 34 to 36).
- By 7 December 2026 both consensus designs lived in one branch, the choice between them had a proposed deadline
  ("end of January"), and three devnets were set for 8 December: one on gossipsub and two on Waggle, whose proof
  protocol WOOF v1 is EIP-8529, a segmented announce and pull.
- On 14 December 2026 the signatures got their long-term security level of 160 bits and a normative specification:
  2,264 bytes for leanXMSS, 6,772 for leanSPHINCS. Open are the audit, the number of FORS trees, the 32-byte signing
  roots of votes, and the aggregate proof, which stays at 128 bits.
- The fork plan changed in the first week of December 2026: FOCIL's champions withdrew it as headliner of Hegotá,
  the key registry entered the Heze specification, and the decisions on the scope are pending for 10 and
  17 December.
- Data availability after KZG has a draft (EIP-8479) but no assigned prover, no benchmark of its own construction and
  no fork; near-term scaling waits on partial messages, the sparse blobpool and reconstruction.
- On the execution layer, the drafts after `eth/72` were chained on 23 November 2026 (`eth/73` to `eth/76`), EIP-8141
  carries post-quantum signatures in proof frames since 5 December, and EIP-8288 would turn the mempool into a second
  aggregation network with its own open push-or-fetch design.
- No design exists for post-quantum discovery and the ENR, and the execution layer has not chosen between upgrading
  RLPx and moving to QUIC. A classical attack on elliptic curves was claimed on 3 December 2026 but not published;
  no key of the networks is known to be broken, and the calls of that week did not discuss what it means for them.
- The work is discussed on two forums, on the All Core Devs, P2P Networking and post-quantum breakout calls, in the
  R&D Discord, and in specification branches; call summaries are machine-made and must be checked against
  transcripts.
- Inclusion in a fork follows the stages of EIP-7723 (Proposed, Considered, Scheduled, Declined, Included) for each
  upgrade separately; many network changes need no fork and move through client defaults.
- The book's method (constants, arithmetic, the slot's time line, status) is the way to read a proposal and the way
  to contribute the measurements that most problems wait for.

## Sources and further reading

Specifications and EIPs

- EIP-7723, Network Upgrade Inclusion Stages (`EIPS/eip-7723.md` in https://github.com/ethereum/EIPs; discussion
  https://ethereum-magicians.org/t/eip-7723-network-upgrade-inclusion-stages/20281) - the PFI, CFI, SFI, DFI stages.
- https://github.com/ethereum/consensus-specs/tree/pq/specs/_features/pq - the PQ-Gasper draft; at commit `4aa9b2e`
  (15 December 2026) with the 2,264-byte signature, the padded signing root and the leaf counter of the validator guide.
- https://github.com/ethereum/lean-xmss (commit `d0c79c5`) and https://github.com/ethereum/lean-sphincs (commit
  `c0a5af0`), both of 22 December 2026 - the normative specifications, the security theorems and the audit notes.
- https://ethereum-magicians.org/t/why-160-bits-should-be-ethereums-long-term-security-level/30775 - the reasons for
  the level.
- https://ethereum-magicians.org/t/notes-on-comparison-between-leansphincs-vs-bonsai-vs-shrincs/30776 and
  https://ethresear.ch/t/160-bit-leansphincs-parameter-cliffs-17-vs-18-fors-trees-16-6-6-hypertrees-and-the-5x-calldata-floor-overhang/26451 -
  the debate about 17 or 18 FORS trees.
- https://github.com/ethereum/consensus-specs/tree/pq-dc/specs/_features/pq - the PQ-DC draft of 17 November 2026,
  unchanged since; the current version is EIP-8453 on the `pq` branch (next line).
- https://github.com/ethereum/consensus-specs/tree/pq/specs/_features/eip8453 - EIP-8453, decoupled consensus, on the
  `pq` branch since commit `241e84f19` (29 November 2026).
- EIP-8530, "Post-Quantum Consensus Signatures" (`EIPS/eip-8530.md` in https://github.com/ethereum/EIPs, Draft of
  3 December 2026; discussion https://ethereum-magicians.org/t/30592) - the EIP form of the `pq` branch; read the
  thread for front-running and the decision against lattices.
- `specs/heze/beacon-chain.md` in https://github.com/ethereum/consensus-specs (commit `ebb848c`, 21 December 2026) -
  EIP-8483 inside Heze. EIP-8394, the new deposit contract: https://ethereum-magicians.org/t/pq-deposit/30728. EIP-8559,
  the file of used leaves: https://ethereum-magicians.org/t/leanxmss-signing-protection-interchange/30778.
- https://notes.ethereum.org/@kamilsa/rk_I4TMJme - "Fast leanVM Proof Broadcast" (WOOF), draft EIP of 23 November
  2026: aggregate proofs in pieces on Waggle (Chapter 34, Section 34.6).
- https://github.com/ethereum/EIPs/pull/12792 - EIP-8529, the same design in the EIPs repository, with a push window
  and a request delay of 0 since 3 December 2026 (head `d8b7046`, 4 December).
- https://github.com/ethereum/EIPs/pull/12809 and https://ethereum-magicians.org/t/30606 - the finality participation
  cap for PQ-DC (Proposed, 4 December 2026).
- https://github.com/kamilsa/leansim/blob/8c91059d/leansim-html/reports/proof-propagation-report.html - leansim's
  report on proof propagation, and https://github.com/kamilsa/leansim/pull/3, the pull request that would put SEACAST
  back (Chapter 36, Section 36.8.9).
- https://github.com/ethereum/devp2p - devp2p specifications and open pull requests (#276 QUIC, #281-#289).
- https://github.com/libp2p/specs - gossipsub extensions, hybrid Noise, ML-DSA peer IDs (open PRs).
- https://github.com/ethereum/execution-apis - Engine API, including the open questions of EIP-8070.
- https://eips.ethereum.org/EIPS/eip-8070 - sparse blobpool, with its "Open points".
- https://github.com/ethereum/EIPs/pull/12604 - EIP-8479, post-quantum PeerDAS (draft).
- https://github.com/leanEthereum/leanSpec and https://github.com/leanEthereum/leanVM - lean consensus (archived on
  29 November 2026) and the proving system; read the leanVM README for current benchmarks (commit `652b0d5b`,
  22 December 2026).
- https://github.com/ethereum/EthLib - the Lean 4 library that the leanSpec README names as its successor.
- https://github.com/ObolNetwork/pqdv - Obol's analysis of distributed validators with leanXMSS ("What we ask of
  Ethereum").
- https://github.com/ethp2p/ethp2p - ethp2p specification, reference code and open issues.
- https://github.com/libp2p/specs/pull/732 - the Waggle draft and its review (Chapter 34).
- https://github.com/ethereum/EIPs/pull/12671, https://github.com/ethereum/EIPs/pull/12674 and
  https://github.com/ethereum/EIPs/pull/12535 - the open changes to EIP-8411 (Chapters 34 and 35).
- https://github.com/ethereum/EIPs/pull/11905 - EIP-8334, bundled attestation propagation, in its Waggle form.
- https://github.com/cskiraly/seacast-spec - SEACAST's executable specification, formal models and toy simulator.
- https://github.com/ethereum/dc-networking - the decoupled-consensus networking repository with the simulations of
  post-quantum votes (Chapter 36) and, since 4 December 2026, the agent-written PQ-DC strawman (`overview.md`,
  `research/strawman/`).
- https://github.com/sukunrt/go-waggle/tree/woof - Pollinate, a vote protocol on Waggle (`pollinate/pollinate.md`).

Forum posts and plans

- https://www.potuz.net/posts/pq/ - Potuz, "My Thoughts on the PQ Roadmap" (2026-11-09): the case for PQ-Gasper first.
- https://ethereum-magicians.org/t/30351 - Ethlabs, pqai27: post-quantum consensus in Hegotá.
- https://ethereum-magicians.org/t/30421 - "Thoughts on pqai, Hegota, and FOCIL".
- https://ethereum-magicians.org/t/28778 - EIP-8292, PQ attestation aggregators: read its open questions.
- https://ethereum-magicians.org/t/30186 - EIP-8483, post-quantum material registration.
- https://ethresear.ch/t/25040 - the public-key registry design space and its open questions.
- https://ethresear.ch/t/26227 - folding against full-verifier recursion: measurements and negative results.
- https://ethresear.ch/t/25913 - "Wen fast payload broadcast? Segment, code, push, pull".
- https://ethereum-magicians.org/t/29613 - EIP-8411 discussion.
- https://ethresear.ch/t/seacast-fast-lean-sampled-broadcast-for-ethereum-with-an-executable-spec-and-a-formal-model/26167
  and its living version https://notes.ethereum.org/@cskiraly/seacast - SEACAST and the one-simulator comparison.
- https://ethresear.ch/t/26263 - "EIP-8288: the networking side of recursive aggregation".
- https://notes.ethereum.org/@cskiraly/woof-protocol-variants - Kiraly's runs of WOOF's variants, with withholding
  peers (3 December 2026).
- https://notes.ethereum.org/@cskiraly/pq-vote-mtu and https://notes.ethereum.org/@kamilsa/r1dqD6wqMg - the MTU
  budget of post-quantum votes, and "Crossing the MTU Is Not the Goal".
- https://notes.ethereum.org/@cskiraly/pq-slot-over-seacast - a whole post-quantum slot over SEACAST (draft,
  5 December 2026; its simulator is not public).
- https://ethresear.ch/t/26285 - Wagner, post-quantum DAS with improved provable security (the two-SNARK variant).
- https://ethresear.ch/t/26304 - LambdaClass, four designs for post-quantum transactions in Hegotá, measured.
- https://ethresear.ch/t/26358 - in-place account migration and the permit tokens that still accept ECDSA.
- https://ethresear.ch/t/26292 and https://ethereum-magicians.org/t/30522 - Jihoon Song on FOCIL and the PQ transition.
- https://ethresear.ch/t/26003 - "Post-Quantum Lattice or Hash-Based: One Question, Two Right Answers".
- https://ethresear.ch/t/19157 - attestation traffic and gossiping `AttestationData` separately.
- https://ethresear.ch/t/25343 - SPREAD, anonymous gossipsub.
- https://ethresear.ch/t/25897 - RowDAS.
- https://ethresear.ch/t/24202 - blob streaming and tickets.
- https://ethereum-magicians.org/t/30167 - EIP-8479 discussion.

Calls

- https://github.com/ethereum/pm/issues/2310 - PQ-CL breakout agenda (November 2026): 16 subnets, four aggregators.
- https://ethereum-magicians.org/t/28500 and https://ethereum-magicians.org/t/30433 - P2P Networking calls #1 and #11.
- https://github.com/ethereum/pm/issues/2326 and https://ethereum-magicians.org/t/30557 - P2P Networking call #12
  (2 December 2026); transcript, chat and machine summary in forkcast,
  https://github.com/ethereum/forkcast/tree/12987333/public/artifacts/p2p/2026-12-02_012.
- https://github.com/ethereum/pm/issues/2319 and https://github.com/ethereum/pm/issues/2321 - PQ-CL breakouts #5
  (27 November 2026) and #6 (1 December 2026); transcripts in forkcast,
  https://github.com/ethereum/forkcast/tree/495d23a/public/artifacts/pqcl/2026-12-01_006 (#6).
- https://github.com/ethereum/forkcast/tree/495d23a/public/artifacts/acdc/2026-11-26_192 - ACDC #192 (26 November
  2026), where the review of Hegotá's scope was set for two weeks later.
- https://github.com/ethereum/pm/issues/2316 - ACDE #250 (3 December 2026): FOCIL withdrawn as headliner by its
  champions, the claim of a classical attack, the Glamsterdam date pencilled in; transcript and chat under
  `.github/ACDbot/artifacts/acde/2026-12-03_250/` in the same repository.
- https://blog.ethereum.org/2026/12/01/glamsterdam-hoodi-reschedule - the Glamsterdam fork on Hoodi on 15 December
  2026; "The mainnet activation date has not yet been decided."
- https://github.com/ethereum/pm/issues/2333 - PQ-CL breakout #7 (4 December 2026): one-tree leanXMSS, leaf checks
  removed, registrations for Hegotá, the devnets of 8 December; records under `artifacts/pqcl/2026-12-04_007/`.
- https://forkcast.org/calls/p2p/009/?summary=notes - forkcast page of P2P call #9 (machine-made summary).
- https://forkcast.org/calls/pqi/031/ - an example PQ Interop call page.
- https://github.com/leanEthereum/pm - lean consensus project management, devnet plans and meeting notes.
- https://ethereum-magicians.org/t/27554 and https://ethereum-magicians.org/t/30431 - PQTS breakouts: kickoff and #19.

Statements on elliptic curves, December 2026 (Section 43.6.5; Chapter 25 quotes them in full)

- https://www.cisa.gov/news-events/news/joint-statement-recent-advances-cryptographic-and-cybersecurity-capabilities -
  joint statement of ONCD, NSA and CISA, 2 December 2026.
- https://www.anthropic.com/news/joint-statement-cryptography - joint statement of Anthropic and OpenAI, 5 December
  2026.
- https://blog.ethereum.org/2026/12/06/bn254-security-warning - the Ethereum Foundation's BN254 warning, 6 December
  2026.
- https://x.com/drakefjustin/status/2128545577956782355 - Justin Drake's post of 3 December 2026 (read for this book
  through a mirror).
- https://words.filippo.io/nsa-advisory/ - Filippo Valsorda's reading of the NSA advisory, 2 December 2026.

Roadmaps, archives and tools

- https://strawmap.org - the strawmap (version of 2026-11-02): fork placements, not schedules.
- https://pq.ethereum.org - post-quantum roadmap and workshop pages.
- https://github.com/ethereum/eth-rnd-archive - public archive of the Eth R&D Discord.
- https://bench.leanroadmap.org/topology.html - leanBench topology explorer for aggregation.
- https://github.com/ethereum/hive, https://github.com/ethpandaops/ethereum-package, https://github.com/shadow/shadow,
  https://github.com/libp2p/unified-testing - test harness, devnets and simulation.
- https://github.com/dennis-tra/nebula, https://github.com/probe-lab/hermes, https://github.com/ethpandaops/xatu -
  crawling and listening to the live network.
- In this repository: `sources/links.md` (forum, Discord and repository index), `sources/discord/archive/INDEX.md`
  (channels), `sources/notes/*.md` section 6 of each file (open questions with their sources).

