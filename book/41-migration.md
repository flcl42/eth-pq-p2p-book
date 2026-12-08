# Chapter 41. Migration: changing the engine in flight

> **In one paragraph.** Chapters 25 to 40 described each post-quantum mechanism on its own: new signatures, proofs
> instead of aggregation, new consensus drafts, new handshakes, new transactions, new data commitments. This chapter
> asks how a network that has never stopped since December 2020 gets from today's cryptography to those mechanisms.
> The answer is a dependency graph, not a date. Some pieces need no fork at all; some need a fork that only prepares;
> one needs a fork that switches every validator at once; and the accounts of users need years that no fork can
> shorten. After this chapter you can place any post-quantum proposal in that graph, say what must exist before it,
> what it costs the network during the transition, and what happens if the quantum computer comes first.

**You need:** Chapter 25 (the threat, the exposure map, the fork sequence), Chapter 26 (hash-based signatures and
their state), Chapter 27 (aggregation by proofs), Chapter 31 (PQ-Gasper and PQ-DC), Chapter 38 (channels and node
identity). Chapters 15 (finality) and 17 (libp2p) help.  **You will meet again:** Chapter 42 (The decision
catalogue), Chapter 43 (Open problems).

## 41.1 The problem: a network that cannot stop

Bob runs a validator from his home in Lisbon. His node is one of about 9,000 nodes, and his validator is one of
786,795 active validators (18 November 2026). Every 12 seconds a block arrives, and every epoch his validator signs one
attestation with its BLS key. Nobody has ever stopped this machine for maintenance, and nobody will. Every upgrade so
far has been a **hard fork**: a moment, fixed in advance as an epoch number, at which every client starts to apply new
rules. Clients that did not upgrade fall off the chain.

Part V has shown what must change. Bob's BLS key must become a leanXMSS key (Chapter 26). The 24,600 attestations
per slot must be compressed by proofs instead of by adding signatures (Chapters 27 and 31). His node's handshakes must
resist a recording attacker and, later, an impersonator (Chapter 38). His wallet's ECDSA key must give way to a
hash-based one (Chapter 39). The KZG commitments behind blobs must give way to hash commitments (Chapter 40).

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
        FR["<b>frames</b><br/>EIP-8141<br/>Hegotá, Scheduled"]
        PA["<b>PQ accounts</b><br/>leanSPHINCS"]
        MA["<b>mempool<br/>aggregation</b><br/>EIP-8288"]
        PB["<b>PQ blobs</b><br/>EIP-8479, needs<br/>8141 and 8288"]
        KR["<b>key registry</b><br/>EIP-8483<br/>in Heze"]
        LV["<b>leanVM ready</b><br/>Jan 2027 target"]
        CR["<b>0x00<br/>credentials<br/>retired</b><br/>8365/8433"]
        SW["SIGNATURE SWITCH<br/>PQ fork: leanXMSS,<br/>proofs, new RANDAO,<br/>no sync committees"]
        FR --> PA --> MA --> PB
        KR --> SW
        LV --> SW
        CR --> SW
    end
    subgraph users["USERS: no fork can do it"]
        MV["<b>move each account<br/>to a PQ key</b><br/>years; emergency end:<br/>EIP-8425 freeze"]
    end
    DI ~~~ FR & KR & LV & CR
    PA -- "offered by" --> MV
    SW:::shown
    classDef shown stroke-width:4px
```

The three large boxes hold the three kinds of piece. An arrow points from a piece to the piece that needs it. Inside
the FORKS box, the pieces that lead to the signature switch (thick border) and the chain of the accounts do not touch.

### 41.2.2 What the graph says

Three rules follow from the figure.

**Authentication flows forward in time.** Every new key must be bound to its owner by something that is still
trusted at the moment of binding. For validators the binding is the registry, made while ECDSA and BLS are safe. For
accounts it is a transaction from the old key that installs the new one, made before Q-day, or, after Q-day, a proof of
knowledge of the seed behind the old key (Section 41.8). For node identities it is weaker, because a node ID costs
nothing to create: a node can start using a new identity, and its peers learn it in the next handshake.

**Capacity follows correctness.** For accounts and data, the network first gains the ability to carry post-quantum
objects at all, then the ability to carry them at today's volume. The Ethlabs proposal "pqai27" (November 2026) names
the two levels. *pqai-ready*: "Consensus is post-quantum and every user has a post-quantum route for their account",
at reduced capacity if necessary. *pqai-scaled*: "Ethereum runs at full capacity with pqai transactions and blobs." The
first needs frames and a post-quantum consensus; the second needs mempool aggregation and post-quantum blobs.

**Only one step is a true flag day.** The signature switch of the validator set happens at one epoch for all
validators. Everything else either runs side by side for a long time (transports, accounts, transaction types) or is
an addition that changes nothing for those who ignore it (the registry).

Table 41.1 lists the pieces with the answers to the two questions.

Table 41.1 - The pieces of the migration and their dependencies (November 2026)

| Piece | Needs a fork? | Must exist first | Old and new side by side? |
|---|---|---|---|
| Hybrid key exchange (TLS, Noise) | no | a library or protocol id | yes, per connection |
| Post-quantum node identity, discovery, ENR | no, but all clients must agree on formats | a new identity scheme and a discovery design | yes, for a while; records of both kinds |
| ethp2p transport and broadcast | no | its specification and clients | yes (lean clients ran both, 2026) |
| Validator key registry (EIP-8483, in Heze since 5 December 2026) | yes, a small one | the final key format (a 32-byte key and a 32-byte VRF root) and final leanXMSS parameters, because the contract checks a proof of possession | yes: BLS keeps signing |
| Validator signature switch (PQ fork) | yes | registry filled; leanVM ready; consensus draft chosen | no: one scheme per epoch |
| Retirement of `0x00` credentials (EIP-8365, EIP-8433) | yes | nothing | not after the switch |
| Post-quantum accounts (frames, EIP-8141, plus a scheme) | yes, to offer them | nothing beyond the fork | yes, for years |
| Transaction signature aggregation (EIP-8288) | yes | frames; a fast prover | yes |
| Post-quantum blobs (EIP-8479) | yes | frames and EIP-8288 | KZG blobs and calldata as fallback |
| Emergency freeze of ECDSA accounts (EIP-8425) | yes, when triggered | recovery rules prepared in advance | no: it ends the old kind |

> **Design decision: one large fork or a staged migration**
>
> - **The question.** Should Ethereum move to post-quantum cryptography in one hard fork that changes every layer,
>   or in a sequence of steps, each with its own fork or none? Argued since 2024 (the lean consensus programme);
>   answered in practice in November 2026.
> - **The options.** (a) A flag day: one fork for keys, signatures, aggregation, consensus, accounts and data. (b) A
>   staged migration: non-fork steps first, then a registry, then a signature switch, with accounts and data on their
>   own schedule. (c) A parallel chain that is built separately and later takes over (the lean chain, Section
>   41.5.4).
> - **The choice and the reason.** (b). Potuz, in "My Thoughts on the PQ Roadmap" (9 November 2026), breaks the
>   validator part into three steps: "We deploy a contract on L1 where validators can commit to their future PQ keys",
>   then "We fork once, and starting at the fork the EL informs the CL of the keys committed by validators", then "We
>   fork again and disable every non-PQ validator". The pqai27 post splits even the next fork into an
>   execution-layer half that "can ship them on its own as soon as they are ready" and a consensus-layer half. Both
>   argue from the same fact: "Anything that is not absolutely needed will delay the fork."
> - **If we had chosen differently.** With (a), every piece would wait for the slowest one. In November 2026 the
>   slowest are post-quantum data availability (a draft EIP, no client code) and the choice between PQ-Gasper and
>   PQ-DC (two unmerged branches). Hybrid key exchange and frames, both ready earlier, would wait with them. A flag
>   day has one real advantage: a single transition state, tested once, instead of several. Staging multiplies the
>   number of intermediate states that clients must support and test, and each one is a place where an attacker can
>   look for a gap, such as a registration that can be overwritten (Section 41.8.1).
> - **Status.** Staged, as a direction: hybrid TLS deployed without a fork; registry specified in Heze, the
>   consensus-layer half of Hegotá (EIP-8483, since 5 December 2026), with the final Hegotá scope due on 17 December
>   2026; signature switch Specified (EIP-8530, Draft, 3 December 2026, and the draft branches); frames Scheduled for
>   Hegotá.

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
  pull request merged in July 2026. On the consensus-layer call of 12 November 2026 a developer estimated that "approximately
  80% of the network already uses post-quantum TLS". This is an oral estimate; it can only apply to QUIC connections,
  because TCP connections use Noise (Chapter 38). Even on a hybrid connection, only the key exchange is hybrid: the
  TLS certificate key (usually P-256) and the secp256k1 identity key stay classical. In December 2026 the
  cryptographer Filippo Valsorda named P-256 and X25519 among the curves that an NSA advisory seems to doubt
  (Chapter 38, Section 38.9.4).
- **libp2p Noise over TCP** is selected by a protocol id, `/noise`, during multistream negotiation. The proposal for a
  hybrid version (libp2p/specs#723, June 2026) gives it a new protocol id, `/noise-mlkem768-hfs/0.1.0`, which a node
  advertises *before* `/noise`. A new node and an old node agree on `/noise`; two new nodes agree on the hybrid
  protocol.
- **RLPx** has almost no negotiation. Its handshake messages carry a version field, but the specification says that
  "Implementations must ignore any mismatches in `auth-vsn` and `ack-vsn`". A new handshake therefore needs a signal
  outside the handshake: a new key in the node's Ethereum Node Record (ENR), a different port, or a new transport such
  as the QUIC draft of devp2p PR #276 (Chapter 38).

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
stacks". The strawmap places "ethp2p unification" in the fork L* (2029-30), but the word "fork" is misleading here: a
new transport needs client releases, not a consensus change.

A side-by-side period for gossip has a cost that a handshake does not have: a message that travels on two overlays is
sent twice, and with PQ-Gasper's attestations that is not free: 24,600 × 1,700 B ≈ 41.8 MB per slot with the 1,556-byte
signature of the `pq` branch since 7 December 2026 (62.7 MB with the 2,404-byte signature of November; Chapter 31). That
signature is not final either: the leanVM README calls its parameters "not the definitive parameter set", and the
post-quantum consensus breakout of 4 December asked for final parameters within about a week. This is one reason why
Potuz argued for the minimum: "if gossipsub can handle the bandwidth, do not propose a different P2P scheme right now".

> **Design decision: protect the transport first, even though it matters least**
>
> - **The question.** In what order should the three exposed groups be protected: validators, user accounts, and the
>   network's own channels and identities?
> - **The options.** (a) By damage: accounts first (stolen funds), then validators (consensus), then transport. This
>   is the risk ordering of the EF post-quantum team: externally owned accounts, operational keys of exchanges and
>   bridges, governance keys, then validator keys. (b) By cost and deadline: whatever is cheap and threatened today
>   first, which puts hybrid key exchange first. (c) By dependency: whatever others wait for first, which puts the
>   validator registry and the proof system first.
> - **The choice and the reason.** All three at once, each on its own path, which the staged plan allows. The
>   transport went first in time because it needed nothing: hybrid key exchange protects against recording *today*
>   (Chapter 38), costs a few kilobytes and arrived through libraries. Validators come next in the fork schedule,
>   because they are the one group a fork can migrate completely. Accounts come first in importance but last in
>   completion, because every owner must act. The machine-made summary of the consensus call of 12 November 2026
>   describes post-quantum TLS as "less consensus-critical but still important, primarily for harvest-now-decrypt-later
>   attacks".
> - **If we had chosen differently.** Strict ordering (a) would have held back hybrid key exchange, although nothing
>   stood in its way, and every session recorded in the meantime would stay readable after Q-day. Strict ordering (c)
>   would let accounts wait for a consensus design that is still under debate, although frames do not depend on it.
>   The honest weakness of the actual order is that the part done first is the part that matters least: an attacker
>   with a quantum computer gains more from one stolen exchange key than from every recorded gossip message.
> - **Status.** Transport: hybrid TLS deployed where libraries support it; Noise and devp2p Proposed. Validators: a
>   registry specified in Heze since 5 December 2026, its place in Hegotá to be confirmed with the final scope on 17
>   December; the switch was proposed for Hegotá by pqai27 and placed in J* on the strawmap, and since December 2026
>   it is planned soon after Hegotá, with no date (Section 41.6). Accounts: frames Scheduled for Hegotá; the
>   leanSPHINCS verifier in the EIP-8141 Draft since 5 December 2026; how an account retires its old key is under
>   debate.

## 41.4 The validator key registry: the step before the switch

### 41.4.1 The problem

At the fork that switches signatures, the beacon state must contain a leanXMSS public key for every validator that will
keep validating. Section 41.1 showed why these keys must arrive earlier. There is a second reason, which the designers
of the registry give first. A leanXMSS key is generated from a secret seed that must be made on an offline machine, and
its operational key file was "around tens of megabytes" in the two-layer design of November 2026. The one-tree design of
December 2026 makes key generation heavier: about 2^39.9 hash permutations, which its specification puts at "62 minutes
at 2^28 permutations per second" (Chapter 26, Section 26.7). Validators must touch cold storage to produce it. In the
words of the June 2026 registry design post (ethresear.ch 25040), "the Public Key Registry fork will occur first ...
followed by the actual signature switch several forks later". Early registration spreads that work over months instead
of forcing it into the last weeks before a deadline.

The naive design asks each validator to sign a message "my new key is K" with its BLS key, and to gossip it like a
voluntary exit. It works while BLS is safe. It fails in practice for reasons that the first post-quantum consensus
breakout call (17 November 2026) recorded. Some operators generated their BLS keys inside trusted execution
environments and cannot use them for anything but duties. Client teams did not want new signing paths in validator
clients. And a validator key is the lower credential: the owner of the stake holds the withdrawal address, and every
earlier credential change (`0x00` to `0x01`, `0x01` to `0x02`) was authorised by the withdrawal side.

### 41.4.2 The mechanism: EIP-8483

**EIP-8483** ("Post-Quantum Material Registration", by Potuz, Justin Traglia and Ignacio Hagopian) uses the path that
the execution layer already provides for stake operations: an **execution layer triggered request**. A system
contract on the execution layer collects requests; each block's execution payload lists them; the consensus layer
processes them. Withdrawal requests (EIP-7002) and consolidation requests (EIP-7251) already work this way.

The book's November text described EIP-8483 as a draft in an EIPs pull request (#12609), proposed for inclusion in
Hegotá on 12 November 2026. Two steps followed. On 3 December 2026 the EIP was merged as a Draft (`EIPS/eip-8483.md`,
created 2 November). On 5 December 2026 its consensus side moved into **Heze**, the consensus-layer half of Hegotá. The
file `specs/heze/beacon-chain.md` on the consensus-specs `master` branch (commit `02c6914`) lists EIP-8015, EIP-8365 and
EIP-8483, and warns that "These EIPs are in draft and may change or be removed." The PQ fork now builds on Heze. The
final scope of Hegotá is due on 17 December 2026 (Section 41.6), so Heze's content is specified, not yet final. The Heze
specification adds two request types.

```text
ValidatorPQRegistrationRequest (type 0x05), 132 bytes from the contract
  source_address     20 B   the execution address that sent the request
  validator_pubkey   48 B   the BLS public key that names the validator
  pq_data            64 B   opaque: 32 B new public key + 32 B RANDAO root

