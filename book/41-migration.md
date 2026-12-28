# Chapter 41. Migration: changing the engine in flight

> **In one paragraph.** Chapters 25 to 40 described each post-quantum mechanism on its own: new signatures, proofs
> instead of aggregation, new consensus designs, new handshakes, new transactions, new data commitments. This chapter
> asks how a network that has never stopped since December 2020 gets from today's cryptography to those mechanisms.
> The answer is a dependency graph. Some pieces need no fork at all. One fork, Hegotá, prepares: it collects the new
> keys of the validators and offers users a new kind of account. The next large fork, Izar, switches every validator
> at once. The accounts of users need years that no fork can shorten. After this chapter you can place any
> post-quantum proposal in that graph, say what must exist before it, what it costs the network during the transition,
> and what happens if the quantum computer comes first.

**You need:** Chapter 25 (the threat, the exposure map, the fork sequence), Chapter 26 (hash-based signatures and
their state), Chapter 27 (aggregation by proofs), Chapter 31 (PQ Orbit, the design chosen for the switch, and its
rivals), Chapter 38 (channels and node identity). Chapters 15 (finality) and 17 (libp2p) help.  **You will meet
again:** Chapter 42 (The decision catalogue), Chapter 43 (Open problems).

## 41.1 The problem: a network that cannot stop

Bob runs a validator from his home in Lisbon. His node is one of about 9,000 nodes, and his validator is one of
786,795 active validators (18 November 2026). Every 12 seconds a block arrives, and every epoch his validator signs one
attestation with its BLS key. Nobody has ever stopped this machine for maintenance, and nobody will. Every upgrade so
far has been a **hard fork**: a moment, fixed in advance as an epoch number, at which every client starts to apply new
rules. Clients that did not upgrade fall off the chain.

Part V has shown what must change. Bob's BLS key must become a leanXMSS key (Chapter 26). The 24,600 attestations per
slot can no longer be added into a few signatures. In the first step fewer validators vote (PQ Orbit, Chapter 31);
later, proofs may replace the addition (Chapter 27). His node's handshakes must resist a recording attacker and,
later, an impersonator (Chapter 38). His wallet's ECDSA key must give way to a hash-based one (Chapter 39). The KZG
commitments behind blobs must give way to hash commitments (Chapter 40).

The simplest plan is a **flag day**: one hard fork at which everything switches at once. Old keys stop working, new
keys start, and the network after the fork has nothing in common with the network before it. A flag day is easy to
describe and easy to test in one sense: there is one before state and one after state. It fails for three reasons,
and each reason teaches something about the real plan.

**First, the new keys must be known before the fork.** At the fork epoch, the chain must already know which
leanXMSS public key belongs to which of the 786,795 validators. It cannot learn them at the fork, because the only way
to authenticate a message "this is my new key" at that moment is a signature with the old key. If the fork happens
because the old keys can be forged, that signature proves nothing. So the new keys must be registered earlier, while
the old cryptography is still trusted. A flag day for validators therefore needs at least one earlier step.

**Second, a bundle moves at the speed of its slowest part.** Hybrid key exchange was ready in 2025; it arrived on
consensus-layer QUIC connections through library defaults without any fork (Chapter 38). Post-quantum blob commitments
have a draft EIP from October 2026 and no implementation in clients. Tying the first to the second would have delayed
a fix that costs about 2.3 KB per handshake by years. The lean devnets showed the same effect for consensus: the
clean-slate bundle of 4-second slots, every validator voting in every slot and proofs in 800 ms did not fit its time
budget, and nothing in the bundle could ship until all of it worked (Chapter 25).

**Third, some parts cannot be switched by a fork at all.** A fork can change what validators sign, because validators
run client software that the fork upgrades. It cannot generate a new key for a user's wallet. Each account owner must
act, and many never will. A fork can only *offer* a post-quantum account, and later, perhaps, *disable* the old kind.

So the real problem is not "which fork switches to post-quantum cryptography". It is a scheduling problem over a graph
of pieces, in which every intermediate state must be safe and live, and in which the network must sometimes carry
things that it carries neither before nor after the transition. We call such an intermediate state a **transition
state**. This chapter is about the transition states: what they contain, how long they last, and what goes wrong in
them. The easiest kind already exists: a QUIC connection between two consensus-layer nodes may use a hybrid key
exchange while the same node's TCP connections stay classical, and no consensus rule cares. The hardest kind is the
fork epoch at which the validator set changes its keys: there the network can run only one kind.

## 41.2 The pieces and their dependencies

### 41.2.1 Two questions for every piece

For every mechanism in the exposure map of Chapter 25, ask two questions.

1. **Does replacing it need a fork?** A mechanism needs a fork when its old and new forms must be judged the same way
   by every node. A block signature is valid or invalid for everybody; a handshake is valid or invalid only for the two
   peers that run it.
2. **What must exist before it?** A signature switch needs registered keys. Aggregation by proofs needs a proof
   system that is fast, audited and implemented. Post-quantum accounts need a transaction type that lets an account
   choose its own signature scheme.

The answers sort the pieces into three groups, shown in Figure 41.1: pieces that need no fork, pieces that need a
fork, and the one piece that only the users can do.

Figure 41.1 - What must exist before what (arrows: "is needed by")

```mermaid
flowchart TD
    subgraph nofork["NO FORK NEEDED: per connection, per client"]
        HK["<b>hybrid key exchange</b><br/>TLS: done<br/>Noise: proposed"]
        ID["<b>PQ node identity</b><br/>KEM or ML-DSA keys,<br/>hashed IDs"]
        DI["<b>new discovery<br/>and records</b>"]
        EP["<b>ethp2p beside<br/>gossipsub</b><br/>lean clients, 2026"]
        ID --> DI
    end
    subgraph forks["FORKS: every node judges the same way"]
        KR["<b>key registry</b><br/>EIP-8483<br/>Hegotá, Scheduled"]
        ST["<b>registry closes</b><br/>small fork, about<br/>4 days before Izar"]
        SW["IZAR: THE SWITCH<br/>leanXMSS, PQ Orbit,<br/>new RANDAO,<br/>no sync committees"]
        AG["<b>all validators<br/>vote again</b><br/>votes aggregated;<br/>a later fork"]
        LV["<b>leanVM ready</b><br/>plan: end of<br/>July 2027"]
        FR["<b>frames</b><br/>EIP-8141<br/>Hegotá, Scheduled"]
        PA["<b>PQ accounts</b><br/>leanSPHINCS<br/>in EIP-8141"]
        MA["<b>mempool<br/>aggregation</b><br/>EIP-8288"]
        PB["<b>PQ blobs</b><br/>EIP-8479, needs<br/>8141 and 8288"]
        KR --> ST --> SW --> AG
        LV --> AG
        LV --> MA
        FR --> PA --> MA --> PB
    end
    subgraph users["USERS: no fork can do it"]
        MV["<b>move each account<br/>to a PQ key</b><br/>years; emergency end:<br/>EIP-8425"]
    end
    DI ~~~ KR & LV & FR
    PA -- "offered by" --> MV
    SW:::shown
    classDef shown stroke-width:4px
```

The three large boxes hold the three kinds of piece. An arrow points from a piece to the piece that needs it. The
FORKS box contains two chains. One leads to the signature switch (thick border), the other to post-quantum accounts
and blobs. They share only leanVM, the proof system, and both need it only in their second half. The switch itself
does not wait for it.

### 41.2.2 What the graph says

Three rules follow from the figure.

**Authentication flows forward in time.** Every new key must be bound to its owner by something that is still
trusted at the moment of binding. For validators the binding is the registry, made while ECDSA and BLS are safe. For
accounts it is a transaction from the old key that installs the new one, made before Q-day, or, after Q-day, a proof of
knowledge of the seed behind the old key (Section 41.8). For node identities it is weaker, because a node ID costs
nothing to create: a node can start using a new identity, and its peers learn it in the next handshake.

**Capacity follows correctness.** The network first gains the ability to carry post-quantum objects at all, then the
ability to carry them at today's volume. The Ethlabs proposal "pqai27" (November 2026) names the two levels.
*pqai-ready*: "Consensus is post-quantum and every user has a post-quantum route for their account", at reduced
capacity if necessary. *pqai-scaled*: "Ethereum runs at full capacity with pqai transactions and blobs." Consensus
follows the same rule. Izar makes every vote post-quantum, but at most 8,192 validators vote in an epoch, instead of
all 786,795. The vote of every validator returns only with aggregation, in a later fork. For accounts, the first level
needs frames; the second needs mempool aggregation and post-quantum blobs.

**Only one step is a true flag day.** The signature switch of the validator set happens for all validators at one
epoch, the fork epoch of Izar. Everything else either runs side by side for a long time (transports, accounts,
transaction types) or is an addition that changes nothing for those who ignore it (the registry, until it closes).

Table 41.1 lists the pieces with the answers to the two questions.

Table 41.1 - The pieces of the migration and their dependencies (December 2026)

| Piece | Needs a fork? | Must exist first | Old and new side by side? |
|---|---|---|---|
| Hybrid key exchange (TLS, Noise) | no | a library or protocol id | yes, per connection |
| Post-quantum node identity, discovery, ENR | no, but all clients must agree on formats | a new identity scheme and a discovery design | yes, for a while; records of both kinds |
| ethp2p transport and broadcast | no | its specification and clients | yes (lean clients ran both, 2026) |
| Validator key registry (EIP-8483, Scheduled for Hegotá) | yes, to read the requests; the contract itself can be deployed earlier | the final key format (a 40-byte key and a 40-byte VRF root) and audited leanXMSS parameters, because the contract checks a proof of possession | yes: BLS keeps signing |
| Closing of the registry (small fork, about 1,000 epochs before Izar) | yes | a date for Izar | yes: BLS keeps signing |
| Validator signature switch (Izar, EIP-8530 with PQ Orbit, EIP-8558) | yes | registry filled and closed; leanXMSS audited. Not needed: leanVM | no: one scheme per epoch |
| Aggregated votes of all validators | yes, a later fork | the switch; leanVM audited and fast; a consensus draft chosen | no |
| No new `0x00` validators (EIP-8365, Hegotá); exit of the old ones (EIP-8433, Draft) | yes | nothing | not after the switch |
| Post-quantum accounts (frames, EIP-8141, plus a scheme) | yes, to offer them | nothing beyond the fork | yes, for years |
| Transaction signature aggregation (EIP-8288) | yes | frames; a fast prover | yes |
| Post-quantum blobs (EIP-8479) | yes | frames and EIP-8288 | KZG blobs and calldata as fallback |
| Emergency retirement of ECDSA (EIP-8425) | yes, when triggered | recovery rules prepared in advance | no: it ends the old kind |

> **Design decision: one large fork or a staged migration**
>
> - **The question.** Should Ethereum move to post-quantum cryptography in one hard fork that changes every layer, or
>   in a sequence of steps, each with its own fork or none? Argued since 2024 (the lean consensus programme); answered
>   in practice in November and December 2026.
> - **The options.** (a) A flag day: one fork for keys, signatures, aggregation, consensus, accounts and data. (b) A
>   staged migration: non-fork steps first, then a registry, then a signature switch, with accounts and data on their
>   own schedule. (c) A parallel chain that is built separately and later takes over (the lean chain, Section 41.5.4).
> - **The choice and the reason.** (b). Potuz, in "My Thoughts on the PQ Roadmap" (9 November 2026), breaks the
>   validator part into three steps: "We deploy a contract on L1 where validators can commit to their future PQ keys",
>   then "We fork once, and starting at the fork the EL informs the CL of the keys committed by validators", then "We
>   fork again and disable every non-PQ validator". He argues from one fact: "Anything that is not absolutely needed
>   will delay the fork." In December the same argument divided the last step too. Aggregation by proofs is not
>   absolutely needed if fewer validators vote, so Izar takes PQ Orbit without aggregation (Section 31.7).
> - **If we had chosen differently.** With (a), every piece would wait for the slowest one. In December 2026 the
>   slowest are post-quantum blobs (a draft EIP, no client code) and an audited proof system. Hybrid key exchange, the
>   registry and frames, all ready earlier, would wait with them. A flag day has one real advantage: a single
>   transition state, tested once, instead of several. Staging multiplies the number of intermediate states that
>   clients must support and test, and each one is a place where an attacker can look for a gap, such as a
>   registration that can be overwritten (Section 41.8.1).
> - **Status.** Staged: hybrid TLS deployed without a fork; registry (EIP-8483) and frames (EIP-8141) Scheduled for
>   Hegotá; the signature switch Scheduled for Izar (22 December 2026), with a specification on the consensus-specs
>   `master` branch. Neither fork has a date.

## 41.3 What can go first: the transport, without a fork

### 41.3.1 Why the transport needs no fork

No consensus rule looks at how a message travelled. A block is valid because of its contents and its signatures,
not because of the handshake of the connection that delivered it. So two peers can change their handshake whenever
both of them support the new one, and the rest of the network does not notice. This is why the transport is the only
part of the migration that has already started on mainnet.

The mechanism that makes this safe is **negotiation**: the two peers agree, inside the connection setup, on a version
that both support, and fall back to the old one otherwise. Each of Ethereum's transports negotiates in a different
place (Chapters 9, 17 and 38):

- **TLS 1.3 on QUIC** offers key-exchange groups in its first message. A client that offers X25519MLKEM768 and X25519
  gets the hybrid group from a server that supports it and the classical group from one that does not. The Go TLS
  library, which go-libp2p uses, offers the hybrid group by default; rust-libp2p switched on the same behaviour in a
  pull request merged in July 2026. On the consensus-layer call of 12 November 2026 a developer estimated that
  "approximately 80% of the network already uses post-quantum TLS". This is an oral estimate; it can only apply to
  QUIC connections, because TCP connections use Noise (Chapter 38). Even on a hybrid connection, only the key exchange
  is hybrid: the TLS certificate key (usually P-256) and the secp256k1 identity key stay classical. In December 2026
  the cryptographer Filippo Valsorda named P-256 and X25519 among the curves that an NSA advisory seems to doubt
  (Chapter 38, Section 38.9.4). The share of QUIC will grow: its support is mandatory from Glamsterdam on, and the
  retirement of the TCP stack with Noise and mplex is planned for the fork after it (P2P call of 16 December 2026).
