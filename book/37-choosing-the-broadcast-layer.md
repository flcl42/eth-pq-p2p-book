# Chapter 37. Choosing the broadcast layer

> **In one paragraph.** Four chapters of this book describe, one at a time, the candidates for moving Ethereum's large
> objects and its post-quantum votes and proofs: gossipsub with its extensions, ethp2p's erasure-coded broadcast,
> Waggle with its three bindings (one of them WOOF), and SEACAST. For Izar, the first post-quantum fork of the
> consensus layer, there is an answer: gossipsub as today, with optional improvements. For everything later the choice
> is open, and it is several choices at once. This chapter separates the questions, puts the candidates side by side
> in tables with the same rows, collects every comparison that ran them in one harness, does the arithmetic for the
> home node, and ends with criteria, scenarios and decision boxes. Afterwards you can make a choice, defend it on a
> call, and name the evidence that would change it.

**You need:** Chapters 19 and 20 (gossipsub), Chapter 23 (partial messages for data columns), Chapters 32 and 33
(ethp2p), Chapter 34 (Waggle and its bindings), Chapter 35 (informed diffusion and SEACAST), Chapter 36 (post-quantum
votes on the wire, especially Sections 36.8.9 and 36.11). **You will meet again:** Chapter 38 (secure channels, under
every carrier), Chapter 40 (data availability after KZG), Chapter 41 (migration), Chapter 42 (the decision catalogue),
Chapter 43 (open problems, Section 43.3).