BuilderPQRegistrationRequest (type 0x06), 100 bytes
  source_address     20 B
  builder_pubkey     48 B
  pq_data            32 B   opaque: a new public key only

limits per execution payload: 1,024 validator requests, 1,024 builder requests
```

The type bytes `0x05` and `0x06` are those of the Heze specification. The EIP itself uses `0x06` and `0x07` and calls
them "provisional", because draft EIP-8148 and EIP-8205 claim `0x05`; "The final values are coordinated in the
consensus-specs repository", with the other request types of the same fork. The builder limit was 16 until
3 December 2026 (commit `070cfc8`), when it was raised to 1,024 because "The EIP-8483 system contract dequeues up
to 1024 builder PQ registration requests per block".

The consensus layer applies five checks to a validator request, in this order (the Heze rules of 5 December 2026):

1. The BLS public key must belong to a known validator.
2. The validator must not have initiated an exit: "Exited validators cannot register". A slashed validator has an
   exit epoch, so it cannot register either.
3. The validator must have `0x02` (compounding) withdrawal credentials. "Validators with `0x00` or `0x01` withdrawal
   credentials cannot register, and must switch to `0x02` credentials before registering."
4. The request must come from the validator's withdrawal address.
5. The first 32 bytes of `pq_data`, the key, must not already be registered by anybody. The other 32 bytes are not
   checked.

A request that fails any check is ignored, without an error, and its fee is not refunded. A request that passes
overwrites the validator's earlier registration, if one exists, or appends a new entry `(validator_index, pq_data)` to
a new list in the beacon state, `validator_pq_registrations`. A registration also disappears again: an exit, a
consolidation that removes the validator, or a builder's exit deletes the entry. The pull-request version that the
book first described was looser: it accepted `0x01` credentials, required both halves to be unique and checked no
status, so exited and slashed validators could register. The specification gives no reason for the stricter rules.

For a `0x01` validator, check 3 means one more step before registering: a consolidation request to itself (EIP-7251)
switches it to `0x02`. A `0x00` validator must first make a `BLSToExecutionChange` to get a withdrawal address at all.

Three choices in this short specification matter for the migration.

**The material is opaque.** The Heze specification "gives the PQ material ... no meaning beyond requiring its first
32 bytes to be unique. A later fork that migrates to post-quantum signatures will define how it is used." The
consensus layer does not verify that the first 32 bytes are a valid leanXMSS key. In the PQ-Gasper and PQ-DC drafts
the later fork reads them as the XMSS public key and the root of the validator's RANDAO commitment tree (the **VRF
root** of Chapter 31). Until that fork, the bytes are a promise.

**Ownership is proven on the execution layer.** The breakout call of 17 November decided that registrations are
"authorized by withdrawal credentials only". It also moved the **proof of possession** to the execution layer: the
registering party must show one valid XMSS signature made with the new key, so that a broken key generator or a
copied key is caught years before the key is used. The merged EIP specifies it exactly. The proof is "a leanXMSS
signature at leaf index `0` by the public key in `pq_data[0:32]`", over
`keccak256(POP_DOMAIN ++ chain_id ++ validator_pubkey ++ pq_data[0:32])`. So it binds the key to one BLS public key on
one chain. The contract checks it when the request is queued and does not pass it on, so the consensus layer
verifies no signature. The proof does not authorise the caller: "Authorization is a consensus layer check on
`source_address`", check 4 above. The EIP gives no gas figure for the verification; the call's estimate of 20,000 to
45,000 gas stays an estimate. One consequence is our inference, not a statement of the specifications. Because the
proof signs at leaf 0, the validator must never use leaf 0 for another message, so its leaf counter (Chapter 26,
Section 26.6) must start above 0.

**The legacy key is reserved.** A validator that never registers will receive, at the fork, the key
`keccak256(pubkey + LEGACY_XMSS_PUBKEY_DOMAIN)`, computed from its BLS key (the drafts used SHA-256 here until
21 November 2026). No signature verifies against it. Because anyone can compute it, the fork ignores any registration
of such a key; otherwise an attacker could register a victim's legacy key for their own validator, and two validators
would share one key.

**Registration can start before the fork.** The EIP lets the system contract be "deployed well before the fork that
activates this EIP". Until that fork, requests wait in the contract's queue and each pays a fixed fee,
`PRE_FORK_PQ_REGISTRATION_REQUEST_FEE` = 5 × 10^14 wei (0.0005 ETH, "provisional"). The consensus layer processes
them only after the fork, 1,024 per payload. As of 7 December 2026 the EIP does not yet fix the contract's address, so
no registration exists yet.

### 41.4.3 How long registration takes, and what it costs the network

Is the per-payload limit a bottleneck? Count.

```text
validators:                  786,795
limit per payload:           1,024
payloads needed (minimum):   786,795 / 1,024 = 768.4  -> 769
time at one payload per 12 s: 769 × 12 s = 9,228 s ≈ 2.6 hours
```

The protocol could absorb the whole validator set in an afternoon. The registry post had proposed a cap of 16 per
block; with that cap the minimum would have been 786,795 / 16 ≈ 49,175 blocks, 590,100 s, about 6.8 days, still short
against a window of months. The real limit is human: operators must generate keys, staking pools must upgrade the
contracts that hold their withdrawal addresses, and custodians must change procedures.

The cost in state and in block space is also small. Each entry holds an 8-byte index and 64 bytes:

```text
state:      786,795 × (8 + 64) B = 56,649,240 B ≈ 56.6 MB
gas:        786,795 × 45,000 gas (upper estimate) ≈ 35.4 billion gas
            at 60 million gas per block: about 590 full blocks, about 2 hours