- **libp2p Noise over TCP** is selected by a protocol id, `/noise`, during multistream negotiation. The proposal for a
  hybrid version (libp2p/specs#723, June 2026) gives it a new protocol id, `/noise-mlkem768-hfs/0.1.0`, which a node
  advertises *before* `/noise`. A new node and an old node agree on `/noise`; two new nodes agree on the hybrid
  protocol.
- **RLPx** has almost no negotiation. Its handshake messages carry a version field, but the specification says that
  "Implementations must ignore any mismatches in `auth-vsn` and `ack-vsn`". A new handshake therefore needs a signal
  outside the handshake: a new key in the node's Ethereum Node Record (ENR), a different port, or a new transport. The
  open pull request #340 of the network specifications (December 2026) drafts such a transport between execution-layer
  nodes: QUIC with TLS (Chapter 38).

> **Example.** What side-by-side transports cost Bob's node. A hybrid TLS handshake carries key shares of 1,216 and
> 1,120 bytes instead of 32 and 32: 2,336 - 64 = 2,272 extra bytes. Bob keeps about 100 peers. If every connection
> were renewed once, the extra cost would be 100 × 2,272 bytes ≈ 227 KB, once, against a steady load of many megabytes
> per slot. The transition state costs nothing measurable. Its price is elsewhere: a node that still accepts the
> classical fallback can be pushed into it by an active attacker (Chapter 38 calls this the downgrade problem).

### 41.3.2 Identity: no fork, but no shortcut either

Node identity is harder, although it also needs no fork. An identity key appears in three places: the ENR, the
discovery handshake, and the transport handshake. A new identity scheme must be accepted by the peers that verify it.
The ENR specification foresaw this and states the rule exactly: adding new key/value pairs "doesn't require
implementation consensus", but "Adding identity schemes: these need implementation consensus because the network won't
accept the signature otherwise ... The scheme can be used as soon as most clients accept it."

So the identity migration has the shape of a soft transition. First, clients learn to *verify* the new scheme. Then
nodes start to *use* it, perhaps publishing two records for a while. Finally, clients stop accepting the old scheme.
The last step is the one that gives security, because until then Mallory can still forge the old kind. Chapter 38
explains why no post-quantum signature fits the 300-byte ENR, and why the proposals hash a large key into a small ID
instead. The P2P networking call of 7 October 2026 drew a network consequence: "post-quantum ENR growth motivates
moving away from full-network crawl assumption", that is, towards discovery by topic rather than by crawling every
record.

### 41.3.3 Two stacks on one connection

The same logic allows a whole new stack to run beside the old one. In July 2026 two lean clients ran ethp2p (Chapters
32 and 33) as an extra transport next to libp2p and gossipsub, and deduplicated messages at the consensus layer: the
same vote could arrive by either route, and the client counted it once. The ethp2p implementation even shares one QUIC
connection between the two stacks; the TLS application protocol name `ethp2p_0` means "this connection carries both
stacks". The strawmap places "p2p unification" in the fork L* (mid 2029), but the word "fork" is misleading here: a
new transport needs client releases, not a consensus change.

A side-by-side period for gossip has a cost that a handshake does not have: a message that travels on two overlays is
sent twice. With PQ Orbit the price is small. A slot has 256 votes of 2,408 bytes, together 616,448 bytes, so a second
overlay adds 0.62 MB per slot and copy. If all 24,600 attesters of a slot voted, it would add 24,600 × 2,408 B ≈ 59.2
MB. Izar needs no second overlay: ACDC #194 made no new network protocol a condition for it. Potuz had argued in
November for this minimum: "if gossipsub can handle the bandwidth, do not propose a different P2P scheme right now".
Whether plain gossipsub delivers the larger blocks in time to the slowest home nodes is still being measured (Section
31.6.4), and a better broadcast protocol stays an option.

> **Design decision: protect the transport first, even though it matters least**
>
> - **The question.** In what order should the three exposed groups be protected: validators, user accounts, and the
>   network's own channels and identities?
> - **The options.** (a) By damage: accounts first (stolen funds), then validators (consensus), then transport. This
>   is the risk ordering of the EF post-quantum team: externally owned accounts, operational keys of exchanges and
>   bridges, governance keys, then validator keys. (b) By cost and deadline: whatever is cheap and threatened today
>   first, which puts hybrid key exchange first. (c) By dependency: whatever others wait for first, which puts the
>   validator registry first.
> - **The choice and the reason.** All three at once, each on its own path, which the staged plan allows. The
>   transport went first in time because it needed nothing: hybrid key exchange protects against recording *today*
>   (Chapter 38), costs a few kilobytes and arrived through libraries. Validators come next in the fork schedule,
>   because they are the one group a fork can migrate completely. Accounts come first in importance but last in
>   completion, because every owner must act. The machine-made summary of the consensus call of 12 November 2026
>   describes post-quantum TLS as "less consensus-critical but still important, primarily for
>   harvest-now-decrypt-later attacks".
> - **If we had chosen differently.** Strict ordering (a) would have held back hybrid key exchange, although nothing
>   stood in its way, and every session recorded in the meantime would stay readable after Q-day. Strict ordering (c)
>   would let accounts wait for the consensus switch, although frames do not depend on it. The honest weakness of the
>   actual order is that the part done first is the part that matters least: an attacker with a quantum computer gains
>   more from one stolen exchange key than from every recorded gossip message.
> - **Status.** Transport: hybrid TLS deployed where libraries support it; Noise and RLPx successors Proposed.
>   Validators: registry Scheduled for Hegotá, switch Scheduled for Izar. Accounts: frames, the leanSPHINCS verifier
>   and the ways to retire an ECDSA key Scheduled for Hegotá (Section 41.6). On 17 December 2026 Justin Drake
>   suggested on ACDE #251 to put the consensus layer before the execution layer. Potuz answered that this changes
>   nothing in the order of the forks, because one fork must first collect the keys (Section 25.9.3).

## 41.4 The validator key registry: the step before the switch

### 41.4.1 The problem

At the fork that switches signatures, the beacon state must contain a leanXMSS public key for every validator that
will keep validating. Section 41.1 showed why these keys must arrive earlier. There is a second reason, which the
designers of the registry give first. A leanXMSS key is generated from a secret seed that must be made on an offline
machine, and the generation is heavy work: a full key takes about 2^40 hash permutations, more than an hour at 2^28
permutations per second (Section 41.4.5). Validators must touch cold storage to produce it. In the words of the June
2026 registry design post (ethresear.ch 25040), "the Public Key Registry fork will occur first ... followed by the
actual signature switch several forks later". The plan of December 2026 leaves less time: Hegotá reads the
registrations, and Izar, the next large fork, switches. Early registration spreads the work over the months between
them instead of forcing it into the last weeks before a deadline.

The naive design asks each validator to sign a message "my new key is K" with its BLS key, and to gossip it like a
voluntary exit. It works while BLS is safe. It fails in practice for reasons that the first post-quantum consensus
breakout call (17 November 2026) recorded. Some operators generated their BLS keys inside trusted execution
environments and cannot use them for anything but duties. Client teams did not want new signing paths in validator
clients. And a validator key is the lower credential: the owner of the stake holds the withdrawal address, and every
earlier credential change (`0x00` to `0x01`, `0x01` to `0x02`) was authorised by the withdrawal side.

### 41.4.2 The mechanism: EIP-8483

**EIP-8483** ("Post-Quantum Material Registration", by Potuz, Justin Traglia, Ignacio Hagopian and Toni Wahrstätter)
uses the path that the execution layer already provides for stake operations: an **execution layer triggered
request**. A system contract on the execution layer collects requests; each block's execution payload lists them; the
consensus layer processes them. Withdrawal requests (EIP-7002) and consolidation requests (EIP-7251) already work this
way.

This section describes the state of 28 December 2026. The EIP is a Draft that is Scheduled for Hegotá. Its consensus
side is part of **Heze**, the consensus-layer half of that fork (`specs/heze/beacon-chain.md` on the consensus-specs
`master` branch). The signature scheme that the contract checks is under audit, and the contract is not deployed yet.
Figure 41.2 shows the way of one registration.

Figure 41.2 - The way of one registration from the owner to Izar

```mermaid
flowchart TD
    subgraph own["owner, offline"]
        K["<b>make the keys</b><br/>leanXMSS key, 40 B<br/>VRF root, 40 B"]
        P["<b>sign the proof</b><br/>of possession<br/>at an unused leaf"]
    end
    W["<b>withdrawal address</b><br/>sends 2,394 bytes,<br/>pays only gas"]
    C["<b>registration contract</b><br/>checks the proof,<br/>queues 150 bytes"]
    V["<b>verifier contract</b><br/>checks one leanXMSS<br/>signature"]
    E["<b>execution payload</b><br/>at most 1,024 requests<br/>per block"]
    B["<b>consensus layer</b><br/>checks the owner,<br/>stores 106 bytes"]
    F["<b>Izar</b><br/>new key replaces<br/>the BLS key"]
    K --> P --> W --> C
    C <-- "STATICCALL" --> V
    C -- "system call,<br/>oldest first" --> E
    E --> B --> F
```

**Step 1: the owner prepares two values and a proof.** The first value is the 40-byte leanXMSS public key of the
validator: a 20-byte public parameter, then the 20-byte Merkle root (Section 26.8.4). The second is 40 bytes that the
EIP leaves open. Izar reads them as the **VRF root**: the root of a second tree, which commits to one secret per slot
for the RANDAO (Section 31.6.5). The proof is a **proof of possession**: one leanXMSS signature made with the new key.
It shows that the key works and that somebody holds its secret. A broken key generator or a mistyped key is caught
now, not on the day of the fork.

**Step 2: what is signed.** leanXMSS signs a message of exactly 40 bytes. Here it is a 32-byte hash and 8 zero bytes:

```text
keccak256( VALIDATOR_POP_DOMAIN  32 B   keccak256("leanXMSS validator
                                        registration proof of
                                        possession v1")
           chain ID              32 B
           BLS public key        48 B   of the validator
           leanXMSS public key ) 40 B
followed by 8 zero bytes
```

So the proof binds the new key to one BLS key on one chain. A proof for Bob's validator does not work for Alice's, and
a proof made on a testnet does not work on mainnet. The signature may use any of the key's one-time keys, the
**leaves**. That leaf is then spent for ever (Section 41.4.5).

The contract for builders uses another text in the hash ("leanXMSS builder registration …"), so nobody can copy a proof
from one contract to the other.

**Step 3: the withdrawal address calls the contract.** The call carries exactly 2,394 bytes and no ETH:

```text
bytes      field                  what it is
48         validator_pubkey       the BLS key that names the validator
80         pq_data                40 B leanXMSS key, then 40 B VRF root
 2         sweep_threshold        in whole ETH, for Izar (EIP-8148)
2,264      proof of possession    the leanXMSS signature
```

The **sweep threshold** is the balance above which a validator's surplus is paid out. Today it is fixed: 32 ETH for a
validator with `0x01` credentials, 2,048 ETH with `0x02`. From Izar on, each validator has its own threshold between 32
and 8,192 ETH, and that value is also the largest balance that counts for its votes. Hegotá only transports the number,
and Izar applies it. After that it cannot be changed: Izar has no request for a new threshold. A number outside the
range means "keep my old limit", so an owner who does not care writes 0. The two bytes are a big-endian number: 2,048
ETH is `0x0800`.

**Step 4: the contract checks and queues.** It accepts the call only if all of these hold:

1. The queue is open. A later fork can close it with a switch in the system call.
2. The first 32 bytes of `pq_data` are not all zero. Zeros mark the second kind of request, described below.
3. The proof of possession is valid. For this the contract calls a separate **verifier contract**, which knows only
   leanXMSS and answers 1 for a valid signature. Other contracts can use the same verifier.

The verification costs about 20,000 gas, plus about 3,000 for calling another contract. Then the contract throws the
signature away. It stores a record of 150 bytes in five storage slots: the caller's address (20), the BLS key (48),
`pq_data` (80) and the sweep threshold (2). It also writes the record to the log, where wallets can find it. So the
2,264-byte signature never reaches the consensus layer.

**Step 5: the block carries the records.** At the end of each block, a system call takes up to 1,024 records from the
queue, oldest first. They enter the execution payload as requests of type `0x05`. The consensus layer processes the
requests of a payload when it processes the next block (Chapter 16).

**Step 6: the consensus layer checks the owner.** It ignores a record without an error unless all of these hold:

1. The BLS key belongs to a known validator.
2. The validator has not initiated an exit. A slashed validator has an exit epoch, so it cannot register either.
3. The validator has a withdrawal address, that is, `0x01` or `0x02` credentials.
4. The caller's address is that withdrawal address.
5. No other validator has registered the same 40-byte key.

A record that passes is written to a list in the beacon state, `validator_pq_registrations`. An entry has 106 bytes:
validator index (8), `pq_data` (80), target index (8), sweep threshold (2) and the slot of processing (8). For a
registration the target index is the validator's own; it differs only for a consolidation (below). A later valid
request of the same validator overwrites its entry and the slot. The slot matters: Izar counts an entry only if its
slot was finalized before the fork (Section 41.5.1).

An entry stays in the list until Izar, also when the validator exits. The specification says: "Initiating an exit does
not remove a validator's PQ registration. Its PQ public key, if any, remains reserved until the upgrade." So nobody
can take over the key of a validator that leaves.

**What nobody checks.** Three gaps are left open on purpose, and an owner must know them:

- **The VRF root.** Neither the contract nor the consensus layer looks at the last 40 bytes, and the proof does not
  sign them. A wrong VRF root is accepted. After Izar it cannot be changed, and the validator could never propose a
  valid block. Before Izar it can be repaired by a second request: the same validator may send the same key again. The
  proof does not cover the VRF root, so the old proof still fits.
- **The caller, in the contract.** The contract accepts a valid proof from any address. Mallory can copy Bob's call
  from the chain and send it herself. The record then names her address, and check 4 of step 6 rejects it. She has
  paid the gas for nothing.
- **Whether a leaf was used before.** No contract can see signatures that were made elsewhere (Section 41.4.5).

**The second kind of request: a consolidation.** Some validators will not live on: their owner wants to merge them
into another validator at the fork. Such a validator never signs with a post-quantum key, so it needs none. Its owner
sends only 128 bytes to the same contract: its BLS key (48), 32 zero bytes, and the BLS key of the target validator
(48). There is no proof of possession. The consensus layer accepts the request only if the target is another
validator, is active and not exiting, and has already registered a key for itself. The target must exist first, so
Alice registers the validator that stays, and then sends the consolidations of the others.

**Builders** have their own contract and their own queue, so that a rush of validators cannot delay them. A builder
registers only a 40-byte key: 2,352 bytes of calldata, a record of 108 bytes, request type `0x06`. Builders take no
part in the RANDAO, so they need no VRF root.

**The legacy key.** A validator that never registers receives a **legacy key** at Izar: 40 bytes computed from its BLS
key, keccak256(BLS key ‖ `0x00`) followed by 8 zero bytes. Nobody knows a secret for such a key, so no signature
verifies against it. Nobody can register it either, because nobody can make its proof of possession. Two open pull
requests would simplify these values without changing their effect: the first 40 bytes of the BLS key instead of a hash
(consensus-specs #6111), and a VRF root of zeros (#6109).

**Registration can start before Hegotá.** The contract can be deployed long before the fork that activates the EIP.
The queue is open from the first day. The consensus layer reads it only after the fork, 1,024 records per payload.
When to deploy is a question of its own: the audits must be finished first, and Section 41.4.3 shows that a very early
start helps an attacker too. The plan of the EF's post-quantum team (a review draft of 23 December 2026) names the
middle of January 2027, a date that is not decided yet.

> **Common mistake.** "The proof of possession proves that the caller may register this validator." It proves only that
> somebody holds the secret of the new key. The right to register comes from the withdrawal address, and only the
> consensus layer checks it. This is why a call can succeed on the execution layer and still have no effect.

### 41.4.3 How long registration takes, and what it costs the network

How fast can the whole validator set register? There are three limits: the reader, the blocks, and the people.

**The reader.** After Hegotá, each payload takes 1,024 records from the queue.

```text
validators:                   786,795
limit per payload:            1,024
payloads needed (minimum):    786,795 / 1,024 = 768.4  -> 769
time at one payload per 12 s: 769 × 12 s = 9,228 s ≈ 2.6 hours
```

**The blocks.** Before Hegotá the queue only grows, and what limits it is the gas of the blocks. A registration then
costs far more than a transfer, because every request fills new storage slots. EIP-8483 gives about 642,800 gas with the
rules of Glamsterdam. A block of 200 million gas, the limit from Glamsterdam on, holds at most 311 of them. Potuz
expected on ACDC #194 that "you can only get in, just a few of them, up to, like, 200, I think" (00:19:17). At 200 per
block, 786,795 registrations need 3,934 blocks, 13.1 hours of blocks that carry nothing else. After the fork the queue
empties, new requests overwrite old slots, and only the lower bound of the gas for calldata applies: 15,000 + 64 × 2,394
= 168,216 gas. Then a block holds up to 1,188 registrations, and the reader is the limit.

**The people.** The protocol could absorb the whole validator set in a day. The real limit is human: operators must
generate keys, staking pools must upgrade the contracts that hold their withdrawal addresses, and custodians must
change procedures.

The cost in state and in block space is also small. The arithmetic is ours; the sizes are those of the EIP and of the
Heze specification, and the gas per request is that of the pull request.

```text
state:      786,795 × 106 B   =    83,400,270 B ≈ 83 MB
calldata:   786,795 × 2,394 B = 1,883,587,230 B ≈ 1.88 GB in the whole window
gas, cheapest case:   786,795 × 168,216 ≈ 132 billion
gas, dearest case:    786,795 × 642,800 ≈ 506 billion
            at 200 million gas per block: about 660 to 2,530 full blocks,
            that is 2.2 to 8.4 hours
```

Spread over months, 2 GB of transactions is invisible next to normal traffic. On the consensus side a full payload
carries 1,024 × 150 = 153,600 bytes of records, about 154 KB, and the system call uses "about 11,000,000 gas" of its
30,000,000-gas limit. This is the first thing that the network carries only during the transition: registration
transactions, and a list in the beacon state that exists only between Hegotá and Izar. At the switch Izar moves each
key into the validator record and drops the list.

**The queue as a target.** The queue is open to everybody and serves the oldest request first. An attacker can fill it
with requests that the consensus layer will later ignore. The cheapest is a consolidation of 128 zero bytes, because
it needs no proof. Such requests cannot remove honest ones, only delay them. A delay of one day takes 86,400 / 12 ×
1,024 ≈ 7.4 million requests. Without a fee this costs about 980 ETH at a gas price of 1.1 gwei, and about 98 ETH at
0.11 gwei (the EIP's analysis in the pull request). A delay hurts only a validator whose record is still in the queue
when the registry closes.

How early is early enough? Maria Silva simulated attacks with different budgets (ethresear.ch 26494, 21 December
2026). Her model has 1,000,000 validators, a contract that is open 30 days before the fork that reads it, and a
deadline 90 days after that fork. The **lead time** is how long before the deadline a validator must register to be
safe:

```text
attacker's budget    gas only     with a fee of 0.0005 ETH
10,000 ETH           13.5 days    18 hours
100,000 ETH          17 days      7.5 days
1,000,000 ETH        23 days      21 days
```

The numbers are for a validator that is ready to pay 0.06 ETH for its registration. They depend on the assumptions
above, and mainnet will differ. The conclusion of the post is simpler: "if we are willing to accept lead times of up
to a month, there is little reason to charge a fee, and gas-only is enough."

So the defence of the queue is time and attention. Owners register early. If an attack becomes visible, the protocol
can read more records per block or close the registry later; both need a new release of the clients. And the contract
should not open too early, because the attacker uses the time before the fork to prepare: with 14 days instead of 30,
the lead time against the largest budget falls from 23 to 12 days. Potuz asked to wait for another reason too: "I
think we should not deploy this contract until we have a commitment from the pools that they are ready" (ACDC #194).

For distributed validators, whose key is held by several operators and must be generated in a multi-party computation
(Chapter 26), the time between the contract's deployment and the fork matters most. Obol, a company that builds
distributed-validator software, wrote on 7 December 2026 that it expects the contract "at least ~2 months, and possibly
~9 months" before the consensus layer reads registrations. A key must cover its next period of use before it is
registered. Obol's five requests to Ethereum include a way to change keys later. Izar does not offer it: under its
specification a new key means a new validator and a consolidation. A draft, EIP-8581 (EIPs #13024, December 2026), would
let the withdrawal address replace the key through the same contract.

> **Design decision: how the registry authenticates and what it stores**
>
> - **The question.** Who may register a validator's post-quantum key, what proves it, and what does the chain
>   store? Discussed in the registry post (June 2026), decided for EIP-8483 at the breakout call of 17 November
>   2026, and preferred to the competing draft EIP-8450 at the breakout call of 4 December 2026 (a remark by Justin
>   Traglia, not a formal decision).
> - **The options.** (a) A signature by the validator's BLS key, sent as a new beacon block operation: the design of
>   draft EIP-8450, "Post-Quantum Consensus Key Registry" (Coratger, Wedderburn, Wambsgans, Drake, October 2026),
>   described on the call of 4 December as "the, like, BLS hotkeys doing it". (b) A request from the withdrawal
>   address, as an execution layer triggered request (EIP-8483, "the withdrawal keys doing it"). (c) Both, either one
>   sufficient. For the content: (d) a typed public key that
>   the consensus layer checks, or (e) opaque bytes whose meaning a later fork defines. For the check of the key: (f)
>   a proof of possession, or (g) none.
> - **The choice and the reason.** (b), (e) and (f), with the proof checked on the execution layer. The call records
>   the arguments for (b): operators with keys in trusted execution environments "with no ability to extract them",
>   the precedent that "all credential rotations ... have used withdrawal credentials", and the wish of client teams
>   not to add signing paths. The EIP adds its own reasons: "Built-in DoS protection" (gas and a per-block maximum),
>   "Already implemented" (clients process EIP-7002 and EIP-7251 requests), "The owner of the funds is the right
>   authority", "Simplicity" (no new gossip topic or block operation) and "Flexibility" for staking pools whose
>   withdrawal address is a contract. Of the 80 bytes only the first 40 have a fixed meaning, because the proof must
>   be checked against them. The rest "stays open" for the later fork, and Izar uses it for the VRF root.
> - **If we had chosen differently.** With (a), a validator whose operator lost the BLS key could never register,
>   although its owner can still withdraw; with (b), that validator can register. With (a), registration would not
>   depend on the security of an execution-layer account; with (b), a withdrawal address that is an ECDSA account is
>   as weak as every other ECDSA account once a quantum computer exists (Section 41.8.1). Option (c) would cover both
>   cases, at the cost of a BLS verification in the contract, which the call judged not worth the complexity. With (d)
>   the chain would catch malformed VRF roots at once, but every change of their format would need a new fork before
>   the switch. With (g) a mistyped key would be noticed only at the fork. The registry post's own design had (a) for
>   `0x00` validators; EIP-8483 has no path for them at all. A practical consequence of (f): the contract must be
>   audited before it is deployed, so the signature scheme it verifies must be fixed first (Section 41.4.4).
> - **Status.** Scheduled for Hegotá: EIP-8483 is a Draft and part of the Heze specification. EIP-8450 remains a Draft
>   that the breakout of 4 December passed over.

> **Design decision: no registration fee**
>
> - **The question.** What should a registration cost, so that nobody can fill the queue cheaply? Discussed on the
>   breakout calls of December 2026, decided on ACDC #194 (22 December).
> - **The options.** (a) No fee, only gas. (b) A small fixed fee of 0.0005 ETH, the value in the EIP since 13
>   December. (c) A higher fixed fee of 0.003 ETH, which Maria Silva's analysis proposed for lead times of about two
>   weeks. (d) A fee that rises with demand, as for withdrawals (EIP-7002).
> - **The choice and the reason.** (a). A fee is a tax on people who must act anyway: 393 ETH for the whole validator
>   set with (b), 2,360 ETH with (c). It costs a rich attacker little. Against a budget of 1,000,000 ETH it shortens
>   the lead time only from 23 to 21 days. Ben Edgington said on the call: "adding a small fee doesn't actually buy us
>   very much, it seems". He also named the contracts of the staking pools, which would have to pay the fee, and the
>   simpler code. Barnabé Monnot pointed to another tool: the protocol can raise the rate at which it reads the queue.
>   (d) cannot work before Hegotá, because the system call that lowers the fee does not run yet. By the EIP's
>   calculation it would pass 1 ETH after about 1,200 registrations.
> - **If we had chosen differently.** With (b) or (c), small attackers would be stopped. Against a budget of 10,000
>   ETH a validator needs 13.5 days of lead time without the fee and 18 hours with 0.0005 ETH. So zero moves the
>   burden from money to time: whoever registers in the last two weeks before the registry closes takes a risk that a
>   fee would have removed.
> - **Status.** Decided on 22 December 2026 ("Yep, let's do it.", Justin Traglia, 00:23:32). The EIP has had no fee
>   since 26 December.

### 41.4.4 Hash agility: what if the key format changes after registration?

A registered key is not only a key for a signature scheme. It is a key for a scheme *with a particular hash
function*: the public key is the root of a Merkle tree built with that hash. Chapter 26 told how fast this changed in
2026. The leanSig keys of the devnets used Poseidon2 over the KoalaBear field and were 52 bytes. After new
cryptanalysis (ePrint 2026/306) the project moved to Poseidon1 in the spring, then to binary fields with BLAKE2s, and
on 23 October 2026 to Keccak-256. A registry that had opened in June 2026 with 52-byte Poseidon2 keys would have been
filled with keys that nobody intends to use.

The registry post asked for **hash agility**: the ability to change the hash function without losing the registered
validator set. It named two designs. Either each key carries a hash identifier, or each validator registers keys for
two or three hash functions in advance ("e.g. Poseidon1, BLAKE3, SHA-256"), 104 to 156 bytes per validator with the
52-byte keys of that time. EIP-8483 takes a third way. It stores one key and allows a later request to overwrite it.
If the hash breaks before the switch, validators re-register. The arithmetic of Section 41.4.3 says that the chain can
absorb this in hours; the operators need the same months as the first time.

The agility has two limits. The first is the contract itself. It knows the length of the call and the address of the
verifier, and the verifier knows one parameter set of leanXMSS. A change of either needs new contracts at new
addresses. December 2026 showed the case. When the security level went from 128 to 160 bits on 14 December (Section
25.4.4), the public key grew from 32 to 40 bytes and the proof of possession to 2,264 bytes, so the call and the
records changed their length. Nothing was lost, because the contract was not deployed and no key was registered. This
is why the contract waits for the signature scheme. Potuz said on the breakout call of 4 December: "this decision
affects the contract that we're gonna deploy, which needs to be audited". The same holds for the audits of leanXMSS:
three auditors work on it, the first since 23 December, the last from 4 January 2027. Apart from what they find, the
scheme is frozen. If they find something, the verifier gets a new address and both registration contracts must be
built again.

The second limit is the calendar. The registry closes about four days before Izar (Section 41.5.1). A hash that breaks
after that moment can no longer be answered by a second registration.

Key tooling must match the registry too. ERC-8517 (Draft, November 2026) derives a validator's leanXMSS seed and
VRF-tree seed along the path `m/5326/3600/<chain_id>/<role>/<account>`. The chain and role levels were added on 26
November after a reviewer pointed out that one leanXMSS key used in two roles or on two chains "signs different
messages at the same leaves ... with leanXMSS it becomes a forgery". A review of the keystore draft ERC-8519 (3
December) found that the EthLib library built the VRF tree differently from the consensus specification, so a root
built the EthLib way "cannot pass `is_valid_vrf_proof`". No check in the registry notices such a root. Its owner can
repair it only by a second registration before the registry closes. After Izar the root cannot be changed at all.

> **Design decision: register one key and allow overwrites, or register keys for several hashes**
>
> - **The question.** How should the registry survive a change of the hash function inside the signature, which
>   happened three times in 2026?
> - **The options.** (a) One key, overwritable (EIP-8483). (b) One key with a hash identifier, so that keys of
>   different schemes can coexist. (c) Keys for two or three hash functions per validator, registered together.
> - **The choice and the reason.** (a). The call of 17 November wanted to "keep it simple". The
>   EIP argues for it under "Replacing instead of dropping existing registrations": overwriting "lets owners correct
>   mistakes, such as a wrong commitment or a lost PQ secret key, and rotate their PQ material before the migration
>   fork", and "The authority to overwrite is the same as the authority to register". Overwriting reuses the
>   authorisation path that already exists, and keeps the state at one entry per validator.
> - **If we had chosen differently.** With (c), a break of one hash would cost nothing at the switch: the fork would
>   use the second key. The price is two or three times more key generation and storage for every validator, and the
>   guarantee holds only for the hashes chosen in advance; Keccak-256, the hash finally chosen, was not on the
>   registry post's list. With (b), the chain could run validators with different schemes at the same time. Every
>   client would then need two audited verifiers, and a later aggregation could not cover both kinds with one proof.
>   With (a), a late break forces a second registration campaign, and validators that do not repeat it are exited at
>   the switch.
> - **Status.** (a) Scheduled for Hegotá in EIP-8483 and Heze. (b) and (c) Proposed in ethresear.ch 25040, not
>   adopted.

### 41.4.5 What an operator must do, with one key or with thousands

A BLS key is made in a fraction of a millisecond, and the same key can sign for ever. A leanXMSS key is different in
both points. This section collects what follows for the person who makes the keys. The reasons are in Chapter 26.

**Making a key takes time.** A leanXMSS key is a Merkle tree over 2^32 one-time keys. The public key contains the root,
so the whole tree must be computed once. This costs 266 permutations per leaf. A signer can choose a **pruned key**
instead: it builds only the first 2^b leaves and puts pseudorandom values in place of the missing branches
(Section 26.7.4). A verifier cannot see the difference. The times below are our arithmetic for an assumed rate of 2^28
permutations per second, which is far more than one processor core reaches (Section 26.7.4).

```text
                        full key (2^32 leaves)     pruned key (2^20 leaves)
permutations            1,142,461,300,736          278,921,240
one key                 71 minutes                 1 second
100 keys                118 hours                  under 2 minutes
1,000 keys              49 days                    17 minutes
lasts, at one vote      52,000 years               12.8 years
  per epoch
kept in memory          160 MiB                    about 40 KB
```

So an operator with 1,000 validators has two ways: many machines for weeks, or pruned keys. The price of pruning is the
end of the key. When the last leaf is spent, the key is dead, and the Izar specification offers no way to give a
validator a new key. Its owner would have to start a new validator and move the stake. EIP-8581 would allow a change of
the key, but it is only a draft, and its authors mean it for the fork after Izar. Nobody should plan with it. So the
range should cover the planned life of the validator with a wide margin. One more step to 2^22 leaves costs four seconds
per key instead of one, and lasts 51 years.

**One seed, one key.** A leanXMSS key grows from a 32-byte seed. The specification says: "never call `keygen` twice with
one seed, not even with two different `b`". An operator who wants more leaves cannot extend a pruned key. A new range
gives a new public key, and it must come from a new seed. No attack on two keys from one seed is known, but the security
proof does not cover the case.

**One key, one validator, one network.** Two signatures over different messages at the same leaf let an attacker forge
(Section 26.2.3). Suppose that an operator uses one key for two validators and signs both proofs of possession at
leaf 0. The two messages contain different BLS keys, so leaf 0 has signed two messages, and both signatures are public.
The same happens if a key is tested on a testnet first and then registered on mainnet. The EIP therefore requires
separate keys per network and per validator or builder.

**The proof of possession spends a leaf.** The tool that signs the proof must write down which leaf it used, and the
validator client must start after it. The EIP lists the traps. If a transaction must be sent again, the tool must
reuse the same signature, not make a new one at the same leaf with other randomness.

**The record moves with the key.** Operators move keys between machines and clients. With BLS they must carry the
slashing-protection file, or they risk a penalty. With leanXMSS they must also carry the record of used leaves, or
they risk the key itself. The validator guide of Izar says: "Like the slashing protection database, this record must
survive restarts and move with the key. It covers every message the key signs." Two drafts of December 2026 define the
form. EIP-8559 extends the slashing-protection file (EIP-3076) with the ranges of leaves that a key has used. ERC-8570
divides the leaves of one key into ranges, one for each kind of signer, so that two programs never pick the same leaf.
Section 26.7.1 explains both.

**The VRF seed is a second secret.** It is independent of the leanXMSS key and must be kept as long. A validator that
loses it cannot produce a valid RANDAO reveal, so all its blocks are invalid. Its tree has 2^32 leaves too, but costs
only about 2.3 permutations per leaf, so it is about a hundred times cheaper than a full signing key (our count).

A safe order of work is therefore:

1. Decide the range (full or pruned) and create one seed per validator on an offline machine.
2. Build the key and the VRF tree. Store both seeds in a backup.
3. Sign the proof of possession once. Record the leaf.
4. Send the registration from the withdrawal address, weeks before the registry closes.
5. Wait until the block is finalized. Then check the entry in the beacon state, all 80 bytes of it.
6. Import the key, the VRF seed and the record of used leaves into the validator client.

> **Design decision: a proof of possession at any leaf**
>
> - **The question.** At which leaf of the key should the proof of possession be signed? Decided on the breakout call
>   of 11 December 2026.
> - **The options.** (a) Always leaf 0, as in the version of 3 December. (b) Any leaf, chosen by the signer.
> - **The choice and the reason.** (b). The EIP says that a fixed leaf "would couple it to how the migration fork
>   assigns leaves, such as mapping leaves to slots or letting keys start at a non-zero leaf". A free choice also
>   makes the contract simpler, and it "lets tooling pick a fresh unused leaf if it ever needs to produce another
>   proof of possession for the same key".
> - **If we had chosen differently.** With (a), every client would know without a record that leaf 0 is spent. But a
>   second proof with other content would be impossible without breaking the key. With (b), the used leaf must travel
>   from the registration tool to the validator client, and a lost record is dangerous.
> - **Status.** Scheduled with EIP-8483. The file format for the record is a Draft (EIP-8559).

### 41.4.6 New validators after the switch

The registry serves validators that exist before Izar. How does a new validator join afterwards? The deposit contract
of 2020 has fixed fields: 48 bytes for the key and 96 for the signature. Izar reuses them. The key field holds 8 zero
bytes and the 40-byte leanXMSS key. The signature field holds the 40-byte VRF root and 56 zero bytes. Two bytes of the
withdrawal credentials can set the sweep threshold. A deposit that still names a BLS key is ignored, and its amount is
lost.

So a deposit carries no signature any more, and this makes an old attack easier: **deposit front-running**. A staking
pool sends 32 ETH for a key that its operator Mallory has generated. Mallory first deposits 1 ETH for the same key
with her own withdrawal address. The first deposit decides the address, so the validator is hers, and the pool's 32
ETH arrive as an addition to its balance. Today only the holder of the BLS key can do this, and the pools have built
their own defences, such as bonds and committees of guardians (EIP-8205 describes them). With unsigned deposits,
everybody who sees the pool's transaction early enough can do it.

Until 22 December the drafts answered with a **preregistration** (EIP-8205): the owner announced the key and the
withdrawal address first, and a deposit that did not match was ignored. Pull request #6056 removed it from Izar with
this reason: "The new deposit contract will handle this, so they are no longer necessary." That contract is
**EIP-8394** ("Post-Quantum-Ready Deposit Contract", by Kevaundray Wedderburn and Tom Wambsgans, a Draft). It accepts
a deposit with a leanXMSS proof of possession over the key, the VRF data and the withdrawal credentials. So nobody can
change the withdrawal address of a deposit that is still on its way. The contract verifies the proof and throws it
away, as the registry does. A second call without a signature adds stake to an existing validator, so that a top-up
spends no leaf. An open revision of 23 December (EIPs pull request #12968) closes the last gap: the contract keeps a
list of all known keys, and a deposit for a known key fails instead of becoming a top-up.

EIP-8394 is not part of the Izar specification yet, and its text still has the sizes of an earlier leanXMSS version.
With the current sizes a deposit call would have 40 + 40 + 32 + 8 + 2,264 = 2,384 bytes (our arithmetic). On 28 December
2026 the front-running of deposits after Izar is therefore an open point.

**A simpler plan is on the table.** An open pull request of 25 December (consensus-specs #6104, by Francesco D'Amato
with a part by Justin Traglia) would switch deposits off at Izar altogether, until a new deposit contract exists. A
deposit made after the switch would not be credited and not be refunded. New validators would then come only from the
registry: a validator that missed the deadline could still register after Izar, its balance would move to a new
validator with the registered key, and the wait of 73 days would end early. Traglia's argument is time. The new contract
"will be used for the next 100+ years", so it should not be written in a hurry. The price would be that nobody can join
with new stake for some months. With this change the front-running question would wait for the new contract too.

## 41.5 The switch: one epoch, one validator set

### 41.5.1 What the fork function does

The signature switch happens at **Izar**. Its main feature is PQ Orbit (EIP-8558, Section 31.6); the change of the
signatures has its own EIP, EIP-8530 "Post-Quantum Consensus Signatures". The specification stands in `specs/izar/` of
the consensus specifications. This section follows its fork document at the state of 28 December 2026. The document
describes the switch as a function, `upgrade_to_izar`. It takes the last beacon state before the fork and returns the
first one after it. Every node runs this function for itself and must get the same result. Figure 41.3 shows the
calendar around it.

Figure 41.3 - The calendar of the switch (durations from the specification and from ACDC #194; no date is fixed)

```mermaid
flowchart TD
    H["<b>Hegotá</b><br/>the chain reads<br/>the registrations"]
    S["<b>small fork</b><br/>the registry closes;<br/>nothing else changes"]
    I["<b>Izar, first slot</b><br/>new keys, exits,<br/>first core and orbit,<br/>new proposers"]
    T["<b>old topics end</b><br/>nodes leave the topics<br/>from before the fork"]
    W["<b>withdrawals</b><br/>exited validators get<br/>their stake back"]
    H -- "months, not fixed" --> S
    S -- "about 1,000 epochs,<br/>4.4 days" --> I
    I -- "2 epochs, 13 minutes" --> T
    I -- "16,384 epochs, 73 days" --> W
    I:::shown
    classDef shown stroke-width:4px
```

The thick border marks the switch itself.

**Which registration counts.** The function reads the list of Section 41.4.2, but it uses an entry only if its slot is
finalized in the state before the fork. The reason is a possible split. Suppose that two branches exist when Izar
starts, and that Bob's registration is on one of them only. Bob's validator would then have different keys on the two
branches, and a vote that he signs on one could never be used as evidence on the other. With the rule, two branches
with the same finalized checkpoint contain the same registered keys.

The rule gives a last safe moment. The specification says: "The last update must therefore occur by the first slot of
epoch `IZAR_FORK_EPOCH - 2`, or earlier if finality lags." It also sets a trap. The list holds one entry per
validator, so a later request overwrites the earlier one. If the later one is not finalized in time, the validator has
no valid registration at all, although its first one was finalized weeks ago.

**The small fork closes the trap.** On 22 December 2026 the call ACDC #194 decided to split the upgrade in two. About
1,000 epochs before Izar, a small fork makes the consensus layer stop reading registrations. 1,000 epochs are 4.4
days. In normal operation finality takes about two epochs, so every accepted registration is final long before Izar.
The price is a second date that operators must not miss.

**What happens to each validator.** The heart of the function treats a validator in one of two ways. Its index and its
balance stay.

```text
registered and finalized (EIP-8483)   not registered
-----------------------------------   ----------------------------------
pubkey = pq_data[:40]                 pubkey = keccak256(BLS key + 0x00)
                                               + 8 zero bytes
vrf_root = pq_data[40:]               vrf_root = keccak256(BLS key
                                               + 0x01) + 8 zero bytes
maximum balance = sweep threshold     maximum balance as before
exit dates kept                       exit_epoch = fork epoch
                                      withdrawable_epoch =
                                               fork epoch + 16,384
                                      -> no signature verifies
```

Read the right-hand column with care, because it contains most of the migration policy.

- **Exit at once, outside the churn.** An unregistered validator's exit epoch becomes the fork epoch. A validator is
  active only while the current epoch is below its exit epoch, so it is out of the active set from the first slot of
  Izar. Normally only a small amount of stake may leave per epoch (the churn limit, Chapter 15). This exit ignores the
  limit.
- **A long wait before the money moves.** The stake can be withdrawn only after
  `UNREGISTERED_VALIDATOR_WITHDRAWABILITY_DELAY = 2**14` epochs: 16,384 × 6.4 minutes ≈ 104,858 minutes, about 72.8
  days. During that time the stake stays locked and, in the words of the breakout call of 17 November, "theoretically
  slashable" for offences committed before the fork. The punishment would not be automatic. Izar accepts no slashing
  for messages that were signed before it. Evidence can still be collected, and a further hard fork, agreed by the
  community, could burn the stake.
- **A validator that is already leaving** and did not register gets the same delay, if it was not withdrawable before
  the fork. If its waiting time was longer, it stays longer.
- **Slashed validators keep their dates**, so that the slashing penalty is still applied before the withdrawal.
- **`0x00` validators are stuck.** They have no withdrawal address, so they cannot register and cannot be paid. After
  Izar the credentials cannot be changed any more. The specification says that the balance "remains locked". Whoever
  still has such a validator must change it to `0x01` before the fork.

**Consolidations are carried out at once.** Normally a consolidation waits until the source has left through the
churn. At Izar all waiting consolidations are done in one step, without churn: first those that were already pending,
in the order of their queue, then those that came through the registry. The target must be registered for itself and
must not be leaving. Only as much moves as fits below the target's sweep threshold, and the rest stays with the
source. This is the cheapest moment to merge validators, and Izar needs it: the more stake sits in few large
validators, the more stake the core holds (Section 31.6.6).

> **Example.** Alice has three validators of 2,048 ETH. She registers A with a sweep threshold of 5,000 ETH, and sends
> consolidations from B to A and from C to A. At Izar, B moves 2,048 ETH: A now has 4,096. Then C moves 5,000 - 4,096
> = 904 ETH, and 1,144 ETH stay with C. B and C are not registered, so they are exited. C's rest is withdrawable after
> 73 days. With a threshold of 8,192 ETH all 6,144 ETH would have moved.

**Deposits and withdrawals on the way.** Pending deposits name validators by their BLS key.

- A deposit for an existing validator is rewritten to its new key and arrives as a top-up.
- A deposit for a *new* validator keeps the BLS key. The validator is created after the fork, exited at once and
  refunded to its execution address after about 27 hours. With `0x00` credentials no validator is created and nothing
  is refunded.
- A deposit request in the last payload before Izar that names a BLS key is ignored, and its amount is not credited.
  Depositors should therefore stop some time before the fork.
- Pending partial withdrawals of unregistered validators are dropped. Their whole balance waits for the exit.

**Builders** follow softer rules. The latest registration of a builder counts, also when it is not finalized. Builders
that did not register can withdraw at the fork itself. Their pending payments are settled if they reached the payment
quorum and dropped otherwise.

**New voters and new proposers.** The function fills the first core: the 7,168 largest validators that are not
leaving, without the entry budget that slows the core down later. The same core serves the first two epochs. It draws
the orbits of both epochs, and it draws the proposers and the payload timeliness committees (PTC, Chapter 16) of both
epochs again. The old proposer list was computed two epochs ahead from all validators, so some of its slots would have
belonged to validators that are now exited. The new draw has a price: a proposer of the first epoch learns its slot
only at the end of the epoch before, when its node runs the upgrade in advance on its current head. For the same
reason no proposer preferences are sent for this epoch. Its proposers build their own payloads or take bids that
builders send them directly.

> **Example.** Suppose 10 % of the validators do not register. They hold no slot after the fork, and finality is not
> at risk: the two-thirds threshold is computed over the core, and the core contains only registered validators that
> stay. Then, 16,384 epochs later, about 78,680 validators become withdrawable in the same epoch. At most 16
> withdrawals fit into one execution payload (`MAX_WITHDRAWALS_PER_PAYLOAD` since Capella), so the sweep needs at
> least 78,680 / 16 ≈ 4,918 payloads, about 16.4 hours, to pay them all. The arithmetic is ours.

Five details are still open on 28 December 2026.

- **The small fork is not specified.** The fork document has only the rule about finality, and the call gave neither a
  name nor an exact distance. On the execution side, EIP-8588 (EIPs pull request #13044, open) would close the two
  contracts: at a fixed time the execution layer calls each of them once with non-empty calldata, and from then on every
  registration reverts. Requests that are still in the queue at that moment are never read.
- **Late registration.** With consensus-specs #6104 an unregistered validator could register after Izar (Section
  41.4.6). The registry would then have to stay open, against the plan of the previous point.
- **Deposits on the way.** Two branches can process the same old deposit on different sides of the switch, and then give
  different validators the same index. Consensus-specs #6071 (open) lets the old rules decide in both cases: the BLS
  signature of the deposit is checked, and the new validator gets the legacy key of its BLS key.
- **Chains of consolidations.** If A merges into B and B into C, the result depends on the order. A pull request that
  followed such chains to their end was closed on 24 December (consensus-specs #6039).
- **A registered validator that breaks the rules before the fork.** It can request its exit after Izar and withdraw
  about 27 hours after it has left. The 73 days hold only for unregistered ones. A reviewer of EIP-8530 proposed the
  same delay for every validator (4 December 2026). The specification does not have it.

> **Design decision: exit unregistered validators at the fork, or keep them**
>
> - **The question.** What happens at the switch to a validator that has no post-quantum key? Debated at the breakout
>   call of 17 November 2026.
> - **The options.** (a) Exit it at the fork, outside the churn, with a long withdrawal delay. (b) Keep it in the
>   active set; it cannot sign, so it misses every duty and loses balance until it is ejected. (c) Activate the fork
>   only when two thirds of the validators have registered. (d) Activate it when a minimum amount of stake has
>   registered, as at the beacon chain's genesis.
> - **The choice and the reason.** (a). The draft "originally suggested requiring 2/3 of validators to have
>   registered", and participants argued that such coupling "could let laggards delay the transition"; one noted that
>   "at beacon chain launch, only a minimum stake threshold was required, not a fraction of all capital" (the genesis
>   rule was `MIN_GENESIS_ACTIVE_VALIDATOR_COUNT = 16,384`). The call leaned towards adding (d). The specification of
>   Izar has no such threshold. EIP-8530 leaves the matter to people: "Registration levels should be checked before
>   the fork is scheduled."
> - **If we had chosen differently.** With (b), silent validators would stay in the denominator of every quorum. If
>   more than one third of the stake failed to register, the chain would stop finalising until the inactivity leak of
>   Chapter 15 had drained them, and the network would carry the traffic of a non-finalising chain, with growing state
>   and longer sync, for that whole time. With PQ Orbit the danger is a core full of silent large validators. With
>   (c), a small group of slow or hostile operators could hold the switch hostage, which matters most in an emergency.
>   The cost of (a) is real too: an operator who misses the deadline by one day is exited, waits about 73 days for the
>   money, and must make a new deposit to validate again.
> - **Status.** (a) Scheduled for Izar (EIP-8530, `specs/izar/fork.md`). (c) and (d) are not part of the
>   specification.

> **Design decision: close the registry with a small fork before Izar**
>
> - **The question.** How do all branches of the chain agree on the keys at Izar, although owners may correct a
>   registration at any time? Decided on ACDC #194, 22 December 2026.
> - **The options.** (a) A small fork about 1,000 epochs before Izar, after which the consensus layer reads no more
>   registrations (Potuz). (b) A rule in Hegotá that follows the latest registration of every validator, so that
>   corrections stay possible until shortly before Izar. (c) Nothing: only the finality rule, with its trap.
> - **The choice and the reason.** (a). Francesco D'Amato preferred it slightly "because it doesn't do anything to
>   Hegota". Hegotá stays small and can ship earlier. The small fork itself has one line of logic. Ben Edgington
>   closed the question: "Just tell everybody you've got to be ready 4 days early" (01:16:35).
> - **If we had chosen differently.** With (b) there would be one date less. Ben Edgington named the danger of (a):
>   "the main hazard is about communications" (01:11:22). A node that is not upgraded before the small fork leaves the
>   chain four days before Izar, although its operator may believe that there is still time. Mikhail Kalinin found
>   that the extra fork "seems really an overkill", because the problem is small (01:12:39). With (c) an owner who
>   corrects a mistake in the last hours could lose the registration and with it the validator.
> - **Status.** Agreed on the call; no specification and no name yet.

### 41.5.2 What the network does at the fork epoch

Every consensus fork changes the **fork digest**, the 4-byte value that names the fork in every gossip topic. The
Altair networking specification states the rule that all later forks repeat: "for a smooth transition a node must
temporarily subscribe to both the old and new topics". A node subscribes to the post-fork topics in advance, messages
"SHOULD NOT be re-broadcast from one fork to the other", and "Two epochs after the fork, pre-fork topics SHOULD be
unsubscribed from".

For most forks the topic set before and after is nearly the same. For Izar it is not. Table 41.2 shows the change. Its
last column shows what the two designs with aggregation would do; they are candidates for a later fork and not
scheduled.

Table 41.2 - Gossip topics before and after Izar (`specs/izar/p2p-interface.md`, 23 December 2026; last column from
the drafts on the `pq` branch)

| Topic family | Before (Gloas and Heze, BLS) | After Izar (PQ Orbit) | With aggregation, not scheduled |
|---|---|---|---|
| Single attestations | `beacon_attestation_{subnet_id}`, 64 subnets, 240 B messages | only `beacon_attestation_0`, joined by every node; 256 messages of 2,408 B per slot | PQ-Gasper: 16 subnets, all validators; PQ-DC: `head_vote` and 16 subnets |
| Aggregates | `beacon_aggregate_and_proof`, BLS, a few hundred bytes | removed | PQ-Gasper: same name, one proof per message, about 252 KiB for 1,300 votes |
| Sync committee | `sync_committee_{subnet_id}`, contributions | removed | removed |
| Voluntary exits | `voluntary_exit` | removed: a validator exits by a withdrawal request from its execution address (EIP-7002) | removed; exits become a request of their own (EIP-8531) |
| BLS-to-execution changes | `bls_to_execution_change` | removed | removed |
| Attester slashings | topic exists, every message is ignored (EIP-8560, from 7 January 2027) | accepted again, with leanXMSS signatures | accepted |
| Payload timeliness votes | 512 members per slot, BLS | 32 members, 2,314 B each | PQ-Gasper: 32 members too |

The other topics keep their names, and their messages carry leanXMSS signatures. The largest change for a home node is
the first row: today it joins two attestation subnets, after Izar every node receives every vote (Section 31.6.4).

Four more things change at the edges of the network.

- **Metadata and node record.** The field `syncnets` disappears from the node record (ENR) and from the `MetaData`. A
  new request, `GetMetaData` v4 (`/eth2/beacon_chain/req/metadata/4/`), returns the shorter form. In `attnets` a node
  sets only bit 0.
- **The last old head.** At the first slot of Izar the head is still a block from before the fork, and its state
  contains BLS keys. A node cannot check the new messages with it. It therefore processes this state across the
  upgrade once, keeps the result, and validates gossip against it until the first Izar block arrives. Messages that
  arrive early may wait in a queue.
- **Votes that die.** "After the upgrade, no attestation whose target is before the upgrade epoch is included in a
  block." Votes of the last old epoch that are not in a block by then are lost. Normally this does no harm: at the end
  of an epoch, more than two thirds of its votes are already in blocks.
- **Old signatures.** A node that joins later downloads blocks from before Izar too. The new state has no BLS keys any
  more. Blocks are still safe, because each one is named by the hash in its child. For the separate payload envelopes
  (Chapter 16) the specification says that "their signatures are not verified".

During the two epochs of double subscription, a node is in both meshes. The cost of this overlap is small for an
unusual reason: the two sets of topics are almost never busy at the same time. Before the fork the post-fork topics
are empty, because no post-quantum message is valid yet. After the fork the pre-fork topics carry only late messages
from the last pre-fork slots, because no BLS signature is valid any more. The network does not carry two loads at
once; it carries one load, then the other.

This is the point where the transport and the consensus differ most. Two transports can coexist for years because each
connection chooses. Two signature schemes for the same validator set cannot coexist in consensus, because one rule
must decide for all nodes whether a block is valid.

### 41.5.3 Could validators sign twice for a while?

The natural alternative to an atomic switch is a period of **dual signing**: every validator message carries a BLS
signature and a leanXMSS signature, and the chain accepts a message only if both verify. This is the consensus version
of hybrid key exchange, and hybrid key exchange worked well. Why does no draft propose it?

Do the arithmetic. Dual signing adds one leanXMSS signature to each vote of a slot:

```text
all validators vote:  24,600 × 2,264 B = 55,694,400 B ≈ 55.7 MB per slot
with PQ Orbit:           256 × 2,264 B =    579,584 B ≈ 0.58 MB per slot
today's total:        about 5.9 MB per slot (Chapter 31)
```

With all validators, dual signing would carry the full post-quantum load *plus* today's load. With PQ Orbit the bytes
would be affordable. The deeper reason holds in both cases. Hybrid key exchange is useful because recording is a
threat *today*: a session made now must stay secret after Q-day. A signature has no such property. Forgery needs the
quantum computer at the time of the attack; a BLS signature made today proves nothing in 2030 that anyone needs. Until
Q-day the BLS half suffices; after Q-day the BLS half is worthless.

One argument for two signatures remains: a mistake in the new scheme. If leanXMSS or its code has a hole, the BLS
signature would still protect the chain until Q-day. The plan answers this with audits and with a scheme that rests
only on a hash function (Chapter 26).

> **Design decision: an atomic switch, not dual signatures**
>
> - **The question.** Should validators move from BLS to leanXMSS at one epoch, or sign with both schemes during a
>   transition period?
> - **The options.** (a) Atomic switch at the fork epoch, keys registered in advance. (b) Dual signatures for a
>   period, then leanXMSS only. (c) Ephemeral BLS keys certified by a post-quantum signature, kept as the normal mode
>   (an idea of Potuz in June 2026: derive a BLS key per epoch, announce it with a post-quantum signature, and keep
>   BLS aggregation).
> - **The choice and the reason.** (a). No source argues for (b). It would need BLS aggregation and the post-quantum
>   votes at the same time, so every message type, topic and block field would exist twice, for a protection that is
>   needed only if leanXMSS itself fails. Option (c) would keep cheap aggregation and remove the aggregator role.
>   Justin Drake objected in May 2026 that ephemeral keys interfere with slashing and that "re-registration ... every
>   few minutes would be expensive".
> - **If we had chosen differently.** With (b), the overlap would be a soft test: the chain could measure post-quantum
>   votes on mainnet while BLS still decides. A cheaper way to get the same evidence is a large devnet. With (c), the
>   protocol would rest on BLS during every epoch, so a fast quantum computer that breaks a key within an epoch would
>   defeat it; Drake called ephemeral keys "on somewhat shaky foundations" for this reason.
> - **Status.** (a) Scheduled for Izar. (b) Not proposed. (c) Idea (Discord, June 2026).

### 41.5.4 Two chains instead of one?

There is one more way to change a consensus engine: build a new one next to the old one and move the passengers
across. Ethereum has done it once. The beacon chain started on 1 December 2020 as a separate network with its own
validators and no user transactions. On 15 September 2022, at the Merge, the proof-of-work chain's execution layer
joined it, and proof of work stopped. For about 21 months two networks ran side by side, and the switch itself was one
event, triggered by a total-difficulty threshold (Chapter 13).

The lean consensus programme was, in its first form, a plan of this kind: a clean-slate chain, tested in its own
devnets, that a later "bigger lean consensus fork" would put in place of the beacon chain. That transition was never
specified. In its specification of 2 September 2026, the lean chain has a fixed validator registry at genesis, no
deposits, no execution payload and no rewards. Moving 786,795 validators, their balances and the execution layer onto
it would have needed a design that nobody wrote. By November 2026 the mainnet plan had turned to the beacon chain
itself, and the lean pieces moved across instead of the passengers: leanXMSS, leanVM and the aggregator role (Chapter
25 tells that story and its decision).

> **Design decision: change the beacon chain in place, or start a second chain and merge**
>
> - **The question.** Should the post-quantum consensus run first as a separate network that later takes over, as the
>   beacon chain did before the Merge, or should the existing chain change at a fork?
> - **The options.** (a) A parallel chain with its own validators, later merged (the beacon chain in 2020-2022; the
>   first form of the lean consensus plan). (b) In-place forks of the beacon chain (the staged plan of this chapter).
> - **The choice and the reason.** (b). The urgency argument of Chapter 25 favours the smallest change, and an
>   in-place fork keeps validator indices, balances, withdrawal addresses and the execution layer untouched.
> - **If we had chosen differently.** With (a), the new chain could be run and attacked on real stake for months
>   before it carried any value, as the beacon chain was; this is a strong advantage, and the Merge showed it works.
>   But the validators of a parallel chain must deposit new stake or move stake across a bridge that is itself
>   authenticated by the old cryptography, and the network must carry two consensus protocols, two sets of gossip
>   topics and two sync processes for the whole period. For the post-quantum case the time is also wrong: the Merge
>   took 21 months after the beacon chain's genesis, while the developers hope for Izar in the first half of 2027.
> - **Status.** (a) Abandoned as the mainnet path in 2026 (lean consensus stays a research testbed, specification
>   frozen since 2026-09-02; its repository, leanSpec, was archived on 29 November 2026 in favour of EthLib). (b)
>   Scheduled: Hegotá and Izar.

## 41.6 Accounts and data: migrations without a deadline

Validators can be migrated by a fork because every one of them runs software that the fork changes. Accounts and
blobs cannot. Their migration has the opposite shape: the fork only *offers* the new form, both forms live side by
side for years, and the network carries the cost of the overlap. Chapters 39 and 40 describe the mechanisms; here we
need only their order and what they cost in transit.

**Accounts.** The vehicle is account abstraction: frame transactions (EIP-8141, Scheduled for Hegotá) let an account
define its own validation, so that it can change its signature scheme without another fork. The post-quantum scheme
for accounts is leanSPHINCS, a stateless hash-based signature of 6,772 bytes (Section 26.11.2). A protocol verifier
checks it for 23,500 gas per signature (Chapter 39).

A new kind of account is only half of the migration. Today an account of a user is controlled by its ECDSA key for
ever, even after EIP-7702. So the fork must also offer a way to turn this key off without changing the address. Since
ACDE #251 (17 December 2026) the pieces are Scheduled for Hegotá:

- **Turn the key off.** An account without code uses the default code of EIP-8141: one operation installs a
  leanSPHINCS key (**set-key**), another hands the account to a wallet contract. An account that already delegates to
  a wallet contract uses the instruction `SETSELFDELEGATE` of EIP-7851. Both write a marker into the account's code.
  From then on the protocol accepts no ECDSA signature for this account.
- **Turn the key off inside contracts.** Many contracts check signatures themselves with the precompile `ecRecover`,
  and they would still accept the old key. EIP-8151 changes the precompile: it returns nothing for an account whose
  code is anything but empty or a delegation of EIP-7702. A retired account is such an account.

The second piece is the painful one. It closes a real hole: of 406 tokens that accept signed permits, 359 also accept
one from an account that already has code (Vansh Sahay, 6 December). But it breaks applications that know no other
check. On ACDE #250 Carlos Pérez warned of "thousands and thousands of ETH that will be locked in contracts". Still,
the next call, ACDE #251, scheduled the EIP. Ansgar Dietrichs said that "by its nature, it is necessary for any
post-quantum migration, but it does have slight potential for disruptions" (00:42:52), and asked application
developers to look at this EIP first. Section 39.3.4 follows one account through the whole path, with the gas costs,
and lists the drafts that repair the broken cases.

> **Design decision: how an account retires its ECDSA key in Hegotá**
>
> - **The question.** Which mechanism lets an existing account (an EOA) switch its authority from ECDSA to a
>   post-quantum key? Open at ACDE #250 (3 December 2026), decided on ACDE #251 (17 December).
> - **The options.** (a) `SETCODEFROM` (EIP-8298): the account copies the code of a contract. (b) Set-key: the
>   protocol's default code authenticates the account with a stored key. (c) EIP-7851: an account that delegates to a
>   contract deactivates its ECDSA key. Each can be combined with (d), EIP-8151, which stops `ecRecover` from
>   accepting the old key.
> - **The choice and the reason.** (b), (c) and (d). Together they cover accounts without code, accounts with a wallet
>   contract, and the old key inside contracts. Pérez, a co-author of EIP-8298, called set-key "the simplest thing on
>   the table, and the fastest to implement and ship inside frames". EIP-7851 had been declined in November and came
>   back: "We've since reverted course and want to go back to this, setSelfdelegate" (Ansgar Dietrichs, ACDE #251,
>   00:41:11 and after). Ben Adams, the champion of the competing EIP, supported it. (a) was declined. Pérez had
>   written that it "reaches the EVM, the block format, sync and code storage".
> - **If we had chosen differently.** (a) would have made code reuse cheap for everybody: 95.5 % of the contracts
>   created in one year are exact copies (Pérez). But a peer that serves state would have to serve copied code too, so
>   snap sync would change as well. Without (d) the migration would stop at the border of the contracts, and a stolen
>   ECDSA key would still move most permit tokens.
> - **Status.** EIP-8141, EIP-7851 and EIP-8151 Scheduled for Hegotá; the update of the fork's list (EIPs pull request
>   #12989) is open. EIP-8298 declined for Hegotá.

The transition state of accounts has a surprising property: it is cheap for the network and expensive for blocks.
Without aggregation, each post-quantum transaction carries its own signature. Kiraly's simulations (ethresear.ch
26263, 18 November 2026) find that at 15 transactions per second a non-builder node uploads about 1 Mbit/s, which fits
today's network. They were made with the 7,740-byte signatures of that month; today's signature is an eighth smaller.
But a plain transfer costs about 345,000 gas, almost all of it for the bytes of the signature. A block of 200 million
gas holds about 580 of them, a block of 60 million gas about 174 (Section 39.4.3). The end state reverses this. With
in-mempool aggregation (EIP-8288, in no fork yet), signatures leave the block and a recursive proof replaces them. But
nodes that push proofs to 6 peers upload 11 to 13 Mbit/s without pause, whatever the load, and more with the larger
proofs of December (Section 39.6.1). The transition state costs block space; the end state costs bandwidth.

**Data.** Post-quantum blobs (EIP-8479, a draft of October 2026 with a new text of 8 December) replace each 48-byte
KZG cell proof by a 224-byte Merkle path and add a proof of correct encoding. They depend on both earlier steps: blob
transactions become frame transactions, and the encoding proof is folded into the block proof of EIP-8288. Until then,
the pqai27 plan relies on a fallback: "while blobs are not post-quantum, rollups can fall back to calldata, and
today's blob throughput fits into regular blocks, albeit at higher inclusion cost." Potuz suggests a second fallback
for optimistic rollups: publish hash commitments, such as Merkle roots, next to their blobs.

**Two layers, two speeds.** Usually the execution layer and the consensus layer upgrade together in one fork, and each
carries what is ready. The dependency graph of Figure 41.1 has no arrow from consensus to accounts, so the two halves
of the post-quantum migration can go at different speeds. The pqai27 post drew this conclusion in November 2026:
without the inclusion lists (FOCIL, EIP-7805), "none of these changes depend on the CL, so the EL can ship them on its
own as soon as they are ready, without waiting for pq consensus".

This is what happened. After the statements about elliptic curves of 2 to 3 December (Section 25.9.3), FOCIL's champions
withdrew it, and ACDC #193 declined it for Hegotá on 10 December. Hegotá became a small fork with two tasks: accounts
for users, and the registry for validators. The switch of the consensus layer follows in Izar, which needs no new kind
of request from the execution side. The price is censorship resistance: inclusion lists wait for a later fork. The
decision box is in Section 25.10.2.

## 41.7 What the network carries only during the transition

Some objects exist only between a "before" and an "after". They are easy to forget in a design, and each needs
limits, validation rules and tests of its own. Table 41.3 collects them.

Table 41.3 - Transitional traffic and state

| Object | When it exists | Size or load | What limits it |
|---|---|---|---|
| Registration requests (EIP-8483) | from the deployment of the contract to the small fork before Izar | 2,394 B of calldata; 150 B in the execution payload | gas; 1,024 per payload once Hegotá reads them; no fee |
| `validator_pq_registrations` in the state | Hegotá to Izar | about 83 MB for 786,795 validators | one entry per validator |
| No attester slashings (EIP-8560) | 7 January 2027 to Izar | nothing to carry: blocks may not contain them, the topic ignores them | ends at `IZAR_FORK_EPOCH` |
| Double gossip subscription | about two epochs around each fork | two meshes, one busy at a time | the "two epochs" rule |
| Classical and hybrid handshakes | until clients refuse the classical form | about 2.3 kB extra per hybrid handshake | negotiation; open downgrade risk |
| Records of two identity schemes | until the old scheme is refused | a post-quantum record does not fit 300 B | ENR rules; no design yet |
| Few voters and unaggregated votes (PQ Orbit) | Izar until a fork with aggregation, if one comes | 616,448 B of votes per slot; at most 8,192 voters per epoch | the size of core and orbit |
| Unaggregated post-quantum transaction signatures | Hegotá until EIP-8288 | 6,772 B each; about 580 transfers per block of 200M gas | gas; mempool size rules |
| Rollup data in calldata instead of blobs | until post-quantum blobs | today's blob volume in ordinary blocks | gas |
| Exit wave of unregistered validators | Izar plus 2¹⁴ epochs | 16 withdrawals per payload | the withdrawal sweep |
| Legacy deposits and their refunds | deposits made before Izar | normal deposit traffic | exit at once, refund after about 27 hours (Section 41.5.1) |

Three rows carry a lesson. The handshake row and the identity row end only when clients *refuse* the old form, and
refusing is a coordination step without a fork to force it. The exit-wave row shows that a transition can leave a tail
that lasts months after the fork. And the row of PQ Orbit has no fixed end: a temporary design stays until something
better is ready (Section 31.6.6).

## 41.8 When things go wrong

### 41.8.1 A quantum computer arrives before the switch

Suppose a cryptographically relevant quantum computer (CRQC) appears while the beacon chain still uses BLS. Every
validator's BLS public key is in the beacon state, so an attacker who can run Shor's algorithm (Chapter 25) can
compute any validator's secret key. With the keys of enough stake, the attacker can sign conflicting votes and break
finality. The withdrawal key of a `0x00` validator is hidden behind a hash, but EIP-8433 notes that the conversion
message `BLSToExecutionChange` itself "reveals the withdrawal public key", so an attacker can race any owner who tries
to convert after Q-day.

**One key could have been enough.** Until 7 January 2027 a much cheaper attack exists. An attester slashing proves with
two aggregate signatures that a group of validators voted twice. BLS signatures add up, and so do the keys. The attacker
takes a list of up to 131,072 validators, the largest number that fits into one attestation, and adds their public keys.
The sum is one public key. Whoever breaks this single key can sign two conflicting votes for the whole list and have all
its validators slashed. If more than a third of the stake is slashed, finality stops. **EIP-8560** closes this path in
the simplest way: from epoch 501,248 until Izar, no block may contain an attester slashing, and nodes ignore them on
gossip (Scheduled at ACDC #194; a soft fork, Section 15.3.3). Nico Flaig gave the reason on ACDE #251: "you could slash
131K validators in a single slashing" (00:14:48). Izar switches the slashings on again, because a leanXMSS key cannot be
combined with others.

The pause has a price. In these months a validator that votes twice is not punished by the protocol. The offence stays
provable, because its signatures can be kept, but a punishment would need a special fork. Finality is safe because
reverting a final block costs a third of the stake (Chapter 15). Until Izar this rests on such a social decision. The
core developers accepted this for a limited time. Proposer slashings remain active, since each concerns only one
validator.

**The registry decides how much is lost.** Keys registered while the old cryptography was safe stay valid: a leanXMSS
key does not become weak because BLS does. But a later request from the withdrawal address *overwrites* a
registration. A withdrawal address is often an ECDSA account, and its public key is exposed as soon as it has sent a
transaction. So after Q-day an attacker who recovers such an account's key can replace the validator's post-quantum
key with their own, and take over its duties at the switch. The proof of possession does not help here, because the
attacker holds the secret of their own new key. The EIP discusses this case. Under "Compromised withdrawal address" it
says that overwriting "gives no new power to an attacker who controls the withdrawal address, since that attacker can
already withdraw the entire stake", and that "Owners SHOULD check their registered material before the migration
fork".

Two rules limit the time for such an attack. The small fork closes the registry about four days before Izar, so the
last overwrites are visible before the switch. And if the danger appears suddenly, the small fork could come earlier
than planned. The EIP provides for this: "The future fork MAY decide to ignore requests processed after a certain
point, for example to stop a withdrawal address that is compromised late from replacing the material." Each entry in
the beacon state carries the slot of its processing, so a fork can skip entries that are too new.

**The emergency is already the plan.** In December 2026 this scenario took a second form (Section 25.9.3). The threat
discussed was no longer only a quantum computer but a classical attack on elliptic curves, announced on 3 December and
not published. Justin Drake wrote that BLS12-381, the curve of today's validator signatures, is "even more exposed" than
secp256k1. Ethereum's answer was to shorten the planned migration instead of starting another one. Hegotá was cut to
accounts and the registry, EIP-8560 got a date of its own, 19 days before Glamsterdam, and Izar took the design that
does not have to wait for a proof system. PQ Orbit is thus the "emergency path" that became the normal one. Potuz had
argued for exactly this in November: "our emergency path should be the normal path".

**Accounts** need another preparation, because no fork can migrate them. EIP-8425 ("secp256k1 Retirement and Account
Recovery", a Draft, first called "Quantum Freeze and Account Recovery") prepares the rules in advance. From
`SECP256K1_RETIREMENT_TIME` on, clients reject transactions with ECDSA signatures and remove the `ecRecover`
precompile. An owner who did not migrate in time can still recover: a `RECOVER` frame of 222,728 bytes proves with a
STARK that its sender knows the seed phrase behind the key. The check costs 2,000,000 gas. A paper of November 2026
(Jin et al., arXiv 2611.25663) measures what such recovery would cost. Its seed proof is about 190 KB and verifies in
38 ms. In the authors' simulation, 4.45 million accounts need 235 days to recover after ECDSA is retired, against 29.4
days if all enrol a post-quantum key before. A recovery registry, ERC-8810 (proposed on 5 December 2026), is already
deployed on mainnet, but no fork reads it. EIP-8425 continues Vitalik Buterin's 2024 proposal of an emergency hard
fork, which would also revert the blocks after large-scale theft became clear.

For the transport, a CRQC breaks impersonation at once and confidentiality only for sessions that were recorded
without a hybrid key exchange.

> **Design decision: one path for normal and emergency, or two**
>
> - **The question.** Should Ethereum prepare a special emergency fork for an early quantum computer, and a separate,
>   slower, better design for the planned migration?
> - **The options.** (a) Two paths: a minimal emergency fork kept ready, and a full planned migration. (b) One path:
>   the planned migration *is* the minimal fork, shipped as soon as possible. (c) Emergency rules only (retirement of
>   the old scheme and recovery), migration when needed.
> - **The choice and the reason.** (b), argued by Potuz ("There were some discussions about having an emergency path
>   and a normal path. I believe this was misguided"). The choice of PQ Orbit on 22 December 2026 follows this idea to
>   its end: the first fork contains nothing that would delay it, also no aggregation. For accounts, (c) is kept as
>   insurance (EIP-8425), because no fork can migrate them.
> - **If we had chosen differently.** With (a), the emergency fork would be a specification that no client runs and no
>   network has tested; it would be least ready exactly when it is needed, and two designs would compete for the same
>   developers. With (c) for validators, a quantum computer would find every BLS key exposed and the registry empty,
>   and authentication of new keys would then need proofs of seed knowledge for 786,795 validators at once. The cost
>   of (b) is that the first post-quantum consensus is a reduced one: less stake behind finality, no light clients, no
>   short slots, and a design that its own authors want to replace later.
> - **Status.** (b) Scheduled: Hegotá, then Izar with PQ Orbit. EIP-8560 Scheduled for 7 January 2027. EIP-8425
>   Specified (Draft), in no fork.

### 41.8.2 A hash function is weakened

Grover's algorithm only halves the security of a hash (Chapter 25), so the danger is not the quantum computer but
classical cryptanalysis, as with Poseidon2 in 2026. In this plan two things depend on the hash: the keys of the
validators, and the commitments of accounts and data. If proofs aggregate the votes later, the proof system is the
third. If the hash inside leanXMSS is weakened *before* the switch, validators re-register (Section 41.4.4) and the
switch waits for them. If it is weakened *after* the switch, the chain is in the position that BLS is in today, with
less time: a new registry, a new signature switch, and new message sizes, which are constants in the gossip validation
rules and so need a fork. A hash identifier per key or keys for several hashes, the two options of Section 41.4.4,
would make this a smaller step. A proof system can change its hash in a fork without new keys, as leanVM did twice in
2026, because proofs are not stored keys.

### 41.8.3 Validators fail to register

Three groups are at risk. First, the about 9,200 validators that still had `0x00` credentials in August 2026
(EIP-8433), about 1.2 % of 786,795. EIP-8483 cannot register them, because they have no withdrawal address, and at
Izar their balances are locked. EIP-8433 counts "several hundred" that have not attested for over six months, probably
with lost keys. Potuz writes that such validators "will be deprecated and their funds likely burnt", and that
"Discussions about saving those funds should start urgently in the community." EIP-8365 (Scheduled for Hegotá) stops
new `0x00` validators, and EIP-8433 (a Draft) proposes to exit the existing ones before the switch. Second, validators
behind staking contracts, whose withdrawal address is a contract that must be upgraded before it can send a
registration. Third, operators who are late, or who miss that the registry closes four days before Izar; for them the
fork rule of Section 41.5.1 applies. Distributed validators belong to the second or third group if their key
generation takes longer than the window between the contract's deployment and the fork (Section 41.4.3). The same
danger exists for an operator who wants full keys for thousands of validators and starts late (Section 41.4.5).

The design limits the damage to the network. Unregistered validators leave the active set at the fork, so finality
does not depend on them. But if many large validators are missing, the core contains less stake, and an attack on
finality becomes cheaper. The specification has no lower limit; the number of registrations must be checked before the
date is fixed. Everything else falls on the owners, not on the chain.

### 41.8.4 The new votes do not fit the slot

In November 2026 this was the main risk: that the votes of all validators, their proofs and the aggregation do not fit
into a 12-second slot on real networks (Chapter 31). PQ Orbit removes most of it. The burst falls from 59.2 MB to 0.62
MB per slot, and no proof has to be ready in time.

What remains is the block. After missed slots a block can carry up to 1,024 signatures, 2,318,336 bytes, besides its
other content, and it must reach the voters within 3 seconds. In Kiraly's simulation plain gossipsub did not deliver
even normal blocks of PQ Orbit in time to the slowest home nodes (Section 31.6.4). ACDC #194 made no new network
protocol a condition for Izar. The fallbacks are to change a number, for example the limit of signatures per block, or
to add one of the better broadcast protocols of Chapters 33 to 35. Both can be decided late, because neither touches
the keys or the votes. The devnets decide. The first, orb-devnet-0, has run since 17 December 2026, with PQ Orbit from
its first slot. On 23 December it had 45,116 active validators on about 40 to 53 nodes, and all of the 98 epochs
before had been finalized (its public explorer, 14:40 UTC). So the rules work. But the nodes are servers, and no
delivery times are published, so the devnet does not show that home links can carry the blocks. The next one,
orb-devnet-1, shall switch to PQ Orbit at Izar and so test the switch itself.

The old risk returns with aggregation. A fork that lets every validator vote again needs a proof system that is fast
and audited. The statements about its date differ widely (Section 27.8); the plan of the EF's post-quantum team says
the end of July 2027. That is why the switch no longer waits for it.

## 41.9 The plan in one table

Table 41.4 gathers every mechanism of the migration, what replaces it, the fork or non-fork path that brings the
replacement, and its status on 23 December 2026. Neither Hegotá nor Izar has a date. The plan of the EF's post-quantum
team, a review draft of 23 December, aims at the first quarter of 2027 for Hegotá and at the first or second for Izar.
For the time after Izar it names only "a later fork", which waits for leanVM. No fork after Izar has a list of
contents.

Table 41.4 - Mechanisms, replacements and paths (23 December 2026)

| Mechanism | Replaced by | Fork or non-fork path | Status |
|---|---|---|---|
| libp2p TLS key exchange (QUIC) | hybrid X25519MLKEM768 | no fork; library defaults (go-libp2p; rust-libp2p since July 2026) | Mainnet, where both peers support it |
| libp2p Noise key exchange (TCP) | `/noise-mlkem768-hfs/0.1.0`, negotiated beside `/noise`; or the end of the TCP stack | no fork; client releases | Proposed; QUIC mandatory from Glamsterdam |
| RLPx handshake | KEM-based handshake, or QUIC with TLS (network-specs PR #340) | no fork; all execution clients | Proposed |
| Node identity, discv4/discv5, ENR | hashed IDs of KEM or ML-DSA keys; new identity scheme; topic discovery | no fork; "implementation consensus" | Idea for discv5 and the ENR; Proposed for libp2p and RLPx |
| Gossipsub and its transports | ethp2p, beside gossipsub at first | no fork; strawmap "p2p unification" in L* | Devnet (two lean clients as an extra transport, July 2026) |
| Attester slashings with BLS | nothing until Izar; then slashings with leanXMSS | off from epoch 501,248 to Izar (EIP-8560) | Scheduled for 7 January 2027 |
| BLS validator keys | leanXMSS key and VRF root, registered in advance | Hegotá reads the registry (EIP-8483); a small fork closes it | Scheduled; contract not deployed, leanXMSS under audit |
| BLS signatures of validators and builders | leanXMSS signatures | Izar (EIP-8530) | Scheduled |
| Aggregated votes of all validators | votes of at most 8,192 validators per epoch, not aggregated | Izar (PQ Orbit, EIP-8558) | Scheduled (22 December 2026) |
| Votes of PQ Orbit | votes of all validators again, compressed by proofs (PQ-Gasper) or split into two kinds (PQ-DC) | a fork after Izar | Specified (branch `pq`), in no fork |
| BLS RANDAO reveal | secret from a committed Merkle tree, one per slot | Izar (EIP-8530) | Scheduled |
| Aggregator role | removed; with aggregation, 4 sampled per committee (PQ-Gasper) | Izar removes it | Scheduled (removal) |
| Sync committees, light-client protocol | removed; EIP-8576 proposes a successor | Izar (EIP-8390) | Scheduled (removal) |
| CL voluntary exits, BLS-to-execution changes | full withdrawal requests from the execution address (EIP-7002); topics removed; a signed exit request may follow | Izar (EIP-8530) | Scheduled (removal) |
| Maximum effective balance 2,048 ETH | 8,192 ETH, chosen per validator (EIP-8561, EIP-8148) | Izar | Scheduled |
| `0x00` withdrawal credentials | no new ones (EIP-8365); retirement (EIP-8433); locked at Izar | Hegotá for the first; no fork for the second | Scheduled (EIP-8365); Draft (EIP-8433) |
| BLS deposits | unsigned deposits with a leanXMSS key; later a new contract with a proof (EIP-8394) | Izar; the new contract in no fork | Scheduled; Draft (EIP-8394) |
| ECDSA accounts | frame transactions with leanSPHINCS; set-key in EIP-8141, EIP-7851 and EIP-8151 retire the old key | Hegotá offers; each user migrates outside forks | Scheduled |
| Signatures inside blocks | in-mempool recursive proofs (EIP-8288), carried by `eth/74` (EIP-8512) and `eth/75` (EIP-8437) | no fork chosen | Specified (Draft) |
| KZG blob commitments | Merkle commitments and a LeanDA proof (EIP-8479) | no fork chosen; planned for a later fork, after leanVM; calldata as fallback | Specified (Draft) |
| Emergency for accounts | retirement of secp256k1 and seed-proof recovery (EIP-8425) | a fork when triggered | Specified (Draft) |

Return to Bob. His node's QUIC connections may already be hybrid, without his knowledge. His validator needs one
action from the owner of its withdrawal address: a registration, made in the months between the deployment of the
contract and the small fork. After that, Izar changes his key at one epoch, or exits his validator if he forgot. With
32 ETH he will not be in the core. He keeps his node running, proposes a block now and then, and is drawn into the
orbit about once a day. His wallet needs his own action, on his own schedule, and no fork will take it for him.
Chapter 42 collects the decisions of this chapter with all the others, and Chapter 43 lists what is still open.

## Summary

- A post-quantum migration is a dependency graph, not a date: a piece can move only when what authenticates or
  supports it already exists, and every intermediate transition state must be safe and live.
- The transport needs no fork, because each connection negotiates its own handshake; hybrid key exchange arrived on
  consensus-layer QUIC connections through TLS library defaults, while Noise, RLPx and node identity still need
  client-wide agreement.
- Validator keys must be registered while BLS and ECDSA are still trusted. EIP-8483 (Scheduled for Hegotá) does this
  with execution layer triggered requests from the withdrawal address: a 40-byte leanXMSS key, 40 bytes for the VRF
  root, a sweep threshold and a 2,264-byte proof of possession. The contract checks the proof; the consensus layer
  checks the caller and stores 106 bytes per validator. Nobody checks the VRF root.
- A registration costs gas but no fee (decided on 22 December 2026). The queue is defended by time: whoever registers
  a month before the registry closes is safe even against a very rich attacker.
- The registry is cheap for the chain (about 2.6 hours of payloads at the cap, about 83 MB of state for today's
  validators); the slow part is people, staking contracts and key generation.
- A full leanXMSS key costs about 2^40 permutations, so an operator with many validators needs pruned keys or much
  machine time. Each validator and each network needs its own key and its own seed, the leaf of the proof of
  possession must never sign again, and the record of used leaves moves with the key.
- Izar is the one true flag day. Every validator whose registration is finalized takes its leanXMSS key and keeps its
  index. Every other validator is exited at once and can withdraw 2¹⁴ epochs (about 73 days) later. A small fork
  closes the registry about 1,000 epochs (4.4 days) before.
- The fork function also carries out all waiting consolidations, converts pending deposits, fills the first core and
  orbit and draws the proposers again. On the network, the topics for aggregates, sync committees, exits and
  credential changes disappear, and all votes move to one topic.
- Two signature schemes do not run side by side in consensus: a second signature would double every message type and
  protect against nothing that BLS alone does not already cover before Q-day.
- Accounts and blobs migrate on their own schedule; their transition state is cheap in bandwidth but expensive in
  block space, and their end state (mempool aggregation) reverses that trade. Hegotá offers the ways to retire an
  ECDSA key: set-key, EIP-7851 and EIP-8151.
- Between Glamsterdam and Izar, attester slashings are switched off, because one broken aggregate key could have
  slashed 131,072 validators. The price is that double votes go unpunished by the protocol in these months.
- In an early emergency, registrations made in time stay valid, but the overwrite rule makes ECDSA withdrawal
  addresses a weak point until the registry closes. The planned forks themselves are the emergency plan.

## Check yourself

1. Why can the beacon chain not learn validators' post-quantum keys at Izar itself?
2. A staking pool's withdrawal address is a contract that cannot call the EIP-8483 system contract. What happens to
   its validators at Izar if the contract is never upgraded?
3. Compute the minimum time to register 1,000,000 validators (a) after Hegotá, at the limit of EIP-8483, and (b)
   before Hegotá, if a block holds 200 registrations and nothing else.
4. At Izar, 40 % of the stake has not registered. Does the chain keep finalising? Would it under the rule "keep
   unregistered validators in the active set"? What has become weaker?
5. Why is hybrid key exchange worth its cost before Q-day, while dual BLS-plus-leanXMSS signatures are not?
6. In which two moments do the pre-fork and post-fork gossip topics carry traffic during the two-epoch overlap, and
   why does the overlap not double the load?
7. A cryptanalysis paper weakens the hash inside leanXMSS some months before Izar. What must validators and the chain
   do under EIP-8483, and what would option (c) of Section 41.4.4 have saved? What changes if the paper appears two
   days before Izar?
8. Explain why the transition state of post-quantum accounts costs block space and the end state costs bandwidth.
9. Under the Heze rules, which of these validators can register a post-quantum key at once: one with `0x00`
   credentials, one with `0x01` credentials, one with `0x02` credentials that has requested an exit, one with `0x02`
   credentials that is active? What must the others do?
10. Take the calldata of one EIP-8483 registration apart. How large would it be with 2,404-byte signatures, the size
    of November 2026, and what does that change for the whole validator set?
11. Mallory copies the calldata of Bob's registration and sends it from her own address. What does the contract do,
    what does the consensus layer do, and which bytes of the call could she change?
12. An operator tests a leanXMSS key on a testnet and then registers the same key on mainnet, both times with leaf 0.
    What is wrong, although each proof is valid only on its own chain?
13. Bob's registration was finalized a month before Izar. Ten minutes before Izar he notices a wrong VRF root and
    sends a correction, which is processed at once. What happens to his validator (a) if there were no small fork, and
    (b) with the small fork?
14. Alice owns validator X with 3,000 ETH, registered with a sweep threshold of 4,000 ETH, and validator Y with 2,048
    ETH. She registers a consolidation from Y to X. What are the balances after the upgrade, and when can she withdraw
    the rest of Y?

### Answers

1. The only authentication available at that moment is a signature with the old key. If the fork happens because old
   keys can be forged, such a signature proves nothing, so the binding must be made earlier, while the old
   cryptography is trusted.
2. No registration can be sent from its withdrawal address, so its validators take the legacy key, are exited at the
   fork, and become withdrawable 2¹⁴ epochs later; the sweep then pays the balances to the contract.
3. (a) 1,000,000 / 1,024 ≈ 977 payloads × 12 s ≈ 11,724 s, about 3.3 hours. (b) 1,000,000 / 200 = 5,000 blocks × 12 s
   = 60,000 s, about 16.7 hours.
4. Yes: the unregistered 40 % leave the active set at the fork, and the two thirds are computed over the core, which
   contains only registered validators. If they stayed active but silent, they would hold seats in the core. If more
   than one third of the core's stake were missing, finality would stop until the inactivity leak had reduced them.
   What is weaker is the security: less stake stands behind finality.
5. Recording is a threat now: a session made today must stay secret after Q-day, and only a key exchange made today
   can protect it. A forgery needs the quantum computer at attack time; before Q-day BLS alone suffices, after Q-day
   the BLS half is worthless.
6. Before the fork, only the old topics carry messages (no post-quantum message is valid yet); after the fork, only
   the new topics do (no BLS message is valid), apart from late messages. One set is busy at a time.
7. Validators must generate new keys and register again; the second request overwrites the first. If the new scheme
   has other sizes, new contracts must be deployed first. The switch waits or exits those who do not register. With
   keys for several hashes registered in advance, the fork could have used a second key, provided the new hash was
   among those chosen. Two days before Izar the registry is already closed, so no second registration is possible. The
   developers would have to move Izar, and open a registry again.
8. Without aggregation each transaction carries its 6,772-byte signature, which fits the network (about 1 Mbit/s at 15
   transactions per second) but fills blocks (about 580 transfers in a block of 200M gas). With EIP-8288 the
   signatures leave the block, but nodes push recursive proofs to their peers continuously, 11 to 13 Mbit/s with 6
   peers.
9. The `0x01` validator and the active `0x02` validator. The `0x00` validator has no withdrawal address; it first
   needs a `BLSToExecutionChange`. The exiting validator cannot register at all; it takes the legacy key at Izar,
   which does not matter for its duties, because it is leaving anyway. But it may have to wait longer for its money
   (Section 41.5.1).
10. 48 (BLS key) + 80 (`pq_data`) + 2 (sweep threshold) + 2,264 (proof) = 2,394 bytes, and 1.88 GB for 786,795
    validators. With 2,404-byte signatures it would be 2,534 bytes, or 1.99 GB. The difference of 140 bytes, 6 %,
    changes nothing: the signature is checked once and thrown away, and only 150 bytes per request reach the consensus
    layer.
11. The contract accepts the call, because the proof is valid. She pays the gas. The consensus layer ignores the
    record, because her address is not Bob's withdrawal address. She could change the last 40 bytes of `pq_data` and
    the sweep threshold, since the proof does not sign them. This does not help her for the same reason.
12. The two messages contain different chain IDs, so leaf 0 has signed two different messages, and both signatures are
    public. An attacker may be able to combine them and forge at leaf 0 (Section 26.2.3). A forged proof of possession
    lets the attacker register this key for a validator of their own. The operator should have used a separate key per
    network.
13. (a) Ten minutes are about 1.6 epochs, too short for finality. The correction has overwritten the old entry, and
    the new entry's slot is not finalized. So Bob has no valid registration: his validator gets the legacy key and is
    exited. (b) The registry closed 4.4 days earlier, so the correction is not read. The old registration counts, and
    his validator lives on, but with the wrong VRF root: it votes, but it can never propose a block.
14. X has room for 4,000 - 3,000 = 1,000 ETH. X ends with 4,000 ETH, and 1,048 ETH stay with Y. Y is not registered
    for itself, so it is exited at once, and the rest can be withdrawn 16,384 epochs, about 73 days, later.

## Terms introduced

- **Deposit front-running** - an attack on a staking pool: the attacker makes the first deposit for the pool's new
  key, with their own withdrawal address, so the pool's deposit becomes a top-up of the attacker's validator.
- **Dual signing** - signing each message with an old and a new scheme during a transition; not proposed for Ethereum
  consensus.
- **Execution layer triggered request** - an operation that a contract on the execution layer collects and the
  consensus layer processes from the execution payload; used for withdrawals, consolidations and EIP-8483
  registrations.
- **Flag day** - a single switch at which every participant changes to a new protocol at once.
- **Heze** - the consensus-layer half of the Hegotá fork; it holds EIP-8015, EIP-8365 and the EIP-8483 registrations.
- **Lead time** (of a registration) - how long before the registry closes a validator must register, so that an attack
  on the queue cannot delay it too long.
- **Legacy key** - in Izar, the 40-byte value derived from the BLS key that an unregistered validator receives as its
  key; no signature verifies against it.
- **Negotiation** - agreement between two peers, during connection setup, on a protocol version both support.
- **PQ fork** - the name that the drafts of 2026 used for the fork that switches validators from BLS to leanXMSS;
  since December 2026 this fork is Izar.
- **Preregistration** (EIP-8205) - announcing a new validator's key together with its withdrawal credentials before
  the deposit, so that nobody can use the key with other credentials; removed from Izar on 22 December 2026.
- **Staged migration** - a migration in several steps, each with its own fork or none, ordered by dependencies.
- **Sweep threshold** - the balance above which a validator's surplus is paid out automatically; carried by an
  EIP-8483 registration, and from Izar on also the largest balance that counts for the validator.
- **Transition state** - an intermediate state of a migration in which old and new mechanisms, or transitional
  objects, exist at the same time.
- **Validator key registry** - beacon-state storage of post-quantum public keys registered before the signature switch
  (EIP-8483: `validator_pq_registrations`).
- **VRF root** - the registered root of a Merkle tree of per-slot secrets that replaces the BLS RANDAO reveal.

## Sources and further reading

- Izar specification: <https://github.com/ethereum/consensus-specs/tree/master/specs/izar> (read at commit `b756863`, 28
  December 2026) - read `fork.md` first: which registrations count, exits, consolidations, deposits and builders; then
  `p2p-interface.md` for the topics and `validator.md` for the duties and the leaf record.
- EIP-8483, "Post-Quantum Material Registration" (Draft, read as of 26 December 2026;
  <https://eips.ethereum.org/EIPS/eip-8483>; discussion
  <https://ethereum-magicians.org/t/eip-8483-post-quantum-material-registration/30186>) - the contracts, the proof of
  possession, the calldata layout, the rules for leaves, the gas figures and the analysis of attacks on the queue.
  EIP-8588, which closes the contracts: <https://github.com/ethereum/EIPs/pull/13044> (open).
- Heze specification: <https://github.com/ethereum/consensus-specs/tree/master/specs/heze> (same commit),
  `beacon-chain.md` - the checks of the consensus layer, the 106-byte entry, consolidations.
- M. Silva, "Cutting in line: how much does EIP-8483's registration fee buy?" (21 December 2026):
  <https://ethresear.ch/t/26494> - the lead times with and without a fee.
- EIP-8560 (attester slashings switched off from 7 January 2027 to Izar): <https://eips.ethereum.org/EIPS/eip-8560>.
- leanXMSS, <https://github.com/ethereum/lean-xmss-specs> (commit `d0c79c5`, 22 December 2026) - the scheme that the
  contract verifies, the rule of one key per seed, and pruned keys. leanSPHINCS:
  <https://github.com/ethereum/lean-sphincs-specs> (commit `c0a5af0`).
- EIP-8394, "Post-Quantum-Ready Deposit Contract" (Draft): <https://ethereum-magicians.org/t/pq-deposit/30728>, with
  the open revision <https://github.com/ethereum/EIPs/pull/12968>. EIP-8559, "leanXMSS Signing Protection Interchange"
  (Draft): <https://ethereum-magicians.org/t/leanxmss-signing-protection-interchange/30778>. ERC-8570, "leanXMSS Leaf
  Management": <https://ethereum-magicians.org/t/erc-8570-leanxmss-leaf-management-2401/30878>.
- EIP-8530, "Post-Quantum Consensus Signatures" (Draft): <https://eips.ethereum.org/EIPS/eip-8530>; discussion
  <https://ethereum-magicians.org/t/30592> - the signature part of Izar and the review questions on the fork boundary
  and the withdrawal delay. Its text is older than the Izar specification; the open pull request
  <https://github.com/ethereum/EIPs/pull/13019> aligns it.
- EIP-8531, EL-triggered voluntary exits (on the `pq` branch, not in Izar): <https://ethereum-magicians.org/t/30603>.
  ERC-8517 (seed derivation): <https://ethereum-magicians.org/t/30516>. ERC-8519 (keystore):
  <https://ethereum-magicians.org/t/30525>.
- Obol, "pqdv: post-quantum distributed validators": <https://github.com/ObolNetwork/pqdv> (README at `ea41e3d7`, 7
  December 2026) - the registration window and the five requests of distributed-validator operators.
- Call records in the `ethereum/pm` clone (`sources/_clones/pm`, `.github/ACDbot/artifacts/`): `acdc/2026-12-22_194` -
  the zero fee (00:14:24 to 00:23:50), Izar with PQ Orbit (01:05:54) and the two forks (01:07:32 to 01:17:38);
  `acde/2026-12-17_251` - how accounts retire their keys, EIP-8560, the order of the layers; `acdc/2026-12-10_193` -
  FOCIL declined; `acde/2026-12-03_250` and `pqcl/2026-12-04_007` - FOCIL's withdrawal, EIP-8483 over EIP-8450 and the
  signature freeze for the contract audit; `pqcl/2026-12-11_009` - the free choice of the leaf.
- C. Pérez, "A plausible, much faster path towards PQ-EL key rotation exists" (6 December 2026):
  <https://ethresear.ch/t/26356> - set-key against SETCODEFROM, and the count of copied contracts.
- V. Sahay, "In-place account migration leaves ECDSA authority alive" (6 December 2026):
  <https://ethresear.ch/t/26358> - the permit-token measurement.
- Jin et al., "Correctable Enrollment and One-Transaction Seed Proofs for Ethereum's Post-Quantum Migration" (November
  2026): <https://arxiv.org/abs/2611.25663> - seed proofs and migration times (abstract read).
- EIP-8205, "Withdrawal credentials preregistration" (Draft):
  <https://ethereum-magicians.org/t/eip-8205-withdrawal-credentials-preregistration/28084> - deposit front-running and
  the defences of the staking pools. Its removal from Izar: <https://github.com/ethereum/consensus-specs/pull/6056>.
- Coratger et al., "Exploring the Design Space for a Post-Quantum Public Key Registry for Ethereum Validators" (June
  2026): <https://ethresear.ch/t/25040> - why a registry, authorisation options, hash agility, open questions.
- Potuz, "My Thoughts on the PQ Roadmap" (9 November 2026): <https://www.potuz.net/posts/pq/> - the three-step shape
  of the validator migration, the "emergency path should be the normal path" argument, and the list of affected users.
- Ethlabs, "pqai27" (November 2026): <https://ethereum-magicians.org/t/30351> - pqai-ready and pqai-scaled, and the
  proposal to split Hegotá into execution-layer and consensus-layer halves.
- PQ-CL Breakout call series: <https://github.com/ethereum/pm/issues/2310> (call #1: pm issue 2304, notes in
  `sources/raw/lean-consensus/pqcl_001_notes.json`) - the decisions of 17 November 2026 on authorisation, proof of
  possession, exits, slashing and the activation threshold.
- Vitalik Buterin, "How to hard-fork to save most users' funds in a quantum emergency" (March 2024):
  <https://ethresear.ch/t/18901> - the recovery fork; EIP-8425 (draft) formalises the freeze and recovery.
- C. Kiraly, "EIP-8288: the networking side of recursive aggregation" (18 November 2026):
  <https://ethresear.ch/t/26263> - bandwidth of post-quantum transactions with and without aggregation.
- libp2p/specs#723: <https://github.com/libp2p/specs/issues/723> - hybrid Noise as a negotiated second protocol.
- devp2p specifications, now <https://github.com/ethereum/network-specs>: `transport/rlpx.md` (the version rule of the
  handshake), `discovery/enr.md` (the rule for adding identity schemes), and the open pull request
  <https://github.com/ethereum/network-specs/pull/340> - a QUIC transport between execution-layer nodes.
- The strawmap: <https://strawmap.org> - fork placements of 14 December 2026, older than the choice of PQ Orbit. The
  plan
  of the EF's post-quantum team: <https://pq.ethereum.org/plan/> (review draft of 23 December 2026) - target dates,
  leanVM, the devnets. The explorer of orb-devnet-0: <https://dora.orb-devnet-0.ethpandaops.io>.