> **Status (23 December 2026).** No new broadcast protocol is in a scheduled fork.
>
> - **Izar** (no date yet) has PQ Orbit: 256 whole votes per slot and no aggregate proofs (Chapter 31, Section 31.6).
>   Its base case is gossipsub as today (ACDC #194, 22 December).
> - **Hegotá** (no date yet) has none of the new broadcasts. EIP-8411 (payload chunks) and EIP-8334 (bundled votes)
>   were declined for it on 10 December (ACDC #193).
> - **Waggle** was merged into `ethereum/network-specs` on 11 December as an experimental specification. WOOF, the
>   proof protocol on it, is EIP-8529, an open pull request. It ran on two devnets in December.
> - **A later fork with aggregate proofs** (PQ-Gasper or PQ-DC) has no date, and its broadcast is not chosen.
>
> Sizes in this chapter: a leanXMSS signature is 2,264 bytes (the scheme is under audit), a vote 2,408 bytes, the
> reference proof of one committee 252 KiB (258,048 bytes). Simulations keep the sizes they were made with, and the text
> names them.

## 37.1 The problem: five questions under one name

Two calls of December 2026 seem to contradict each other. On 2 December Kamil Salakhiev asked the peer-to-peer call: "I
think we also had an agreement, at least in Mumbai, that, yeah, we want to build new protocols on top of Waggle. ...
Anyone is against that?" The transcript records no objection. On 22 December, on the call that scheduled the first
post-quantum fork, Mikhail Kalinin said: "Let's just say that we have the P2P stack as we have it today, and it's not
gonna change." Again the call was "broadly in agreement". (All call quotations in this chapter come from automatic
transcripts published by forkcast; their wording is approximate, and our corrections stand in brackets.)

Both statements are right, because they answer different questions. The first was about aggregate proofs on a devnet.
The second was about the votes and blocks of Izar, which has no aggregate proofs. "Which broadcast protocol should
Ethereum use?" sounds like one question. It is at least five:

1. **Which object?** An execution payload of about 1 MiB (up to 10 MiB), a blob column, a post-quantum vote of about
   2.4 kB (Chapter 28), a beacon block with 0.6 to 2.3 MB of signatures (PQ Orbit), an aggregate proof of 200 to
   300 kB, a block with a proof inside.
2. **Which carrier?** What moves bytes between two peers: gossipsub's one stream per peer, Waggle's one stream per
   topic, ethp2p's own QUIC streams.
3. **Which rules?** Who pushes what to whom, who announces, who asks, and when: gossipsub's mesh, EIP-8411's push
   phase, SEACAST's tiers, ethp2p's emit planner.
4. **Which coding?** None, or an erasure code such as Reed-Solomon at rate one half.
5. **Which commitment?** What the producer signs, so that each piece can be checked on its own. This one is fixed in
   consensus objects, so it is the hardest to change later.

The naive way to choose is to run one benchmark and take the fastest protocol for everything. It fails for two
reasons. First, the objects differ by a factor of about 400 in size, and the size decides which mechanism pays.
Chapter 33 (Section 33.8.2) showed it in the book's own model: for a 1 kB message, chunked and coded strategies needed
0.70 to 0.90 s to reach every node against 0.31 s for the plain mesh, while for 2 MB on home links they were several
times faster. Second, the names in the debate sit on different layers. "Is WOOF faster than SEACAST?" compares two
sets of rules that can run on the same carrier. "Is Waggle faster than gossipsub?" compares a carrier with a carrier
plus its rules. Chapter 34 (Section 34.7) called this the difference between framework and policy. jxs, a Waggle
co-author and gossipsub maintainer, said it on the call in his own way: "all these names now are just confusion X on
top of Y. Y on top of Z".

This chapter therefore first takes the decision apart (Sections 37.1.1 to 37.1.4), then describes each candidate on
one page (37.2), lines them up in tables (37.3), follows a payload out of the home node in Lisbon (37.4), reads every
comparison that ran several of them together (37.5), looks at attacks (37.6), goes object by object (37.7), records
who says what (37.8) and what nobody knows (37.9), and ends with a way to decide (37.10).

### 37.1.1 The layers of the decision

Four words carry the rest of the chapter. Chapter 34 defined the first two; we repeat them here.

- The **carrier** (or transport) moves messages between two peers. It knows topics and streams. It does not decide
  which peer gets which piece.
- The **rules** (also called the **schedule**, the **dissemination logic**, or the **policy**) decide whom a node
  pushes a piece to, when it announces what it holds, whom it asks, and when it gives up and asks someone else.
- The **coding** decides whether a receiver needs every piece (plain chunks, also called **segmentation**) or any k
  of n pieces (an erasure code).
- A **binding** maps one application's objects and rules onto one carrier. EIP-8411 over Waggle is a binding; so is
  SEACAST's gossipsub binding.

Figure 37.1 places the four candidates on these layers.

Figure 37.1 - The candidates placed on the layers of the decision (23 December 2026)

```mermaid
flowchart LR
    subgraph GS["gossipsub"]
        direction TB
        g1["<b>object</b><br/>whole message;<br/>parts for columns;<br/>chunks proposed"]
        g1 --> g2["<b>coding</b><br/>none"]
        g2 --> g3["<b>rules</b><br/>mesh D = 8,<br/>IHAVE, IWANT,<br/>IDONTWANT"]:::shown
        g3 --> g4["<b>carrier</b><br/>one stream<br/>per peer"]
    end
    subgraph EP["ethp2p"]
        direction TB
        e1["<b>object</b><br/>any object,<br/>small ones<br/>whole"]
        e1 --> e2["<b>coding</b><br/>Reed-Solomon,<br/>16 + 16 pieces"]
        e2 --> e3["<b>rules</b><br/>forward early,<br/>one sender<br/>a piece, ENOUGH"]:::shown
        e3 --> e4["<b>carrier</b><br/>own QUIC<br/>streams"]
    end
    subgraph WG["Waggle, bindings"]
        direction TB
        w1["<b>object</b><br/>payload, vote<br/>and proof<br/>chunks"]
        w1 --> w2["<b>coding</b><br/>none, RS<br/>in PR 12674"]
        w2 --> w3["<b>rules</b><br/>one set per<br/>binding: 12671,<br/>EIP-8334, WOOF"]:::shown
        w3 --> w4["<b>carrier</b><br/>Waggle: one<br/>stream per topic"]
    end
    subgraph SC["SEACAST"]
        direction TB
        s1["<b>object</b><br/>payload,<br/>columns, block<br/>proof (draft)"]
        s1 --> s2["<b>coding</b><br/>RS rate 1/2<br/>after<br/>compression"]
        s2 --> s3["<b>rules</b><br/>tiers 1 to 4,<br/>cards 1 to 17"]:::shown
        s3 --> s4["<b>carrier</b><br/>a binding:<br/>stream, Waggle,<br/>gossipsub, QUIC"]
    end
    GS ~~~ EP ~~~ WG ~~~ SC
    classDef shown stroke-width:4px
```

Read each column from top to bottom: what travels, how it is coded, which rules move it, and what carries it. The
thick borders mark the rules, the layer where most of the measured differences come from (Section 37.5). Two
columns share a carrier: SEACAST has a Waggle binding, and Waggle's bindings and SEACAST's tiers are competing rule
sets on that one carrier. All carriers except ethp2p's run on ordinary libp2p connections over TCP or QUIC; ethp2p
shares a QUIC connection with libp2p but needs QUIC (Chapter 32, Section 32.5).

### 37.1.2 Who decides what, and when

Each object has its own owner, forum and clock. Table 37.1 collects what is written down. Where no date is recorded,
the table says so.

Table 37.1 - The decisions on the table, object by object (23 December 2026)

| Object | What the specifications say today | Open proposals | Fork or track | Who decides, and where |
|---|---|---|---|---|
| Execution payload (ePBS envelope) | one gossipsub message on `execution_payload` (EIP-7732, Gloas) | EIP-8411 chunks on gossipsub (merged Draft); on Waggle (EIPs PR #12671); with a descriptor and Reed-Solomon (PR #12674) | no fork; EIP-8411 was declined for Hegotá on 10 December | ACDC for inclusion; EIP authors and client teams for the wire |
| Beacon block with single signatures (PQ Orbit, 0.59 to 2.33 MB) | one gossipsub message on `beacon_block` | EIP-8554, chunks on the same topic (EIPs PR #12890); EIP-8577, chunks with bitmaps on Waggle (EIPs PR #13020); a block that names signatures instead of repeating them (idea) | Izar, with gossipsub as the base case | ACDC and the PQ-CL breakouts |
| Post-quantum single votes, PQ Orbit (256 per slot) | one gossipsub topic for all nodes (`specs/izar/`) | none needed, as far as the developers see today | Izar, Scheduled | decided at ACDC #194 (22 December) |
| Post-quantum single votes of all validators (about 25,000 per slot) | 16 gossipsub subnets on the `pq` branch | Pollinate on Waggle (specification of 2 December); the paced pull of the PQ-DC strawman (agent-written); SEACAST in Kiraly's full slot | a fork after Izar, no date | PQ-CL breakout calls; for PQ-DC, the dc-networking group |
| Post-quantum aggregate proofs (about 200 to 300 kB) | gossipsub; on EIP-8453 the aggregate topic is marked as still to be specified | WOOF (EIP-8529, PR #12792) on Waggle; SEACAST and its SW-Pull+2 profile; the whole proof on gossipsub | the same later fork; devnets pq-devnet-2 to 4 ran, pq-devnet-5 is planned with WOOF | PQ-CL breakouts and P2P calls |
| Post-quantum block's proof (PQ-Gasper, PQ-DC) | whole block on gossipsub | SEACAST branch `pq-block-type`; EIP-8554 | the same later fork | not assigned |
| Blob columns and cells | `data_column_sidecar` on gossipsub, Partial Messages for cells (Fulu and Gloas partial-columns) | SEACAST as a schedule for cells (described as "a use of SEACAST, not a rival" in an agent-written research file) | deployed path; changes per fork | consensus-specs maintainers and client teams; PeerDAS calls |
| Bundled BLS attestations (EIP-8334) | not specified | partial-messages variant (consensus-specs #5464, open); Waggle variant (EIPs PR #11905) | no fork; declined for Hegotá on 10 December | ACDC |

Which later design comes, PQ-Gasper or decoupled consensus (PQ-DC), decides which of these objects exist at all.
Chapter 36 (Section 36.9) explains why the two load the network so differently.

### 37.1.3 What the calls of December settled, and what not

**For Izar (ACDC #194, 22 December 2026).** The call first scheduled PQ Orbit and then discussed the network. Potuz
wanted to exclude new protocols for the block and to limit its size. Francesco D'Amato agreed, because PQ Orbit is "a
fast path". Kamil and Mikhail Kalinin wanted to keep options open. Kalinin's words became the result: the present stack
is "the worst case", but "I don't think we should agree that we will not use them if we have them". So a client may ship
an improvement if it works beside unchanged peers, and the fork does not wait for it. Section 36.11.6 has the decision
box, with the exact quotations.

**For the proofs of a later fork (P2P call #12, 2 December).** Kamil asked two questions. The first: "I think we kind of
have the consensus that we don't want to use gossip-sub." After a pause: "No one disagreeing, that's good." The second
was the question about Waggle quoted above. Felix Lange of the Geth team framed the outcome: "for the
proof aggregation, it will anyway become some kind of custom protocol", so "let's just go with this ... WOOF thing,
and then we can totally optimize it a bit later". Asked whether this was a decision for version 1, Kamil said yes, "It's
not for mainnet, definitely". Csaba Kiraly: "Don't call it final." Kamil: "it's final for the devnet, for the upcoming
devnet". Be careful with summaries of this call. The machine-made one speaks of "the Mumbai agreement"; the book found
no written record of that agreement.

**The rules inside WOOF.** On 3 December Kamil set its push window (`PUSH_PHASE`) and its request delay to 0. The EIP
says that "only the aggregator pushes chunks" and that "the protocol is essentially a segmented announce-and-pull
protocol". From 8 to 12 December three devnets on the same machines compared gossipsub, WOOF with a push window, and
WOOF as it now stands (Section 37.9 has the box about the baseline, Table 36.16 the results). For pq-devnet-5 the group
"might just stick with WOOF" (Kamil, P2P call #13, 16 December).

So on 23 December 2026:

- **Settled for Izar:** votes and blocks travel on gossipsub, and optional improvements are welcome.
- **Settled for devnets only:** the aggregate proofs travel on WOOF over Waggle, without a push phase and without
  erasure coding.
- **Open for Izar:** how many signatures a block may hold, and whether anybody builds an improvement in time.
- **Open for later forks:** the votes of all validators, the block's proof, the payload, erasure coding, and the version
  of the proof protocol for mainnet.

### 37.1.4 Which candidates exclude each other

Because the candidates sit on different layers, most of them can be stacked. Their authors say so in their own words.

- Csaba Kiraly, reviewing EIPs PR #12671 on 19 November: "As agreed, Waggle fits EIP-8411 well as its low-level
  transport, but I don't think it fits as protocol logic", and "I agree with Waggle as the transport, not with the
  dissemination logic this PR puts on it."
- The SEACAST living post (version 3, 26 November): "SEACAST is not bound to gossipsub ... Its bindings carry them on a
  libp2p stream of their own, on Waggle, on gossipsub's wire with or without gossipsub's Partial Messages Extension
  ..., and, as a draft, on native QUIC. Another transport needs only another binding."
- PR #12674, Csaba Kiraly's draft stacked on #12671, invites such rules into the binding: "Leaving them to nodes lets
  clients adopt better scheduling one release at a time, without a fork and without waiting for their peers". Since
  December its text recommends SEACAST's schedule and uses SEACAST's messages.
- Daniel Knopik, author of #12671, on 27 November: "Yes, waggle builds upon libp2p and does not care about the
  underlying transport".

Not everyone accepts the stacking. jxs on 2 December: "seacast has contradictions in it, in the sense that you cannot
say that it builds on top of gossip-sub, and also on top of Waggle", and "You either want segmentation, or you don't
want segmentation." Felix answered with a reading that the author did not contest: "When Csaba says you can put
seacast on top of gossip Sub, he doesn't actually mean running Gossip Sub ... you can use the messages of
gossi[psub]", and "Csaba is working right now on a more minimized spec ... And this optionality will, at some point,
disappear." Csaba: "Yeah, yes."

Table 37.2 sums up which pairs combine.

Table 37.2 - Which candidates can be combined (23 December 2026)

| Pair | Combine? | How, or why not |
|---|---|---|
| gossipsub and Waggle | yes, side by side | Waggle is another libp2p protocol on the same connections; EIP-8334 even has upgraded nodes copy votes between the two topics of a subnet ("bridging", Chapter 34, Section 34.5) |
| gossipsub and SEACAST | yes, with limits | SEACAST's gossipsub binding uses gossipsub's messages with SEACAST's own rules; "The gossipsub binding has compromises" (Kiraly, 1 December); it cannot send a header to one link only (`pq-block-type` branch) |
| Waggle and SEACAST | yes | SEACAST's Waggle binding (`seacast-bindings.md` §3) replaces the draft's dissemination prose with SEACAST's rules; seacast-go has a `bindings/waggle` module, "experimental" |
| Waggle bindings and SEACAST rules | competing for the same slot | #12671's push phase and SEACAST Tier 3 are two rule sets for one binding; #12674 makes the rules a recommendation so that either can run |
| gossipsub and ethp2p | yes, side by side | one QUIC connection carries both stacks (Chapter 32, Section 32.5); two lean clients built experimental paths, off by default, for an older wire format (Section 32.12) |
| ethp2p and Waggle or SEACAST | not as written | no binding exists between them |

Two conflicts are real and cannot be stacked away. **The commitment**: whatever the producer signs fixes the chunking
for everybody (the next decision box). **The stack**: ethp2p's broadcast runs only on its own QUIC streams, so a
client that adopts it carries a second protocol stack beside libp2p, and a peer reachable only over TCP cannot take
part (Chapter 32, Section 32.4).

> **Design decision: which commitment goes into the bid**
>
> - **The question.** What does the builder sign, so that every chunk of the payload can be checked on its own before
>   the whole payload exists? Whatever goes into the bid is consensus data, so it fixes the chunking for every client
>   until the next fork. Raised by EIP-8411 (September 2026) and by PR #12674 (19 November 2026).
> - **The options.** (a) EIP-8411's `payload_chunks_root`: a depth-6 Merkle root over exactly 64 plain chunks. (b) PR
>   #12674's descriptor: scheme, chunk count, chunk size and root (`PayloadChunksDescriptor`), plus an
>   `envelope_root`, so that consensus checks only the envelope and "Only networking uses `payload_chunks`". (c)
>   SEACAST's own descriptor, with its Reed-Solomon code over the compressed bytes. (d) ethp2p's Merkle root over 16 +
>   16 coded pieces, which the builder's signed bid would commit to (a proposal note). (e) No new commitment: the
>   whole envelope stays one signed message, as in Gloas. A variant that would put the payload root into the bid and
>   drop the envelope signature (consensus-specs #5820) was closed unmerged on 26 November 2026.
> - **The choice and the reason.** Not decided. EIP-8411's authors chose 64 "for forward compatibility in case we
>   decide to extend protocol erasure coding via `c-kzg`, which segments data into 64 chunks and extends them to 128".
>   PR #12674 argues for (b): because consensus fixes only the descriptor's fields, a new chunking scheme can ship by a
>   client upgrade, without a fork. For proofs the same question has a draft answer: WOOF has the aggregator sign an
>   `AggregateHeader` that holds a `proof_chunks_root` over 64 chunks (Chapter 34, Section 34.6).
> - **If we had chosen differently.** With (a), a 10 MiB payload has chunks of 163,840 bytes, and adding a code later
>   needs a fork. With (b), the bid grows by 49 bytes over #12671 (81 over Gloas), and each proof grows from 6 to 11
>   hashes, 192 to 352 bytes per chunk: for a 1 MiB payload in 64 plain chunks, 64 × 160 = 10,240 more bytes, about 1
>   %. With (c), the root commits the builder's compressor output, so a node that got the payload elsewhere cannot
>   rebuild and serve the chunks unless every client reproduces one compressor "byte for byte" (Chapter 35, Section
>   35.6). With (d), each piece proves itself with 162 bytes, but the pieces are large: one sixteenth of the object,
>   64 KiB for a 1 MiB payload (Section 32.9). With (e), every relay waits for the whole payload before forwarding,
>   which is the cost that all the measurements of Section 37.5 put at several times the chunked time on home links.
> - **Status.** EIP-8411 (option a): Specified as a Draft EIP, declined for Hegotá (10 December 2026), in no fork.
>   PR #12671 and PR #12674 are open drafts. WOOF's commitment (proofs) is Proposed, in EIP-8529. For the beacon block,
>   EIP-8554 proposes the same kind of descriptor as (b), as a field of the block body.

## 37.2 Each candidate on one page

Each page answers the same questions: what problem the candidate sets out to solve, its one main idea, what travels on
the wire, what a client must build, where it stands, its strongest argument in its authors' words, and the weakness
its own authors admit. The chapter that explains it in full is named at the top.

### 37.2.1 Gossipsub and its extensions (Chapters 19, 20 and 23)

- **Problem.** A general publish-subscribe protocol for whole messages, built to survive Sybils and spam.
- **Main idea.** Each topic has a mesh of D = 8 peers (bounds 6 and 12). A node validates a whole message and pushes it
  to its mesh; it announces message IDs to D_lazy = 6 other peers at each heartbeat of 0.7 s (IHAVE), and peers ask
  for what they lack (IWANT). Version 1.2 adds **IDONTWANT**, a notice that cancels a copy before it is sent. Version
  1.3 adds an Extensions control message. The **Partial Messages Extension** lets an application define parts of a
  message and exchange bitmaps of the parts it has and wants; a node "SHOULD respond with only parts the peer doesn't
  have" (Chapter 20, Section 20.7.2).
- **What travels.** Whole messages; for columns, cells and their bitmaps; in EIP-8411's merged text, 64 payload chunks
  as 64 messages on the topic `execution_payload_chunks`.
- **What a client must build.** Nothing for whole messages. Partial Messages is already in the Go, Rust and Nim
  libraries. EIP-8411's base text needs a new topic and its validation. EIP-8554 cuts the beacon block into chunks of
  16 KiB on the topic `beacon_block` and needs a new field in the block.
- **Local improvements.** Some changes need no agreement, because the messages stay the same. Kiraly's
  **Gossipsub-Plus** asks one announcer at a time instead of all, and spreads its announcements over the heartbeat. His
  **Gossipsub-PushPull** goes one step further: a node pushes to at most two mesh peers and announces to the rest. It
  uses the old messages, but the peers must be ready for it, so it needs a common switch or a new field (Chapter 20,
  Sections 20.7.6 and 20.7.7).
- **Where it stands.** **Mainnet** as `/meshsub/1.1.0` (consensus-specs, phase0: D = 8, D_low 6, D_high 12, D_lazy 6,
  heartbeat 0.7 s), and the base case for Izar. IDONTWANT is not in the consensus specifications, but clients run it.
  Partial Messages for columns is Specified, on by default in Lighthouse on mainnet since October 2026, and rolling out
  in other clients. Further proposals (topic streams #729, choke #681, v1.4 #654, v2.0 #653) are open. So are
  Gossipsub-Plus and Gossipsub-PushPull (network-specs #345 and #346, experimental, 26 December).
- **Strongest argument.** It is the only candidate in every client, with independent implementations in at least eight
  languages and five years of mainnet under attack (Chapter 20, Section 20.10). Potuz: "whatever monster gossipsub is,
  it is what we have right now, if we can ship with gossipsub PQ we should" (PQ-CL #6 chat, 1 December). With few
  proofs it was also as fast as the new protocols on the devnets of December (Table 36.16).
- **The weakness its maintainers admit.** jxs, in the chat of 27 November: "if we are segmenting/chunking, it doesn't
  make sense to use Gossipsub, Gossipsub was created for full messages". Store-and-forward makes latency grow with size
  times hops, and the mesh sends about D copies of everything (Chapter 20, Section 20.9).

### 37.2.2 ethp2p's erasure-coded broadcast (Chapters 32 and 33)

- **Problem.** Broadcast large objects so that relays forward pieces before they can rebuild the whole, and so that no
  receiver waits for one particular last piece.
- **Main idea.** The origin cuts the object into 16 data pieces and adds 16 parity pieces (Reed-Solomon). Any 16
  distinct pieces rebuild the object. The pieces are the leaves of a Merkle tree, so a relay can check a piece by itself
  and forward it before it has the rest. A receiver lets only one sender at a time bring a given piece, and when it has
  16 it says `ENOUGH`. SEACAST's papers, and this chapter, call the coded broadcast of ethp2p **ECBroadcast**.
- **What travels.** One unidirectional QUIC stream per piece. The stream describes itself: topic, object, Merkle root,
  parameters, the piece's proof, and an **evidence** field, with which the application decides whether the root is the
  right one. `ENOUGH` and the bitmaps of pieces held and expected are datagrams (Section 32.9).
- **What a client must build.** A second stack on QUIC, beside libp2p on the same connection, and a Reed-Solomon codec
  compatible with the Go library.
- **Where it stands.** **Proposed.** One implementation, in Go, rewritten on 7 December 2026 (described here at commit
  `22d4397`, 17 December). Two older ports speak an earlier wire format. No EIP and no fork include it; the strawmap of
  14 December 2026 places "p2p unification" in the column L*, around the middle of 2029. No harness for proofs ran it.
- **Strongest argument.** Coding replaces bookkeeping. A receiver needs any 16 pieces, not particular ones, so it does
  not have to track who holds what. In the authors' own simulation of a 2 MiB object on 500 nodes the median delivery
  took 1,649 ms, against 8,533 ms for gossipsub with whole messages.
- **The weakness its authors admit.** The Merkle root proves each piece, but nothing proves that the pieces form one
  consistent code; only the check of the rebuilt object finds a cheating origin. Payloads over ethp2p are still a
  `proposal` note.

> **Note on the numbers.** The tables of Sections 37.3 and 37.5 contain comparisons made in autumn 2026. Where they say
> "ECBroadcast", the runs used the ethp2p code of that time, with sessions and other parameters. Nobody has repeated
> them with the code of December.

### 37.2.3 Waggle and its three bindings (Chapter 34)

- **Problem.** Gossipsub routes each piece of an object as an independent message, with its own ID, announcement and
  IDONTWANT, and no message can say "I hold everything except chunks 17 and 40" (Section 34.1).
- **Main idea.** A carrier for objects rebuilt from pieces. One libp2p stream per topic and peer, opened with a
  `TopicSubscription`; one data message, `ObjectPieces{objectID, piecesMetadata, pieces}`, whose fields are opaque
  bytes. No mesh, no scoring, no numbers. The rules live in **bindings**:
  - **the payload binding**, EIP-8411 over Waggle (PR #12671): the builder pushes each chunk to 2 tracking peers;
    every other node pushes for 250 ms after its first valid chunk, announces a `have` bitmap at most 50 ms late, and
    after 100 ms requests missing chunks, one per peer, again after 500 ms plus 16 µs per byte (Section 34.4). PR
    #12674 (**Wildcomb**), stacked on it, adds a descriptor and a Reed-Solomon scheme and replaces the messages and
    the rules by SEACAST's; the rules are only a recommendation;
  - **the vote binding**, EIP-8334 over Waggle (PR #11905): new votes to 8 random peers every 20 ms, index lists to 2
    random peers every 100 ms (Section 34.5);
  - **the proof binding**, WOOF (**EIP-8529**, in ethereum/EIPs pull request #12792): 64 proof chunks under a signed
    `proof_chunks_root`, rarest chunk first, and the signed header sent once to each peer not known to hold it
    (Section 34.6). Its push window and request delay are 0, so only the aggregator pushes, and every other node
    announces and requests at once.

  Two more sets of rules run on Waggle. In **announce and pull** of the whole proof, a node announces a proof only once
  it holds all of it, and peers request it; WOOF does the same with pieces ("segmented announce and pull").
  **Pollinate** (Sukun Tarachandani, spec of 2 December) is for single votes: nodes send bitlists of the
  votes they hold to many peers and peers pull the ones they lack (Chapter 36, Section 36.8.10). And EIP-8577 (PR
  #13020) names Waggle as the preferred transport for the chunks of a large beacon block (Section 36.11.7).
- **What a client must build.** One libp2p protocol (`/waggle/1.0`) and each binding. No scoring comes with it; the
  bindings say that a REJECT "SHOULD penalize" the sender without giving a score function.
- **Where it stands.** Waggle: **Specified, experimental** (`broadcast/waggle.md` in `ethereum/network-specs` since 11
  December 2026) and **Devnet** (pq-devnet-3 and 4). The payload binding: **Proposed** (open draft pull request),
  without a fork. The vote binding: a draft EIP in an open pull request, without a fork. WOOF: **Devnet**, EIP-8529 in
  an open pull request, without a fork.
- **Strongest argument.** It is small, and every byte of control traffic on a topic is one the binding chose to send.
  Per-topic streams avoid head-of-line blocking between topics on QUIC; the topic is named once per stream and the
  object once per message (Section 34.7.2). Kamil on why not plain request-response streams: they need "additional
  multi-stream select And spend one RTT for that. Waggle doesn't have that". jxs on its origin: "Waggle started after
  following the ... partial messages, learnings, and ... What we gathered from doing cell deltas ... acknowledging the
  fact that we needed segmentation".
- **The weakness its authors admit.** EIP-8411: the chunk count of 64 "is not derived from measurement". WOOF: "The
  dissemination parameters are those proposed for execution payloads over Waggle, and were not tuned for proofs."
  go-waggle's specification (19 November): "How to limit damage a single peer can do by sending too many garbage
  attestations?" EIP-8529: an invalid proof reaches most nodes before anyone can check it, and the aggregator is not
  penalised.

### 37.2.4 Informed diffusion and SEACAST (Chapter 35)

- **Problem.** "A megabyte from a home uplink in three seconds" (Section 35.1): rules for coded pieces that let a home
  builder publish in time and keep every node's uplink busy with useful bytes.
- **Main idea.** Compress, then code at rate one half. Push each chunk to a few peers (R = 2 minus the peers known to
  hold it), announce it to the rest, let peers ask one announcer at a time, exchange bitmaps of holdings, and keep one
  window of chunks in flight per node, sized to its uplink. The rules are numbered **cards** (17 of them) grouped in
  four **tiers**. **Informed diffusion** is the name of the earlier studies that built tiers 1 to 4; **SEACAST** is the
  protocol that grew from them, with object types for payloads, columns and, as a draft, the post-quantum block's
  proof.
- **What travels.** Holdings bitmaps (HAVE), offers (IHAVE), asks (WANT), chunks with their proofs, and promises;
  chunks of about 12 kB for a 1 MiB payload; 56-byte chunk IDs.
- **What a client must build.** The scheduler with its windows, asks, promises and guard; a Reed-Solomon codec, whose
  speed matters ("a plain table-driven implementation takes about 0.3 s, more than coding gains", Section 35.10.4);
  and one binding.
- **Where it stands.** **Proposed.** Newest release v0.13.0 (27 December 2026), in which `seacast.md` states the whole
  protocol and SEACAST Lite is frozen. An executable specification, formal models of SEACAST Lite, and several
  research implementations (seacast-go, a Rust library, a Prysm branch, Gattaca's `pq-silver`). A
  devnet image `pq-devnet-0-seacast` exists, running SEACAST over gossipsub, with no results found. One author.
- **Strongest argument.** In one harness it was the fastest and lightest of five designs for a 1 MiB payload, and its
  time stayed within 2.6 to 3.2 times a lower bound as links thinned (Sections 35.10 and 35.11). It is the only one of
  four set-ups that delivered a whole PQ-Gasper slot in time to the slowest home links (Table 36.18). It
  has published runs under withholding. Most of its gains come from local cards that a client can adopt one at a time.
- **The weakness its author admits.** "**Most of SEACAST's mechanisms are not new on their own**"; "The simulator
  charges no time for coding"; the formal model "found ten gaps in delivery, promise handling and expiry ... Version
  0.5 fixes eight of the ten"; "The measured runs recorded demotions of honest peers at 200 ms". It is not designed for
  votes: vote aggregation "is more in-network compute. So that's ... a different regime of networking techniques"
  (Section 35.14). Critics add size: "I opened the seacast spec, it was just too huge" (Kamil, 27 November).

> **Design decision: a framework with bindings, or one protocol with a fixed policy**
>
> - **The question.** Should the specification fix the rules (whom to push to, when to ask), or only the messages and
>   what they mean, leaving the rules to each client? Raised by PR #12674 (19 November 2026) and on the calls of
>   24 November to 2 December.
> - **The options.** (a) A carrier plus a recommended schedule that nodes may change (#12674: "a node MAY choose
>   differently"). (b) One protocol with fixed rules, versioned as a whole: SEACAST's executable specification, or WOOF
>   "versioned" as an application protocol. (c) SEACAST as a set of techniques that any binding can pick from.
> - **The choice and the reason.** Open. For (a), PR #12674: "Whom a node pushes a chunk to, when it announces and whom
>   it asks change neither what is valid nor what its peers must accept." For (b), Csaba Kiraly on his specification's
>   size: "Specification is detailed, so that also contributes to its size, but it also contributes to ... being
>   compatible" (PQ-CL #4); Kevaundray on WOOF: "You're just gonna version it". Against the optional form of (c): jxs
>   ("You either want segmentation, or you don't"), Felix ("this optionality will, at some point, disappear"), Kamil
>   ("too huge"). vlad of Gattaca asked for something in between: "could we have a single spec for the different
>   techniques? and then decide which to use when?" (P2P #12 chat).
> - **If we had chosen differently.** With (b) as a fixed rule, a poor schedule is locked in until the next coordinated
>   upgrade: on the same carrier, #12671's fixed rules took 985 ms at the 99th percentile against 556 ms for SEACAST's
>   tier 4 in Kiraly's preliminary runs (Section 37.5.1). With (a), clients may run different schedules, so the
>   network's behaviour is harder to predict and to simulate, and a selfish schedule is allowed as long as it keeps the
>   meanings. With (c) as written, a client team must choose among four bindings and seventeen cards before it can
>   interoperate.
> - **Status.** Open. The merged Waggle text takes side (a) for the carrier: its usage guideline is "merely
>   suggestive". EIP-8554 separates required rules from a recommended schedule. Kiraly works on "a more
>   minimized spec" of SEACAST (Felix, P2P #12). Release v0.13.0 is not that: `seacast.md` alone has 4,389 lines.
>   WOOF is to be versioned.

## 37.3 Side by side

The tables of this section have the same four columns and one theme each. A cell that says "not specified" means that
the candidate's text leaves the point open; "not published" means that nobody has published the number. Sources are
the chapters named in Section 37.2 and the research note `sources/notes/broadcast-choice.md`. For Waggle the column
covers the carrier and its bindings; when a binding differs, the cell names it. For ethp2p the column describes the
code of 17 December 2026. Table 37.3 compares the wire, Table 37.4 the rules and their constants, and Table 37.5 what
a node remembers.

### 37.3.1 The wire

Table 37.3 - The wire (23 December 2026)

| | gossipsub (with IDONTWANT and Partial Messages) | ethp2p ECBroadcast | Waggle and its bindings | SEACAST (Lite and main) |
|---|---|---|---|---|
| Unit and identity | a message; 20-byte message ID (SHA-256 over a domain and the data); Partial Messages: a group ID and parts the application defines | topic, object ID and Merkle root; a piece by its index | an object ID (32 bytes for payloads, 48-byte `AggregateID` in WOOF) with opaque metadata and pieces | a group (the object) and its chunks; 56-byte chunk IDs |
| Messages | one RPC type, length-prefixed with a uvarint: publish, IHAVE, IWANT, GRAFT, PRUNE, IDONTWANT (v1.2), Extensions (v1.3), `PartialMessagesExtension{topicID, groupID, partialMessage, partsMetadata}` | `SUB`, `UNSUB`; a stream per piece or per whole small object; datagrams `ENOUGH` and bitmaps (held, being received) | `TopicSubscription`, `ObjectPieces`; payload binding: `ChunkMetadata{slot, have, request}` (#12674 adds a flags byte) and `PayloadChunk{index, chunk, proof}`; WOOF: `ProofChunkMetadata{have, request}`, `AggregatePiece` | holdings bitmap (HAVE), offer (IHAVE), ask (WANT), chunk, promise; in the gossipsub binding HAVE bitmaps can ride in IDONTWANT |
| Piece size for a 1 MiB object | the whole 1 MiB; a cell is 2,048 bytes plus a 48-byte proof | 16 + 16 pieces of 65,536 bytes, each with about 250 bytes of head, 162 of them the proof | #12671: 64 chunks of 16,384 bytes, 192-byte proof, 16,581-byte message; #12674: 16,384-byte chunks, 352-byte proof, up to 2,048 chunks; WOOF: 64 chunks (3,125 bytes for a 200,000-byte proof) and a 192-byte path | `UNIT` 16 KiB before compression, K = 64, N = 128; for the test payload 11,661-byte chunks, 12,020 bytes on the wire |
| Per-piece check | none; the whole message is validated | Merkle proof against the root; the application checks the root by the evidence field | Merkle proof against the root in the bid (payload) or in the signed header (WOOF) | Merkle proof against the descriptor's root |
| Streams | one stream per peer and direction for all topics; TCP or QUIC | one unidirectional QUIC stream per piece; QUIC only | one libp2p stream per topic and direction, opened by the subscriber, who only reads there | per binding: its own stream `/seacast/2.0.0`, Waggle, gossipsub with or without Partial Messages, native QUIC (draft) |

### 37.3.2 The rules and their constants

Table 37.4 - The rules and their constants (23 December 2026)

| | gossipsub | ethp2p ECBroadcast | Waggle and its bindings | SEACAST |
|---|---|---|---|---|
| Push | the whole message to the mesh (D = 8) after validation; the origin sends to all peers above a score threshold when `FloodPublish` is on | the origin sends pieces without a limit; a relay forwards each checked piece to at most 4 peers | #12671: the builder pushes each chunk to 2 tracking peers, with no time limit; other nodes push to 2 for 250 ms after their first valid chunk; WOOF (EIP-8529): only the aggregator pushes, to 2 peers (`PUSH_PHASE` 0); EIP-8334: new votes to 8 random peers every 20 ms | each chunk to R = 2 peers minus those known to hold it (R_FAST = 6 on a forwarding node with at least 500 Mbit/s up); the source stripes over all connections only at 1 Gbit/s or more |
| Announce | IHAVE to D_lazy = 6 peers at each 0.7 s heartbeat; IDONTWANT on receipt; parts metadata with Partial Messages | two bitmaps (pieces held, pieces being received) to every topic member at each change; `ENOUGH` at the end | `have` bitmap to every peer, at most 50 ms late (#12671); WOOF: to 6 peers per round, rounds 50 ms apart; EIP-8334: index lists to 2 random peers every 100 ms | holdings bitmaps on an urgent lane; IHAVE offers to the mesh peers not pushed to |
| Request | IWANT after IHAVE; with Partial Messages, a request bitmap | none; push only | #12671: after 100 ms, one chunk per peer at a time; WOOF: at once (`REQUEST_DELAY` 0), one per peer and aggregate, rarest first | one ask per chunk, one announcer at a time; ask window 200 ms, promise 400 ms; a silent peer is parked for 30 s |
| Timers | heartbeat 0.7 s; message cache of 6 heartbeats, 3 of them gossiped | a stalled sender is replaced after a check every 300 ms; a "being received" bitmap expires after 350 ms | retry after 500 ms + 16 µs per byte (762 ms for a 16 KiB chunk; 550 ms for a 3,125-byte proof chunk) | window timeout 500 ms; `GUARD_GRACE` 200 ms |
| Peer set | the mesh of each topic, scored | every connected member of the topic | every peer on the topic (EIP-8334: random peers) | a mesh of about 8; how such a set is formed over Waggle is open |
| Thin uplink | whole copies queue in the uplink | the origin has no limit; relays send each piece at most 4 times | a push budget of 2, then pull, one request outstanding per peer | one window per node, W = ⌈uplink × 132 ms / chunk bytes⌉ |
| Coding | none (cells are coded by the block producer) | Reed-Solomon by the origin; RLNC is excluded "as patent encumbered" | none in #12671 and WOOF; #12674: Reed-Solomon at rate 1/2, chosen by the builder per payload | Reed-Solomon at rate 1/2 over the compressed bytes, by the source; relays do not recode |
| May a client change the rules? | parameters are client choices within the specification | k, n and the hash are fixed per topic for everybody; whom to send to is local | #12671: values are recommendations, but nodes "SHOULD NOT use a lower `PUSH_PEERS`, nor a different `MAX_REQUESTS_PER_PEER`"; #12674: the whole schedule is a recommendation | yes for local cards; the meanings of messages are normative |

### 37.3.3 State per peer and per object

Table 37.5 - What a node remembers (23 December 2026)

| | gossipsub | ethp2p ECBroadcast | Waggle and its bindings | SEACAST |
|---|---|---|---|---|
| Per object | seen cache; message cache; with Partial Messages, metadata per group | held and reserved pieces per object; at most 32 pending objects and 64 MiB; retired by the client | held chunks; a tracking window that ends 500 ms after the end of the next slot (payload) or of slot + 2 (WOOF) | holdings, asks and promises per group; a bound on pending groups |
| Per peer | mesh membership per topic; a score of seven terms; backoff | the pieces each peer holds or is receiving | the chunks a peer is known to hold; whether it tracks the object; in WOOF, whether it holds the signed header | holdings bitmap; window slots; parked state; guard state |
| Scoring | v1.1 scoring; for partial columns, a rate limit on the first-delivery reward | none in the framework | none in Waggle; bindings say REJECT "SHOULD penalize" without a score function | the guard and the park; nothing beyond them |

### 37.3.4 Validation, and what a bad piece costs

Section 37.6 treats attacks one by one. Table 37.6 shows the part that decides most of them: what a node checks before
it forwards anything.

Table 37.6 - Validation before forwarding (23 December 2026)

| | gossipsub | ethp2p ECBroadcast | Waggle and its bindings | SEACAST |
|---|---|---|---|---|
| Checked before forwarding | the whole message, with the application's rules (ACCEPT, REJECT, IGNORE) | the application admits the root by its evidence; then each piece's Merkle proof | each chunk's Merkle proof; #12674 adds descriptor and length checks; the first chunk of a given index from a sender must be new | level 1 per chunk: block installed, slot, descriptor, index, exact length, Merkle proof |
| The whole object is checked | before the first hop | after decoding, by the application | after all chunks: envelope checks, or `stark_verify_aggregates` for a proof | level 2 after K chunks: decode, re-encode the parity, rebuild the tree; level 3 by the application |
| An invalid object costs | one hop | the whole network, if the root was admitted; the receiver can name a peer only if this peer alone supplied all the pieces | the whole network: "an aggregator can make the network disseminate an invalid proof" (WOOF); the builder or aggregator "is not penalized for it" | every node, but only the builder can fail level 2, at every node alike |

### 37.3.5 Published measurements

Table 37.7 lists every study that ran at least one of the candidates on large objects, with its setup. Section 37.5
reads the ones that ran several candidates together.

Table 37.7 - Published measurements and their setups (23 December 2026)

| Study | Setup | What ran | Headline result | Can others check it? |
|---|---|---|---|---|
| SEACAST research harness, five arms (Csaba Kiraly, living post from 29 October) | 500 nodes, 16 connections each, a 1 MiB payload (746 KB compressed), all-home 50/100 Mbit/s and a mixed network, 10 networks | gossipsub, ECBroadcast (Reed-Solomon), FullDAS, SEACAST tiers 1 to 4 | 99th percentile, all-home: SEACAST 0.638 s and 1.31 MiB per node; ECBroadcast 0.967 s and 3.67 MiB; gossipsub 4.52 s and 4.20 MiB (Table 35.9) | data published; harness code not public |
| SEACAST and EIP-8411 on Waggle (Kiraly, comment on PR #12671, 19 November) | 100 nodes, all-home, 16 connections, go-waggle, 1 MiB, 10 seeds | SEACAST tiers, #12671's rules, #12671 with #12674's code | 99th percentile: 556 ms, 985 ms, 938 ms; received 1.23, 1.36, 1.49 MiB per node | "preliminary"; harness not public |
| ethp2p's own runs (notes of December) | Shadow, 500 nodes, one object of 2 MiB | Reed-Solomon 16 + 16 against gossipsub with whole messages | median 1,649 against 8,533 ms, 99th percentile 2,110 against 10,698 ms (Section 32.9) | code public; the authors' own measurement |
| EIP-8411 authors' cross-check (ethresear.ch 26070, September) | 500 nodes, 1 MiB from a home builder, own harness and Shadow | whole message against segmented gossipsub | whole message 4.9 s (own) and 3.2 s (Shadow) at the median; segmented 6.5 and 4.1 times faster | post with method |
| leansim (Kamil Salakhiev, 24 November to 2 December) | Shadow, 3,713 hosts, 200,000-byte proofs, 1 to 4 proofs per committee, 2 seeds | announce and pull, whole proof on gossipsub, WOOF; SEACAST and pieces on gossipsub until removed | see Section 37.5.3 | report and code public; one author |
| Anton Nashatyrev's simulation (presented by Mikhail Kalinin, PQ-CL #3, 20 November) | 16 subnets, about 800,000 validators, 200 kB aggregates, gossipsub with D = 4 | gossipsub | attester nodes (EIP-7870 class, off the vote backbone) receive the 99th-percentile aggregates 11.7 s into the slot, "at capacity" (transcript) | not found as a publication |
| The book's `choice` model (`experiments/gossip-sim/choice_sim.py`, Section 37.5.4) | 2,000 nodes with about 100 connections, half at home on 20/100 Mbit/s, 1 MiB compressed to 746,262 bytes, 5 seeds; proofs on 1,000 nodes with `leansim`'s mix of links; free control messages, no transport, no CPU | seven arms: whole message, EIP-8411 base text, #12671, WOOF (proofs only), SEACAST Lite, the RS and RLNC models | reference `t99`: SEACAST 1.013 s, whole message 1.328, #12671 1.597, RS 2.441; 16 proofs `t95`: SEACAST 1.007, WOOF 1.422 | public; one simple model by the book's authors |
| The book's first model (`experiments/gossip-sim`, Chapter 33) | 2,000 to 10,000 nodes, a Python model, one message | mesh, mesh with IDONTWANT, models of ethp2p's RS and RLNC | 2 MB, all home nodes: 17.0 s to reach every node with the mesh, 12.4 s with IDONTWANT, 3.1 s with RS, 2.3 s with RLNC | public; a model, not a measurement |
| WOOF variants (Kiraly, 3 December) | leansim on Shadow 3.3.0, 928 hosts (168 at 1 Gbit/s, the rest 100/50) and 3,713 hosts, 200,000-byte proofs, seed 42 | KW1 to KW4 (KW4 = the EIP-8529 settings), SEACAST profiles (SW-Pull+2 and others), announce and pull on Waggle; withholders and liars | one proof per committee, 95th percentile: SW-Pull+2 1,185 ms, KW4 1,238 ms; with 20 % withholders 1,502 against 3,400 ms (Section 37.5.7) | note public; reproduces Kamil's KW rows at 3,713 hosts; Go host against Rust host |
| Wildcomb against #12671 (Kiraly, 3 December) | ec-sim (rust-libp2p, QUIC, Shadow), 512 nodes with a home builder at 25 Mbit/s up, and 928 and 3,713 nodes, 1 MiB | #12671's rules; Wildcomb (PR #12674 with Reed-Solomon, push until 2 peers hold a chunk); seacast-go pulling only | median node 29 to 39 % sooner with Wildcomb, at 2 to 3 payloads of bytes against 1.5 to 2 | Wildcomb branches not public; reruns over ten seeds announced |
| Full PQ slot, four arms (Kiraly, 22 December) | Wavetank, 1,000 nodes in five tiers (10 Gbit/s operators to 50/25 homes), a payload of 1 MiB and larger, 3 seeds × 4 slots | gossipsub, Gossipsub-Plus, EIP-8529 with gossipsub, SEACAST; a PQ-Gasper slot and a PQ Orbit slot | PQ-Gasper: only SEACAST delivered every kind to every tier in time (Table 36.18). PQ Orbit: gossipsub brought the block to 7 to 26 of 100 slow homes in time after the first slot, Gossipsub-Plus and SEACAST to all (Table 36.24) | code public (tag `pq-slot-code`); Wavetank 0.4.0 reruns part of it |
| Better rules for gossipsub (Kiraly, network-specs #345 and #346, 26 December) | the same 1,000 nodes, one in ten without pushes, six networks × 3 counted slots, 128 columns | gossipsub, Gossipsub-Plus, push-pull for block and payload, push-pull for every message; three loads | PQ Orbit, 50/25 nodes: block at 99 % after 6.55, 2.73, 3.24, 2.42 s; 74.6, 25.0, 10.5, 4.8 MB per slot (Table 20.4) | code and results public; one author, no attacker, no peer scores |
| Large beacon blocks (Kiraly, EIP-8554 and EIP-8577, 10 to 26 December) | the same network, 3 networks × 3 slots, blocks with 0.58 to 2.32 MB of signatures | whole messages, chunks on gossipsub, chunks with bitmaps | largest block in time from a home proposer: none, 1.16 MB, 2.32 MB (Table 36.25) | results in the EIPs' assets; one author; the bitmaps in two implementations, the second over Waggle, and with a fifth of the nodes misbehaving |
| Devnets pq-devnet-2, 3 and 4 (report by Kamil Salakhiev, 8 to 12 December) | 189 machines, 65,536 validators, 1 to 16 committees, the consensus clients themselves | aggregates on gossipsub, on WOOF with a push phase, on WOOF with announce and pull | small nodes, 16 committees, 95th percentile: 12.3 s, more than 24 s, 6.9 s (Table 36.16) | report and dashboards public; the only runs on real clients |
| Pollinate (Sukun Tarachandani, 3 December) and Pollinate with WOOF (his agent, 4 December) | 100 nodes (80 home), QUIC, 2,000 votes of 2,404 B in one burst; full slots on 100 and 200 nodes | Pollinate against gossipsub (D = 8 and 2); full slots with Pollinate votes and WOOF proofs | last vote at home links: Pollinate 2.15 s, gossipsub D = 8 15.10 s; 1.3 to 1.5 times the minimum bytes | run human; full-slot runs agent-written, "Not reviewed by a person"; code "completely vibecoded" |
| PQ-DC strawman runs (agents, 4 December) | Shadow, 2,048 nodes (330 on 50/15, 976 on 50/25, 742 on 1 Gbit/s), 977 votes of 2,509 B per node per slot | gossipsub with disciplined IWANT and batch publishing; paced pull; full slot on 512 hosts | 50/15 holding every vote at 12 s (worst slot): gossipsub 60.9 %, paced pull 99.70 %; full slot: every class fails | agent-written; draft report and simulator not public; not reviewed by Yann Vonlanthen |
| "Crossing the MTU Is Not the Goal" (Kamil, before 4 December) | QUICHE in Shadow, 1,024 nodes, 5 % at 1 Gbit/s, the rest 50/50 | messages of 1,500 B against 1,400 B | 95th percentile 1,731 against 1,698 ms, "no cliff at the MTU" | note public |

### 37.3.6 Implementations and maturity

Table 37.8 - Implementations and maturity (23 December 2026; specification sizes are our own
count of lines, words and RFC 2119 keywords in the texts of 2 December; Waggle and #12674 on 23 December)

| | gossipsub | ethp2p ECBroadcast | Waggle and its bindings | SEACAST |
|---|---|---|---|---|
| Status | Mainnet (v1.1), base case for Izar; Partial Messages Specified, default in Lighthouse | Proposed | Waggle Specified (experimental, 11 December 2026) and Devnet; payload and vote bindings Proposed (open pull requests); WOOF Devnet (EIP-8529, open pull request) | Proposed (release candidate) |
| Specification size | Partial Messages 284 lines / 1,815 words / 24 keywords; Fulu partial columns 463 / 2,145 / 23 | 27 short notes; three of them on broadcast | Waggle 181 / 1,261 / 6; EIP-8411 203 / 1,727 / 22; #12671 352 / 4,424 / 52; #12674 736 / 11,882 / 75; EIP-8334 123 / 1,280 / 28; WOOF draft 339 lines / 4,995 words | Lite 2,003 / 22,938 / 26; main 3,115 / 39,801 / 35; bindings 852 / 10,085 / 21 |
| Implementations | every consensus client; Partial Messages in the Go, Rust and Nim libraries | Go reference only; two ports of an older wire format | carrier: two Rust, Go, Nim, a JavaScript fork; WOOF in the clients of pq-devnet-3 and 4; other bindings in research branches (Lighthouse, Prysm for EIP-8334) | executable Python specification, a Prysm branch, seacast-go, seacast-rs, Gattaca's `pq-silver`, a toy simulator |
| Open review points | not applicable | the parity construction is not specified, so nobody else can reproduce a root yet | the older draft libp2p/specs #732 is still open beside the merged text; #12671: four correctness points unanswered | no issues on the repository; the four points it raised against #12671 |
| Formal model | none found | none found | none found | a Quint and TLA+ model of Lite version 0.5 |
| Who maintains it | libp2p specification maintainers | the ethp2p team | Sukun Tarachandani (go-waggle, co-author of #732), Daniel Knopik (#12671), Kamil Salakhiev (EIP-8411 champion, WOOF) | Csaba Kiraly, sole author |

### 37.3.7 What a client team must build, starting from today's gossipsub

Table 37.9 - Work for a client team that runs gossipsub today (23 December 2026)

| | gossipsub extended | ethp2p ECBroadcast | Waggle and its bindings | SEACAST |
|---|---|---|---|---|
| New wire protocol | none for whole messages; Partial Messages is being built for columns | a second stack on QUIC: a shared connection, stream headers, `HELLO` (Chapter 32) | one libp2p protocol, `/waggle/1.0` | one binding: its own stream, Waggle, or gossipsub's messages |
| New rules | EIP-8411 base text: a topic and its validation; EIP-8554: chunk validation and a higher limit on control messages | reservations, bitmaps, `ENOUGH`, an admission check for the evidence | one rule set per binding (payload, votes, proofs) | the scheduler: windows, asks, promises, guard, park, decode claim |
| Codec | none | Reed-Solomon in the Go library's layout | none, or Reed-Solomon for #12674 | Reed-Solomon over GF(2⁸); its speed matters |
| Scoring | exists | none to reuse | none to reuse | guard and park only |
| Consensus change | for chunked payloads, a commitment in the bid | for payloads, the bid must commit to the Merkle root | payload: the bid gains a root, the envelope loses its signature; proofs: a signed header replaces today's aggregate topic | payload: a descriptor in the bid |
| Teams that have started | all | Go reference; two lean clients carry an older form, off by default | the client teams of pq-devnet-3 and 4, and the library authors | Prysm (research branch), Gattaca |

> **Design decision: the carrier for large objects: a libp2p protocol or a second stack**
>
> - **The question.** When large objects leave whole-message gossipsub, should they travel on a new libp2p protocol
>   over today's connections, or on a purpose-built stack beside libp2p? Debated since 2025; sharpened on the P2P call
>   of 18 November and the PQ-CL breakout of 1 December 2026.
> - **The options.** (a) A libp2p protocol: Waggle, or SEACAST's own stream. (b) ethp2p's stack, sharing the QUIC
>   connection with libp2p. (c) Stay inside gossipsub and extend it (Partial Messages, topic streams).
> - **The choice and the reason.** For proofs on a devnet, (a): nobody objected on 2 December. jxs gave the reason
>   on 18 November: "To build a new version, you have to build a new transport multiplexer stack, which currently
>   doesn't exist. That's why we're built on top of multistream-select." Potuz warned about any new stack: "Teku took
>   several years to change their networking stack ... it would be good to have the actual numbers" (1 December). The
>   case for (b) is ethp2p's own: streams without per-stream negotiation, credit-based back-pressure, and
>   cancellation of a coded transfer after its header (Chapter 32, Section 32.7). For Izar's blocks and votes, (c) is
>   the base case.
> - **If we had chosen differently.** With (b), every client would build a second stack in its own language, where
>   today one implementation exists, and nodes reachable only over TCP could not take part. With (c), each piece pays
>   a full message's overhead: in `leansim`, 64 proof pieces as gossipsub messages left the 95th-percentile host
>   ready after 12.46 / 12.53 s with four proofs per committee, at 8.8 times one copy, before the design was removed
>   from the report. The cost that (a) avoids against plain libp2p request-response is measurable too: announce and
>   pull on one Waggle topic reached 95 % of hosts with the first proof 0.53 s sooner than with a new stream per
>   message, which the report reads as about 1.5 round trips per hop against about 3.5 ("our reading of the code, not
>   a measurement").
> - **Status.** Waggle: Specified as experimental, Devnet as the carrier of aggregate proofs (pq-devnet-3 and 4,
>   December 2026), in no fork. ethp2p: Proposed, on the strawmap for the middle of 2029. Gossipsub extensions: Mainnet
>   (IDONTWANT, in clients) and Specified (Partial Messages); chunks for the beacon block (EIP-8554) Proposed.

## 37.4 The home node in Lisbon

Tables say what the rules are. The home node shows what they cost. This section first draws the first second of a
1 MiB payload leaving a home node under each family of candidates, the same way four times, and then does the
arithmetic of bytes and seconds per slot.

### 37.4.1 The first second of a 1 MiB payload

The setting is the same in all four figures, Figures 37.2 to 37.5. The values are assumptions chosen to show each rule
once; the times are derived from them by hand and are not the output of any simulator.

- **Alice** is the home node in Lisbon, 100 Mbit/s down and 20 Mbit/s up, so her uplink sends 2,500,000 bytes per
  second. She proposes her own block and publishes a 1 MiB payload (1,048,576 bytes) at t = 0. Her peers validated
  her block before t = 0, as in the runs of Section 37.5.1.
- **Carol** is a data-centre node in Frankfurt with 1 Gbit/s. **Bob** is another home node with 20 Mbit/s up. The
  fourth column stands for Alice's other peers.
- The one-way delay between any two of them is 50 ms. Alice has 8 mesh peers (gossipsub, SEACAST) or 16 connections
  (ethp2p, Waggle), as in the runs of Section 37.5.1.
- A piece carries 16 KiB of data plus its proof and framing, about 16.6 kB, so it leaves Alice's uplink in about
  6.6 ms. A whole message takes 1,048,576 / 2,500,000 = 0.419 s. Validating a whole message takes 20 ms (the
  assumption of Chapter 19, Section 19.11); checking one piece takes no noticeable time.

Figure 37.2 - The first second under gossipsub: the whole payload on the mesh (flood publishing off, IDONTWANT on;
times in seconds)

```mermaid
sequenceDiagram
    participant A as Alice (Lisbon)<br/>20 Mbit/s up
    participant C as Carol<br/>(data centre)
    participant B as Bob<br/>(home node)
    participant O as Alice's<br/>other peers
    Note over A: 0.000 queues 8 copies of<br/>1 MiB, 0.419 s each
    A->>C: whole payload, copy 1 (to 0.419)
    A->>O: copy 2 (0.419 to 0.839)
    Note over C: 0.469 holds it,<br/>validates for 20 ms
    C->>B: whole payload (8 ms at 1 Gbit/s)
    Note over B: 0.547 holds it
    B->>A: IDONTWANT (arrives 0.597)
    Note over A: 0.839 drops the copy<br/>queued for Bob
    A->>O: copy 3 (0.839 to 1.258)
    Note over C: next heartbeat: IHAVE<br/>to 6 peers outside the mesh
    Note over A: 1.000 copy 3 of 7 under way,<br/>the last ends at 2.936
```

Solid arrows are messages a node sends on its own; the notes give times and what the node under them does. Alice's
uplink is the bottleneck: one copy every 0.419 s. Bob's IDONTWANT saves her one copy, because it arrives before his
copy starts, but nothing makes her first copy leave sooner. She is busy until 7 × 0.419 = 2.936 s.

Figure 37.3 - The first second under ethp2p's Reed-Solomon broadcast (16 + 16 pieces of 64 KiB)

```mermaid
sequenceDiagram
    participant A as Alice (Lisbon)<br/>20 Mbit/s up
    participant C as Carol<br/>(data centre)
    participant B as Bob<br/>(home node)
    participant O as Alice's<br/>other peers
    Note over A: 0.000 codes 16 + 16 pieces,<br/>one Merkle root over all 32
    A->>C: piece 0: head with proof,<br/>then 64 KiB (26 ms)
    A->>B: piece 1
    A->>O: pieces 2, 3, ...: another one for each peer
    Note over C: 0.076 holds piece 0, evidence<br/>and proof ok: at most 4 sends
    C->>B: bitmaps (datagram)
    C->>B: piece 0
    C->>O: piece 0 to up to 3 more peers
    Note over B: from about 0.53 holds 16<br/>distinct pieces, decodes
    B->>A: ENOUGH (datagram)
    B->>C: ENOUGH
    Note over A: 0.842 every piece has<br/>left once, keeps feeding peers
    Note over A: 1.000 sends only to peers<br/>without ENOUGH
```

Alice sends a different piece to each peer in turn, so the object starts from 16 points at once. A piece is large
here, 65,786 bytes with its head, and needs 26 ms of her uplink. Every relay checks a piece by its Merkle proof and
forwards it before it holds the rest. Bob cannot complete before 16 distinct pieces have left Alice (16 × 26.3 ms ≈
0.42 s) and crossed one relay; hence "from about 0.53". The bitmaps tell each neighbour which pieces a node holds and
which it is receiving, so two neighbours seldom send the same piece at once. The origin has no send limit: its uplink
stays busy until its peers say `ENOUGH`.

Figure 37.4 - The first second under Waggle with the payload binding (PR #12671)

```mermaid
sequenceDiagram
    participant A as Alice (Lisbon)<br/>20 Mbit/s up
    participant C as Carol<br/>(data centre)
    participant B as Bob<br/>(home node)
    participant O as Alice's<br/>other peers
    Note over A,B: before 0: Carol and Bob track the payload<br/>and sent ChunkMetadata (have empty)
    Note over A: 0.000 builder: all 64 chunks<br/>valid, announced have = all
    A->>C: PayloadChunk 0 (16,581 B)
    A->>B: PayloadChunk 0 (second push)
    A->>O: chunks 1 to 63, 2 trackers each
    Note over C: 0.057 chunk 0 valid,<br/>push phase until 0.307
    C->>O: chunk 0 to 2 trackers
    A->>C: PayloadChunk 9 (Carol is a tracker)
    C->>B: ChunkMetadata have = {0, 9}
    B->>C: ChunkMetadata have = {0}
    B->>C: ChunkMetadata request = {9}
    C-->>B: chunk 9
    B->>A: ChunkMetadata request = {40}
    A-->>B: chunk 40, queued behind pushes
    Note over A: 0.849 all 128 pushes sent,<br/>serves one request per peer
```

Dashed arrows are chunks sent because Bob asked. The builder pushes every chunk to 2 trackers without a time limit;
everybody else pushes only during the 250 ms after its own first valid chunk, then announces and serves. Bob asks each
announcer for one chunk at a time. A request to Alice waits behind her 128 pushes, which end at
128 × 16,581 / 2,500,000 = 0.849 s.

Figure 37.5 - The first second under SEACAST tier 4 (home source, no striping; 64 + 64 coded chunks)

```mermaid
sequenceDiagram
    participant A as Alice (Lisbon)<br/>20 Mbit/s up
    participant C as Carol<br/>(data centre)
    participant B as Bob<br/>(home node)
    participant O as Alice's<br/>other peers
    Note over A: 0.000 compresses, codes 64 + 64,<br/>window of 20 chunks
    A->>C: chunk 0 (push 1 of R = 2)
    A->>B: chunk 0 (push 2 of 2)
    A->>O: chunks 1, 2, ...: 2 mesh peers each
    Note over C: 0.057 level 1 ok,<br/>budget 2 - 1 holder = 1
    C->>A: HAVE (the ack frees a window slot)
    C->>O: chunk 0 to 1 peer, IHAVE to the rest
    A->>O: IHAVE chunk 0, once acknowledged
    O->>B: IHAVE chunk 7
    B->>O: WANT chunk 7 (one announcer)
    O-->>B: chunk 7
    Note over B: holds 64 distinct: decodes,<br/>re-encodes, checks the root
    B->>C: HAVE all 128
    B->>A: HAVE all 128
    Note over A: 1.000 cancels queued chunks<br/>for peers that hold 64
```

The dashed arrow is the chunk Bob asked for. Alice keeps at most a window of chunks in flight:
⌈2,500,000 × 0.132 / 16,743⌉ = ⌈19.7⌉ = 20 for 16,743-byte chunks (the formula of Chapter 35, Section 35.7.3;
we assume here that the payload does not compress, so a chunk keeps 16 KiB of data instead of the about 12 kB of
Chapter 35's example, where W = 28). A slot of the window comes back when the receiver's holdings show the chunk.
Everything else waits in Alice's own queue, where a HAVE can still cancel it. Carol's push budget is 2 minus the one
peer she knows holds the chunk (Alice), so she pushes it once and offers it to the rest of her mesh.

Put side by side, the four figures differ in three places. **Who sends first**: under gossipsub one peer gets the
whole payload before anyone else gets a byte; under the three others many peers receive a piece within the first tenths
of a second. **What stops the source**: nothing but its queue under gossipsub; its peers' `ENOUGH` under ethp2p; a fixed
push count under
#12671; holdings and a window under SEACAST. **Who asks**: nobody under gossipsub's mesh (IWANT comes only after a
heartbeat) and under ethp2p; every receiver after 100 ms under #12671; any receiver that sees an offer under SEACAST.

A beacon block of PQ Orbit after one missed slot has almost the size of this payload (1.17 MB), so Figure 37.2 also
shows what happens to it on gossipsub: one copy after another, 0.47 s each. The difference is the deadline. The
payload has until 6 s, the block only until 3 s (Section 36.11.3).

### 37.4.2 Bytes and time per slot, as arithmetic

**As the source.** Table 37.10 gives what Alice's uplink must send in her push phase, by each candidate's rules, for
the 1 MiB payload of the figures. It counts the bytes the rules require, not the bytes of a run.

Table 37.10 - What the rules make a home source send for a 1 MiB payload (our arithmetic; 20 Mbit/s = 2,500,000 bytes
per second)

| Rules | What the source sends | Bytes | Time on 20 Mbit/s |
|---|---|---|---|
| floor: every data piece once | 64 pieces of 16 KiB | 1,048,576 + proofs | 0.42 s |
| gossipsub, whole message, mesh of 8 | 8 copies | 8 × 1,048,576 = 8,388,608 | 3.36 s |
| gossipsub, whole message, flood publish to 100 peers | 100 copies | 104,857,600 | 41.9 s |
| EIP-8411 base text, chunks on gossipsub, mesh of 8 | 64 chunks × 8 peers, about 16,620 bytes each | about 8,509,000 | about 3.40 s |
| EIP-8411 over Waggle (#12671) | 64 chunks × 2 trackers × 16,581 bytes | 2,122,368 | 0.85 s |
| #12674, plain scheme | 64 chunks × 2 × about 16,741 bytes (11-hash proof) | about 2,143,000 | about 0.86 s |
| #12674, Reed-Solomon scheme | 130 chunks (65 + 65) × 2 × about 16,741 bytes | about 4,353,000 | about 1.74 s |
| ethp2p, Reed-Solomon (16 + 16 pieces) | each of 32 pieces at least once, then more until peers complete | at least 32 × 65,786 = 2,105,152 | at least 0.84 s; no upper bound in the rules |
| SEACAST tier 4, home source | 128 chunks × R = 2 × about 16,743 bytes, minus pushes cancelled | at most 4,286,208 | at most 1.71 s |

Three things follow. First, whole-message gossipsub costs a home source eight full copies, and flood publishing a
hundred; this is why client teams turned flood publishing off for large messages (Chapter 19, Section 19.8). Second,
every chunked design except EIP-8411's base text sends two to four copies' worth, and one full copy of distinct pieces
can leave within about 0.42 s if the source sends each piece once before it sends any piece twice. Third, coding
doubles what the source pushes: "parity doubles what leaves the source" (Section 35.6). The coded designs earn this
back in the tail, because any half of the coded pieces suffice.

These are rule counts, not measured times. In Kiraly's harness, with every node at 20 Mbit/s up and a payload that
compresses to 746,262 bytes, 99 % of the 500 nodes held enough pieces after 1.067 s with SEACAST, 1.840 s with
ECBroadcast and 12.39 s with gossipsub, against a lower bound of 0.382 s (Table 35.11). The network does not wait for
the source to finish its pushes: any 64 distinct pieces suffice.

The book's `choice` model (Section 37.5.4) gives two numbers to set beside this arithmetic. Its reference run has half
of 2,000 nodes at home on 20 Mbit/s up, a home publisher and a payload compressed to 746,262 bytes. Column `pub` is
what the publisher uploads in the whole run; `1st-s` is what the busiest home relay uploads in the first second. Both
come from `results/choice-reference.txt`; the other columns are our arithmetic, at 2,500,000 bytes per second:

```text
arm               pub (MiB)  bytes        at 20 Mbit/s  1st-s (MB)  of 2.5 MB
mesh+idontwant      25.34    26,570,916     10.63 s       1.39        56 %
chunks-gossipsub    15.38    16,127,099      6.45 s       2.40        96 %
waggle-8411          3.71     3,890,217      1.56 s       2.27        91 %
seacast-lite         2.58     2,705,326      1.08 s       2.24        90 %
rs-chunks            2.08     2,181,038      0.87 s       1.61        64 %
rlnc                 1.76     1,845,494      0.74 s       1.79        72 %
```

The last two arms model ethp2p as it was in autumn 2026. Two things differ from the rule counts of Table 37.10. First,
the whole-message publisher uploads 25.34 MiB of a compressed payload, against eight copies of the uncompressed 1 MiB
in the arithmetic. The README's reason is that "the lazy path's IWANTs all go to it". Its uplink stays busy for 10.63
s, long after every node holds the payload (`t100` 1.578 s). The publishers of `chunks-gossipsub` and `waggle-8411`
also upload more than their pushes alone; in our reading, because they also answer IWANTs and requests, which Table
37.10 leaves out. `seacast-lite` stays below the bound of Table 37.10. Second, in the first second the busiest home
relay is close to a full uplink under `chunks-gossipsub`, `waggle-8411` and `seacast-lite` (90 to 96 % of the 2.5 MB a
20 Mbit/s link can send). Under the whole message (56 %) it must first receive and validate the whole payload; the two
ethp2p models (64 and 72 %) keep one chunk in flight per peer.

A WOOF aggregator is a source too. Chapter 34 (Section 34.6.6) computed a home aggregator's pushes for one proof of
258,048 bytes: 633,952 bytes, 0.25 s on 20 Mbit/s.

**As a relay, over a whole slot.** A home node relays far more than it publishes. Table 37.11 converts the measured
average bytes per node into seconds of a 20 Mbit/s uplink, on the assumption that a node sends about as much as it
receives. A 12-second slot gives 12 × 2,500,000 = 30,000,000 bytes of uplink.

Table 37.11 - A home relay's uplink time per slot, from published averages (our arithmetic; read the setups in
Section 37.5 before comparing rows)

| Object and rules | Average per node | Source of the average | Uplink time at 20 Mbit/s |
|---|---|---|---|
| 1 MiB payload, gossipsub | 5.17 MiB = 5.42 MB | Kiraly harness, all nodes 20 Mbit/s up | 2.17 s |
| 1 MiB payload, ECBroadcast | 3.11 MiB = 3.26 MB | same | 1.30 s |
| 1 MiB payload, SEACAST tier 4 | 1.26 MiB = 1.32 MB | same | 0.53 s |
| 1 MiB payload, #12671 on Waggle | 1.36 MiB = 1.43 MB | Kiraly harness on Waggle, 50 Mbit/s up, 100 nodes | 0.57 s |
| 1 MiB payload, #12671 with #12674's code | 1.49 MiB = 1.56 MB | same | 0.62 s |
| 64 proofs of 200 kB, whole on gossipsub (mesh 4/8/12) | 85.9 MB | `leansim`, regular hosts 50 Mbit/s up, mean of all hosts | 34.4 s |
| 64 proofs, SEACAST (removed version) | 35.7 MB | same | 14.3 s |
| 64 proofs, WOOF | 23.7 MB | same | 9.5 s |
| 64 proofs, announce and pull | 13.1 MB | same | 5.2 s |
| 16 proofs, WOOF | 5.8 MB | same | 2.3 s |
| 16 proofs, announce and pull | 3.3 MB | same | 1.3 s |

**A slot of PQ Orbit.** Izar has no proofs. One copy of the block, the votes, the payload and the timeliness votes is
2.34 MB, or 0.93 s of Bob's uplink, 8 % of a slot (our arithmetic from Table 36.21, without data columns). So the
average leaves much room. What the rules do with it was measured in Kiraly's full slot: the median node on 50/25 Mbit/s
received 69 to 75 MB per slot with gossipsub, 24 to 27 MB with Gossipsub-Plus and 8 to 9 MB with SEACAST (Table 36.24).
In later runs with other settings, Gossipsub-PushPull needed 4.8 MB (Table 20.4).

**A slot with aggregate proofs.** For a later fork, add the two large loads, as if a 1 MiB payload and 64 proofs met in
one 12-second slot. This is an order-of-magnitude estimate across harnesses, not a measurement:

```text
payload rules      proof rules          MB per slot       seconds at 20 Mbit/s
gossipsub          gossipsub            5.42 + 85.9 = 91.3      36.5
gossipsub          WOOF                 5.42 + 23.7 = 29.1      11.6
#12671 (Waggle)    WOOF                 1.43 + 23.7 = 25.1      10.0
SEACAST            WOOF                 1.32 + 23.7 = 25.0      10.0
SEACAST            announce and pull    1.32 + 13.1 = 14.4       5.8
the floors         one copy of each     1.05 + 12.8 = 13.9       5.5
```

The arithmetic says three things. First, whole-message gossipsub for both loads does not fit a home uplink at all:
three slots of uplink for one slot of data. Second, the proofs, not the payload, dominate the budget: with 64 proofs
per slot, the choice of proof rules moves more seconds than the choice of payload rules. Third, even the floor, one
copy of everything, uses almost half of the slot's uplink before a single vote is sent. The runs used proofs of
200,000 bytes. With today's reference proof of 258,048 bytes the floor is 1.05 + 16.5 ≈ 17.6 MB, which is 7.0 s or 59 %
of the slot's uplink. The votes come on top: with 2,408-byte votes, one copy of one vote subnet needs about
7.7 Mbit/s over its 4-second window (Chapter 36, Section 36.2.4). Only a design in which home nodes
upload less than they receive, so that fast nodes carry the difference, gets below the floor. None of the published
runs splits bytes by link class, so none can say whether a candidate does this. Two cautions: `leansim`'s averages
include the 1 Gbit/s hosts, which "likely send more", so a home host may send less than the average; and Kiraly's
payload runs used 16 connections, where a mainnet node keeps about 100 peers.

> **Design decision: push first or announce first**
>
> - **The question.** When a node gets a new piece, should it push the piece to peers unasked, or announce it and wait
>   for requests? Every candidate answers it differently.
> - **The options.** (a) Push only: gossipsub's mesh. (b) A short push, then announce and pull: #12671, and the first
>   WOOF, 2 peers for 250 ms. (c) Announce and pull only: `leansim`'s announce and pull of whole proofs, or
>   WOOF with a push window of 0 ms, as in EIP-8529 (only the source pushes). (d) SEACAST's push
>   budget, which shrinks with every peer known to hold the piece, with ask windows and promises. (e) Pull of
>   erasure-coded chunks with nobody pushing, and spare asks: SEACAST's SW-Pull+2 profile (Kiraly, 3 December).
> - **The choice and the reason.** For proofs, (c), and the devnets of December support it: with 16 committees the
>   push window was the slowest of three transports on small nodes, and announce and pull the fastest (Table 36.16).
>   For large blocks EIP-8554 recommends a push to two peers and announcements to the rest. For payloads it is open.
>   The arguments of the call of 2 December still hold. For pull, Kamil Salakhiev: "from bandwidth consumption
>   perspective, yeah, announce and pull was the best" (1 December); Csaba Kiraly: "Pulling is the most bandwidth
>   efficient, because you just… there will be only one copy" (2 December); Potuz: "if each message just travels for 3
>   hops max without repetitions then we don't really care about rtt" (chat, 1 December). For push, vlad of Gattaca:
>   with announce and pull "the latency is ... a lot worse, and it gets worse the more hops you have" (1 December);
>   Felix Lange: extra pushes cost a little in ideal conditions, "but when it's in a degraded state, it might actually
>   save you" (2 December); Csaba: "when you are in pull mode, ... other nodes can… can just delay you". Mikhail
>   Kalinin placed the two by use: announce and pull "seems a good candidate for FG part, for AC part we need low
>   latency" (chat, 2 December). SEACAST's principle: "a push can be seen as a pull with the round trip removed and a
>   duplicate risk added. Thus, a better approach is to push where a duplicate is unlikely and announce where it is
>   likely."
> - **If we had chosen differently.** In `leansim` with one proof per committee, announce and pull reached 95 % of
>   hosts after 3.05 / 2.83 s against WOOF's 1.44 / 1.43 s, at 1.02 against 1.82 times one copy; with four proofs per
>   committee it was faster (2.03 / 2.07 against 2.87 / 2.88 s) and sent 13.1 MB per host against 23.7 MB. Push only
>   (whole proofs on gossipsub) sent 6.3 to 6.8 times one copy. For payloads under #12671's short push, Kiraly found in
>   his re-implementation that "54 % of the chunks become valid at a node after its 250 ms push phase", that "47 % of
>   the chunks sent are answers to requests, one at a time per peer", and that "44 % of the chunks sent arrive as
>   duplicates". One pull round from a home server costs about 151 ms for a proof chunk (Section 34.6.6). In
>   Kiraly's runs of 3 December on 928 hosts, WOOF with push window 0 (KW4) reached the 95th percentile after
>   1,238 ms and (e) after 1,185 ms with honest peers; with 20 % withholders (e) took 1,502 ms and KW4 3,400 ms
>   (Section 37.5.7).
> - **Status.** For proofs: (c), as EIP-8529, Devnet (pq-devnet-4, December 2026). (b) with proofs: Devnet
>   (pq-devnet-3), given up. (e): Proposed by one author. For payloads and for the votes of all validators: open. For
>   Izar: (a), Scheduled.

## 37.5 Measured together

A number from one harness and a number from another cannot be compared: links, queues, peer counts and payloads
differ. Only a run that puts several candidates into one harness says something about their order. Three published
harnesses did this: Csaba Kiraly's (two sets of runs), ethp2p's own (one candidate against gossipsub), and Kamil
Salakhiev's `leansim`. Each is read here with its full setup and its limits; Chapters 33, 35 and 36 hold the complete
tables. A fourth is the book's own model, which runs every candidate on one network (Section 37.5.4). The runs of
December 2026, among them the first whole slots and the first devnets, are in Section 37.5.7.

### 37.5.1 Kiraly's harness: 1 MiB payloads

The harness is a research implementation inside Prysm, run over go-libp2p's simulated network with a virtual clock.
The code of these runs of autumn 2026 is not public; the data files for the posts are. Two sets of runs matter here.

**Five designs on one network** (SEACAST living post, from 29 October; Chapter 35, Section 35.10). 500 nodes with 16
connections each, a 1 MiB payload that compresses to about 746 KB, ten simulated networks of each kind: all-home
(every node 50 Mbit/s up, 100 down) and mixed (a fifth of the nodes at 1 Gbit/s, the builder among them). All designs
ran on libp2p's QUIC inside the simulator. ECBroadcast ran "on its own engine, unmodified, behind an adapter", at the
settings of one of ethp2p's benchmark files. The metric is the 99th percentile of the time until a node holds enough
pieces, and the bytes a node receives on the wire.

Table 37.12 - Five designs in Kiraly's harness (500 nodes, 16 connections, 1 MiB; medians over 10 networks; from
Table 35.9)

| Design | all-home p99 | all-home MiB per node | mixed, data-centre builder p99 | mixed MiB per node |
|---|---:|---:|---:|---:|
| SEACAST tier 4 | 0.638 s | 1.31 | 0.449 s | 1.65 |
| FullDAS, every node sampling every cell | 0.756 s | 2.10 | 0.569 s | 2.38 |
| ECBroadcast, Reed-Solomon | 0.967 s | 3.67 | 0.577 s | 2.86 |
| gossipsub | 4.52 s | 4.20 | 1.58 s | 3.78 |

**Two rule sets on one carrier** (comment on PR #12671, 19 November 2026; Chapter 34, Section 34.4.7). SEACAST's tiers
and Kiraly's implementation of #12671's rules both ran on go-waggle, over the same 16 connections per node. "Every node
tracks the payload from 500 ms before the builder publishes. This PR's builder pushes each chunk to 2 peers, with no
per-peer limit."

Table 37.13 - SEACAST's rules and #12671's rules on the same Waggle carrier (99th percentile and MiB received per node
and payload; "preliminary"; from the comment of 19 November 2026)

| Network | SEACAST tier 4 | SEACAST tier 3 + cards 7 to 11 | #12671 | #12671 with #12674's code |
|---|---|---|---|---|
| 100 nodes, all-home, 10 seeds | 556 ms, 1.23 | 578-600 ms, 1.24-1.28 (2 seeds) | 985 ms, 1.36 | 938 ms, 1.49 |
| 100 nodes, mixed, 10 seeds | 413 ms, 1.55 | 481-551 ms, 1.43-1.47 (2 seeds) | 775 ms, 1.65 | 540 ms, 1.85 |
| 500 nodes, all-home, 1 seed | 635 ms, 1.31 | still running | 1,088 ms, 1.28 | 999 ms, 1.39 |
| 500 nodes, mixed, 1 seed | 480 ms, 1.66 | still running | 811 ms, 1.59 | 665 ms, 1.79 |

**What these runs show.** On one carrier and one network, SEACAST's rules reached the 99th percentile about 1.7 to 1.9
times sooner than #12671's, with similar bytes. Adding #12674's code to #12671 helped most in the mixed network (775 to
540 ms, for 1.65 to 1.85 MiB). Against designs on other carriers, SEACAST was faster and lighter on each of the ten
networks; ECBroadcast fell between SEACAST and gossipsub.

**Their limits, in the author's words where he gave them.** The Waggle numbers are "preliminary", and "A single seed
checks a mechanism, it does not measure." #12671's rules ran in the opponent's own implementation: "If I've misread any
of this PR's rules in our implementation, tell me and I'll rerun." They used all 16 connections, while SEACAST pushed
within a mesh of about 8. ECBroadcast "was not tuned; tuning it could narrow the gap", and ran at twice the connection
count of its own benchmarks. "The simulator charges no time for coding." No harness code is public, so nobody else can
rerun any row. We found no counter-numbers from Daniel Knopik and no reply from the ethp2p team.

### 37.5.2 ethp2p's runs, the EIP-8411 cross-check, and the book's first model

**ethp2p's own runs** compare its Reed-Solomon broadcast with whole messages on gossipsub. In the December version, on
500 nodes under Shadow, a 2 MiB object took 1,649 ms at the median against 8,533 ms, about five times faster (Section
32.9). An earlier run of October 2026, on a ring of degree 4 with 50 Mbit/s everywhere, gave 4.2 times for 2 MiB. The
code cannot select every arm of the December comparison any more, as its own note says, so the runs cannot be repeated
fully.

**The EIP-8411 authors' cross-check** (ethresear.ch 26070, September 2026; Section 33.8.3) ran whole-message gossip and
segmented gossip on 500 nodes with a 1 MiB payload from a home builder, in their own harness and under Shadow. The
whole message had medians of 4.9 s and 3.2 s; their recommended segmented variant was 6.5 and 4.1 times faster. Their
own conclusion: "Segmentation's advantage survives these cross-checks; the exact speedup and ranking of alternatives
depend on the network model."

**The book's first model** (`experiments/gossip-sim/gossip_sim.py`; Chapter 33, Section 33.8.2) has no Waggle and no
SEACAST, but it shows the dependence on links that every other harness shows too. For 2 MB with every node at home,
the mesh took 17.0 s to reach every node, the mesh with IDONTWANT 12.4 s, the Reed-Solomon model 3.1 s and the RLNC
model 2.3 s. With only data-centre nodes the plain mesh was the fastest (0.78 s against 0.87 s for RLNC and 1.11 s for
RS). For 1 kB the coded models were slower than the mesh. These numbers come from `gossip_sim.py`, run as in Chapter
33, and they stay valid: the `choice` experiment of Section 37.5.4 imports that model without changing it, and its
self-test checks that the old results did not move. Its own numbers, from `choice_sim.py`, use a 1 MiB payload
compressed to 746,262 bytes, 64 chunks of 16 KiB and other networks, so they are not directly comparable with these.

### 37.5.3 leansim: 200 kB proofs

`leansim` is Kamil Salakhiev's simulator in Rust, run under Shadow 3.3.0. Its report, "Propagating committee proofs:
three strategies", has been public since 24 November 2026 and changes often; we read it at commit `8c91059d` of
2 December. Chapter 36 (Section 36.8.9) gives every row and every constant.

**Setup.** 3,713 hosts: 671 supernodes (18.1 %) at 1,000 Mbit/s up and down, holding about 96 % of the 32,768
validators, and 3,042 regular hosts at 50 Mbit/s up and 100 down. Latency by country pair, "no jitter, no loss"; about
33 connections per host (Kamil said "I did 50 connections" on the call). Proofs of 200,000 bytes, 1, 2 or 4 producers
per each of 16 committees, all released at once. Two seeds; results from the second of two rounds. "These runs move
proofs only: they send no signatures and do no proving." The main measure: the time until a host holds one proof of
every committee.

Table 37.14 - Proof propagation in `leansim`, second round (seed 42 / seed 43; SEACAST from the removed version
`1b172434`)

| Proofs per committee | Design | 95th-percentile host (s) | MB sent per host | × one copy |
|---|---|---:|---:|---:|
| 1 | announce and pull | 3.05 / 2.83 | 3.3 / 3.3 | 1.02 / 1.02 |
| 1 | whole proof on gossipsub, mesh 4/8/12 | 1.80 / 1.84 | 20.3 / 20.2 | 6.36 / 6.32 |
| 1 | WOOF | 1.44 / 1.43 | 5.8 / 5.8 | 1.82 / 1.82 |
| 1 | SEACAST on Waggle (removed) | 1.86 / 1.82 | 7.6 / 7.7 | 2.38 / 2.41 |
| 2 | announce and pull | 2.33 / 2.33 | 6.6 / 6.6 | 1.02 / 1.02 |
| 2 | whole proof on gossipsub | 2.24 / 2.35 | 43.7 / 43.5 | 6.83 / 6.79 |
| 2 | WOOF | 1.86 / 1.84 | 11.3 / 11.2 | 1.77 / 1.76 |
| 2 | SEACAST on Waggle (removed) | 2.60 / 2.65 | 16.0 / 16.1 | 2.50 / 2.51 |
| 4 | announce and pull | 2.03 / 2.07 | 13.1 / 13.1 | 1.02 / 1.02 |
| 4 | whole proof on gossipsub | 3.17 / 3.14 | 85.9 / 85.4 | 6.71 / 6.67 |
| 4 | WOOF | 2.87 / 2.88 | 23.7 / 23.7 | 1.86 / 1.85 |
| 4 | SEACAST on Waggle (removed) | 3.80 / 3.81 | 35.7 / 35.7 | 2.79 / 2.79 |

The report sums up: "WOOF was fastest with one and two proofs per committee. With four, announce and pull took the lead
(2.05 against 2.87 s) while sending 45% fewer bytes; WOOF kept the shorter tail in one of the two seeds and the only
full coverage by 4 s in every run." Two further results matter for a specification. With the four aggregators of a
committee 0.6 s apart, as the `pq` branch schedules them, the first proof of every committee reached 95 % of hosts "0.85
s sooner for the whole proof, no sooner for WOOF and 0.41 s later for announce and pull". And announce and pull on one
Waggle topic, instead of a new request-response stream per message, got the first proof to 95 % of hosts "0.53 s sooner
and all four 0.68 s sooner, with 2.1% fewer bytes".

**Its limits.**

1. **One author, one harness, two seeds.** The harness, the report and the WOOF draft are by the same person. Csaba
   Kiraly reproduced the WOOF rows in the same harness (KW4 3,262 ms against Kamil's 3,253 ms at 3,713 hosts;
   Section 37.5.7). In another harness nobody has.
2. **Constants not tuned for each design.** WOOF ran with the payload binding's values, which its own draft says "were
   not tuned for proofs". For SEACAST the version of 30 November said: "SEACAST was run with its reference constants;
   nothing was tuned for 200 kB proofs on this network", and "We have not run the sweep that would show which of these
   costs the time". Its simplifications: "the per-peer queue never refuses, card 16's guard, scoring and group expiry
   are left out"; its push relation "settled at about 6 peers, the low mark, not the target of 8".
3. **One candidate removed.** SEACAST was removed from the report on 1 December (commits `894fadf7` and `70632ad9`)
   with no reason in the commits or the report. The same day vladimir-ea of Gattaca opened kamilsa/leansim PR #3,
   "add seacast node", and questioned the setup: "the aggregate test has all nodes forwarding 64 aggregates - ... in
   gossip aggregates get dropped ... if they do not add more votes", and "a/c the migalabs presentation at Devon, 53%
   of node ips are in data centres". The pull request is still open, with one comment (23 December).
4. **A clean, fast, warm network.** No loss, no jitter, no adversary; regular hosts with 50 Mbit/s up, more than the
   home node's 20; results from the second round. The earlier single-round report found WOOF fastest in all six cases,
   and the first round of these runs still does.
5. **Proofs only.** "These are proof transfers only: the runs carry no signature traffic or proving, which would
   compete for the same uplinks in a real slot." And every aggregator always broadcasts, which is "the most traffic
   the schedule can cause".

### 37.5.4 The book's model: every candidate on one network

Every comparison so far was run by the author of one of the candidates. The book's `choice` experiment
(`experiments/gossip-sim/choice_sim.py`) runs all of them in one model, by people who wrote none of them. It has seven
**arms**:

- `mesh+idontwant`: the whole payload as one gossipsub message, with IDONTWANT;
- `chunks-gossipsub`: EIP-8411's base text, 64 chunks as gossipsub messages;
- `waggle-8411`: EIP-8411 over Waggle, by the rules of PR #12671;
- `woof`: the WOOF draft, for proofs only;
- `seacast-lite`: SEACAST Lite tier 4, release `v0.13.0-rc.1`, whose rules are those of `v0.12.0`;
- `rs-chunks` and `rlnc`: ethp2p's Reed-Solomon and RLNC strategies, from the model of Chapter 33.

Chapter 44 (Section 44.4.5) shows how to run it. The last two arms model the ethp2p of autumn 2026; its present code has
no RLNC and other parameters (Section 32.9).

**The model and what it leaves out.** `choice_sim.py` builds on `gossip_sim.py`, the model of Chapter 33, without
changing it. Each node has one upload link, which sends one transmission at a time, and a serialised download link.
Control messages (IHAVE, IDONTWANT, HAVE bitmaps, Waggle's `ChunkMetadata`) cost one link delay and no bandwidth.
There is no transport: no QUIC, no congestion control, no loss. There is no CPU: coding takes no time, and a node pays
only the 20 ms validation delay before it forwards anything it rebuilt. All arms of a seed run on the same network.
Home nodes have 20 Mbit/s up and 100 down, data-centre nodes 1 Gbit/s (50/100 Mbit/s in the set-ups copied from
SEACAST's runs and from `leansim`). Payloads are compressed to 0.712 of their size, the ratio of SEACAST's test payload
(746,262 of 1,048,576 bytes); proofs are not compressed. Every figure is a mean over 5 seeds, and the result files
hold no spread across seeds. The README warns: "Differences under about 5 % should not be read as an order."

Each arm has simplifications of its own, listed in the README:

- `seacast-lite` runs on gossipsub's fixed mesh of 8; SEACAST's Waggle binding is not modelled.
- `rs-chunks` keeps one chunk in flight per peer, with sessions on the mesh and bitmaps from 50 %. These are ethp2p's
  defaults, but not the settings of Kiraly's runs.
- `waggle-8411` pushes at most twice the even share of chunks to one peer, as the Lighthouse prototype does, and asks
  for a random missing chunk, because #12671 leaves the order open.
- `woof` asks for the rarest chunk first, and its signed header is 2,843 bytes, the figure of the WOOF draft for
  2,404-byte signatures (2,703 bytes with today's 2,264-byte signatures, our arithmetic; `leansim` used
  a 2,400-byte signature). It models the draft of November, in which relays push for 250 ms; EIP-8529's push window
  of 0 has not been run in this model.
- Not modelled at all: #12674's coded descriptor, SEACAST's tier 3, and pure announce and pull.

**How to read the output.**

- `t50`, `t90`, `t95`, `t99`, `t100`: seconds until 50, 90, 95, 99 or 100 % of honest nodes can rebuild every object.
- `<=1s` to `<=4s`: the share of honest nodes that can rebuild by then.
- `up`: what an honest node uploads, all bytes on the wire, in MiB (in MB for proofs).
- `p99h`: the 99th percentile of upload over home nodes.
- `1st-s`: the upload of the busiest home relay in the first second, in MB.
- `pub`: the publisher's upload; `recv`: what a node receives; `waste`: duplicates and late pieces.
- `ctrl`: control messages per node.
- `xcopy`: `up` divided by the bytes of all objects, `leansim`'s "times one copy".

**A 1 MiB payload from a home node.** The reference run has 2,000 nodes with about 100 connections each, half of them
at home, and a home publisher. The same file has two variants: a data-centre publisher, and every node at home.

```text
# reference / reference: 1 MiB, 50 % home, home publisher
# N=2000, peers~100, D=8, seeds=1..5  (times in s)
arm                 t50    t90    t99   t100  <=1s  <=2s  <=3s  <=4s
mesh+idontwant    1.097  1.217  1.328  1.578   41%  100%  100%  100%
chunks-gossipsub  1.174  1.287  1.357  1.433    9%  100%  100%  100%
waggle-8411       1.278  1.448  1.597  1.711    0%  100%  100%  100%
seacast-lite      0.851  0.941  1.013  1.098   98%  100%  100%  100%
rs-chunks         1.811  2.187  2.441  2.702    0%   72%  100%  100%
rlnc              1.141  1.512  1.762  1.925   30%  100%  100%  100%

# MiB per node (1st-s: MB, busiest home relay)
arm                 up  p99h  1st-s    pub  recv  waste  ctrl
mesh+idontwant    3.01  8.40   1.39  25.34  3.01   2.30    75
chunks-gossipsub  3.91  3.52   2.40  15.38  3.91   3.18   685
waggle-8411       1.17  3.09   2.27   3.71  1.17   0.45  2295
seacast-lite      2.02  1.98   2.24   2.58  2.02   1.28  1342
rs-chunks         1.69  2.30   1.61   2.08  1.69   0.98    10
rlnc              1.25  1.68   1.79   1.76  1.25   0.39   638
```

```text
# reference / data-centre publisher
# N=2000, peers~100, D=8, seeds=1..5  (times in s)
arm                 t50    t90    t99   t100  <=1s  <=2s  <=3s  <=4s
mesh+idontwant    0.431  0.549  0.655  0.859  100%  100%  100%  100%
chunks-gossipsub  0.345  0.476  0.586  0.802  100%  100%  100%  100%
waggle-8411       0.984  1.190  1.367  1.475   52%  100%  100%  100%
seacast-lite      0.422  0.503  0.581  0.682  100%  100%  100%  100%
rs-chunks         1.749  2.134  2.411  2.612    0%   76%  100%  100%
rlnc              1.106  1.483  1.733  1.892   37%  100%  100%  100%

# MiB per node (1st-s: MB, busiest home relay)
arm                 up  p99h  1st-s    pub  recv  waste  ctrl
mesh+idontwant    2.98  7.26   2.17  15.37  2.98   2.27    75
chunks-gossipsub  3.28  5.65   2.38  12.52  3.28   2.55   649
waggle-8411       1.76  2.83   2.35   4.09  1.76   1.04  1502
seacast-lite      2.12  1.34   1.55  12.23  2.12   1.39  1469
rs-chunks         1.64  2.22   1.63   2.20  1.64   0.92    10
rlnc              1.19  1.60   1.57   1.93  1.19   0.33   638
```

```text
# reference / 100 % home nodes
# N=2000, peers~100, D=8, seeds=1..5  (times in s)
arm                 t50    t90    t99   t100  <=1s  <=2s  <=3s  <=4s
mesh+idontwant    3.837  4.519  4.807  4.997    0%    2%   14%   60%
chunks-gossipsub  1.691  1.817  1.884  1.942    0%  100%  100%  100%
waggle-8411       1.426  1.567  1.677  1.773    0%  100%  100%  100%
seacast-lite      1.067  1.193  1.286  1.331   34%  100%  100%  100%
rs-chunks         1.898  2.162  2.424  2.675    0%   67%  100%  100%
rlnc              1.304  1.560  1.785  1.967   13%   99%  100%  100%

# MiB per node (1st-s: MB, busiest home relay)
arm                 up   p99h  1st-s    pub  recv  waste  ctrl
mesh+idontwant    2.96  21.92   1.38  42.42  2.96   2.25    75
chunks-gossipsub  3.30   4.34   2.37  16.48  3.30   2.57   708
waggle-8411       1.06   3.09   2.28   3.40  1.06   0.34  2454
seacast-lite      1.23   2.28   2.14   2.67  1.23   0.49  1333
rs-chunks         1.78   2.45   1.51   1.92  1.78   1.06    10
rlnc              1.39   1.95   1.63   1.64  1.39   0.53   638
```

Four things stand out, all of them in this model only.

- `seacast-lite` has the shortest `t99` in all three: 1.013, 0.581 and 1.286 s. With a data-centre publisher,
  `chunks-gossipsub` is as fast (0.586 s).
- With half the nodes at home, the whole message (`t99` 1.328 s) beats every piece-based arm except `seacast-lite`.
  With every node at home it collapses: `t99` 4.807 s, and its publisher uploads 42.42 MiB, "because the lazy path's
  IWANTs all go to it" (README).
- `waggle-8411` uploads the least in the reference (1.17 MiB per node), but its `t99` is 1.597 s, and a data-centre
  publisher helps it little (1.367 s, against 0.581 s for `seacast-lite`); only the two ethp2p models gain less. The
  README's reason: the rules push each chunk to 2 peers, and the rest is pulled one request per peer at a time.
- `rs-chunks`, with one chunk in flight per peer, is the slowest arm at 1 MiB in every variant, except the whole
  message when every node is at home.

**Size, home uplink, connections.** The reference run repeated with other sizes, other home uplinks and fewer
connections:

```text
# size / object size
# N=2000, peers~100, D=8, seeds=1..5  (s; MiB/node)
size     arm                 t50    t99   t100  <=3s     up   recv  waste
0.25MiB  mesh+idontwant    0.552  0.743  0.825  100%   0.85   0.85   0.67
0.25MiB  chunks-gossipsub  0.653  0.813  0.873  100%   1.29   1.29   1.09
0.25MiB  waggle-8411       0.617  0.900  0.965  100%   0.46   0.46   0.26
0.25MiB  seacast-lite      0.437  0.600  0.656  100%   0.61   0.61   0.43
0.25MiB  rs-chunks         0.582  0.898  1.008  100%   0.48   0.48   0.30
0.25MiB  rlnc              0.453  0.695  0.782  100%   0.38   0.38   0.19
1MiB     mesh+idontwant    1.097  1.328  1.578  100%   3.01   3.01   2.30
1MiB     chunks-gossipsub  1.174  1.357  1.433  100%   3.91   3.91   3.18
1MiB     waggle-8411       1.278  1.597  1.711  100%   1.17   1.17   0.45
1MiB     seacast-lite      0.851  1.013  1.098  100%   2.02   2.02   1.28
1MiB     rs-chunks         1.811  2.441  2.702  100%   1.69   1.69   0.98
1MiB     rlnc              1.141  1.762  1.925  100%   1.25   1.25   0.39
4MiB     mesh+idontwant    3.000  3.402  4.237   42%  12.29  12.29   9.44
4MiB     chunks-gossipsub  4.373  4.544  4.612   15%  15.03  15.03  12.16
4MiB     waggle-8411       4.219  5.372  5.647    0%   3.62   3.62   0.77
4MiB     seacast-lite      2.855  3.110  3.305   92%   9.50   9.50   5.41
4MiB     rs-chunks         5.573  8.167  8.841    0%   5.43   5.43   2.57
4MiB     rlnc              2.348  3.404  3.637   91%   4.98   4.98   1.55
```

```text
# uplink / uplink of home nodes
# N=2000, peers~100, D=8, seeds=1..5  (s; MiB/node)
up   arm                 t50    t99   t100  <=3s    up  recv  waste
20M  mesh+idontwant    1.097  1.328  1.578  100%  3.01  3.01   2.30
20M  chunks-gossipsub  1.174  1.357  1.433  100%  3.91  3.91   3.18
20M  waggle-8411       1.278  1.597  1.711  100%  1.17  1.17   0.45
20M  seacast-lite      0.851  1.013  1.098  100%  2.02  2.02   1.28
20M  rs-chunks         1.811  2.441  2.702  100%  1.69  1.69   0.98
20M  rlnc              1.141  1.762  1.925  100%  1.25  1.25   0.39
10M  mesh+idontwant    1.575  1.806  2.278  100%  2.94  2.94   2.23
10M  chunks-gossipsub  1.879  2.063  2.140  100%  3.70  3.70   2.97
10M  waggle-8411       2.116  2.613  2.772  100%  1.04  1.04   0.31
10M  seacast-lite      1.232  1.393  1.466  100%  1.88  1.88   1.14
10M  rs-chunks         2.022  2.651  2.874  100%  1.77  1.77   1.06
10M  rlnc              1.441  1.907  2.052  100%  1.44  1.44   0.59
5M   mesh+idontwant    2.536  2.770  4.275   60%  2.95  2.95   2.24
5M   chunks-gossipsub  4.527  4.694  4.776    5%  3.76  3.76   3.03
5M   waggle-8411       3.860  4.617  4.849    0%  0.99  0.99   0.27
5M   seacast-lite      1.946  2.116  2.217  100%  1.77  1.77   1.03
5M   rs-chunks         2.560  3.067  3.304   97%  1.83  1.83   1.12
5M   rlnc              2.115  2.360  2.484  100%  1.73  1.73   0.87
```

```text
# conns / connections per node
# N=2000, peers~16, D=8, seeds=1..5  (s; MiB/node)
conns  arm                 t50    t99   t100  <=3s    up  recv  waste
16     mesh+idontwant    1.002  1.245  1.514  100%  2.70  2.70   1.99
16     chunks-gossipsub  1.077  1.285  1.400  100%  3.57  3.57   2.84
16     waggle-8411       1.233  1.920  2.246  100%  1.00  1.00   0.27
16     seacast-lite      0.869  1.025  1.091  100%  2.01  2.01   1.27
16     rs-chunks         1.854  2.496  2.731  100%  1.68  1.68   0.96
16     rlnc              1.187  1.799  1.959  100%  1.26  1.26   0.40
32     mesh+idontwant    1.009  1.246  1.464  100%  2.79  2.79   2.08
32     chunks-gossipsub  1.063  1.264  1.379  100%  3.66  3.66   2.93
32     waggle-8411       1.122  1.553  1.631  100%  1.08  1.08   0.36
32     seacast-lite      0.893  1.044  1.117  100%  2.01  2.01   1.28
32     rs-chunks         1.893  2.530  2.753  100%  1.74  1.74   1.02
32     rlnc              1.213  1.787  1.956  100%  1.32  1.32   0.46
100    mesh+idontwant    1.097  1.328  1.578  100%  3.01  3.01   2.30
100    chunks-gossipsub  1.174  1.357  1.433  100%  3.91  3.91   3.18
100    waggle-8411       1.278  1.597  1.711  100%  1.17  1.17   0.45
100    seacast-lite      0.851  1.013  1.098  100%  2.02  2.02   1.28
100    rs-chunks         1.811  2.441  2.702  100%  1.69  1.69   0.98
100    rlnc              1.141  1.762  1.925  100%  1.25  1.25   0.39
```

(The header line of `results/choice-conns.txt` says `peers~16` for all its rows, although the rows are for 16, 32 and
100 connections; the header gives the peer count of the first rows only. Its rows for 100 connections equal those of the
reference run.) `seacast-lite` keeps the shortest `t99` at every size, uplink and connection count. At 4 MiB `rlnc` has
the shorter median (2.348 against 2.855 s), and the two chunked arms without a code fall behind (`t99` 4.544 s for
`chunks-gossipsub`, 5.372 s for `waggle-8411`), and so does `rs-chunks` with one chunk in flight per peer (8.167 s):
only 15 % of nodes can rebuild by 3 s with `chunks-gossipsub`, and none with `waggle-8411`. The whole message, with no
code either, has the second shortest `t99` there (3.402 s, level with `rlnc`'s 3.404 s). `waggle-8411` suffers most from
slow home uplinks (`t99` 4.617 s at 5 Mbit/s) and from fewer connections (1.920 s at 16). `chunks-gossipsub` also falls
behind at 5 Mbit/s (`t99` 4.694 s).

**Silent nodes.** A share of the nodes takes pieces and forwards nothing:

```text
# silent / share of silent nodes
# N=2000, peers~100, D=8, seeds=1..5  (s; MiB/node)
silent  arm                 t50    t99   t100  <=3s    up  recv  waste
0%      mesh+idontwant    1.097  1.328  1.578  100%  3.01  3.01   2.30
0%      chunks-gossipsub  1.174  1.357  1.433  100%  3.91  3.91   3.18
0%      waggle-8411       1.278  1.597  1.711  100%  1.17  1.17   0.45
0%      seacast-lite      0.851  1.013  1.098  100%  2.02  2.02   1.28
0%      rs-chunks         1.811  2.441  2.702  100%  1.69  1.69   0.98
0%      rlnc              1.141  1.762  1.925  100%  1.25  1.25   0.39
10%     mesh+idontwant    1.129  1.369  1.766  100%  3.39  2.67   1.96
10%     chunks-gossipsub  1.584  1.755  1.838  100%  4.36  3.63   2.90
10%     waggle-8411       1.230  1.515  1.654  100%  1.16  1.16   0.44
10%     seacast-lite      0.897  1.074  1.189  100%  2.28  1.91   1.18
10%     rs-chunks         1.874  2.718  3.350  100%  2.91  1.61   0.89
10%     rlnc              1.217  2.066  2.691  100%  2.09  1.23   0.37
20%     mesh+idontwant    1.156  1.451  1.988  100%  3.79  2.36   1.65
20%     chunks-gossipsub  1.555  1.753  1.857  100%  4.67  3.20   2.47
20%     waggle-8411       1.180  1.449  1.534  100%  1.16  1.16   0.44
20%     seacast-lite      1.109  1.304  1.396  100%  2.58  1.84   1.11
20%     rs-chunks         1.987  3.179  4.491   98%  3.97  1.56   0.85
20%     rlnc              1.394  2.524  3.752  100%  3.02  1.29   0.43
```

With 20 % silent nodes, `t99` grows by about 9 % for the whole message, 29 % for `seacast-lite` and 30 % for
`rs-chunks`, and the last nodes of the two ethp2p models take longest (`t100` 4.491 s for `rs-chunks`, 3.752 s for
`rlnc`). `waggle-8411` gets faster. The README gives the reason: silent nodes "never announce, so nobody pushes to
them". This is the only adversary in the model.

**200 kB proofs: 1, 4 and 16 at once.** This part copies `leansim`'s mix of links (18.1 % of hosts at 1 Gbit/s, the rest
at 50/100 Mbit/s) and its connection count (about 34 here, about 33 in `leansim`), with data-centre producers, on 1,000
nodes. Sixteen proofs at once is `leansim`'s case of one proof per committee.

```text
# proof / 200 kB proofs, leansim's mix, dc producers
# N=1000, peers~34, D=8, seeds=1..5  (s; MB/node)
objs  arm                 t50    t95   t100  <=2s    up  xcopy  ctrl
1     mesh+idontwant    0.438  0.592  0.729  100%  0.96   4.81    28
1     chunks-gossipsub  0.479  0.585  0.670  100%  1.43   7.17   588
1     waggle-8411       0.579  0.812  0.960  100%  0.49   2.43   436
1     seacast-lite      0.341  0.480  0.560  100%  0.67   3.34   342
1     rs-chunks         0.503  0.718  0.885  100%  0.56   2.81    10
1     rlnc              0.397  0.573  0.669  100%  0.46   2.32   128
1     woof              0.668  0.900  1.053  100%  0.47   2.34   399
```

```text
# proof / 200 kB proofs, leansim's mix, dc producers
# N=1000, peers~34, D=8, seeds=1..5  (s; MB/node)
objs  arm                 t50    t95   t100  <=2s    up  xcopy  ctrl
4     mesh+idontwant    0.577  0.782  0.982  100%  3.11   3.89   111
4     chunks-gossipsub  0.783  0.921  0.996  100%  4.28   5.35  2365
4     waggle-8411       0.787  1.011  1.184  100%  1.63   2.04  2027
4     seacast-lite      0.514  0.650  0.773  100%  2.34   2.93  1302
4     rs-chunks         0.771  0.950  1.090  100%  2.16   2.70    39
4     rlnc              0.644  0.771  0.871  100%  1.79   2.24   511
4     woof              0.825  1.039  1.190  100%  1.62   2.02  1787
```

```text
# proof / 200 kB proofs, leansim's mix, dc producers
# N=1000, peers~34, D=8, seeds=1..5  (s; MB/node)
objs  arm                 t50    t95   t100  <=2s     up  xcopy   ctrl
16    mesh+idontwant    0.890  1.323  2.020  100%   9.11   2.85    448
16    chunks-gossipsub  1.378  1.651  1.954  100%  11.14   3.48   9562
16    waggle-8411       1.291  1.435  1.578  100%   5.40   1.69  12423
16    seacast-lite      0.825  1.007  1.331  100%   7.21   2.25   4815
16    rs-chunks         1.159  1.332  1.494  100%   6.92   2.16    157
16    rlnc              0.969  1.132  1.258  100%   5.83   1.82   2043
16    woof              1.291  1.422  1.586  100%   5.31   1.66  10985
```

With one proof, `seacast-lite` (`t95` 0.480 s) and `rlnc` (0.573 s) are the fastest and `woof` the slowest (0.900 s).
The README explains where `woof` loses time: tracking starts only with the first message, requests wait
`REQUEST_DELAY` after that, and the first piece to each peer carries the 2,843-byte header. With sixteen proofs the
gaps shrink: `seacast-lite` 1.007 s, `rlnc` 1.132, `mesh+idontwant` 1.323, `rs-chunks` 1.332, `woof` 1.422,
`waggle-8411` 1.435, `chunks-gossipsub` 1.651. `woof` and `waggle-8411` upload the least (1.66 and 1.69 copies),
`chunks-gossipsub` the most (3.48).

**Checked against the published figures.** No constant was changed to come closer to any published figure. Table 37.15
sets the model's numbers beside the three comparisons of Sections 37.5.1 and 37.5.3. For SEACAST's comparison the model
copies its set-up (500 nodes, 16 connections, all at home on 50/100 Mbit/s, or 20 % at 1 Gbit/s with a data-centre
builder, called "dcb20"), and `rs-chunks` runs as SEACAST's adapter ran ECBroadcast: sessions on every connection,
bitmaps from the first chunk. For Kiraly's Waggle runs it uses 100 nodes; his comment gives no bandwidth, so the README
assumes the 50/100 Mbit/s of his other runs.

Table 37.15 - The book's model against the published figures (published: medians or seeds as given in Sections 37.5.1
and 37.5.3; ours: means over 5 seeds; from the README of the experiment)

| Comparison | Design / our arm | Published time | Our time | Published bytes | Our bytes |
|---|---|---|---|---|---|
| SEACAST's, all home, p99 and MiB received | SEACAST tier 4 / `seacast-lite` | 0.638 s | 0.820 s | 1.31 | 1.66 |
| same | ECBroadcast RS / `rs-chunks` | 0.967 s | 1.720 s | 3.67 | 1.47 |
| same | gossipsub / `mesh+idontwant` | 4.52 s | 1.912 s | 4.20 | 2.85 |
| SEACAST's, dcb20 | SEACAST / `seacast-lite` | 0.449 s | 0.648 s | 1.65 | 1.97 |
| same | ECBroadcast / `rs-chunks` | 0.577 s | 1.745 s | 2.86 | 1.51 |
| same | gossipsub / `mesh+idontwant` | 1.58 s | 1.057 s | 3.78 | 2.68 |
| Kiraly on Waggle, 100 nodes, p99 and MiB received | SEACAST tier 4 / `seacast-lite` | 556 ms | 731 ms | 1.23 | 1.65 |
| same | #12671 / `waggle-8411` | 985 ms | 1,434 ms | 1.36 | 1.13 |
| same | #12674 (coded descriptor) | 938 ms | not modelled | 1.49 | not modelled |
| `leansim`, 16 proofs, p95, MB sent, times one copy | WOOF / `woof` | 1.44 / 1.43 s | 1.422 s | 5.8; 1.82 | 5.31; 1.66 |
| same | whole proof on gossipsub / `mesh+idontwant` | 1.80 / 1.84 s | 1.323 s | 20.3; 6.36 / 6.32 | 9.11; 2.85 |
| same | SEACAST on Waggle (removed) / `seacast-lite` | 1.86 / 1.82 s | 1.007 s | 7.6; 2.38 / 2.41 | 7.21; 2.25 |
| same | announce and pull | 3.05 / 2.83 s | not modelled | 3.3; 1.02 | not modelled |

**Where the model agrees.**

- SEACAST is the fastest of the three designs in both of SEACAST's networks, and faster and lighter than gossipsub.
  On the all-home network the order of time is SEACAST, then RS, then gossipsub, as published. A data-centre builder
  speeds SEACAST up by about a quarter in both: 0.638 to 0.449 s published, 0.820 to 0.648 s here.
- SEACAST's rules beat #12671's on 100 nodes by a similar factor: 1.77 times published, 1.96 times here.
- For proofs, `woof` matches `leansim` in time (1.422 s against 1.44 / 1.43 s) and comes close in bytes (1.66 copies
  against 1.82; the README notes that `leansim` counts every QUIC stream write, control included). SEACAST's bytes are
  close too (2.25 against 2.38 / 2.41 copies), and bytes per copy rank in the same order: WOOF, then SEACAST, then
  whole-message gossipsub.

**Where it does not, with the README's reasons.**

- **The model's SEACAST is 29 % (all home) and 44 % (dcb20) slower than published, and sends 27 % and 19 % more.** In
  one all-home run, of the 1.70 MiB a node receives, 0.73 MiB are the chunks it needs, 0.51 MiB duplicates and
  0.46 MiB chunks that arrive after the node already holds enough. Two features of the model may explain this, "but
  we have not tested either": its send window holds W = 69 chunks at 50 Mbit/s with HAVEs as the only brake, and
  control is free, so nothing slows the pushes.
- **The RS arm is 1.8 times (all home) and 3 times (dcb20) slower than ECBroadcast, and sends 2.5 and 1.9 times fewer
  bytes.** The model keeps one chunk in flight per peer; in the published runs most of ECBroadcast's bytes "are
  duplicates that arrive before a cancellation takes effect". The two sit at opposite ends of one trade-off, "so on
  this comparison the RS arm is not a model of ECBroadcast as run there".
- **The model's gossipsub is 2.4 times faster on the all-home network.** Possible causes in the README: IDONTWANT,
  free control, no QUIC overhead and no flood publishing. With a data-centre builder the model's gossipsub is faster
  than its RS, which reverses the published order.
- **Kiraly's Waggle runs: both of the model's times are longer (31 % and 46 %), and the order of bytes is reversed.**
  Here `waggle-8411` receives the fewest bytes of all arms; Kiraly measured it above SEACAST. "His bytes include the
  transport and every control message, and Waggle's `ChunkMetadata` to every peer every 50 ms costs nothing in our
  model."
- **Whole-proof gossipsub sends far fewer bytes than in `leansim`: 2.85 copies against 6.3 to 6.8** (and 4.81 with a
  single proof), and it is faster (1.323 against 1.80 s). The README's guess is the queueing model: in the model a
  node's transmissions wait in one application queue, where an IDONTWANT can still drop them, while "a QUIC stack
  writes to streams at once". "We have not tested this."
- **The order of SEACAST and WOOF is reversed.** Here SEACAST is the fastest arm for 16 proofs (1.007 s); in
  `leansim` it trailed WOOF in every case and seed. The two SEACASTs differ: `leansim`'s is an independent
  implementation on the Waggle binding, with a push relation of about 6 peers, no guard and constants sized for
  1 MiB; the model's uses the gossipsub binding's mesh of 8, free control messages and the guard. "We have not found
  which of these causes the difference."
- **Not run.** `leansim`'s case of four proofs per committee (64 at once), announce and pull, SEACAST's Waggle binding
  and #12674's coded descriptor are not in the model.

So the model confirms orders more often than times. It agrees with SEACAST's author that SEACAST's rules lead on
payloads, and with WOOF's author on WOOF's own figures, but it disagrees with `leansim` about SEACAST against WOOF,
and about how many copies whole-message gossipsub sends. It is one simple model, written by the book's authors, with
no transport and no CPU.

### 37.5.5 What agrees, what does not, and why

Table 37.16 sets the findings of the harnesses against each other.

Table 37.16 - Where the simulations agree and where they do not (runs of October to 3 December 2026)

| Finding | Kiraly | ethp2p | EIP-8411 cross-check | `leansim` | the book's first model (`gossip_sim.py`) | the book's `choice` model | How strong |
|---|---|---|---|---|---|---|---|
| Pieces beat whole messages on home links for objects of about 1 MiB and more | yes, about 7 times (all-home) | yes, 5.2 times at the median for 2 MiB (500 nodes, whole messages against coded pieces) | yes, 4.1 to 6.5 times | at 200 kB: yes at the 95th percentile with one, two and four proofs per committee (WOOF 1.44, 1.86, 2.87 s against the whole proof's 1.80, 2.24, 3.17 s, seed 42); the whole proof led at the median and, with staggered aggregators, for the first proof | yes when links are slow; no when every node is in a data centre | with every node at home, yes (whole message `t99` 4.807 s, piece-based arms 1.286 to 2.424 s); with half at home, the whole message (1.328 s) beat every piece-based arm except SEACAST (1.013 s) | strong for 1 MiB when every node is at home; mixed when half are; weak at 200 kB; reversed on fast networks |
| Whole messages cost several copies per node | 5.8 copies of the compressed payload at 1 MiB (Table 35.10) | not published | not published | 6.3 to 6.8 times one copy | 9.6 times uploaded (2 MB, half the nodes at home); 4.3 with IDONTWANT | 2.85 to 4.81 copies of a proof, far fewer than `leansim`; the README suspects its queue model | strong that it is several; the number depends on the queue model |
| SEACAST's rules lead other piece-based rules | yes, against #12671 and ECBroadcast | not run | not run | no: behind WOOF in every case, untuned, then removed | not modelled | yes, in every payload run and for 1 to 16 proofs, on the gossipsub binding; this SEACAST is 29 to 44 % slower than the published runs | contested: the harness of its author and the book's model for it, `leansim` against it |
| WOOF leads SEACAST for proofs | 3 December, in `leansim`: no; SW-Pull+2 level with KW4 when honest (1,185 against 1,238 ms), two to three times faster with withholders or liars; Go host against Rust host | not run | not run | yes, in every case and seed | not modelled | no: SEACAST first (`t95` 1.007 s for 16 proofs), WOOF fifth of seven (1.422 s) | contested: three sets of runs, two of them by authors of a candidate; the causes have not been found |
| Pure announce and pull is competitive | 3 December, in `leansim`: 1,976 ms against KW4's 1,238 ms at 3.21 against 3.86 MB, one proof per committee | not run | not run | yes with four proofs per committee; slowest with one | not modelled | not modelled | two authors, one harness; slower with one proof per committee in both |
| Coding helps | in the mixed network (775 to 540 ms on Waggle); little at home | no answer: no run separates coding from cutting into pieces (Section 33.8.1) | not run | the coded design trailed the plain one, untuned | codes beat the mesh at 2 MB and lose at 1 kB | RLNC has the shortest median at 4 MiB; the RS model, with one chunk in flight per peer, is the slowest piece-based arm at 1 MiB; the last nodes of the two ethp2p models slow down most with silent nodes | the gain shows in tails and under withholding; no harness tested plain chunks under withholding |

Why do they disagree? Seven differences in the setups explain most of it.

1. **Object size.** A 1 MiB payload in 64 pieces of 16 KiB is limited by transfer time on a home uplink; a 200,000-byte
   proof in 64 pieces of 3,125 bytes is limited by round trips. Chapter 34 (Section 34.6.6) computed one pull round
   from a home server at about 151 ms, of which only 1.4 ms is transfer. When round trips dominate, pulling costs
   little extra time and saves all duplicates.
2. **Objects in flight.** One payload per slot against up to 64 proofs released at once. In `leansim`, WOOF got slower
   as producers were added (1.43 to 2.87 s) and announce and pull faster (2.94 to 2.05 s).
3. **The network.** Kiraly's all-home network has no fast node; in `leansim` 18 % of hosts at 1 Gbit/s hold 96 % of the
   validators. The book's first model shows the whole mesh going from the slowest design to the fastest as data-centre
   nodes replace home nodes; in the `choice` model the whole message reaches 99 % of nodes in 4.807 s with every node
   at home and in 1.328 s with half of them.
4. **Who tuned what.** SEACAST was tuned over months in Kiraly's harness and ran untuned in `leansim`; WOOF uses the
   payload binding's constants, which its draft says "were not tuned for proofs", and of the payload rules #12674
   says: "The dissemination parameters were chosen for a fixed count of 64."
5. **Connections.** 16 per node in Kiraly's runs, about 33 to 50 in `leansim`, about 100 on mainnet. Designs whose
   sessions span every connection (ECBroadcast, #12671's push targets) behave differently as the count grows.
6. **The link and queue model.** Kiraly on 27 November: the way a simulator models the link "changes a lot how you
   simulate the link below it, and it's just 30% of difference between two simulators". Replacing his queue model by
   Shadow's made ECBroadcast slower and gossipsub faster (Section 35.10.1).
7. **The price of control messages.** The book's `choice` model charges nothing for them. That flatters the arms that
   send many: in its reference run `waggle-8411` sends 2,295 control messages per node, `seacast-lite` 1,342 and
   `rs-chunks` 10. Kiraly's byte counts include every control message, and `leansim` counts every stream write.

### 37.5.6 What a model of this kind cannot say

Every number in this section comes from a simulator. Chapter 36 (Section 36.10) explains how to read such studies; here
is what all of them leave out for this choice:

- **Loss and jitter.** Every harness above runs clean links. The vote study of Chapter 36 found that loss on the
  access line matters more than raw speed (Section 36.6.5).
- **Other traffic.** Proofs share the uplink with votes, blocks, columns and proving; payloads share it with
  attestations. Sukun Tarachandani on 2 December: "22MB in 4s is pretty much full bw utilisation of that node which
  will interfere with other messages." Only the full-slot runs of Section 37.5.7 have other traffic.
- **Adversaries.** WOOF has been run with withholding and lying *peers*, by Kiraly and in the devnet report (Section
  37.5.7). Withholding producers and invalid proofs remain unrun. Only SEACAST's author has published stress runs of
  SEACAST. The book's `choice` model adds silent nodes (10 and 20 %), and nothing else: no withholding builder, no
  invalid chunks, no false bitmaps.
- **CPU.** Decoding, chunk proofs, signature checks and `stark_verify_aggregates` take no time in most models, and
  none in the book's.
- **Transport and control.** The book's `choice` model has no QUIC, no congestion control and no loss, and its control
  messages cost one link delay and no bytes. The README of the experiment says this "flatters every arm that sends
  many control messages".
- **Spread across runs.** The book's figures are means over 5 seeds, with no spread recorded; differences under
  about 5 % are not an order.
- **The real graph.** About 9,000 nodes with about 100 peers each, churn, NAT, and clients with different queue sizes
  and framing.
- **Scoring.** No harness models peer scores, which on mainnet decide who stays in a mesh (Chapter 20).

So a model can rank designs on the happy path and show mechanisms. It cannot show that a design is safe, or that it
fits a real slot. That is the job of devnets and adversarial tests, which Section 37.9 lists.

### 37.5.7 The runs of December 2026: whole slots, attackers and devnets

December added three things that the earlier runs lack: a whole slot of traffic, misbehaving peers, and real clients.
The runs up to 5 December use the signature sizes of November (2,404 to 2,548 bytes per vote), and this section quotes
them with those sizes.

**The devnets** (8 to 12 December). pq-devnet-2, 3 and 4 ran PQ-Gasper on the same 189 machines and changed only the
transport of the aggregates. Table 36.16 has the numbers. With one committee per slot the three transports were
equal. With 16 committees, the 95th percentile on small nodes was 12.3 s on gossipsub, 6.9 s with WOOF as announce and
pull, and more than 24 s with WOOF and a push window. On supernodes gossipsub was the fastest. So the first test on real
clients confirms that pieces and pulling help slow nodes, and it contradicts the simulations on the push window. No
SEACAST devnet was run.

**Whole slots in four arms** (Csaba Kiraly, 22 December). His simulator Wavetank ran 1,000 nodes in five tiers with
every message of a slot, for PQ-Gasper and for PQ Orbit. Sections 36.8.10 and 36.11.4 explain the set-up and the
results. For this chapter four lines are enough:

- PQ-Gasper: only SEACAST delivered everything in time to 50/25 links. EIP-8529 repaired the aggregates, but block and
  payload on plain gossipsub still came late, because the downlink was full. Gossipsub-Plus came close once its nodes
  dropped the votes and aggregates of a slot at its end: every payload of 1 MiB was in time, and at least 98.7 % of the
  votes inside the aggregates.
- PQ Orbit with a payload of 1 MiB: gossipsub lost most 50/25 nodes from the second slot on. Gossipsub-Plus, which
  changes no message, kept up.
- PQ Orbit with a payload of 5.6 MB, or with a payload of 1.68 MB from a home builder: only SEACAST kept up.
- The author of SEACAST ran all arms. The code is public, and we found no rerun by others.
- New runs of 26 December add Gossipsub-PushPull. For the slowest home nodes in a PQ Orbit slot with a payload of 1 MiB
  it beat Gossipsub-Plus in time and traffic, and it delayed the block at fast nodes from 0.70 to 2.04 s (Table 20.4).
  It has not been compared with SEACAST in the same runs.

**WOOF under attack** (Csaba Kiraly, "WOOF protocol variants", 3 December). Kiraly took `leansim`, Kamil's harness,
and ran Kamil's WOOF variants KW1 to KW4 beside SEACAST profiles and announce and pull on Waggle. KW4 is WOOF with push
window 0 and request delay 0, the settings of EIP-8529. SW-Pull+2 cuts the proof at 16 KiB into 13 data and 13 parity
chunks, and nobody pushes. A node keeps at most one ask open at each peer for a proof, plus two spare asks beyond the
chunks it lacks. It asks another peer after 400 ms and parks a peer after 800 ms. The network has 928 hosts (168 at
1 Gbit/s, the rest at 100/50 Mbit/s), about 33 peers each, 16 committees and proofs of 200,000 bytes; seed 42.

Table 37.17 - WOOF variants in Kiraly's runs (95th-percentile ready time; 928 hosts; 3 December 2026)

| Case | SW-Pull+2 | KW4 (EIP-8529) |
|---|---|---|
| one proof per committee, honest | 1,185 ms, 4.35 MB per host | 1,238 ms, 3.86 MB per host |
| four staggered proofs per committee | 3,173 ms, 17.24 MB | 3,175 ms, 15.37 MB |
| 20 % withholders, one proof | 1,502 ms | 3,400 ms |
| 20 % liars, one proof | 1,633 ms | 3,650 ms |
| 40 % liars, one proof | 2,608 ms | 6,875 ms |
| four staggered proofs and 20 % withholders | 3,576 ms | 5,397 ms |

A **withholder** announces chunks and never serves them; a **liar** also announces every chunk. With honest peers the
two are level, and KW4 sends about 11 % fewer bytes. With 20 % withholders or liars KW4 slows to between 2.7 and
2.9 times its honest time, SW-Pull+2 to between 1.3 and 1.4 times. Kiraly credits the two spare asks: without them,
his SW-Pull took 2,015 ms with 20 % withholders and 3,076 ms with 20 % liars. Our reading adds the code: a node that
waits for one particular plain chunk depends on the peers that announced it, while any 13 of 26 coded chunks will do.
Announce and pull of the whole proof took 1,976 ms at 3.21 MB. Kiraly: "That is why we recommend it" (SW-Pull+2). His
caveats: Shadow charges no CPU; SW-Pull+2 runs in a Go host and KW4 in a Rust host, so the comparison crosses two
software stacks; and liars that announce only what honest peers announce were not run. At 3,713 hosts his KW rows
reproduce Kamil's (KW4 3,262 ms against Kamil's 3,253 ms), the first reproduction of `leansim` rows by a second person.

**Wildcomb against #12671** (Kiraly, 3 December). For payloads, Kiraly ran the rules of #12671 against "Wildcomb",
his schedule for PR #12674: Reed-Solomon at rate 1/2, push until 2 peers of a relation of about 8 hold a chunk, rarest
first. He used ec-sim (rust-libp2p, QUIC, Shadow) with 1 MiB payloads. On 512 nodes with a home builder at 25 Mbit/s
up, the median node held the payload after 1,633 ms with #12671 and 1,067 ms with Wildcomb, at 1.56 and 2.03
payloads of bytes per node. seacast-go pulling only took 1,049 ms at 1.15. Over the networks he ran, the median node
was 29 to 39 % sooner with Wildcomb, and the 99th percentile 0.3 to 0.65 s sooner. The Wildcomb branches are not
public, and the implementation he ran departs from the written revision in several points; he announced reruns over
ten seeds.

**Erasure coding for WOOF** (Appendix B of the devnet report, simulation, one seed). WOOF with announce and pull ran
on 3,712 hosts, with plain proofs and with proofs extended by Reed-Solomon to 128 chunks. Up to 10 % of the peers
announced chunks and never served them. The 95th percentile of small nodes stayed at about 4.4 s with coding, whatever
the share of withholders, and was 5.0 to 5.4 s without. On fast nodes both forms lost about 1.2 s at 10 %, "because
their extra delay comes from requests to withholders timing out". This is the first run of coding for proofs by
somebody other than SEACAST's author. It finds a smaller gain than Kiraly did, with a smaller share of withholders.

**Votes by announce and request** (Chapter 36, Section 36.8.10). Sukun Tarachandani's Pollinate on 100 nodes
delivered a burst of 2,000 votes of 2,404 bytes to home nodes in 2.15 s. Gossipsub at mesh degree 8 took 15.10 s. His
agent's full slots with Pollinate and WOOF on 100 and 200 nodes are marked "Not reviewed by a person". The agents of
the PQ-DC strawman, whose text Yann Vonlanthen has not reviewed, ran a paced pull on 2,048 nodes in Shadow. In the
worst slot 99.70 % of 50/15 nodes held every vote
at 12 s, against 60.9 % on gossipsub. With the whole slot on 512 hosts, every class failed.

**The MTU.** Two notes looked at whether a vote should fit in one packet. Kamil's "Crossing the MTU Is Not the Goal"
found messages of 1,500 bytes 33 ms slower than messages of 1,400 at the 95th percentile, "no cliff at the MTU".
Kiraly's "The MTU budget for post-quantum votes" (7 December) gives the largest signature that fits. In his model a
PQ-Gasper vote travels in two packets on 1,500-byte paths with a signature of up to 2,499 bytes, so today's 2,264 bytes
fit (our reading; he counted with 1,556 and 2,404 bytes). It fits one packet only with a signature of at most
1,071 bytes on the tightest path (1,102 on QUIC alone); 1,204 bytes sits just at the edge, with typical framing.

**What December changes in Table 37.16.** "Pieces beat whole messages" now has a devnet behind it, for slow nodes and
many proofs. "WOOF leads SEACAST for proofs" is contested by three sets of runs. And a new line belongs in the table:
part of gossipsub's slowness comes from how clients ask, not from the protocol. When nodes asked one peer at a time,
whole messages of 1 MiB arrived in time even on slow links.

## 37.6 Under attack

Mallory, the attacker of the book, can try four things against any broadcast. She can send **invalid pieces**. She can
**withhold**: as a producer, leave out pieces; as a relay, announce pieces and never send them, or take pieces and
forward none (a **silent** node). She can make **false announcements**: claim pieces she lacks, or report fewer than she
holds so that honest nodes push to her. And she can try **amplification**: make honest nodes spend many bytes or much
state for few of hers. A fifth case needs no attacker: a legitimate producer whose pieces are all valid but whose whole
object is not.

Table 37.18 lists what each candidate's text writes down against each attack. "Not specified" means the text is
silent.

Table 37.18 - Attacks and what is written down against them (23 December 2026)

| Attack | gossipsub | ethp2p ECBroadcast | Waggle and its bindings | SEACAST |
|---|---|---|---|---|
| Invalid pieces | REJECT, and the score term for invalid messages; nothing is forwarded before validation | a piece that fails its Merkle proof is dropped; the framework names the peer that sent it, and the client decides on a penalty | REJECT "SHOULD penalize the sender", with no score function; a sender may send each index of an object only once | level 1 failure penalises the peer that sent the chunk |
| Valid pieces, invalid whole object | cannot spread: the whole message is checked first | only the application's check of the rebuilt object finds it; "nothing checks that the committed shards form a codeword"; a peer is named only if it alone supplied all the pieces | payload: "The node does not penalize its peers for it"; WOOF: "an aggregator can make the network disseminate an invalid proof", and "The aggregator is not penalized for it" | only the builder can fail level 2, and it fails at every node alike; level 3 gates nothing in diffusion |
| Withholding producer | not applicable: the object travels whole or not at all | any 16 of 32 pieces suffice; relays cannot make missing pieces | plain chunks: one missing chunk stops everyone; the payload falls back to a request by root (#12674); WOOF has no fallback after the tracking window; coding is future work | any K of 2K suffice: "A source that omits chunks, as many as the code can spare, is covered by the code, at a longer tail" (author's measured-results page) |
| Relay that announces and never serves | a broken IWANT promise is penalised | no requests; a sender that stalls is replaced by a standby, if there is one | ask again after 500 ms + 16 µs per byte; stop asking a peer that left `MAX_UNANSWERED_REQUESTS` = 1 request unanswered; in Kiraly's runs (3 December) 20 % such withholders slowed WOOF's 95th percentile from 1,238 to 3,400 ms, and 20 % liars to 3,650 ms | promise of 400 ms, then the peer is parked for 30 s; "with half the network withholding the tail is about 1 s" (author's stress runs) |
| Silent node (takes, forwards nothing) | in the book's first model, with 20 % silent nodes, the mesh still reached every honest node; in the `choice` model 20 % silent nodes raised `t99` from 1.328 to 1.451 s (whole message) and from 1.357 to 1.753 s (EIP-8411 base text) | in the book's first model, 20 % silent nodes raised the RS amplification from 2.9 to 4.6; in the `choice` model they raised the RS arm's `t99` from 2.441 to 3.179 s and its upload from 1.69 to 3.97 MiB per node | not specified beyond the request rules; in the `choice` model silent nodes "never announce, so nobody pushes to them", and `waggle-8411`'s `t99` fell from 1.597 to 1.449 s | about a quarter more time with half the network silent (author's stress runs); in the `choice` model 20 % silent nodes raised `t99` from 1.013 to 1.304 s |
| False or shrinking announcements | limits on IHAVE (`MaxIHaveMessages` 10, `MaxIHaveLength` 5000) and IWANT retransmissions (3) | a report that is older than the last one, or that marks a piece both held and expected, is ignored; a false report has no penalty | `have` may only grow, and `request` may not name chunks the sender announced (REJECT otherwise); EIP-8529 adds a REJECT for a second `AggregateID` with the same slot and aggregator from one sender | an under-reporter draws pushes; the "safer form" of card 16 and the guard answer it, at a cost: "The measured runs recorded demotions of honest peers at 200 ms" |
| Amplification and state | flood publishing; scoring; message-size limits | the origin has no send limit; a relay stops at 16 pieces and sends each at most 4 times, so at most 4 times the object size; at most 32 pending objects and 64 MiB | `MAX_REQUESTS_PER_PEER` limits what a node must serve (in WOOF per aggregate, so up to 64 requests from one peer at once); memory for unknown payloads "MUST be bounded"; go-waggle: "How to limit damage a single peer can do by sending too many garbage attestations?" | one window per node; a lower bound on pending groups (`MAX_PENDING_GROUPS`) |

Three gaps run through the table.

1. **Forwarding before checking moves the cost of an invalid object to the whole network.** Gossipsub stops a bad
   message at the first hop because it checks the whole message first. Every piece-based design forwards pieces that
   are valid against a commitment, so a producer with a valid signature and an invalid object reaches every node. For a
   payload the builder's bid is at stake; for a proof the WOOF draft says plainly that the aggregator is not penalised.
   On gossipsub the same invalid proof stopped at the first hop (Chapter 34, Section 34.6.6).
2. **Withholding is answered only by coding, and coding is measured only by its own author.** Plain chunks (EIP-8411,
   #12671, WOOF) have no answer inside the protocol to a producer that leaves out one chunk. SEACAST's and
   ECBroadcast's codes do, and SEACAST's stress runs show it, but nobody else has run them. For withholding *relays*
   there are two sets of runs with WOOF. Kiraly's coded SW-Pull+2 kept two to three times shorter tails with 20 %
   withholders; the devnet report found a smaller gain with up to 10 % (Section 37.5.7). Withholding producers are
   still unrun.
3. **Scoring exists only for gossipsub.** The new carriers ship without a score function. Prysm developers asked how
   scoring would work under priorities (Chapter 34, Table 34.16), and ProbeLab asked "can I eclipse you if I just try
   to connect with you?" (P2P call of 18 November). No text answers either question.

One more property is not on the list of attacks but matters to home validators: **who can see the source.** "SEACAST
does not hide the source", says its author, and striping "makes spies spread across the network more successful than
against today's gossip" (Chapter 35, Section 35.14). The other texts do not discuss it.

> **Design decision: coded or uncoded pieces**
>
> - **The question.** Should a producer add parity, so that any k of n pieces rebuild the object, or send plain chunks
>   that a receiver needs all of? Open for payloads since EIP-8411 (September 2026) and for proofs since WOOF
>   (23 November 2026).
> - **The options.** (a) Whole messages. (b) Plain chunks with Merkle proofs (EIP-8411, #12671, WOOF). (c) Reed-Solomon
>   at rate one half (PR #12674, SEACAST, ethp2p). (d) RLNC, where relays create new mixtures; ethp2p's authors exclude
>   it "as patent encumbered".
> - **The choice and the reason.** Open. For coding, ethp2p's notes: an object becomes n pieces, "any `k` of which
>   reconstruct it", so a node never waits for a particular one; and Kamil Salakhiev's own report:
>   SEACAST "is the one to tune if erasure coding matters, for example against withholding producers, which none of
>   these runs model". Against coding proofs, Mikhail Kalinin on 27 November: with "this, seen superset rule", a node
>   can discard an aggregate with fewer bits than one it has seen, and "the chunking actually makes this ... check ...
>   Useless". jxs: "You either want segmentation, or you don't want segmentation." PR #12674 leaves the choice to the
>   producer: "Builders choose the scheme per payload", and warns that "Parity often compresses poorly".
> - **If we had chosen differently.** Coding doubles what the source pushes: at home, 0.85 s for #12671's plain pushes
>   against 1.74 s for #12674's coded ones (Table 37.10). In Kiraly's Waggle runs the code cut the mixed network's
>   99th percentile from 775 to 540 ms, for 1.65 against 1.85 MiB per node, and changed little at home (985 to 938 ms).
>   In SEACAST's own ladder, tier 3 (the code) brought the all-home p99 from 0.87 to 0.71 s at 2.0 to 2.5 copies, and
>   "with four of 32 original chunks never sent, everybody still completes" (Section 35.6). Without a code, one
>   withheld chunk stalls every node; WOOF then has no fallback. In Kiraly's proof runs of 3 December, coded
>   SW-Pull+2 and plain KW4 were level with honest peers (1,185 against 1,238 ms, at 13 % more bytes for the coded
>   profile), and the coded profile was more than twice as fast with 20 % withholders or liars, at 7 to 32 % more
>   bytes. Kiraly credits its two spare asks for much of that. With RLNC, relays could repair missing
>   pieces themselves (Chapter 33, Section 33.4.7), but the patent rules it out.
> - **Status.** Open. Proofs: plain chunks in EIP-8529, Devnet; coding is listed there as an open question, and Kiraly
>   has proposed a change under which any 32 of the 64 chunks rebuild the proof (11 December). SW-Pull+2:
>   Proposed by Kiraly. Beacon block: EIP-8554 has a plain scheme that everyone must support and an optional coded one,
>   which "showed no gain at the simulated sizes" and was
>   not run with the EIP's own forwarding. Payload: PR #12674 (open draft) adds a coded scheme. SEACAST and
>   ethp2p: coded.

## 37.7 Object by object

Not every candidate applies to every object, and for most pairs of candidate and object nobody has measured anything.
Table 37.19 goes through the objects. Each cell says whether a written design exists and what evidence exists for it.

Table 37.19 - Which candidate applies to which object, and the evidence for each pair (23 December 2026)

| Object | gossipsub | ethp2p ECBroadcast | Waggle and its bindings | SEACAST |
|---|---|---|---|---|
| Execution payload (about 1 MiB, up to 10 MiB) | whole message in Gloas; chunks in EIP-8411's base text. Evidence: four harnesses and the book's `choice` model (Section 37.5) | its first stated target; the bid must commit to the Merkle root (proposal note). Evidence: own runs; Kiraly's harness and the book's RS model with the code of autumn | the payload binding (#12671, #12674). Evidence: Kiraly's Waggle runs; the book's model of #12671's rules (#12674 not modelled); #12674 against #12671 in ec-sim (Section 37.5.7) | designed for it. Evidence: Kiraly's harness, a Shadow cross-check, a size sweep from 32 KiB to 4 MiB; the book's model on the gossipsub binding, which ranks it first but runs 29 to 44 % slower than the published figures |
| Blob columns and cells | Partial Messages, Specified, default in Lighthouse. Evidence: a Lighthouse node on Hoodi fell from 3 to 2 MiB/s (Chapter 20, Section 20.7.2) | nothing specified for the broadcast | no binding written; Waggle's data message has the shape of a partial message (Section 34.7.1) | column and row object types, checked with KZG proofs; never run against Partial Messages in a published harness |
| Post-quantum beacon block of PQ Orbit (0.59 MB, after missed slots up to 2.33 MB) | the base case for Izar; chunks in EIP-8554. Evidence: Kiraly's simulations; whole messages fail on 50/25 links even in the usual slot, unless nodes ask one peer at a time; chunks carried 1.16 MB from a home proposer (Tables 36.24, 36.25) | none | EIP-8577, chunks with bitmaps. Evidence: 2.32 MB from a home proposer, simulated over gossipsub's connections and later over Waggle | in Kiraly's full slot: usual block in time everywhere |
| Post-quantum single votes of PQ Orbit (256 per slot, one topic) | Scheduled for Izar. Evidence: below the 300 votes per subnet that every class passed in Table 36.4 (our extrapolation) | a vote is larger than its 1,152-byte datagram budget (Section 32.13) | possible with Pollinate, not planned | in time in Kiraly's full slot |
| Post-quantum single votes of all validators (tens of thousands per slot) | subnets on the `pq` branch. Evidence: a simulation found that gossipsub cannot carry one post-quantum subnet to home nodes (Chapter 36); tuned gossipsub carries 400 to 600 votes per subnet (agent study) | none | the vote binding, written for BLS; with 2,264-byte signatures its layout saves 5.5 % of the bytes for a bundle of 50 (our arithmetic, Table 34.8). Pollinate (spec of 2 December). Evidence: Pollinate on 100 and 200 nodes (Chapter 36, Section 36.8.10); none for the vote binding | not designed for votes: "a different regime of networking techniques"; yet in Kiraly's full slot SEACAST carried the votes in time, with few home nodes in vote subnets |
| Post-quantum aggregate proofs (200 to 300 kB, 16 to 64 per slot) | the text of the `pq` branch. Evidence: pq-devnet-2, too slow for small nodes with 16 committees; `leansim` (6.3 to 6.8 times one copy); the book's model (2.85 to 4.81 copies) | "~300 KB" proofs are a stated target; not run on proofs | WOOF (EIP-8529), push window 0; announce and pull. Evidence: pq-devnet-4, the best of three on small nodes; `leansim`; Kiraly's runs with withholders and liars; the book's model of the November draft | in `leansim` until removed, untuned; SW-Pull+2 in Kiraly's `leansim` runs (3 December), level with KW4 when honest and faster under attack; first for 1 to 16 proofs in the book's model, on the gossipsub binding; "seacast over gossip for envelopes + aggregates is implemented in silver and prysm" (vlad, chat of 27 November); a devnet image with no results |
| Post-quantum block's proof (PQ-Gasper, PQ-DC) | the whole block; EIP-8554 could cut it | none | the WOOF draft says "The same scheme applies to other leanVM proofs that are broadcast with a signature of their producer", as an open question | draft object type on the `pq-block-type` branch (30 November): slices of `UNIT` bytes under a header, uncoded |
| Transactions | the execution layer uses its own protocol (Chapter 10) | none for transactions | none | Kiraly's post on EIP-8288 applies the same tools to aggregated transaction signatures (Chapter 39) |

Read the table by rows, because the right answer differs by object.

**The block of PQ Orbit.** This is the object that decides about Izar. The votes are few, the proofs do not exist, and
the block repeats all signatures. In a usual slot the cheapest step is enough in simulation: gossipsub that asks one
peer at a time. After missed slots, whole messages fail from every proposer, and chunks are needed. Section 36.11 has
the numbers and the decision box.

**Payloads.** Every candidate applies, and the evidence ranks pieces above whole messages on home links strongly
(Table 37.16), most clearly when every node is at home. Among piece-based rules, only one comparison ran on a common
carrier, and it was run by the author of the winner. The book's model is a second, simpler comparison; it keeps
SEACAST's rules ahead of #12671's by a similar factor, with longer times than either published run. Whether payload
propagation is the next bottleneck at all is disputed: Potuz on 18 November, "the payload is not an issue as of now
... if the payload becomes an issue, then we can talk about 8411. But it seems that aggregates are the problem that we
need to solve." Kevaundray wrote on 1 December that "for execution payload perhaps 8411 will be needed". Hegotá will
not have it, and with Glamsterdam the gas limit rises to 200 million. The full-slot runs show the risk on slow links:
a payload of 1.68 MB from a home builder reached no node in time on gossipsub (Table 36.24).

**Columns.** The deployed answer, gossipsub's Partial Messages, already does what the new designs would do for cells:
route verifiable pieces and stop sending what a peer has. A column is already erasure-coded by the blob producer, so a
second code adds nothing (Chapter 33, Section 33.10). No candidate has shown a gain over Partial Messages for columns.

**Single votes.** For Izar the question is settled: 256 votes on one gossipsub topic. It remains open for the votes of
all validators. Chunking or coding a vote makes no sense: a vote of 2,408 bytes leaves a 20 Mbit/s uplink in about
0.96 ms, so there is nothing to pipeline (Section 33.9). The problem of votes is their number and the floor of one
copy per node (Section 36.2.4), which no carrier removes. Mikhail Kalinin raised the question in the chat of 2
December: "Announce and pull fits DC well where we really can trade latency for low bandwidth consumption. I am
curious how it would work for attestations, i.e. for much larger number of much smaller messages comparing to
aggregates". The first answers are in Section 37.5.7: Pollinate on Waggle at 100 and 200 nodes, the agents' paced pull
at 2,048 nodes, and SEACAST in Kiraly's full slot. On one topic of votes, pulling delivered about one copy per vote
where gossipsub needed four or more; under a whole slot's load, the strawman's runs failed for every class. Their
votes had about the size of today's (2,404 to 2,548 bytes), but none of these runs is a devnet.

**Proofs.** WOOF was chosen for the devnets on 2 December, on the evidence of one harness. Since then the devnets have
confirmed it against gossipsub on small nodes. Against SEACAST nothing is settled: the book's model reverses
`leansim`'s order, for reasons not yet found (Section 37.5.4), and Kiraly's runs find them level with honest peers and
WOOF slower under attack. No scheduled fork needs the answer.

> **Design decision: one transport for everything, or one per object type**
>
> - **The question.** Should every object use one carrier, with rules written per object, or should each object get
>   the protocol that suits it, on whatever carrier? Raised on the P2P calls of 18 November and 2 December and on the
>   PQ-CL breakout of 27 November 2026.
> - **The options.** (a) gossipsub for everything. (b) Waggle as one carrier, with one protocol per object: WOOF for
>   proofs, the EIP-8411 binding for payloads, the EIP-8334 binding for votes. (c) ethp2p's stack for large objects,
>   gossipsub for the rest. (d) A mix during the migration: "Just the aggregation proofs are going to go into an
>   alternative P2P stack, and everything else stays on gossip-sub" (Barnabas, 27 November).
> - **The choice and the reason.** For Izar, (a): it has no proofs, and a fast path should not wait for a new stack
>   (ACDC #194). For the devnets with proofs, (d), moving towards (b). Felix Lange described (b): "for each of
>   the domains that we're doing broadcasting on ... We have to make these technique choices, and then this combination
>   of techniques will also have some kind of, application protocol name" (2 December). Potuz argued for (a) as long as
>   it works: "whatever monster gossipsub is, it is what we have right now, if we can ship with gossipsub PQ we should"
>   (1 December). Against a second stack, jxs: a new version needs "a new transport multiplexer stack, which currently
>   doesn't exist" (18 November).
> - **If we had chosen differently.** With (a) and aggregate proofs, the proofs alone would cost a home relay about 86
>   MB per slot at four proofs per committee, about 34 s of a 20 Mbit/s uplink (Table 37.11). With (b) for votes too,
>   the vote binding's default pushes each new vote to 8 random peers, the same fan-out as a mesh of 8, so a home node
>   uploads no less than today (Section 36.8.7). With (c), every client builds a second stack whose only
>   implementation is in Go. (d) costs two carriers for a long time, two attack surfaces, and two sets of rules to
>   keep consistent; in exchange each step can be measured alone.
> - **Status.** (a): Mainnet, and Scheduled for Izar with optional improvements. (d): Devnet (pq-devnet-3 and 4, and
>   the plan for pq-devnet-5), with the proofs on WOOF and everything else on gossipsub. (b) for payloads and votes:
>   Proposed; EIP-8411 and EIP-8334 were declined for Hegotá on 10 December 2026. (c): Proposed.

> **Design decision: keep gossipsub for small messages, or replace it everywhere**
>
> - **The question.** If large objects move off gossipsub, do votes, blocks and other small messages stay on it?
>   Implicit in every proposal since 2025; explicit in the scope of the devnets since 27 November 2026.
> - **The options.** (a) Keep gossipsub for small messages and use a new carrier for large objects. (b) Move everything
>   to Waggle, votes included (the EIP-8334 binding). (c) Move everything to ethp2p ("p2p unification" on the
>   strawmap). (d) Keep everything on gossipsub.
> - **The choice and the reason.** (a) in practice. Felix Lange on 18 November: "we will still be using Gossip Sub for,
>   you know, a while". jxs in the same call's chat: past changes to gossipsub in the consensus layer, such as IDONTWANT
>   and Partial Messages, were done "by being retrocompatible". Sukun Tarachandani, on the other side, moved EIP-8334 to
>   Waggle and has called Waggle "gossip sub v2" (Chapter 34, Table 34.16). Mikel Cortes of ProbeLab warned about the
>   designs that remove almost all duplicates: this is "gonna backfire if you go away from the happy path" (18
>   November).
> - **If we had chosen differently.** With (b), the vote binding with post-quantum signatures saves little per byte
>   over separate votes. With 2,264-byte signatures a bundle of 50 votes is 113,744 bytes against 120,400 for 50 single
>   votes, a saving of 5.5 % (Table 34.8). Its gain is fewer messages, not fewer bytes. With (c), small messages would
>   depend on ethp2p tools that are not implemented. With (d), the proofs keep costing 6.3 to 6.8 times one copy.
>   Chapter 20 (Section 20.10) gave the reason why one rule set cannot
>   fit all: "One mesh rule cannot serve a 144-byte sync message, a 2.5 kB post-quantum vote, a 300 KiB proof and a 2 MB
>   payload".
> - **Status.** (d) for Izar as the base case, Scheduled; (a) on the PQ-Gasper devnets. EIP-8334's Waggle variant:
>   Proposed, declined for Hegotá. Pollinate: Proposed for PQ-DC votes. "p2p unification": on the strawmap for
>   the middle of 2029.

## 37.8 Who says what

The positions in Table 37.20 are quoted with name, place and date. Call quotations come from automatic transcripts and
chats published by forkcast; their words are approximate. Lines that come from a machine-made summary are marked as such
and are never presented as a person's words.

Table 37.20 - Recorded positions on the broadcast layer, 12 November to 22 December 2026

| Who | Position, in their words | Where and when |
|---|---|---|
| Csaba Kiraly (SEACAST author, EIP-8411 co-author) | "I agree with Waggle as the transport, not with the dissemination logic this PR puts on it"; "on the selection of techniques that we want, there's convergence"; "we should really map out ... [fault] tolerance, withholding, similar attacks ... before deciding, because, we are just making calls too early" | EIPs PR #12671, 19 November; P2P #12, 2 December |
| Kamil Salakhiev (EIP-8411 champion, WOOF, `leansim`) | on proofs: gossipsub "Is a really bad fit here ... it's even slower than just naive announce and pull, at least in my simulations"; "decisions should not only come from numbers ... we also should, like, consider implementation complexity"; on Orbit's block: "IMO gossipsub should be fine unless we start care too much about too slow nodes" | PQ-CL #3, 20 November; PQ-CL #5, 27 November; ACDC #194 chat, 22 December |
| Daniel Knopik (author of #12671, Lighthouse prototype) | "Yes, waggle builds upon libp2p and does not care about the underlying transport" | EIPs PR #12671, 27 November |
| jxs (Waggle co-author, gossipsub maintainer) | "if we are segmenting/chunking, it doesn't make sense to use Gossipsub, Gossipsub was created for full messages"; on the debate: "we're leaking a lot of unneeded details" | PQ-CL #5 chat, 27 November; P2P #12, 2 December |
| Sukun Tarachandani (go-waggle, EIP-8334, Pollinate) | "22MB in 4s is pretty much full bw utilisation of that node which will interfere with other messages"; "I think pq-orbit will be fine without it [Pollinate] and that's the point of the system, minimal possible changes" | P2P #12 chat, 2 December; P2P #13 chat, 16 December |
| Francesco D'Amato (PQ Orbit co-author) | not changing the P2P layer is "most consistent with this being a fast path"; "I 100% think we should adopt chunking, but don't think there's much value in trying to make it work now just to have a bit of a larger set" | ACDC #194 and its chat, 22 December |
| Felix Lange (Geth; network-specs) | "Waggle is not a full broadcasting protocol, it is more like a piece of infrastructure"; "seacast is literally just a collection of techniques"; "let's just go with this ... WOOF thing, and then we can totally optimize it a bit later" | P2P #12, 2 December |
| Potuz (Prysm) | "the aggregation broadcast algorithm is something that is a black box for us"; "whatever monster gossipsub is, it is what we have right now, if we can ship with gossipsub PQ we should"; "it'd be nice if we could agree that we do not want to have P2P changes for broadcasting of the CL block" | PQ-CL #2, 18 November; PQ-CL #6, 1 December; ACDC #194, 22 December |
| Mark (ethDreamer) and Justin Traglia | a gossipsub baseline on the next devnet first, so "we can tell if, like, the juice is worth the squeeze" (Mark); "only change ... drastic changes to networking, if they're necessary. Yeah, let's do pq-devnet-2 as soon as possible" (Justin) | PQ-CL #6, 1 December |
| Mikhail Kalinin | "Announce and pull fits DC well where we really can trade latency for low bandwidth consumption"; for Izar, "we have the P2P stack as we have it today, and it's not gonna change. That's the worst case" | P2P #12 chat, 2 December; ACDC #194, 22 December |
| Daniel Knopik, on PQ Orbit | "larger validator set is more important to me than the two weeks we save by restricting us to gossipsub" | P2P #13 chat, 16 December |
| Anton Nashatyrev | "my current numbers are not that bad for gossip sub"; of his own quick SEACAST port, results "worse than Gossip (D=4). I don't thinkl these are reliable results" | PQ-CL #5, 27 November; PQ-CL #3 chat, 20 November |
| vlad / vladimir-ea (Gattaca) | announce and pull "definitely reduces bandwidth use dramatically compared to gossip", but its latency "gets worse the more hops you have"; "could we have a single spec for the different techniques? and then decide which to use when?"; challenged `leansim`'s setup in PR #3 | PQ-CL #6, 1 December; P2P #12 chat; kamilsa/leansim PR #3, 1 December |
| Aarsh Shah (Prysm) | "I really think Waggle should get it's own EIP..." | EIPs PR #12671, 19 November |
| Mikel Cortes (ProbeLab) | reducing duplicates to almost zero is "gonna backfire if you go away from the happy path" | P2P #11, 18 November |
| Barnabas (ethPandaOps) | "Can the networking team please make a decision here and just tell us whether or not we need to migrate to waggle?" | PQ-CL #3 chat, 20 November |
| Francesco Risitano | "I don't think we should rush to decide on the protocol as it will likely evolve over time. Having a robust foundation to compare solutions is the real value add imo." | PQ-CL #6 chat, 1 December |
| FLCL (Nethermind) | "imho we need benchmarks and don't depend on the details of the specific stack" | P2P #12 chat, 2 December |

**Machine-made records.** Two kinds of text in the sources are written by software and are quoted here only as such.
forkcast's machine summary of P2P #12 records the outcome as "No gossip-sub for PQ proof propagation; new protocols to
be built on top of Waggle (reconfirming the Mumbai agreement)"; the transcript itself records a call for objections
with none raised. And the repository ethereum/dc-networking contains agent-written research files (marked with the
provenance "agent"), which say of coding proofs into sampled cells "It is a use of SEACAST, not a rival" and of the
block's proof "SEACAST is the candidate there". These are an agent's conclusions, not any researcher's position.

Potuz set out his own view in writing, in his post on the post-quantum fork: "We need POCs on the CL right now to see
whether gossipsub is even viable, or whether we will be forced to move to Waggle or whatever its replacement is", and
"if gossipsub can handle the bandwidth, do not propose a different P2P scheme right now", because "P2P protocols have
taken forever to ship in clients, and they are notoriously hard to test across multiple implementations".

**What the authors say against their own designs.** These lines are the most useful in the whole record, because
nobody has a reason to make them up.

- SEACAST: "**Most of SEACAST's mechanisms are not new on their own**"; "The simulator charges no time for coding";
  "The measured runs recorded demotions of honest peers at 200 ms"; the Waggle binding in seacast-go is
  "experimental", and "This is research code".
- WOOF: "The dissemination parameters are those proposed for execution payloads over Waggle, and were not tuned for
  proofs"; "an aggregator can make the network disseminate an invalid proof".
- `leansim`: "SEACAST was run with its reference constants; nothing was tuned for 200 kB proofs on this network", and
  "we recorded neither queues nor per-host bytes, and the 1 Gbit/s hosts likely send more". Kamil on the call: "here
  it's only, like, happy-day scenario".
- EIP-8411: the chunk count of 64 "is not derived from measurement". Kiraly's comparisons of #12674 with #12671 are
  simulations by its own author.
- ethp2p: "nothing checks that the committed shards form a codeword"; "This note does not specify the parity
  construction, so an independent implementation cannot yet reproduce a root from it".
- Kiraly's Waggle runs: "preliminary"; "If I've misread any of this PR's rules in our implementation, tell me and I'll
  rerun." His full slot: "We did not test a mix of upgraded and unmodified clients".
- The devnet report: "The devnets did not cover the worst case".

> **Design decision: where the rules live**
>
> - **The question.** Which document is the specification of a broadcast rule: a libp2p specification, an EIP, the
>   consensus specifications, or the new networking specification repository? Discussed on the P2P call of 18 November
>   and ACDT #105 (30 November 2026).
> - **The options.** (a) libp2p/specs, where the gossipsub extensions live and Waggle started (#732). (b) EIPs, where
>   EIP-8411, #12671, #12674, EIP-8334, EIP-8529, EIP-8554 and EIP-8577 live. (c) The
>   consensus specifications' p2p-interface
>   files, where partial columns, the `pq` branch and Izar live. (d) ethereum/network-specs, edited by Felix Lange,
>   with a directory for broadcast protocols.
> - **The choice and the reason.** Moving to (d). Waggle was merged into network-specs as `broadcast/waggle.md` on 11
>   December 2026 (pull request #334), and since 22 December WOOF is also proposed there, as `consensus/woof.md` (pull
>   request #343, open). The rules for payloads, blocks and bundled votes stay in (b). Felix on ACDT #105: semantic
>   changes to the networking specification "should go through some kind of proposal process by opening an issue and
>   discussing it there". Csaba Kiraly in its chat: "Versioning between networking spec and consensus spec should
>   still be coupled. There are API reqs between the two." Mikhail Kalinin: "some of the CL networking is application
>   specific, it's gonna be difficult to maintain it outside of the CL". Aarsh Shah asked for a separate Waggle EIP;
>   Kamil had said earlier that "this thing should not live in libp2p at all" (Chapter 34, Table 34.16).
> - **If we had chosen differently.** The split costs readers: WOOF now has two texts, EIP-8529 and `consensus/woof.md`,
>   and they already differ in a few validation rules (Chapter 34, Section 34.6.4). In November a client team needed
>   four places with four review processes. With everything in (c), each rule change waits for a
>   consensus-specification release. With everything in (a),
>   Ethereum-specific rules sit in a general library's specification, which a Nimbus developer called "very
>   'application-specific'" for Partial Messages (Chapter 20, Section 20.7.2).
> - **Status.** Waggle: Specified in network-specs with the front matter `status: experimental`; the older draft in
>   libp2p/specs is still open. WOOF: open pull requests in both repositories. EIP-8554 and EIP-8577: open pull requests
>   in the EIPs repository. Izar's gossip topics: in the consensus specifications (`specs/izar/p2p-interface.md`).

## 37.9 What nobody knows yet

Section 37.5 showed how thin the evidence is. Table 37.21 lists the missing measurements and specifications, why each
matters, who asked for it, and the experiment that would settle it.

Table 37.21 - Missing evidence and the experiment that would settle it (23 December 2026; the first four rows matter
for Izar)

| Missing | Why it matters | Asked for by | The experiment that would settle it |
|---|---|---|---|
| The block of PQ Orbit after missed slots, on real clients | with whole messages on gossipsub no simulated block of 1.16 MB or more reached 99 % of the nodes within 3 s | Potuz asked for a maximum size (ACDC #194); this chapter | orb-devnet-1 with proposers stopped on purpose for one to three slots, and the arrival times of the next block per link class |
| A mix of upgraded and old clients | every improvement for Izar is optional, so it will run in a mix; Kiraly: "We did not test a mix of upgraded and unmodified clients" | Kiraly's post of 22 December | the PQ Orbit slot with 10, 50 and 90 % of nodes asking one peer at a time |
| The gossip settings of each client under PQ Orbit | the simulated gossipsub has Prysm's settings; other clients ask and queue differently | this chapter | the same slot with the parameters of each client, or orb-devnet-1 with per-client telemetry |
| What the optional improvements save | "what a P2P improvement could actually buy you" | Mark (ethDreamer), ACDC #194 | one devnet run twice, with and without the improvement |
| Runs with withholding producers, slow peers, churn | plain chunks and pure pull are tuned on the happy path. Withholding and lying *relays* have been run for WOOF (Section 37.5.7) and for the block chunks of EIP-8577 (Section 36.11.5), and silent nodes in the book's model | Csaba Kiraly and Felix Lange (P2P #12); Mikel Cortes (P2P #11); `leansim`'s own report | one harness, all candidates, a sweep of the share of withholding and silent nodes from 0 to 50 %, reporting the tail and bytes; a run by someone who wrote none of them |
| SEACAST tuned for 200 kB proofs | it ran with constants sized for 1 MiB and was removed without a sweep; the book's model ran the same reference constants on another binding and ranked it first, so the two runs disagree | `leansim`'s report; vladimir-ea's PR #3 | a sweep of SEACAST's window, ask window, promise and push degree in `leansim`, ideally by someone other than either author |
| All 64 proofs on a devnet, and SEACAST beside WOOF | pq-devnet-2 to 4 broadcast 19 to 34 proofs per slot, mostly between fast machines, and none ran SEACAST | the devnet report ("did not cover the worst case"); Barnabas for runs on the same nodes | the same devnet with all aggregators sending, more slow nodes, and a SEACAST run |
| Cross-checked harnesses | harnesses disagree by up to 30 % and in their ordering; the book's model is one cross-check, by the book's authors, and it disagrees with `leansim` on SEACAST against WOOF (Section 37.5.4) | Csaba Kiraly, Kevaundray Wedderburn (PQ-CL #3, #5, #6) | one scenario run in `leansim`, Kiraly's harness, Nashatyrev's simulator and Sukun's gossipsub runs |
| A rerun of Kiraly's full slot by somebody else | the strongest results for SEACAST, Gossipsub-Plus and Gossipsub-PushPull come from one author; the code is now public | this chapter | the public tag `pq-slot-code` or Wavetank 0.4.0, run by a client team, with loss and other peer counts |
| The votes of all validators (tens of thousands per slot) with announce and pull, at mainnet scale | Pollinate ran on 100 and 200 nodes, the paced pull on 2,048 nodes (agents of the PQ-DC strawman); no run has home nodes that relay a full subnet beside the other traffic of a slot | raised by Mikhail Kalinin ("I am curious how it would work for attestations", P2P #12 chat) | the vote study of Chapter 36 with Pollinate and announce and pull as further arms, with loss |
| Bytes per link class | the floor can only be beaten if home nodes upload less than they receive; the book's model reports the 99th percentile of home uploads, not home against data-centre totals | the book's arithmetic (Section 37.4.2) | any of the above runs, reporting bytes for home and data-centre hosts apart |
| ECBroadcast tuned and run by its authors against SEACAST | the one comparison has no reply | nobody | ethp2p's team running Kiraly's scenario with their own settings |
| The cost of coding in time | SEACAST's simulator "charges no time for coding", and neither does the book's model | Csaba Kiraly (living post) | codec benchmarks in the client languages, charged in the simulators |
| Formal models of WOOF, #12671 or Partial Messages | only SEACAST Lite version 0.5 has one | nobody | a model of the request and timeout rules, checked for delivery under loss |
| Transport and control costs | free control messages flatter the arms that send many; the book's model charges none | the README of the book's experiment | the book's model with control bytes and per-message costs, or a harness on real QUIC |
| The 64-proof case outside `leansim` | the case where announce and pull led; the book's model stops at 16 proofs | this chapter | the `proof` part of the book's model with 64 objects, or a second harness |
| SEACAST's Waggle binding and #12674's coded descriptor outside their authors' harnesses | the book's model has neither | this chapter | both as further arms in the book's model or in `leansim` |
| Results from kamilsa/ec-sim | the only harness with RLNC, partial messages and Waggle side by side; no results published | nobody | publication of its nine modes |

Francesco Risitano put the common thread in one line on 1 December: "I think we should place more focus on robust
methodology, simulation audit/validation and instrumentation standardisation."

> **Design decision: a gossipsub baseline on a devnet first, or build on Waggle at once**
>
> - **The question.** Should the devnets with aggregate proofs first measure the existing gossipsub path, and change the
>   network only if the numbers demand it, or should they start with WOOF on Waggle? Argued on the PQ-CL breakouts of
>   24 November to 1 December and on P2P #12 (2 December 2026).
> - **The options.** (a) Baseline first: run pq-devnet-2 on gossipsub, then add a new protocol and compare. (b) Waggle
>   now: start the next devnet with WOOF, because the simulations already show gossipsub's cost. (c) Both: run the
>   baseline and WOOF on the same nodes, one after the other.
> - **The choice and the reason.** (c), after an argument. For (a): Mark, "the very first thing that we need to do on
>   the next devnet is actually just get a baseline measurement with gossipsub"; Justin Traglia, "only change ...
>   drastic changes to networking, if they're necessary"; Potuz, "it would be good to have the actual numbers" (all 1
>   December). For (b): Kamil, "Honestly, I think everyone have a conclusion that gossip-sub is not good enough" (27
>   November), and "We have to ... have decision by Friday" (2 December). Csaba Kiraly on the first claim: "I don't
>   have the numbers to say that at the moment. I would expect it not to be good enough" (27 November). Three devnets
>   on the same machines settled it in one week, and the two Waggle ones "share the same codebase, it's just a
>   different parameter set" (Kamil, 4 December).
> - **If we had chosen differently.** With (a) alone, the group would know that gossipsub is slow for small nodes at 16
>   committees, but not whether WOOF is better. With (b) alone, two results would be missing: gossipsub is the
>   fastest transport between supernodes and as good as the others with one committee, and the push window, which
>   looked good in simulation, fails on real clients. The price of (c) was small, because one operator can relaunch the
>   same machines within two days.
> - **Status.** Done for proofs: pq-devnet-2, 3 and 4 (8 to 12 December 2026; Table 36.16). For PQ Orbit, orb-devnet-0
>   has run since 17 December and finalizes, but on servers and without published delivery times (Section 36.11.5).
>   The baseline with slow links is planned: orb-devnet-1 carries "orbit consensus on gossipsub" and has no launch
>   date yet.

## 37.10 How to decide

For Izar the decision is made, and Section 37.10.3 begins with it. For every later fork it is open. A decision of this
kind has three parts: the criteria and their weights, what the evidence says on each criterion, and
the choice that follows from the weights. People who disagree about the choice often agree about the evidence and
weigh it differently. This section keeps the three apart.

### 37.10.1 The criteria

Table 37.22 lists the criteria that the calls and the documents use. For each one it gives the measure that would
settle it, the candidate that today's evidence favours, and how strong that evidence is.

Table 37.22 - Criteria, the evidence on each, and its strength (23 December 2026)

| Criterion | The measure that would settle it | What today's evidence favours | How strong the evidence is |
|---|---|---|---|
| Time for a block of 0.6 to 2.3 MB before 3 s (PQ Orbit) | share of each link class that holds the block at 3 s, usual slot and after missed slots | usual block: any design that asks one peer at a time; after missed slots: chunks, and with a home proposer chunks with bitmaps (Tables 36.24, 36.25) | one author, simulation only; misbehaving nodes only in the runs with bitmaps; no mixed clients |
| Time for a 1 MiB payload from a home source | 99th percentile in one harness, home and mixed networks, mainnet peer counts | SEACAST's rules, then #12671 with #12674's code and ECBroadcast; whole-message gossipsub last (Tables 37.12, 37.13) | pieces against whole messages: four harnesses agree, and the book's model when every node is at home. Order among piece-based rules: Kiraly's harness, and the book's model, whose SEACAST is 29 to 44 % slower than published and whose RS arm is not ECBroadcast as Kiraly ran it; a second independent harness is still missing |
| Time for 200 kB proofs | time until a host holds one proof of every committee | for slow nodes with many proofs, WOOF as announce and pull (Tables 36.16 and 37.17); between fast nodes, gossipsub | WOOF against gossipsub: moderate, simulations and one set of devnets agree for slow nodes. WOOF against SEACAST: contested, `leansim` puts WOOF ahead, the book's model SEACAST, and Kiraly's runs in Kamil's harness find them level |
| Bytes a home node uploads | bytes per link class, all slot traffic together | announce and pull (1.02 copies of a proof), then WOOF (about 1.8), SEACAST, and whole-message gossipsub (6.3 to 6.8) | strong for the two ends; no run splits bytes by link class. The book's model gives whole-message gossipsub 2.85 to 4.81 copies, far fewer than `leansim`, and WOOF and #12671 the fewest |
| Behaviour with withholding, silent and slow peers | a sweep of the share of bad nodes, tail latency and bytes | coded designs (SEACAST, #12674's Reed-Solomon scheme, ECBroadcast): on paper, and in two sets of runs with withholding relays (Section 37.5.7) | thin: the two sets differ in the size of the gain (two to three times, and about 0.6 to 1 s of 5); in the book's model silent nodes slowed the last nodes of the two ethp2p models most; no harness ran withholding producers (Table 37.21) |
| Cost of an invalid object | who can make the network carry it, and how far | gossipsub (one hop); SEACAST's level 2 confines failure to the builder; WOOF lets an aggregator spread an invalid proof (Table 37.6) | written rules only |
| Work for client teams | lines of new code, new codecs, new stacks | extended gossipsub; then Waggle, one libp2p protocol already in several libraries; then SEACAST; then ethp2p's second stack (Table 37.9) | moderate: read from the specifications and existing code, not counted in lines |
| A specification a second team can build from | size, open review points, formal model, second implementation | Waggle: short, merged, several implementations that ran together on devnets. SEACAST long, with a formal model of Lite; ECBroadcast without a second implementation (Table 37.8) | strong as a description; weak as a forecast |
| Room to change later | what is fixed in consensus objects, what is a recommendation | rules as a recommendation on a carrier (#12674) or a versioned protocol (WOOF); the commitment in the bid is the hard part | argument, not measurement |
| Freedom to use | patents and licences | all but RLNC, which ethp2p's documents describe as patent-encumbered | as stated by the authors |

Three things stand out. First, two gaps are well supported: pieces against whole messages for objects of 1 MiB, and
pulled pieces against gossipsub for many proofs on slow nodes. Second, every finer order rests on a harness written by
the author of the design that won in it. The book's model is a third party's run of all of them, but it is one simple
model without transport or CPU: it agrees with Kiraly on the order of the payload rules, not on their times, and
disagrees with `leansim` on proofs. Third, robustness, which most authors name as the reason for their designs, has the
thinnest evidence of all.

### 37.10.2 If you weigh this most, you choose that

The same evidence leads to different choices under different weights. Each scenario below names a weight, the choice
it leads to, and the evidence that would overturn the choice.

1. **Latency of the payload on home links above all.** Choose SEACAST's rules, as a binding on Waggle. The evidence:
   Kiraly's two sets of runs (Tables 37.12 and 37.13). Before you defend this on a call, have one result reproduced
   by someone else: that is the first question you will be asked. A reproduction in which #12671 with #12674's code
   comes within the run-to-run spread would overturn it. The book's model is a first, partial cross-check, not a
   reproduction: it keeps SEACAST ahead of #12671 (1.96 times against 1.77 published), with longer times, so it
   supports the order and not the times. It does not model #12674's code, so it cannot test the case that would
   overturn the choice.
2. **Upload bytes of home nodes above all.** Choose announce and pull for proofs, or WOOF with a push window of 0 ms,
   which is EIP-8529. The evidence: `leansim` (1.02 copies against 1.8), and in Kiraly's runs KW4 sent the fewest
   bytes of the WOOF variants (3.86 MB per host). It would be overturned by runs with loss and slow servers in which
   the round trips per hop push proofs past the aggregation deadline; vlad's warning ("it gets worse the more hops you
   have") names the risk, and Kiraly's runs with withholders show how a pull without a code slows down.
3. **Shipping soon with the least client work.** Keep gossipsub for everything, and avoid objects that it cannot carry.
   This is the choice for Izar: PQ Orbit has no proofs and few votes. The price is paid in consensus, not in networking:
   fewer validators vote (Section 31.6.6). A devnet in which slow nodes miss the usual block would add the next cheapest
   step, asking one peer at a time.
4. **Robustness under attack above all.** Choose a coded design, and refuse to decide before the adversarial runs of
   Table 37.21. Today this weight gives no ranking among the coded designs, only an argument against plain pieces
   without a fallback. Adversarial runs in which plain pieces with pull recover as fast as coded pieces would overturn
   it; the devnet report's simulation, with a gain of about a second at most, is a step in that direction.
5. **One stack for the long term above all.** ethp2p is the only candidate whose authors plan to carry every object on
   one stack ("p2p unification" on the strawmap). On today's evidence it is not a candidate for the next two years:
   one implementation, no runs with proofs or votes, a second stack in every client. A second implementation, and
   ECBroadcast tuned by its authors in Kiraly's scenario, would reopen the question.
6. **A small specification that every team reads the same way above all.** Choose a short rule set on a short
   carrier: Waggle (181 lines) with one binding (WOOF's draft had 339 lines) rather than
   SEACAST (`seacast.md` has 4,389 lines at v0.13.0, the frozen SEACAST Lite 2,013).
   SEACAST's answer is its formal model and its executable specification, which make a long text checkable. The
   "more minimized spec" of SEACAST that Felix Lange said Kiraly was working on (2 December) would weaken this
   argument.

### 37.10.3 Our reading

The next paragraphs are **our reading** of the evidence. They are the book's view, not a consensus of the calls. They
rest on four assumptions: home nodes on 20 to 50 Mbit/s uplinks must keep up; the fork that brings post-quantum
signatures should not wait for a new network stack; a result counts for more once a second group reproduces it; and
the evidence is as described above on 23 December 2026, together with the book's own model.

**For Izar:**

- **Votes.** Gossipsub, one topic, no change. 256 votes per slot are below every limit that a study has found.
- **The block.** Gossipsub is right as the base case, but it needs three things that cost no fork. First, every client
  should ask one announcer at a time for a large message and spread its announcements. This is the smallest change that
  repaired the usual slot in simulation, and it changes no message. Second, orb-devnet-1 should stop proposers on
  purpose and measure the block after one, two and three missed slots. Third, the limit on signatures per block should
  follow from that measurement and not the other way round. If the limit must stay at 1,024, EIP-8554's chunks are the
  smallest change that helps, and since they need a field in the block, the decision cannot wait for the fork.
- **The payload.** The simulated slots say that a large payload on a slow link is a risk of its own, with or without
  post-quantum signatures. It begins with Glamsterdam's gas limit, before Izar.

**For a later fork with aggregation:**

- **Proofs.** WOOF on Waggle is the best-tested candidate: a written protocol, implementations in the clients, and
  devnet results that beat gossipsub on slow nodes. Coding can wait, because the measured gain differs by author. Before
  the rules are fixed for mainnet, somebody should run SEACAST tuned for proofs on the same devnet, and run peers that
  withhold.
- **Payload.** If it is moved to pieces, the hard choice is the commitment in the bid, and a descriptor in the style of
  #12674
  keeps the most options open: it lets the scheme vary per payload and keeps the rules a recommendation that clients
  can improve one release at a time. The order of the rules (SEACAST's or #12671's) should wait for a reproduction.
  The book's model is a first cross-check, by us, in a model without transport costs whose SEACAST runs 29 to 44 %
  slower than published, and it agrees on the order; a reproduction with transport costs, by a group with no stake in
  either design, is still needed.
- **Votes of all validators.** Not on gossipsub as it is: at mainnet's size its subnets overload home nodes
  (Chapter 36). Announce and request delivers about one copy per vote on one topic, but no design has yet passed a full
  slot on 50/15 links. The limit is the floor of one copy per node, which no carrier removes, so fewer votes per node
  help more than any protocol.
- **Columns.** Partial Messages. Nothing has been shown to beat it for cells, and a second code adds nothing to columns
  that the blob producer has already coded.
- **ethp2p.** Not a candidate for the next two forks on today's evidence. Its ideas (coding, reservations, bitmaps of
  held pieces) remain available as rules on another carrier.

What would change our reading: an orb-devnet in which slow nodes miss the usual block even with better requests (then
chunks for Izar); one in which plain gossipsub is good enough (then no change at all); adversarial runs in which plain
pieces fail (then coding for proofs); a rerun by others that confirms SEACAST's lead (then SEACAST's rules for payloads
and perhaps proofs).

Figure 37.6 - How to decide, object by object (our reading, 23 December 2026)

```mermaid
flowchart TD
    Q["<b>Which fork?</b>"]
    Q -->|Izar| I1["votes: gossipsub,<br/>one topic"]:::shown
    I1 --> I2["block: gossipsub, ask<br/>one peer at a time"]:::shown
    I2 --> I3{"orb-devnet-1:<br/>block after missed<br/>slots in time?"}:::path
    I3 -->|yes| I4["no further<br/>change"]
    I3 -->|no| I5["fewer signatures per<br/>block, or chunks<br/>(EIP-8554)"]
    Q -->|"with aggregation"| P1["proofs: WOOF<br/>(EIP-8529)<br/>on Waggle"]:::shown
    P1 --> P2{"withholders:<br/>plain pieces<br/>fast enough?"}:::path
    P2 -->|yes| P3["keep plain<br/>pieces"]
    P2 -->|no| P4["add coding"]
    Q -->|any| X1{"payload late<br/>on slow links?"}:::path
    X1 -->|no| X2["whole message,<br/>as in Gloas"]
    X1 -->|yes| X3["pieces, with a<br/>descriptor<br/>in the bid"]
    classDef shown stroke-width:4px
    classDef path stroke-width:3px,stroke-dasharray:7 4
```

Read Figure 37.6 from the top, one fork at a time. The thick borders mark a choice that exists: gossipsub for Izar,
WOOF for the devnets with proofs. Asking one peer at a time is our addition; the call left it to the clients. The dashed
borders mark the questions whose answer is still open.

## 37.11 What changes in the post-quantum era

Every candidate in this chapter was designed before or beside the post-quantum work, and post-quantum signatures
change the objects they carry.

- **Votes grow about ten times.** A BLS `SingleAttestation` is 240 bytes, a post-quantum one 2,408 bytes, of
  which 2,264 bytes are the hash-based signature (Chapter 28). If all validators vote, the bytes of a
  subnet grow by the same factor, and Chapter 36 showed that one subnet then no longer fits home nodes on gossipsub.
  Izar avoids this by letting 256 validators vote per slot. None of the new carriers was designed for the full load.
- **Without aggregation, the block becomes a large object.** A block of PQ Orbit carries each signature of its votes:
  0.59 MB in a usual slot, up to 2.33 MB after missed slots. It has the size of a payload and an earlier deadline.
- **A vote no longer fits one packet, and that is accepted.** On the PQ-CL breakout #7 of 4 December the question was
  whether to keep the signature small enough for a vote to fit one packet of a 1,500-byte path, at a cost in proving
  time. owen put one side: "If we can't guarantee it will be 1 MTU then it's not worth giving up the massive cpu gain".
  The call accepted a vote of two packets, and the 160-bit signatures of 14 December did not change that. In Kiraly's
  MTU budget (7 December) two packets on 1,500-byte paths have room for a signature of up to 2,499 bytes. One packet
  has room for at most about 1,071 to 1,102 bytes for a PQ-Gasper vote, depending on the transport. Kamil's
  runs found "no cliff at the MTU" between messages of 1,400 and 1,500 bytes. For the carriers this means that a vote
  is a small message of two packets, not a large object.
- **An aggregate becomes a proof of about 250 kB**, in the designs that aggregate. A BLS aggregate is 96 bytes of
  signature; a post-quantum aggregate is a proof of 200 to 300 kB (`leansim` uses 200,000 bytes, Chapter 34's example
  258,048 bytes), and a slot carries 16 to 64 of them. This is what moved the proof object from "small message" to
  "large object". Cutting proofs into pieces has a cost on the consensus side as well: the "seen superset" rule of
  today's aggregate topic, which drops an aggregate that adds no votes, becomes "useless" when a node cannot see the
  whole aggregate before it forwards pieces (Mikhail Kalinin, 27 November).
- **Handshakes grow.** A libp2p QUIC handshake is about 3 to 3.6 KB on the wire today; with the hybrid key exchange
  X25519MLKEM768 it is about 5 to 6 KB, and about 19 KB of TLS messages if both certificates also use ML-DSA-44
  (Chapter 38, Table 38.6). Every carrier in this chapter runs over such connections: Waggle and gossipsub over libp2p,
  ethp2p as a second protocol on the same QUIC connection. A larger handshake costs every carrier the same, but it
  makes new connections dearer, and this weighs against designs whose rules rely on many short-lived peers.

What does not change is the shape of the trade-off. Large objects favour pieces on slow uplinks; small objects favour
whole messages; the floor of one copy per node stays where it is. Post-quantum signatures move the objects
along that scale: the vote stays small, the aggregate and the block become large.

## 37.12 Back to the opening problem

At the start of this chapter, two calls seemed to contradict each other: new protocols on Waggle, and no change to the
network. With the layers of Section 37.1, both decisions can now be said exactly; Table 37.23 sets them out.

Table 37.23 - What is decided, layer by layer and object by object (23 December 2026)

| Layer | Votes, Izar | Block, Izar | Proofs, devnets only | Payload | Columns |
|---|---|---|---|---|---|
| Carrier | gossipsub, one topic | gossipsub | Waggle | gossipsub | gossipsub |
| Rules | today's mesh | today's mesh; better requests are optional | WOOF: announce and pull of chunks | whole message; EIP-8411 declined for Hegotá | Partial Messages |
| Coding | none | none | none; future work | none; #12674 offers a choice per payload | the blob producer's code |
| Commitment | the vote's own signature | the proposer's signature on the whole block | the aggregator's signature on `AggregateHeader`, which covers `proof_chunks_root` | the builder's signature on the envelope | KZG commitments |

The two Izar columns are scheduled for mainnet, without a date. The proofs column holds for devnets only, and no fork
has proofs yet. In it, the carrier is the firm part. In our reading, Kevaundray Wedderburn's summary of WOOF, "You're
just gonna version it", is the right one: the proof protocol has a name and a carrier, and its rules can change with
each version.

The weakest cell is the block of Izar. It has the largest object with the earliest deadline, on the oldest rules. The
developers know this and chose it on purpose, because the first post-quantum fork should not wait for a new network
stack. Section 37.9 lists the experiments that would show whether they were right.

## Summary

- "Which broadcast protocol?" is five questions: which object, which carrier, which rules, which coding, and which
  commitment. The commitment sits in consensus objects and is the hardest to change.
- The candidates sit on different layers. gossipsub is a carrier with its rules; ethp2p is a second stack with its own
  coded broadcast; Waggle is a carrier with three bindings (payload, votes, and WOOF for proofs); SEACAST is a set of
  rules with bindings for several carriers. "Is WOOF faster than SEACAST?" compares rules; "Is Waggle faster than
  gossipsub?" compares a carrier with a carrier plus rules.
- For Izar the choice is made: PQ Orbit has no proofs and 256 votes per slot, and its votes and blocks travel on
  gossipsub as today, with optional improvements (ACDC #194, 22 December 2026). No scheduled fork contains Waggle, WOOF,
  SEACAST, EIP-8411 or ethp2p.
- The open risk of Izar is its block of 0.59 to 2.33 MB, due within 3 s. In simulation, asking one peer at a time saves
  the usual block; larger blocks need chunks (EIP-8554) and, from a home proposer, bitmaps.
- For a 1 MiB payload from a home source on 20 Mbit/s, the rules alone set the source's bytes: 8 copies (3.36 s) for a
  gossipsub mesh of 8, about 2 copies (0.85 s) for #12671, at most about 4 (1.71 s) for SEACAST's coded pushes, and
  one copy (0.42 s) as the floor.
- In a slot with aggregate proofs, the proofs dominate a home node's uplink: 64 proofs cost 85.9 MB per host on
  whole-message gossipsub, 23.7 MB on WOOF and 13.1 MB with announce and pull in `leansim`, against 1.3 to 5.4 MB for
  the payload.
- Pieces beat whole messages for objects of about 1 MiB on home links in four harnesses. On three devnets with real
  clients, WOOF with announce and pull was the best of three transports for slow nodes with 16 committees, and gossipsub
  the fastest between supernodes. Finer orderings rest on harnesses run by the author of the design that won in them.
- With 20 % withholding or lying relays, WOOF's 95th percentile slowed about threefold in Kiraly's runs, his coded
  SW-Pull+2 by about a third. A second simulation, with up to 10 % withholders, found a smaller gain from coding.
  Withholding producers and loss remain unrun.
- The book's own model runs all seven arms on one network. It puts SEACAST's rules first for 1 MiB payloads and for
  1 to 16 proofs, keeps SEACAST ahead of #12671 as Kiraly found, and matches `leansim`'s figures for WOOF. It also
  reverses `leansim`'s order of SEACAST and WOOF, gives whole-message gossipsub far fewer copies, and runs its
  SEACAST 29 to 44 % slower than published. It is one simple model with free control messages, no transport
  and no CPU, so it confirms orders more often than times.
- Waggle is an experimental specification in `ethereum/network-specs` since 11 December 2026. WOOF (EIP-8529) is a
  segmented announce and pull on it, for devnets with aggregate proofs.
- For the votes of all validators, gossipsub is not enough, and announce and request (Pollinate, paced pull) has only
  small or agent-written runs. Columns use Partial Messages. The strawmap places "p2p unification" around the middle
  of 2029.
- A post-quantum vote is 2,408 bytes, about ten times a BLS vote, and takes two packets on 1,500-byte paths; the
  call of 4 December accepted two packets rather than give up proving speed.
- Our reading: for Izar, gossipsub with better requests, a devnet that stops proposers on purpose, and a limit on
  signatures that follows from its result; for a later fork, WOOF for proofs, with adversarial runs before its rules are
  fixed, and a descriptor in the style of #12674 if the payload moves.

## Check yourself

1. Name the five questions inside "which broadcast protocol?". Which one is fixed in consensus objects, and why does
   that make it the hardest to change?
2. A colleague asks on a call: "Is Waggle faster than gossipsub?" Explain why the question cannot be answered as asked,
   and rewrite it as two questions that can.
3. Alice publishes a 1 MiB payload (64 chunks) from Lisbon on a 20 Mbit/s uplink. Compute what she must send, in bytes
   and seconds, under #12671 (chunks of 16,581 bytes on the wire, 2 push peers) and under a gossipsub mesh of 8 with
   whole messages.
4. #12671's request timeout is 500 ms plus 16 µs per byte. Compute it for a 16 KiB chunk, and for a WOOF chunk of
   3,125 bytes. Compare the second value with the timeout that `leansim` used for WOOF.
5. SEACAST sizes its window as W = ⌈uplink × 0.132 s / 12,000 B⌉. Compute W for an EIP-7870 attester at 25 Mbit/s up.
   What does the window limit, and what does it not decide?
6. In Table 37.11, a home node relays a 1 MiB payload under gossipsub (5.42 MB) and 16 proofs under WOOF (5.8 MB) in
   one 12-second slot. Compute its uplink time at 20 Mbit/s and the share of the slot it uses. Then do the same with
   64 proofs.
7. In `leansim` with one proof per committee, WOOF sent 5.8 MB per host and whole-proof gossipsub 20.3 MB. With 16
   proofs of 200,000 bytes, compute the multiple of one copy for each.
8. In Table 37.13, SEACAST reached the 99th percentile in 556 ms and #12671 in 985 ms (100 nodes, all-home). Compute
   the ratio, and give three reasons from Section 37.5 why a client team should not treat it as settled.
9. Why does a Reed-Solomon code at rate one half double what a source pushes, and where does it earn this back? Which
   attack would show the benefit, and has any harness run it?
10. A post-quantum vote is 2,408 bytes. Compute how long it takes to leave a 20 Mbit/s uplink,
    and use the result to explain why nobody proposes to cut votes into pieces.
11. A colleague proposes ethp2p's broadcast for every object in the next fork. Which three rows of Tables 37.8 and 37.9
    argue against it today, and which two results would reopen the question?
12. The opening problem: list the four layers of the decision for the proofs on the devnets, and say which of them could
    change without touching consensus objects. Then say why Izar needs none of it.
13. In the book's reference run, the busiest home relay uploads 2.40 MB in the first second under `chunks-gossipsub`
    and 1.39 MB under `mesh+idontwant`. What share of a 20 Mbit/s uplink is each, and why does the whole message
    use less of it in that second?
14. With 16 proofs of 200,000 bytes, the book's model gives `woof` an upload of 5.31 MB per node and `mesh+idontwant`
    9.11 MB. Compute `xcopy` for each, compare with `leansim`'s 1.82 and 6.36, and give the README's guess for
    the gap in gossipsub's copies. Has it been tested?
15. In Kiraly's runs of 3 December, WOOF with the EIP-8529 settings (KW4) took 1,238 ms at the 95th percentile with
    honest peers and 3,400 ms with 20 % withholders; SW-Pull+2 took 1,185 and 1,502 ms. Compute the slowdown of each,
    explain the mechanism behind the difference, and give two reasons why the result does not yet settle the coding
    question for WOOF.
16. You must defend "gossipsub as today" for Izar on a call. Give two reasons for it and the strongest argument against
    it, each with a number. Which optional change would you propose first, and why does it need no fork?

### Answers

1. Object, carrier, rules, coding, commitment. The commitment is what the producer signs so that each piece can be
   checked on its own (a root in the bid, a descriptor, `proof_chunks_root` in a header). It is part of consensus
   containers, so changing it needs a fork and changes to every client's consensus code, while rules can change per
   client release.
2. Waggle is a carrier without rules of its own; gossipsub is a carrier with its mesh rules. Ask instead: "On the same
   carrier, which rules are faster for this object?" and "With the same rules, does Waggle's per-topic stream cost
   less than gossipsub's messages?" `leansim` gives a small example of the second: announce and pull on a Waggle topic
   reached 95 % of hosts 0.53 s sooner than with a new stream per message.
3. #12671: 64 × 2 × 16,581 = 2,122,368 bytes; / 2,500,000 B/s ≈ 0.85 s. Mesh of 8: 8 × 1,048,576 = 8,388,608 bytes,
   ≈ 3.36 s, four times longer.
4. 16 KiB: 500 ms + 16 µs × 16,384 = 500 + 262 = 762 ms. 3,125 bytes: 500 + 16 µs × 3,125 = 500 + 50 = 550 ms, which
   is the timeout `leansim` used for WOOF: the same formula applied to the smaller proof chunk.
5. 25 Mbit/s = 3,125,000 B/s; × 0.132 s = 412,500 B; / 12,000 = 34.4, so W = 35. The window limits the chunks in
   flight to all peers together, so that the node's own queue stays short. It does not decide which chunk goes next:
   "the window never decides which chunk".
6. 16 proofs: 5.42 + 5.8 = 11.22 MB; × 8 / 20,000,000 ≈ 4.5 s, about 37 % of the slot. 64 proofs: 5.42 + 23.7 =
   29.1 MB, about 11.6 s, 97 % of the slot, before any vote is sent.
7. One copy: 16 × 200,000 = 3.2 MB. WOOF: 5.8 / 3.2 ≈ 1.81. gossipsub: 20.3 / 3.2 ≈ 6.34. The report gives 1.82 and
   6.36; the difference comes from rounding of the MB values.
8. 985 / 556 ≈ 1.77. Reasons: the runs are "preliminary"; #12671's rules ran in the implementation of SEACAST's
   author, who asked to be told if he misread them; #12671 used all 16 connections while SEACAST pushed within about
   8; the code of these runs is not public, so nobody else can rerun them; the simulator charges no time for coding; 16
   connections are far from mainnet's 100.
9. Every source chunk gets one parity chunk, so 64 data pieces become 128, and pushing each to R peers doubles the
   bytes. It pays back in the tail: any 64 of 128 pieces suffice, so the last missing piece is rarely a specific one,
   and a producer that withholds some pieces cannot stop reconstruction as long as enough others are out. The attack
   that would show it is withholding by the producer or by relays. Withholding producers have not been run (Table
   37.21); withholding relays were run for proofs by Kiraly, the author of the coded profile (Table 37.17), and in the
   devnet report, with a smaller gain (Section 37.5.7).
10. 2,408 × 8 / 20,000,000 = 0.96 ms. A round trip is about 100 ms, about a hundred times longer, so there is nothing
    to pipeline: cutting a vote into pieces adds headers and proofs and saves no time. The cost of votes is their
    number and the floor of one copy per node.
11. Table 37.8: one implementation of the present wire format (Go), so interoperability is untested; status Proposed.
    Table 37.9: a second stack on QUIC in every client, with no scoring to reuse. Table 37.19 adds: no runs with
    proofs or votes. Two results would reopen it: a second, interoperable implementation, and ECBroadcast tuned by its
    authors in the same scenario as SEACAST.
12. Carrier: Waggle. Rules: WOOF (EIP-8529). Coding: none. Commitment: the aggregator's signature on `AggregateHeader`,
    which covers `proof_chunks_root`. The rules and the coding of pieces can change by versioning the protocol; the
    carrier can change by a new protocol on the same connections; the commitment is in a consensus container and
    needs a specification change. Izar has no aggregates, so it has no proofs to carry: every vote travels whole, and
    the block repeats the signatures.
13. A 20 Mbit/s uplink sends 2.5 MB per second. 2.40 / 2.5 = 96 %; 1.39 / 2.5 ≈ 56 %. Under the whole message a
    relay must first receive and validate the whole payload before it forwards anything, so its uplink idles at
    the start; chunks are forwarded as soon as each one is checked.
14. One copy of all objects: 16 × 200,000 = 3,200,000 bytes = 3.2 MB. `woof`: 5.31 / 3.2 ≈ 1.66; `mesh+idontwant`:
    9.11 / 3.2 ≈ 2.85, the model's own `xcopy` values. `leansim` gave 1.82 and 6.36. The README guesses the
    queueing model: in the model a node's transmissions wait in one application queue where an IDONTWANT can
    still drop them, while a QUIC stack writes to streams at once. In its own words: "We have not tested this."
15. KW4: 3,400 / 1,238 ≈ 2.7 times slower. SW-Pull+2: 1,502 / 1,185 ≈ 1.3 times. Kiraly credits the two spare asks,
    which let a node ask other peers while a withholder holds one ask open (his SW-Pull without them took 2,015 ms).
    Our reading adds the code: with plain chunks a node needs every one of the 64 chunks, so it waits on the
    particular peers that announced a missing chunk, and a withholder makes it wait for a timeout before it asks
    another; with 13 data and 13 parity chunks any 13 will do. The result does not settle the question because the
    runs are by the author of SW-Pull+2, they compare a Go host with a Rust host, Shadow charges no CPU for
    decoding, liars that announce only what honest peers announce were not run, and withholding producers were not
    run at all.
16. For it: the votes are few, 256 per slot or 0.62 MB on one topic, below the 0.72 MB per subnet that every link
    class passed; and it needs no new protocol, so the first post-quantum fork does not wait for one. Against it: in
    simulation only 7 to 26 of 100 nodes on 50/25 Mbit/s had the usual block at 3 s from the second slot on. First
    change: ask one announcer at a time for a large message, and spread the announcements. It repaired the usual slot
    in the same simulation. It changes only when a node sends the messages that gossipsub already has, so peers need
    not agree.

## Terms introduced

- **Carrier** - the layer that moves messages between two peers: gossipsub's RPC stream, a Waggle topic stream,
  ethp2p's QUIC streams.
- **Rules (schedule, dissemination logic)** - who pushes which piece to whom, who announces, who asks, and when. One
  carrier can run several rule sets.

- **Commitment** - what the producer signs so that each piece can be checked alone: a Merkle root, a descriptor, or
  a per-shard hash list.
- **Decision layer** - one of object, carrier, rules, coding and commitment, the five parts into which this chapter
  splits the choice of a broadcast protocol.
- **Push window** - the time after a node's first piece of an object during which it pushes pieces unasked; 250 ms in
  #12671, 0 ms in EIP-8529 (only the source pushes) and for pure announce and pull.
- **Floor** - the bytes every node must receive in any design: one copy of each object. A home node can only upload
  less than the floor if faster nodes upload more.
- **Like-for-like comparison** - candidates run in one harness, on one network, with the same object and the same
  measure; the only kind of result that orders them.
- **A/B devnet run** - the same devnet nodes run once per candidate stack, so that machines and links are identical.
- **Arm** - one candidate as the book's `choice` model runs it, such as `waggle-8411` or `seacast-lite`.
- **t99 (t50, t95, t100)** - in the book's model, the seconds until 99 % (50, 95, 100 %) of honest nodes can rebuild
  every object.
- **xcopy** - in the book's model, what a node uploads divided by the bytes of all objects; `leansim`'s "times one
  copy".
- **Machine summary** - a summary of a call written by software (forkcast's `tldr.json`, for example); a record of
  what was said, not a quotation.

## Sources and further reading

Calls, positions and decisions:

- P2P networking call #12, 2 December 2026: ethereum/pm issue <https://github.com/ethereum/pm/issues/2326>; recording
  <https://youtu.be/1glZeY1ocuE>; transcript
  <https://github.com/ethereum/forkcast/blob/12987333/public/artifacts/p2p/2026-12-02_012/transcript_corrected.vtt>,
  chat and machine summary (`chat.txt`, `tldr.json`) in the same forkcast folder. Copies:
  `sources/raw/broadcast-choice/calls/p2p-012/`.
- P2P networking call #11, 18 November 2026:
  <https://github.com/ethereum/forkcast/tree/495d23a/public/artifacts/p2p/2026-11-18_011>.
- PQ-CL breakouts #1 to #6, 17 November to 1 December 2026:
  <https://github.com/ethereum/forkcast/tree/495d23a/public/artifacts/pqcl>; #6:
  <https://github.com/ethereum/forkcast/tree/495d23a/public/artifacts/pqcl/2026-12-01_006>. Agendas of #5 and #6:
  <https://github.com/ethereum/pm/issues/2319>, <https://github.com/ethereum/pm/issues/2321>. Copies:
  `sources/raw/broadcast-choice/calls/`.
- ACDC #193, 10 December 2026, where EIP-8411 and EIP-8334 were declined for Hegotá:
  <https://github.com/ethereum/pm/issues/2322>.
- ACDC #194, 22 December 2026 (the network from 01:17:38 to 01:25:22), P2P networking call #13 (16 December) and PQ-CL
  breakout #10 (15 December): transcripts and chats at <https://github.com/ethereum/forkcast>.
- ACDT #105, 30 November 2026:
  <https://github.com/ethereum/forkcast/tree/495d23a/public/artifacts/acdt/2026-11-30_105>.
- Potuz, his post on the post-quantum fork: <https://www.potuz.net/posts/pq/>. Copy:
  `sources/raw/consensus-evolution/potuz_pq.md`.
- The strawmap: <https://strawmap.org> (version of 14 December 2026).

Specifications and proposals:

- Waggle: <https://github.com/ethereum/network-specs/blob/master/broadcast/waggle.md>, merged on 11 December 2026 (pull
  request #334). The older draft: <https://github.com/libp2p/specs/pull/732>.
- EIP-8554, "Fast Beacon Block Broadcast": <https://github.com/ethereum/EIPs/pull/12890>; EIP-8577, "Bitmap-Based Chunk
  Broadcast": <https://github.com/ethereum/EIPs/pull/13020>. Both are open pull requests with simulation results in
  their assets.
- Izar's gossip topics: <https://github.com/ethereum/consensus-specs/blob/v1.7.3/specs/izar/p2p-interface.md>.
- EIP-8411: <https://github.com/ethereum/EIPs/blob/master/EIPS/eip-8411.md>, the version read here at
  <https://github.com/ethereum/EIPs/blob/41ba25ccbf3f5dc441d7d049d0bc6ec9ad8e8215/EIPS/eip-8411.md>; the Waggle
  binding, PR #12671: <https://github.com/ethereum/EIPs/pull/12671>, with Kiraly's comparison in its thread; the
  descriptor and Reed-Solomon variant, PR #12674: <https://github.com/ethereum/EIPs/pull/12674>; discussion
  <https://ethereum-magicians.org/t/eip-8411-fast-execution-payload-broadcast/29613>.
- EIP-8334 on Waggle, PR #11905: <https://github.com/ethereum/EIPs/pull/11905>; discussion
  <https://ethereum-magicians.org/t/eip-8334-bundled-attestation-propagation/29008>.
- WOOF, EIP-8529, "Fast leanVM Proof Broadcast": <https://github.com/ethereum/EIPs/pull/12792> - open pull request,
  read at head `2d8a596` (11 December 2026). The same protocol in network-specs:
  <https://github.com/ethereum/network-specs/pull/343> (open since 22 December). Coded chunks, proposed by Csaba
  Kiraly: <https://github.com/kamilsa/EIPs/pull/3>. The first draft of 23 November:
  <https://notes.ethereum.org/@kamilsa/rk_I4TMJme>.
- SEACAST specification: <https://github.com/cskiraly/seacast-spec>, release
  <https://github.com/cskiraly/seacast-spec/tree/v0.13.0> (27 December 2026; the draft block type is on the branch
  `pq-block-type`); implementation
  <https://github.com/cskiraly/seacast-go>; living post <https://notes.ethereum.org/@cskiraly/seacast>; announcement
  <https://ethresear.ch/t/seacast-fast-lean-sampled-broadcast-for-ethereum-with-an-executable-spec-and-a-formal-model/26167>.
- ethp2p: <https://github.com/ethp2p/ethp2p>, read at commit `22d4397` (17 December 2026); the notes in
  `specs/03-broadcast/` describe the broadcast, `specs/06-adoption/04-execution-payloads.md` the proposal for payloads.
- gossipsub v1.1: <https://github.com/libp2p/specs/blob/master/pubsub/gossipsub/gossipsub-v1.1.md>; all versions and
  extensions: <https://github.com/libp2p/specs/tree/master/pubsub/gossipsub>.
- Waggle implementations: <https://github.com/sukunrt/go-waggle>, <https://github.com/sigp/waggle-rs>; the payload
  binding in Lighthouse: <https://github.com/dknopik/lighthouse/tree/waggle-eip-8411>; EIP-8334 in Prysm:
  <https://github.com/sukunrt/prysm/tree/eip-8334-waggle>.
- The post-quantum consensus specification: <https://github.com/ethereum/consensus-specs/tree/pq/specs/_features/pq>.
- The networking specification repository: <https://github.com/ethereum/network-specs>.

Measurements:

- `leansim`, "Propagating committee proofs: three strategies":
  <https://github.com/kamilsa/leansim/blob/8c91059d/leansim-html/reports/proof-propagation-report.html>; the last
  version with SEACAST:
  <https://github.com/kamilsa/leansim/blob/1b172434/leansim-html/reports/proof-propagation-report.html>; vladimir-ea's
  pull request #3 in the same repository, "add seacast node" (summarised in `sources/notes/broadcast-choice.md`,
  Section 7.8).
- The EIP-8411 authors' posts: <https://ethresear.ch/t/eip-8411-what-segmented-payload-diffusion-is-made-of/26025>
  and <https://ethresear.ch/t/eip-8411-payload-segmentation-under-the-shadow-simulator/26070>.
- Csaba Kiraly, "Informed diffusion: making home builders publish fast":
  <https://ethresear.ch/t/informed-diffusion-making-home-builders-publish-fast/26151>.
- ethereum/dc-networking, including the agent-written research files: <https://github.com/ethereum/dc-networking>.
- The book's first model: `experiments/gossip-sim/gossip_sim.py` (Chapter 33, Section 33.8.2).
- The book's `choice` experiment: `experiments/gossip-sim/choice_sim.py`; its README section "The choice experiment:
  one model for all candidates" in `experiments/gossip-sim/README.md`; full results in
  `experiments/gossip-sim/results/choice-*.txt` (and `-quick` versions). How to run it: Chapter 44, Section 44.4.5.

The research note behind this chapter, with every source key and commit: `sources/notes/broadcast-choice.md`.

Runs of December 2026 (research notes: `sources/notes/update-2026-12-networking.md` and
`sources/notes/update-2026-12-22-consensus.md`):

- Kamil Salakhiev, report on pq-devnet-2, 3 and 4 (8 to 12 December 2026), with simulations in Appendices A and B:
  <https://notes.ethereum.org/@kamilsa/rJc7jEKxQg>.
- Csaba Kiraly, "Efficient networking for a post-quantum slot" (22 December 2026, updated on 23 December):
  <https://ethresear.ch/t/efficient-networking-for-a-post-quantum-slot/26514>; full tables:
  <https://notes.ethereum.org/@cskiraly/pq-slot-over-seacast>; code:
  <https://github.com/cskiraly/eth-networking-studies>, tag `pq-slot-code`.
- Csaba Kiraly, "Post-quantum blocks and payloads: how large can they get, and can home nodes keep up?" (23 December):
  <https://ethresear.ch/t/post-quantum-blocks-and-payloads-how-large-can-they-get-and-can-home-nodes-keep-up/26527>.
- Csaba Kiraly, "WOOF protocol variants" (3 December 2026):
  <https://notes.ethereum.org/@cskiraly/woof-protocol-variants>;
  "SEACAST for WOOF: the SW-Pull+2 profile": <https://notes.ethereum.org/@cskiraly/seacast-for-woof-sw-pull2>.
- Csaba Kiraly, Wildcomb against #12671 (3 December 2026): <https://notes.ethereum.org/@cskiraly/eip-8411-wildcomb>.
- Csaba Kiraly, "The MTU budget for post-quantum votes" (7 December 2026):
  <https://notes.ethereum.org/@cskiraly/pq-vote-mtu>.
- Kamil Salakhiev, "Crossing the MTU Is Not the Goal": <https://notes.ethereum.org/@kamilsa/r1dqD6wqMg>.
- Sukun Tarachandani, go-waggle branch `woof` with the Pollinate spec (human-reviewed; the code is "completely
  vibecoded"): <https://github.com/sukunrt/go-waggle/tree/woof>.
- ethereum/dc-networking at commit `fe45a63` (7 December 2026): `personal/sukun/pollinate-sim-results.md` (human),
  `personal/sukun/pollinate-woof-sims/` (agent, "Not reviewed by a person"), `overview.md` and
  `research/strawman/README.md` (agent-written; not reviewed by Yann Vonlanthen).
- PQ-CL breakout #7 (4 December 2026): chat, transcript and machine summary in the ethereum/pm repository, folder
  `pqcl/2026-12-04_007/`. The corrected transcript and the summary turn "Woolf" (WOOF) into "Waggle"; quote the raw
  transcript.
- Chapter 36, Sections 36.8.9 and 36.8.10, for the WOOF and vote runs in full.

Sizes:

- consensus-specs, branch `pq` at `4aa9b2e` (15 December 2026): `XMSS_SIGNATURE_SIZE` = 2,264, `Bytes40` keys.
- leanVM README at `652b0d5b` (22 December 2026): 252.2 KiB for 1,300 leanXMSS signatures.