calldata:   EIP-8483: 48 (BLS key) + 64 (pq_data) + 2,404 (proof)
                    = 2,516 B per request
            × 786,795 = 1,979,576,220 B ≈ 1.98 GB in the whole window
            with a 1,556-byte proof: 48 + 64 + 1,556 = 1,668 B
            × 786,795 = 1,312,374,060 B ≈ 1.31 GB
```

The arithmetic is ours, except the request layout, which the EIP gives: the contract accepts "exactly `2516` bytes
of calldata", ending in a "2404-byte leanXMSS proof of possession". The EIP was sized for the November signature.
Since 7 December 2026 the `pq` branch uses 1,556-byte signatures; as of that date the EIP had not been updated, and
the 1,668-byte figure is our arithmetic, not a value from any source. Either way, spread over months, 1 to 2 GB of
transactions is invisible next to normal traffic. On the consensus side the EIP counts at most 1,024 × 132 bytes,
about 135 KB, of requests per payload, and the system call that dequeues them uses "about 11,000,000 gas" of its
30,000,000-gas limit. This is the first thing that the network carries only during the transition: registration
transactions, and a list in the beacon state that exists only between the registry fork and the switch. At the switch
the PQ-Gasper draft moves each key into the validator record and deletes the list (`upgrade_to_pq` carries the comment
"Removed `validator_pq_registrations`"). Heze also deletes an entry earlier, when its validator exits.

The queue before the fork has its own risk, which the EIP states. "Anyone can create a leanXMSS key and a valid proof
of possession for any BLS public key", so an attacker can fill the queue with requests that the consensus layer will
later ignore. They cannot block honest requests, only delay them: "one million such requests cost 500 ETH plus gas
and delay the requests behind them by about a thousand blocks". Check: 1,000,000 × 0.0005 ETH = 500 ETH, and
1,000,000 / 1,024 ≈ 977 payloads.

For distributed validators, whose key is held by several operators and must be generated in a multi-party
computation (Chapter 26), the time between the contract's deployment and the fork matters most. Obol, a company that
builds distributed-validator software, wrote on 7 December 2026 that it expects the contract "at least ~2 months, and
possibly ~9 months" before the consensus layer reads registrations. A one-tree key must cover its next period of use
before it is registered. Its five requests to Ethereum include a way to change keys later, which the
`pq` branch does not offer as of 7 December 2026: after the PQ fork, under PQ-Gasper, a new key means a new
validator and a consolidation.

> **Design decision: how the registry authenticates and what it stores**
>
> - **The question.** Who may register a validator's post-quantum key, what proves it, and what does the chain
>   store? Discussed in the registry post (June 2026), decided for EIP-8483 at the breakout call of 17 November
>   2026, and preferred to the competing draft EIP-8450 at the breakout call of 4 December 2026 (a remark by Justin
>   Traglia, not a formal decision), before the Heze specification took EIP-8483 on 5 December.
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
>   not to add signing paths. The notes add an argument about authority: the operator holds "a lower-credentialed
>   token granted by withdrawal credentials". Opaque bytes leave the key format open while leanXMSS is still
>   changing (Section 41.4.4). The merged EIP adds its own reasons: "Built-in DoS protection" (gas, fee and a
>   per-block maximum), "Already implemented" (clients process EIP-7002 and EIP-7251 requests), "The owner of the
>   funds is the right authority", "Simplicity" (no new gossip topic or block operation) and "Flexibility" for
>   staking pools whose withdrawal address is a contract. On 4 December 2026 Justin Traglia said: "I'm pretty sure
>   we're gonna go with Potuz' approach of the execution requests. Yeah, that's pretty easy." The call record
>   gives no longer argument.
> - **If we had chosen differently.** With (a), a validator whose operator lost the BLS key could never register,
>   although its owner can still withdraw; with (b), that validator can register. With (a), registration would not
>   depend on the security of an execution-layer account; with (b), a withdrawal address that is an ECDSA account is
>   as weak as every other ECDSA account once a quantum computer exists (Section 41.8.1). Option (c) would cover both
>   cases, at the cost of a BLS verification in the contract, which the call judged not worth the complexity. With (d)
>   the chain would catch malformed keys at once, but every change of parameters would need a new fork before the
>   switch. The registry post's own design had (a) for `0x00` validators; EIP-8483 has no path for them at all, and
>   in Heze `0x01` validators must first switch to `0x02`. A practical consequence of (b) followed on 4 December: the
>   contract must be audited before it is deployed, so the signature scheme it verifies had to be fixed first
>   (Section 41.4.4).
> - **Status.** Specified: EIP-8483 merged as a Draft on 3 December 2026 and part of the Heze specification since 5
>   December 2026; EIP-8450 remains a Draft that the breakout of 4 December passed over. Formal inclusion in Hegotá is
>   pending: the consensus-layer scope is due at the All Core Devs consensus call of 10 December (ACDC #193) and the
>   final Hegotá scope on 17 December 2026. The strawmap of 2 November 2026 shows "post quantum registrations" in
>   Hegotá.

### 41.4.4 Hash agility: what if the key format changes after registration?

A registered key is not only a key for a signature scheme. It is a key for a scheme *with a particular hash
function*: the public key is the root of a Merkle tree built with that hash. Chapter 26 told how fast this changed in
2026. The leanSig keys of the devnets used Poseidon2 over the KoalaBear field and were 52 bytes. After new
cryptanalysis (ePrint 2026/306) the project moved to Poseidon1 in the spring, then to binary fields with BLAKE2s, and
on 23 October 2026 to Keccak-256, with a 32-byte public key. A registry that had opened in June 2026 with 52-byte
Poseidon2 keys would have been filled with keys that nobody intends to use.

The registry post asked for **hash agility**: the ability to change the hash function without losing the registered
validator set. It named two designs. Either each key carries a hash identifier, or each validator registers keys for
two or three hash functions in advance ("e.g. Poseidon1, BLAKE3, SHA-256"), 104 to 156 bytes per validator with the
52-byte keys of that time. EIP-8483 takes a third way. It stores one opaque key and allows a later request to
overwrite it. In the pull-request version a validator that registered again had to "change both" halves; in Heze
only the key, the first 32 bytes, must be new, and the VRF half may stay. If the hash breaks before the switch,
validators re-register. The arithmetic of Section 41.4.3 says that the chain can absorb this in hours; the operators
need the same months as the first time.

December 2026 showed a second kind of change. On 5 December leanXMSS became one tree of height 32 instead of two
layers, and the signature shrank from 2,404 to 1,556 bytes; the hash (Keccak-256) and the 32-byte public key stayed.
A registry does not care about the signature size, but the system contract does: it verifies a proof of possession
of a fixed size. So the contract cannot be audited and deployed before the parameters are final. Potuz said on the
breakout call of 4 December: "for the next week, we need to have already the signature scheme decided ... this
decision affects the contract that we're gonna deploy, which needs to be audited". The parameters were still marked
"not the definitive parameter set" on 7 December. Because the contract was not deployed, no key had been registered
under the old parameters.

Key tooling must match the registry too. ERC-8517 (Draft, November 2026) derives a validator's leanXMSS seed and
VRF-tree seed along the path `m/5326/3600/<chain_id>/<role>/<account>`. The chain and role levels were added on
26 November after a reviewer pointed out that one leanXMSS key used in two roles or on two chains "signs different
messages at the same leaves ... with leanXMSS it becomes a forgery". A review of the keystore draft ERC-8519
(3 December) found that the EthLib library builds the VRF tree differently from the `pq` branch, so a root built
the EthLib way "cannot pass `is_valid_vrf_proof`". A validator that registered such a root could repair it only by
overwriting the registration before the fork, and with a new key as well: Heze rejects a request whose first 32
bytes are already registered, even by the same validator.

> **Design decision: register one key and allow overwrites, or register keys for several hashes**
>
> - **The question.** How should the registry survive a change of the hash function inside the signature, which
>   happened three times in 2026?
> - **The options.** (a) One key, overwritable (EIP-8483). (b) One key with a hash identifier, so that keys of
>   different schemes can coexist. (c) Keys for two or three hash functions per validator, registered together.
> - **The choice and the reason.** (a), with opaque bytes. The call of 17 November wanted to "keep it simple". The
>   merged EIP (3 December 2026) argues for it under "Replacing instead of dropping": overwriting "lets owners correct
>   mistakes, such as a wrong commitment or a lost PQ secret key, and rotate their PQ material before the migration
>   fork", and "The authority to overwrite is the same as the authority to register". Overwriting reuses the
>   authorisation path that already exists, and keeps the state at one 64-byte entry per validator.
> - **If we had chosen differently.** With (c), a break of one hash would cost nothing at the switch: the fork would
>   use the second key. The price is two or three times more key generation and storage for every validator, and the
>   guarantee holds only for the hashes chosen in advance; Keccak-256, the hash finally chosen, was not on the
>   registry post's list. With (b), the chain could run validators with different schemes at the same time, which no
>   consensus draft wants, because one proof covers the signatures of a whole committee. With (a), a late break
>   forces a second registration campaign, and validators that do not repeat it are exited at the switch.
> - **Status.** (a) Specified in Draft EIP-8483 and in Heze (5 December 2026). (b) and (c) Proposed in ethresear.ch
>   25040, not adopted.

## 41.5 The switch: one epoch, one validator set

### 41.5.1 What the fork function does

The signature switch is the **PQ fork**, the fork whose consensus draft is PQ-Gasper or PQ-DC (Chapter 31). In
November both drafts shared the same fork document, `fork.md` in `specs/_features/pq/`, word for word in its
introduction. Since 4-5 December 2026 the `pq` branch builds the PQ fork on Heze, and puts decoupled consensus
(EIP-8453) on top of it as a further feature; the `pq-dc` branch has not changed since 17 November. On 3 December
2026 the PQ-Gasper side also received its own EIP, EIP-8530 "Post-Quantum Consensus Signatures" (Draft). The fork
document describes the transition as a function `upgrade_to_pq` that takes the last pre-fork beacon state and returns
the first post-fork state. The heart of it is `compute_validators`, which treats each validator in one of two ways
(the `pq` branch of 7 December 2026).

```text
for each validator (index unchanged):

  registered in Heze (EIP-8483)        not registered
  ----------------------------         ------------------------------------
  pubkey   = pq_data[:32] (XMSS key)   pubkey   = keccak256(BLS pubkey +
                                           LEGACY_XMSS_PUBKEY_DOMAIN)
  vrf_root = pq_data[32:]              vrf_root = keccak256(BLS pubkey +
                                           LEGACY_VRF_ROOT_DOMAIN)
  exit and withdrawal epochs kept      exit_epoch = min(old, fork epoch)
                                       withdrawable_epoch = min(old,
                                         fork epoch + 2**14), if not slashed
                                       -> no signature verifies; exited now
```

Read the right-hand column with care, because it contains most of the migration policy.

- **Exit at once, outside the churn.** An unregistered validator's exit epoch becomes the fork epoch. A validator is
  active only while the current epoch is below its exit epoch, so from the first post-fork epoch it is no longer in
  the active set. The breakout call of 17 November described this as exits "initiated immediately (not queued through
  the regular churn)".
- **A long wait before the money moves.** The withdrawable epoch is set to the fork epoch plus
  `UNREGISTERED_VALIDATOR_WITHDRAWABILITY_DELAY = 2**14` epochs: 16,384 × 6.4 minutes ≈ 104,858 minutes, about 72.8
  days. During that time the stake stays locked and, in the call's words, "theoretically slashable" for offences
  committed before the fork. The punishment would not be automatic: the breakout call of 17 November agreed that no
  BLS slashing is processed on-chain after the fork, because cross-fork slashing conditions are too complex to
  analyse. Evidence can still be built off-chain, and a further hard fork, agreed by social consensus, could burn the
  stake. Then the normal withdrawal sweep sends it to the withdrawal address. The delay holds only validators that
  did not register. A reviewer of EIP-8530 noted on 4 December 2026 that a validator which signs conflicting
  messages shortly before the fork, but has registered, can request an exit after the fork and become withdrawable
  after `MIN_VALIDATOR_WITHDRAWABILITY_DELAY` (about 27 hours), and proposed the same floor for every validator.
  Justin Traglia answered: "Maybe. Let me think more about it."
- **Slashed validators keep their dates**, so that the slashing penalty is still applied before the sweep.
- **`0x00` validators are stuck.** In the draft's words, such a validator "has no withdrawal address, so its balance
  stays locked until a later upgrade adds a quantum-safe way to set one".
- **Builders** (the staked block builders of Gloas) that did not register become withdrawable at the fork itself.
  Their pending payments are settled if they reached the payment quorum and dropped otherwise.

The fork also repairs the edges of the state. Pending deposits name validators by their BLS public key; the fork
renames each pending deposit for an existing validator to 16 zero bytes followed by the validator's new XMSS key, so
that top-ups still arrive. A pending deposit for a *new* validator keeps its BLS key: that validator is created with
the legacy key and "exited at once", and its deposit is refunded after the delay. The proposer lookahead and the
window of the **payload timeliness committee (PTC)**, the committee that votes whether the builder's payload arrived
in time (Chapter 16), are kept as computed before the fork, "so the slots and votes they assign to validators that
did not register are missed". One change came on 5 December 2026: the PQ fork shrinks the PTC from 512 to
`PTC_SIZE_PQ` = 128 members, and "Each committee in the PTC window keeps only its first `PTC_SIZE_PQ` members". The
commit gives no cost argument. Our arithmetic shows the likely one: a PTC vote with a 1,556-byte signature is about
1,606 bytes, so 512 votes are 822,272 bytes per slot on one global topic, and 128 votes are 205,568 bytes. Fork
choice then needs more than 64 of 128 votes for a post-fork block, instead of 256 of 512.

> **Example.** Suppose 10 % of the validators do not register. The proposer lookahead covers two epochs, 64 slots
> (`MIN_SEED_LOOKAHEAD + 1` epochs), computed before the fork. About 64 × 0.10 ≈ 6 of those slots belong to
> validators that are now exited, and stay empty. From the third epoch on, proposers are drawn from registered
> validators only. Finality is not at risk: the exited 10 % are no longer in the active set, so the two-thirds
> threshold is computed over the 90 % that remain. Then, 2¹⁴ epochs later, about 78,680 validators become
> withdrawable in the same epoch. At most 16 withdrawals fit into one execution payload (`MAX_WITHDRAWALS_PER_PAYLOAD`
> since Capella), so the sweep needs at least 78,680 / 16 ≈ 4,918 payloads, about 16.4 hours, to pay them all. The
> arithmetic is ours.

Several details of the draft show how unfinished the transition still is.

- **Stolen deposits before the fork.** The fork document marks an open problem: anyone who sees a deposit for a new
  validator before the fork can compute that validator's legacy key and register it for a validator of their own, so
  that the deposit tops up the attacker's validator instead of creating the depositor's. "One option is for the PQ
  registration system contracts to require a proof of possession of each registered XMSS public key." EIP-8483, as
  merged on 3 December 2026, requires exactly that, and no signature verifies against a legacy key. Our reading is
  that this closes the hole; the open-problem note was still in `fork.md` on 7 December 2026.
- **Front-running after the fork.** After the PQ fork, deposits carry no signature. A reviewer of EIP-8530 showed on
  3 December 2026 that, while preregistration (EIP-8205) stays optional, "a 1 ETH deposit with the attacker's
  withdrawal credentials creates the validator, and the key holder's deposit is applied as a top-up". Justin Traglia
  agreed: "after the PQ migration fork, validators/builders must preregister otherwise an attacker could front-run
  their initial deposit. I haven't thought much about making it mandatory." He suggested that, with EIP-8365 in an
  earlier fork, a mismatch could pay the deposit back to its execution address. Open as of 7 December.
- **Registrations at the boundary.** A registration in the last payload before the fork is carried into the first
  PQ block but not processed, "since the upgrade has already used them", so its validator is exited. A reviewer
  noted that closing this needs the execution layer to stop taking registrations earlier, for example with the
  contract's built-in switch that the EIP keeps for "the future fork that consumes the registered material". Open.
- **The length of the delay.** The draft says 2¹⁴ epochs (about 73 days), while the summary of the breakout call of
  17 November speaks of "~8,000 epochs / roughly a month". A delay of 8,000 epochs would be 8,000 × 6.4 minutes ≈
  35.6 days.

> **Design decision: exit unregistered validators at the fork, or keep them**
>
> - **The question.** What happens at the switch to a validator that has no post-quantum key? Debated at the
>   breakout call of 17 November 2026.
> - **The options.** (a) Exit it at the fork, outside the churn, with a long withdrawal delay. (b) Keep it in the
>   active set; it cannot sign, so it misses every duty and loses balance until it is ejected. (c) Activate the fork
>   only when two thirds of the validators have registered. (d) Activate it when a minimum amount of stake has
>   registered, as at the beacon chain's genesis.
> - **The choice and the reason.** (a) together with (d). The draft "originally suggested requiring 2/3 of validators
>   to have registered", and participants argued that such coupling "could let laggards delay the transition"; one
>   noted that "at beacon chain launch, only a minimum stake threshold was required, not a fraction of all capital"
>   (the genesis rule was `MIN_GENESIS_ACTIVE_VALIDATOR_COUNT = 16,384`). A proposal to exit all BLS validators
>   at once but keep the withdrawal period to a few weeks was "well received".
> - **If we had chosen differently.** With (b), silent validators would stay in the denominator of every quorum. If
>   more than one third of the stake failed to register, the chain would stop finalising until the inactivity leak
>   of Chapter 15 had drained them, and the network would carry the traffic of a non-finalising chain, with growing
>   state and longer sync, for that whole time. With (c), a small group of slow or hostile operators could hold the
>   switch hostage, which matters most in an emergency. The cost of (a) is real too: an operator who misses the
>   deadline by one day is exited, waits about 73 days for the money, and must make a new deposit to validate again.
> - **Status.** Specified in the `pq` and `pq-dc` branches (unmerged) and, since 3 December 2026, in Draft EIP-8530
>   ("those that did not are exited"); the stake threshold is agreed on the call but not yet written into a
>   specification.

### 41.5.2 What the network does at the fork epoch

Every consensus fork changes the **fork digest**, the 4-byte value that names the fork in every gossip topic. The
Altair networking specification states the rule that all later forks repeat: "for a smooth transition a node must
temporarily subscribe to both the old and new topics". A node subscribes to the post-fork topics in advance,
messages "SHOULD NOT be re-broadcast from one fork to the other", and "Two epochs after the fork, pre-fork topics SHOULD
be unsubscribed from".

For most forks the topic set before and after is nearly the same. For the PQ fork it is not. Table 41.2 shows the
change for PQ-Gasper and PQ-DC, taken from the `p2p-interface.md` files of the two branches.

Table 41.2 - Gossip topics before and after the PQ fork (drafts of 17 November 2026; PQ-Gasper sizes from the `pq`
branch of 7 December 2026)

| Topic family | Before (Gloas, BLS) | After, PQ-Gasper | After, PQ-DC |
|---|---|---|---|
| Single attestations | `beacon_attestation_{subnet_id}`, 64 subnets, 240 B messages | same name, 16 subnets, about 1.7 kB messages (2.5 kB with the November signature) | replaced by `head_vote` (global) and `attestation_{subnet_id}` (16 subnets) |
| Aggregates | `beacon_aggregate_and_proof`, BLS, a few hundred bytes | same name, one proof per message, up to 1,054,383 B (1,055,231 B in November) | deprecated; aggregate topics not yet specified |
| Sync committee | `sync_committee_{subnet_id}`, contributions | removed | removed |
| Voluntary exits | `voluntary_exit` | removed: exits become execution requests (type `0x09`) | removed |
| BLS-to-execution changes | `bls_to_execution_change` | removed | removed |

Two more network changes come with the `pq` branch of December 2026. Since 3 December the `syncnets` field leaves
the ENR and the `MetaData` after the fork, and a new request `GetMetaData` v4
(`/eth2/beacon_chain/req/metadata/4/`) returns `MetaData` without it. And the exit request of type `0x09` has no EIP
number yet (the specification marks it `EIPXXXX`). A separate draft, EIP-8531 "EL-Triggered Validator Voluntary
Exits" (proposed on 4 December 2026, number provisional), would move exits into an execution-layer system contract
that verifies an XMSS exit authorisation; anyone could submit it, paying gas and a fee.

During the two epochs of double subscription, a node is in both meshes. The cost of this overlap is small for an
unusual reason: the two sets of topics are almost never busy at the same time. Before the fork the post-fork topics
are empty, because no post-quantum message is valid yet. After the fork the pre-fork topics carry only late
messages from the last pre-fork slots, because no BLS signature is valid any more. The network does not carry two
loads at once; it carries one load, then the other.

This is the point where the transport and the consensus differ most. Two transports can coexist for years because
each connection chooses. Two signature schemes for the same validator set cannot coexist in consensus, because one
proof must cover a whole committee, and one rule must decide whether a block is valid.

### 41.5.3 Could validators sign twice for a while?

The natural alternative to an atomic switch is a period of **dual signing**: every validator message carries a BLS
signature and a leanXMSS signature, and the chain accepts a message only if both verify. This is the consensus
version of hybrid key exchange, and hybrid key exchange worked well. Why does no draft propose it?

Do the arithmetic. Dual signing adds one leanXMSS signature to each of the about 24,600 attestations per slot:

```text
extra bytes per slot:  24,600 × 1,556 B = 38,277,600 B ≈ 38.3 MB
                       (November signature: 24,600 × 2,404 B ≈ 59.1 MB)
today's total:         about 5.9 MB per slot (Chapter 31)
```

So dual signing carries the full post-quantum load of Chapter 31 *plus* today's load, in order to protect against a
threat that has not yet arrived. Hybrid key exchange is useful because recording is a threat *today*: a session made
now must stay secret after Q-day. A signature has no such property. Forgery needs the quantum computer at the time
of the attack; a BLS signature made today proves nothing in 2030 that anyone needs. Until Q-day the BLS half suffices;
after Q-day the BLS half is worthless. The second signature buys almost nothing in either period.

> **Design decision: an atomic switch, not dual signatures**
>
> - **The question.** Should validators move from BLS to leanXMSS at one epoch, or sign with both schemes during a
>   transition period?
> - **The options.** (a) Atomic switch at the fork epoch, keys registered in advance (both drafts). (b) Dual
>   signatures for a period, then leanXMSS only. (c) Ephemeral BLS keys certified by a post-quantum signature, kept
>   as the normal mode (an idea of Potuz in June 2026: derive a BLS key per epoch, announce it with a post-quantum
>   signature, and keep BLS aggregation).
> - **The choice and the reason.** (a). No source argues for (b); the arithmetic above is the argument against it.
>   Option (c) would keep cheap aggregation and remove the aggregator role. Justin Drake objected in May 2026 that
>   ephemeral keys interfere with slashing and that "re-registration ... every few minutes would be expensive".
> - **If we had chosen differently.** With (b), the network would carry about 38 MB of extra signatures per slot
>   during the overlap, plus the proofs, and the whole post-quantum pipeline would have to work under real load
>   anyway, so the overlap would not reduce the risk of the switch. Its one advantage would be a soft test: the chain
>   could measure the post-quantum pipeline on mainnet while BLS still decides. A cheaper way to get the same
>   evidence is the large devnet that the breakout call asked for. With (c), the protocol would rest on BLS during
>   every epoch, so a fast quantum computer that breaks a key within an epoch would defeat it; Drake called ephemeral
>   keys "on somewhat shaky foundations" for this reason.
> - **Status.** (a) Specified in the `pq` and `pq-dc` branches. (b) Not proposed. (c) Idea (Discord, June 2026).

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
> - **The question.** Should the post-quantum consensus run first as a separate network that later takes over, as
>   the beacon chain did before the Merge, or should the existing chain change at a fork?
> - **The options.** (a) A parallel chain with its own validators, later merged (the beacon chain in 2020-2022; the
>   first form of the lean consensus plan). (b) In-place forks of the beacon chain (the staged plan of this chapter).
> - **The choice and the reason.** (b). The urgency argument of Chapter 25 favours the smallest change, and an
>   in-place fork keeps validator indices, balances, withdrawal credentials and the execution layer untouched. Both
>   drafts state "Validators and builders keep their indices."
> - **If we had chosen differently.** With (a), the new chain could be run and attacked on real stake for months
>   before it carried any value, as the beacon chain was; this is a strong advantage, and the Merge showed it works.
>   But the validators of a parallel chain must deposit new stake or move stake across a bridge that is itself
>   authenticated by the old cryptography, and the network must carry two consensus protocols, two sets of gossip
>   topics and two sync processes for the whole period. For the post-quantum case the time is also wrong: the Merge
>   took 21 months after the beacon chain's genesis, while the pqai27 plan hopes for a post-quantum consensus within
>   about a year.
> - **Status.** (a) Abandoned as the mainnet path in 2026 (lean consensus stays a research testbed, specification
>   frozen since 2026-09-02; its repository, leanSpec, was archived on 29 November 2026 in favour of EthLib).
>   (b) Specified: draft branches `pq` and `pq-dc`, and Draft EIP-8530 (3 December 2026).

## 41.6 Accounts and data: migrations without a deadline

Validators can be migrated by a fork because every one of them runs software that the fork changes. Accounts and
blobs cannot. Their migration has the opposite shape: the fork only *offers* the new form, both forms live side by
side for years, and the network carries the cost of the overlap. Chapters 39 and 40 describe the mechanisms; here we
need only their order and what they cost in transit.

**Accounts.** The vehicle is account abstraction: frame transactions (EIP-8141, Scheduled for Hegotá) let an account
define its own validation, so that it can change its signature scheme without another fork. The post-quantum scheme
for accounts is leanSPHINCS, a stateless hash-based signature of 7,740 bytes. In November it was an open proposal to
add it to EIP-8141 (EIPs pull request #12616). Since 5 December 2026 the EIP-8141 Draft itself has proof frames
checked by protocol verifiers, among them `LEANSPHINCS_VERIFIER` for 7,740-byte signatures at 13,200 gas (Chapter
39). In November two companion drafts were Considered for Inclusion in Hegotá as the "PQ EOA migration path":
EIP-8298 (`SETCODEFROM`) lets an account install code by reference, and EIP-8151 makes `ecRecover` return nothing
for accounts that have code. EIP-7851, which would deactivate the ECDSA key, had been declined for Hegotá.

In December 2026 this became the open question of the minimal Hegotá (see "Splitting the fork" below). Ansgar Dietrichs
said on the All Core Devs execution call #250 (ACDE #250, 3 December) that SETCODEFROM "or an alternative, is the single
biggest open question for the minimal Hegota scope". The call kept SETCODEFROM on the test network bogota-devnet-3,
adding that "this is not a decision at all about its fate for the fork". Three alternatives were on the table:

- **SETCODEFROM (EIP-8298).** The account copies code from another account. Toni Wahrstätter noted that what
  post-quantum security needs is to deactivate ECDSA, and that copying code "comes with some complexity attached that
  is not necessarily needed for PQ". SETCODEFROM also needs a change to snap sync so that peers can serve the copied
  code.
- **EIP-7851.** Raised again on the same call as "the simpler approach if we want to skip 8151" (lightclient). An
  extension of it (EIPs pull request #12797) was closed by Wahrstätter on 5 December 2026 "in favour of set-key".
- **Set-key** (EIPs pull request #12803, opened 3 December 2026). An account stores a key identifier, and a 23-byte
  "default-code indicator" in its code locks the old key out of ordinary transactions and EIP-7702 delegations.
  Carlos Pérez, an EIP-8298 co-author writing for himself, argued on 6 December that set-key "stays inside EIP-8141",
  while SETCODEFROM "reaches the EVM, the block format, sync and code storage".

EIP-8151 is contested on its own. Carlos Pérez warned on the call of "thousands and thousands of ETH that will be
locked in contracts if we disable ECT recover [sic]"; Maria Silva wrote in the chat: "If we are targeting march,
there is no way we can ship EIP-8151." Two measurements published in December 2026 sharpen the debate:

- **Copies of code.** Pérez counted 23,971,596 contracts created in one year; 95.5 % were byte-identical copies, and
  89 % of those were 45-byte proxies. He estimates that one 64 KiB copy would cost 100 million gas under EIP-8037 and
  about 12,000 gas with SETCODEFROM. This is the case for keeping code reuse.
- **The old key inside contracts.** Vansh Sahay (6 December) probed the 3,000 most-transferred tokens. Of 406 that
  accept signed permits, 359 still accept a valid ECDSA permit from an account that has code; together they had a
  market value of $96.2 billion. Only 15 of the 359 contain the selector of ERC-1271, the contract-signature
  standard, so under EIP-8151 the other 344 would offer a migrated account no permit path at all, only `approve`. So
  moving an account to code does not retire its old key inside contracts that call `ecrecover` themselves.

> **Design decision: how an account retires its ECDSA key in Hegotá**
>
> - **The question.** Which mechanism lets an existing account (an EOA) switch its authority from ECDSA to a
>   post-quantum key in the minimal Hegotá, and must contracts that call `ecrecover` be changed too? Open at ACDE #250
>   (3 December 2026); to be settled at the post-quantum execution-layer breakouts and ACDE #251 (17 December).
> - **The options.** (a) SETCODEFROM (EIP-8298): the account becomes a contract by copying code. (b) Set-key (pull
>   request #12803): the protocol's default code authenticates the account with a stored key. (c) EIP-7851: the
>   account deactivates its ECDSA key. Each can be combined with (d), EIP-8151, which stops `ecRecover` from accepting
>   accounts that have code.
> - **The choice and the reason.** Not decided. For (a): code reuse is cheap, and 95.5 % of new contracts are copies
>   (Pérez). For (b): Pérez calls it "the simplest thing on the table, and the fastest to implement and ship inside
>   frames". For (c): "it tries to do less stuff" (Carlos Pérez on the call). For (d): without it, most permit tokens
>   by value keep accepting the old key (Sahay); against it, it may lock funds and needs outreach that "should start
>   now" (Kevaundray Wedderburn, in the chat).
> - **If we had chosen differently.** This is still open, so each option's price is stated instead. (a) touches the EVM,
>   the block format, sync and code storage; the call kept it on the devnet without deciding its fate for the fork. (b)
>   puts wallet logic into the protocol and leaves "a pointer that stays" (Pérez); Ben Adams, an EIP-8298 co-author,
>   warns of "another generation of legacy accounts" if code reuse comes later. (c) does less but, like (a) and (b),
>   leaves `ecrecover`-based contracts accepting the old key. (d) closes that hole but removes the permit path of 344
>   tokens worth $92.3 billion, and Pérez does not "expect it to make this fork".
> - **Status.** Under debate as of 7 December 2026. EIP-8298 on bogota-devnet-3 (not a fork decision); set-key an open
>   pull request; EIP-7851 Draft, declined for Hegotá in November and raised again on 3 December; EIP-8151 contested.

The transition state of accounts has a surprising property: it is cheap for the network and expensive for blocks.
Without aggregation, each post-quantum transaction carries its own signature. Kiraly's simulations (ethresear.ch
26263, 18 November 2026) find that at 15 transactions per second a non-builder node uploads about 1 Mbit/s with
7,740-byte signatures, which fits today's network. But at the calldata floor a plain transfer then costs about 0.53
million gas, and a 60-million-gas block holds about 113 of them. The end state reverses this. With in-mempool
aggregation (EIP-8288, strawmap fork I*), signatures leave the block and a recursive proof replaces them, but nodes
that push proofs to 6 peers upload 11 to 13 Mbit/s without pause, whatever the load. The transition state costs block
space; the end state costs bandwidth.

**Data.** Post-quantum blobs (EIP-8479, a draft of October 2026) replace each 48-byte KZG cell proof by a 224-byte
Merkle path and add a proof of correct encoding. They depend on both earlier steps: blob transactions become frame
transactions, and the encoding proof is folded into the block proof of EIP-8288. Until then, the pqai27 plan relies
on a fallback: "while blobs are not post-quantum, rollups can fall back to calldata, and today's blob throughput fits
into regular blocks, albeit at higher inclusion cost." Potuz suggests a second fallback for optimistic rollups:
publish hash commitments, such as Merkle roots, next to their blobs.

**Splitting the fork.** Usually the execution layer and the consensus layer upgrade together in one fork. The pqai27
post proposes to separate them for Hegotá: without FOCIL, "none of these changes depend on the CL, so the EL can ship
them on its own as soon as they are ready, without waiting for pq consensus". Post-quantum data and EIP-8288 would
follow in I*, where "Post-quantum DA replaces the calldata fallback". A consensus fork needs no execution-layer change except for the
system contracts of new request types, and the dependency graph of Figure 41.1 has no arrow from consensus to
accounts. This is the graph turned into a calendar. On 18 November 2026 it was a proposal: FOCIL (EIP-7805, the
inclusion lists of Chapter 16) was still Scheduled for Hegotá, and its place there was "contested" on the consensus
call of 12 November.

In the first week of December the split began to happen, for a reason that pqai27 had not foreseen. After the
statements about elliptic curves of 2-3 December (Chapter 25, the account of December 2026), FOCIL's champions
withdrew it on ACDE #250. Thomas Thiery: "Today we have decided to withdraw our support for FOCIL as a headliner for
Hegota", because of "more concrete threats and classical attacks to cryptography from the Frontier AI labs". All six
execution clients agreed to its removal. The formal decision belongs to the consensus side, at ACDC #193 on 10
December. On 5 December consensus-specs already moved FOCIL out of Heze into a separate feature,
`specs/_features/eip7805/`. Hegotá is becoming a minimal post-quantum fork. Its core on the execution side is the
frame-transaction bundle of bogota-devnet-3; on the consensus side, Heze carries EIP-8015, EIP-8365 and the
registrations of EIP-8483. The post-quantum consensus switch itself is now planned soon after Hegotá, still without
a date. Not everybody likes the layer split: Andrew Ashikhmin (Erigon) said on the call that "this division of
Ethereum ... into EL and DL [sic] ... stops making sense".

None of this is final as of 7 December 2026. The date ranged on the call from "March, April" (Ansgar Dietrichs, as
an optimistic target) to "May, June" (lightclient) and later, and no date was decided. The final Hegotá scope is due
at ACDE #251 on 17 December 2026.

The decision box for this change is in Chapter 25 (Section 25.10.2, "Hegotá as a minimal post-quantum fork"). It
gives the three options, the reasons of FOCIL's champions and of the client teams in their own words, and the status
with its two open dates. For this chapter two points of it matter. The split that pqai27 asked for is happening
without a formal decision to split: the execution-layer pieces can ship without waiting for consensus-layer work on
inclusion lists. And the price is censorship resistance: inclusion lists move to a later fork, so the slot schedule
of Chapter 16 that includes them describes a deferred design.

## 41.7 What the network carries only during the transition

Some objects exist only between a "before" and an "after". They are easy to forget in a design, and each needs
limits, validation rules and tests of its own. Table 41.3 collects them.

Table 41.3 - Transitional traffic and state

| Object | When it exists | Size or load | What limits it |
|---|---|---|---|
| Registration requests (EIP-8483) | contract deployment to PQ fork | 132 B on the consensus layer; 2,516 B of calldata each in the EIP (1,668 B with a 1,556-byte proof, our arithmetic) | 1,024 per payload; before the registry fork only the fixed fee (0.0005 ETH, provisional) and the gas limit |
| `validator_pq_registrations` in the state | registry fork to PQ fork | about 56.6 MB for 786,795 validators | one entry per validator |
| Double gossip subscription | about two epochs around each fork | two meshes, one busy at a time | the "two epochs" rule |
| Classical and hybrid handshakes | until clients refuse the classical form | about 2.3 kB extra per hybrid handshake | negotiation; open downgrade risk |
| Records of two identity schemes | until the old scheme is refused | a post-quantum record does not fit 300 B | ENR rules; no design yet |
| Unaggregated post-quantum transaction signatures | frames plus a scheme, until EIP-8288 | 7,740 B each; about 113 transfers per 60M-gas block | gas; mempool size rules |
| Rollup data in calldata instead of blobs | until post-quantum blobs | today's blob volume in ordinary blocks | gas |
| Exit wave of unregistered validators | PQ fork plus 2¹⁴ epochs | 16 withdrawals per payload | the withdrawal sweep |
| Legacy deposits and their refunds | deposits made before the PQ fork | normal deposit traffic | the delay; open front-running questions before and after the fork (Section 41.5.1) |

Two rows carry a lesson. The handshake row and the identity row end only when clients *refuse* the old form, and
refusing is a coordination step without a fork to force it. The exit-wave row shows that a transition can leave a
tail that lasts months after the fork.

## 41.8 When things go wrong

### 41.8.1 A quantum computer arrives before the switch

Suppose a cryptographically relevant quantum computer (CRQC) appears while the beacon chain still uses BLS. Every
validator's BLS public key is in the beacon state, so an attacker who can run Shor's algorithm (Chapter 25) can
compute any validator's secret key. With the keys of enough stake, the attacker can sign conflicting votes and break
finality, or make honest validators look like equivocators. The withdrawal key of a `0x00` validator is hidden behind
a hash, but EIP-8433 notes that the conversion message `BLSToExecutionChange` itself "reveals the withdrawal public
key", so an attacker can race any owner who tries to convert after Q-day.

The registry decides how bad this is. Keys registered while the old cryptography was safe stay valid: a leanXMSS
key does not become weak because BLS does. But in EIP-8483 a later request from the withdrawal address *overwrites* a
registration. A withdrawal address is often an ECDSA account, and its public key is exposed as soon as it has sent
a transaction. Our reading of the draft is
therefore that, after Q-day, an attacker who recovers such an account's key can replace the validator's post-quantum
key with their own, and take over its duties at the switch. The merged EIP (3 December 2026) now discusses this
case, and answers it differently. Under "Compromised withdrawal address" it says that overwriting "gives no new power
to an attacker who controls the withdrawal address, since that attacker can already withdraw the entire stake", and
that "Owners SHOULD check their registered material before the migration fork". Under "Overwriting before the
migration fork" it adds that "The future fork MAY decide to ignore requests processed after a certain point, for
example to stop a withdrawal address that is compromised late from replacing the material." The contract keeps a
switch for this: a system call with calldata disables the queue. So a freeze is prepared as a mechanism, but no rule
says when it applies (as of 7 December 2026).

In December 2026 this scenario took a second form (Chapter 25, the account of December 2026). The threat discussed was
no longer only a quantum computer but a classical attack on elliptic curves, announced on 3 December and not published.
Justin Drake wrote that BLS12-381, the curve of today's validator signatures, is "even more exposed" than secp256k1.
Ethereum's answer was the one this section describes: the planned migration became the emergency plan. Hegotá is being
cut to a minimal post-quantum fork, with the final scope due on 17 December (Section 41.6). Drake wrote that "Ethereum
will be PQAI in months", using the Ethlabs term for post-quantum and post-AI.

The plan for this scenario is not a separate document. PQ-Gasper's introduction calls it "an emergency fork for when
elliptic curve cryptography can no longer be trusted". Potuz argues that "our emergency path should be the normal path"
and the PQ-CL breakout recorded that building the PQ drafts on Glamsterdam had been decided at Devcon "as an
emergency-preparedness measure". For accounts, EIP-8425 ("Quantum Freeze and Account Recovery", draft, September 2026)
prepares the rules in advance: from `QUANTUM_FREEZE_TIME` ECDSA signatures stop authorising transactions. In November
owners could recover through a commitment registered earlier or a proof of knowledge of the seed behind their key. The
text of 7 December 2026 keeps only the seed proof, a `RECOVER` frame that carries a 222,668-byte STARK checked for
2,000,000 gas, and the freeze also removes the `ecRecover` precompile. A paper of November 2026 (Jin et al., arXiv
2611.25663) measures what such recovery would cost. Its seed proof is about 190 KB and verifies in 38 ms. In the
authors' simulation, 4.45 million accounts need 235 days to recover after ECDSA is retired, against 29.4 days if all
enrol a post-quantum key before. A recovery registry, ERC-8810 (proposed on 5 December 2026), is already deployed on
mainnet, but no fork reads it. EIP-8425 continues Vitalik Buterin's 2024 proposal of an emergency hard fork, which would
also revert the blocks after large-scale theft became clear. For the transport, a CRQC breaks impersonation at once and
confidentiality only for sessions that were recorded without a hybrid key exchange.

> **Design decision: one path for normal and emergency, or two**
>
> - **The question.** Should Ethereum prepare a special emergency fork for an early quantum computer, and a separate,
>   slower, better design for the planned migration?
> - **The options.** (a) Two paths: a minimal emergency fork kept ready, and a full planned migration. (b) One path:
>   the planned migration *is* the minimal fork, shipped as soon as possible. (c) Emergency rules only (freeze and
>   recovery), migration when needed.
> - **The choice and the reason.** (b), argued by Potuz ("There were some discussions about having an emergency path
>   and a normal path. I believe this was misguided") and supported by the PQ-CL breakout, which drafts PQ-Gasper as
>   the emergency design and plans to ship it. For accounts, (c) is kept as insurance (EIP-8425), because no fork can
>   migrate them.
> - **If we had chosen differently.** With (a), the emergency fork would be a specification that no client runs and
>   no network has tested; it would be least ready exactly when it is needed, and two designs would compete for the
>   same developers. With (c) for validators, a quantum computer would find every BLS key exposed and the registry
>   empty, and authentication of new keys would then need proofs of seed knowledge for 786,795 validators at once.
>   The cost of (b) is that the first post-quantum consensus is the minimal one: no light clients, no short slots,
>   possibly a protocol (PQ-Gasper) that its own authors want to replace later.
> - **Status.** (b) Proposed (pqai27; PQ-CL breakout, November 2026), and in December 2026 put into practice as a
>   direction: Hegotá is being cut to a minimal post-quantum fork, with its final scope due on 17 December. EIP-8425
>   Specified (draft).

### 41.8.2 A hash function is weakened

Grover's algorithm only halves the security of a hash (Chapter 25), so the danger is not the quantum computer but
classical cryptanalysis, as with Poseidon2 in 2026. Three things depend on the hash: the validator keys, the proof
system that aggregates them, and the commitments of accounts and data. If the hash inside leanXMSS is weakened
*before* the switch, validators re-register (Section 41.4.4) and the switch waits for them. If it is weakened *after*
the switch, the chain is in the position that BLS is in today, with less time: a new registry, a new signature
switch, and new message sizes, which are constants in the gossip validation rules and so need a fork. A hash
identifier per key or keys for several hashes, the two options of Section 41.4.4, would make this a smaller step.
The proof system can change its hash in a fork without new keys, as leanVM did twice in 2026, because proofs are not
stored keys.

### 41.8.3 Validators fail to register

Three groups are at risk. First, the about 9,200 validators that still had `0x00` credentials in August 2026 (EIP-8433),
about 1.2 % of 786,795. EIP-8483 cannot register them, because they have no withdrawal address, and at the switch
their balances stay locked. EIP-8433 counts "several hundred" that have not attested for over six months, probably
with lost keys. Potuz writes that such validators "will be deprecated and their funds likely burnt", and that
"Discussions about saving those funds should start urgently in the community." EIP-8365 (stop new `0x00`
validators, part of the Heze specification as of 7 December 2026) and EIP-8433 (retire existing ones) propose to
shrink the group before the switch. Validators with `0x01` credentials are not lost, but under the Heze rules each
needs one more request, a switch to `0x02`, before it can register. Second, validators behind staking contracts,
whose withdrawal address is a contract that must be upgraded before it can send a registration. Third, operators
who are late; for them the fork rule of Section 41.5.1 applies. Distributed validators belong to the second or third
group if their key generation takes longer than the window between the contract's deployment and the fork (Section
41.4.3).

The design limits the damage to the network. Unregistered validators leave the active set at the fork, so finality
does not depend on them; the minimum-stake threshold keeps the fork from starting with a validator set that is too
small. The damage falls on the owners, not on the chain.

### 41.8.4 The new pipeline does not fit the slot

The live risk in November 2026 is neither a quantum computer nor a hash break. It is that the post-quantum
attestation pipeline does not fit into a 12-second slot on real networks (Chapter 31). The plan has an explicit
fallback: if the timing fails, "move directly to Decoupled Consensus (DC)", not to longer slots. That DC can only be
PQ-DC: the summary of the consensus call of 12 November records "BLS decoupled Consensus declared dead; any DC work
must target PQ-DC directly" (a machine-made summary). On the same call Ben Edgington suggested the mirror image:
PQ-DC as the primary path, with PQ-Gasper kept as a quick-deploy fallback. Potuz names the price
of that fallback: he "would rather invest in moving to DC at that point and delay the fork". A late fork is itself a
risk, which is why the breakout call asked for a large, globally distributed devnet as the first test.

Client work has only begun. On 17 November 2026 the breakout call recorded that Lodestar had tested leanVM
bindings and had "disposable" prototype code, that ethlambda had implemented EIP-8483 on top of Heze and would rebase
it on Glamsterdam, and that Prysm planned hand-written assembly for XMSS signing, while the proof-system part "will initially
be a black box". The leanVM proof system itself has a production-readiness target of January 2027, with audits from
February 2027 (consensus call of 12 November). Every fork in the plan waits behind this work.

## 41.9 The plan in one table

Table 41.4 gathers every mechanism of the migration, what replaces it, the fork or non-fork path that brings the
replacement, and its status on 18 November 2026, with the changes of 30 November to 7 December 2026 marked by their
dates. Fork placements are proposals unless the status says Scheduled.

Table 41.4 - Mechanisms, replacements and paths (November 2026)

| Mechanism | Replaced by | Fork or non-fork path | Status (November 2026) |
|---|---|---|---|
| libp2p TLS key exchange (QUIC) | hybrid X25519MLKEM768 | no fork; library defaults (go-libp2p; rust-libp2p since July 2026) | Mainnet, where both peers support it |
| libp2p Noise key exchange (TCP) | `/noise-mlkem768-hfs/0.1.0`, negotiated beside `/noise` | no fork; client releases | Proposed |
| RLPx handshake | KEM-based handshake, or QUIC with TLS (devp2p PR #276) | no fork; all execution clients | Proposed |
| Node identity, discv4/discv5, ENR | hashed IDs of KEM or ML-DSA keys; new identity scheme; topic discovery | no fork; "implementation consensus" | Idea for discv5 and the ENR; Proposed for libp2p and RLPx |
| Gossipsub and its transports | ethp2p, beside gossipsub at first | no fork; strawmap "ethp2p unification" in L* | Devnet (two lean clients as an extra transport, July 2026) |
| BLS validator keys | leanXMSS key and VRF root, registered in advance | registry fork: EIP-8483 in Heze (the consensus half of Hegotá) | Specified: Draft EIP (3 Dec 2026) and Heze specification (5 Dec 2026); final Hegotá scope due 17 Dec 2026 |
| BLS signatures and aggregation | leanXMSS signatures, leanVM proofs | PQ fork: Hegotá in pqai27; strawmap J*; since December 2026 planned soon after Hegotá, no date | Specified (branches `pq`, `pq-dc`, unmerged; Draft EIP-8530 since 3 Dec 2026); leanVM production target January 2027 |
| Gasper | PQ-Gasper or PQ-DC | same PQ fork; decoupled consensus in I* on the strawmap | Specified (both drafts, unmerged); the choice is open. BLS decoupled consensus "declared dead" on 12 November 2026 (machine-made call summary); since 29 November 2026 the `pq` branch carries EIP-8453 as decoupled consensus on top of PQ |
| BLS RANDAO reveal | reveal from a committed Merkle tree of per-slot secrets | PQ fork | Specified (branches); hash-chain RANDAO (EIP-8321) declined for Hegotá |
| Self-selected aggregators | 4 sampled per committee (PQ-Gasper); open (PQ-DC) | PQ fork | Specified (`AGGREGATORS_PER_COMMITTEE = 4` in the PQ-Gasper draft; the breakout of 17 November kept the counts open pending bandwidth benchmarks) / open (PQ-DC) |
| Sync committees, light-client protocol | removed; no replacement | PQ fork | Specified (removal; `syncnets` also leaves the ENR and `MetaData` since 3 Dec 2026) |
| CL voluntary exits, BLS-to-execution changes | execution-layer requests (type `0x09`); topics removed | PQ fork | Specified (exit EIP number not yet assigned; EIP-8531 proposed 4 Dec 2026) |
| `0x00` withdrawal credentials | no new ones (EIP-8365); retirement (EIP-8433); locked at the PQ fork | forks before the switch | Specified (EIP-8365 in Heze; EIP-8433 a Draft EIP, not in any fork) |
| ECDSA accounts | frame transactions with leanSPHINCS proof frames; a key switch (EIP-8298, set-key or EIP-7851) and EIP-8151 | Hegotá offers; each user migrates outside forks | Scheduled (EIP-8141, with `LEANSPHINCS_VERIFIER` since 5 Dec 2026); key switch and EIP-8151 under debate (scope due 17 Dec 2026) |
| Signatures inside blocks | in-mempool recursive proofs (EIP-8288), carried by `eth/74` (EIP-8512) and `eth/75` (EIP-8437) | strawmap I* | Specified (draft) |
| KZG blob commitments | Merkle commitments and a LeanDA proof (EIP-8479) | strawmap J*; pqai27 I*; calldata as fallback | Specified (draft) |
| Emergency for accounts | freeze and seed-proof recovery (EIP-8425) | a fork when triggered | Specified (draft) |

Return to Bob. His node's QUIC connections may already be hybrid, without his knowledge. His validator will need one
action from the owner of its withdrawal address, a registration made while that address is still safe; after that,
the PQ fork changes his key at one epoch, or exits his validator if he forgot. His wallet needs his own action, on his
own schedule, and no fork will take it for him. The engine is changed piece by piece. The pieces that need a fork
wait for decisions that, on 18 November 2026, depend on one measurement more than on any argument: whether a network
of ordinary nodes can move post-quantum votes and proofs through a slot in time. In December 2026 a second force
joined that measurement: the public warnings about elliptic curves, which are turning the next fork into a minimal
post-quantum one; its final scope is due on 17 December 2026. Chapter 42 collects the decisions of
this chapter with all the others, and Chapter 43 lists the measurements that would settle them.

## Summary

- A post-quantum migration is a dependency graph, not a date: a piece can move only when what authenticates or
  supports it already exists, and every intermediate transition state must be safe and live.
- The transport needs no fork, because each connection negotiates its own handshake; hybrid key exchange arrived on
  consensus-layer QUIC connections through TLS library defaults, while Noise, RLPx and node identity still need
  client-wide agreement.
- Validator keys must be registered while BLS and ECDSA are still trusted. EIP-8483 does this with execution layer
  triggered requests from the withdrawal address: 64 opaque bytes per validator, a proof of possession checked on the
  execution layer, at most 1,024 requests per payload. Since December 2026 it is a merged Draft EIP and part of the
  Heze specification, which accepts only non-exited validators with `0x02` credentials.
- The registry is cheap for the chain (about 2.6 hours of payloads at the cap, about 56.6 MB of state for today's
  validators); the slow part is people and staking contracts.
- The signature switch is the one true flag day: at the PQ fork every registered validator takes its leanXMSS key and
  keeps its index, and every unregistered validator is exited at once and becomes withdrawable 2¹⁴ epochs (about 73
  days) later.
- Two signature schemes cannot run side by side in consensus: dual signing would add about 38 MB per slot and protect
  against nothing that BLS alone does not already cover before Q-day.
- Accounts and blobs migrate on their own schedule; their transition state is cheap in bandwidth but expensive in
  block space, and their end state (mempool aggregation) reverses that trade.
- In an early quantum emergency, registrations made in time stay valid, but the overwrite rule of the registry makes
  ECDSA withdrawal addresses a weak point; the drafts treat the planned PQ fork itself as the emergency plan.
- The live risk of November 2026 is not a quantum computer but a pipeline that does not fit the slot; the agreed
  fallback is decoupled consensus, at the price of a later fork.
- In December 2026 the execution-layer-first split began: FOCIL's champions withdrew it as Hegotá's headliner (the
  formal decision is due on 10 December), and Hegotá is becoming a minimal post-quantum fork. How accounts retire
  their ECDSA keys stays the largest open question; the scope is due on 17 December 2026.

## Check yourself

1. Why can the beacon chain not learn validators' post-quantum keys at the PQ fork itself?
2. A staking pool's withdrawal address is a contract that cannot call the EIP-8483 system contract. What happens to
   its validators at the PQ fork if the contract is never upgraded?
3. Compute the minimum time to register 1,000,000 validators under EIP-8483's limit, and under the registry post's
   proposed limit of 16 per block.
4. At the PQ fork, 40 % of the stake has not registered. Does the chain keep finalising? Would it under the rule
   "keep unregistered validators in the active set"?
5. Why is hybrid key exchange worth its cost before Q-day, while dual BLS-plus-leanXMSS signatures are not?
6. In which two moments do the pre-fork and post-fork gossip topics carry traffic during the two-epoch overlap, and
   why does the overlap not double the load?
7. A cryptanalysis paper weakens the hash inside leanXMSS one year before the planned switch. What must validators
   and the chain do under EIP-8483, and what would option (c) of Section 41.4.4 have saved?
8. Explain why the transition state of post-quantum accounts costs block space and the end state costs bandwidth.
9. Under the Heze rules of December 2026, which of these validators can register a post-quantum key at once: one with
   `0x01` credentials, one with `0x02` credentials that has requested an exit, one with `0x02` credentials that is
   active? What must the others do?
10. Recompute the calldata of all EIP-8483 registrations for 786,795 validators with the EIP's 2,404-byte proof and
    with a 1,556-byte proof.

### Answers

1. The only authentication available at that moment is a signature with the old key. If the fork happens because old
   keys can be forged, such a signature proves nothing, so the binding must be made earlier, while the old
   cryptography is trusted.
2. No registration can be sent from its withdrawal address, so its validators take the legacy key, are exited at the
   fork, and become withdrawable 2¹⁴ epochs later; the sweep then pays the balances to the contract.
3. 1,000,000 / 1,024 ≈ 977 payloads × 12 s ≈ 11,724 s, about 3.3 hours. With 16 per block: 62,500 blocks × 12 s =
   750,000 s, about 8.7 days.
4. Yes: the unregistered 40 % leave the active set at the fork, and two thirds are computed over the 60 % that remain.
   If they stayed active but silent, more than one third of the stake would be missing, and finality would stop until
   the inactivity leak had reduced them.
5. Recording is a threat now: a session made today must stay secret after Q-day, and only a key exchange made today
   can protect it. A forgery needs the quantum computer at attack time; before Q-day BLS alone suffices, after Q-day
   the BLS half is worthless. Dual signing costs about 38 MB per slot (with 1,556-byte signatures) for no gain in
   either period.
6. Before the fork, only the old topics carry messages (no post-quantum message is valid yet); after the fork, only the
   new topics do (no BLS message is valid), apart from late messages. One set is busy at a time.
7. Validators must generate new keys and re-register with a new key in the first 32 bytes of `pq_data` (the VRF half may
   stay); the switch waits or exits those who do not. With keys for several hashes registered in advance, the fork could
   have used a second key, provided the new hash was among those chosen.
8. Without aggregation each transaction carries its 7,740-byte signature, which fits the network (about 1 Mbit/s at
   15 transactions per second) but fills blocks (about 113 transfers per 60M-gas block). With EIP-8288 the signatures
   leave the block, but nodes push recursive proofs to their peers continuously, 11 to 13 Mbit/s with 6 peers.
9. Only the active `0x02` validator. The `0x01` validator must first switch to `0x02` with a consolidation request to
   itself, then register. The exiting validator cannot register at all ("Exited validators cannot register"); it takes
   the legacy key at the fork, which does not matter because it is leaving anyway. A `0x00` validator would first need a
   `BLSToExecutionChange`.
10. With 2,404 B: (48 + 64 + 2,404) × 786,795 = 2,516 × 786,795 = 1,979,576,220 B ≈ 1.98 GB. With 1,556 B:
    1,668 × 786,795 = 1,312,374,060 B ≈ 1.31 GB. The difference is 848 B per request, about 667 MB in total.

## Terms introduced

- **Dual signing** - signing each message with an old and a new scheme during a transition; not proposed for
  Ethereum consensus.
- **Execution layer triggered request** - an operation that a contract on the execution layer collects and the
  consensus layer processes from the execution payload; used for withdrawals, consolidations and EIP-8483
  registrations.
- **Flag day** - a single switch at which every participant changes to a new protocol at once.
- **Hash agility** - the ability of a key registry or protocol to change its hash function without losing its
  registered keys.
- **Legacy key** - in the PQ fork drafts, the key `keccak256(pubkey + LEGACY_XMSS_PUBKEY_DOMAIN)` given to an
  unregistered validator; no signature verifies against it.
- **Negotiation** - agreement between two peers, during connection setup, on a protocol version both support.
- **PQ fork** - the fork that switches validators from BLS to leanXMSS, specified in the `pq` and `pq-dc` drafts.
- **Proof of possession** - a signature with a newly registered key, proving that the registrant holds its secret; in
  EIP-8483 a leanXMSS signature at leaf 0 over the chain ID, the BLS public key and the new key.
- **Heze** - the consensus-layer half of the Hegotá fork; its specification of 5 December 2026 holds EIP-8015,
  EIP-8365 and the EIP-8483 registrations.
- **Payload timeliness committee (PTC)** - the committee that votes whether a builder's payload arrived in time; 512
  members in Gloas, cut to `PTC_SIZE_PQ` = 128 by the PQ fork draft of 5 December 2026.
- **Set-key** - a proposal (EIPs pull request #12803, December 2026) in which an account stores a key identifier and
  a 23-byte default-code indicator, so the protocol authenticates it with that key instead of ECDSA.
- **Staged migration** - a migration in several steps, each with its own fork or none, ordered by dependencies.
- **Transition state** - an intermediate state of a migration in which old and new mechanisms, or transitional
  objects, exist at the same time.
- **Validator key registry** - beacon-state storage of post-quantum public keys registered before the signature
  switch (EIP-8483: `validator_pq_registrations`).
- **VRF root** - the registered root of a Merkle tree of per-slot secrets that replaces the BLS RANDAO reveal.

## Sources and further reading

- PQ fork drafts: <https://github.com/ethereum/consensus-specs/tree/pq/specs/_features/pq> and
  <https://github.com/ethereum/consensus-specs/tree/pq-dc/specs/_features/pq> - read `fork.md` first: the transition
  rules for registered and unregistered validators, deposits and builders. Copies in
  `sources/raw/consensus-evolution/spec-pq-gasper/` and `spec-pq-dc/`.
- EIP-8483, "Post-Quantum Material Registration" (Draft, merged 3 December 2026 as `EIPS/eip-8483.md`, version
  `edba685`; discussion <https://ethereum-magicians.org/t/eip-8483-post-quantum-material-registration/30186>) - the
  contract, the proof of possession, the calldata layout, and the rationale and security sections. Copy in
  `sources/raw/update-2026-12/pq-spec/eips/`. The November pull-request version (#12609) and its consensus-side
  feature are in `sources/raw/consensus-evolution/spec-eip8483/`.
- Heze specification, `specs/heze/beacon-chain.md` on consensus-specs `master` at commit `02c6914` (5 December 2026;
  copy in `sources/raw/update-2026-12/pq-spec/heze/`) - the five checks, the request types and limits, removal at
  exit. The `pq` branch at commit `67c1688` (7 December 2026) holds the PQ fork on top of Heze, with EIP-8453 in
  `specs/_features/eip8453/`.
- EIP-8530, "Post-Quantum Consensus Signatures" (Draft, 3 December 2026): <https://eips.ethereum.org/EIPS/eip-8530>;
  discussion <https://ethereum-magicians.org/t/30592> - the EIP form of PQ-Gasper, and the review questions on
  deposit front-running, the fork boundary and the withdrawability floor.
- EIP-8531, EL-triggered voluntary exits (proposed): <https://ethereum-magicians.org/t/30603>. ERC-8517 (seed
  derivation): <https://ethereum-magicians.org/t/30516>. ERC-8519 (keystore): <https://ethereum-magicians.org/t/30525>.
- Obol, "pqdv: post-quantum distributed validators": <https://github.com/ObolNetwork/pqdv> (README at `ea41e3d7`,
  7 December 2026) - the registration window and the five requests of distributed-validator operators.
- All Core Devs execution call #250 (3 December 2026) and the post-quantum consensus breakout #7 (4 December 2026),
  records `acde/2026-12-03_250` and `pqcl/2026-12-04_007` in the `ethereum/pm` clone (`sources/_clones/pm`) - FOCIL's
  withdrawal, the account-key debate, EIP-8483 over EIP-8450 and the signature freeze for the contract audit.
- C. Pérez, "A plausible, much faster path towards PQ-EL key rotation exists" (6 December 2026):
  <https://ethresear.ch/t/26356> - set-key against SETCODEFROM, and the count of copied contracts.
- V. Sahay, "In-place account migration leaves ECDSA authority alive" (6 December 2026):
  <https://ethresear.ch/t/26358> - the permit-token measurement.
- Jin et al., "Correctable Enrollment and One-Transaction Seed Proofs for Ethereum's Post-Quantum Migration"
  (November 2026): <https://arxiv.org/abs/2611.25663> - seed proofs and migration times (abstract read).
- EIP-8205, "Withdrawal credentials preregistration" (draft):
  <https://ethereum-magicians.org/t/eip-8205-withdrawal-credentials-preregistration/28084> - the preregistration
  pattern that the PQ drafts reuse against deposit front-running.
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
- devp2p PR #276: <https://github.com/ethereum/devp2p/pull/276> - the QUIC transport draft for the execution layer.
- The devp2p ENR specification, `enr.md` (in `sources/_clones/devp2p/`) - the rule for adding identity schemes.
- The strawmap: <https://strawmap.org> - fork placements; pq.ethereum.org: <https://pq.ethereum.org> - the EF
  post-quantum team's roadmap and risk ordering (its fork table is older than the strawmap).
